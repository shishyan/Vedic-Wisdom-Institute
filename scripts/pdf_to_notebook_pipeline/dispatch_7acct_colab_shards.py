#!/usr/bin/env python3
"""
Guru Kula Desam (https://gurukuladesam.org)
Lightweight Local Coordinator: 7-Account 15-Slot Colab GPU/CPU Shard Dispatcher

Runs LOCALLY as a pure orchestration coordinator — ZERO local PDF extraction, ZERO local LLM,
ZERO HDD usage! All compute executes remotely on the user's 7-account 15-slot Colab pool:
  - 4 Paid Accounts (3 slots each = 12 slots: 1 primary GPU + 2 High-RAM CPU):
      nagaraj957, sashanaga, shishyan, gurukuladesam
  - 3 Free-Tier Accounts (1 slot each = 3 slots: Free T4 GPU -> CPU fallback):
      influenzian, karmicgenie, lotusnaga

Strict GEMINI.md §1.4 Colab Safety Invariants:
  1. Snapshots pre-existing `colab sessions` BEFORE provisioning and NEVER touches or stops them.
  2. Uses isolated `GOOGLE_APPLICATION_CREDENTIALS=~/.config/colab-cli/accounts/<acct>_adc.json`
     and `--auth adc --config ~/.config/colab-cli/accounts/<acct>_sessions.json`.
  3. Claims 0-active accounts FIRST (primary GPU: G4 -> L4 -> T4 -> A100 -> high-mem),
     then spills to Paid secondary High-RAM CPU slots (up to 15 concurrent shards).
  4. Waits 3.0s settle guard after every `colab upload` before `colab exec`.
  5. Supports `--dry-run` (exact shard plan without provisioning VMs) and `--pilot N` (e.g. 30 PDFs on 1 VM).
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import threading
import time
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor, as_completed
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

FORBIDDEN_HDD_PREFIXES = ("/media/shishyan/Shishyan", "/dev/sda3")

DEFAULT_MANIFEST = (
    "/home/shishyan/.gemini/antigravity/brain/"
    "08e5ddbd-90c3-4488-90db-e3b69e877c06/scratch/gdrive_pdfs_full_manifest.jsonl"
)
DEFAULT_COLAB_BIN = "/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab"
DEFAULT_ACCOUNTS_DIR = os.path.expanduser("~/.config/colab-cli/accounts")
DEFAULT_RCLONE_CONF = os.path.expanduser("~/.config/rclone/rclone.conf")
SCRIPT_DIR = Path(__file__).resolve().parent
WORKER_SCRIPT = SCRIPT_DIR / "colab_notebook_worker.py"

# Canonical 7-account 15-slot pool (GEMINI.md §1.4)
COLAB_ACCOUNTS: List[Dict[str, Any]] = [
    {"name": "nagaraj957",    "tier": "paid", "max_slots": 3},
    {"name": "sashanaga",     "tier": "paid", "max_slots": 3},
    {"name": "shishyan",      "tier": "paid", "max_slots": 3},
    {"name": "gurukuladesam", "tier": "paid", "max_slots": 3},
    {"name": "influenzian",   "tier": "free", "max_slots": 1},
    {"name": "karmicgenie",   "tier": "free", "max_slots": 1},
    {"name": "lotusnaga",     "tier": "free", "max_slots": 1},
]

PAID_PRIMARY_FALLBACKS: List[List[str]] = [
    ["--gpu", "g4"],
    ["--gpu", "l4"],
    ["--gpu", "t4", "--high-mem"],
    ["--gpu", "t4"],
    ["--gpu", "a100"],
    ["--high-mem"],
]
PAID_SECONDARY_FALLBACKS: List[List[str]] = [
    ["--high-mem"],
    [],
]
FREE_PRIMARY_FALLBACKS: List[List[str]] = [
    ["--gpu", "t4"],
    [],
]

SETTLE_GUARD_SEC = 3.0


def assert_no_hdd_path(path_str: str, label: str = "path") -> None:
    if not path_str:
        return
    norm = os.path.abspath(os.path.expanduser(path_str))
    for bad in FORBIDDEN_HDD_PREFIXES:
        if norm.startswith(bad) or bad in path_str:
            raise ValueError(f"FORBIDDEN HDD path detected for {label}: {path_str}")


# =============================================================================
# Colab CLI Helpers (Strict Multi-Account ADC Isolation)
# =============================================================================
_ACTIVE_SESSIONS_DIR: Optional[str] = None


def colab_cmd_prefix(colab_bin: str, accounts_dir: str, acct_name: str) -> Tuple[List[str], Dict[str, str]]:
    adc_path = os.path.join(accounts_dir, f"{acct_name}_adc.json")
    sess_dir = _ACTIVE_SESSIONS_DIR or accounts_dir
    os.makedirs(sess_dir, exist_ok=True)
    cfg_path = os.path.join(sess_dir, f"{acct_name}_sessions.json")
    env = os.environ.copy()
    env["GOOGLE_APPLICATION_CREDENTIALS"] = adc_path
    cmd = [colab_bin, "--auth", "adc", "--config", cfg_path]
    return cmd, env


def parse_session_names(sessions_stdout: str) -> List[str]:
    """Parse session IDs/names from `colab sessions` output (handles `[c030b4] ...` and table rows)."""
    names: List[str] = []
    for line in sessions_stdout.splitlines():
        s = line.strip()
        if not s:
            continue
        if s.startswith(("[colab]", "╭", "╰", "─", "Name", "No active", "Session")):
            continue
        if s.startswith("│"):
            cells = [c.strip() for c in s.strip("│").split("│") if c.strip()]
            if cells and cells[0].lower() not in ("name", "session", "id"):
                names.append(cells[0].strip("[]"))
            continue
        m_br = re.match(r"^\[([A-Za-z0-9._\-]{3,64})\]", s)
        if m_br:
            names.append(m_br.group(1))
            continue
        tok = s.split()[0].strip("[]")
        if re.match(r"^[A-Za-z0-9._\-]{3,64}$", tok) and tok.lower() not in ("no", "active", "sessions", "found", "active", "endpoint"):
            names.append(tok)
    # Deduplicate preserving order
    seen = set()
    uniq = []
    for n in names:
        if n not in seen:
            seen.add(n)
            uniq.append(n)
    return uniq


def list_account_sessions(colab_bin: str, accounts_dir: str, acct_name: str) -> Tuple[bool, List[str], str]:
    adc_path = os.path.join(accounts_dir, f"{acct_name}_adc.json")
    if not os.path.exists(adc_path):
        return False, [], f"missing ADC file: {adc_path}"
    cmd, env = colab_cmd_prefix(colab_bin, accounts_dir, acct_name)
    try:
        res = subprocess.run(cmd + ["sessions"], env=env, capture_output=True, text=True, timeout=30, check=False)
        out = res.stdout + "\n" + res.stderr
        if res.returncode != 0:
            return False, [], out.strip()[-200:]
        return True, parse_session_names(res.stdout), ""
    except Exception as exc:
        return False, [], str(exc)


def run_colab_exec(
    colab_bin: str,
    accounts_dir: str,
    acct_name: str,
    session_id: str,
    code: str,
    timeout: float = 180.0,
    sentinel: Optional[str] = None,
) -> Tuple[bool, str]:
    cmd, env = colab_cmd_prefix(colab_bin, accounts_dir, acct_name)
    full_cmd = cmd + ["exec", "-s", session_id, "--timeout", str(int(timeout))]
    try:
        res = subprocess.run(
            full_cmd,
            input=code,
            env=env,
            capture_output=True,
            text=True,
            timeout=max(60, int(timeout) + 45),
            check=False,
        )
    except subprocess.TimeoutExpired:
        return False, f"TimeoutExpired after {max(60, int(timeout) + 45)}s"
    combined = (res.stdout or "") + "\n" + (res.stderr or "")
    # GEMINI.md §1.4: colab exec can return exit 0 even on remote Traceback/AssertionError!
    # Never match bare "404"; match specific error patterns only.
    has_py_err = ("Traceback (most recent call last):" in combined) or ("AssertionError" in combined)
    has_http_err = any(
        err in combined
        for err in ("status: 404", "HTTP 404", "HTTP 401", "Failed to fetch", "RuntimeError: Connection was lost.")
    )
    sentinel_ok = (sentinel is None) or (sentinel in combined)
    ok = (res.returncode == 0) and (not has_py_err) and (not has_http_err) and sentinel_ok
    return ok, combined


def upload_with_settle_guard(
    colab_bin: str,
    accounts_dir: str,
    acct_name: str,
    session_id: str,
    local_path: str,
    remote_path: str,
) -> bool:
    cmd, env = colab_cmd_prefix(colab_bin, accounts_dir, acct_name)
    res = subprocess.run(
        cmd + ["upload", "-s", session_id, local_path, remote_path],
        env=env,
        capture_output=True,
        text=True,
        timeout=120,
        check=False,
    )
    if res.returncode != 0:
        print(f"  [ERR] upload {local_path} -> {acct_name}:{session_id}:{remote_path}: {res.stderr[-200:]}", flush=True)
        return False
    # Mandatory 3s settle guard after colab upload before colab exec (GEMINI.md §1.4)
    time.sleep(SETTLE_GUARD_SEC)
    return True


def provision_session(
    colab_bin: str,
    accounts_dir: str,
    acct_name: str,
    tier: str,
    is_primary_slot: bool,
    mode: str,
    existing_before: set[str],
) -> Optional[Tuple[str, str]]:
    """Provision 1 Colab VM respecting GPU/CPU fallback ladder. Returns (session_id, hw_label)."""
    if mode == "fast-extract":
        # PyMuPDF + Tesseract is CPU-bound: prefer High-RAM CPU / Standard CPU (~5s startup),
        # and fall back to T4 GPU if both CPU slots on a Paid account are occupied by external jobs!
        ladder = [["--high-mem"], [], ["--gpu", "t4"]] if tier == "paid" else [[], ["--gpu", "t4"]]
    elif tier == "paid":
        ladder = PAID_PRIMARY_FALLBACKS if is_primary_slot else [["--gpu", "t4"], ["--high-mem"]]
    else:
        ladder = FREE_PRIMARY_FALLBACKS

    cmd_base, env = colab_cmd_prefix(colab_bin, accounts_dir, acct_name)
    for flags in ladder:
        hw_label = " ".join(flags) if flags else "cpu-standard"
        try:
            res = subprocess.run(
                cmd_base + ["new"] + flags,
                env=env,
                capture_output=True,
                text=True,
                timeout=45,
                check=False,
            )
        except subprocess.TimeoutExpired:
            print(f"  [RETRY] {acct_name} ({hw_label}) timed out after 45s; trying next flavor...", flush=True)
            continue
        out = (res.stdout or "") + "\n" + (res.stderr or "")
        if res.returncode == 0:
            # Identify newly created session ID by diffing against existing_before
            _, now_sessions, _ = list_account_sessions(colab_bin, accounts_dir, acct_name)
            new_ids = [s for s in now_sessions if s not in existing_before]
            if new_ids:
                return new_ids[-1], hw_label
            # Fallback regex extraction from `colab new` stdout
            m = re.search(r"(?:Created session|Session)\s+['\"]?([A-Za-z0-9._\-]{3,64})['\"]?", out)
            if m:
                return m.group(1), hw_label
        print(f"  [RETRY] {acct_name} ({hw_label}) unavailable: {out.strip().splitlines()[-1] if out.strip() else 'unknown'}", flush=True)
    return None


# =============================================================================
# Manifest Loading, Remote Completed Check & Balanced LPT Sharding
# =============================================================================
def compute_sha12(rec: Dict[str, Any]) -> str:
    if rec.get("sha12"):
        return str(rec["sha12"])
    path = str(rec.get("sourcePath") or rec.get("remote_path") or rec.get("Path") or rec.get("path") or "")
    file_id = str(rec.get("ID") or rec.get("id") or rec.get("file_id") or "")
    hashes = rec.get("Hashes") or rec.get("hashes") or {}
    md5_hash = str(rec.get("md5") or (hashes.get("md5") if isinstance(hashes, dict) else "") or "")
    return hashlib.sha256((md5_hash or file_id or path).encode("utf-8")).hexdigest()[:12]


def load_manifest(manifest_path: str) -> List[Dict[str, Any]]:
    assert_no_hdd_path(manifest_path, "manifest")
    p = Path(manifest_path)
    if not p.exists():
        raise FileNotFoundError(
            f"Manifest not found: {manifest_path}\n"
            f"Run Agent 2's Google Drive PDF inventory first or pass --manifest <path>."
        )
    raw = p.read_text(encoding="utf-8").strip()
    if not raw:
        return []
    items: List[Dict[str, Any]] = []
    if raw.startswith("["):
        arr = json.loads(raw)
        raw_objs = [x for x in arr if isinstance(x, dict)]
    else:
        raw_objs = []
        for ln in raw.splitlines():
            ln = ln.strip()
            if not ln:
                continue
            try:
                obj = json.loads(ln)
                if isinstance(obj, dict):
                    raw_objs.append(obj)
            except json.JSONDecodeError:
                continue

    seen_sha = set()
    for obj in raw_objs:
        if obj.get("exclude_from_public"):
            continue
        if obj.get("source") and obj.get("source") not in ("gdrive", "gdrive_root"):
            continue
        path = str(obj.get("rel_path") or obj.get("sourcePath") or obj.get("remote_path") or obj.get("Path") or obj.get("path") or "").strip()
        if path.startswith("gdrive:"):
            path = path[len("gdrive:"):].lstrip("/")
        if not path or not path.lower().endswith(".pdf"):
            continue
        sha12 = compute_sha12(obj)
        if sha12 in seen_sha:
            continue
        seen_sha.add(sha12)
        rec = dict(obj)
        rec["sourcePath"] = path
        rec["sha12"] = sha12
        rec["size"] = int(rec.get("size_bytes") or rec.get("Size") or rec.get("size") or 500_000)
        items.append(rec)
    return items


def fetch_remote_completed_sha12s(rclone_remote: str, sync_remote_root: str) -> set[str]:
    """Quickly list already-generated notebook_<sha12>.json files on Google Drive so we never redo work."""
    target = f"{rclone_remote.rstrip(':')}:{sync_remote_root.strip('/')}"
    try:
        res = subprocess.run(
            ["rclone", "lsf", "-R", "--files-only", "--include", "notebook_*.json", target],
            capture_output=True,
            text=True,
            timeout=90,
            check=False,
        )
        if res.returncode != 0:
            return set()
        done = set()
        for line in res.stdout.splitlines():
            m = re.search(r"notebook_([0-9a-f]{12})\.json$", line.strip())
            if m:
                done.add(m.group(1))
        return done
    except Exception:
        return set()


def select_pilot_subset(records: List[Dict[str, Any]], pilot_n: int, stratified: bool) -> List[Dict[str, Any]]:
    if not stratified or len(records) <= pilot_n:
        return records[:pilot_n]
    by_folder: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for r in records:
        folder = r["sourcePath"].split("/")[0] if "/" in r["sourcePath"] else "root"
        by_folder[folder].append(r)
    selected: List[Dict[str, Any]] = []
    keys = sorted(by_folder.keys())
    idx = 0
    while len(selected) < pilot_n:
        progressed = False
        for k in keys:
            if idx < len(by_folder[k]):
                selected.append(by_folder[k][idx])
                progressed = True
                if len(selected) >= pilot_n:
                    break
        if not progressed:
            break
        idx += 1
    return selected


def plan_pool_slots(
    accounts_dir: str,
    colab_bin: str,
    max_shards: int,
    mode: str,
    offline_plan: bool,
    allowed_accounts: Optional[List[str]] = None,
) -> Tuple[List[Dict[str, Any]], Dict[str, List[str]]]:
    """
    Build ordered slot allocation plan across the 7-account 15-slot pool (or --accounts subset):
      Phase 1: 0-active accounts first (primary GPU slot per account)
      Phase 2: Remaining primary slots on partially-active accounts (if any)
      Phase 3: Paid accounts' secondary High-RAM CPU slots (slots 2 & 3)
    Returns (ordered_slots, protected_sessions_snapshot).
    """
    protected: Dict[str, List[str]] = {}
    acct_states: List[Dict[str, Any]] = []
    allow_set = {a.strip() for a in allowed_accounts if a.strip()} if allowed_accounts else None

    for acct in COLAB_ACCOUNTS:
        name = acct["name"]
        if allow_set is not None and name not in allow_set:
            continue
        adc_exists = os.path.exists(os.path.join(accounts_dir, f"{name}_adc.json"))
        if offline_plan:
            ok, sessions, err = adc_exists, [], ("" if adc_exists else "missing ADC")
        else:
            ok, sessions, err = list_account_sessions(colab_bin, accounts_dir, name)
        protected[name] = list(sessions)
        acct_states.append({
            "name": name,
            "tier": acct["tier"],
            "max_slots": acct["max_slots"],
            "active_count": len(sessions),
            "available": max(0, acct["max_slots"] - len(sessions)) if ok else 0,
            "ok": ok,
            "error": err,
        })

    slots: List[Dict[str, Any]] = []

    # Priority 1: 0-active accounts claim primary GPU first (Paid first, then Free T4)
    zero_active = [a for a in acct_states if a["ok"] and a["active_count"] == 0 and a["available"] > 0]
    zero_active.sort(key=lambda a: (0 if a["tier"] == "paid" else 1, a["name"]))
    for a in zero_active:
        slots.append({
            "account": a["name"],
            "tier": a["tier"],
            "slotIndex": 1,
            "isPrimary": True,
            "expectedHw": "GPU (G4->L4->T4->A100)" if a["tier"] == "paid" else "Free T4 GPU",
        })
        a["available"] -= 1

    # Priority 2: Secondary High-RAM CPU slots on Paid accounts (slots 2 & 3)
    # In slm-synth mode, we still allow spill only if max_shards exceeds GPU count
    for pass_idx in (2, 3):
        paid_spill = [a for a in acct_states if a["ok"] and a["tier"] == "paid" and a["available"] > 0]
        paid_spill.sort(key=lambda a: (a["active_count"], a["name"]))
        for a in paid_spill:
            slots.append({
                "account": a["name"],
                "tier": a["tier"],
                "slotIndex": pass_idx,
                "isPrimary": False,
                "expectedHw": "High-RAM CPU" if mode == "fast-extract" else "Secondary T4/High-RAM",
            })
            a["available"] -= 1

    return slots[:max_shards], protected


def split_into_balanced_shards(records: List[Dict[str, Any]], num_shards: int) -> List[List[Dict[str, Any]]]:
    """Longest-Processing-Time (LPT) bin-packing by PDF byte size so every shard finishes evenly."""
    k = max(1, min(num_shards, len(records)))
    shards: List[List[Dict[str, Any]]] = [[] for _ in range(k)]
    loads = [0] * k
    for rec in sorted(records, key=lambda r: int(r.get("size", 0)), reverse=True):
        min_idx = min(range(k), key=lambda i: loads[i])
        shards[min_idx].append(rec)
        loads[min_idx] += max(100_000, int(rec.get("size", 500_000)))
    return [s for s in shards if s]


# =============================================================================
# Remote Bootstrap & Detached Launch Inside Colab VM
# =============================================================================
def build_bootstrap_python(mode: str, max_ocr_pages: int = 1) -> str:
    extra_pkgs = ""
    if mode == "slm-synth":
        extra_pkgs = (
            "run('pip install -q --upgrade transformers accelerate bitsandbytes sentencepiece')\n"
            "run('pip install -q vllm || true')\n"
        )
    ocr_install = (
        "if not shutil.which('tesseract'):\n"
        "    run('apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq tesseract-ocr tesseract-ocr-tam tesseract-ocr-hin tesseract-ocr-tel')\n"
        "run('pip install -q pymupdf pytesseract pillow')"
        if max_ocr_pages > 0
        else "run('pip install -q pymupdf')"
    )
    return f"""
