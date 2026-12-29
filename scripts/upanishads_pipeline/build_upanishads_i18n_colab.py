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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", default="", help="Comma-separated book keys (e.g. 301,302,...)")
    ap.add_argument("--acct", default="")
    args = ap.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    if args.keys:
        keys = [k.strip() for k in args.keys.split(",") if k.strip()]
    else:
        keys = [
            b["key"] for b in manifest["books"]
            if (REPO / "data" / "books" / f"book{b['key']}.json").exists()
            and not (REPO / "data" / "books" / "i18n" / "en" / f"book{b['key']}.json.gz").exists()
        ]
    if not keys:
        print("All completed Upanishad books already have 4-language overlays!")
        return

    all_strings: set[str] = set()
    per_book: dict[str, set[str]] = {}
    for k in keys:
        bp = REPO / "data" / "books" / f"book{k}.json"
        if not bp.exists():
            continue
        strs = bw.collect_book_strings(json.loads(bp.read_text(encoding="utf-8")))
        per_book[k] = strs
        all_strings.update(strs)

    sorted_strings = sorted(all_strings)
    work_dir = Path(f"/tmp/upanishad_i18n_{keys[0]}_{keys[-1]}")
    work_dir.mkdir(parents=True, exist_ok=True)
    in_json = work_dir / "ta_strings.json"
    in_json.write_text(json.dumps(sorted_strings, ensure_ascii=False), encoding="utf-8")
    print(f"[Upanishad i18n] Collected {len(sorted_strings):,} unique Tamil strings across {len(per_book)} books", flush=True)

    for vm_try in range(1, 5):
        acct = sid = None
        for poll in range(1, 121):
            try:
                acct, sid = bw.pick_and_provision_gpu(args.acct)
                break
            except RuntimeError:
                print(f"[Upanishad i18n] All 7 Colab GPUs busy (poll #{poll}); waiting 45s for next slot...", flush=True)
                time.sleep(45)
        if not sid:
            raise RuntimeError("Timed out waiting for a Colab GPU slot")
        try:
            for src_p, dst_p in [(bw.HF_SCRIPT, "/content/colab_translate_hf.py"), (in_json, "/content/ta_strings.json")]:
                cmd, env = bw.colab_cmd(acct, ["upload", "-s", sid, str(src_p), dst_p])
                subprocess.run(cmd, env=env, check=True)
            time.sleep(3)
            remote_py = (
                "import subprocess, sys, threading, time\n"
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
                    with gzip.open(lang_dir / f"book{k}.json.gz", "wt", encoding="utf-8", compresslevel=9) as gz:
                        json.dump(overlay, gz, ensure_ascii=False, separators=(",", ":"))
                out_local.unlink(missing_ok=True)
                print(f"[OK] Wrote {len(per_book)} {lang} overlays!", flush=True)
            return
        except Exception as e:
            print(f"[Upanishad i18n WARN] VM attempt {vm_try}/4 failed on {acct}/{sid}: {e}", flush=True)
            if vm_try == 4:
                raise
            time.sleep(20)
        finally:
            cmd, env = bw.colab_cmd(acct, ["stop", "-s", sid])
            subprocess.run(cmd, env=env, check=False)


if __name__ == "__main__":
    main()
