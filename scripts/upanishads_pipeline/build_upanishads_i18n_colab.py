#!/usr/bin/env python3
"""Build 4-language (EN, HI, TE) hash-keyed Web Reader overlays for completed Upanishad books (book301–book500)
by reusing the proven Colab GPU NLLB-200 translator in scripts/sacred_lives_pipeline/build_wave_i18n_colab.py.
"""
from __future__ import annotations

import argparse
import gzip
import json
import subprocess
import sys
import time
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MANIFEST_PATH = REPO / "data" / "upanishads_200_manifest.json"
sys.path.insert(0, str(REPO / "scripts" / "sacred_lives_pipeline"))
import build_wave_i18n_colab as bw


def _git_push_chunk(chunk_keys: list[str]) -> None:
    files = []
    for lang in ("en", "hi", "te"):
        for k in chunk_keys:
            p = REPO / "data" / "books" / "i18n" / lang / f"book{k}.json.gz"
            if p.exists():
                files.append(str(p.relative_to(REPO)))
    if not files:
        return
    subprocess.run(["git", "-C", str(REPO), "add", *files], check=True)
    msg = f"Publish 4-language (EN/HI/TE) overlays for Upanishads book{chunk_keys[0]}-{chunk_keys[-1]}"
    r = subprocess.run(["git", "-C", str(REPO), "commit", "-m", msg], capture_output=True, text=True)
    if r.returncode != 0 and "nothing to commit" not in (r.stdout + r.stderr).lower():
        raise RuntimeError(f"git commit failed: {r.stdout}\n{r.stderr}")
    for attempt in range(1, 5):
        subprocess.run(["git", "-C", str(REPO), "fetch", "origin"], check=True)
        subprocess.run(["git", "-C", str(REPO), "merge", "origin/main", "--no-edit"], check=True)
        p = subprocess.run(["git", "-C", str(REPO), "push", "origin", "main"], capture_output=True, text=True)
        if p.returncode == 0:
            break
        if attempt == 4:
            raise RuntimeError(f"git push failed: {p.stdout}\n{p.stderr}")
        time.sleep(5)
    print(f"[GIT OK] Pushed 4-language overlays for book{chunk_keys[0]}-book{chunk_keys[-1]}", flush=True)


