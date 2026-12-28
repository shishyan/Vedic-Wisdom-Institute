#!/usr/bin/env python3
"""
4-Language Book Prose Overlay Builder (Tamil -> EN, HI, TE) using Colab GPU
(CTranslate2 int8_float16 facebook/nllb-200-distilled-1.3B) across the 7-account Colab pool.

Writes exact JS-compatible hash-keyed .json.gz overlays under:
  data/books/i18n/en/book<KEY>.json.gz
  data/books/i18n/hi/book<KEY>.json.gz
  data/books/i18n/te/book<KEY>.json.gz
matching hashProseKey() in assets/js/univ-portal.js (UTF-16 FNV/Murmur pair -> base36).
"""
from __future__ import annotations

import argparse
import gzip
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MANIFEST_PATH = REPO / "data" / "sacred_lives_108_manifest.json"
COLAB_BIN = "/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab"
ACCTS_DIR = Path.home() / ".config" / "colab-cli" / "accounts"
HF_SCRIPT = REPO / "scripts" / "sacred_lives_pipeline" / "colab_translate_hf.py"

TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")
B36 = "0123456789abcdefghijklmnopqrstuvwxyz"


def to_base36(n: int) -> str:
    n &= 0xFFFFFFFF
    if n == 0:
        return "0"
    chars = []
    while n:
        n, r = divmod(n, 36)
        chars.append(B36[r])
    return "".join(reversed(chars))


def hash_prose_key(s: str) -> str:
    norm = re.sub(r"\s+", " ", str(s or "")).strip()
    h1 = 0x811C9DC5
    h2 = 0x9E3779B9
    u16 = norm.encode("utf-16-le")
    for idx in range(0, len(u16), 2):
        c = u16[idx] | (u16[idx + 1] << 8)
        i = idx // 2
        h1 = ((h1 ^ c) * 0x01000193) & 0xFFFFFFFF
        h2 = ((h2 ^ (c + i)) * 0x85EBCA6B) & 0xFFFFFFFF
    return f"{to_base36(h1)}_{to_base36(h2)}"


def collect_book_strings(data: dict) -> set[str]:
    out: set[str] = set()

    def add(v):
        if isinstance(v, str):
            s = re.sub(r"\s+", " ", v).strip()
            if len(s) >= 2 and TAMIL_RE.search(s):
                out.add(s)
        elif isinstance(v, list):
            for x in v:
                add(x)
        elif isinstance(v, dict):
            for x in v.values():
                add(x)

    for ch in data.get("chapters", []):
        add(ch.get("intro"))
        add(ch.get("learning_outcomes"))
        for les in ch.get("lessons", []):
            for k in (
                "title_ta", "padavurai", "meaning", "exposition_paragraphs", "key_takeaway",
                "story_title", "story_source", "story_paragraphs", "story_moral",
                "story_questions", "questions", "question_answers", "duty_3ds",
                "activity", "parent_note", "source",
            ):
                add(les.get(k))
            for sec in les.get("scholarly_reading") or []:
                if isinstance(sec, dict):
                    add(sec.get("heading_ta"))
                    add(sec.get("paragraphs"))
                    add(sec.get("callout_ta"))
            sts = les.get("sacred_text_study") or {}
            if isinstance(sts, dict):
                add(sts.get("text_type_ta"))
                add(sts.get("tradition_ta"))
                add(sts.get("word_by_word"))
                add(sts.get("deep_commentary"))
                add(sts.get("recitation_note"))
    return out


def colab_cmd(acct: str, extra: list[str]) -> tuple[list[str], dict]:
    env = os.environ.copy()
    env["GOOGLE_APPLICATION_CREDENTIALS"] = str(ACCTS_DIR / f"{acct}_adc.json")
    cmd = [COLAB_BIN, "--auth", "adc", "--config", str(ACCTS_DIR / f"{acct}_sessions.json"), *extra]
    return cmd, env


