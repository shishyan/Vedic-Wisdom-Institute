#!/usr/bin/env python3
"""
3-VM Parallel Multi-Epic Colab Batch Orchestrator for All 24 Purana & Itihasa Books
===================================================================================
- Uses ONLY the 3 $0 Free-Tier Colab accounts (influenzian, karmicgenie, lotusnaga)
  by default (never disturbs pre-existing paid sessions!).
- Spins up 1 Colab VM per account (3 concurrent VMs total), uploads worker + registry +
  pd_editions + all manifests ONCE per VM, streams ALL verified public-domain editions
  with unlimited sharding (`--max-shards 0`), downloads one tarball per VM, extracts into
  `data/puranas/<slug>/`, links `extended_shards` into local `ch_NNN.json` files so
  `puranas/reader.html` discovers them immediately, updates `data/puranas/catalog.json`,
  and syncs to `gdrive:GuruKulaDesam/Purana_Encyclopedia_Shards/`.
- Strict Zero-HDD Policy: SSD + Google Drive only.
"""
from __future__ import annotations

import concurrent.futures
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
PURANAS_DIR = REPO / "data" / "puranas"
WORKER_SCRIPT = REPO / "scripts" / "purana_encyclopedia_pipeline" / "colab_expand_purana_chapters.py"
COLAB_BIN = Path("/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab")
COLAB_ACCOUNTS_DIR = Path.home() / ".config" / "colab-cli" / "accounts"
GDRIVE_REMOTE = "gdrive:GuruKulaDesam/Purana_Encyclopedia_Shards"

BOOK_TO_REG = {
    "valmiki-kamba-ramayana": "ramayana-unabridged",
    "vyasa-mahabharata-18-parvas": "mahabharata-unabridged",
    "srimad-devi-bhagavata-mahapurana": "devi-bhagavata-mahapurana",
    "periya-puranam-thiruvilaiyadal": "periya-puranam",
}

ACCOUNTS = ["influenzian", "karmicgenie", "lotusnaga"]


def colab_sh(base_cmd: list[str], session_id: str, env: dict[str, str], shell_cmd: str, timeout: int = 120) -> str:
    code = (
        "import subprocess\n"
        f"r = subprocess.run({shell_cmd!r}, shell=True, capture_output=True, text=True)\n"
        "print(r.stdout)\nprint(r.stderr)\nprint('__RC__=%d' % r.returncode)\n"
    )
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as fh:
        fh.write(code)
        fp = fh.name
    try:
        res = subprocess.run(
            base_cmd + ["exec", "-s", session_id, "-f", fp, "--timeout", str(timeout)],
            capture_output=True, text=True, env=env,
        )
    finally:
        try:
            os.unlink(fp)
        except OSError:
            pass
    return res.stdout + res.stderr


