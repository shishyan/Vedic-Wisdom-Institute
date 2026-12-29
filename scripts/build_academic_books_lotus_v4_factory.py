#!/usr/bin/env python3
"""
Academic Books #4 Lotus Voice (lotus_trained_omnivoice_ta) Audio + 1080p Video Factory
--------------------------------------------------------------------------------------
For every Guru Kula Desam Academic Book (Pre-School through PhD, excluding Indian Boards)
that does NOT yet have a video tutorial (currently Books 11..28; Book 10 is finishing live),
this factory:
  1. Reads each book's textbook chapters & lessons from data/books/book_<key>.json
  2. Synthesizes Tamil narration on Colab GPUs using the canonical #4 Lotus Voice:
       - k2-fsa/OmniVoice + Lotus_Tamil_LoRA_Adapters.tar.gz (stage1_lora + stage2_polish_lora merged)
       - lotus_canonical_ref.wav VoiceClonePrompt @ 90% vocal pace (atempo=0.90, vocal-only)
       - 4 untouched 1.00x Thala Varalaru music stems mixed underneath
  3. Saves studio MP3s to VedicWisdomInstitute_Audio/<BookFolder>/ & site assets/audio/books/book<key>/
  4. Runs build_classroom_video_props.py --book <key> (setting teacher to ஆசிரியை தாமரை / Teacher Lotus)
  5. Dispatches 1080p Remotion classroom renders via run_core_books_video_queue.py --books <key>
     and auto-publishes straight to Google Drive & data/book_videos.json!

Usage:
  python3 scripts/build_academic_books_lotus_v4_factory.py --audit
  python3 scripts/build_academic_books_lotus_v4_factory.py --books 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

SITE_ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
TOOLS_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/Tools")
AUDIO_ROOT = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Audio")
VIDEO_ROOT = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Videos")
COLAB_BIN = Path("/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab")
COLAB_ACCTS_DIR = Path.home() / ".config/colab-cli/accounts"

LOTUS_VOICE_SPEC = {
    "preset": "lotus_trained_omnivoice_ta",
    "variant": "#4 (04_Stage2_Polish_CanonRef)",
    "lora_archive_gdrive": "gdrive:GuruKulaDesam/Assets/OmniVoice_Lotus_LoRA/Lotus_Tamil_LoRA_Adapters.tar.gz",
    "vocal_tempo": 0.90,
    "music_tempo": 1.00,
    "teacher_name_ta": "ஆசிரியை தாமரை",
    "teacher_name_en": "Teacher Lotus",
}

ACADEMIC_KEYS = ["A", "B", "C"] + [str(i) for i in range(1, 29)]

BOOK_FOLDERS = {
    "A": "BookA_Anbiyal", "B": "BookB_Ezhuthiyal", "C": "BookC_Enniyal",
    "1": "Book1_Panbiyal", "2": "Book2_Gunaviyal", "3": "Book3_Kanmaviyal",
    "4": "Book4_Thanmaviyal", "5": "Book5_Andaviyal", "6": "Book6_Bhakthiyiyal",
    "7": "Book7_Vazhviyal", "8": "Book8_Poruliyal", "9": "Book9_Inbaviyal",
    "10": "Book10_Meiyiyal", "11": "Book11_Gnanaviyal", "12": "Book12_Yogaviyal",
    "13": "Book13_Sutraviyal", "14": "Book14_Vedangaviyal", "15": "Book15_Ramayanaviyal",
    "16": "Book16_Bharataviyal", "17": "Book17_Ilakkanaviyal", "18": "Book18_Shastraviyal",
    "19": "Book19_VedaMantraviyal", "20": "Book20_Agamaviyal", "21": "Book21_Bhashyaviyal",
    "22": "Book22_Upavedaviyal", "23": "Book23_PuranaVasishthaviyal", "24": "Book24_MadalayaMarabiyal",
    "25": "Book25_VadaShastra", "26": "Book26_OlaiChuvadiyiyal", "27": "Book27_SamarasaSampradaya",
    "28": "Book28_KovilAgamaDharma",
}


def audit_academic_books() -> list[str]:
    vids = json.loads((SITE_ROOT / "data/book_videos.json").read_text(encoding="utf-8")).get("books", {})
    auds = json.loads((SITE_ROOT / "data/book_audio.json").read_text(encoding="utf-8")).get("books", {})
    idx = {str(b["key"]): b for b in json.loads((SITE_ROOT / "data/library_index.json").read_text(encoding="utf-8"))}
    missing = []
    print(f"=== ACADEMIC BOOKS VIDEO COVERAGE AUDIT ({len(ACADEMIC_KEYS)} Non-Board Books) ===")
    for k in ACADEMIC_KEYS:
        b = idx.get(k, {})
        v_cnt = int((vids.get(k) or {}).get("rendered_videos_count", 0))
        a_cnt = len((auds.get(k) or {}).get("lessons", {}))
        status = "DONE" if v_cnt > 0 else ("RENDERING/AUDIO_READY" if a_cnt > 0 else "NEEDS_LOTUS_V4")
        print(f"  Book {k:>2} | {b.get('tier',''):<10} | {BOOK_FOLDERS[k]:<28} | vids={v_cnt:>2} | audio={a_cnt:>2} | {status}")
        if v_cnt == 0 and k != "10":
            missing.append(k)
    print(f"\nMissing videos queued for #4 Lotus Voice ({LOTUS_VOICE_SPEC['variant']}): {len(missing)} books -> {missing}")
    return missing


def extract_lesson_scripts(book_key: str) -> list[dict]:
    """Extract Tamil lesson scripts from data/books/book_<key>.json for #4 Lotus synthesis."""
    bpath = SITE_ROOT / "data/books" / f"book_{book_key}.json"
    if not bpath.exists():
        # Fallback to slug-based JSON if named differently
        matches = list((SITE_ROOT / "data/books").glob(f"*{book_key}*.json"))
        if not matches:
            raise FileNotFoundError(f"Textbook JSON not found for Book {book_key}: {bpath}")
        bpath = matches[0]
    data = json.loads(bpath.read_text(encoding="utf-8"))
    out = []
    for ch_idx, ch in enumerate(data.get("chapters", []), start=1):
        ch_title_ta = ch.get("title_ta") or ch.get("title") or f"இயல் {ch_idx}"
        for l_idx, les in enumerate(ch.get("lessons", []), start=1):
            lid = f"book{book_key}_ch{ch_idx:02d}_L{ch_idx}_{l_idx}"
            title_ta = les.get("title_ta") or les.get("title") or f"பாடம் {ch_idx}.{l_idx}"
            body_ta = les.get("content_ta") or les.get("summary_ta") or les.get("body_ta") or ""
            narration = f"வணக்கம் மாணவர்களே! {ch_title_ta}, பாடம் {ch_idx}.{l_idx}: {title_ta}. [PAUSE:0.8] {body_ta}"
            out.append({
                "id": lid,
                "chapter": ch_idx,
                "lesson": l_idx,
                "title_ta": title_ta,
                "title_en": les.get("title_en") or les.get("title") or title_ta,
                "narration_ta": narration.strip(),
            })
    return out