def pick_and_provision_gpu(preferred_acct: str = "") -> tuple[str, str]:
    order = [preferred_acct] if preferred_acct else ["sashanaga", "shishyan", "nagaraj957", "gurukuladesam", "influenzian", "karmicgenie", "lotusnaga"]
    # Check active sessions first and try 0-active accounts before busy ones
    scored = []
    for acct in order:
        if not acct or not (ACCTS_DIR / f"{acct}_adc.json").exists():
            continue
        cmd, env = colab_cmd(acct, ["sessions"])
        res = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=30)
        out = (res.stdout + res.stderr).lower()
        active_cnt = len(re.findall(r"\b[0-9a-f]{6}\b", out))
        scored.append((active_cnt, acct))
    scored.sort(key=lambda x: x[0])

    for active_cnt, acct in scored:
        is_free = acct in ("influenzian", "karmicgenie", "lotusnaga")
        gpu_chain = [["new", "--gpu", "t4"]] if is_free else [["new", "--gpu", "l4"], ["new", "--gpu", "t4"], ["new", "--gpu", "a100"], ["new", "--gpu", "g4"]]
        for gargs in gpu_chain:
            cmd, env = colab_cmd(acct, gargs)
            try:
                res = subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=65)
            except subprocess.TimeoutExpired:
                print(f"  [retry] {acct} {' '.join(gargs)} timed out after 65s", flush=True)
                continue
            txt = res.stdout + "\n" + res.stderr
            m = re.search(r"Creating session ['\"]([0-9a-f]{6,36})['\"]", txt) or re.search(r"([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})", txt)
            if res.returncode == 0 and m:
                print(f"[COLAB] Provisioned {acct} (prev active={active_cnt}) session {m.group(1)} ({' '.join(gargs)})", flush=True)
                return acct, m.group(1)
            print(f"  [retry] {acct} {' '.join(gargs)} failed: {txt.strip()[-160:]}", flush=True)
    raise RuntimeError("Could not provision GPU across any account in 7-account Colab pool")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", default="")
    ap.add_argument("--wave", type=int, default=0)
    ap.add_argument("--acct", default="")
    ap.add_argument("--sid", default="")
    ap.add_argument("--targets", default="en:eng_Latn,hi:hin_Deva,te:tel_Telu")
    args = ap.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if args.keys:
        keys = [k.strip() for k in args.keys.split(",") if k.strip()]
    elif args.wave:
        keys = manifest["waves"][str(args.wave)]["keys"]
    else:
        sys.exit("Pass --keys or --wave")

    all_strings: set[str] = set()
    per_book: dict[str, set[str]] = {}
    for k in keys:
        bp = REPO / "data" / "books" / f"book{k}.json"
        if not bp.exists():
            continue
        strs = collect_book_strings(json.loads(bp.read_text(encoding="utf-8")))
        per_book[k] = strs
        all_strings.update(strs)

    sorted_strings = sorted(all_strings)
    work_dir = Path(f"/tmp/sacred_i18n_wave_{keys[0]}_{keys[-1]}")
    work_dir.mkdir(parents=True, exist_ok=True)
    in_json = work_dir / "ta_strings.json"
    in_json.write_text(json.dumps(sorted_strings, ensure_ascii=False), encoding="utf-8")
    print(f"[i18n] Collected {len(sorted_strings):,} unique Tamil strings across {len(per_book)} books", flush=True)

    if args.acct and args.sid:
        acct, sid = args.acct, args.sid
        print(f"[COLAB] Reusing ready session {acct}:{sid}", flush=True)
    else:
        acct, sid = pick_and_provision_gpu(args.acct)
    try:
        # Upload native PyTorch HF translator + input JSON
        for src_p, dst_p in [(HF_SCRIPT, "/content/colab_translate_hf.py"), (in_json, "/content/ta_strings.json")]:
            cmd, env = colab_cmd(acct, ["upload", "-s", sid, str(src_p), dst_p])
            subprocess.run(cmd, env=env, check=True)
        time.sleep(3)

        # Run native PyTorch FP16 NLLB-600M (4x faster on T4/L4) with live streaming logs
        remote_py = """
import subprocess, sys, threading, time
stop_hb = threading.Event()
def hb():
    t0 = time.time()
    while not stop_hb.wait(10):
        print(f"[heartbeat {int(time.time()-t0)}s]", flush=True)
threading.Thread(target=hb, daemon=True).start()
def run_stream(cmd):
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for line in p.stdout:
        print(line, end="", flush=True)
    rc = p.wait()
    if rc != 0:
        raise RuntimeError(f"Command failed (rc={rc}): {cmd}")
try:
    run_stream([
        sys.executable, "/content/colab_translate_hf.py",
        "--input", "/content/ta_strings.json",
        "--out-dir", "/content",
        "--model", "facebook/nllb-200-distilled-600M",
        "--src", "tam_Taml",
        "--targets", "__TARGETS__",
        "--batch-size", "128"
    ])
finally:
    stop_hb.set()
"""
        run_py = work_dir / "run_i18n.py"
        run_py.write_text(remote_py.replace("__TARGETS__", args.targets), encoding="utf-8")
        cmd, env = colab_cmd(acct, ["exec", "-s", sid, "--timeout", "0", "-f", str(run_py)])
        out_lines = []
        p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        for line in p.stdout:
            print(line, end="", flush=True)
            out_lines.append(line)
        rc = p.wait()
        full_out = "".join(out_lines)
        if rc != 0 or "ALL_I18N_DONE_SENTINEL" not in full_out or "Traceback" in full_out:
            raise RuntimeError(f"Colab translation failed (rc={rc}):\n{full_out[-1500:]}")

        # Download & write hash-keyed .json.gz overlays per book
        lang_codes = [pair.split(":")[0] for pair in args.targets.split(",") if ":" in pair]
        for lang in lang_codes:
            local_map = work_dir / f"out_{lang}.json"
            cmd, env = colab_cmd(acct, ["download", "-s", sid, f"/content/out_{lang}.json", str(local_map)])
            subprocess.run(cmd, env=env, check=True)
            tmap = json.loads(local_map.read_text(encoding="utf-8"))
            out_dir = REPO / "data" / "books" / "i18n" / lang
            out_dir.mkdir(parents=True, exist_ok=True)
            for k, strs in per_book.items():
                hashed = {}
                for s in strs:
                    tr = tmap.get(s)
                    if tr:
                        hashed[hash_prose_key(s)] = tr
                gz_path = out_dir / f"book{k}.json.gz"
                with gzip.open(gz_path, "wt", encoding="utf-8", compresslevel=9) as gz:
                    json.dump(hashed, gz, ensure_ascii=False, separators=(",", ":"))
            print(f"[OK] Wrote {len(per_book)} hash-keyed {lang} .json.gz overlays", flush=True)
    finally:
        cmd, env = colab_cmd(acct, ["stop", "-s", sid])
        subprocess.run(cmd, env=env, capture_output=True)
        print(f"[COLAB] Released {acct} session {sid}", flush=True)


if __name__ == "__main__":
    main()
