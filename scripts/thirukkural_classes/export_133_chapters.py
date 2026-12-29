#!/usr/bin/env python3
"""Validate & export all 133 Thirukkural Adhikaram chapters (1,330 Kurals · 133 Detailed Vedic Stories).

Outputs:
  1. `data/thirukkural_133_master.json` — unified dataset for `/thirukkural-classes/`
  2. `scripts/thirukkural_classes/chapter_scripts/ch_001.md .. ch_133.md` — clean teleprompter scripts
  3. `scripts/thirukkural_classes/manifests/all_133_chapters_lotus_v4_ready.json` — `#4` Lotus 4-stem manifest
"""
from __future__ import annotations

import json
import re
from pathlib import Path

ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
INDEX_PATH = ROOT / "data/thirukkural_133_index.json"
CHAPTERS_DIR = ROOT / "data/thirukkural_133_chapters"
MASTER_OUT = ROOT / "data/thirukkural_133_master.json"
SCRIPTS_OUT = ROOT / "scripts/thirukkural_classes/chapter_scripts"
MANIFEST_OUT = ROOT / "scripts/thirukkural_classes/manifests/all_133_chapters_elevenlabs_ready.json"
SILENT_VID_LINKS = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Videos/Thirukkural_133_Silent_Classes/mp4/gdrive_133_silent_video_links.json")
LOTUS_V4_MANIFEST = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Videos/Thirukkural_Lotus_Full_Episodes/gdrive_133_lotus_v4_manifest.json")

BANNED_CHARS_RE = re.compile(r"\.\.\.|—|–")