def run_batch_on_account(acct: str, slugs: list[str]) -> dict:
    adc = COLAB_ACCOUNTS_DIR / f"{acct}_adc.json"
    cfg = COLAB_ACCOUNTS_DIR / f"{acct}_sessions.json"
    env = dict(os.environ, GOOGLE_APPLICATION_CREDENTIALS=str(adc))
    base_cmd = [str(COLAB_BIN), "--auth", "adc", "--config", str(cfg)]

    print(f"[{acct}] Provisioning Colab VM for {len(slugs)} epics: {slugs}", flush=True)
    res = subprocess.run(base_cmd + ["new"], capture_output=True, text=True, env=env)
    m = re.search(r"Creating session '([0-9a-f]+)'", res.stdout + res.stderr)
    if res.returncode != 0 or not m:
        raise RuntimeError(f"[{acct}] Failed to provision VM:\n{res.stdout}\n{res.stderr}")
    sid = m.group(1)
    print(f"[{acct}] Session {sid} READY.", flush=True)

    try:
        # Pack all manifests for this batch into one tiny tar to avoid N separate upload calls
        man_tar = Path(f"/tmp/manifests_{acct}.tar.gz")
        man_files = [f"{s}/manifest.json" for s in slugs if (PURANAS_DIR / s / "manifest.json").exists()]
        subprocess.run(["tar", "-czf", str(man_tar), "-C", str(PURANAS_DIR)] + man_files, check=True)

        # Upload worker, registry, pd_editions, and manifests tarball
        for src, dst in [
            (WORKER_SCRIPT, "/content/colab_expand_purana_chapters.py"),
            (PURANAS_DIR / "sources_registry.json", "/content/sources_registry.json"),
            (PURANAS_DIR / "pd_editions.json", "/content/pd_editions.json"),
            (man_tar, f"/content/manifests_{acct}.tar.gz"),
        ]:
            subprocess.run(base_cmd + ["upload", "-s", sid, str(src), dst], check=True, env=env)
        man_tar.unlink(missing_ok=True)
        time.sleep(3)

        # Build remote batch runner script
        slugs_str = " ".join(slugs)
        remote_script = f"""set -u
mkdir -p /content/puranas_out /content/purana_work
tar -xzf /content/manifests_{acct}.tar.gz -C /content/puranas_out
OK=0
FAIL=0
for S in {slugs_str}; do
  echo "=== EXPANDING $S ==="
  if python3 /content/colab_expand_purana_chapters.py --worker \\
      --epic "$S" --registry /content/sources_registry.json \\
      --out-dir /content/puranas_out --work-dir /content/purana_work \\
      --episodes-per-shard 10 --max-shards 0; then
    OK=$((OK+1))
  else
    echo "WARN: $S failed"
    FAIL=$((FAIL+1))
  fi
done
tar -czf /content/batch_{acct}.tar.gz -C /content/puranas_out {slugs_str}
echo "__BATCH_DONE__ ok=$OK fail=$FAIL"
"""
        runner_local = Path(f"/tmp/run_batch_{acct}.sh")
        runner_local.write_text(remote_script, encoding="utf-8")
        subprocess.run(base_cmd + ["upload", "-s", sid, str(runner_local), f"/content/run_batch_{acct}.sh"], check=True, env=env)
        runner_local.unlink(missing_ok=True)
        time.sleep(2)

        # Launch detached on Colab and poll every 25s
        colab_sh(base_cmd, sid, env, f"nohup bash /content/run_batch_{acct}.sh > /content/batch.log 2>&1 &")
        deadline = time.time() + 3 * 3600
        last_line = ""
        while time.time() < deadline:
            time.sleep(25)
            out = colab_sh(base_cmd, sid, env, "tail -n 15 /content/batch.log", timeout=60)
            lines = [ln.strip() for ln in out.splitlines() if ln.strip() and not ln.startswith("[colab]") and not ln.startswith("__RC__")]
            if lines and lines[-1] != last_line:
                last_line = lines[-1]
                print(f"[{acct}/{sid}] {last_line[:140]}", flush=True)
            if "__BATCH_DONE__" in out:
                break

        # Download batch tarball
        out_tar = Path(f"/tmp/batch_{acct}.tar.gz")
        subprocess.run(base_cmd + ["download", "-s", sid, f"/content/batch_{acct}.tar.gz", str(out_tar)], check=True, env=env)
        subprocess.run(["tar", "-xzf", str(out_tar), "-C", str(PURANAS_DIR)], check=True)
        size_mb = out_tar.stat().st_size / (1024 * 1024)
        out_tar.unlink(missing_ok=True)
        print(f"[{acct}] Downloaded & extracted {size_mb:.1f} MB into {PURANAS_DIR}", flush=True)
        return {"account": acct, "slugs": slugs, "status": "ok", "size_mb": round(size_mb, 2)}
    finally:
        print(f"[{acct}] Stopping session {sid} ...", flush=True)
        subprocess.run(base_cmd + ["stop", "-s", sid], check=False, env=env)


