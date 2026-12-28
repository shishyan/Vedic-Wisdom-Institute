#!/usr/bin/env python3
"""Parse all 133 Adhikarams (exact 1,330 Kurals) + match existing 133 Thirukkural song folders & Drive audio links.

Outputs: `/home/shishyan/GitHub/GuruKulaDesam-University/data/thirukkural_133_index.json`
Zero HDD usage.
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ASSETS_BASE = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/Assets")
CAT_BASE = ASSETS_BASE / "thirukkural-1330-categorized"
INDEX_JSON = CAT_BASE / "THIRUKKURAL_1330_INDEX.json"
MEDIA_VAULT = Path("/home/shishyan/GitHub/GuruKulaDesam-University/data/media_vault.json")
OUT_PATH = Path("/home/shishyan/GitHub/GuruKulaDesam-University/data/thirukkural_133_index.json")


def parse_kurals_from_txt(txt: str, start_num: int, end_num: int) -> list[dict]:
    """Extract exactly 10 (kural_num, line1, line2, full_ta) entries from an Adhikaram txt file."""
    # Match blocks starting with 'குறள் <num>:'
    pattern = re.compile(r"குறள்\s*(\d+)\s*:\s*\n([^\n]+)\n([^\n]+)")
    found = {}
    for m in pattern.finditer(txt):
        num = int(m.group(1))
        if start_num <= num <= end_num:
            l1 = m.group(2).strip()
            l2 = m.group(3).strip()
            found[num] = {
                "num": num,
                "line1": l1,
                "line2": l2,
                "ta": f"{l1}\n{l2}",
            }
    return [found[n] for n in range(start_num, end_num + 1) if n in found]


def load_song_links_from_vault() -> dict[int, dict]:
    """Extract existing Google Drive song links for Thirukkural_Ch001..Ch133 from data/media_vault.json."""
    by_ch: dict[int, dict] = {}
    if not MEDIA_VAULT.exists():
        return by_ch
    mv = json.loads(MEDIA_VAULT.read_text(encoding="utf-8"))
    for alb in mv.get("drive_audio_albums", []):
        if alb.get("id") == "gdrive-thirukkural-songs":
            for tr in alb.get("tracks", []):
                title = tr.get("title", "") + " " + tr.get("file", "")
                m = re.search(r"Ch\s*0*(\d{1,3})\b|அதிகாரம்\s*0*(\d{1,3})\b|^0*(\d{1,3})[\s._-]", title, re.I)
                if m:
                    ch = int(m.group(1) or m.group(2) or m.group(3))
                    if 1 <= ch <= 133 and ch not in by_ch:
                        by_ch[ch] = {
                            "title": tr.get("title", ""),
                            "drive_id": tr.get("drive_id", ""),
                            "drive_url": tr.get("drive_url") or (f"https://drive.google.com/open?id={tr['drive_id']}" if tr.get("drive_id") else ""),
                        }
    return by_ch


def main() -> None:
    raw_idx = json.loads(INDEX_JSON.read_text(encoding="utf-8"))
    vault_songs = load_song_links_from_vault()

    # Map local Thirukkural_ChNNN folders
    ch_folders: dict[int, Path] = {}
    for d in sorted(ASSETS_BASE.glob("Thirukkural_Ch*")):
        m = re.search(r"Thirukkural_Ch0*(\d{1,3})_", d.name)
        if m:
            ch_folders[int(m.group(1))] = d

    chapters = []
    total_kurals = 0
    songs_matched = 0
    for row in raw_idx:
        ch = int(row["ch"])
        txt = (CAT_BASE / row["rel_path"]).read_text(encoding="utf-8")
        kurals = parse_kurals_from_txt(txt, int(row["kural_start"]), int(row["kural_end"]))
        total_kurals += len(kurals)

        song_folder = ch_folders.get(ch)
        local_audio = ""
        if song_folder:
            mp3s = sorted(song_folder.glob("*.mp3"))
            wavs = sorted(song_folder.glob("*.wav"))
            pick = mp3s[0] if mp3s else (wavs[0] if wavs else None)
            if pick:
                local_audio = str(pick)

        vsong = vault_songs.get(ch, {})
        if local_audio or vsong.get("drive_url"):
            songs_matched += 1

        # Check existing chapter gflow image if any
        img_dir = CAT_BASE / "images" / f"ch_{ch:03d}"
        gflow_img = str(img_dir / "gflow_01.jpg") if (img_dir / "gflow_01.jpg").exists() else ""

        chapters.append({
            "ch": ch,
            "code": f"TK-CH{ch:03d}",
            "paal_ta": row["paal"],
            "iyal_ta": row["iyal"],
            "adhikaram_ta": row["chName"],
            "kural_start": int(row["kural_start"]),
            "kural_end": int(row["kural_end"]),
            "kurals": kurals,
            "song": {
                "folder_name": song_folder.name if song_folder else "",
                "local_audio": local_audio,
                "drive_title": vsong.get("title", ""),
                "drive_id": vsong.get("drive_id", ""),
                "drive_url": vsong.get("drive_url", ""),
            },
            "existing_gflow_img": gflow_img,
        })

    out = {
        "version": "2.0",
        "total_chapters": len(chapters),
        "total_kurals": total_kurals,
        "songs_matched": songs_matched,
        "chapters": chapters,
    }
    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Indexed {len(chapters)} Adhikarams | {total_kurals} exact Kurals | {songs_matched} chapter songs matched -> {OUT_PATH}")


if __name__ == "__main__":
    main()
