#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Builder script for Book 825 — Level 5: Master (NRI Chanting Series).

Reads metadata, 7 chapters, and 49 topics from:
  data/nri_chanting_5_manifest.json (entry key "825")
Merges authentic Devanagari & Tamil lessons from:
  scripts/nri_chanting_pipeline/b825_ch1_4.py (Ch 1–4, 28 lessons)
  scripts/nri_chanting_pipeline/b825_ch5_7.py (Ch 5–7, 21 lessons)
Writes:
  data/books/book825.json
"""
import json
import sys
from pathlib import Path

ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MANIFEST_PATH = ROOT / "data" / "nri_chanting_5_manifest.json"
OUT_PATH = ROOT / "data" / "books" / "book825.json"
CHAPTER_IMG_DIR = ROOT / "assets" / "chapters"

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from b825_ch1_4 import CH1_TO_4_LESSONS
from b825_ch5_7 import CH5_TO_7_LESSONS

ALL_LESSONS = {}
ALL_LESSONS.update(CH1_TO_4_LESSONS)
ALL_LESSONS.update(CH5_TO_7_LESSONS)

BANNED_PHRASES = [
    "divine music",
    "divine tamil music",
    "தெய்வீக இசை",
    "தெய்வீகஇசை",
    "ஸ்கந்த குரு கவசம்",
]

NERI_BADGES = {
    1: "வேத நெறி · Rig Veda Swara & Suktas",
    2: "வேத நெறி · Purusha Suktam Cosmic Order",
    3: "சக்தி நெறி · Sri & Durga Suktam",
    4: "நாராயண & ஞான நெறி · Narayana & Medha",
    5: "சிவ நெறி · Sri Rudram (Namakam & Chamakam)",
    6: "வேதாந்த நெறி · Upanishadic Mahavakyas",
    7: "திருமுறை நெறி · Master Tamil Chandas",
}


def build_word_by_word_list(padavurai: str) -> list[dict]:
    """Parse bullet-delimited padavurai into structured [{word, gloss}] entries."""
    items = []
    for chunk in padavurai.split("•"):
        chunk = chunk.strip().rstrip(".")
        if not chunk:
            continue
        if "=" in chunk:
            w, g = chunk.split("=", 1)
            items.append({"word": w.strip(), "gloss": g.strip()})
        else:
            items.append({"word": chunk, "gloss": chunk})
    if not items:
        items.append({"word": padavurai.strip(), "gloss": "Complete contextual gloss"})
    return items


def build_lesson(ch_num: int, les_num: int, manifest_topic: str, ch_meta: dict, raw: dict) -> dict:
    """Build a complete schema-compliant lesson dictionary."""
    code = f"825.{ch_num}.{les_num}"
    orig_lang = raw["original_lang"]
    orig_script = raw["original_script"].strip()
    translit = raw["translit"].strip()
    meaning_en = raw["meaning_en"].strip()
    meaning_ta = raw["meaning_ta"].strip()
    meaning_hi = raw["meaning_hi"].strip()
    meaning_te = raw["meaning_te"].strip()
    combined_meaning = f"{meaning_ta}\n\n{meaning_en}"
    padavurai = raw["padavurai"].strip()
    title_ta = raw["title_ta"].strip()
    title_en = raw["title_en"].strip()
    source = raw["source"].strip()
    takeaway = raw["key_takeaway"].strip()
    rec_note = raw["recitation_note"].strip()
    lang_label = "Sanskrit Devanagari (Vedic/Classical)" if orig_lang == "sa" else "Classical Tamil Script"
    tradition_label = (
        "Vedic & Upanishadic Oral Lineage (Shruti)"
        if orig_lang == "sa"
        else "Panniru Thirumurai & Tamil Siddhanta Heritage"
    )

    questions = {
        "what": f"What is the core teaching conveyed in '{title_en}'?",
        "how": f"How should a global NRI learner chant and apply '{title_en}' in daily life?",
        "who": f"Who is the traditional seer, poet, or sacred source behind '{title_en}'?",
        "when": f"When is the most auspicious or helpful time to recite '{title_en}'?",
        "where": f"Where in our home, study space, or inner awareness does this teaching take root?",
        "why": f"Why does '{title_en}' remain deeply relevant for modern university scholars and families?",
        "while": f"While chanting '{title_en}', what inner attitude and breath cadence should we hold?",
    }

    question_answers = {
        "what": meaning_en,
        "how": f"{rec_note} Reflect calmly on its key takeaway: {takeaway}",
        "who": source,
        "when": "Ideal during quiet dawn practice, before deep study or reflection, or at dusk with family.",
        "where": "Anywhere a quiet, clean space invites steady breath—especially inside the inner stillness of the heart.",
        "why": f"{raw['exposition_paragraphs'][0]}",
        "while": f"Hold steady posture, soft unhurried breath, and quiet gratitude while focusing on: {takeaway}",
    }

    duty_3ds = {
        "kadamai": f"Practice chanting '{title_en}' clearly once daily with attentive listening to authentic pronunciation ({orig_lang.upper()}).",
        "kattuppadu": "Maintain unhurried breath control, accurate pause placement at every line break, and calm speech free of harshness.",
        "kanniyam": f"Honor the living lineage of {source} by embodying its core virtue: {takeaway}",
    }

    sts = {
        "text_type_ta": f"{lang_label} — மூலப்பாடல் ({'வேதம் / உபநிடதம்' if orig_lang == 'sa' else 'தமிழ் திருமுறை / சாத்திரம்'})",
        "tradition_ta": tradition_label,
        "stanzas_ta": orig_script,
        "stanzas_en": f"{translit}\n\n{meaning_en}",
        "word_by_word": build_word_by_word_list(padavurai),
        "deep_commentary": list(raw["exposition_paragraphs"]),
        "recitation_note": rec_note,
    }

    scholarly_reading = [
        {
            "kind": "essay",
            "heading_ta": f"அறிஞர் விளக்கம் — {title_ta}",
            "paragraphs": [
                raw["exposition_paragraphs"][0],
                raw["exposition_paragraphs"][1] if len(raw["exposition_paragraphs"]) > 1 else meaning_en,
            ],
            "callout_ta": takeaway,
        },
        {
            "kind": "synthesis",
            "heading_ta": f"பயன்பாட்டுத் தொகுப்பு — {manifest_topic}",
            "paragraphs": [
                f"Side-by-side mastery pairs the authentic {lang_label} text on the left with accurate English, Tamil, Hindi, and Telugu meanings on the right so learners across generations can chant with understanding rather than blind repetition.",
                f"Lineage note ({source}): {rec_note}",
            ],
            "callout_ta": raw["story_moral"],
        },
    ]

    story_questions = [
        f"In '{raw['story_title']}', what simple choice illuminated the teaching of '{title_en}'?",
        f"How can you practice '{raw['story_moral']}' in your school, workplace, or family this week?",
    ]

    return {
        "code": code,
        "manifest_topic": manifest_topic,
        "title_ta": title_ta,
        "title_en": title_en,
        "original_script": orig_script,
        "original_lang": orig_lang,
        "verse_ta": orig_script,
        "translit": translit,
        "source": source,
        "padavurai": padavurai,
        "meaning_en": meaning_en,
        "meaning_ta": meaning_ta,
        "meaning_hi": meaning_hi,
        "meaning_te": meaning_te,
        "meaning": combined_meaning,
        "exposition_paragraphs": list(raw["exposition_paragraphs"]),
        "key_takeaway": takeaway,
        "story_placement": "post_exposition",
        "story_title": raw["story_title"],
        "story_source": raw["story_source"],
        "story_paragraphs": list(raw["story_paragraphs"]),
        "story_moral": raw["story_moral"],
        "story_questions": story_questions,
        "image": raw["image"],
        "image_2": raw["image_2"],
        "questions": questions,
        "question_answers": question_answers,
        "duty_3ds": duty_3ds,
        "activity": (
            f"Read the original {orig_lang.upper()} script aloud 3 times slowly alongside its IAST transliteration, "
            f"then explain '{title_en}' in your own words to a family member using one real-life example."
        ),
        "parent_note": (
            f"Invite children and elders to recite '{title_en}' together once at dawn or dusk; "
            f"celebrate steady effort over speed so pronunciation stays warm and authentic."
        ),
        "sacred_text_study": sts,
        "scholarly_reading": scholarly_reading,
    }


def main():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    bmeta = next((b for b in manifest["books"] if str(b.get("key")) == "825"), None)
    if not bmeta:
        raise RuntimeError("Book 825 entry not found in nri_chanting_5_manifest.json")

    valid_images = {p.name for p in CHAPTER_IMG_DIR.glob("*.jpg")} | {p.name for p in CHAPTER_IMG_DIR.glob("*.png")}

    chapters = []
    for ch_meta in bmeta["chapters"]:
        ch_num = int(ch_meta["num"])
        topics = ch_meta["topics"]
        if len(topics) != 7:
            raise RuntimeError(f"Ch {ch_num} expected 7 topics, got {len(topics)}")
        lessons = []
        for les_idx, topic in enumerate(topics, 1):
            key = (ch_num, les_idx)
            if key not in ALL_LESSONS:
                raise RuntimeError(f"Missing authored lesson data for Ch{ch_num}.L{les_idx} ({topic})")
            raw = ALL_LESSONS[key]
            for img_k in ("image", "image_2"):
                if raw[img_k] not in valid_images:
                    raise RuntimeError(f"Invalid image '{raw[img_k]}' in Ch{ch_num}.L{les_idx}")
            lessons.append(build_lesson(ch_num, les_idx, topic, ch_meta, raw))

        hero_img = ch_meta["hero_image"]
        if hero_img not in valid_images:
            raise RuntimeError(f"Invalid hero_image '{hero_img}' in Ch{ch_num}")

        chapters.append({
            "num": str(ch_num),
            "ch_num": ch_num,
            "neri_badge": NERI_BADGES[ch_num],
            "title_ta": ch_meta["title_ta"],
            "title_en": ch_meta["title_en"],
            "title_hi": ch_meta["title_hi"],
            "title_te": ch_meta["title_te"],
            "hero_image": hero_img,
            "intro": (
                f"{ch_meta['title_en']} — {ch_meta['title_ta']}. "
                f"Master-level side-by-side study presenting original script and IAST transliteration alongside "
                f"complete English, Tamil, Hindi, and Telugu meanings, padavurai, stories, and contemplative guidance."
            ),
            "learning_outcomes": [
                f"Recite all 7 foundational passages of {ch_meta['title_en']} with accurate cadence and clarity.",
                "Explain word-by-word meanings (padavurai) and apply key principles in global family and scholarly life.",
                "Connect authentic original Devanagari/Tamil script directly with four-language understanding (EN/TA/HI/TE).",
            ],
            "lessons": lessons,
        })

    if bmeta["cover_image"] not in valid_images:
        raise RuntimeError(f"Invalid cover_image '{bmeta['cover_image']}'")

    book = {
        "key": "825",
        "grade": "NRI-L5",
        "book_num": 825,
        "level": 5,
        "slug": bmeta["slug"],
        "series": bmeta["series_en"],
        "seriesId": bmeta["series_id"],
        "seriesNum": 5,
        "series_ta": bmeta["series_ta"],
        "short_en": bmeta["short_en"],
        "isVedic": True,
        "tier": bmeta["tier"],
        "tier_ta": bmeta["tier_ta"],
        "title_ta": bmeta["title_ta"],
        "title_en": bmeta["title_en"],
        "title_hi": bmeta["title_hi"],
        "title_te": bmeta["title_te"],
        "subtitle_en": bmeta["subtitle_en"],
        "subtitle_ta": bmeta["subtitle_ta"],
        "subtitle_hi": bmeta["subtitle_hi"],
        "subtitle_te": bmeta["subtitle_te"],
        "stage_ta": f"{bmeta['course_tier']} • {bmeta['wing_badge']}",
        "sources_line": bmeta["sources_line"],
        "cover_image": bmeta["cover_image"],
        "curriculum_profile": {
            "audience": bmeta["course_tier"],
            "mode": manifest["layout_standard"],
            "languages": ["en", "ta", "hi", "te"],
            "original_scripts": ["sa", "ta"],
            "edition": "NRI Chanting Series — Level 5 of 5 (Master)",
        },
        "chapters": chapters,
    }

    serialized = json.dumps(book, ensure_ascii=False, indent=2)
    low = serialized.lower()
    for bp in BANNED_PHRASES:
        if bp.lower() in low:
            raise RuntimeError(f"BANNED PHRASE detected in generated book825.json: {bp}")

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(serialized + "\n", encoding="utf-8")
    sz_kb = OUT_PATH.stat().st_size // 1024
    print(f"WROTE {OUT_PATH}: 7 chapters, {sum(len(c['lessons']) for c in chapters)} lessons, {sz_kb} KB")


if __name__ == "__main__":
    main()
