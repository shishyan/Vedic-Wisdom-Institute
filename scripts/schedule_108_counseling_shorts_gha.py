#!/usr/bin/env python3
"""
GitHub Actions Cloud Scheduler for the 108 @karmicgenie Vedic Counseling Shorts.
- Enforces strictly MAX 2 Shorts scheduled per calendar day (14:30 UTC & 22:30 UTC via YouTube publishAt).
- Pulls each pending ~11 MB Short MP4 on demand from Google Drive (`gdrive:KarmicGenie/108_Vedic_Counseling_Shorts/`).
- Backfills @karmicgenie Wisdom Shorts playlist (`PLB4tSmh3p9M8`) for all 108 Shorts.
- Updates `data/counseling_videos.json` in place so GitHub Actions commits & deploys straight to gurukuladesam.org.
- Exits cleanly with 0 as a no-op once all 108 Shorts are scheduled and playlisted.
"""
import argparse
from datetime import datetime, timedelta, timezone
import json
import os
from pathlib import Path
import subprocess
import tempfile

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError
from googleapiclient.http import MediaFileUpload

REPO_DIR = Path(__file__).resolve().parent.parent
MANIFEST = REPO_DIR / "data/counseling_videos.json"
DRIVE_SHORTS_DIR = "gdrive:KarmicGenie/108_Vedic_Counseling_Shorts"
SHORTS_PLAYLIST = "PLB4tSmh3p9M8"
SLOTS_UTC = [(14, 30), (22, 30)]  # strictly max 2 per calendar day


def build_yt_client(token_path: str):
    creds = Credentials.from_authorized_user_file(token_path)
    if creds.expired and creds.refresh_token:
        creds.refresh(Request())
    return build("youtube", "v3", credentials=creds)


