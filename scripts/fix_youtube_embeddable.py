#!/usr/bin/env python3
"""
Enable YouTube Embedding (status.embeddable = True) across Guru Kula Desam channels
(@guru-kula-desam, @karmicgenie, @influenzian) and clear embeddable=false flags
in data/media_vault.json automatically.

Usage:
  python3 scripts/fix_youtube_embeddable.py
"""
import argparse
import json
import subprocess
from pathlib import Path
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

SITE_ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MEDIA_VAULT = SITE_ROOT / "data/media_vault.json"
CRED_DIR = Path("/home/shishyan/GitHub/GuruKulaDesam/data/credentials")

CHANNEL_MAP = {
    "gkd": "UCPqB1A_WzpLJec6q69BOO3Q",
    "karmicgenie": "UCmixCKV4uTv3wIp634IRLXg",
    "influenzian": "UCcJFqC7z0f-ARNcJadKiKpQ",
}


def load_channel_clients() -> dict[str, list]:
    clients = {cid: [] for cid in CHANNEL_MAP.values()}
    seen_pairs = set()
    for p in sorted(CRED_DIR.rglob("*.json")):
        if "secret" in p.name.lower() or "quota" in p.name.lower():
            continue
        try:
            raw = json.loads(p.read_text(encoding="utf-8"))
            if "refresh_token" not in raw:
                continue
            c = Credentials.from_authorized_user_file(str(p))
            if c.expired and c.refresh_token:
                c.refresh(Request())
                p.write_text(c.to_json(), encoding="utf-8")
            svc = build("youtube", "v3", credentials=c, cache_discovery=False)
            r = svc.channels().list(part="id", mine=True).execute()
            items = r.get("items") or []
            if not items:
                continue
            cid = items[0]["id"]
            key = (cid, raw.get("client_id", ""))
            if cid in clients and key not in seen_pairs:
                seen_pairs.add(key)
                clients[cid].append((p.name, svc))
        except Exception:
            continue
    return clients


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--push", action="store_true", help="Commit and push updated data/media_vault.json to origin/main")
    args = ap.parse_args()

    mv = json.loads(MEDIA_VAULT.read_text(encoding="utf-8"))
    by_ch = {cid: set() for cid in CHANNEL_MAP.values()}
    for pl in mv.get("playlists", []):
        cid = CHANNEL_MAP.get(pl.get("channel", ""))
        if not cid:
            continue
        for it in pl.get("items", []):
            if it.get("embeddable") is False and it.get("yt_id"):
                by_ch[cid].add(it["yt_id"])

    clients = load_channel_clients()
    fixed_ids = set()

    for cid, vids in by_ch.items():
        if not vids:
            continue
        toks = clients.get(cid) or []
        print(f"Channel {cid}: {len(vids)} non-embeddable videos | {len(toks)} OAuth projects available")
        vlist = sorted(vids)
        idx = 0
        for tname, svc in toks:
            while idx < len(vlist):
                vid = vlist[idx]
                try:
                    cur = svc.videos().list(part="status", id=vid).execute()
                    items = cur.get("items") or []
                    if not items:
                        idx += 1
                        continue
                    st = items[0]["status"]
                    if st.get("embeddable", False):
                        fixed_ids.add(vid)
                        idx += 1
                        continue
                    body = {
                        "id": vid,
                        "status": {
                            "privacyStatus": st.get("privacyStatus", "public"),
                            "embeddable": True,
                            "license": st.get("license", "youtube"),
                            "publicStatsViewable": st.get("publicStatsViewable", True),
                            "selfDeclaredMadeForKids": st.get("madeForKids", False),
                        },
                    }
                    svc.videos().update(part="status", body=body).execute()
                    fixed_ids.add(vid)
                    idx += 1
                    if len(fixed_ids) % 25 == 0:
                        print(f"  Enabled embedding on {len(fixed_ids)} videos so far ({tname})...")
                except HttpError as e:
                    if "quotaExceeded" in str(e):
                        print(f"  [{tname}] Quota reached — rotating to next project...")
                        break
                    print(f"  [WARN] {vid}: {str(e)[:120]}")
                    idx += 1

    if fixed_ids:
        for pl in mv.get("playlists", []):
            for it in pl.get("items", []):
                if it.get("yt_id") in fixed_ids:
                    it["embeddable"] = True
        MEDIA_VAULT.write_text(json.dumps(mv, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"Updated {MEDIA_VAULT}: {len(fixed_ids)} videos restored to embeddable=True!")
        if args.push:
            subprocess.run(["git", "-C", str(SITE_ROOT), "add", "data/media_vault.json"], check=False)
            if subprocess.run(["git", "-C", str(SITE_ROOT), "diff", "--cached", "--quiet"]).returncode != 0:
                subprocess.run(
                    ["git", "-C", str(SITE_ROOT), "commit", "-m", f"fix(media): enable YouTube embedding on {len(fixed_ids)} channel videos"],
                    check=False,
                )
                subprocess.run(["git", "-C", str(SITE_ROOT), "push", "origin", "main"], check=False)
    else:
        print("No videos updated this run (re-run after YouTube quota reset at 13:30 IST or bulk-enable in YouTube Studio).")


if __name__ == "__main__":
    main()