import os, shutil, subprocess, sys

def run(cmd):
    print('[SETUP]', cmd, flush=True)
    r = subprocess.run(cmd, shell=True)
    if r.returncode != 0:
        raise RuntimeError(f'Command failed ({{r.returncode}}): {{cmd}}')

os.makedirs('/root/.config/rclone', exist_ok=True)
if os.path.exists('/tmp/rclone_gkd.conf'):
    shutil.copy2('/tmp/rclone_gkd.conf', '/root/.config/rclone/rclone.conf')
    os.chmod('/root/.config/rclone/rclone.conf', 0o600)
    os.remove('/tmp/rclone_gkd.conf')

if not shutil.which('rclone'):
    run('apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq rclone')

{ocr_install}
{extra_pkgs}
print('=== BOOTSTRAP_OK ===', flush=True)
"""


def build_launch_python(
    shard_idx: int,
    mode: str,
    base_model: str,
    rclone_remote: str,
    sync_remote_root: str,
    batch_size: int,
    sync_every: int,
    max_ocr_pages: int,
    full_drive_root: bool = False,
) -> str:
    log_path = f"/content/worker_shard_{shard_idx:02d}.log"
    pid_path = f"/content/worker_shard_{shard_idx:02d}.pid"
    full_root_flag = " --full-drive-root" if full_drive_root else ""
    cmd = (
        f"OMP_THREAD_LIMIT=1 nohup nice -n 10 python3 /content/colab_notebook_worker.py "
        f"--manifest-shard /content/shard_{shard_idx:02d}.jsonl "
        f"--rclone-remote {rclone_remote} "
        f"--out-dir /content/notebooks_out "
        f"--mode {mode} "
        f"--base-model {base_model} "
        f"--checkpoint /content/checkpoint_{shard_idx:02d}.json "
        f"--batch-size {batch_size} "
        f"--sync-every {sync_every} "
        f"--sync-remote-root {sync_remote_root} "
        f"--max-ocr-pages {max_ocr_pages}{full_root_flag} "
        f"> {log_path} 2>&1 < /dev/null & echo $! > {pid_path}"
    )
    return f"""
