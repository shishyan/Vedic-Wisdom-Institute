#!/usr/bin/env python3
"""Parallel multi-GPU Colab pool runner for 4-language book overlays (Tamil -> EN/HI/TE).

Splits unique Tamil strings across available Colab GPU accounts (Paid first: G4->L4->T4->A100,
then Free T4s), runs `colab_translate_hf_gz.py` detached with periodic polling, pulls back
compact hash-keyed `.json.gz` shards, merges into per-book overlays under:
  data/books/i18n/{en,hi,te}/book<KEY>.json.gz
and stops every provisioned Colab session cleanly in `finally:`.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import gzip
import json
import os
import re
import subprocess
import sys
import threading
import time
from pathlib import Path

sys.path.insert(0, "/home/shishyan/GitHub/GuruKulaDesam-University/scripts/sacred_lives_pipeline")
from build_wave_i18n_colab import collect_book_strings, hash_prose_key

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
COLAB_BIN = "/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab"
ACCTS_DIR = Path.home() / ".config" / "colab-cli" / "accounts"
HF_SCRIPT = REPO / "scripts" / "epics_unabridged_pipeline" / "colab_translate_hf_gz.py"
UPLOAD_LOCK = threading.Lock()


def colab_run(acct: str, args: list[str], timeout: int = 120) -> subprocess.CompletedProcess:
    env = os.environ.copy()
    env["GOOGLE_APPLICATION_CREDENTIALS"] = str(ACCTS_DIR / f"{acct}_adc.json")
    cmd = [COLAB_BIN, "--auth", "adc", "--config", str(ACCTS_DIR / f"{acct}_sessions.json"), *args]
    return subprocess.run(cmd, env=env, capture_output=True, text=True, timeout=timeout)


def provision_gpu(acct: str, is_paid: bool) -> str | None:
    tries = [["--gpu", "l4"], ["--gpu", "g4"], ["--gpu", "t4"], ["--gpu", "a100"]] if is_paid else [["--gpu", "t4"]]
    for g in tries:
        try:
            r = colab_run(acct, ["new", *g], timeout=95)
            out = r.stdout + "\n" + r.stderr
            m = re.search(r"session(?: id)?[\s:]+([0-9a-f]{6})", out, re.I) or re.search(r"\b([0-9a-f]{6})\b", r.stdout)
            if r.returncode == 0 and m:
                sid = m.group(1)
                print(f"  [PROV OK] {acct} -> session {sid} ({' '.join(g)})", flush=True)
                return sid
            print(f"  [PROV MISS] {acct} {' '.join(g)}: {out.strip().splitlines()[-1][:100] if out.strip() else 'err'}", flush=True)
        except Exception as ex:
            print(f"  [PROV EXC] {acct} {' '.join(g)}: {ex}", flush=True)
    return None


def run_shard(acct: str, sid: str, shard_idx: int, shard_path: Path, stage_dir: Path) -> dict[str, Path]:
    out_paths = {}
    try:
        with UPLOAD_LOCK:
            r1 = colab_run(acct, ["upload", "-s", sid, str(HF_SCRIPT), "/content/colab_translate_hf_gz.py"], timeout=120)
            r2 = colab_run(acct, ["upload", "-s", sid, str(shard_path), f"/content/shard_{shard_idx}.json.gz"], timeout=180)
            if r1.returncode != 0 or r2.returncode != 0:
                raise RuntimeError(f"upload failed: r1={r1.stderr} r2={r2.stderr}")
        time.sleep(3)

        # Launch detached
        launch_py = stage_dir / f"launch_{shard_idx}.py"
        launch_py.write_text(f"""
import subprocess, os
os.makedirs("out_i18n", exist_ok=True)
cmd = "nohup python3 -u colab_translate_hf_gz.py --input shard_{shard_idx}.json.gz --out-dir out_i18n > i18n.log 2>&1 < /dev/null &"
subprocess.check_call(cmd, shell=True)
print("LAUNCHED_OK")
""", encoding="utf-8")
        rl = colab_run(acct, ["exec", "-s", sid, "-f", str(launch_py)], timeout=180)
        if "LAUNCHED_OK" not in (rl.stdout + rl.stderr):
            raise RuntimeError(f"launch failed on {acct}/{sid}: {rl.stdout} {rl.stderr}")
        print(f"  [RUN] shard {shard_idx} launched on {acct}/{sid}", flush=True)

        # Poll cleanly every 30s
        poll_py = stage_dir / f"poll_{shard_idx}.py"
        poll_py.write_text("""
from pathlib import Path
p = Path("i18n.log")
txt = p.read_text(errors="ignore") if p.exists() else ""
lines = [x for x in txt.splitlines() if x.strip()]
print("TAIL:", lines[-1][:140] if lines else "(empty)")
if "ALL_I18N_DONE_SENTINEL" in txt:
    print("STATUS:DONE")
elif "Traceback (most recent call last)" in txt or "CUDA out of memory" in txt:
    print("STATUS:FAIL")
    print("\\n".join(lines[-20:]))
else:
    print("STATUS:RUNNING")