def _translate_chunk_on_vm(acct: str, sid: str, chunk_keys: list[str], upload_script: bool) -> None:
    all_strings: set[str] = set()
    per_book: dict[str, set[str]] = {}
    for k in chunk_keys:
        bp = REPO / "data" / "books" / f"book{k}.json"
        if not bp.exists():
            continue
        strs = bw.collect_book_strings(json.loads(bp.read_text(encoding="utf-8")))
        per_book[k] = strs
        all_strings.update(strs)
    if not per_book:
        return

    sorted_strings = sorted(all_strings)
    work_dir = Path(f"/tmp/upanishad_i18n_{chunk_keys[0]}_{chunk_keys[-1]}")
    work_dir.mkdir(parents=True, exist_ok=True)
    in_json = work_dir / "ta_strings.json"
    in_json.write_text(json.dumps(sorted_strings, ensure_ascii=False), encoding="utf-8")
    print(f"[Upanishad i18n] Chunk book{chunk_keys[0]}..{chunk_keys[-1]}: {len(sorted_strings):,} unique Tamil strings across {len(per_book)} books on {acct}/{sid}", flush=True)

    uploads = [(in_json, "/content/ta_strings.json")]
    if upload_script:
        uploads.insert(0, (bw.HF_SCRIPT, "/content/colab_translate_hf.py"))
    for src_p, dst_p in uploads:
        cmd, env = bw.colab_cmd(acct, ["upload", "-s", sid, str(src_p), dst_p])
        subprocess.run(cmd, env=env, check=True)
    time.sleep(3)

    remote_py = (
        "import os, subprocess, sys, threading, time\n"
        "for f in ('/content/out_en.json', '/content/out_hi.json', '/content/out_te.json'):\n"
        "    if os.path.exists(f): os.remove(f)\n"
        "stop_hb = threading.Event()\n"
        "def hb():\n"
        "    t0 = time.time()\n"
        "    while not stop_hb.wait(10): print(f'[heartbeat {int(time.time()-t0)}s]', flush=True)\n"
        "threading.Thread(target=hb, daemon=True).start()\n"
        "try:\n"
        "    p = subprocess.Popen([\n"
        "        sys.executable, '-u', '/content/colab_translate_hf.py',\n"
        "        '--input', '/content/ta_strings.json', '--out-dir', '/content',\n"
        "        '--model', 'facebook/nllb-200-distilled-600M', '--src', 'tam_Taml',\n"
        "        '--targets', 'en:eng_Latn,hi:hin_Deva,te:tel_Telu', '--batch-size', '128'\n"
        "    ], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)\n"
        "    for ln in p.stdout: print(ln, end='', flush=True)\n"
        "    rc = p.wait()\n"
        "    if rc != 0: raise RuntimeError(f'rc={rc}')\n"
        "finally: stop_hb.set()\n"
        "print('UPANISHAD_I18N_DONE', flush=True)\n"
    )
    rp = work_dir / "run_tr.py"
    rp.write_text(remote_py, encoding="utf-8")
    cmd, env = bw.colab_cmd(acct, ["exec", "-s", sid, "--timeout", "0", "-f", str(rp)])
    subprocess.run(cmd, env=env, check=True)

    for lang in ("en", "hi", "te"):
        out_local = work_dir / f"out_{lang}.json"
        cmd, env = bw.colab_cmd(acct, ["download", "-s", sid, f"/content/out_{lang}.json", str(out_local)])
        subprocess.run(cmd, env=env, check=True)
        tmap = json.loads(out_local.read_text(encoding="utf-8"))
        lang_dir = REPO / "data" / "books" / "i18n" / lang
        lang_dir.mkdir(parents=True, exist_ok=True)
        for k, strs in per_book.items():
            overlay = {bw.hash_prose_key(s): tmap[s] for s in strs if s in tmap}
            pct = 100.0 * len(overlay) / max(1, len(strs))
            if pct < 98.0:
                raise RuntimeError(f"Low coverage on book{k} {lang}: {pct:.1f}%")
            with gzip.open(lang_dir / f"book{k}.json.gz", "wt", encoding="utf-8", compresslevel=9) as gz:
                json.dump(overlay, gz, ensure_ascii=False, separators=(",", ":"))
        out_local.unlink(missing_ok=True)
        print(f"[OK] Wrote {len(per_book)} {lang} overlays ({chunk_keys[0]}..{chunk_keys[-1]})!", flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", default="", help="Comma-separated book keys (e.g. 301,302,...)")
    ap.add_argument("--acct", default="")
    ap.add_argument("--reuse-session", default="", help="Optional warm Colab session as acct:sid (e.g. shishyan:5333fa)")
    ap.add_argument("--chunk-size", type=int, default=6, help="Books per GPU translation chunk")
    ap.add_argument("--push-git", action="store_true", help="Commit and push each chunk after completion")
    args = ap.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    def find_pending() -> list[str]:
        if args.keys:
            base = [k.strip() for k in args.keys.split(",") if k.strip()]
        else:
            base = [b["key"] for b in manifest["books"]]
        return [
            k for k in base
            if (REPO / "data" / "books" / f"book{k}.json").exists()
            and not (REPO / "data" / "books" / "i18n" / "en" / f"book{k}.json.gz").exists()
        ]

    pending_all = find_pending()
    if not pending_all:
        print("All completed Upanishad books already have 4-language overlays!")
        return

    acct = sid = None
    vm_primed = False
    if args.reuse_session and ":" in args.reuse_session:
        acct, sid = args.reuse_session.split(":", 1)
        vm_primed = True
        print(f"[Upanishad i18n] Reusing warm GPU session {acct}/{sid} (currently {len(pending_all)} books pending)", flush=True)

    chunk_num = 0
    try:
        while True:
            pending_all = find_pending()
            if not pending_all:
                print("[Upanishad i18n] All currently available completed Upanishad books are translated!", flush=True)
                break
            pending = pending_all[: args.chunk_size]
            chunk_num += 1
            for vm_try in range(1, 5):
                if not sid:
                    for poll in range(1, 121):
                        try:
                            acct, sid = bw.pick_and_provision_gpu(args.acct)
                            vm_primed = False
                            break
                        except RuntimeError:
                            print(f"[Upanishad i18n] All 7 Colab GPUs busy (poll #{poll}); waiting 45s...", flush=True)
                            time.sleep(45)
                    if not sid:
                        raise RuntimeError("Timed out waiting for a Colab GPU slot")
                try:
                    _translate_chunk_on_vm(acct, sid, pending, upload_script=(not vm_primed))
                    vm_primed = True
                    if args.push_git:
                        _git_push_chunk(pending)
                    break
                except Exception as e:
                    print(f"[Upanishad i18n WARN] Chunk #{chunk_num} ({pending[0]}..{pending[-1]}) attempt {vm_try}/4 failed on {acct}/{sid}: {e}", flush=True)
                    if acct and sid:
                        cmd, env = bw.colab_cmd(acct, ["stop", "-s", sid])
                        subprocess.run(cmd, env=env, check=False)
                    acct = sid = None
                    vm_primed = False
                    if vm_try == 4:
                        raise
                    time.sleep(20)
    finally:
        if acct and sid:
            print(f"[Upanishad i18n] Stopping GPU session {acct}/{sid} cleanly...", flush=True)
            cmd, env = bw.colab_cmd(acct, ["stop", "-s", sid])
            subprocess.run(cmd, env=env, check=False)


if __name__ == "__main__":
    main()