def sanitize_script(text: str) -> str:
    """Guarantee zero TTS-hostile punctuation while keeping [PAUSE:x.xx], [INTERLUDE], [OUTRO_SONG] crisp."""
    t = text.replace("...", ".").replace("—", ", ").replace("–", ", ")
    t = re.sub(r"[ \t]+", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t.strip()


def build_chapter_md(ch_obj: dict, idx_obj: dict) -> str:
    four_d = ch_obj.get("four_d") or {}
    s1 = ch_obj.get("story_1") or {}
    s2 = ch_obj.get("story_2")
    outro_k = ch_obj.get("outro_kurals") or []
    feat_nums = ch_obj.get("featured_kurals_nums") or []
    kurals_md = "\n".join(
        f"- **குறள் {k['num']}:** {k['line1']} / {k['line2']}"
        for k in idx_obj.get("kurals", [])
    )
    song = idx_obj.get("song") or {}
    song_line = f"[{song.get('folder_name') or 'Thirukkural Song'}]({song['drive_url']})" if song.get("drive_url") else (song.get("folder_name") or "Pending")

    lines = [
        f"# அதிகாரம் {ch_obj['ch']:03d}: {ch_obj['adhikaram_ta']} ({ch_obj.get('adhikaram_en', '')})",
        f"**பால்:** {ch_obj['paal_ta']} | **இயல்:** {ch_obj['iyal_ta']} | **குறள்கள்:** {ch_obj.get('kural_range', '')}  ",
        f"**குரல் வடிவம்:** Lotus `#4` (`04_Stage2_Polish_CanonRef`, `90%` vocal pace) + Thala Varalaru 4-Stem Music (`1.00x` untouched)  ",
        f"**முக்கிய 4 தூண் குறள்கள்:** {', '.join(str(x) for x in feat_nums) if feat_nums else ch_obj.get('kural_range', '')}  ",
        f"**பாடல் (Song):** {song_line}  ",
        "",
        "---",
        "",
        "## 1. அதிகாரச் சாரம் & மனசாட்சிக் கடமை (Illara Dharma & Conscience Lens)",
        ch_obj.get("chapter_essence_ta", ""),
        "",
        f"> **மனசாட்சிக் கடமை (Conscience-Defined Duty):** {ch_obj.get('conscience_duty_lens_ta', '')}",
        "",
        "### 4D வரிசை (Duty → Dignity → Discipline → Divinity)",
        f"1. **கடமை (Duty):** {four_d.get('duty', '')}",
        f"2. **கண்ணியம் (Dignity):** {four_d.get('dignity', '')}",
        f"3. **கட்டுப்பாடு (Discipline):** {four_d.get('discipline', '')}",
        f"4. **தெய்வீகம் & வீடுபேறு (Divinity / Thiruvarutpayan):** {four_d.get('divinity', '')}",
        "",
        f"**6 அறச் செயல்கள் (Six Acts):** {' · '.join(ch_obj.get('six_acts_tags') or [])}",
        "",
        "---",
        "",
        f"## 2. விரிவான வேத வரலாறு ({s1.get('perspective_ta', 'வேத வரலாறு')}) — {s1.get('title_ta', '')}",
        f"*{s1.get('perspective_en', '')} — {s1.get('title_en', '')}*",
        "",
        "\n\n".join(s1.get("paragraphs_ta") or []),
        "",
        f"**வரலாற்றுச் சாரம்:** {s1.get('takeaway_ta', '')}",
        "",
    ]
    if s2:
        lines.extend([
            f"## 3. கதை 2 ({s2.get('perspective_ta', 'பார்வை 2')}) — {s2.get('title_ta', '')}",
            f"*{s2.get('perspective_en', '')} — {s2.get('title_en', '')}*",
            "",
            "\n\n".join(s2.get("paragraphs_ta") or []),
            "",
            f"**கதை 2 சாரம்:** {s2.get('takeaway_ta', '')}",
            "",
        ])
    if outro_k:
        lines.extend([
            f"## நிறைவுப் பாடல் திரைக் குறள்கள் (திருக்குறள் — அதிகாரம் {ch_obj['ch']}: {ch_obj['adhikaram_ta']})",
            *[f"- **குறள் {k['num']}:** {k['ta'].replace(chr(10), ' / ')} — *{k['meaning_ta']}*" for k in outro_k],
            "",
        ])
    lines.extend([
        "---",
        "",
        "## குரல் பதிவு / Teleprompter Script (`#4` Lotus `90%` + 4-Stem Markers)",
        "```text",
        ch_obj.get("voiceover_script_ta", ""),
        "```",
        "",
        f"- **குடும்பச் சிந்தனைக் கேள்வி:** {ch_obj.get('reflect_question_ta', '')}",
        f"- **அன்றாடப் பயிற்சி:** {ch_obj.get('daily_action_ta', '')}",
        "",
        "---",
        "",
        f"## அதிகாரத்தின் 10 குறள்கள் (Kurals {ch_obj.get('kural_range', '')})",
        kurals_md,
        "",
    ])
    return "\n".join(lines)


def main() -> None:
    idx_data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    idx_by_ch = {int(c["ch"]): c for c in idx_data["chapters"]}
    vid_links = json.loads(SILENT_VID_LINKS.read_text(encoding="utf-8")) if SILENT_VID_LINKS.exists() else {}
    v4_links = json.loads(LOTUS_V4_MANIFEST.read_text(encoding="utf-8")) if LOTUS_V4_MANIFEST.exists() else {}

    SCRIPTS_OUT.mkdir(parents=True, exist_ok=True)
    MANIFEST_OUT.parent.mkdir(parents=True, exist_ok=True)

    master_chapters = []
    manifest_jobs = []
    missing = []
    warnings = []

    for ch in range(1, 134):
        p = CHAPTERS_DIR / f"ch_{ch:03d}.json"
        if not p.exists():
            missing.append(ch)
            continue
        obj = json.loads(p.read_text(encoding="utf-8"))
        idx_obj = idx_by_ch[ch]

        raw_script = obj.get("voiceover_script_ta", "")
        clean_script = sanitize_script(raw_script)
        if clean_script != raw_script:
            obj["voiceover_script_ta"] = clean_script
            p.write_text(json.dumps(obj, ensure_ascii=False, indent=2), encoding="utf-8")

        if BANNED_CHARS_RE.search(clean_script):
            warnings.append(f"ch_{ch:03d}: banned punctuation remaining")
        if len((obj.get("story_1") or {}).get("paragraphs_ta") or []) < 3:
            warnings.append(f"ch_{ch:03d}: story_1 too short")

        (SCRIPTS_OUT / f"ch_{ch:03d}.md").write_text(build_chapter_md(obj, idx_obj), encoding="utf-8")

        mp4_name = f"tk_ch{ch:03d}_silent.mp4"
        vinfo = vid_links.get(mp4_name, {})
        l4 = v4_links.get(f"{ch:03d}") or v4_links.get(str(ch)) or {}

        merged = {
            **obj,
            "kurals": idx_obj["kurals"],
            "song": idx_obj["song"],
            "lotus_v4_episode": {
                "status": l4.get("status", "queued"),
                "audio_mp3_url": l4.get("audio_mp3_url", ""),
                "video_mp4_url": l4.get("video_mp4_url", ""),
                "video_embed_url": l4.get("video_embed_url", ""),
                "duration_sec": l4.get("duration_sec", 0),
                "avg_clarity_pct": l4.get("avg_clarity_pct", 0),
            },
            "silent_video": {
                "filename": mp4_name,
                "status": "ready" if vinfo.get("drive_embed_url") else "queued",
                "drive_url": vinfo.get("drive_url", ""),
                "drive_id": vinfo.get("drive_id", ""),
                "drive_embed_url": vinfo.get("drive_embed_url", ""),
                "duration_sec": vinfo.get("duration_sec", 0),
                "duration_label": vinfo.get("duration_label", ""),
            },
            "script_md_rel": f"scripts/thirukkural_classes/chapter_scripts/ch_{ch:03d}.md",
        }
        master_chapters.append(merged)

        manifest_jobs.append({
            "id": f"tk_ch{ch:03d}_lotus_v4_final",
            "ch": ch,
            "code": f"TK-CH{ch:03d}",
            "paal_ta": obj["paal_ta"],
            "adhikaram_ta": obj["adhikaram_ta"],
            "adhikaram_en": obj.get("adhikaram_en", ""),
            "lang": "ta",
            "voice_model": "Lotus_OmniVoice_Merged_v4_CanonRef",
            "vocal_tempo": 0.90,
            "music_stems_tempo": 1.00,
            "text": clean_script,
        })

    v3_cnt = sum(1 for c in master_chapters if c.get("format_version") == "v3_vedic_4stem")
    v4_aud_cnt = sum(1 for c in master_chapters if c["lotus_v4_episode"]["audio_mp3_url"])
    v4_vid_cnt = sum(1 for c in master_chapters if c["lotus_v4_episode"]["video_mp4_url"])

    master_payload = {
        "version": "3.0",
        "philosophy": {
            "core": "Illara Dharma (No Blind Faith) · Conscience-Defined Duty · Duty -> Dignity -> Discipline -> Divinity · All 6 Acts of Virtuous Living · 4th Purushartha (Veeduperu / Thiruvarutpayan) · 133 Authentic Vedic & Classical Tamil Historical Stories",
            "total_chapters": len(master_chapters),
            "v3_vedic_chapters": v3_cnt,
            "total_kurals": sum(len(c["kurals"]) for c in master_chapters),
            "lotus_v4_audio_ready": v4_aud_cnt,
            "lotus_v4_video_ready": v4_vid_cnt,
            "silent_videos_ready": sum(1 for c in master_chapters if c["silent_video"]["status"] == "ready"),
        },
        "chapters": master_chapters,
    }
    MASTER_OUT.write_text(json.dumps(master_payload, ensure_ascii=False, indent=2), encoding="utf-8")
    MANIFEST_OUT.write_text(json.dumps(manifest_jobs, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"Exported {len(master_chapters)}/133 chapters (v3_vedic={v3_cnt}, audio={v4_aud_cnt}, video={v4_vid_cnt}, kurals={master_payload['philosophy']['total_kurals']})")
    print(f"Missing ({len(missing)}): {missing[:20]} | Warnings ({len(warnings)}): {warnings[:10]}")


if __name__ == "__main__":
    main()