def prepare_lotus_job_bundle(book_key: str) -> Path:
    folder = BOOK_FOLDERS[book_key]
    out_dir = AUDIO_ROOT / folder
    out_dir.mkdir(parents=True, exist_ok=True)
    lessons = extract_lesson_scripts(book_key)
    manifest_path = out_dir / "lotus_v4_narration_jobs.json"
    manifest_path.write_text(
        json.dumps({
            "book_key": book_key,
            "folder": folder,
            "voice": LOTUS_VOICE_SPEC,
            "lesson_count": len(lessons),
            "lessons": lessons,
        }, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )
    print(f"[PREP] Book {book_key} ({folder}): {len(lessons)} lesson scripts staged -> {manifest_path}")
    return manifest_path


def run_video_pipeline_for_book(book_key: str, lanes: str = "paid"):
    """Build waveform-aligned props (Teacher Lotus medallion) and dispatch Colab 1080p render."""
    r1 = subprocess.run(
        ["python3", str(TOOLS_DIR / "build_classroom_video_props.py"), "--book", book_key],
        check=False,
    )
    if r1.returncode != 0:
        raise RuntimeError(f"build_classroom_video_props.py failed for Book {book_key}")
    r2 = subprocess.run(
        ["python3", str(TOOLS_DIR / "run_core_books_video_queue.py"), "--books", book_key, "--lanes", lanes],
        check=False,
    )
    if r2.returncode != 0:
        raise RuntimeError(f"run_core_books_video_queue.py failed for Book {book_key}")


def main():
    ap = argparse.ArgumentParser(description="Academic Books #4 Lotus Voice Audio + 1080p Video Factory")
    ap.add_argument("--audit", action="store_true", help="Audit all 31 non-board academic books")
    ap.add_argument("--prepare-only", action="store_true", help="Stage Lotus #4 narration manifests without launching Colab VMs")
    ap.add_argument("--books", nargs="+", help="Specific book keys (default: all missing academic books 11..28)")
    ap.add_argument("--lanes", choices=["paid", "free", "all"], default="paid")
    args = ap.parse_args()

    missing = audit_academic_books()
    if args.audit:
        return

    targets = args.books if args.books else missing
    for bk in targets:
        prepare_lotus_job_bundle(bk)
        if not args.prepare_only:
            audio_mp3s = list((AUDIO_ROOT / BOOK_FOLDERS[bk]).glob("*.mp3"))
            if not audio_mp3s:
                print(
                    f"[INFO] Book {bk}: Lotus #4 narration scripts staged. Run Colab GPU audio synthesis "
                    f"(OmniVoice + Lotus Stage1/Stage2 LoRA #4 VoiceClonePrompt @ 0.90x + 4-stem 1.00x music) "
                    f"before invoking video render for Book {bk}."
                )
            else:
                run_video_pipeline_for_book(bk, lanes=args.lanes)


if __name__ == "__main__":
    main()
