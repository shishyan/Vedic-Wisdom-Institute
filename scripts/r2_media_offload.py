#!/usr/bin/env python3
"""
Cloudflare R2 Heavy-Media Offload & Cover Optimization Toolkit for https://gurukuladesam.org/
---------------------------------------------------------------------------------------------
Helps shrink GuruKulaDesam-University (currently 3.9 GB) to < 300 MB so GitHub Pages stays
well under its 1 GB soft limit and deploys instantaneously:

  1. --audit           : Show exact sizes of heavy asset groups (audio, diagrams, covers).
  2. --optimize-covers : Re-compress oversized JPG covers (>250 KB) in-place (zero URL changes,
                         visually lossless quality=82 progressive JPEG).
  3. --sync-r2         : Sync assets/audio & assets/diagrams to a Cloudflare R2 rclone remote
                         (e.g. `r2:gkd-media`) and generate URL-rewrite config once ready.

One-time Cloudflare R2 setup (free tier: 10 GB storage, $0 egress):
  1. Create R2 bucket `gkd-media` in Cloudflare Dashboard -> R2 -> Attach custom domain `media.gurukuladesam.org`.
  2. Run `rclone config` to add remote `r2` (type: s3, provider: Cloudflare).
  3. Run: python3 scripts/r2_media_offload.py --sync-r2 --remote r2:gkd-media
"""
from __future__ import annotations

import argparse
import subprocess
from pathlib import Path

ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
HEAVY_DIRS = ["assets/audio", "assets/diagrams", "assets/covers", "assets/badges"]


def audit() -> None:
    print("=== GURUKULADESAM.ORG HEAVY ASSETS AUDIT ===")
    grand = 0
    for rel in HEAVY_DIRS:
        d = ROOT / rel
        if not d.exists():
            continue
        files = [p for p in d.rglob("*") if p.is_file()]
        sz = sum(p.stat().st_size for p in files)
        grand += sz
        print(f"  {rel:20s}: {len(files):5d} files | {sz / 1048576:7.1f} MB")
    print(f"  {'TOTAL HEAVY ASSETS':20s}: {grand / 1048576:7.1f} MB ({grand / 1073741824:.2f} GB)")


def optimize_covers(min_kb: int = 250, dry_run: bool = False) -> None:
    from PIL import Image

    covers_dir = ROOT / "assets/covers"
    if not covers_dir.exists():
        print("No assets/covers directory.")
        return
    saved = 0
    count = 0
    for p in sorted(covers_dir.rglob("*.jpg")):
        sz = p.stat().st_size
        if sz < min_kb * 1024:
            continue
        if dry_run:
            count += 1
            continue
        tmp = p.with_suffix(".opt.jpg")
        try:
            with Image.open(p) as im:
                if im.mode not in ("RGB", "L"):
                    im = im.convert("RGB")
                if max(im.size) > 1200:
                    im.thumbnail((1200, 1200), Image.Resampling.LANCZOS)
                im.save(tmp, "JPEG", quality=82, optimize=True, progressive=True)
            new_sz = tmp.stat().st_size
            if new_sz < sz * 0.90:
                tmp.replace(p)
                saved += (sz - new_sz)
                count += 1
            else:
                tmp.unlink(missing_ok=True)
        except Exception as e:
            tmp.unlink(missing_ok=True)
            print(f"[WARN] {p.name}: {e}")
    if dry_run:
        print(f"[DRY-RUN] Found {count} JPG covers > {min_kb} KB eligible for optimization.")
    else:
        print(f"[COVERS] Optimized {count} covers in-place, saved {saved / 1048576:.1f} MB (0 broken URLs).")


def sync_r2(remote: str) -> None:
    remotes = subprocess.check_output(["rclone", "listremotes"], text=True).splitlines()
    rname = remote.split(":", 1)[0] + ":"
    if rname not in remotes:
        raise SystemExit(
            f"rclone remote '{rname}' not configured yet. Configure it via `rclone config` (type=s3, provider=Cloudflare) first."
        )
    for rel in ("assets/audio", "assets/diagrams"):
        src = ROOT / rel
        if src.exists():
            dst = f"{remote.rstrip('/')}/{rel}"
            print(f"[R2] Syncing {src} -> {dst} ...")
            subprocess.run(["rclone", "copy", str(src), dst, "--transfers", "8", "--fast-list"], check=True)
    print("[R2] Sync complete!")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit", action="store_true")
    ap.add_argument("--optimize-covers", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--sync-r2", action="store_true")
    ap.add_argument("--remote", default="r2:gkd-media")
    args = ap.parse_args()

    if args.audit or not (args.optimize_covers or args.sync_r2):
        audit()
    if args.optimize_covers:
        optimize_covers(dry_run=args.dry_run)
    if args.sync_r2:
        sync_r2(args.remote)


if __name__ == "__main__":
    main()