def link_shards_and_update_catalog() -> dict:
    """Link extended_shards from manifest.json into local ch_NNN.json and update catalog.json."""
    cat_path = PURANAS_DIR / "catalog.json"
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    tot_ext_shards = 0
    tot_ext_episodes = 0
    tot_ext_pages = 0
    epics_expanded = 0

    for ep in cat["epics"]:
        slug = ep["slug"]
        edir = PURANAS_DIR / slug
        mpath = edir / "manifest.json"
        if not mpath.exists():
            continue
        man = json.loads(mpath.read_text(encoding="utf-8"))
        exp = man.get("expansion_status", {})
        ext_list = exp.get("extended_shards", [])
        if not ext_list:
            continue

        epics_expanded += 1
        by_ch: dict[int, list[str]] = {}
        for item in ext_list:
            by_ch.setdefault(int(item["chapter_num"]), []).append(item["shard_file"])

        # Clear stale extended_shards and write exact current set into each ch_NNN.json
        for ch_file in sorted(edir.glob("ch_[0-9][0-9][0-9].json")):
            ch_num = int(ch_file.stem.split("_")[1])
            cdata = json.loads(ch_file.read_text(encoding="utf-8"))
            s_files = sorted(set(by_ch.get(ch_num, [])))
            if s_files:
                cdata["extended_shards"] = s_files
            else:
                cdata.pop("extended_shards", None)
            ch_file.write_text(json.dumps(cdata, ensure_ascii=False, indent=2), encoding="utf-8")

        sc = len(ext_list)
        ec = int(exp.get("extended_episodes_total", 0))
        pg = int(exp.get("extended_pages_total", 0))
        ep["extended_shards_count"] = sc
        ep["extended_episodes_count"] = ec
        ep["extended_pages_added"] = pg
        ep["estimated_pages"] = max(int(ep.get("estimated_pages", 0)), pg + int(ep.get("stories_count", 0)) * 2)
        tot_ext_shards += sc
        tot_ext_episodes += ec
        tot_ext_pages += pg

    cat["extended_shards_total"] = tot_ext_shards
    cat["extended_episodes_total"] = tot_ext_episodes
    cat["extended_pages_total"] = tot_ext_pages
    cat["epics_expanded"] = epics_expanded
    cat["last_colab_expansion"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "epics_expanded": epics_expanded,
        "extended_shards_total": tot_ext_shards,
        "extended_episodes_total": tot_ext_episodes,
        "extended_pages_total": tot_ext_pages,
    }


def main() -> None:
    cat = json.loads((PURANAS_DIR / "catalog.json").read_text(encoding="utf-8"))
    pd = json.loads((PURANAS_DIR / "pd_editions.json").read_text(encoding="utf-8"))

    ready_slugs = []
    skipped_slugs = []
    for ep in cat["epics"]:
        s = ep["slug"]
        r = BOOK_TO_REG.get(s, s)
        if pd.get(r) or pd.get(s):
            ready_slugs.append(s)
        else:
            skipped_slugs.append(s)

    print(f"Dispatching {len(ready_slugs)} epics across {len(ACCOUNTS)} free Colab VMs (skipped {len(skipped_slugs)}: {skipped_slugs})", flush=True)

    # Round-robin split across the 3 free accounts
    buckets: dict[str, list[str]] = {a: [] for a in ACCOUNTS}
    for idx, slug in enumerate(ready_slugs):
        buckets[ACCOUNTS[idx % len(ACCOUNTS)]].append(slug)

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(ACCOUNTS)) as ex:
        futs = [ex.submit(run_batch_on_account, a, buckets[a]) for a in ACCOUNTS if buckets[a]]
        for f in concurrent.futures.as_completed(futs):
            results.append(f.result())

    stats = link_shards_and_update_catalog()
    print(f"[LINK & CATALOG UPDATED] {json.dumps(stats)}", flush=True)

    print(f"[GDRIVE SYNC] rclone copy {PURANAS_DIR} -> {GDRIVE_REMOTE}", flush=True)
    subprocess.run(
        ["rclone", "copy", str(PURANAS_DIR), GDRIVE_REMOTE, "--include", "*/ch_*_p*.json", "--include", "*/manifest.json", "--include", "catalog.json", "--transfers", "16"],
        check=False,
    )
    print(f"__ALL_PURANAS_COLAB_COMPLETE__ {json.dumps({'batches': results, 'stats': stats})}", flush=True)


if __name__ == "__main__":
    main()
