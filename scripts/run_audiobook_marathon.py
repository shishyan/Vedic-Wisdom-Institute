#!/usr/bin/env python3
"""Self-healing Audiobook Marathon Runner (Guru Kula Desam)
Loops colab_audiobook_worker.py across rotating Colab accounts until every lesson MP3
in the requested books exists on Google Drive, skipping already-uploaded files automatically.

Usage:
  python3 scripts/run_audiobook_marathon.py --books 12,13,14 --accounts influenzian,lotusnaga,nagaraj957,sashanaga
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
WORKER = REPO_ROOT / "scripts/colab_audiobook_worker.py"
BOOK_AUDIO_PATH = REPO_ROOT / "data/book_audio.json"
GDRIVE_ROOT = "gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio"


def count_book_lessons(book_key: str) -> int:
    p = REPO_ROOT / f"data/books/book{book_key}.json"
    if not p.exists():
        return 0
    d = json.loads(p.read_text(encoding="utf-8"))
    return sum(len(ch.get("lessons") or []) for ch in (d.get("chapters") or []))


def count_drive_mp3s(book_key: str) -> int:
    r = subprocess.run(
        ["rclone", "lsf", f"{GDRIVE_ROOT}/Book{book_key}/"],
        text=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    return sum(1 for ln in r.stdout.splitlines() if ln.strip().endswith(".mp3"))


def sync_book_audio_from_drive(book_key: str):
    """Ensure every MP3 on Google Drive for Book<key> is reflected in data/book_audio.json."""
    import fcntl
    r = subprocess.run(
        ["rclone", "lsjson", "--files-only", f"{GDRIVE_ROOT}/Book{book_key}/"],
        text=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
    )
    if r.returncode != 0 or not r.stdout.strip():
        return
    try:
        items = [x for x in json.loads(r.stdout) if x.get("Name", "").endswith(".mp3")]
    except Exception:
        return
    items.sort(key=lambda x: x["Name"])
    if not items:
        return
    files = [x["Name"] for x in items]
    p_book = REPO_ROOT / f"data/books/book{book_key}.json"
    bd = json.loads(p_book.read_text(encoding="utf-8")) if p_book.exists() else {}
    vmap_path = REPO_ROOT / "data/audiobook_voice_map.json"
    vmap = json.loads(vmap_path.read_text(encoding="utf-8"))["books"]
    voice_ta = vmap.get(book_key, {}).get("voice_ta", "guru_ta_38")
    meta_by_code = {}
    for ch in (bd.get("chapters") or []):
        for les in (ch.get("lessons") or []):
            c = str(les.get("code") or "").replace(" ", "")
            if c:
                meta_by_code[c] = les

    with open("/tmp/gkd_book_audio.lock", "w") as lf:
        fcntl.flock(lf, fcntl.LOCK_EX)
        try:
            ba = json.loads(BOOK_AUDIO_PATH.read_text(encoding="utf-8")) if BOOK_AUDIO_PATH.exists() else {"version": "1.0", "engine": "k2-fsa/OmniVoice", "books": {}}
            entry = ba["books"].setdefault(str(book_key), {"folder": f"Book{book_key}", "gdrive_folder_url": "", "lessons_count": 0, "total_duration_min": 0.0, "lessons": {}})
            if not entry.get("gdrive_folder_url"):
                lr = subprocess.run(
                    ["rclone", "link", f"{GDRIVE_ROOT}/Book{book_key}"],
                    text=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                )
                if lr.returncode == 0 and lr.stdout.strip().startswith("http"):
                    entry["gdrive_folder_url"] = lr.stdout.strip()
            for fo in items:
                f = fo["Name"]
                fid = fo.get("ID", "")
                parts = f.removesuffix("_ta.mp3").split("_")
                if len(parts) < 3:
                    continue
                code = ".".join(parts[1:])
                les = meta_by_code.get(code, {})
                lentry = entry["lessons"].setdefault(code, {
                    "id": code,
                    "title_ta": les.get("title_ta", ""),
                    "title_en": les.get("title_en", ""),
                    "ta": {},
                })
                ta = lentry.setdefault("ta", {})
                ta["voice"] = ta.get("voice") or voice_ta
                ta["drive_file"] = f
                if fid:
                    ta["drive_id"] = fid
                    ta["drive_url"] = f"https://drive.google.com/open?id={fid}"
            entry["lessons_count"] = len(entry["lessons"])
            BOOK_AUDIO_PATH.write_text(json.dumps(ba, ensure_ascii=False, indent=2), encoding="utf-8")

            # Mark completed books in audiobook_voice_map.json
            target = count_book_lessons(book_key)
            if target > 0 and len(files) >= target:
                vm = json.loads(vmap_path.read_text(encoding="utf-8"))
                if book_key in vm["books"] and vm["books"][book_key].get("status_ta") != "done":
                    vm["books"][book_key]["status_ta"] = "done"
                    vm["summary"]["done"] = sum(1 for v in vm["books"].values() if v.get("status_ta") == "done")
                    vm["summary"]["pending"] = vm["summary"]["total"] - vm["summary"]["done"]
                    for wk in vm["summary"].get("waves", {}):
                        wint = int(wk)
                        vm["summary"]["waves"][wk]["pending"] = sum(
                            1 for v in vm["books"].values() if v.get("wave") == wint and v.get("status_ta") != "done"
                        )
                    vmap_path.write_text(json.dumps(vm, ensure_ascii=False, indent=2), encoding="utf-8")
        finally:
            fcntl.flock(lf, fcntl.LOCK_UN)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--books", required=True, help="Comma-separated book keys (e.g. 12,13,14)")
    ap.add_argument("--accounts", default="influenzian,lotusnaga,nagaraj957,sashanaga")
    ap.add_argument("--gpu", default="t4", help="Preferred GPU (g4/l4/a100/t4)")
    ap.add_argument("--max-rounds", type=int, default=40)
    ap.add_argument("--retry-sleep", type=int, default=45)
    args = ap.parse_args()

    books = [b.strip() for b in args.books.split(",") if b.strip()]
    accts = [a.strip() for a in args.accounts.split(",") if a.strip()]
    acct_i = 0

    for bk in books:
        target = count_book_lessons(bk)
        if target <= 0:
            print(f"[SKIP] Book {bk}: 0 lessons found", flush=True)
            continue
        for rnd in range(1, args.max_rounds + 1):
            have = count_drive_mp3s(bk)
            sync_book_audio_from_drive(bk)
            print(f"[{time.strftime('%H:%M:%S')}] === Book {bk}: {have}/{target} MP3s on Drive (round {rnd}) ===", flush=True)
            if have >= target:
                print(f"[DONE] Book {bk} COMPLETE ({have}/{target} MP3s)!", flush=True)
                break
            acct = accts[acct_i % len(accts)]
            acct_i += 1
            r = subprocess.run([sys.executable, str(WORKER), "--book", bk, "--account", acct, "--gpu", args.gpu])
            if r.returncode != 0:
                print(f"[{time.strftime('%H:%M:%S')}] Worker exited rc={r.returncode} on {acct}; rotating after {args.retry_sleep}s...", flush=True)
                time.sleep(args.retry_sleep)
        sync_book_audio_from_drive(bk)
    print("MARATHON_COMPLETE_SENTINEL", flush=True)


if __name__ == "__main__":
    main()
