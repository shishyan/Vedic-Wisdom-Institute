#!/usr/bin/env python3
"""Autonomous Multi-Colab Queue Runner for ALL 133 Silent (-an) 1080p Thirukkural Chapter Videos.

Features:
  - Resumable: automatically skips any `tk_chNNN_silent.mp4` already present & linked in
    `gdrive_133_silent_video_links.json`.
  - Parallel across the 7-account Colab pool (default: 6 concurrent workers across
    gurukuladesam, nagaraj957, sashanaga, shishyan, influenzian, lotusnaga, karmicgenie).
  - Never touches pre-existing Colab sessions (reuses `render_133_silent_videos_colab.py`
    per-account flock + strict session diffing).
  - After every completed chunk (3–4 chapters):
      * Re-runs `export_133_chapters.py` to refresh `data/thirukkural_133_master.json`
      * Optionally git commits & pushes `data/thirukkural_133_master.json` so
        https://gurukuladesam.org/thirukkural-classes/#all-133-chapters updates live!
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import subprocess
import sys
import threading
import time
from pathlib import Path

SITE_ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
SCRIPTS_DIR = SITE_ROOT / "scripts/thirukkural_classes"
RENDER_SCRIPT = SCRIPTS_DIR / "render_133_silent_videos_colab.py"
EXPORT_SCRIPT = SCRIPTS_DIR / "export_133_chapters.py"
MP4_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Videos/Thirukkural_133_Silent_Classes/mp4")
LINKS_JSON = MP4_DIR / "gdrive_133_silent_video_links.json"
LOG_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Videos/Thirukkural_133_Silent_Classes/queue_logs")

SYNC_LOCK = threading.Lock()


def ts() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def completed_chapters() -> set[int]:
    done = set()
    if LINKS_JSON.exists():
        try:
            d = json.loads(LINKS_JSON.read_text(encoding="utf-8"))
            for k, v in d.items():
                if k.startswith("tk_ch") and k.endswith("_silent.mp4") and v.get("drive_embed_url"):
                    ch = int(k[5:8])
                    if (MP4_DIR / k).exists():
                        done.add(ch)
        except Exception:
            pass
    return done


def sync_site_checkpoint(push_git: bool, label: str) -> None:
    with SYNC_LOCK:
        try:
            subprocess.run(["python3", str(EXPORT_SCRIPT)], check=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
            done_cnt = len(completed_chapters())
            print(f"[{ts()}] [SYNC] Exported master JSON after {label} -> {done_cnt}/133 silent videos live!", flush=True)
            if push_git:
                subprocess.run(["git", "-C", str(SITE_ROOT), "add", "data/thirukkural_133_master.json"], check=True)
                rc = subprocess.run(["git", "-C", str(SITE_ROOT), "diff", "--cached", "--quiet"]).returncode
                if rc != 0:
                    subprocess.run(
                        ["git", "-C", str(SITE_ROOT), "commit", "-q", "-m", f"Link silent 1080p Thirukkural videos ({done_cnt}/133 live: {label})"],
                        check=True,
                    )
                    subprocess.run(["git", "-C", str(SITE_ROOT), "push", "origin", "main"], check=False, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                    print(f"[{ts()}] [GIT] Pushed checkpoint ({done_cnt}/133 live)", flush=True)
        except Exception as ex:
            print(f"[{ts()}] [SYNC WARN] {ex}", flush=True)


def run_chunk(chunk: list[int], account: str, push_git: bool) -> tuple[list[int], bool]:
    spec = ",".join(str(x) for x in chunk)
    label = f"Ch {chunk[0]:03d}-{chunk[-1]:03d}"
    log_file = LOG_DIR / f"chunk_{chunk[0]:03d}_{chunk[-1]:03d}_{account}.log"
    for attempt in range(1, 4):
        # Skip any chapters in this chunk that finished on an earlier attempt
        rem = [x for x in chunk if x not in completed_chapters()]
        if not rem:
            return chunk, True
        rem_spec = ",".join(str(x) for x in rem)
        acct_arg = account if attempt == 1 else "auto"
        print(f"[{ts()}] [START] {label} (rem={rem_spec}) on account={acct_arg} (try {attempt}/3)", flush=True)
        with open(log_file, "a", encoding="utf-8") as lf:
            lf.write(f"\n=== [{ts()}] START {label} rem={rem_spec} acct={acct_arg} try={attempt} ===\n")
            lf.flush()
            r = subprocess.run(
                ["python3", str(RENDER_SCRIPT), "--chapters", rem_spec, "--account", acct_arg],
                stdout=lf,
                stderr=subprocess.STDOUT,
            )
        if r.returncode == 0 and all(x in completed_chapters() for x in chunk):
            print(f"[{ts()}] [DONE] {label} completed cleanly!", flush=True)
            sync_site_checkpoint(push_git, label)
            return chunk, True
        print(f"[{ts()}] [RETRY] {label} attempt {attempt} exited rc={r.returncode}; cooling 45s...", flush=True)
        time.sleep(45)
    print(f"[{ts()}] [FAILED] {label} exhausted retries (see {log_file})", flush=True)
    return chunk, False


def main() -> None:
    ap = argparse.ArgumentParser(description="Parallel 7-Account Colab Queue for 133 Silent Thirukkural Videos")
    ap.add_argument("--start", type=int, default=5)
    ap.add_argument("--end", type=int, default=133)
    ap.add_argument("--chunk-size", type=int, default=4)
    ap.add_argument("--workers", type=int, default=6)
    ap.add_argument("--push-git", action="store_true", default=True)
    args = ap.parse_args()

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    done = completed_chapters()
    todo = [ch for ch in range(args.start, args.end + 1) if ch not in done]
    print(f"[{ts()}] Queue initialized: {len(done)}/133 already done, {len(todo)} remaining ({args.start}..{args.end})", flush=True)
    if not todo:
        print("All requested chapters are already rendered!")
        return

    chunks = [todo[i:i + args.chunk_size] for i in range(0, len(todo), args.chunk_size)]
    # Distribute across accounts cleanly so we claim primary accounts evenly
    acct_ring = ["gurukuladesam", "nagaraj957", "sashanaga", "shishyan", "influenzian", "lotusnaga", "karmicgenie"]

    ok_chunks, fail_chunks = 0, []
    with concurrent.futures.ThreadPoolExecutor(max_workers=args.workers) as ex:
        futs = []
        for idx, chs in enumerate(chunks):
            acct = acct_ring[idx % len(acct_ring)]
            futs.append(ex.submit(run_chunk, chs, acct, args.push_git))
            # Stagger launches slightly so Colab session provisioning never races
            if idx < args.workers:
                time.sleep(10)
        for f in concurrent.futures.as_completed(futs):
            chs, ok = f.result()
            if ok:
                ok_chunks += 1
            else:
                fail_chunks.append(chs)

    sync_site_checkpoint(args.push_git, f"FINAL {len(completed_chapters())}/133")
    print(f"[{ts()}] QUEUE COMPLETE: ok_chunks={ok_chunks}/{len(chunks)} failed={fail_chunks} total_live={len(completed_chapters())}/133", flush=True)


if __name__ == "__main__":
    main()