def next_available_slot(used_by_day: dict, preferred_iso: str) -> str:
    now_plus = datetime.now(timezone.utc) + timedelta(minutes=30)
    try:
        dt = datetime.fromisoformat(preferred_iso.replace("Z", "+00:00"))
    except Exception:
        dt = now_plus
    day_cursor = max(dt.date(), now_plus.date())
    while True:
        day_str = day_cursor.isoformat()
        used_times = used_by_day.get(day_str, set())
        if len(used_times) < 2:
            for hh, mm in SLOTS_UTC:
                cand = datetime(day_cursor.year, day_cursor.month, day_cursor.day, hh, mm, 0, tzinfo=timezone.utc)
                iso = cand.strftime("%Y-%m-%dT%H:%M:%SZ")
                if cand >= now_plus and iso not in used_times:
                    used_by_day.setdefault(day_str, set()).add(iso)
                    return iso
        day_cursor += timedelta(days=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--token-path", default=os.environ.get("KARMICGENIE_TOKEN_PATH", "/tmp/token_karmicgenie.json"))
    ap.add_argument("--max-uploads", type=int, default=40)
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    vids = manifest.get("videos", {})

    pending_upload = [
        (int(v.get("num", 999)), slug, v)
        for slug, v in vids.items()
        if not v.get("short_youtube_id")
    ]
    pending_upload.sort()

    pending_pl = [
        (int(v.get("num", 999)), slug, v)
        for slug, v in vids.items()
        if v.get("short_youtube_id") and not v.get("short_in_playlist")
    ]
    pending_pl.sort()

    print(f"[status] Total=108 | Scheduled={108 - len(pending_upload)}/108 | PendingUpload={len(pending_upload)} | PendingPlaylist={len(pending_pl)}", flush=True)
    if not pending_upload and not pending_pl:
        print("ALL_108_SHORTS_SCHEDULED_AND_PLAYLISTED — nothing to do!", flush=True)
        return 0

    yt = build_yt_client(args.token_path)
    print("[auth] OAuth token loaded & refreshed OK!", flush=True)
    try:
        ch = yt.channels().list(part="snippet", mine=True).execute()
        ch_title = ch["items"][0]["snippet"]["title"] if ch.get("items") else "unknown"
        ch_id = ch["items"][0]["id"] if ch.get("items") else "unknown"
        print(f"[auth] Authenticated channel: {ch_title} ({ch_id})", flush=True)
    except HttpError as ce:
        print(f"[auth] channels.list skipped ({str(ce)[:120]}) — proceeding with valid OAuth token.", flush=True)

    if args.dry_run:
        # Verify rclone can see the first pending MP4 on Google Drive
        if pending_upload:
            test_slug = pending_upload[0][1]
            r = subprocess.run(["rclone", "ls", f"{DRIVE_SHORTS_DIR}/{test_slug}_short.mp4"], capture_output=True, text=True)
            print(f"[dry-run] rclone check {test_slug}_short.mp4 -> rc={r.returncode} out={r.stdout.strip()} err={r.stderr.strip()[:200]}", flush=True)
            assert r.returncode == 0 and test_slug in r.stdout, "rclone Drive check failed!"
        print("DRY_RUN_VERIFIED_OK", flush=True)
        return 0

    # Track occupied dates (strictly max 2 Shorts per calendar day!)
    used_by_day = {}
    for slug, meta in vids.items():
        if meta.get("short_youtube_id") and meta.get("short_publish_at"):
            d = meta["short_publish_at"][:10]
            used_by_day.setdefault(d, set()).add(meta["short_publish_at"])

    # 1. Upload & schedule pending Shorts FIRST (uses fresh daily quota for scheduling priority)
    uploaded = 0
    with tempfile.TemporaryDirectory() as tmpd:
        for num, slug, meta in pending_upload:
            if uploaded >= args.max_uploads:
                break
            remote_mp4 = f"{DRIVE_SHORTS_DIR}/{slug}_short.mp4"
            local_mp4 = Path(tmpd) / f"{slug}_short.mp4"
            dl = subprocess.run(["rclone", "copyto", remote_mp4, str(local_mp4)], capture_output=True, text=True)
            if dl.returncode != 0 or not local_mp4.exists() or local_mp4.stat().st_size < 200_000:
                print(f"  [skip] Drive download failed for {slug}: {dl.stderr[:180]}", flush=True)
                continue

            title_raw = str(meta.get("title_en") or slug).split(":")[0].strip()
            short_title = f"{title_raw} | Vedic Counseling #{num:03d} #Shorts"
            if len(short_title) > 98:
                short_title = f"{title_raw[:68].rsplit(' ', 1)[0]} | Vedic Counseling #Shorts"

            full_url = meta.get("full_url") or f"https://youtu.be/{meta.get('full_youtube_id', '')}"
            course_url = f"https://gurukuladesam.org/courses/{slug}/"
            desc = (
                f"Watch the FULL 25-Minute Guided Counseling Film: {full_url}\n"
                f"Free Interactive 6-Session Guide & AI Vedic Counselor: {course_url}\n"
                f"Explore all 108 Vedic Counseling Programs: https://gurukuladesam.org/counseling/\n\n"
                f"Episode #{num:03d} — {meta.get('title_en', title_raw)}\n"
                f"Full 108-Film Playlist: https://www.youtube.com/playlist?list=PLBGyWvX3-UmI\n\n"
                f"#Shorts #VedicCounseling #KarmicGenie #GuruKulaDesam #Dharma #InnerPeace #Mindfulness #SelfMastery"
            )

            pub_iso = next_available_slot(used_by_day, meta.get("short_publish_at") or "")
            body = {
                "snippet": {
                    "title": short_title,
                    "description": desc,
                    "tags": ["Shorts", "Vedic Counseling", "Karmic Genie", "Guru Kula Desam", "Dharma", "Mindfulness", "Inner Peace", "Mental Clarity"],
                    "categoryId": "27",
                    "defaultLanguage": "en",
                    "defaultAudioLanguage": "en",
                },
                "status": {
                    "privacyStatus": "private",
                    "publishAt": pub_iso,
                    "selfDeclaredMadeForKids": False,
                },
            }
            print(f"Scheduling Short #{num:03d} {slug} -> publishAt={pub_iso}...", flush=True)
            try:
                media = MediaFileUpload(str(local_mp4), mimetype="video/mp4", resumable=True, chunksize=4 * 1024 * 1024)
                req = yt.videos().insert(part="snippet,status", body=body, media_body=media)
                resp = None
                while resp is None:
                    _, resp = req.next_chunk()
                sid = resp["id"]
                meta["short_youtube_id"] = sid
                meta["short_url"] = f"https://youtube.com/shorts/{sid}"
                meta["short_publish_at"] = pub_iso
                manifest["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
                MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
                print(f"  [SCHEDULED] https://youtube.com/shorts/{sid} (auto-publishes {pub_iso})", flush=True)
                uploaded += 1
            except HttpError as e:
                err_s = str(e)
                print(f"  [API STOP] {err_s[:220]}", flush=True)
                if any(k in err_s for k in ("quotaExceeded", "uploadLimitExceeded", "429", "403")):
                    break
            finally:
                local_mp4.unlink(missing_ok=True)

    # 2. Backfill playlist PLB4tSmh3p9M8 for all scheduled Shorts not yet in playlist
    pl_added = 0
    for slug, meta in sorted(vids.items(), key=lambda kv: int(kv[1].get("num", 999))):
        sid = meta.get("short_youtube_id")
        if sid and not meta.get("short_in_playlist"):
            try:
                yt.playlistItems().insert(
                    part="snippet",
                    body={"snippet": {"playlistId": SHORTS_PLAYLIST, "resourceId": {"kind": "youtube#video", "videoId": sid}}},
                ).execute()
                meta["short_in_playlist"] = True
                MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
                pl_added += 1
            except HttpError as pe:
                print(f"  [playlist backfill stop] {str(pe)[:160]}", flush=True)
                break

    total_sched = sum(1 for v in vids.values() if v.get("short_youtube_id"))
    total_pl = sum(1 for v in vids.values() if v.get("short_in_playlist"))
    print(f"GHA_SHORTS_DONE: newly_scheduled={uploaded} | playlist_backfilled={pl_added} | total_scheduled={total_sched}/108 | in_playlist={total_pl}/108", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
