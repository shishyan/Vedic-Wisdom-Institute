#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Builder for Book 821 — NRI Slokas, Mantras & Pathigams (Level 1: Foundations).

Reorganized order (7 chapters x 7 lessons = 49 lessons):
  Ch 1: Major Deities — Ganesha, Murugan, Shiva & Vishnu
  Ch 2: Divine Mother, Hanuman, Ayyappa & Guru
  Ch 3: The Nine Planets — All 9 Navagraha Slokas
  Ch 4: Beloved Regional & Bhakti Opening Hymns
  Ch 5: Universal Mantras & Sacred Peace Chants
  Ch 6: Daily Routine — Awakening, Study & Mealtime Prayers
  Ch 7: Evening Lamp, Forgiveness & Universal Blessings
"""

import json
import sys
from pathlib import Path

ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
SCRIPT_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(SCRIPT_DIR))

from _b821_ch1_4 import CH1_4_LESSONS
from _b821_ch5_7 import CH5_7_LESSONS
from _b821_new_lessons import NEW_B821_LESSONS

MANIFEST_PATH = ROOT / "data" / "nri_chanting_5_manifest.json"
OUT_PATH = ROOT / "data" / "books" / "book821.json"
CHAPTER_IMG_DIR = ROOT / "assets" / "chapters"

BANNED_PHRASES = [
    "divine music",
    "divine tamil music",
    "தெய்வீக இசை",
    "தெய்வீகஇசை",
    "ஸ்கந்த குரு கவசம்",
]

# Mapping from new lesson code -> existing legacy code (for the 33 reused lessons).
# The remaining 16 lessons come directly from NEW_B821_LESSONS.
REUSE_MAP = {
    # Ch 1: Major Deities — Ganesha, Murugan, Shiva & Vishnu
    "1.1": "1.6",  # Vakratunda Mahakaya
    "1.2": "4.1",  # Aindhu Karathanai
    # 1.3 NEW: Murugan — Om Sharavana Bhava & Sada Balarupapi
    # 1.4 NEW: Shiva — Om Namah Shivaya & Nagendraharaya
    "1.5": "4.2",  # Thodudaiya Seviyan
    "1.6": "6.4",  # Shantakaram Bhujagashayanam
    # 1.7 NEW: Rama & Krishna — Rameti & Hare Rama Mahamantra

    # Ch 2: Divine Mother, Hanuman, Ayyappa & Guru
    "2.1": "2.4",  # Saraswati Namastubhyam
    # 2.2 NEW: Lakshmi — Namastestu Mahamaye
    # 2.3 NEW: Durga / Devi — Ya Devi Sarvabhuteshu & Sarva Mangala Mangalye
    "2.4": "3.2",  # Annapurne Sadapurne
    # 2.5 NEW: Hanuman — Buddhir Balam Yasho Dhairyam
    # 2.6 NEW: Ayyappa / Sastha — Bhutanatha Sadananda
    "2.7": "1.5",  # Guru Brahma Guru Vishnuh

    # Ch 3: The Nine Planets — All 9 Navagraha Slokas (ALL NEW 3.1..3.7)

    # Ch 4: Beloved Regional & Bhakti Opening Hymns
    # 4.1 NEW: Vaakkundaam (Avvaiyar Moodhurai)
    "4.2": "4.3",  # Pithaa Piraisoodi
    "4.3": "4.4",  # Ulagamellam
    "4.4": "4.6",  # Margazhi Thingal
    "4.5": "4.7",  # Pallandu Pallandu
    # 4.6 NEW: Kausalya Supraja Rama
    "4.7": "3.3",  # Tvameva Mata Cha Pita Tvameva

    # Ch 5: Universal Mantras & Sacred Peace Chants
    "5.1": "1.4",  # Om Pranava Mantra
    "5.2": "5.7",  # Gayatri Mantra
    "5.3": "5.6",  # Maha Mrityunjaya
    "5.4": "6.2",  # Om Namo Narayanaya
    "5.5": "5.1",  # Asato Ma Sadgamaya
    "5.6": "5.2",  # Om Sahana Vavatu
    "5.7": "5.5",  # Lokah Samastah Sukhino Bhavantu

    # Ch 6: Daily Routine — Awakening, Study & Mealtime Prayers
    "6.1": "1.1",  # Karagre Vasate Lakshmi
    "6.2": "1.2",  # Samudra Vasane Devi
    "6.3": "1.3",  # Gange Cha Yamune Chaiva
    "6.4": "2.1",  # Gajananam Bhutaganadi Sevitam
    "6.5": "2.3",  # Shuklambaradharam Vishnum
    "6.6": "3.1",  # Brahmarpanam Brahma Havih
    "6.7": "3.5",  # Kayena Vacha Manasendriyairva

    # Ch 7: Evening Lamp, Forgiveness & Universal Blessings
    "7.1": "1.7",  # Shubham Karoti Kalyanam
    "7.2": "7.1",  # Deepajyotih Parabrahma
    "7.3": "7.2",  # Karpura Gauram Karunavataram
    "7.4": "3.4",  # Karacharana Kritam Va
    "7.5": "7.4",  # Svasti Prajabhyah Paripalayantam
    "7.6": "3.7",  # Sarve Bhavantu Sukhinah
    "7.7": "7.7",  # Vaazhga Andhanar
}

CHAPTER_TITLE_OVERRIDES = {
    "1": (
        "முக்கிய தெய்வங்கள் — விநாயகர், முருகன், சிவன் & விஷ்ணு",
        "Major Deities — Ganesha, Murugan, Shiva & Vishnu",
    ),
    "2": (
        "அம்பிகை, ஹனுமான், ஐயப்பன் & குரு துதிகள்",
        "Divine Mother, Hanuman, Ayyappa & Guru",
    ),
    "3": (
        "நவக்கிரக ஸ்லோகங்கள் — ஒன்பது கோள்கள் முழுவதும்",
        "The Nine Planets — All 9 Navagraha Slokas",
    ),
    "4": (
        "புகழ்பெற்ற தமிழ் & பக்தித் தொடக்கப் பாடல்கள்",
        "Beloved Regional & Bhakti Opening Hymns",
    ),
    "5": (
        "பிரபஞ்ச மந்திரங்களும் சாந்திப் பிரார்த்தனைகளும்",
        "Universal Mantras & Sacred Peace Chants",
    ),
    "6": (
        "அன்றாட வாழ்வியல் — காலை விழிப்பு, கல்வி & உணவுப் பிரார்த்தனைகள்",
        "Daily Routine — Awakening, Study & Mealtime Prayers",
    ),
    "7": (
        "மாலை விளக்கு, மன்னிப்பு & உலக அமைதி ஆசி",
        "Evening Lamp, Forgiveness & Universal Blessings",
    ),
}

CHAPTER_INTROS = {
    "1": (
        "இயல் 1: முக்கிய தெய்வங்கள் — விநாயகர், முருகன், சிவன் & விஷ்ணு. "
        "உலகெங்கும் உள்ள குடும்பங்கள் முதலில் வணங்கும் விநாயகர், முருகன், சிவபெருமான், விஷ்ணு, ஸ்ரீ ராமர் & ஸ்ரீ கிருஷ்ணர் ஆகியோரின் 7 அடிப்படைத் துதிகள் இங்கே இடம்பெற்றுள்ளன. "
        "Chapter 1 begins Book 821 with the core Major Deities—Ganesha (Sanskrit & Tamil), Murugan, Shiva (Sanskrit & Tamil), Vishnu, Rama, and Krishna."
    ),
    "2": (
        "இயல் 2: அம்பிகை, ஹனுமான், ஐயப்பன் & குரு துதிகள். "
        "சரஸ்வதி, மஹாலக்ஷ்மி, துர்க்கை / அம்பிகை, அன்னபூரணி, ஸ்ரீ ஹனுமான், ஸ்ரீ ஐயப்பன் மற்றும் குரு வந்தனம் ஆகிய 7 மாணிக்க ஸ்லோகங்கள். "
        "Chapter 2 honors the Divine Mother (Saraswati, Lakshmi, Durga, Annapurna), Hanuman, Ayyappa, and the Guru."
    ),
    "3": (
        "இயல் 3: நவக்கிரக ஸ்லோகங்கள் — ஒன்பது கோள்கள் முழுவதும். "
        "சூரியன், சந்திரன், செவ்வாய், புதன், குரு, சுக்கிரன், சனி, ராகு மற்றும் கேது ஆகிய 9 கோள்களுக்கும் உரிய வியாச மகரிஷியின் நவக்கிரக ஸ்தோத்திரங்கள் முழுமையாக இங்கே கொடுக்கப்பட்டுள்ளன. "
        "Chapter 3 presents all 9 authentic Navagraha Slokas celebrating cosmic order, balance, and noble character virtues."
    ),
    "4": (
        "இயல் 4: புகழ்பெற்ற தமிழ் & பக்தித் தொடக்கப் பாடல்கள். "
        "ஒளவையாரின் வாக்குண்டாம், சுந்தரரின் பித்தா பிறைசூடி, பெரியபுராண உலகெலாம், திருப்பாவை, திருப்பல்லாண்டு, சுப்ரபாதம் மற்றும் த்வமேவ மாதா ஆகிய 7 இனிய பக்திப் பாடல்கள். "
        "Chapter 4 gathers 7 beloved regional Tamil and Sanskrit devotional opening hymns treasured across generations."
    ),
    "5": (
        "இயல் 5: பிரபஞ்ச மந்திரங்களும் சாந்திப் பிரார்த்தனைகளும். "
        "ஓம் பிரணவம், காயத்ரி மந்திரம், மஹா மிருத்யுஞ்ஜய மந்திரம், அஷ்டாக்ஷரம், அஸதோ மா, ஸஹனாவவது மற்றும் லோகா: ஸமஸ்தா: ஆகிய 7 உலகளாவிய அமைதி மந்திரங்கள். "
        "Chapter 5 guides global families through 7 timeless universal Vedic and Upanishadic mantras."
    ),
    "6": (
        "இயல் 6: அன்றாட வாழ்வியல் — காலை விழிப்பு, கல்வி & உணவுப் பிரார்த்தனைகள். "
        "கராக்ரே வஸதே லக்ஷ்மீ முதல் பூமி வந்தனம், புண்ணிய நதிகள், கல்வித் துதிகள், பிரஹ்மார்ப்பணம் மற்றும் காயேன வாசா வரை 7 அன்றாட நடைமுறை ஸ்லோகங்கள். "
        "Chapter 6 teaches 7 gentle daily routine prayers spanning morning awakening, sacred rivers, study focus, and mealtime gratitude."
    ),
    "7": (
        "இயல் 7: மாலை விளக்கு, மன்னிப்பு & உலக அமைதி ஆசி. "
        "விளக்கேற்றும் சுபம் கரோதி கல்யாணம், தீபஜ்யோதி, கற்பூர கௌரம், மன்னிப்பு ஸ்லோகம், சமூக நலம், ஸர்வே பவந்து மற்றும் திருஞானசம்பந்தரின் வாழ்க அந்தணர் உலக வாழ்த்துடன் முதல் நிலையின் இனிய நிறைவு. "
        "Chapter 7 closes Level 1 with 7 evening lamp, forgiveness, justice, and universal blessing prayers."
    ),
}


def valid_images() -> set[str]:
    return {p.name for p in CHAPTER_IMG_DIR.glob("*.jpg")} | {p.name for p in CHAPTER_IMG_DIR.glob("*.png")}


def build_lesson(code: str, spec: dict, ch_meta: dict, imgs: set[str]) -> dict:
    assert spec["image"] in imgs, f"Invalid image for {code}: {spec['image']}"
    assert spec["image_2"] in imgs, f"Invalid image_2 for {code}: {spec['image_2']}"

    lang_label = "Sanskrit (Devanagari)" if spec["original_lang"] == "sa" else "Tamil (தமிழ்)"
    combined_meaning = f"{spec['meaning_ta']}\n\n{spec['meaning_en']}"

    wbw_items = [item.strip() for item in spec["padavurai"].rstrip(".").split(";") if item.strip()]
    if len(wbw_items) < 2:
        wbw_items = [spec["padavurai"], f"Traditional {lang_label} sacred verse"]

    rec_note = (
        f"Chant {spec['title_en']} calmly at a steady breath pace (2–3 times). "
        f"Keep each syllable distinct and pause gently at the end of every line (original {lang_label} script on left, meaning on right)."
    )

    exposition = [
        (
            f"Lesson {code} presents '{spec['title_en']}' ({spec['title_ta']}), drawn from {spec['source']}. "
            f"In our side-by-side NRI learning format, the authentic {lang_label} text appears with clean transliteration so learners of any age can pronounce every syllable accurately while immediately absorbing its meaning."
        ),
        (
            f"Core Meaning: {spec['meaning_en']} "
            f"Practiced steadily with Duty (கடமை), Discipline (கட்டுப்பாடு), and Dignity (கண்ணியம்), this chant anchors daily life in gratitude, calm concentration, and universal goodwill."
        ),
    ]

    key_takeaway = f"{spec['title_en']}: {spec['story_moral']}"

    questions = {
        "what": f"What is the central message of '{spec['title_en']}'?",
        "how": f"How should global NRI families practice '{spec['title_en']}' each day?",
        "who": f"Who is honored or remembered in '{spec['title_en']}'?",
        "when": f"When is the best moment in the day to recite '{spec['title_en']}'?",
        "where": f"Where is '{spec['title_en']}' found in our classical tradition?",
        "why": f"Why does understanding the meaning alongside chanting deepen our connection to '{spec['title_en']}'?",
        "while": f"While chanting '{spec['title_en']}', what inner attitude brings the greatest peace?",
    }

    question_answers = {
        "what": spec["meaning_en"],
        "how": rec_note,
        "who": f"The sacred teaching comes through {spec['tradition_ta']}, honoring the timeless principle expressed in the verse.",
        "when": f"Ideal during the natural routine of Chapter {ch_meta['num']} ({ch_meta['title_en']}).",
        "where": f"Source: {spec['source']}.",
        "why": f"Because knowing the meaning transforms mechanical repetition into living wisdom: {spec['story_moral']}",
        "while": "Maintain a calm straight posture, gentle gratitude, humility (Vinaya), and attentive breath.",
    }

    duty_3ds = {
        "kadamai": f"கடமை (Duty): '{spec['title_ta']}' உணர்த்தும் நற்பண்பை ({spec['story_moral']}) குடும்பத்திலும் சமூகத்திலும் அன்றாடம் பின்பற்றுதல்.",
        "kattuppadu": f"கட்டுப்பாடு (Discipline): ஒவ்வொரு நாளும் 2–3 முறை தெளிவான உச்சரிப்புடன், பொருள் உணர்ந்து அமைதியாகப் பாராயணம் செய்தல்.",
        "kanniyam": f"கண்ணியம் (Dignity): {spec['tradition_ta']} மரபையும், அனைத்து மொழிகள் மற்றும் வழிபாட்டு நெறிகளையும் பணிவுடன் மதித்தல்.",
    }

    sacred_text_study = {
        "text_type_ta": spec["text_type_ta"],
        "tradition_ta": spec["tradition_ta"],
        "stanzas_ta": spec["original_script"],
        "stanzas_en": f"{spec['translit']}\n\n{spec['meaning_en']}",
        "word_by_word": wbw_items,
        "deep_commentary": [
            f"Textual Provenance: {spec['source']} ({spec['tradition_ta']}).",
            f"Four-Language Bridge: Tamil — {spec['meaning_ta']} | Hindi — {spec['meaning_hi']} | Telugu — {spec['meaning_te']}",
        ],
        "recitation_note": rec_note,
    }

    scholarly_reading = [
        {
            "heading_ta": f"மூலப் பாடலும் நான்கு மொழிப் பொருளும் — {spec['title_ta']}",
            "kind": "essay",
            "paragraphs": [
                f"Tamil Meaning: {spec['meaning_ta']}",
                f"English Meaning: {spec['meaning_en']}",
                f"Hindi Meaning: {spec['meaning_hi']}",
                f"Telugu Meaning: {spec['meaning_te']}",
            ],
            "callout_ta": f"மூல நூல்: {spec['source']}",
        },
        {
            "heading_ta": f"குடும்பப் பயிற்சியும் அறநெறியும் ({code})",
            "kind": "synthesis",
            "paragraphs": [
                spec["story_paragraphs"][0],
                f"{spec['story_paragraphs'][-1]} Practice Tip: {spec['activity']}",
            ],
            "callout_ta": key_takeaway,
        },
    ]

    return {
        "code": code,
        "title_ta": spec["title_ta"],
        "title_en": spec["title_en"],
        "original_script": spec["original_script"],
        "original_lang": spec["original_lang"],
        "verse_ta": spec["original_script"],
        "translit": spec["translit"],
        "source": spec["source"],
        "padavurai": spec["padavurai"],
        "meaning": combined_meaning,
        "meaning_en": spec["meaning_en"],
        "meaning_ta": spec["meaning_ta"],
        "meaning_hi": spec["meaning_hi"],
        "meaning_te": spec["meaning_te"],
        "exposition_paragraphs": exposition,
        "key_takeaway": key_takeaway,
        "story_placement": "addendum",
        "story_title": spec["story_title"],
        "story_source": spec["story_source"],
        "story_paragraphs": spec["story_paragraphs"],
        "story_moral": spec["story_moral"],
        "story_questions": [
            f"What value from '{spec['story_title']}' can you practice at home or school today?",
            f"How does reciting '{spec['title_en']}' help when you feel busy, distracted, or worried?",
        ],
        "image": spec["image"],
        "image_2": spec["image_2"],
        "questions": questions,
        "question_answers": question_answers,
        "duty_3ds": duty_3ds,
        "activity": spec["activity"],
        "parent_note": spec["parent_note"],
        "sacred_text_study": sacred_text_study,
        "scholarly_reading": scholarly_reading,
    }


def main() -> None:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    book_meta = next(b for b in manifest["books"] if b["key"] == "821")
    imgs = valid_images()

    legacy_specs = {}
    legacy_specs.update(CH1_4_LESSONS)
    legacy_specs.update(CH5_7_LESSONS)
    assert len(legacy_specs) == 49, f"Expected 49 legacy specs, got {len(legacy_specs)}"

    all_specs = {}
    for ci in range(1, 8):
        for li in range(1, 8):
            code = f"{ci}.{li}"
            if code in NEW_B821_LESSONS:
                all_specs[code] = NEW_B821_LESSONS[code]
            elif code in REUSE_MAP:
                all_specs[code] = legacy_specs[REUSE_MAP[code]]
            else:
                raise KeyError(f"Unmapped lesson code: {code}")

    assert len(all_specs) == 49, f"Expected 49 assembled specs, got {len(all_specs)}"
    assert book_meta["cover_image"] in imgs, f"Invalid cover_image: {book_meta['cover_image']}"

    chapters_out = []
    for ch in book_meta["chapters"]:
        cnum = str(ch["num"])
        assert ch["hero_image"] in imgs, f"Ch{cnum} invalid hero_image: {ch['hero_image']}"
        title_ta, title_en = CHAPTER_TITLE_OVERRIDES[cnum]
        ch_for_meta = {**ch, "title_ta": title_ta, "title_en": title_en}
        lessons_out = []
        for li in range(1, 8):
            code = f"{cnum}.{li}"
            lessons_out.append(build_lesson(code, all_specs[code], ch_for_meta, imgs))

        chapters_out.append({
            "num": cnum,
            "ch_num": cnum,
            "neri_badge": f"NRI Chanting Level 1 • 821.{cnum}",
            "title_ta": title_ta,
            "title_en": title_en,
            "title_hi": ch["title_hi"],
            "title_te": ch["title_te"],
            "hero_image": ch["hero_image"],
            "intro": CHAPTER_INTROS[cnum],
            "learning_outcomes": [
                f"Recite all 7 chants in {title_en} accurately using the original script and clear transliteration.",
                f"Explain the core meaning of each verse in English and at least one Indian language (Tamil, Hindi, or Telugu).",
                "Apply Duty (கடமை), Discipline (கட்டுப்பாடு), and Dignity (கண்ணியம்) through simple daily chanting routines.",
            ],
            "lessons": lessons_out,
        })

    book_data = {
        "key": "821",
        "grade": "821",
        "book_num": "821",
        "level": book_meta["level"],
        "slug": book_meta["slug"],
        "series": book_meta["series_en"],
        "seriesId": book_meta["series_id"],
        "seriesNum": book_meta["level"],
        "series_ta": book_meta["series_ta"],
        "isVedic": True,
        "isComparativeEsoteric": False,
        "provenanceNotice": "",
        "tier": book_meta["tier"],
        "tier_ta": book_meta["tier_ta"],
        "title_ta": book_meta["title_ta"],
        "title_en": book_meta["title_en"],
        "title_hi": book_meta["title_hi"],
        "title_te": book_meta["title_te"],
        "subtitle_en": book_meta["subtitle_en"],
        "subtitle_ta": book_meta["subtitle_ta"],
        "subtitle_hi": book_meta["subtitle_hi"],
        "subtitle_te": book_meta["subtitle_te"],
        "stage_en": book_meta["course_tier"],
        "stage_ta": book_meta["tier_ta"],
        "sources_line": book_meta["sources_line"],
        "cover_image": book_meta["cover_image"],
        "layout_standard": manifest["layout_standard"],
        "wing_badge": book_meta["wing_badge"],
        "generated_by": "author_book_821.py",
        "curriculum_profile": {
            "grade": "821",
            "story_pct": 25,
            "stage_focus": book_meta["course_tier"],
            "stage_focus_ta": book_meta["subtitle_ta"],
            "stage_focus_en": book_meta["subtitle_en"],
        },
        "chapters": chapters_out,
    }

    serialized = json.dumps(book_data, ensure_ascii=False, indent=2)
    low = serialized.lower()
    for phrase in BANNED_PHRASES:
        assert phrase.lower() not in low, f"BANNED PHRASE FOUND: {phrase}"

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(serialized + "\n", encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size // 1024} KB, 7 chapters, 49 lessons)")


if __name__ == "__main__":
    main()