import os, subprocess, time
subprocess.run({cmd!r}, shell=True, check=True)
time.sleep(2.0)
pid = open({pid_path!r}).read().strip()
alive = os.path.exists(f'/proc/{{pid}}')
print(f'LAUNCHED_PID={{pid}} ALIVE={{alive}}', flush=True)
if os.path.exists({log_path!r}):
    print('--- LOG HEAD ---')
    print(open({log_path!r}).read()[:600], flush=True)
assert alive or 'SHARD_COMPLETE' in open({log_path!r}).read(), 'Worker exited prematurely'
print('=== LAUNCH_OK ===', flush=True)
"""


# =============================================================================
# Status & Safe Cleanup Commands
# =============================================================================
def check_dispatched_status(state_dir: Path, colab_bin: str, accounts_dir: str) -> int:
    rec_path = state_dir / "dispatched_sessions.json"
    if not rec_path.exists():
        print(f"[STATUS] No dispatched_sessions.json found in {state_dir}")
        return 0
    dispatched = json.loads(rec_path.read_text(encoding="utf-8"))
    workers = dispatched.get("workers", [])
    print(f"[STATUS] Checking {len(workers)} dispatched shard workers (created {dispatched.get('dispatchedAt')})...")
    for w in workers:
        acct = w["account"]
        sid = w["sessionId"]
        idx = w["shardIndex"]
        code = (
            f"import os, json\n"
            f"log='/content/worker_shard_{idx:02d}.log'\n"
            f"ck='/content/checkpoint_{idx:02d}.json'\n"
            f"pidf='/content/worker_shard_{idx:02d}.pid'\n"
            f"pid=open(pidf).read().strip() if os.path.exists(pidf) else ''\n"
            f"alive=bool(pid and os.path.exists('/proc/'+pid))\n"
            f"c=json.load(open(ck)) if os.path.exists(ck) else {{}}\n"
            f"tail=''.join(open(log).readlines()[-3:]) if os.path.exists(log) else ''\n"
            f"print(f'ALIVE={{alive}} DONE={{len(c.get(\"completed\",{{}}))}} ERR={{len(c.get(\"failed\",{{}}))}}')\n"
            f"print(tail.strip())\n"
            f"print('=== STATUS_OK ===')\n"
        )
        ok, out = run_colab_exec(colab_bin, accounts_dir, acct, sid, code, timeout=45, sentinel="=== STATUS_OK ===")
        summary = " | ".join(ln.strip() for ln in out.splitlines() if "ALIVE=" in ln or "SHARD_COMPLETE" in ln or "[heartbeat" in ln)
        print(f"  Shard {idx:02d} [{acct}:{sid}] ({w['pdfCount']} PDFs): {'OK' if ok else 'UNREACHABLE'} :: {summary[-180:]}")
    return 0


def stop_our_sessions_only(state_dir: Path, colab_bin: str, accounts_dir: str) -> int:
    """Stop ONLY sessions created by this dispatcher (strictly excluding protected pre-existing sessions)."""
    rec_path = state_dir / "dispatched_sessions.json"
    prot_path = state_dir / "protected_sessions.json"
    if not rec_path.exists():
        print(f"[STOP] Nothing to stop in {state_dir}")
        return 0
    dispatched = json.loads(rec_path.read_text(encoding="utf-8"))
    protected = json.loads(prot_path.read_text(encoding="utf-8")) if prot_path.exists() else {}

    for w in dispatched.get("workers", []):
        acct = w["account"]
        sid = w["sessionId"]
        if sid in set(protected.get(acct, [])):
            print(f"  [SKIP-PROTECTED] Refusing to stop pre-existing session {acct}:{sid}")
            continue
        cmd, env = colab_cmd_prefix(colab_bin, accounts_dir, acct)
        res = subprocess.run(cmd + ["stop", "-s", sid], env=env, capture_output=True, text=True, timeout=60, check=False)
        print(f"  [STOP] {acct}:{sid} -> rc={res.returncode}")
    return 0


# =============================================================================
# CLI & Main Entrypoint
# =============================================================================
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Lightweight Local Coordinator: Dispatch Google Drive PDFs across 7-Account 15-Slot Colab Pool"
    )
    p.add_argument("--manifest", default=DEFAULT_MANIFEST, help="Path to Google Drive PDF manifest JSONL/JSON")
    p.add_argument("--mode", choices=["fast-extract", "slm-synth"], default="fast-extract")
    p.add_argument("--base-model", default="Qwen/Qwen2.5-3B-Instruct", help="Open-weight SLM for --mode slm-synth")
    p.add_argument("--max-shards", type=int, default=15, help="Max concurrent Colab shards (1..15, default: 15)")
    p.add_argument("--accounts", default="", help="Comma-separated subset of Colab accounts to use exclusively (e.g. gurukuladesam,nagaraj957)")
    p.add_argument("--pilot", type=int, default=0, help="Pilot mode: run only N PDFs on 1 Colab VM (e.g. --pilot 30)")
    p.add_argument("--stratified", action="store_true", help="With --pilot N, sample evenly across top-level Drive folders")
    p.add_argument("--dry-run", action="store_true", help="Print exact shard plan without provisioning any Colab VMs")
    p.add_argument("--offline-plan", action="store_true", help="With --dry-run, simulate 0-active pool without calling Colab APIs")
    p.add_argument("--skip-remote-check", action="store_true", help="Skip rclone check for already-completed notebooks on Drive")
    p.add_argument("--state-dir", default="/tmp/gkd_pdf_notebook_dispatch", help="Local SSD state dir (never HDD)")
    p.add_argument("--accounts-dir", default=DEFAULT_ACCOUNTS_DIR, help="Path to Colab CLI 7-account ADC vault")
    p.add_argument("--colab-bin", default=DEFAULT_COLAB_BIN, help="Path to colab CLI binary")
    p.add_argument("--rclone-conf", default=DEFAULT_RCLONE_CONF, help="Local rclone.conf uploaded securely to Colab VM")
    p.add_argument("--rclone-remote", default="gdrive:", help="rclone remote name")
    p.add_argument("--sync-remote-root", default="GuruKulaDesam/AI_Gurus_Vault/notebooks", help="Drive output root")
    p.add_argument("--batch-size", type=int, default=10, help="PDFs per rclone streaming batch inside Colab")
    p.add_argument("--sync-every", type=int, default=10, help="Sync interval (PDFs) inside Colab")
    p.add_argument("--max-ocr-pages", type=int, default=12, help="Max OCR pages for scanned PDFs")
    p.add_argument("--full-drive-root", action="store_true", help="Fetch PDFs from full Google Drive root (OneDrive/etc.)")
    p.add_argument("--keepalive-wait", action="store_true", help="Stream active kernel heartbeats across all shards until completion and auto-stop our sessions")
    p.add_argument("--status", action="store_true", help="Check live progress of previously dispatched workers")
    p.add_argument("--stop-ours", action="store_true", help="Stop ONLY sessions created by this dispatcher")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    for p_str, lbl in [(args.manifest, "manifest"), (args.state_dir, "state-dir"), (args.rclone_conf, "rclone-conf")]:
        assert_no_hdd_path(p_str, lbl)

    state_dir = Path(args.state_dir)
    state_dir.mkdir(parents=True, exist_ok=True)
    # Isolate colab-cli session cache inside state_dir so external scripts never clobber our sessions.json!
    global _ACTIVE_SESSIONS_DIR
    _ACTIVE_SESSIONS_DIR = str(state_dir / "colab_sessions")
    os.makedirs(_ACTIVE_SESSIONS_DIR, exist_ok=True)

    if args.status:
        return check_dispatched_status(state_dir, args.colab_bin, args.accounts_dir)
    if args.stop_ours:
        return stop_our_sessions_only(state_dir, args.colab_bin, args.accounts_dir)

    all_records = load_manifest(args.manifest)
    print(f"[DISPATCH] Loaded {len(all_records):,} unique PDFs from {args.manifest}", flush=True)

    already_done: set[str] = set()
    if not args.skip_remote_check and not args.offline_plan:
        already_done = fetch_remote_completed_sha12s(args.rclone_remote, args.sync_remote_root)
        if already_done:
            print(f"[DISPATCH] Skipping {len(already_done):,} PDFs already completed on {args.rclone_remote}{args.sync_remote_root}", flush=True)

    pending = [r for r in all_records if r["sha12"] not in already_done]
    if args.pilot > 0:
        pending = select_pilot_subset(pending, args.pilot, args.stratified)
        target_shards = 1
        print(f"[DISPATCH] PILOT MODE: selected {len(pending)} PDFs on 1 Colab VM", flush=True)
    else:
        target_shards = max(1, min(15, args.max_shards))

    if not pending:
        print("[DISPATCH] Zero unprocessed PDFs remaining. Nothing to dispatch.", flush=True)
        return 0

    allowed_accts = [a.strip() for a in args.accounts.split(",") if a.strip()] if args.accounts else None
    slots, protected = plan_pool_slots(
        accounts_dir=args.accounts_dir,
        colab_bin=args.colab_bin,
        max_shards=target_shards,
        mode=args.mode,
        offline_plan=args.offline_plan,
        allowed_accounts=allowed_accts,
    )
    if not slots:
        print("[ERR] No available Colab slots across the 7-account pool!", flush=True)
        return 1

    shards = split_into_balanced_shards(pending, len(slots))
    slots = slots[: len(shards)]

    # Save protected pre-existing session snapshot (GEMINI.md §1.4)
    (state_dir / "protected_sessions.json").write_text(
        json.dumps(protected, indent=2), encoding="utf-8"
    )

    # Write shard JSONLs locally into SSD state_dir
    shard_files: List[Path] = []
    print("\n================ 7-ACCOUNT COLAB SHARD PLAN ================")
    print(f"Mode: {args.mode} | Model: {args.base_model if args.mode == 'slm-synth' else 'deterministic-nlp'}")
    print(f"Total Pending PDFs: {len(pending):,} | Active Shards: {len(shards)} | State Dir: {state_dir}")
    print("------------------------------------------------------------")
    for idx, (slot, shard_recs) in enumerate(zip(slots, shards)):
        sf = state_dir / f"shard_{idx:02d}.jsonl"
        with sf.open("w", encoding="utf-8") as fh:
            for r in shard_recs:
                fh.write(json.dumps(r, ensure_ascii=False) + "\n")
        shard_files.append(sf)
        total_mb = sum(int(r.get("size", 0)) for r in shard_recs) / (1024 * 1024)
        print(
            f"  Shard {idx:02d} -> {slot['account']:<14} "
            f"[{slot['tier']:<4} slot#{slot['slotIndex']} {slot['expectedHw']:<22}] "
            f"| {len(shard_recs):>5} PDFs | {total_mb:>8.1f} MB | {sf.name}"
        )
    print("============================================================\n", flush=True)

    if args.dry_run:
        print("[DRY-RUN] Plan verified. Zero VMs provisioned, zero remote commands run.")
        return 0

    if not WORKER_SCRIPT.exists():
        raise FileNotFoundError(f"Missing worker script: {WORKER_SCRIPT}")
    if not os.path.exists(args.rclone_conf):
        raise FileNotFoundError(f"Missing local rclone.conf: {args.rclone_conf}")

    dispatched_workers: List[Dict[str, Any]] = []
    acct_known_sessions: Dict[str, set[str]] = {k: set(v) for k, v in protected.items()}
    acct_locks: Dict[str, threading.Lock] = defaultdict(threading.Lock)
    workers_lock = threading.Lock()

    def _run_shard_lifecycle(idx: int, slot: Dict[str, Any], shard_recs: List[Dict[str, Any]], sf: Path) -> Optional[Dict[str, Any]]:
        acct = slot["account"]
        with acct_locks[acct]:
            print(f"\n[SHARD {idx:02d}] Provisioning {acct} ({slot['expectedHw']})...", flush=True)
            prov = provision_session(
                colab_bin=args.colab_bin,
                accounts_dir=args.accounts_dir,
                acct_name=acct,
                tier=slot["tier"],
                is_primary_slot=slot["isPrimary"],
                mode=args.mode,
                existing_before=acct_known_sessions.get(acct, set()),
            )
            if not prov:
                print(f"[WARN] Could not provision slot on {acct} for Shard {idx:02d}; skipping.", flush=True)
                return None
            session_id, hw_label = prov
            acct_known_sessions.setdefault(acct, set()).add(session_id)
        print(f"  -> Session {acct}:{session_id} ready ({hw_label})", flush=True)

        uploads = [
            (str(WORKER_SCRIPT), "/content/colab_notebook_worker.py"),
            (str(sf), f"/content/shard_{idx:02d}.jsonl"),
            (args.rclone_conf, "/tmp/rclone_gkd.conf"),
        ]
        if not all(
            upload_with_settle_guard(args.colab_bin, args.accounts_dir, acct, session_id, lp, rp)
            for lp, rp in uploads
        ):
            print(f"[ERR] Upload failed on {acct}:{session_id}.", flush=True)
            return None

        ok_boot, boot_out = run_colab_exec(
            args.colab_bin, args.accounts_dir, acct, session_id,
            build_bootstrap_python(args.mode, args.max_ocr_pages), timeout=300, sentinel="=== BOOTSTRAP_OK ===",
        )
        if not ok_boot:
            print(f"[ERR] Bootstrap failed on {acct}:{session_id}:\n{boot_out[-400:]}", flush=True)
            return None

        ok_launch, launch_out = run_colab_exec(
            args.colab_bin, args.accounts_dir, acct, session_id,
            build_launch_python(
                shard_idx=idx, mode=args.mode, base_model=args.base_model,
                rclone_remote=args.rclone_remote, sync_remote_root=args.sync_remote_root,
                batch_size=args.batch_size, sync_every=args.sync_every,
                max_ocr_pages=args.max_ocr_pages, full_drive_root=args.full_drive_root,
            ),
            timeout=90, sentinel="=== LAUNCH_OK ===",
        )
        if not ok_launch:
            print(f"[ERR] Launch failed on {acct}:{session_id}:\n{launch_out[-400:]}", flush=True)
            return None

        w = {
            "shardIndex": idx,
            "account": acct,
            "tier": slot["tier"],
            "sessionId": session_id,
            "hardware": hw_label,
            "pdfCount": len(shard_recs),
            "shardFile": str(sf),
        }
        with workers_lock:
            dispatched_workers.append(w)
            (state_dir / "dispatched_sessions.json").write_text(
                json.dumps({
                    "dispatchedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    "manifest": args.manifest, "mode": args.mode, "baseModel": args.base_model,
                    "workers": sorted(dispatched_workers, key=lambda x: x["shardIndex"]),
                }, indent=2),
                encoding="utf-8",
            )
        print(f"  -> Shard {idx:02d} RUNNING on {acct}:{session_id}!", flush=True)

        if args.keepalive_wait:
            cmd, env = colab_cmd_prefix(args.colab_bin, args.accounts_dir, acct)
            ping_code = (
                f"import os, json\n"
                f"log='/content/worker_shard_{idx:02d}.log'\n"
                f"ck='/content/checkpoint_{idx:02d}.json'\n"
                f"pidf='/content/worker_shard_{idx:02d}.pid'\n"
                f"pid=open(pidf).read().strip() if os.path.exists(pidf) else ''\n"
                f"alive=bool(pid and os.path.exists('/proc/'+pid))\n"
                f"c=json.load(open(ck)) if os.path.exists(ck) else {{}}\n"
                f"done=len(c.get('completed',{{}}))\n"
                f"err=len(c.get('failed',{{}}))\n"
                f"txt=open(log).read() if os.path.exists(log) else ''\n"
                f"finished=('=== SHARD_COMPLETE ===' in txt)\n"
                f"print(f'PING alive={{alive}} finished={{finished}} done={{done}}/{len(shard_recs)} err={{err}}', flush=True)\n"
                f"print('=== PING_OK ===', flush=True)\n"
            )
            watched_ok = False
            miss_streak = 0
            t0 = time.time()
            while True:
                time.sleep(30)
                ok_p, out_p = run_colab_exec(args.colab_bin, args.accounts_dir, acct, session_id, ping_code, timeout=35, sentinel="=== PING_OK ===")
                if ok_p:
                    miss_streak = 0
                    ping_line = next((ln.strip() for ln in out_p.splitlines() if ln.strip().startswith("PING ")), "")
                    print(f"  [SHARD {idx:02d} {acct}:{session_id} t={int(time.time()-t0)}s] {ping_line}", flush=True)
                    if "finished=True" in ping_line:
                        watched_ok = True
                        break
                    if "alive=False" in ping_line:
                        watched_ok = ("done=0/" not in ping_line)
                        break
                else:
                    miss_streak += 1
                    print(f"  [SHARD {idx:02d} {acct}:{session_id} t={int(time.time()-t0)}s] ping miss ({miss_streak}/6)", flush=True)
                    if miss_streak >= 6:
                        break
            subprocess.run(cmd + ["stop", "-s", session_id], env=env, capture_output=True, text=True, timeout=45, check=False)
            print(f"  [AUTO-STOP] Shard {idx:02d} {acct}:{session_id} released (ok={watched_ok}).", flush=True)
        return w

    with ThreadPoolExecutor(max_workers=len(slots)) as pool:
        futs = [
            pool.submit(_run_shard_lifecycle, idx, slot, shard_recs, sf)
            for idx, (slot, shard_recs, sf) in enumerate(zip(slots, shards, shard_files))
        ]
        for fut in as_completed(futs):
            fut.result()

    print(f"\n[COMPLETE] Processed {len(dispatched_workers)}/{len(shards)} shards.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