""", encoding="utf-8")

        t0 = time.time()
        last_line = ""
        while time.time() - t0 < 5400:
            time.sleep(30)
            rp = colab_run(acct, ["exec", "-s", sid, "-f", str(poll_py)], timeout=60)
            out = rp.stdout
            for ln in out.splitlines():
                if ln.startswith("TAIL:") and ln != last_line:
                    print(f"  [s{shard_idx} {acct} {int(time.time()-t0)}s] {ln[5:].strip()}", flush=True)
                    last_line = ln
            if "STATUS:DONE" in out:
                break
            if "STATUS:FAIL" in out:
                raise RuntimeError(f"shard {shard_idx} failed on {acct}/{sid}:\n{out}")
        else:
            raise TimeoutError(f"shard {shard_idx} timed out on {acct}/{sid}")

        for code in ("en", "hi", "te"):
            dst = stage_dir / f"shard_{shard_idx}_{code}.json.gz"
            last_err = ""
            for remote_p in (f"/content/out_i18n/out_{code}.json.gz", f"out_i18n/out_{code}.json.gz"):
                rd = colab_run(acct, ["download", "-s", sid, remote_p, str(dst)], timeout=180)
                if rd.returncode == 0 and dst.exists() and dst.stat().st_size >= 100:
                    break
                last_err = f"remote={remote_p} rc={rd.returncode} out={rd.stdout!r} err={rd.stderr!r}"
            if not dst.exists() or dst.stat().st_size < 100:
                raise RuntimeError(f"download failed for shard {shard_idx} {code}: {last_err}")
            out_paths[code] = dst
        print(f"  [SHARD DONE] shard {shard_idx} ({acct}/{sid}) downloaded EN/HI/TE", flush=True)
        return out_paths
    finally:
        try:
            colab_run(acct, ["stop", "-s", sid], timeout=45)
            print(f"  [STOP] {acct}/{sid}", flush=True)
        except Exception:
            pass


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", required=True, help="Range like 601-708 or comma list")
    ap.add_argument("--stage", default="/tmp/mbh_i18n_pool")
    ap.add_argument("--max-gpus", type=int, default=4)
    args = ap.parse_args()

    keys = []
    for part in args.keys.split(","):
        if "-" in part:
            a, b = part.split("-", 1)
            keys.extend(range(int(a), int(b) + 1))
        else:
            keys.append(int(part))

    stage = Path(args.stage)
    stage.mkdir(parents=True, exist_ok=True)

    # Load existing global hash translations if present to avoid redundant work
    existing = {"en": {}, "hi": {}, "te": {}}
    # Skip re-translating books that already have all 3 overlays
    todo_keys = [k for k in keys if not all((REPO / f"data/books/i18n/{c}/book{k}.json.gz").exists() for c in ("en", "hi", "te"))]
    print(f"[PLAN] {len(todo_keys)}/{len(keys)} books need EN/HI/TE overlays", flush=True)
    if not todo_keys:
        return

    book_hashes: dict[int, set[str]] = {}
    uniq_str: dict[str, str] = {}
    for k in todo_keys:
        d = json.loads((REPO / f"data/books/book{k}.json").read_text(encoding="utf-8"))
        ss = collect_book_strings(d)
        hs = set()
        for s in ss:
            h = hash_prose_key(s)
            hs.add(h)
            uniq_str[h] = s
        book_hashes[k] = hs

    all_list = list(uniq_str.values())
    print(f"[CORPUS] {len(all_list):,} unique Tamil strings across {len(todo_keys)} books", flush=True)

    # Provision available GPUs
    candidates = [
        ("ishaannaga", False),
        ("myofficials", False),
        ("sashanaga", True),
        ("shishyan", True),
        ("nagaraj957", True),
        ("gurukuladesam", True),
        ("influenzian", False),
        ("karmicgenie", False),
        ("lotusnaga", False),
    ]
    workers = []
    for acct, is_paid in candidates:
        if len(workers) >= args.max_gpus:
            break
        if not (ACCTS_DIR / f"{acct}_adc.json").exists():
            continue
        sid = provision_gpu(acct, is_paid)
        if sid:
            workers.append((acct, sid))
    if not workers:
        raise RuntimeError("No Colab GPUs could be provisioned across all 7 accounts!")

    n = len(workers)
    print(f"[POOL READY] {n} GPU workers: {workers}", flush=True)
    shards = []
    for i in range(n):
        sub = all_list[i::n]
        sp = stage / f"shard_{i}.json.gz"
        sp.write_bytes(gzip.compress(json.dumps(sub, ensure_ascii=False).encode("utf-8"), compresslevel=6))
        print(f"  shard_{i}: {len(sub):,} strings | {sp.stat().st_size/1024/1024:.2f} MB -> {workers[i][0]}/{workers[i][1]}", flush=True)
        shards.append((workers[i][0], workers[i][1], i, sp))

    merged = {"en": {}, "hi": {}, "te": {}}
    with concurrent.futures.ThreadPoolExecutor(max_workers=n) as ex:
        futs = [ex.submit(run_shard, a, s, i, sp, stage) for a, s, i, sp in shards]
        for fut in concurrent.futures.as_completed(futs):
            res = fut.result()
            for code, p in res.items():
                d = json.loads(gzip.decompress(p.read_bytes()).decode("utf-8"))
                merged[code].update(d)

    for code in ("en", "hi", "te"):
        out_dir = REPO / "data" / "books" / "i18n" / code
        out_dir.mkdir(parents=True, exist_ok=True)
        for k in todo_keys:
            bk_map = {h: merged[code][h] for h in book_hashes[k] if h in merged[code]}
            out_p = out_dir / f"book{k}.json.gz"
            out_p.write_bytes(gzip.compress(json.dumps(bk_map, ensure_ascii=False).encode("utf-8"), compresslevel=6))
        print(f"[WROTE] {len(todo_keys)} overlays -> {out_dir} (total global keys: {len(merged[code]):,})", flush=True)
    print("POOL_I18N_COMPLETE", flush=True)


if __name__ == "__main__":
    main()
