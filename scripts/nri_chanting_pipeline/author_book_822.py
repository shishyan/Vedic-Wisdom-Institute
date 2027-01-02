#!/usr/bin/env python3
"""Author Book 822: Slokas, Mantras & Pathigams (Level 2: Elementary).

Generates /home/shishyan/GitHub/GuruKulaDesam-University/data/books/book822.json
matching data/nri_chanting_5_manifest.json ("822") and scripts/validate_vwi_book.py.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MANIFEST_PATH = ROOT / "data" / "nri_chanting_5_manifest.json"
OUT_PATH = ROOT / "data" / "books" / "book822.json"

BANNED_PHRASES = [
    "divine music",
    "divine tamil music",
    "தெய்வீக இசை",
    "தெய்வீகஇசை",
    "ஸ்கந்த குரு கவசம்",
]

# Verified image filenames from assets/chapters/
CH_IMAGES: dict[str, tuple[str, list[str]]] = {
    "1": (
        "temple_bell_morning.jpg",
        [
            "temple_bell_morning.jpg",
            "dharma_01_morning_parent_reverence.jpg",
            "scholar_palm_manuscript.jpg",
            "dharma_04_garland_making_puja.jpg",
            "universal_anjali_prayer.jpg",
            "dharma_07_family_evening_thevaram.jpg",
            "dharma_17_learning_scriptures_olai_chuvadi.jpg",
        ],
    ),
    "2": (
        "shiva_tripundram.jpg",
        [
            "shiva_tripundram.jpg",
            "panchakshara_mandala.jpg",
            "temple_architecture.jpg",
            "thavam_tapas_meditation.jpg",
            "dharma_03_pancha_maha_yajna_offering.jpg",
            "dharma_05_sandhyavandanam_riverbank.jpg",
            "mountain_cave_tapas.jpg",
        ],
    ),
    "3": (
        "dharma_06_cow_veneration_kamadhenu.jpg",
        [
            "dharma_06_cow_veneration_kamadhenu.jpg",
            "dharma_cow_calf.jpg",
            "dharma_06_cow_calf_gopuja.jpg",
            "disciples_under_sacred_tree.jpg",
            "sage_sacred_scripture.jpg",
            "wise_counsel_nobility.jpg",
            "gurukulam_sacred_refuge.jpg",
        ],
    ),
    "4": (
        "dharma_02_kolam_courtyard_sanctity.jpg",
        [
            "dharma_02_kolam_courtyard_sanctity.jpg",
            "dharma_02_rice_flour_kolam_creatures.jpg",
            "dharma_04_feeding_hungry_guest.jpg",
            "dharma_05_annadhanam_guest_feeding.jpg",
            "dharma_08_satvik_food_preparation.jpg",
            "dharma_14_charity_annadhanam_festival.jpg",
            "agrarian_abundance.jpg",
        ],
    ),
    "5": (
        "sacred_peacock_grove.jpg",
        [
            "sacred_peacock_grove.jpg",
            "grade10_arunagirinathar_murugan_grace.jpg",
            "grade9_guru_dakshina_reverence.jpg"
            if False
            else "dharma_09_guru_dakshina_reverence.jpg",
            "dharma_11_ahimsa_protecting_creatures.jpg",
            "western_ghats_hermitage.jpg",
            "grade3_pancha_bhuta_temples.jpg",
            "mindfulness_vigilance.jpg",
        ],
    ),
    "6": (
        "grade3_sambandar_divine_milk.jpg",
        [
            "grade3_sambandar_divine_milk.jpg",
            "grade3_naalvar_saints.jpg",
            "grade4_appar_service.jpg",
            "grade4_appar_lime_kiln.jpg",
            "grade5_sundarar_thiruvarur.jpg",
            "dharma_13_temple_service_uzhavaram.jpg",
            "grade9_sambandar_madurai_debate.jpg",
        ],
    ),
    "7": (
        "dharma_05_sandhyavandanam_riverbank.jpg",
        [
            "dharma_05_sandhyavandanam_riverbank.jpg",
            "dharma_07_joint_family_evening_thevaram.jpg",
            "dharma_03_bird_water_pot_summer.jpg",
            "grade10_temple_chariot_festival.jpg",
            "western-ghats-peak.jpg",
            "dharma_12_mutual_respect_spouses.jpg",
            "sage_universal_compassion.jpg",
        ],
    ),
}

LANG_LABELS = {
    "sa": ("சமஸ்கிருத ஸ்தோத்திரம் (Sanskrit Stotra)", "Sanskrit / Pan-Indian Stotra Tradition"),
    "hi": ("அவதி–பக்தி சாலீசா (Awadhi Devotional Hymn)", "North Indian Bhakti / Goswami Tulsidas Tradition"),
    "ta": ("தமிழ் திருமுறை / திவ்யப் பிரபந்தம் (Tamil Sacred Hymn)", "Tamil Bhakti (Thirumurai / Divya Prabandham / Avvaiyar) Tradition"),
}


def make_lesson(
    ch_num: str,
    li: int,
    item: dict[str, Any],
) -> dict[str, Any]:
    """Build a schema-complete lesson dict from compact authentic verse data."""
    hero, imgs = CH_IMAGES[ch_num]
    img1 = imgs[(li - 1) % len(imgs)]
    img2 = imgs[li % len(imgs)]
    lang = item["original_lang"]
    text_type_ta, tradition_ta = LANG_LABELS[lang]

    title_en = item["title_en"]
    title_ta = item["title_ta"]
    orig = item["original_script"].strip()
    translit = item["translit"].strip()
    m_en = item["meaning_en"].strip()
    m_ta = item["meaning_ta"].strip()
    m_hi = item["meaning_hi"].strip()
    m_te = item["meaning_te"].strip()
    padavurai = item["padavurai"].strip()
    source = item["source"].strip()
    wbw = [{"word": w, "gloss": g} for w, g in item["wbw"]]
    recite = item["recitation_note"].strip()
    story_t = item["story_title"].strip()
    story_src = item["story_source"].strip()
    story_p = item["story_paragraphs"]
    story_moral = item["story_moral"].strip()
    takeaway = item["key_takeaway"].strip()
    deity_ctx = item["deity_context"].strip()
    theme_en = item["theme_en"].strip()
    theme_ta = item["theme_ta"].strip()

    meaning_combined = f"{m_ta}\n\n{m_en}"

    exposition = [
        (
            f"{title_ta} — இப்பகுதி {deity_ctx} என்ற உயரிய ஆன்மீக நோக்கத்தை "
            f"எளிமையான, இனிமையான சந்தத்தில் வெளிப்படுத்துகிறது. "
            f"குடும்பத்துடன் சேர்ந்து தினமும் இப்பாடலைப் பொருள் உணர்ந்து ஓதும்போது, "
            f"வார்த்தைகளின் ஒலிநயமும் கருத்தின் ஆழமும் மனதில் அமைதியையும் தெளிவையும் உருவாக்குகின்றன."
        ),
        (
            f"For global NRI families raising children across cultures, '{title_en}' "
            f"serves as an accessible anchor for {theme_en}. "
            f"Chanting the original {'Devanagari Sanskrit' if lang == 'sa' else 'Awadhi Devanagari' if lang == 'hi' else 'classical Tamil'} "
            f"lines alongside the transliteration and four-language meaning bridges "
            f"pronunciation accuracy with genuine emotional connection."
        ),
    ]

    deep_commentary = [
        item["commentary_ta"].strip(),
        item["commentary_en"].strip(),
    ]

    questions = {
        "what": f"'{title_ta}' ({title_en}) பாடலின் மையக் கருத்து என்ன?",
        "how": f"இப்பாடலை வீட்டில் எவ்வாறு சரியான உச்சரிப்போடும் மனநிலையோடும் ஓத வேண்டும்?",
        "who": f"இப்பாடல் யாரால் அருளப்பட்டது, இதில் யாரைப் போற்றுகிறோம்?",
        "when": f"தினமும் எந்த நேரத்தில் இப்பாடலைப் பாராயணம் செய்வது சிறப்பு?",
        "where": f"இப்பாடலின் பாராயணத்தை வெளிநாட்டு இந்தியக் குடும்பங்கள் எங்கே பயன்படுத்தலாம்?",
        "why": f"வளரும் குழந்தைகளுக்குப் பொருள் உணர்ந்து இப்பாடலை ஓதுவது ஏன் முக்கியம்?",
        "while": f"இப்பாடலைப் படிக்கும்போது மனதில் எவ்வகையான நற்பண்புகளை வளர்த்துக் கொள்ள வேண்டும்?",
    }
    question_answers = {
        "what": f"{m_ta} சுருக்கமாக: {takeaway}",
        "how": f"முதலில் {translit.splitlines()[0]} என்ற வரியை மெதுவாகவும் தெளிவாகவும் உச்சரித்து, பின்னர் முழுப் பாடலையும் சீரான மூச்சோடு 3 முறை ஓத வேண்டும். {recite}",
        "who": f"மூல ஆதாரம்: {source}. இப்பாடலில் {deity_ctx} போற்றப்படுகிறது.",
        "when": item.get("when_answer", "காலை பூஜை நேரத்திலோ, மாலை விளக்கேற்றும் வேளையிலோ, அல்லது படிப்பிற்கும் உறக்கத்திற்கும் முன்பாகவோ ஓதுவது சிறப்பு."),
        "where": "வீட்டுப் பூஜை அறை, குழந்தைகளின் படிப்பு மேசை அருகே அமைதியான இடம், குடும்பக் கூட்டுப் பிரார்த்தனை, அல்லது வார இறுதி கோயில் வகுப்புகளில் ஓதலாம்.",
        "why": f"இப்பாடல் {theme_ta} ({theme_en}) என்ற மதிப்பை உள்ளத்தில் ஆழமாகப் பதிய வைத்து, தாய்மொழி மற்றும் பாரம்பரிய இணைப்பைப் பலப்படுத்துகிறது.",
        "while": f"அமைதி, நன்றி, பணிவு மற்றும் கூட்டு அன்பு ஆகியவற்றை நினைத்து ஓதுங்கள். ஒவ்வொரு சொல்லுக்கும் {padavurai.split(';')[0].strip()} போன்ற பொருளை உணர்ந்து மனதை ஒருமைப்படுத்துங்கள்.",
    }

    duty_3ds = {
        "kadamai": f"தினமும் குறைந்தது ஒருமுறையாவது '{title_ta}' பாடலை மூல எழுத்துக்களுடன் தெளிவாக ஓதும் பழக்கத்தைக் குடும்பத்தில் கடைப்பிடித்தல்.",
        "kattuppadu": f"அவசரமாகவோ பொருள் அறியாமலோ உச்சரிக்காமல், நிறுத்தி நிதானமாக '{source}' பாரம்பரிய மரியாதையுடன் உச்சரித்தல்.",
        "kanniyam": f"பாடலின் நீதியான '{story_moral}' என்ற உயர்ந்த பண்பை அன்றாடப் பள்ளியிலும் வீட்டிலும் பிறரிடம் அன்புடன் வெளிப்படுத்துதல்.",
    }

    scholarly_reading = [
        {
            "kind": "essay",
            "heading_ta": f"இலக்கியப் பார்வையும் ஒலிநயமும்: {title_ta}",
            "paragraphs": [
                item["commentary_ta"].strip(),
                (
                    f"இப்பாடலின் சொற்கள் {'சமஸ்கிருதச் சந்த' if lang == 'sa' else 'அவதி–சௌபாயி' if lang == 'hi' else 'தமிழ் யாப்பு'} "
                    f"அமைப்பில் எளிதில் நினைவில் நிற்குமாறு கோர்க்கப்பட்டுள்ளன. "
                    f"பதவுரை ({len(wbw)} முக்கியச் சொற்கள்) வழி கற்கும்போது மாணவர்கள் மூல மொழியின் அழகையும் இலக்கண நுட்பத்தையும் இயல்பாகப் பெறுகிறார்கள்."
                ),
            ],
            "callout_ta": takeaway,
        },
        {
            "kind": "reflection",
            "heading_ta": f"Comparative & NRI Practice Note — {title_en}",
            "paragraphs": [
                item["commentary_en"].strip(),
                (
                    f"In diaspora households, short rhythmic chanting sessions of 3–5 minutes build "
                    f"lifelong memory without pressure. Encourage children to read the original script "
                    f"on the left, trace the transliteration if needed, and share one phrase from "
                    f"the English/Tamil/Hindi/Telugu meaning aloud."
                ),
            ],
            "callout_ta": f"Source: {source} | Theme: {theme_en}",
        },
    ]

    return {
        "code": f"{ch_num}.{li}",
        "title_ta": title_ta,
        "title_en": title_en,
        "original_script": orig,
        "original_lang": lang,
        "verse_ta": orig,
        "translit": translit,
        "source": source,
        "padavurai": padavurai,
        "meaning": meaning_combined,
        "meaning_en": m_en,
        "meaning_ta": m_ta,
        "meaning_hi": m_hi,
        "meaning_te": m_te,
        "exposition_paragraphs": exposition,
        "key_takeaway": takeaway,
        "story_placement": "inline",
        "story_title": story_t,
        "story_source": story_src,
        "story_paragraphs": story_p,
        "story_moral": story_moral,
        "story_questions": [
            f"'{story_t}' கதையில் நமக்குக் கிடைக்கும் முக்கியப் பாடம் என்ன?",
            f"இக்கதையின் நீதியை உங்கள் அன்றாட வாழ்க்கையில் எவ்வாறு பயன்படுத்துவீர்கள்?",
        ],
        "image": img1,
        "image_2": img2,
        "questions": questions,
        "question_answers": question_answers,
        "duty_3ds": duty_3ds,
        "activity": item["activity"].strip(),
        "parent_note": item["parent_note"].strip(),
        "sacred_text_study": {
            "text_type_ta": text_type_ta,
            "tradition_ta": tradition_ta,
            "stanzas_ta": orig,
            "stanzas_en": f"{translit}\n\n{m_en}",
            "word_by_word": wbw,
            "deep_commentary": deep_commentary,
            "recitation_note": recite,
        },
        "scholarly_reading": scholarly_reading,
    }


CHAPTER_INTROS: dict[str, tuple[str, list[str], str]] = {
    "1": (
        "ஆதி சங்கராச்சாரியார் அருளிய கணேச பஞ்சரத்னம் மற்றும் ஔவையாரின் விநாயகர் அகவல் தொடக்க வரிகளை இணைத்து, வெளிநாட்டு இந்தியக் குடும்பக் குழந்தைகளுக்காக வடிவமைக்கப்பட்ட முதல் அத்தியாயம் இது. தினமும் கல்வி மற்றும் செயல்களைத் தொடங்கும்போது இத்துதிகள் மன ஒருமைப்பாட்டையும் தன்னம்பிக்கையையும் அளிக்கின்றன.",
        [
            "கணேச பஞ்சரத்னத்தின் ஐந்து ரத்தினச் சுலோகங்களையும் பலச்ருதியையும் தெளிவாக உச்சரித்தல்.",
            "விநாயகர் அகவலின் தொடக்கத் தமிழ் வரிகளின் பொருளையும் யோகப் பின்னணியையும் அறிதல்.",
            "மூல எழுத்து, ஒலிபெயர்ப்பு, நான்கு மொழிப் பொருள் ஆகியவற்றை இணைத்துப் பயிற்சி செய்தல்.",
        ],
        "கணேசர் · நிலை 2 · 822.1",
    ),
    "2": (
        "சிவபெருமானின் அருவ–உருவ வடிவமான சிவலிங்கத்தைப் போற்றும் லிங்காஷ்டகமும், மூன்று இலைகள் கொண்ட வில்வ அர்ச்சனையின் தத்துவத்தை விளக்கும் பில்வாஷ்டகமும் இவ்வத்தியாயத்தில் இடம்பெற்றுள்ளன. ஆதி சங்கரர் மரபில் போற்றப்படும் இத்துதிகள் மன அமைதியையும் உளத்தூய்மையையும் வளர்க்கின்றன.",
        [
            "லிங்காஷ்டகத்தின் முக்கியச் சுலோகங்களைத் தெளிவான சமஸ்கிருத உச்சரிப்போடு ஓதுதல்.",
            "பில்வாஷ்டகத்தில் கூறப்படும் மூன்று குணங்கள் மற்றும் பணிவுப் பண்பைப் புரிந்துகொள்ளுதல்.",
            "சிவ வழிபாட்டின் எளிமையையும் இயற்கை–அருள் ஒற்றுமையையும் குடும்பத்தில் பகிர்தல்.",
        ],
        "சிவ துதிகள் · நிலை 2 · 822.2",
    ),
    "3": (
        "வல்லபாச்சாரியாரின் இனிமை மிக்க மதுராஷ்டகமும், ஆதி சங்கராச்சாரியாரின் அறிவுப் பெட்டகமான பஜ கோவிந்தமும் இணையும் இவ்வத்தியாயம், பக்தியின் இனிமையையும் வாழ்க்கை விழிப்புணர்வையும் குழந்தைகளுக்கு எளிமையாகக் கற்றுத்தருகிறது.",
        [
            "மதுராஷ்டகத்தின் இனிமையான சந்தத்தில் ஸ்ரீ கிருஷ்ணனின் கருணையை உணர்ந்து பாடுதல்.",
            "பஜ கோவிந்தம் மூலம் நேரத்தின் மதிப்பையும் நல்லோர் நட்பின் (சத்சங்கம்) சக்தியையும் அறிதல்.",
            "பாடல்களின் சொற்பொருளை அன்றாடக் குடும்ப உரையாடலுடன் இணைத்துப் பழகுதல்.",
        ],
        "கிருஷ்ண & ஞானம் · நிலை 2 · 822.3",
    ),
    "4": (
        "அம்பிகையின் வீரத்தையும் கருணையையும் போற்றும் மகிஷாசுர மர்த்தினி (ஐகிரி நந்தினி), அன்னதானப் பெருமையை உணர்த்தும் அன்னபூர்ணா ஸ்தோத்திரம், மற்றும் லலிதா பஞ்சரத்னத்தின் தொடக்கம் ஆகியவற்றை இவ்வத்தியாயம் வழங்குகிறது.",
        [
            "ஐகிரி நந்தினி துதியின் தாள நயத்தோடு தைரியம் மற்றும் நன்மை வெல்லும் என்ற நம்பிக்கையை வளர்த்தல்.",
            "அன்னபூர்ணா ஸ்தோத்திரம் மூலம் உணவின் புனிதத்தையும் பகிர்ந்துண்ணும் பண்பையும் உணர்தல்.",
            "தாய்வழி ஆற்றலின் கருணையையும் ஞானத்தையும் சமஸ்கிருதச் சுலோகங்கள் வழி அறிதல்.",
        ],
        "தேவி துதிகள் · நிலை 2 · 822.4",
    ),
    "5": (
        "கோஸ்வாமி துளசிதாசர் அவதி மொழியில் அருளிய ஹனுமான் சாலீசாவின் முக்கியத் தோஹா–சௌபாயி வரிகளும், ஆதி சங்கராச்சாரியார் அருளிய சுப்ரமணிய புஜங்கத்தின் தொடக்கச் சுலோகங்களும் இவ்வத்தியாயத்தில் இடம்பெற்றுள்ளன.",
        [
            "ஹனுமான் சாலீசாவின் அவதி தேவநாகரி வரிகளைப் பொருள் உணர்ந்து ஓதித் தன்னம்பிக்கையும் பக்தியும் பெறுதல்.",
            "சுப்ரமணிய புஜங்கம் மூலம் முருகப்பெருமானின் ஞானக் கருணையைப் போற்றுதல்.",
            "குருவந்தனம், சேவை, தைரியம் ஆகிய பண்புகளைக் குடும்ப வாழ்க்கையில் கடைப்பிடித்தல்.",
        ],
        "ஹனுமான் & முருகன் · நிலை 2 · 822.5",
    ),
    "6": (
        "திருஞானசம்பந்தர் அருளிய கோளறு திருப்பதிகத்தின் முக்கியப் பாடல்களும், திருநாவுக்கரசர் (அப்பர்) அருளிய காலத்தால் அழியாத தேவார இரத்தினங்களும் இவ்வத்தியாயத்தில் தொகுக்கப்பட்டுள்ளன. அச்சத்தை நீக்கி மன உறுதியைத் தரும் தமிழ் பதிகக் கருவூலம் இது.",
        [
            "கோளறு திருப்பதிகத்தின் தொடக்கப் பாடல்களைச் சந்தத்தோடு ஓதி மன உறுதியை வளர்த்தல்.",
            "அப்பர் சுவாமிகளின் சொற்றுணை வேதியன், மாசில் வீணையும், கூற்றாயினவாறு ஆகிய பாடல்களின் ஆழ்ந்த அன்பை உணர்தல்.",
            "தமிழ்த் திருமுறை பாரம்பரியத்தின் எளிமையான பக்தியையும் பகிர்வுணர்வையும் அறிதல்.",
        ],
        "திருமுறைப் பதிகங்கள் · நிலை 2 · 822.6",
    ),
    "7": (
        "ஆண்டாள் அருளிய திருப்பாவையின் முக்கிய மார்கழிப் பாடல்களும், பெரியாழ்வார் அருளிய திருப்பல்லாண்டுத் தொடக்கமும் இவ்வத்தியாயத்தில் உள்ளன. அதிகாலை விழிப்பு, சமூக ஒற்றுமை, இயற்கை நன்றி, மற்றும் நித்திய மங்களப் பிரார்த்தனை ஆகியவற்றின் அழகிய சங்கமம் இது.",
        [
            "திருப்பாவையின் புகழ்பெற்ற ஆறு பாடல்களைப் பொருள் உணர்ந்து பாடுதல்.",
            "திருப்பல்லாண்டு முதல் பாடலின் வாழ்த்து உணர்வையும் கூட்டுப் பிரார்த்தனை மரபையும் அறிதல்.",
            "வெளிநாட்டில் மார்கழி மற்றும் காலைப் பிரார்த்தனைப் பழக்கத்தை இனிமையாகத் தொடருதல்.",
        ],
        "திருப்பாவை & பல்லாண்டு · நிலை 2 · 822.7",
    ),
}


CHAPTER_DATA: dict[str, list[dict[str, Any]]] = {}

CHAPTER_DATA["1"] = [
    {
        "title_ta": "கணேச பஞ்சரத்னம் (1): முதாகராத்த மோதகம்",
        "title_en": "Ganesha Pancharatnam v1: Mudakaratta Modakam",
        "original_lang": "sa",
        "original_script": (
            "मुदाकरात्तमोदकं सदा विमुक्तिसाधकम् ।\n"
            "कलाधरावतंसकं विलासिलोकरक्षकम् ॥\n"
            "अनायकैकनायकं विनाशितेभदैत्यकम् ।\n"
            "नताशुभाशुनाशकं नमामि तं विनायकम् ॥ १ ॥"
        ),
        "translit": (
            "Mudākarātta-modakaṁ sadā vimukti-sādhakam,\n"
            "Kalādharāvataṁsakaṁ vilāsi-loka-rakṣakam;\n"
            "Anāyakaika-nāyakaṁ vināśitebha-daityakam,\n"
            "Natāśubhāśu-nāśakaṁ namāmi taṁ vināyakam. (1)"
        ),
        "source": "Sri Ganesha Pancharatnam, Verse 1 — Adi Shankaracharya (Public Domain)",
        "padavurai": "मुदा (மகிழ்ச்சியுடன்); करात्तमोदकम् (கையில் மோதகம் ஏந்தியவர்); सदा विमुक्तिसाधकम् (எப்போதும் முக்தியை அருள்பவர்); कलाधरावतंसकम् (பிறைச்சந்திரனை அணிந்தவர்); विलासिलोकरक्षकम् (அழகிய உலகைக் காப்பவர்); अनायकैकनायकम् (நாதனற்றவர்க்கு ஒப்பற்ற நாதன்); विनाशितेभदैत्यकम् (கஜமுகாசுரனை அழித்தவர்); नताशुभाशुनाशकम् (வணங்குவோரின் தீவினையை விரைவில் அழிப்பவர்); नमामि (வணங்குகிறேன்); विनायकम् (விநாயகரை).",
        "meaning_en": "I bow to Lord Vinayaka, who joyfully holds the sweet modaka in His hand, ever grants spiritual liberation, wears the crescent moon as His crest ornament, playfully protects the worlds, is the sole leader of the leaderless, destroyed the elephant-demon, and swiftly removes all misfortune from those who bow to Him.",
        "meaning_ta": "மகிழ்ச்சியுடன் கையில் மோதகத்தை ஏந்தியவரும், எப்போதும் முக்தியை அளிப்பவரும், பிறைச்சந்திரனை முடியில் அணிந்தவரும், உலகைக் காத்தருள்பவரும், துணையற்றோருக்குத் தனித்தலைவரும், கஜமுகாசுரனை அழித்தவரும், தன்னை வணங்குவோரின் துன்பங்களை விரைவில் நீக்குபவருமான ஸ்ரீ விநாயகப் பெருமானை நான் வணங்குகிறேன்.",
        "meaning_hi": "जो प्रसन्नतापूर्वक हाथ में मोदक धारण करते हैं, सदैव मोक्ष प्रदान करने वाले हैं, चंद्रमा को आभूषण रूप में धारण करते हैं, जगत की रक्षा करते हैं, असहायों के एकमात्र नाथ हैं, गजासुर का वध करने वाले हैं और प्रणाम करने वालों के अशुभ को शीघ्र नष्ट करते हैं — उन श्री विनायक को मैं नमन करता हूँ।",
        "meaning_te": "సంతోషంతో చేతిలో మోదకాన్ని ధరించినవాడు, ఎల్లప్పుడూ మోక్షాన్ని ప్రసాదించేవాడు, చంద్రుడిని శిరోభూషణంగా దాల్చినవాడు, లోకాన్ని రక్షించేవాడు, అనాథలకు ఏకైక నాథుడు, గజాసురుని సంహరించినవాడు, నమస్కరించిన వారి అశుభాలను వెంటనే తొలగించేవాడు అయిన శ్రీ వినాయకునికి నేను నమస్కరిస్తున్నాను.",
        "wbw": [
            ("मुदाकरात्तमोदकम्", "joyfully holding a sweet modaka"),
            ("सदा विमुक्तिसाधकम्", "ever granting liberation"),
            ("कलाधरावतंसकम्", "wearing the crescent moon as ornament"),
            ("अनायकैकनायकम्", "sole protector of those without a leader"),
            ("नताशुभाशुनाशकम्", "swift destroyer of devotees' misfortunes"),
        ],
        "deity_context": "மகிழ்ச்சி, பாதுகாப்பு மற்றும் முக்தியை அருளும் ஸ்ரீ விநாயகரின் வடிவத்தை",
        "theme_en": "joyful devotion and fearless beginnings",
        "theme_ta": "மகிழ்ச்சியான பக்தியும் அச்சமற்ற தொடக்கமும்",
        "key_takeaway": "Vinayaka removes inner obstacles and watches over everyone who turns to Him with joy.",
        "commentary_ta": "ஆதி சங்கராச்சாரியார் இயற்றிய கணேச பஞ்சரத்னம் 'புஜங்கப்ரயாதம்' என்ற துள்ளல் சந்தத்தில் அமைந்துள்ளது. முதல் சுலோகத்திலேயே மோதகம் என்ற எளிய குழந்தைகளுக்கான இனிப்பையும், 'விமுக்தி சாதகம்' என்ற உயர்ந்த தத்துவத்தையும் இணைத்துள்ளார்.",
        "commentary_en": "Composed in the lively Bhujangaprayata meter, Adi Shankaracharya's opening jewel blends childlike warmth (the sweet modaka) with supreme philosophy (liberation). Calling Ganesha the protector of the leaderless reassures children and adults alike when facing new schools, countries, or challenges.",
        "recitation_note": "Chant in a steady 4-beat Bhujangaprayata rhythm: da-DA-DA / da-DA-DA. Pause lightly at the vertical bar (।).",
        "story_title": "ஆதி சங்கரரின் கனிவான கணேச தரிசனம்",
        "story_source": "Traditional Advaita Guru-Parampara lore",
        "story_paragraphs": [
            "தனது பாரத யாத்திரையின்போது இளவயது ஆதி சங்கராச்சாரியார் ஒரு விநாயகர் சன்னதியில் நின்று தியானம் செய்தார். அங்கு வந்த குழந்தைகள் மோதகம் வைத்து மகிழ்ச்சியுடன் வணங்குவதைக் கண்டார்.",
            "இறைவனின் கருணை ஞானிகளுக்கு மட்டுமல்ல, அன்போடு சிரிக்கும் குழந்தைகளுக்கும் எளிதில் கிடைப்பதே என உணர்ந்து, தாள நயத்தோடு 'முதாகராத்த மோதகம்' என்ற ஐந்து ரத்தினச் சுலோகங்களைப் பாடினார்.",
        ],
        "story_moral": "தூய மகிழ்ச்சியும் பணிவும் உள்ள இடத்தில் தடைகள் தானாக விலகும்.",
        "activity": "Before starting homework this week, chant verse 1 together once, then name one fear or challenge you are handing over to Ganesha.",
        "parent_note": "Highlight the playful rhythm of Bhujangaprayata meter; Grade 4–6 learners enjoy clapping gently on the stressed syllables while reading the Devanagari.",
    },
    {
        "title_ta": "கணேச பஞ்சரத்னம் (2): நதேதராதி பீகரம்",
        "title_en": "Ganesha Pancharatnam v2: Natetarathi Bhikaram",
        "original_lang": "sa",
        "original_script": (
            "नतेतरातिभीकरं नवोदितार्कभास्वरम् ।\n"
            "नमत्सुरारिनिर्जरं नताधिकापदुद्धरम् ॥\n"
            "सुरेश्वरं निधीश्वरं गजेश्वरं गणेश्वरम् ।\n"
            "महेश्वरं तमाश्रये परात्परं निरन्तरम् ॥ २ ॥"
        ),
        "translit": (
            "Natetarāti-bhīkaraṁ navoditārka-bhāsvaram,\n"
            "Namatsu-rāri-nirjaraṁ natādhikāpad-uddharam;\n"
            "Sureśvaraṁ nidhīśvaraṁ gajeśvaraṁ gaṇeśvaram,\n"
            "Maheśvaraṁ tam āśraye parātparaṁ nirantaram. (2)"
        ),
        "source": "Sri Ganesha Pancharatnam, Verse 2 — Adi Shankaracharya (Public Domain)",
        "padavurai": "नतेतरातिभीकरम् (பணியாத தீயோர்க்கு அச்சம் தருபவர்); नवोदितार्कभास्वरम् (உதய சூரியன் போல ஒளிர்பவர்); नमत्सुरारिनिर्जरम् (தேவர்களும் அசுரர்களும் வணங்குபவர்); नताधिकापदुद्धरम् (பெரும் ஆபத்துகளில் இருந்து காப்பவர்); सुरेश्वरम् (தேவர்களின் தலைவர்); निधीश्वरम् (நவநிதிகளின் அதிபதி); गजेश्वरम् (யானை முகப் பெருமான்); गणेश्वरम् (கணங்களின் தலைவர்); तमाश्रये (அவரைச் சரணடைகிறேன்); निरन्तरम् (எப்போதும்).",
        "meaning_en": "I ever take refuge in that Supreme Lord beyond the supreme—who is formidable to the arrogant who refuse humility, radiant like the newly risen sun, bowed to by gods and reformed foes alike, rescuer from grave calamities, Lord of the celestials, treasures, elephants, and divine hosts.",
        "meaning_ta": "வணங்காமை கொண்ட தீயோருக்கு அச்சமூட்டுபவரும், இளங்கதிரவன் போல் பிரகாசிப்பவரும், தேவர்களும் அசுரர்களும் பணியத் தக்கவரும், பெரும் துன்பங்களிலிருந்து காப்பவரும், தேவர்–செல்வம்–கஜம்–கணங்களின் தலைவருமான பரம்பொருள் விநாயகரை நான் எப்போதும் சரணடைகிறேன்.",
        "meaning_hi": "जो अहंकारी विरोधियों के लिए भयंकर हैं, नवोदित सूर्य के समान तेजस्वी हैं, देवों द्वारा पूजित हैं, भारी विपत्तियों से उबारने वाले हैं — उन देवों, निधियों, गजों और गणों के स्वामी, परात्पर श्री गणेश की मैं निरंतर शरण लेता हूँ।",
        "meaning_te": "వినయం లేని దుష్టులకు భయంకరుడు, ఉదయిస్తున్న సూర్యుని వలె ప్రకాశించేవాడు, దేవతలచే పూజింపబడేవాడు, గొప్ప ఆపదల నుండి కాపాడేవాడు, దేవ-నిధి-గజ-గణములకు అధిపతి అయిన పరాత్పర గణేశుని నేను నిరంతరం ఆశ్రయిస్తున్నాను.",
        "wbw": [
            ("नवोदितार्कभास्वरम्", "radiant like the newly risen sun"),
            ("नताधिकापदुद्धरम्", "lifter out of grave calamities"),
            ("निधीश्वरम्", "Lord of auspicious treasures"),
            ("परात्परम्", "higher than the highest / Supreme"),
            ("निरन्तरम्", "unceasingly, always"),
        ],
        "deity_context": "இளங்கதிரவன் போன்ற ஒளியையும் பெரும் ஆபத்துகளை நீக்கும் அருளையும் உடைய விநாயகரை",
        "theme_en": "inner radiance and humble refuge",
        "theme_ta": "உள்ளொளியும் பணிவான சரணாகதியும்",
        "key_takeaway": "True strength looks like the morning sun—bright, calm, and protective toward the humble.",
        "commentary_ta": "'சுரேஸ்வரம் நிதீஸ்வரம் கஜேஸ்வரம் கணேஸ்வரம்' என்ற நான்கு நாமங்களும் ஒரே வரிசையில் வருவது குழந்தைகளுக்கு உச்சரிக்க மிக இனிமையாகவும், நல்வாழ்வின் அனைத்து நிலைகளிலும் இறைவன் உடன் இருப்பார் என்ற நம்பிக்கையைத் தருவதாகவும் உள்ளது.",
        "commentary_en": "The cascading titles—Suresvara, Nidhisvara, Gajesvara, Ganesvara, Mahesvara—build rhythmic momentum and teach children that humility ('nata') opens the door to protection, whereas stubborn ego creates its own fear.",
        "recitation_note": "Keep the four '-eshvaram' words crisp and even in tempo so the line sounds like temple bells.",
        "story_title": "அதிகாலைச் சூரியனும் யானை நட்பும்",
        "story_source": "Gurukulam Family Parable",
        "story_paragraphs": [
            "பள்ளியில் புதியதாகச் சேர்ந்த மாணவன் தன் தவறை ஒப்புக்கொள்ளத் தயங்கித் தனித்து நின்றான். அவனுடைய பாட்டி அவனிடம் கணேசரின் இரண்டாம் சுலோகத்தின் 'உதய சூரியன்' உவமையைக் கூறினார்.",
            "பணிவுடன் தவறை ஒப்புக்கொண்டு மன்னிப்பு கேட்டபோது, அவனுக்குப் பயமும் நீங்கி நல்ல நண்பர்களும் கிடைத்தனர்; உள்ளத்தில் காலைச் சூரியனைப் போல் ஒளி பிறந்தது.",
        ],
        "story_moral": "பணிவு எப்போதும் பயத்தை நீக்கி ஒளியைக் கொண்டு வரும்.",
        "activity": "Draw a rising sun behind a simple Ganesha emblem and write three strengths you want to shine brightly this month.",
        "parent_note": "Connect 'navoditarka' (morning sun) with your family's morning routine of stepping outside for sunlight and quiet gratitude.",
    },
    {
        "title_ta": "கணேச பஞ்சரத்னம் (3): சமஸ்த லோக சங்கரம்",
        "title_en": "Ganesha Pancharatnam v3: Samasta Loka Shankaram",
        "original_lang": "sa",
        "original_script": (
            "समस्तलोकशंकरं निरस्तदैत्यकुञ्जरम् ।\n"
            "दरेतरोदरं वरं वरेभवक्त्रमक्षरम् ॥\n"
            "कृपाकरं क्षमाकरं मुदाकरं यशस्करम् ।\n"
            "मनस्करं नमस्कृतां नमस्करोमि भास्वरम् ॥ ३ ॥"
        ),
        "translit": (
            "Samasta-loka-śaṅkaraṁ nirasta-daitya-kuñjaram,\n"
            "Daretarodaraṁ varaṁ varebha-vaktram akṣaram;\n"
            "Kṛpākaraṁ kṣamākaraṁ mudākaraṁ yaśaskaram,\n"
            "Manaskaraṁ namaskṛtāṁ namaskaromi bhāsvaram. (3)"
        ),
        "source": "Sri Ganesha Pancharatnam, Verse 3 — Adi Shankaracharya (Public Domain)",
        "padavurai": "समस्तलोकशंकरम् (எல்லா உலகிற்கும் நன்மை செய்பவர்); दरेतरोदरम् (பெரிய வயிற்றை உடையவர்); अक्षरम् (அழிவற்றவர்); कृपाकरम् (கருணை செய்பவர்); क्षमाकरम् (பொறுமை/மன்னிப்பு அருள்பவர்); मुदाकरम् (மகிழ்ச்சி அளிப்பவர்); यशस्करम् (நற்புகழ் தருபவர்); मनस्करम् (தூய மனத்தை அருள்பவர்); भास्वरम् (ஒளிமயமானவர்).",
        "meaning_en": "I bow to the radiant Lord who brings auspicious good to all worlds, vanquished the elephant-demon, bears a large generous belly, is the finest elephant-faced imperishable One, and bestows compassion, forgiveness, joy, noble fame, and a steady pure mind upon all who bow to Him.",
        "meaning_ta": "அனைத்து உலகங்களுக்கும் மங்களத்தைச் செய்பவரும், தீய அசுரனை அழித்தவரும், அழிவற்ற பரம்பொருளும், தன்னை வணங்குபவர்களுக்குக் கருணை, பொறுமை, மகிழ்ச்சி, நற்புகழ் மற்றும் தெளிவான மனத்தை அருள்பவருமான ஒளிமயமான விநாயகரை நான் வணங்குகிறேன்.",
        "meaning_hi": "जो समस्त लोकों का कल्याण करने वाले हैं, अविनाशी गजमुख हैं और नमन करने वालों को कृपा, क्षमा, आनंद, यश तथा निर्मल मन प्रदान करते हैं — उन तेजस्वी श्री गणेश को मैं प्रणाम करता हूँ।",
        "meaning_te": "సమస్త లోకాలకు శుభాన్ని కలిగించేవాడు, నాశనం లేని గజముఖుడు, నమస్కరించే వారికి దయ, క్షమ, ఆనందం, కీర్తి మరియు నిర్మలమైన మనస్సును ప్రసాదించేవాడు అయిన తేజోమయుడైన గణేశునికి నేను నమస్కరిస్తున్నాను.",
        "wbw": [
            ("समस्तलोकशंकरम्", "doer of good to all worlds"),
            ("कृपाकरम्", "source of compassion"),
            ("क्षमाकरम्", "bestower of forgiveness"),
            ("मुदाकरम्", "giver of joy"),
            ("यशस्करम्", "granter of noble reputation"),
        ],
        "deity_context": "கருணை, பொறுமை, மகிழ்ச்சி மற்றும் நற்புகழை அருளும் விநாயகரை",
        "theme_en": "five virtues of a noble mind",
        "theme_ta": "தூய மனத்தின் ஐந்து நற்பண்புகள்",
        "key_takeaway": "Ganesha's grace develops five everyday virtues: compassion, forgiveness, joy, honor, and focus.",
        "commentary_ta": "'க்ருபாகரம் க்ஷமாகரம் முதாகரம் யசஸ்கரம் மனஸ்கரம்' என்ற ஐந்து சொற்களும் நமது குழந்தைகள் வளர்த்துக் கொள்ள வேண்டிய ஐந்து உளவியல் நற்பண்புகளை நேரடியாக நினைவூட்டுகின்றன.",
        "commentary_en": "Line 3 is a ready-made character checklist for families: krpa (kindness), kshama (forgiveness), muda (cheerfulness), yasas (good character/fame), and manas (clarity of mind). Every chant becomes an affirmation of these virtues.",
        "recitation_note": "Emphasize the repeating '-karam' cadence softly, letting each virtue resonate for a moment.",
        "story_title": "பெரிய வயிறும் பெரிய மனமும்",
        "story_source": "Traditional Symbolism Teaching",
        "story_paragraphs": [
            "குழந்தை ஒருநாள் தன் தந்தையிடம், 'ஏன் கணேசருக்குப் பெரிய வயிறு இருக்கிறது?' என்று கேட்டது. தந்தை புன்னகைத்து, 'நல்லதையும் கடினமானதையும் அமைதியாக ஜீரணித்துக் கொள்ளும் பெரிய மனதின் அடையாளம் அது' என்றார்.",
            "அன்றிலிருந்து கோபம் வரும்போதெல்லாம் அந்தக் குழந்தை கணேசரை நினைத்து, கருணை (கிருபா) மற்றும் மன்னிப்பு (க்ஷமா) என்ற இரு வார்த்தைகளைச் சொல்லி அமைதியாகப் பழகியது.",
        ],
        "story_moral": "பெரிய மனம் என்பது பிறரின் குறைகளை மன்னித்து மகிழ்ச்சியாக ஏற்றுக்கொள்வதே.",
        "activity": "Pick one of the five virtues (kindness, forgiveness, joy, good name, calm mind) as your family's theme for each weekday.",
        "parent_note": "When resolving sibling disagreements, gently ask which of the '-karam' gifts helps right now: kshama (forgiveness) or krpa (kindness).",
    },
    {
        "title_ta": "கணேச பஞ்சரத்னம் (4): அகிஞ்சனார்த்தி மார்ஜனம்",
        "title_en": "Ganesha Pancharatnam v4: Akinchanarti Marjanam",
        "original_lang": "sa",
        "original_script": (
            "अकिञ्चनार्तिमार्जनं चिरन्तनोक्तिभाजनम् ।\n"
            "पुरारिपूर्वनन्दनं सुरारिगर्वचर्वणम् ॥\n"
            "प्रपञ्चनाशभीषणं धनञ्जयादिभूषणम् ।\n"
            "कपोलदानवारणं भजे पुराणवारणम् ॥ ४ ॥"
        ),
        "translit": (
            "Akiñcanārti-mārjanaṁ cirantanokti-bhājanam,\n"
            "Purāri-pūrva-nandanaṁ surāri-garva-carvaṇam;\n"
            "Prapañca-nāśa-bhīṣaṇaṁ dhanañjayādi-bhūṣaṇam,\n"
            "Kapola-dāna-vāraṇaṁ bhaje purāṇa-vāraṇam. (4)"
        ),
        "source": "Sri Ganesha Pancharatnam, Verse 4 — Adi Shankaracharya (Public Domain)",
        "padavurai": "अकिञ्चनार्तिमार्जनम् (ஏழைகள்/துயருற்றவரின் வலியைத் துடைப்பவர்); चिरन्तनोक्तिभाजनम् (பழமையான வேத மொழிகளால் போற்றப்படுபவர்); पुरारिपूर्वनन्दनम् (சிவபெருமானின் மூத்த புதல்வர்); सुरारिगर्वचर्वणम् (தீயவர்களின் ஆணவத்தை அடக்குபவர்); पुराणवारणम् (ஆதிப் பழமையான யானை முகப் பெருமான்); भजे (வணங்குகிறேன்).",
        "meaning_en": "I worship the ancient Elephant-faced Lord who wipes away the distress of the humble and needy, is praised in timeless Vedic utterances, is the eldest son of Lord Shiva, humbles the arrogance of foes of dharma, and wears sacred fire and celestial radiance as His ornament.",
        "meaning_ta": "உதவியற்றோரின் துயரத்தைத் துடைத்தெறிபவரும், தொன்மையான வேத வாக்குகளால் போற்றப்படுபவரும், சிவபெருமானின் மூத்த புதல்வரும், ஆணவத்தை அடக்குபவரும், ஆதிப் பழமையான யானை முகப் பெருமானுமான விநாயகரை நான் போற்றி வணங்குகிறேன்.",
        "meaning_hi": "जो दीन-दुखियों की पीड़ा हरने वाले हैं, प्राचीन वेदों द्वारा स्तुत हैं, भगवान शिव के ज्येष्ठ पुत्र हैं और अहंकार का नाश करते हैं — उन सनातन गजमुख प्रभु का मैं भजन करता हूँ।",
        "meaning_te": "దీనుల బాధలను తుడిచివేసేవాడు, పురాతన వేద వాక్కులచే స్తుతింపబడేవాడు, శివుని జ్యేష్ఠ పుత్రుడు, దుష్టుల గర్వాన్ని అణచేవాడు అయిన ఆది గజముఖుని నేను భజిస్తున్నాను.",
        "wbw": [
            ("अकिञ्चनार्तिमार्जनम्", "wiper away of the humble's sorrow"),
            ("चिरन्तनोक्तिभाजनम्", "praised by ancient scriptures"),
            ("पुरारिपूर्वनन्दनम्", "eldest son of Shiva"),
            ("पुराणवारणम्", "ancient, timeless Elephant Lord"),
            ("भजे", "I adore / worship"),
        ],
        "deity_context": "துயருற்றோரின் கண்ணீரைத் துடைக்கும் ஆதி விநாயகரை",
        "theme_en": "empathy for the needy and timeless heritage",
        "theme_ta": "எளியோரிடம் இரக்கமும் தொன்மையான பாரம்பரியமும்",
        "key_takeaway": "True worship begins when we wipe away someone else's worry, just as Vinayaka does.",
        "commentary_ta": "'அகிஞ்சனார்த்தி மார்ஜனம்' என்பது 'ஏதுமற்ற எளியோரின் துயரத்தைத் துடைப்பவன்' என்ற மிகக் கருணையான பொருளைத் தருகிறது. செல்வம் அல்லது அதிகாரம் இல்லாதவர்க்கும் இறைவன் மிக அருகில் இருக்கிறான் என்பது இதன் மையக் கருத்து.",
        "commentary_en": "The opening compound 'akincana-arti-marjanam' literally means wiping away the pain of those who have nothing. It reminds modern families that dharma is inseparable from caring for people who feel small, lonely, or left out.",
        "recitation_note": "Articulate the nasal 'ñc' in akiñcanārti and the crisp 'j' in mārjanam gently.",
        "story_title": "மண் கணேசனும் உதவிய நண்பனும்",
        "story_source": "Global NRI Classroom Story",
        "story_paragraphs": [
            "பள்ளியில் புதிதாகச் சேர்ந்த ஒரு மாணவிக்கு உள்ளூர் மொழி புரியாததால் மதிய உணவின்போது தனியாக உட்கார்ந்திருந்தாள். மற்றொரு மாணவன் அவளிடம் சென்று புன்னகைத்துப் பேசித் தன் நண்பர்களுடன் அழைத்துச் சென்றான்.",
            "அன்றைய மாலை அவனது தாய் இந்த சுலோகத்தைப் படித்து, 'யாரும் இல்லாதவர்க்குத் துயரம் நீக்குபவனே விநாயகன்; இன்று நீ அவரது பணியைத்தான் செய்தாய்' என்று பாராட்டினார்.",
        ],
        "story_moral": "தனிமையில் இருப்பவருக்குக் கைகொடுப்பதே மிகச்சிறந்த பூஜை.",
        "activity": "Notice one person at school or in your neighborhood who looks quiet or new this week, and offer a kind greeting or small act of help.",
        "parent_note": "This verse naturally introduces service (seva) alongside chanting—ask your child who might need a kind word tomorrow.",
    },
    {
        "title_ta": "கணேச பஞ்சரத்னம் (5): நிதாந்த காந்த தந்த காந்தி",
        "title_en": "Ganesha Pancharatnam v5: Nitanta Kanta Danta",
        "original_lang": "sa",
        "original_script": (
            "नितान्तकान्तदन्तकान्तिमन्तकान्तकात्मजम् ।\n"
            "अचिन्त्यरूपमन्तहीनमन्तरायकृन्तनम् ॥\n"
            "हृदन्तरे निरन्तरं वसन्तमेव योगिनां ।\n"
            "तमेकदन्तमेव तं विचिन्तयामि सन्ततम् ॥ ५ ॥"
        ),
        "translit": (
            "Nitānta-kānta-danta-kāntim antakāntakātmajam,\n"
            "Acintya-rūpam anta-hīnam antarāya-kṛntanam;\n"
            "Hṛdantare nirantaraṁ vasantam eva yogināṁ,\n"
            "Tam eka-dantam eva taṁ vicintayāmi santatam. (5)"
        ),
        "source": "Sri Ganesha Pancharatnam, Verse 5 — Adi Shankaracharya (Public Domain)",
        "padavurai": "नितान्तकान्तदन्तकान्तिम् (மிக அழகிய தந்த ஒளியுடையவர்); अन्तकान्तकात्मजम् (காலனை வென்ற சிவனின் மகன்); अचिन्त्यरूपम् (மனத்திற்கு எட்டாத வடிவத்தினர்); अन्तहीनम् (முடிவில்லாதவர்); अन्तरायकृन्तनम् (தடைகளை வேரறுப்பவர்); हृदन्तरे (இதயத்தின் உள்ளே); योगिनाम् (யோகிகளின்); एकदन्तम् (ஒற்றைத் தந்தப் பெருமான்); विचिन्तयामि सन्ततम् (எப்போதும் தியானிக்கிறேன்).",
        "meaning_en": "I constantly meditate upon that single-tusked Lord, whose radiant tusk shines with exceeding beauty, the son of Shiva (conqueror of death), boundless and beyond thought, cutter of all obstacles, who dwells eternally within the hearts of yogis.",
        "meaning_ta": "மிக அழகான ஒளிவீசும் தந்தத்தை உடையவரும், காலனை வென்ற சிவபெருமானின் புதல்வரும், அளவிட முடியாத வடிவத்தவரும், எல்லையற்றவரும், தடைகளை அறுப்பவரும், யோகிகளின் இதயத்தில் எப்போதும் உறைபவருமான ஒற்றைத் தந்தப் பெருமானை நான் இடையறாது தியானிக்கிறேன்.",
        "meaning_hi": "जिनका सुंदर दंत अत्यंत प्रकाशमान है, जो कालजयी शिव के पुत्र हैं, अचिन्त्य, अनंत और सभी विघ्नों को काटने वाले हैं तथा योगियों के हृदय में सदैव निवास करते हैं — उन एकदंत श्री गणेश का मैं निरंतर ध्यान करता हूँ।",
        "meaning_te": "అత్యంత సుందరమైన దంతకాంతి కలవాడు, మృత్యుంజయుడైన శివుని పుత్రుడు, అనంతమైనవాడు, విఘ్నాలన్నింటినీ తొలగించేవాడు మరియు యోగుల హృదయాలలో నిత్యం నివసించేవాడు అయిన ఆ ఏకదంతుని నేను సతతం ధ్యానిస్తున్నాను.",
        "wbw": [
            ("अन्तरायकृन्तनम्", "cutter of inner & outer obstacles"),
            ("हृदन्तरे", "within the heart"),
            ("निरन्तरम्", "continuously"),
            ("एकदन्तम्", "single-tusked Lord (Ekadanta)"),
            ("विचिन्तयामि", "I contemplate / meditate"),
        ],
        "deity_context": "இதயக் கோயிலில் எப்போதும் வாழும் ஒற்றைத் தந்தப் பெருமானை",
        "theme_en": "inner stillness and meditation",
        "theme_ta": "அக அமைதியும் தியானமும்",
        "key_takeaway": "Ganesha does not live only in far-away temples—He dwells quietly inside every calm, loving heart.",
        "commentary_ta": "இந்த ஐந்தாம் ரத்தினத்தில் 'அந்த' என்ற ஒலி பலமுறை வந்து மிகச் சிறந்த சொல்நயத்தைத் தருகிறது. 'ஹ்ருதந்தரே நிரந்தரம் வசந்தமேவ' — இறைவன் நமது இதயத்திற்கு உள்ளேயே அமைதியாக வாழ்கிறான் என்பதைக் குழந்தைகளுக்கு மிக எளிதாக உணர்த்தலாம்.",
        "commentary_en": "Notice the masterly wordplay on 'anta' (end/heart/within): antakantaka, antahinam, antaraya, hrdantare, nirantaram, ekadantam, santatam. This verse pivots from outer stories to quiet inner meditation—the heart is the closest temple.",
        "recitation_note": "Slow down slightly on the final line 'Tam ekadantam eva tam vicintayāmi santatam' and sit silently for 5 seconds afterwards.",
        "story_title": "மகாபாரதமும் ஒற்றைத் தந்தமும்",
        "story_source": "Traditional Mahabharata & Puranic Lore",
        "story_paragraphs": [
            "வியாச மகரிஷி மகாபாரதத்தை வேகமாகச் சொல்ல, விநாயகர் எழுதுகோல் இல்லாமல் நின்று போனபோது, நல்ல பணி தடைப்படக் கூடாது என்பதற்காகத் தன் ஒற்றைத் தந்தத்தைத் தானே உடைத்து எழுத்தாணியாகக் கொண்டார்.",
            "தியாகமும் ஒருமைப்பட்ட மனமும் இருந்தால் எந்தப் பெரிய பணியும் தடையின்றி நிறைவேறும் என்பதை இந்த ஏகதந்த வடிவம் நமக்குக் கற்றுத் தருகிறது.",
        ],
        "story_moral": "உயரிய அறிவுப் பணிக்காகத் தன்னலமின்றி உழைப்பதே உண்மையான வெற்றி.",
        "activity": "After chanting verse 5, close your eyes for three slow breaths and imagine a calm, bright lamp glowing gently inside your heart.",
        "parent_note": "Remind children that even when far from ancestral temples, the Ganesha inside 'hrdantare' (the heart) travels everywhere with them.",
    },
    {
        "title_ta": "கணேச பஞ்சரத்னம் பலச்ருதி: மஹாகணேச பஞ்சரத்னம்",
        "title_en": "Ganesha Pancharatnam Phalasruti",
        "original_lang": "sa",
        "original_script": (
            "महागणेशपञ्चरत्नमादरेण योऽन्वहम् ।\n"
            "प्रजल्पति प्रभातके हृदि स्मरन्गणेश्वरम् ॥\n"
            "अरोगतामदोषतां सुसाहितीं सुपुत्रताम् ।\n"
            "समाहितायुराष्टभूतिमभ्युपैति सोऽचिरात् ॥ ६ ॥"
        ),
        "translit": (
            "Mahāgaṇeśa-pañcaratnam ādareṇa yo 'nvahaṁ,\n"
            "Prajalpati prabhātake hṛdi smaran gaṇeśvaram;\n"
            "Arogatām adoṣatāṁ susāhitīṁ suputratām,\n"
            "Samāhitāyur aṣṭa-bhūtim abhyupaiti so 'cirāt. (6)"
        ),
        "source": "Sri Ganesha Pancharatnam, Phalasruti (Verse 6) — Adi Shankaracharya (Public Domain)",
        "padavurai": "आदरेण (மரியாதையுடனும் அன்புடனும்); अन्वहम् (தினமும்); प्रभातके (அதிகாலையில்); हृदि स्मरन् (இதயத்தில் நினைத்து); अरोगताम् (நல்ல ஆரோக்கியம்); अदोषाताम् (குற்றமற்ற நற்பண்பு); सुसाहितीम् (இலக்கிய/கல்வி மேன்மை); सुपुत्रताम् (நன்மக்கள் பேறு); समाहितायुः (அமைதியான நீண்ட ஆயுள்); अष्टभूतिम् (எட்டு வகை செல்வங்கள்); अचिरात् (விரைவில்).",
        "meaning_en": "Whoever recites these five jewels of Maha Ganesha every morning with love and reverence, remembering the Lord in the heart, soon attains good health, blameless character, fine learning and eloquence, noble progeny, long composed life, and eightfold auspicious prosperity.",
        "meaning_ta": "மஹாகணேச பஞ்சரத்னத்தை அன்போடும் மரியாதையோடும் தினமும் அதிகாலையில் இதயத்தில் விநாயகரை நினைத்து ஓதுபவர்கள் விரைவில் நல்ல ஆரோக்கியம், குற்றமற்ற நற்பண்பு, சிறந்த கல்வி–இலக்கிய அறிவு, நன்மக்கள், அமைதியான நீண்ட ஆயுள் மற்றும் எட்டு வகை ஐஸ்வர்யங்களைப் பெறுவார்கள்.",
        "meaning_hi": "जो प्रतिदिन प्रातःकाल हृदय में श्री गणेश का स्मरण करते हुए श्रद्धापूर्वक इस महागणेश पंचरत्न का पाठ करता है, वह शीघ्र ही आरोग्य, निर्दोष चरित्र, सुंदर विद्या, सुपुत्र, शांत दीर्घायु और अष्ट समृद्धियाँ प्राप्त करता है।",
        "meaning_te": "ఎవరు ప్రతిరోజూ ఉదయం హృదయంలో గణేశుని స్మరిస్తూ భక్తితో ఈ మహాగణేశ పంచరత్నాన్ని పఠిస్తారో, వారు త్వరలోనే ఆరోగ్యం, నిర్దోషమైన గుణం, చక్కని విద్య, సత్పుత్రులు, శాంతమైన దీర్ఘాయువు మరియు అష్ట ఐశ్వర్యాలను పొందుతారు.",
        "wbw": [
            ("आदरेण", "with love and reverence"),
            ("प्रभातके", "in the early morning"),
            ("अरोगताम्", "good health"),
            ("सुसाहितीम्", "mastery of good literature & learning"),
            ("समाहितायुः", "a calm, balanced long life"),
        ],
        "deity_context": "காலை நேரப் பாராயணத்தின் பயனான ஆரோக்கியம், கல்வி மற்றும் நற்பண்புகளை",
        "theme_en": "the blessing of consistent morning practice",
        "theme_ta": "தொடர்ச்சியான காலைப் பிரார்த்தனையின் நன்மைகள்",
        "key_takeaway": "Consistency with love ('adarena') brings balanced health, noble character, and strong learning.",
        "commentary_ta": "'பலச்ருதி' என்பது ஒரு ஸ்தோத்திரத்தைத் தொடர்ந்து ஓதுவதால் கிடைக்கும் உளவியல் மற்றும் ஆன்மீகப் பயன்களைக் கூறுவது. இங்கு முதலில் 'அரோகதாம்' (உடல்நலம்), பிறகு 'அதோஷதாம்' (நற்பண்பு), பிறகு 'சுசாஹிதீம்' (கல்வி) என்று மிகச் சரியான வாழ்க்கை வரிசை கொடுக்கப்பட்டுள்ளது.",
        "commentary_en": "A Phalasruti states the fruits of steady practice. Notice the wise order of blessings: health first (arogatam), blameless character second (adoshatam), love of learning and literature third (susahitim), then family harmony and a peaceful life.",
        "recitation_note": "Recite all 5 verses plus this Phalasruti together on Sundays or before exams for a complete 2-minute chant.",
        "story_title": "சின்னத் துளி, பெரிய அருவி",
        "story_source": "Daily Sadhana Example",
        "story_paragraphs": [
            "ஒரு குடும்பம் தினமும் காலை சிற்றுண்டிக்கு முன்பு இரண்டு நிமிடங்கள் கணேச பஞ்சரத்னம் ஓதுவதை வழக்கமாக்கியது. சில வாரங்களிலேயே குழந்தைகள் தாங்களாகவே பாடலைத் தெளிவாகப் பாடத் தொடங்கினர்.",
            "அவசரப்படாமல் அன்போடும் மரியாதையோடும் தொடர்ந்து செய்த சிறிய பயிற்சி, அந்த வீட்டின் காலை நேரத்தை அமைதியானதும் மகிழ்ச்சியானதுமான தொடக்கமாக மாற்றியது.",
        ],
        "story_moral": "அன்போடு தினமும் செய்யும் சிறு பயிற்சியே பெரும் மாற்றத்தைக் கொண்டு வரும்.",
        "activity": "Place a small weekly chart on the fridge and add a star each morning your family recites the complete Ganesha Pancharatnam.",
        "parent_note": "Even reciting one verse together on busy school days counts—focus on joy and consistency ('adarena' + 'anvaham').",
    },
    {
        "title_ta": "விநாயகர் அகவல் தொடக்க வரிகள் (ஔவையார்)",
        "title_en": "Vinayagar Agaval Opening Lines (Avvaiyar)",
        "original_lang": "ta",
        "original_script": (
            "சீதக் களபச் செந்தாமரைப் பூம்\n"
            "பாதச் சிலம்பு பலஇசை பாடப்\n"
            "பொன்னரை ஞாணும் பூந்துகில் ஆடையும்\n"
            "வன்ன மருங்கில் வளர்ந்தழ கெறிப்பப்\n"
            "பேழை வயிறும் பெரும்பாரக் கோடும்\n"
            "வேழ முகமும் விளங்குசிந் தூரமும்"
        ),
        "translit": (
            "Sītak kaḷabac centāmaraip pūm\n"
            "Pādac cilambu pala-isai pāḍap\n"
            "Ponnarai ñāṇum pūntugil āḍaiyum\n"
            "Vanna maruṅgil vaḷarndazhagerippap\n"
            "Pēzhai vayirum perumbārak kōḍum\n"
            "Vēzha mugamum viḷaṅgu-sindūramum"
        ),
        "source": "Vinayagar Agaval, Lines 1–6 — Avvaiyar (Public Domain Tamil Classic)",
        "padavurai": "சீதக் களபம் (குளிர்ந்த சந்தனக் கலவை); செந்தாமரைப் பூம்பாதம் (செந்தாமரை போன்ற திருவடி); சிலம்பு (காலில் அணியும் சிலம்பு); பொன்னரைஞாண் (பொன் அரைஞாண் கயிறு); பூந்துகில் (பட்டாடை); பேழை வயிறு (பெரிய வயிறு); பெரும்பாரக் கோடு (பெரிய தந்தம்); வேழ முகம் (யானை முகம்); சிந்தூரம் (நெற்றியில் ஒளிரும் சிந்தூரம்).",
        "meaning_en": "With cool fragrant sandalwood paste adorning His lotus-red feet where anklets sing many melodies, a golden waist-cord and fine silk garments shining brightly at His waist, a vast generous belly, a mighty tusk, an elephant face, and glowing vermilion on His forehead (we contemplate Lord Vinayaka).",
        "meaning_ta": "குளிர்ந்த சந்தனமும் செந்தாமரை மலரும் ஒத்த திருவடிகளில் சிலம்புகள் பல இசை பாட, பொன் அரைஞாணும் மென்மையான பட்டாடையும் இடுப்பில் அழகொளிர, பெரிய வயிறும், வலிமையான தந்தமும், யானை முகமும், நெற்றியில் ஒளிரும் சிந்தூரமும் உடைய விநாயகப் பெருமானைத் தியானிக்கிறோம்.",
        "meaning_hi": "शीतल चंदन सुशोभित लाल कमल जैसे चरणों में बजते नूपुर, स्वर्ण कमरबंध और रेशमी वस्त्र, विशाल उदर, महाकाय दंत, गजमुख और चमकते सिंदूर वाले श्री विनायक का हम ध्यान करते हैं।",
        "meaning_te": "చల్లని గంధంతో అలంకరించబడిన ఎర్ర తామర వంటి పాదాలపై గజ్జెలు పలు రాగాలు పాడగా, బంగారు మొలతాడు, పట్టువస్త్రం, పెద్ద పొట్ట, గొప్ప దంతం, ఏనుగు ముఖం మరియు నుదుట మెరిసే సిందూరంతో ఉన్న శ్రీ వినాయకుని ధ్యానిస్తున్నాము.",
        "wbw": [
            ("சீதக் களபம்", "cool fragrant sandalwood paste"),
            ("செந்தாமரைப் பூம்பாதம்", "red lotus-like sacred feet"),
            ("பொன்னரைஞாண்", "golden waist-cord"),
            ("வேழ முகம்", "elephant face"),
            ("விளங்கு சிந்தூரம்", "glowing sacred vermilion"),
        ],
        "deity_context": "அறிவுத் தாயாகிய ஔவையார் வருணிக்கும் அழகிய விநாயகரின் திருவுருவத்தை",
        "theme_en": "vivid Tamil devotional imagery and poetic beauty",
        "theme_ta": "தமிழ் பக்தி இலக்கியத்தின் எழில்மிகு வருணனை",
        "key_takeaway": "Avvaiyar paints Vinayaka from feet to forehead so the mind easily remembers His gentle, joyful presence.",
        "commentary_ta": "ஔவையார் அருளிய விநாயகர் அகவல் 72 அடிகளைக் கொண்ட அரிய யோக–பக்தித் தமிழ் நூலாகும். முதல் 6 அடிகள் 'பாதாதி கேச' முறையில் திருவடிகளில் தொடங்கி முகம் வரை கணேசரின் அழகைக் காட்சிப்படுத்துகின்றன.",
        "commentary_en": "Avvaiyar's 72-line Vinayagar Agaval is a treasured pillar of Tamil wisdom and yoga. These opening six lines follow the classical 'padadi-kesa' style—meditating gently from the feet upward to the face—making it easy for children to visualize the poem.",
        "recitation_note": "Read in a gentle, flowing Tamil rhythm (Asiriyappa meter), letting the vowel rhymes (mozhi-etugai) ring clearly.",
        "story_title": "ஔவையாரின் அமைதி வழிபாடு",
        "story_source": "Tamil Literary Tradition",
        "story_paragraphs": [
            "சுந்தரரும் சேரமான் பெருமாளும் திருக்கயிலாயம் செல்லப் புறப்பட்டபோது, அவசரப்படாமல் அமைதியாக அமர்ந்து விநாயகரைப் பூஜித்து ஔவையார் இந்த அகவலைப் பாடியதாக மரபு கூறுகிறது.",
            "உள்ளன்போடு விநாயகரைப் போற்றிய ஔவையார், அவர்களுக்கு முன்னதாகவே அருள் பெற்றதாகப் பெரியோர்கள் சொல்கிறார்கள்.",
        ],
        "story_moral": "அவசரத்தை விட அமைதியான பக்தியே நம்மை உயர்ந்த இடத்திற்கு அழைத்துச் செல்லும்.",
        "activity": "Listen closely to the Tamil words and sketch three details Avvaiyar mentions (lotus feet, golden waist-cord, glowing sindooram).",
        "parent_note": "Celebrate how Tamil and Sanskrit poems in this chapter sit side by side—both describe the very same joyful Vinayaka.",
    },
]

CHAPTER_DATA["2"] = [
    {
        "title_ta": "லிங்காஷ்டகம் (1): பிரம்ம முராரி சுரார்ச்சித லிங்கம்",
        "title_en": "Lingashtakam v1: Brahma Murari Surarchita",
        "original_lang": "sa",
        "original_script": (
            "ब्रह्ममुरारिसुरार्चितलिङ्गं\n"
            "निर्मलभासितशोभितलिङ्गम् ।\n"
            "जन्मजदुःखविनाशकलिङ्गं\n"
            "तत्प्रणमामि सदाशिवलिङ्गम् ॥ १ ॥"
        ),
        "translit": (
            "Brahma-murāri-surārcita-liṅgaṁ\n"
            "Nirmala-bhāsita-śobhita-liṅgam;\n"
            "Janmaja-duḥkha-vināśaka-liṅgaṁ\n"
            "Tat-praṇamāmi sadāśiva-liṅgam. (1)"
        ),
        "source": "Lingashtakam, Verse 1 — Traditional Stotra (Public Domain)",
        "padavurai": "ब्रह्म (பிரம்மதேவன்); मुरारि (மகாவிஷ்ணு); सुर (தேவர்கள்); अर्चित (பூஜிக்கப்படும்); निर्मलभासित (தூய ஒளியால் பிரகாசிக்கும்); जन्मजदुःख (பிறப்பால் வரும் துயரங்களை); विनाशक (அழிக்கும்); तत् प्रणमामि (அதை வணங்குகிறேன்); सदाशिवलिङ्गम् (மங்களமயமான சதாசிவ லிங்கத்தை).",
        "meaning_en": "I bow to that eternal auspicious Shiva Lingam, worshipped by Brahma, Vishnu (Murari), and all celestials, radiant with pure spotless light, and the destroyer of sorrows born of the cycle of birth and rebirth.",
        "meaning_ta": "பிரம்மன், மகாவிஷ்ணு மற்றும் தேவர்களால் பூஜிக்கப்படுவதும், மாசற்ற தூய ஒளியால் பிரகாசிப்பதும், பிறப்பு–இறப்பால் வரும் துன்பங்களை அழிப்பதுமான அந்த மங்களமயமான சதாசிவ லிங்கத்தை நான் வணங்குகிறேன்.",
        "meaning_hi": "जो ब्रह्मा, विष्णु (मुरारि) और देवताओं द्वारा पूजित है, निर्मल प्रकाश से सुशोभित है और जन्म-मृत्यु के दुखों का नाश करने वाला है — उस सदाशिव लिंग को मैं प्रणाम करता हूँ।",
        "meaning_te": "బ్రహ్మ, విష్ణువు (మురారి) మరియు దేవతలచే పూజింపబడేది, నిర్మలమైన కాంతితో శోభిల్లేది, జన్మదుఃఖాలను నాశనం చేసేది అయిన ఆ సదాశివ లింగానికి నేను నమస్కరిస్తున్నాను.",
        "wbw": [
            ("ब्रह्ममुरारिसुरार्चित", "worshipped by Brahma, Vishnu & gods"),
            ("निर्मलभासितशोभित", "shining with pure spotless light"),
            ("जन्मजदुःखविनाशक", "destroyer of sorrows of birth"),
            ("तत् प्रणमामि", "to That I bow"),
            ("सदाशिवलिङ्गम्", "eternal auspicious Shiva Lingam"),
        ],
        "deity_context": "தூய ஒளி வடிவான சதாசிவ லிங்கத்தைப் போற்றும்",
        "theme_en": "pure light and reverence beyond forms",
        "theme_ta": "தூய ஒளியும் உருவத்திற்கு அப்பாற்பட்ட இறைஉணர்வும்",
        "key_takeaway": "The Shiva Lingam symbolizes boundless, spotless consciousness worshipped by all gods alike.",
        "commentary_ta": "'லிங்கம்' என்ற சமஸ்கிருதச் சொல்லுக்கு 'அடையாளம்' என்று பொருள். பிரம்மா, விஷ்ணு, தேவர்கள் அனைவரும் ஒன்றாகப் போற்றும் அந்தப் பரம்பொருளின் தூய ஒளியையே இவ்வரி குறிப்பிடுகிறது.",
        "commentary_en": "In Sanskrit, 'lingam' means a sign or marker—here, the calm, formless pillar of pure light beyond human divisions. Saying Brahma and Vishnu both honor it teaches unity across Hindu traditions.",
        "recitation_note": "Keep a gentle downward pause on each 'lingam', matching the peaceful rhythm of temple chanting.",
        "story_title": "ஒளித் தூணும் பணிவும்",
        "story_source": "Shiva Purana — Lingodbhava Lore",
        "story_paragraphs": [
            "பிரம்மனும் விஷ்ணுவும் 'யார் பெரியவர்?' என விவாதித்தபோது, அவர்களுக்கு நடுவே அடியும் முடியும் தெரியாத மாபெரும் ஒளித் தூணாகச் சிவபெருமான் தோன்றினார்.",
            "இறைவனின் எல்லையற்ற பெருமையை உணர்ந்து இருவரும் பணிவுடன் வணங்கினர்; ஆணவம் மறைந்த இடத்தில் அமைதி தோன்றியது.",
        ],
        "story_moral": "எல்லையற்ற உண்மையின் முன் பணிவாக நிற்பதே உண்மையான ஞானம்.",
        "activity": "Observe a lit clay or brass lamp quietly for 30 seconds and talk about how one flame lights the whole room without growing smaller.",
        "parent_note": "Explain 'lingam' simply as a symbol of boundless light and stillness—just like a calm flame or night sky.",
    },
    {
        "title_ta": "லிங்காஷ்டகம் (2): ஜன்ம துக்க விநாசகம் & சர்வ சுகந்தி",
        "title_en": "Lingashtakam v2: Janma Duhkha Vinashakam (Focus) & Sarva Sugandhi",
        "original_lang": "sa",
        "original_script": (
            "सर्वसुगन्धिसुलेपितलिङ्गं\n"
            "बुद्धिविवर्धनकारणलिङ्गम् ।\n"
            "सिद्धसुरासुरवन्दितलिङ्गं\n"
            "तत्प्रणमामि सदाशिवलिङ्गम् ॥ ३ ॥"
        ),
        "translit": (
            "Sarva-sugandhi-sulepita-liṅgaṁ\n"
            "Buddhi-vivardhana-kāraṇa-liṅgam;\n"
            "Siddha-surāsura-vandita-liṅgaṁ\n"
            "Tat-praṇamāmi sadāśiva-liṅgam. (3)"
        ),
        "source": "Lingashtakam, Verse 3 (paired with v1 motif: Janmaja-duḥkha-vināśaka-liṅgam) — Public Domain",
        "padavurai": "सर्वसुगन्धि (அனைத்து நறுமணங்களாலும்); सुलेपित (அழகாகப் பூசப்பட்ட); बुद्धिविवर्धनकारण (அறிவைப் பெருக்கும் காரணமாகிய); सिद्धसुरासुरवन्दित (சித்தர்கள், தேவர்கள், அசுரர்களால் வணங்கப்படுவது); सदाशिवलिङ्गम् (சதாசிவ லிங்கத்தை).",
        "meaning_en": "I bow to that eternal auspicious Shiva Lingam, beautifully anointed with all sweet fragrances, the source that expands and sharpens intellect and wisdom, and revered by sages (Siddhas), gods, and reformed foes alike. (Paired with the v1 contemplation: 'Janmaja-duḥkha-vināśaka-liṅgam'—destroyer of life's deep sorrows.)",
        "meaning_ta": "சந்தனம் முதலிய எல்லா நறுமணங்களாலும் பூசப்படுவதும், நமது புத்தியையும் அறிவையும் வளர்க்கும் காரணமாக இருப்பதும், சித்தர்கள், தேவர்கள் மற்றும் அசுரர்களால் வணங்கப்படுவதுமான சதாசிவ லிங்கத்தை வணங்குகிறேன். (இத்துடன் முதல் சுலோகத்தின் 'ஜன்மஜ துக்க விநாசக லிங்கம்' என்ற பிறவித் துயர் நீக்கும் சிந்தனையையும் இணைத்துத் தியானிப்போம்.)",
        "meaning_hi": "जो समस्त सुगंधित द्रव्यों से भलीभाँति सुशोभित है, बुद्धि और विवेक को बढ़ाने का कारण है तथा सिद्धों, देवों और असुरों द्वारा वंदित है — उस सदाशिव लिंग को मैं प्रणाम करता हूँ। (प्रथम श्लोक के 'जन्मजदुःखविनाशक' भाव सहित)।",
        "meaning_te": "సమస్త సుగంధాలతో చక్కగా అలంకరించబడినది, బుద్ధిని మరియు జ్ఞానాన్ని పెంపొందించే కారణమైనది, సిద్ధులు, దేవతలు మరియు అసురులచే నమస్కరించబడేది అయిన ఆ సదాశివ లింగానికి నేను నమస్కరిస్తున్నాను.",
        "wbw": [
            ("सर्वसुगन्धिसुलेपित", "anointed with all fragrances"),
            ("बुद्धिविवर्धनकारण", "cause of growing wisdom & intellect"),
            ("सिद्धसुरासुरवन्दित", "honored by Siddhas, gods & asuras"),
            ("जन्मजदुःखविनाशक", "remover of birth-born sorrows (v1 motif)"),
        ],
        "deity_context": "நறுமணம் போல அறிவையும் அமைதியையும் பரப்பும் சதாசிவ லிங்கத்தை",
        "theme_en": "growing wisdom and removing sorrow",
        "theme_ta": "அறிவின் வளர்ச்சியும் துயரின் நீக்கமும்",
        "key_takeaway": "Quiet devotion sharpens clear thinking ('buddhi-vivardhana') and brings fragrance to daily conduct.",
        "commentary_ta": "மலர், சந்தனம், விபூதி ஆகிய நறுமணங்கள் சிவலிங்கத்திற்குப் பூசப்படுவது போல, நல்ல எண்ணங்களும் தெளிவான அறிவும் நமது மனதை நறுமணமாக்க வேண்டும் என்பதே 'புத்தி விவர்த்தன காரண லிங்கம்' என்ற வரியின் உட்பொருள்.",
        "commentary_en": "Worship isn't merely ritual fragrance; it is the cultivation of clear judgment ('buddhi-vivardhana'). When paired with the sorrow-removing refrain from verse 1, this lesson teaches children that calm thinking heals worry.",
        "recitation_note": "Pronounce 'su-lepita' and 'vi-vardhana' clearly, pausing gently on each word boundary.",
        "story_title": "சந்தனத்தின் நறுமணம்",
        "story_source": "Gurukulam Virtue Parable",
        "story_paragraphs": [
            "சந்தனக் கட்டையை எவ்வளவுதான் தேய்த்தாலும் அது தன் நறுமணத்தையே உலகிற்குத் தருகிறது. அதுபோலவே சித்தர்களும் ஞானிகளும் சவால்களின் நடுவிலும் அன்பையும் அறிவையும் மட்டுமே பரப்புகிறார்கள்.",
            "இப்பாடலை ஓதும் மாணவர்கள், பள்ளியிலும் வீட்டிலும் தங்கள் சொற்கள் நறுமணத்தைப் போல் இனிமையாக இருக்கட்டும் என்று உறுதி எடுக்கிறார்கள்.",
        ],
        "story_moral": "சவால்களைச் சந்திக்கும்போதும் நற்பண்பையும் தெளிந்த அறிவையும் விடாமல் காப்போம்.",
        "activity": "Smell a flower or sandalwood, then write down one 'fragrant word' (kind, calm, honest) you will practice using today.",
        "parent_note": "Reassure learners that the canonical verse order puts 'Deva Muni' as v2 and 'Sarva Sugandhi' as v3—we present authentic verses with clear numbering.",
    },
    {
        "title_ta": "லிங்காஷ்டகம் (3): தேவ முனி பிரவார்ச்சித லிங்கம்",
        "title_en": "Lingashtakam v3: Deva Muni Pravarchita",
        "original_lang": "sa",
        "original_script": (
            "देवमुनिप्रवरार्चितलिङ्गं\n"
            "कामदहनकरुणाकरलिङ्गम् ।\n"
            "रावणदर्पविनाशनलिङ्गं\n"
            "तत्प्रणमामि सदाशिवलिङ्गम् ॥ २ ॥"
        ),
        "translit": (
            "Deva-muni-pravarārcita-liṅgaṁ\n"
            "Kāma-dahana-karuṇākara-liṅgam;\n"
            "Rāvaṇa-darpa-vināśana-liṅgaṁ\n"
            "Tat-praṇamāmi sadāśiva-liṅgam. (2)"
        ),
        "source": "Lingashtakam, Verse 2 (canonical) — Traditional Stotra (Public Domain)",
        "padavurai": "देवमुनिप्रवरार्चित (தேவர்கள் மற்றும் சிறந்த முனிவர்களால் பூஜிக்கப்படும்); कामदहन (தவறான ஆசைகளை எரிப்பவர்); करुणाकर (கருணையின் ஊற்று); रावणदर्पविनाशन (இராவணனின் ஆணவத்தை அழித்தவர்); सदाशिवलिङ्गम् (சதாசிவ லிங்கத்தை).",
        "meaning_en": "I bow to that eternal auspicious Shiva Lingam, worshipped by the foremost gods and sages, an ocean of compassion who reduces destructive desire to ashes and humbled the arrogance of Ravana.",
        "meaning_ta": "தேவர்களாலும் சிறந்த முனிவர்களாலும் பூஜிக்கப்படுவதும், தீய ஆசைகளை எரித்துக் கருணையைப் பொழிவதும், இராவணனின் ஆணவத்தை அடக்கியதுமான அந்த சதாசிவ லிங்கத்தை நான் வணங்குகிறேன்.",
        "meaning_hi": "जो श्रेष्ठ देवों और मुनियों द्वारा पूजित है, वासनाओं का दहन करने वाला करुणा का सागर है और रावण के अहंकार का नाश करने वाला है — उस सदाशिव लिंग को मैं प्रणाम करता हूँ।",
        "meaning_te": "దేవతలు మరియు శ్రేష్ఠ మునులచే పూజింపబడేది, కోరికలను దహించి కరుణను కురిపించేది, రావణుని గర్వాన్ని అణచినది అయిన ఆ సదాశివ లింగానికి నేను నమస్కరిస్తున్నాను.",
        "wbw": [
            ("देवमुनिप्रवरार्चित", "worshipped by best gods and sages"),
            ("कामदहन", "burner of harmful craving"),
            ("करुणाकर", "ocean/mine of compassion"),
            ("रावणदर्पविनाशन", "humbler of Ravana's pride"),
        ],
        "deity_context": "தவறான ஆணவத்தை அடக்கி கருணையை அருளும் சதாசிவ லிங்கத்தை",
        "theme_en": "overcoming pride through compassion",
        "theme_ta": "கருணையின் வழியே ஆணவத்தை வெல்லுதல்",
        "key_takeaway": "Shiva reduces pride ('darpa') not out of anger, but out of deep compassion ('karunakara').",
        "commentary_ta": "'காம தஹன' (தவறான ஆசையை எரித்தல்) என்ற சொல்லுக்கு அடுத்தே 'கருணாகர' (கருணையின் கடல்) என்று வருவது அழகான சமநிலையைக் காட்டுகிறது. ஆணவம் அழிந்தால்தான் கருணையும் பணிவும் மலரும்.",
        "commentary_en": "Putting 'kāma-dahana' (firmness against greed/impulses) right next to 'karuṇākara' (fountain of mercy) shows balanced strength. When Ravana's pride was checked, he turned his voice into beautiful Shiva devotion.",
        "recitation_note": "Keep a steady breath across the four lines; soften your voice slightly on 'karuṇākara-liṅgam'.",
        "story_title": "இராவணனின் கர்வமும் சாமகானமும்",
        "story_source": "Puranic Lore — Kailasa Episode",
        "story_paragraphs": [
            "மிகப் பெரிய வலிமையும் அறிவும் இருந்த இராவணன், தன் ஆணவத்தால் கயிலாய மலையைத் தூக்க முயன்றான். சிவபெருமான் தனது கால் பெருவிரலை மெதுவாக அழுத்தினார்.",
            "உடனே ஆணவம் கலைந்து தன் தவறை உணர்ந்த இராவணன், மனம் உருகி சாமகானம் பாடினான்; கருணைக் கடலான சிவன் அவனை மன்னித்து அருளினார்.",
        ],
        "story_moral": "எவ்வளவு திறமை இருந்தாலும் பணிவை இழக்காமல் இருப்பதே உண்மையான பெருமை.",
        "activity": "Share one story of a time pride made something harder and how saying 'I can learn more' helped fix it.",
        "parent_note": "Highlight how Ravana was a brilliant scholar—the lesson is specifically against 'darpa' (arrogance), not against talent.",
    },
    {
        "title_ta": "லிங்காஷ்டகம் (4): கனக மஹா மணி பூஷித லிங்கம்",
        "title_en": "Lingashtakam v4: Kanaka Maha Mani Bhushita",
        "original_lang": "sa",
        "original_script": (
            "कनकमहामणिभूषितलिङ्गं\n"
            "फणिपतिवेष्टितशोभितलिङ्गम् ।\n"
            "दक्षसुयज्ञविनाशनलिङ्गं\n"
            "तत्प्रणमामि सदाशिवलिङ्गम् ॥ ४ ॥"
        ),
        "translit": (
            "Kanaka-mahā-maṇi-bhūṣita-liṅgaṁ\n"
            "Phaṇipati-veṣṭita-śobhita-liṅgam;\n"
            "Dakṣa-suyajña-vināśana-liṅgaṁ\n"
            "Tat-praṇamāmi sadāśiva-liṅgam. (4)"
        ),
        "source": "Lingashtakam, Verse 4 — Traditional Stotra (Public Domain)",
        "padavurai": "कनक (தங்கம்); महामणि (விலைமதிப்பற்ற ரத்தினங்கள்); भूषित (அலங்கரிக்கப்பட்ட); फणिपतिवेष्टित (நாகராஜனால் சூழப்பட்டு அழகாகத் திகழும்); दक्षसुयज्ञविनाशन (தட்சனின் ஆணவ யாகத்தை முடித்த); सदाशिवलिङ्गम् (சதாசிவ லிங்கத்தை).",
        "meaning_en": "I bow to that eternal auspicious Shiva Lingam, adorned with gold and precious gems, gracefully encircled by the king of serpents, and the remover of Daksha's arrogant sacrifice.",
        "meaning_ta": "பொன் மற்றும் விலைமதிப்பற்ற நவரத்தினங்களால் அலங்கரிக்கப்படுவதும், நாகராஜனை அணிகலனாகக் கொண்டு ஒளிர்வதும், தட்சனின் ஆணவ வேள்வியை முடிவுக்குக் கொண்டு வந்ததுமான சதாசிவ லிங்கத்தை நான் வணங்குகிறேன்.",
        "meaning_hi": "जो स्वर्ण और महामणियों से सुशोभित है, सर्पराज द्वारा वेष्टित हो शोभायमान है और दक्ष के अहंकारी यज्ञ को समाप्त करने वाला है — उस सदाशिव लिंग को मैं प्रणाम करता हूँ।",
        "meaning_te": "బంగారం మరియు మహామణులతో అలంకరించబడినది, నాగరాజుచే చుట్టబడి శోభించేది, దక్షుని అహంకార యజ్ఞాన్ని అడ్డుకున్నది అయిన ఆ సదాశివ లింగానికి నేను నమస్కరిస్తున్నాను.",
        "wbw": [
            ("कनकमहामणिभूषित", "adorned with gold and great gems"),
            ("फणिपतिवेष्टित", "encircled by the lord of serpents"),
            ("दक्षसुयज्ञविनाशन", "ender of Daksha's prideful sacrifice"),
            ("तत्प्रणमामि", "to That I bow"),
        ],
        "deity_context": "இயற்கையின் அனைத்து உயிர்களையும் அரவணைக்கும் சதாசிவ லிங்கத்தை",
        "theme_en": "harmony with nature and humility in good deeds",
        "theme_ta": "இயற்கையோடு இணைந்த வாழ்வும் நல்ல செயல்களில் பணிவும்",
        "key_takeaway": "Even good deeds ('yajna') lose their shine when performed with arrogance and exclusion.",
        "commentary_ta": "தங்கமும் ரத்தினமும் ஒருபக்கம், காட்டில் வாழும் நாகம் மறுபக்கம் — எல்லாவற்றையும் சமமாகத் தாங்குபவரே சிவபெருமான். மேலும், தட்சன் செய்த வேள்வியில் அன்பும் மரியாதையும் இல்லாததால் அது தோல்வியுற்றது என்பதை இப்பாடல் நினைவூட்டுகிறது.",
        "commentary_en": "Gold gems and a wild serpent rest together peacefully on Shiva—teaching that beauty belongs to all of nature. The reference to Daksha's yajna reminds us that good projects succeed only when we invite others with respect.",
        "recitation_note": "Notice the crisp aspirate 'pha' in 'Phaṇipati'—pronounce it like a gentle breathy 'p', not English 'f'.",
        "story_title": "மரியாதை இல்லாத விருந்து",
        "story_source": "Puranic Lore — Daksha Yajna",
        "story_paragraphs": [
            "தட்சன் ஒரு மாபெரும் வேள்வி நடத்தினான்; ஆனால் தன் ஆணவத்தால் சிவபெருமானையும் தன் மகள் சதியையும் அழைக்காமல் ஒதுக்கி வைத்தான்.",
            "எல்லோரையும் மதிக்காமல் செய்யும் செயல் முழுமை பெறாது என்ற பாடம் இதன்மூலம் உலகிற்குப் பதிந்தது.",
        ],
        "story_moral": "எந்த ஒரு நல்ல செயலையும் அன்போடும் எல்லோரையும் மதிக்கும் பண்போடும் செய்வோம்.",
        "activity": "When planning a family celebration or school project, make sure everyone's voice is heard and respected.",
        "parent_note": "Use the contrast between 'kanaka' (gold) and 'phanipati' (serpent) to talk about respecting both fine art and wild creatures.",
    },
    {
        "title_ta": "பில்வாஷ்டகம் (1): திரிதளம் திரிகுணாகாரம்",
        "title_en": "Bilvashtakam v1: Tridalam Trigunakaram",
        "original_lang": "sa",
        "original_script": (
            "त्रिदलं त्रिगुणाकारं त्रिनेत्रं च त्रियायुधम् ।\n"
            "त्रिजन्मपापसंहारमेकबिल्वं शिवार्पणम् ॥ १ ॥"
        ),
        "translit": (
            "Tridalaṁ triguṇākāraṁ trinetraṁ ca triyāyudham,\n"
            "Trijanma-pāpa-saṁhāram eka-bilvaṁ śivārpaṇam. (1)"
        ),
        "source": "Sri Bilvashtakam, Verse 1 — Traditional Stotra (Public Domain)",
        "padavurai": "त्रिदलम् (மூன்று இலைகள் கொண்டது); त्रिगुणाकारम् (சத்துவம், ரஜஸ், தமஸ் என்ற முக்குண வடிவம்); त्रिनेत्रम् (முக்கண்ணன்); त्रियायुधम् (திரிசூலம் போன்ற மூவகை ஆயுதம்); त्रिजन्मपापसंहारम् (மூன்று பிறவிகளின் பாவங்களை அழிப்பது); एकबिल्वम् (ஒரு வில்வ இலை); शिवार्पणम् (சிவபெருமானுக்கு அர்ப்பணம்).",
        "meaning_en": "I offer one sacred Bilva leaf to Lord Shiva—three-petalled, embodying the three gunas (Sattva, Rajas, Tamas), symbolizing the three eyes and threefold weapon (Trishula), and destroying the sins accumulated across three lifetimes.",
        "meaning_ta": "மூன்று இலைகள் கொண்டதும், சத்துவ–ரஜோ–தமோ என்ற மூன்று குணங்களைக் குறிப்பதும், முக்கண்ணனின் அருளும் திரிசூலத்தின் சக்தியும் கொண்டதும், மூன்று பிறவிகளின் பாவங்களைப் போக்குவதுமான ஒரு வில்வ இலையைச் சிவபெருமானுக்கு அர்ப்பணிக்கிறேன்.",
        "meaning_hi": "तीन पत्तों वाला, तीन गुणों का प्रतीक, त्रिनेत्र और त्रिशूल का स्मरण कराने वाला तथा तीन जन्मों के पापों को नष्ट करने वाला एक बिल्वपत्र मैं भगवान शिव को अर्पित करता हूँ।",
        "meaning_te": "మూడు ఆకులు గలది, త్రిగుణాకారం, ముక్కంటి మరియు త్రిశూల ప్రతీక, మూడు జన్మల పాపాలను పోగొట్టేది అయిన ఒక బిల్వపత్రాన్ని నేను శివునికి అర్పిస్తున్నాను.",
        "wbw": [
            ("त्रिदलम्", "three-petalled / three-leaved"),
            ("त्रिगुणाकारम्", "symbol of the three gunas"),
            ("त्रिनेत्रम्", "representing Shiva's three eyes"),
            ("एकबिल्वम्", "one single Bilva leaf"),
            ("शिवार्पणम्", "offered wholeheartedly to Shiva"),
        ],
        "deity_context": "மூன்று இலை கொண்ட எளிய வில்வத்தின் ஆன்மீக அர்ப்பணத்தை",
        "theme_en": "simple, wholehearted offerings",
        "theme_ta": "எளிமையானதும் முழுமனதுமான அர்ப்பணம்",
        "key_takeaway": "One simple leaf offered with love is equal to the grandest temple offering.",
        "commentary_ta": "'ஏக பில்வம் சிவார்ப்பணம்' என்ற நான்கு சொற்களே பக்தியின் எளிமையை விளக்குகின்றன. விலையுயர்ந்த பொருட்கள் தேவையில்லை; இயற்கை தரும் ஒரு எளிய இலையைத் தூய அன்போடு சமர்ப்பித்தாலே போதும்.",
        "commentary_en": "Bilvashtakam celebrates the number three—three leaves, three gunas (calmness, energy, rest), three eyes (past, present, future awareness). It teaches NRI families that sacred worship needs no luxury; pure intention suffices.",
        "recitation_note": "Pause gracefully before 'ekabilvaṁ śivārpaṇam'—feel the stillness of offering a single leaf.",
        "story_title": "மரத்தின் மேலிருந்த வேடனின் வில்வ பூஜை",
        "story_source": "Shiva Purana — Maha Shivaratri Lore",
        "story_paragraphs": [
            "மகா சிவராத்திரி இரவில் ஒரு வேடன் காட்டு மிருகங்களுக்கு அஞ்சி வில்வ மரத்தின் மேல் ஏறி அமர்ந்திருந்தான். தூக்கம் வராமல் இருக்க, கீழே இருந்த சிவலிங்கத்தின் மீது ஒவ்வோர் இலையாக இரவு முழுவதும் பறித்துப் போட்டான்.",
            "அறியாமல் செய்தாலும் அந்த எளிய, தொடர்ச்சியான வில்வ அர்ப்பணத்தால் அவனது மனம் தூய்மையாகிச் சிவபெருமானின் கருணையைப் பெற்றான்.",
        ],
        "story_moral": "எளிமையான நற்செயலைத் தொடர்ந்து செய்தால் அதுவே உயர்ந்த வழிபாடாகும்.",
        "activity": "If you have a garden or park nearby, draw a 3-part leaf and label the three petals: Kind Thoughts, Kind Words, Kind Deeds.",
        "parent_note": "Tie 'Triguna' to everyday energy: calm focus (Sattva), active play (Rajas), and restful sleep (Tamas).",
    },
    {
        "title_ta": "பில்வாஷ்டகம் (2): திரிசாகை: பில்வபத்ரைச்ச",
        "title_en": "Bilvashtakam v2: Trishakhaih Bilva Patraih",
        "original_lang": "sa",
        "original_script": (
            "त्रिशाखैर्बिल्वपत्रैश्च ह्यच्छिद्रैः कोमलैः शुभैः ।\n"
            "शिवपूजां करिष्यामि ह्येकबिल्वं शिवार्पणम् ॥ २ ॥"
        ),
        "translit": (
            "Triśākhair bilva-patraiś ca hy-acchidraiḥ komalaiḥ śubhaiḥ,\n"
            "Śiva-pūjāṁ kariṣyāmi hy-eka-bilvaṁ śivārpaṇam. (2)"
        ),
        "source": "Sri Bilvashtakam, Verse 2 — Traditional Stotra (Public Domain)",
        "padavurai": "त्रिशाखैः (மூன்று கிளைகள் கொண்ட); बिल्वपत्रैः (வில்வ இலைகளால்); अच्छिद्रैः (துளைகள்/சேதமில்லாத); कोमलैः (மென்மையான); शुभैः (மங்களகரமான); शिवपूजां करिष्यामि (சிவ பூஜையைச் செய்வேன்); एकबिल्वं शिवार्पणम् (ஒரு வில்வம் சிவார்ப்பணம்).",
        "meaning_en": "With three-branched, unblemished, tender, and auspicious Bilva leaves, I shall perform the worship of Lord Shiva—one sacred Bilva leaf I offer wholeheartedly to Shiva.",
        "meaning_ta": "மூன்று இதழ்கள் கொண்டதும், குறைபாடற்றதும், மென்மையானதும், மங்களகரமானதுமான வில்வ இலைகளால் நான் சிவபூஜை செய்கிறேன்; ஒரு வில்வ இலையைச் சிவபெருமானுக்கு அர்ப்பணிக்கிறேன்.",
        "meaning_hi": "तीन पत्तों वाले, अखण्डित, कोमल एवं शुभ बिल्वपत्रों से मैं भगवान शिव की पूजा करूँगा — एक बिल्वपत्र मैं शिवजी को अर्पित करता हूँ।",
        "meaning_te": "మూడు ఆకులు గలవి, చిరగనివి, కోమలమైనవి మరియు శుభకరమైనవి అయిన బిల్వపత్రాలతో నేను శివపూజ చేస్తాను — ఒక బిల్వపత్రాన్ని శివునికి అర్పిస్తున్నాను.",
        "wbw": [
            ("त्रिशाखैः", "with three branches/leaflets"),
            ("अच्छिद्रैः", "whole, unbroken, without holes"),
            ("कोमलैः", "tender and fresh"),
            ("शुभैः", "auspicious and pure"),
            ("शिवपूजां करिष्यामि", "I will perform Shiva worship"),
        ],
        "deity_context": "மென்மையானதும் குறைபாடற்றதுமான வில்வத்தால் செய்யும் சிவபூஜையை",
        "theme_en": "gentleness and bringing our best effort",
        "theme_ta": "மென்மையும் நமது சிறந்த முயற்சியும்",
        "key_takeaway": "Offer what is whole, gentle, and sincere—not leftovers of your time or attention.",
        "commentary_ta": "'அச்சித்ரை: கோமலை: சுபை:' என்ற மூன்று சொற்களும் நமது வழிபாடு மற்றும் செயல்களின் தரத்தைக் குறிக்கின்றன: முழுமையான ஈடுபாடு (குறையற்றது), அன்பான மென்மை, நன்மை தரும் தூய்மை.",
        "commentary_en": "The adjectives describing the leaf—unbroken (acchidra), tender (komala), auspicious (shubha)—also describe ideal worship and work: bring your undivided attention, gentle heart, and best effort.",
        "recitation_note": "Softly aspirate 'h' in 'hy-acchidraiḥ' and 'hy-eka-bilvam' without breaking the melodic line.",
        "story_title": "குழந்தையின் அழகிய கையெழுத்து",
        "story_source": "Family Study Story",
        "story_paragraphs": [
            "ஒரு சிறுமி தன் பாட்டிக்குப் பிறந்தநாள் அட்டை எழுதும்போது காகிதம் கிழிந்திருந்ததைக் கண்டு, மீண்டும் புதிதாக அழகான அட்டையில் அன்போடு எழுதினாள்.",
            "அதுபோலவே இறைவனுக்கு மட்டுமல்ல, நாம் நேசிக்கும் குடும்பத்தாருக்கும் நமது முழுமையான, மென்மையான, சிறந்த முயற்சியையே வழங்க வேண்டும்.",
        ],
        "story_moral": "அவசரப்படாமல் முழு அக்கறையோடு செய்வதே சிறந்த அர்ப்பணம்.",
        "activity": "Do one small daily chore (making your bed, folding laundry, watering a plant) with the 'acchidra-komala-shubha' mindset: neat, gentle, and cheerful.",
        "parent_note": "Praise effort and care ('komala' and 'shubha') rather than perfection—wholeheartedness is the real offering.",
    },
    {
        "title_ta": "பில்வாஷ்டகம் (3): அகண்ட பில்வபத்ரேண",
        "title_en": "Bilvashtakam v3: Akhanda Bilva Patrena",
        "original_lang": "sa",
        "original_script": (
            "अखण्डबिल्वपत्रेण पूजिते नन्दिकेश्वरे ।\n"
            "शुद्ध्यन्ति सर्वपापेभ्यो ह्येकबिल्वं शिवार्पणम् ॥ ३ ॥"
        ),
        "translit": (
            "Akhaṇḍa-bilva-patreṇa pūjite nandikeśvare,\n"
            "Śuddhyanti sarva-pāpebhyo hy-eka-bilvaṁ śivārpaṇam. (3)"
        ),
        "source": "Sri Bilvashtakam, Verse 3 (canonical v3/v5 motif) — Traditional Stotra (Public Domain)",
        "padavurai": "अखण्ड (முழுமையான/துண்டாக்கப்படாத); बिल्वपत्रेण (வில்வ இலையினால்); पूजिते (பூஜிக்கப்படும்); नन्दिकेश्वरे (நந்திகேஸ்வரரும் சிவபெருமானும்); शुद्ध्यन्ति (தூய்மை அடைகின்றனர்); सर्वपापेभ्यः (அனைத்துக் குற்றங்களிலிருந்தும்); एकबिल्वं शिवार्पणम् (ஒரு வில்வம் சிவார்ப்பணம்).",
        "meaning_en": "When the Lord of Nandi (Shiva) is worshipped with an unbroken, whole Bilva leaf, devotees become purified from all faults and sins—one sacred Bilva leaf I offer wholeheartedly to Shiva.",
        "meaning_ta": "முழுமையான வில்வ இலையினால் நந்திகேஸ்வரரையும் சிவபெருமானையும் பூஜிக்கும்போது, அடியார்கள் அனைத்துக் குற்றங்களிலிருந்தும் தூய்மை பெறுகிறார்கள்; ஒரு வில்வ இலையைச் சிவபெருமானுக்கு அர்ப்பணிக்கிறேன்.",
        "meaning_hi": "अखण्ड बिल्वपत्र से नंदिकेश्वर सहित भगवान शिव की पूजा करने पर मनुष्य समस्त पापों से शुद्ध हो जाते हैं — एक बिल्वपत्र मैं शिवजी को अर्पित करता हूँ।",
        "meaning_te": "అఖండమైన (ముక్కలు కాని) బిల్వపత్రంతో నందీశ్వరునితో కూడిన శివుని పూజించినపుడు భక్తులు సమస్త పాపాల నుండి శుద్ధులవుతారు — ఒక బిల్వపత్రాన్ని శివునికి అర్పిస్తున్నాను.",
        "wbw": [
            ("अखण्ड", "unbroken, undivided, whole"),
            ("नन्दिकेश्वरे", "unto Lord Shiva, master of Nandi"),
            ("शुद्ध्यन्ति", "become purified"),
            ("सर्वपापेभ्यः", "from all faults and impurities"),
        ],
        "deity_context": "மனதை ஒருமைப்படுத்தித் தூய்மையாக்கும் அகண்ட வில்வ பூஜையை",
        "theme_en": "inner wholeness and purification",
        "theme_ta": "அக ஒருமைப்பாடும் மனத்தூய்மையும்",
        "key_takeaway": "An undivided leaf symbolizes an undivided mind—quiet, honest, and free from scattered worries.",
        "commentary_ta": "'அகண்ட' என்பது துண்டுபடாத முழுமை. நந்திகேஸ்வரர் என்பவர் அசைக்க முடியாத கவனத்தின் அடையாளம். கவனம் சிதறாமல் முழு மனதோடு ஓதும்போது உள்ளம் தூய்மையாகிறது.",
        "commentary_en": "Nandikeshvara sits gazing steadily at Shiva, embodying calm focus. Offering an 'akhanda' (whole, unbroken) leaf invites us to bring a whole, undivided heart to our prayers, studies, and friendships.",
        "recitation_note": "Keep the conjunct 'nd' in 'akhaṇḍa' and 'nandikeśvare' crisp and resonant.",
        "story_title": "நந்தியின் ஒருமைப்பட்ட கவனம்",
        "story_source": "South Indian Temple Tradition",
        "story_paragraphs": [
            "எந்தச் சிவன் கோயிலுக்குச் சென்றாலும் நந்திகேஸ்வரர் சன்னதிக்கு நேராக அமர்ந்து, தன் கண்களை அகற்றாமல் சிவபெருமானையே பார்த்துக் கொண்டிருப்பதைக் காணலாம்.",
            "பாடம் படிக்கும்போதும் பிரார்த்தனை செய்யும்போதும் நந்தியைப் போல ஒருமைப்பட்ட கவனத்துடன் இருந்தால், நமது மனமும் தெளிவாகவும் தூய்மையாகவும் இருக்கும்.",
        ],
        "story_moral": "ஒருமைப்பட்ட கவனமே வெற்றியின் அடிப்படை.",
        "activity": "Try a 1-minute 'Nandi focus challenge': sit quietly looking at one gentle spot (a flower or lamp) and let distracting thoughts drift away.",
        "parent_note": "Review Chapters 1 and 2 together—notice how Ganesha Pancharatnam brings joyful courage and Lingashtakam/Bilvashtakam bring calm clarity.",
    },
]


CHAPTER_DATA["3"] = [
    {
        "title_ta": "மதுராஷ்டகம் (1): அதரம் மதுரம்",
        "title_en": "Madhurashtakam v1: Adharam Madhuram",
        "original_lang": "sa",
        "original_script": (
            "अधरं मधुरं वदनं मधुरं\n"
            "नयनं मधुरं हसितं मधुरम् ।\n"
            "हृदयं मधुरं गमनं मधुरं\n"
            "मधुराधिपतेरखिलं मधुरम् ॥ १ ॥"
        ),
        "translit": (
            "Adharaṁ madhuraṁ vadanaṁ madhuraṁ\n"
            "Nayanaṁ madhuraṁ hasitaṁ madhuram;\n"
            "Hṛdayaṁ madhuraṁ gamanaṁ madhuraṁ\n"
            "Madhurādhipater akhilaṁ madhuram. (1)"
        ),
        "source": "Sri Madhurashtakam, Verse 1 — Sri Vallabhacharya (Public Domain)",
        "padavurai": "अधरम् (உதடுகள்); मधुरम् (இனிமையானது); वदनम् (முகம்); नयनम् (கண்கள்); हसितम् (புன்னகை); हृदयम् (இதயம்); गमनम् (நடை); मधुराधिपतेः (இனிமையின் அதிபதியான கண்ணனின்); अखिलम् (அனைத்தும்).",
        "meaning_en": "Sweet are His lips, sweet is His face, sweet are His eyes, sweet is His smile, sweet is His heart, sweet is His gait—everything about the Lord of Sweetness (Sri Krishna) is sweet!",
        "meaning_ta": "கண்ணனின் உதடுகள் இனிமை, முகம் இனிமை, கண்கள் இனிமை, புன்னகை இனிமை, இதயம் இனிமை, நடை இனிமை — இனிமையின் அதிபதியான ஸ்ரீ கிருஷ்ணனிடம் உள்ள அனைத்தும் இனிமையே!",
        "meaning_hi": "उनके अधर मधुर हैं, मुख मधुर है, नेत्र मधुर हैं, मुस्कान मधुर है, हृदय मधुर है, चाल मधुर है — मधुरता के स्वामी श्रीकृष्ण का सब कुछ मधुर है।",
        "meaning_te": "కృష్ణుని పెదవులు మధురం, ముఖం మధురం, కళ్ళు మధురం, చిరునవ్వు మధురం, హృదయం మధురం, నడక మధురం — మధురాధిపతి అయిన శ్రీకృష్ణునిది సమస్తమూ మధురమే!",
        "wbw": [
            ("अधरम्", "lips"),
            ("वदनम्", "face"),
            ("नयनम्", "eyes"),
            ("हसितम्", "smile"),
            ("अखिलम् मधुरम्", "everything is sweet"),
        ],
        "deity_context": "இனிமையின் உருவமான ஸ்ரீ கிருஷ்ணனின் அன்பான திருவுருவத்தை",
        "theme_en": "seeing sweetness and kindness everywhere",
        "theme_ta": "எங்கும் இனிமையையும் அன்பையும் காணுதல்",
        "key_takeaway": "When the heart is tuned to Krishna's sweetness, our smile, gaze, and footsteps spread joy.",
        "commentary_ta": "ஸ்ரீ வல்லபாச்சாரியார் அருளிய மதுராஷ்டகம் குழந்தைகளுக்கு மிகவும் பிடித்த பாடல். 'மதுரம்' என்ற ஒரே சொல் மீண்டும் மீண்டும் வருவதால், நாமும் இனிமையான முகம், புன்னகை, இதயத்தோடு வாழ வேண்டும் என்ற செய்தி இயல்பாகப் பதிந்து விடுகிறது.",
        "commentary_en": "Composed by Sri Vallabhacharya, Madhurashtakam is one of the easiest and happiest Sanskrit songs for children. Repeating 'madhuram' (sweet) trains the mind to spot goodness, warmth, and joy in daily life.",
        "recitation_note": "Sing with a light smiling melody—'Madhurādhipater akhilaṁ madhuram' rises warmly at the end of every verse.",
        "story_title": "கண்ணனின் புன்னகையும் நண்பர்களும்",
        "story_source": "Bhagavata Bhakti Tradition",
        "story_paragraphs": [
            "பிருந்தாவனத்தில் கிருஷ்ணன் எங்கே சென்றாலும், அவனது இனிமையான புன்னகையும் கனிவான பார்வையும் அனைவரது கவலைகளையும் உடனே போக்கின.",
            "இனிமை என்பது வார்த்தைகளில் மட்டுமல்ல, புன்னகையிலும், கருணையான இதயத்திலும், பிறருக்கு உதவும் நடையிலும் இருக்கிறது.",
        ],
        "story_moral": "ஒரு இனிமையான புன்னகை ஆயிரம் கவலைகளைக் கரைக்கும்.",
        "activity": "Greet everyone at home today with a warm 'madhuram' smile and one kind word.",
        "parent_note": "This is a joyful car-ride chant! Let children take turns leading each '___ madhuram' phrase.",
    },
    {
        "title_ta": "மதுராஷ்டகம் (2): வசனம் மதுரம்",
        "title_en": "Madhurashtakam v2: Vachanam Madhuram",
        "original_lang": "sa",
        "original_script": (
            "वचनं मधुरं चरितं मधुरं\n"
            "वसनं मधुरं वलितं मधुरम् ।\n"
            "चलितं मधुरं भ्रमितं मधुरं\n"
            "मधुराधिपतेरखिलं मधुरम् ॥ २ ॥"
        ),
        "translit": (
            "Vacanaṁ madhuraṁ caritaṁ madhuraṁ\n"
            "Vasanaṁ madhuraṁ valitaṁ madhuram;\n"
            "Calitaṁ madhuraṁ bhramitaṁ madhuraṁ\n"
            "Madhurādhipater akhilaṁ madhuram. (2)"
        ),
        "source": "Sri Madhurashtakam, Verse 2 — Sri Vallabhacharya (Public Domain)",
        "padavurai": "वचनम् (சொற்கள்/பேச்சு); चरितम् (நடத்தை/செயல்கள்); वसनम् (ஆடை); वलितम् (அழகிய அசைவு); चलितम् (நடைபயிலுதல்); भ्रमितम् (அவர் சுற்றித் திரியும் விளையாட்டு); मधुरम् (இனிமை).",
        "meaning_en": "Sweet are His words, sweet is His character, sweet are His garments, sweet are His graceful turns, sweet are His movements, sweet are His playful wanderings—everything about the Lord of Sweetness is sweet!",
        "meaning_ta": "கண்ணனின் சொற்கள் இனிமை, அவனது நன்னடத்தை இனிமை, அவனது ஆடை இனிமை, அவனது அசைவும் நடையும் விளையாட்டும் இனிமை — இனிமையின் அதிபதியான ஸ்ரீ கிருஷ்ணனிடம் உள்ள அனைத்தும் இனிமையே!",
        "meaning_hi": "उनकी वाणी मधुर है, चरित्र मधुर है, वस्त्र मधुर हैं, उनकी चाल और भ्रमण मधुर हैं — मधुरता के स्वामी श्रीकृष्ण का सब कुछ मधुर है।",
        "meaning_te": "కృష్ణుని మాట మధురం, నడవడిక మధురం, వస్త్రం మధురం, కదలికలు మరియు సంచారం మధురం — మధురాధిపతి అయిన శ్రీకృష్ణునిది సమస్తమూ మధురమే!",
        "wbw": [
            ("वचनम्", "words / speech"),
            ("चरितम्", "character / deeds"),
            ("वसनम्", "garments / attire"),
            ("चलितम्", "graceful movement"),
        ],
        "deity_context": "இனிய சொற்களும் உயர்ந்த நடத்தையும் கொண்ட ஸ்ரீ கிருஷ்ணனை",
        "theme_en": "sweet speech and noble conduct",
        "theme_ta": "இனிய சொல்லும் நன்னடத்தையும்",
        "key_takeaway": "What makes a person truly unforgettable is sweet speech ('vacanam') matched by noble character ('caritam').",
        "commentary_ta": "முதல் பாடலில் வெளிப்புற அழகைப் பாடிய வல்லபாச்சாரியார், இரண்டாம் பாடலில் 'வசனம்' (பேச்சு) மற்றும் 'சரிதம்' (நடத்தை) ஆகிய நமது உள்ளார்ந்த பண்புகளைச் சுட்டிக்காட்டுகிறார்.",
        "commentary_en": "After praising Krishna's face in verse 1, verse 2 immediately highlights 'vacanam' (kind speech) and 'caritam' (good character)—reminding young learners that inner goodness creates lasting beauty.",
        "recitation_note": "Keep 'vacanam' (speech) and 'vasanam' (garment) distinct in pronunciation: soft 'ch' vs 's'.",
        "story_title": "இனிமையான இரு சொற்கள்",
        "story_source": "Tamil & Sanskrit Shared Wisdom",
        "story_paragraphs": [
            "திருக்குறள் 'இனிய உளவாக இன்னாத கூறல்' எனக் கூறுவது போலவே, மதுராஷ்டகமும் கிருஷ்ணனின் 'வசனம் மதுரம்' என்பதைப் போற்றுகிறது.",
            "கடினமான கருத்தையும் அன்பான குரலில் சொல்லும்போது கேட்பவர்கள் மனம் குளிர்ந்து ஏற்றுக்கொள்கிறார்கள்.",
        ],
        "story_moral": "எப்போதும் உண்மையான, இனிமையான சொற்களையே பேசுவோம்.",
        "activity": "Replace one complaint today with a polite, solution-focused 'vacanam madhuram' sentence.",
        "parent_note": "Point out how Sanskrit 'vacanam' parallels Thirukkural's chapter on Iniyavai Kooral (Sweet Speech).",
    },
    {
        "title_ta": "மதுராஷ்டகம் (3): வேணு மதுரம்",
        "title_en": "Madhurashtakam v3: Venu Madhuram",
        "original_lang": "sa",
        "original_script": (
            "वेणुर्मधुरो रेणुर्मधुरः\n"
            "पाणिर्मधुरः पादौ मधुरौ ।\n"
            "नृत्यं मधुरं सख्यं मधुरं\n"
            "मधुराधिपतेरखिलं मधुरम् ॥ ३ ॥"
        ),
        "translit": (
            "Veṇur madhuro reṇur madhuraḥ\n"
            "Pāṇir madhuraḥ pādau madhurau;\n"
            "Nṛtyaṁ madhuraṁ sakhyaṁ madhuraṁ\n"
            "Madhurādhipater akhilaṁ madhuram. (3)"
        ),
        "source": "Sri Madhurashtakam, Verse 3 — Sri Vallabhacharya (Public Domain)",
        "padavurai": "वेणुः (புல்லாங்குழல்); रेणुः (திருவடித் தூள்); पाणिः (திருக்கரங்கள்); पादौ (திருவடிகள்); नृत्यम् (நடனம்); सख्यम् (நட்பு); मधुराधिपतेः (ஸ்ரீ கிருஷ்ணனின்).",
        "meaning_en": "Sweet is His flute, sweet is the dust of His feet, sweet are His hands, sweet are His feet, sweet is His dance, sweet is His friendship—everything about the Lord of Sweetness is sweet!",
        "meaning_ta": "கண்ணனின் புல்லாங்குழல் இனிமை, திருவடித் தூள் இனிமை, கரங்கள் இனிமை, கால்கள் இனிமை, நடனம் இனிமை, அவனது நட்பு இனிமை — இனிமையின் அதிபதியான ஸ்ரீ கிருஷ்ணனிடம் உள்ள அனைத்தும் இனிமையே!",
        "meaning_hi": "उनकी बाँसुरी मधुर है, चरणों की धूल मधुर है, हाथ मधुर हैं, चरण मधुर हैं, नृत्य मधुर है और उनकी मित्रता मधुर है — मधुरता के स्वामी श्रीकृष्ण का सब कुछ मधुर है।",
        "meaning_te": "కృష్ణుని వేణువు మధురం, పాదధూళి మధురం, చేతులు మధురం, పాదాలు మధురం, నృత్యం మధురం మరియు స్నేహం మధురం — మధురాధిపతి అయిన శ్రీకృష్ణునిది సమస్తమూ మధురమే!",
        "wbw": [
            ("वेणुः", "flute"),
            ("रेणुः", "sacred foot-dust"),
            ("पाणिः / पादौ", "hands / feet"),
            ("सख्यम्", "friendship / companionship"),
        ],
        "deity_context": "இனிமையான நட்பிற்கும் இசைக்கும் அதிபதியான ஸ்ரீ கிருஷ்ணனை",
        "theme_en": "true friendship and joyful harmony",
        "theme_ta": "உண்மையான நட்பும் இசைவான வாழ்வும்",
        "key_takeaway": "Krishna's flute reminds us to stay empty of ego so grace can play sweet melodies through us.",
        "commentary_ta": "புல்லாங்குழலுக்குள் எதுவும் அடைத்து வைக்கப்பட்டிருக்காது — அது காலியாக இருப்பதால்தான் இனிய இசை பிறக்கிறது. அதுபோலவே ஆணவத்தை நீக்கிவிட்டு நட்பு (சக்யம்) கொள்ளும்போது வாழ்க்கை இனிமையாகிறது.",
        "commentary_en": "Two gentle symbols shine here: 'veṇu' (the hollow bamboo flute letting music flow without ego) and 'sakhyam' (Krishna's warm, loyal friendship with Sudama, Arjuna, and the cowherd friends).",
        "recitation_note": "Notice the natural Sanskrit gender shifts: veṇur madhuro, pādau madhurau (dual), nṛtyam madhuram.",
        "story_title": "குசேலரும் கண்ணனின் நட்பும்",
        "story_source": "Srimad Bhagavatam — Kuchela (Sudama) Episode",
        "story_paragraphs": [
            "ஏழையான தன் பால்ய நண்பர் குசேலர் ஒரு கைப்பிடி அவல் மட்டும் கொண்டு வந்தபோது, கண்ணன் ஓடிச் சென்று அவரைக் கட்டி அணைத்து, அவலைப் பெருமகிழ்ச்சியோடு பகிர்ந்து உண்டான்.",
            "பொருள் அல்லது பதவி பாராமல் உள்ளத்தோடு பழகுவதே கண்ணனின் 'சக்யம் மதுரம்'.",
        ],
        "story_moral": "உண்மையான நட்பு செல்வத்தை அல்ல, அன்பான உள்ளத்தையே பார்க்கும்.",
        "activity": "Send a brief thank-you note or kind message to one good friend who makes your day brighter.",
        "parent_note": "Use the bamboo flute metaphor to explain humility—being empty of pride lets good music pass through.",
    },
    {
        "title_ta": "மதுராஷ்டகம் (4): கீதம் மதுரம்",
        "title_en": "Madhurashtakam v4: Geetam Madhuram",
        "original_lang": "sa",
        "original_script": (
            "गीतं मधुरं पीतं मधुरं\n"
            "भुक्तं मधुरं सुप्तं मधुरम् ।\n"
            "रूपं मधुरं तिलकं मधुरं\n"
            "मधुराधिपतेरखिलं मधुरम् ॥ ४ ॥"
        ),
        "translit": (
            "Gītaṁ madhuraṁ pītaṁ madhuraṁ\n"
            "Bhuktaṁ madhuraṁ suptaṁ madhuram;\n"
            "Rūpaṁ madhuraṁ tilakaṁ madhuraṁ\n"
            "Madhurādhipater akhilaṁ madhuram. (4)"
        ),
        "source": "Sri Madhurashtakam, Verse 4 — Sri Vallabhacharya (Public Domain)",
        "padavurai": "गीतम् (பாடல்); पीतम् (பருகுவது / பீதாம்பரம்); भुक्तम् (உண்பது); सुप्तम् (உறக்கம்); रूपम् (அழகிய வடிவம்); तिलकम् (நெற்றித் திலகம்); अखिलम् मधुरम् (அனைத்தும் இனிமை).",
        "meaning_en": "Sweet is His song, sweet is what He drinks, sweet is what He eats, sweet is His sleep, sweet is His form, sweet is His forehead tilaka—everything about the Lord of Sweetness is sweet!",
        "meaning_ta": "கண்ணனின் பாடல் இனிமை, பருகுவது இனிமை, உண்பது இனிமை, உறக்கம் இனிமை, அவனது அழகிய வடிவம் இனிமை, நெற்றித் திலகம் இனிமை — இனிமையின் அதிபதியான ஸ்ரீ கிருஷ்ணனிடம் உள்ள அனைத்தும் இனிமையே!",
        "meaning_hi": "उनका गीत मधुर है, पान मधुर है, भोजन मधुर है, शयन मधुर है, रूप मधुर है, तिलक मधुर है — मधुरता के स्वामी श्रीकृष्ण का सब कुछ मधुर है।",
        "meaning_te": "కృష్ణుని గీతం మధురం, పానీయం మధురం, భోజనం మధురం, నిద్ర మధురం, రూపం మధురం, తిలకం మధురం — మధురాధిపతి అయిన శ్రీకృష్ణునిది సమస్తమూ మధురమే!",
        "wbw": [
            ("गीतम्", "song / melody"),
            ("भुक्तम्", "eating / meals"),
            ("सुप्तम्", "peaceful sleep"),
            ("तिलकम्", "sacred forehead mark"),
        ],
        "deity_context": "உண்ணுவது, உறங்குவது, பாடுவது போன்ற அன்றாடச் செயல்களையும் புனிதமாக்கும் கண்ணனை",
        "theme_en": "mindful joy in ordinary daily routines",
        "theme_ta": "அன்றாடச் செயல்களில் மனநிறைவும் இனிமையும்",
        "key_takeaway": "Singing, eating, and resting become joyful prayers when done with gratitude and peace.",
        "commentary_ta": "இப்பாடலில் உண்ணுதல் (புக்தம்), பருகுதல் (பீதம்), உறங்குதல் (சுப்தம்) போன்ற சாதாரண அன்றாடச் செயல்கள் அனைத்தும் இறைவனால் இனிமையாகின்றன எனப் பாடப்பட்டுள்ளது.",
        "commentary_en": "Everyday routines—meals ('bhuktam'), drinks ('pitam'), and peaceful sleep ('suptam')—are listed right alongside Krishna's song and beauty. Spirituality lives right inside normal family life.",
        "recitation_note": "Recite slowly at bedtime so 'suptam madhuram' leaves children with calm, happy thoughts for sleep.",
        "story_title": "நன்றியுணர்வோடு ஒரு வேளை உணவு",
        "story_source": "Daily Family Tradition",
        "story_paragraphs": [
            "அவசரமாகச் சாப்பிடாமல், உணவு தயாரித்தவர்களுக்கும் இயற்கைக்கும் நன்றி சொல்லி அமைதியாக உண்ணும்போது சாதாரண உணவும் மிக இனிமையாக மாறுகிறது.",
            "இரவு தூங்குவதற்கு முன் மனதில் உள்ள கோபங்களை விட்டுவிட்டு 'சுப்தம் மதுரம்' எனப் பாடுவது நிம்மதியான உறக்கத்தைத் தருகிறது.",
        ],
        "story_moral": "நன்றியுணர்வே அன்றாட வாழ்க்கையின் உண்மையான இனிமை.",
        "activity": "Sing Madhurashtakam v1–v4 quietly once before dinner or bedtime tonight.",
        "parent_note": "Point out that 'bhuktam' and 'suptam' make this a wonderful mealtime and bedtime bridge chant.",
    },
    {
        "title_ta": "பஜ கோவிந்தம் (1): பஜ கோவிந்தம் மூடமதே",
        "title_en": "Bhaja Govindam v1: Bhaja Govindam Moodha Mate",
        "original_lang": "sa",
        "original_script": (
            "भज गोविन्दं भज गोविन्दं\n"
            "गोविन्दं भज मूढमते ।\n"
            "संप्राप्ते सन्निहिते काले\n"
            "नहि नहि रक्षति डुकृञ्करणे ॥ १ ॥"
        ),
        "translit": (
            "Bhaja Govindaṁ bhaja Govindaṁ\n"
            "Govindaṁ bhaja mūḍha-mate;\n"
            "Samprāpte sannihite kāle\n"
            "Nahi nahi rakṣati ḍukṛñ-karaṇe. (1)"
        ),
        "source": "Bhaja Govindam (Moha Mudgara), Verse 1 — Adi Shankaracharya (Public Domain)",
        "padavurai": "भज गोविन्दम् (கோவிந்தனைப் போற்றி வணங்கு); मूढमते (மயங்கிய மனமே, விழித்துக்கொள்); संप्राप्ते सन्निहिते काले (நெருக்கடியான இறுதிக் காலம் வரும்போது); नहि रक्षति (காப்பாற்றாது); डुकृञ्करणे (வெறும் இலக்கண/புத்தக விவாதம் மட்டுமே).",
        "meaning_en": "Seek Govinda, seek Govinda, worship Govinda, O bewildered mind! When the final hour approaches, dry memorization of grammar rules ('ḍukṛñ-karaṇe') alone will surely not protect you.",
        "meaning_ta": "மயங்கிய மனமே! கோவிந்தனைப் போற்று, கோவிந்தனை நினை! இறுதிக் காலம் வரும்போது, வாழ்க்கை அன்பும் ஞானமும் இல்லாத வெறும் இலக்கண மனப்பாடம் உன்னைக் காப்பாற்றாது.",
        "meaning_hi": "हे मूढ़ मति! गोविन्द को भज, गोविन्द को भज, गोविन्द को भज। जब अंतिम समय निकट आएगा, तब केवल व्याकरण के नियम रटना तेरी रक्षा नहीं करेगा।",
        "meaning_te": "ఓ మూఢమతీ! గోవిందుని భజించు, గోవిందుని భజించు! అంత్యకాలం సమీపించినపుడు కేవలం వ్యాకరణ సూత్రాలు వల్లెవేయడం నిన్ను రక్షించదు.",
        "wbw": [
            ("भज गोविन्दम्", "seek / worship Govinda"),
            ("मूढमते", "O distracted / forgetful mind"),
            ("सन्निहिते काले", "when the critical hour arrives"),
            ("नहि रक्षति", "does not protect"),
        ],
        "deity_context": "அறிவுடன் அன்பும் பக்தியும் இணைந்திருக்க வேண்டும் என அறிவுறுத்தும்",
        "theme_en": "wisdom beyond mere memorization",
        "theme_ta": "வெறும் மனப்பாடத்தைத் தாண்டிய மெய்யறிவு",
        "key_takeaway": "Studying skills is wonderful, but pair every skill with a loving heart, kindness, and remembrance of the Divine.",
        "commentary_ta": "ஆதி சங்கராச்சாரியார் ஒரு முதிய பண்டிதர் வெறும் இலக்கணச் சூத்திரத்தை மனப்பாடம் செய்வதைக் கண்டு, அன்போடும் கருணையோடும் விழிப்புணர்வு தருவதற்காகப் பாடிய புகழ்பெற்ற பாடலே இது. கல்வி முக்கியம்; ஆனால் கல்வியின் நோக்கம் நற்பண்பும் இறைஉணர்வும் ஆகும்.",
        "commentary_en": "Adi Shankaracharya composed Bhaja Govindam upon seeing an elderly scholar obsessively memorizing a Sanskrit verb rule ('ḍukṛñ-karaṇe'). He wasn't dismissing learning—he was reminding us that facts without love, wisdom, and gratitude miss the point of life.",
        "recitation_note": "Sing the chorus 'Bhaja Govindam, bhaja Govindam, Govindam bhaja mūḍhamate' with steady, warm energy.",
        "story_title": "ஆதி சங்கரரும் பண்டிதரும்",
        "story_source": "Life of Adi Shankaracharya — Varanasi",
        "story_paragraphs": [
            "காசி நகரில் ஒரு முதியவர் மீண்டும் மீண்டும் சமஸ்கிருத இலக்கணச் சூத்திரங்களைப் படித்துக் கொண்டிருந்தார். அதைப் பார்த்த ஆதி சங்கரர், 'அறிவின் பயன் ஆன்மீக அமைதியும் அன்பும் தானே!' என இரக்கத்தோடு நினைத்தார்.",
            "அப்போது அவர் பாடிய 'பஜ கோவிந்தம்' பாடல்கள், உலகம் முழுவதும் வாழும் குடும்பங்களுக்கு எளிய வாழ்க்கை வழிகாட்டியாக இன்றும் ஒலிக்கின்றன.",
        ],
        "story_moral": "புத்தக அறிவோடு அன்பு, நன்றி மற்றும் ஆன்மீக விழிப்புணர்வையும் சேர்த்து வளர்ப்போம்.",
        "activity": "After finishing a study session, pause for 30 seconds and ask: 'How can what I learned today help someone kindly?'",
        "parent_note": "Emphasize that 'moodha-mate' is a friendly wake-up call for the distracted mind—not harsh scolding.",
    },
    {
        "title_ta": "பஜ கோவிந்தம் (2): நலினீ தலகத ஜலம்",
        "title_en": "Bhaja Govindam v2: Nalini Dalagata Jalam",
        "original_lang": "sa",
        "original_script": (
            "नलिनीदलगतजलमतितरलं\n"
            "तद्वज्जीवितमतिशयचपलम् ।\n"
            "विद्धि व्याध्यभिमानग्रस्तं\n"
            "लोकं शोकहतं च समस्तम् ॥ ४ ॥"
        ),
        "translit": (
            "Nalinī-dala-gata-jalam atitaralaṁ\n"
            "Tadvaj jīvitam atiśaya-capalam;\n"
            "Viddhi vyādhy-abhimāna-grastaṁ\n"
            "Lokaṁ śoka-hataṁ ca samastam. (4)"
        ),
        "source": "Bhaja Govindam, Verse 4 (canonical) — Adi Shankaracharya (Public Domain)",
        "padavurai": "नलिनीदलगतजलम् (தாமரை இலையின் மேல் உள்ள நீர்த்துளி); अतितरलम् (மிகவும் நிலையற்றது/அசையும் தன்மையது); तद्वत् (அதைப் போலவே); जीवितम् (வாழ்க்கை); अतिशयचपलम् (விரைந்து கடப்பது); विद्धि (அறிந்து கொள்); व्याध्यभिमानग्रस्तम् (நோய் மற்றும் ஆணவத்தால் பீடிக்கப்பட்டது); शोकहतम् (கவலையால் வாடுவது).",
        "meaning_en": "Just as a drop of water resting on a lotus leaf trembles and rolls off in an instant, so too is life fleeting and fragile. Know that the whole world is often gripped by illness, ego, and sorrow—therefore treasure each moment wisely.",
        "meaning_ta": "தாமரை இலையின் மேல் உள்ள நீர்த்துளி எப்போது வேண்டுமானாலும் நழுவி விழும் இயல்புடையது; அதைப் போலவே மனித வாழ்க்கையும் மிகவும் நிலையற்றது. நோய், ஆணவம், கவலை ஆகியவற்றால் உலகம் அலைக்கழிக்கப்படுகிறது என்பதை உணர்ந்து, கிடைத்த நேரத்தை நல்ல வழியில் பயன்படுத்துவோம்.",
        "meaning_hi": "जैसे कमल के पत्ते पर टिकी जल की बूँद अत्यंत चंचल होती है, वैसे ही यह जीवन भी क्षणभंगुर है। जान लो कि सारा संसार रोग, अहंकार और शोक से घिरा रहता है — अतः समय का सदुपयोग करो।",
        "meaning_te": "తామర ఆకుపై ఉన్న నీటిబొట్టు ఎంతో చంచలమైనది; అలాగే ఈ జీవితం కూడా ఎంతో అస్థిరమైనది. లోకమంతా వ్యాధి, అహంకారం, శోకాలతో నిండి ఉందని గ్రహించి సమయాన్ని సద్వినియోగం చేసుకోండి.",
        "wbw": [
            ("नलिनीदलगतजलम्", "water drop on a lotus leaf"),
            ("अतितरलम्", "exceedingly trembling / unsteady"),
            ("तद्वज्जीवितम्", "just like that is life"),
            ("अभिमानग्रस्तम्", "caught by ego / pride"),
        ],
        "deity_context": "தாமரை இலை நீர்த்துளி உவமையால் நேரத்தின் மதிப்பை உணர்த்தும்",
        "theme_en": "cherishing time with humility",
        "theme_ta": "நேரத்தின் மதிப்பும் பணிவான விழிப்புணர்வும்",
        "key_takeaway": "Because every moment is precious like a glistening dewdrop, use today for love, learning, and kindness.",
        "commentary_ta": "'தாமரை இலை நீர்த்துளி' என்பது இந்தியத் தத்துவத்தின் மிக அழகிய உவமை. இது பயத்தைத் தரவில்லை; மாறாக இன்றைய நாளை வீண் சண்டைகளிலோ ஆணவத்திலோ வீணாக்காமல், அன்போடும் தெளிவோடும் வாழத் தூண்டுகிறது.",
        "commentary_en": "The water-drop-on-a-lotus-leaf image is timeless poetry. Far from making children sad, it inspires gratitude: don't waste a precious day on small grudges or pride—enjoy your family and learn with wonder right now.",
        "recitation_note": "Keep a soft, flowing rhythm like a trembling dewdrop on the line 'nalinī-dala-gata-jalam atitaralam'.",
        "story_title": "காலைப் பனித்துளியும் நேரத்தின் அருமையும்",
        "story_source": "Nature Reflection Parable",
        "story_paragraphs": [
            "காலையில் தோட்டத்தில் தாமரை இலையின் மீது ஒளிர்ந்த பனித்துளியைப் பார்த்துக் குழந்தை வியந்தது. சில நிமிடங்களில் வெயில் வந்ததும் அந்தத் துளி மறைந்துவிட்டது.",
            "பாட்டி கூறினார்: 'அழகான ஒவ்வொரு நிமிடமும் அந்தப் பனித்துளி போன்றதுதான்; அதை அன்போடும் நன்றியோடும் பயன்படுத்தினால் நமது வாழ்வே ஒளிரும்.'",
        ],
        "story_moral": "கிடைத்த இன்றைய நாளை அன்பான செயல்களால் அழகுபடுத்துவோம்.",
        "activity": "Notice one small beautiful thing today (cloud, bird, music, hug) and say a quiet 'thank you' for that moment.",
        "parent_note": "Frame impermanence positively for Grades 4–6: it makes our family time, hugs, and curiosity even more valuable.",
    },
    {
        "title_ta": "பஜ கோவிந்தம் (3): சத்சங்கத்வே நிஸ்ஸங்கத்வம்",
        "title_en": "Bhaja Govindam v3: Satsangatve Nissangatvam",
        "original_lang": "sa",
        "original_script": (
            "सत्सङ्गत्वे निस्सङ्गत्वं\n"
            "निस्सङ्गत्वे निर्मोहत्वम् ।\n"
            "निर्मोहत्वे निश्चलतत्त्वं\n"
            "निश्चलतत्त्वे जीवन्मुक्तिः ॥ ९ ॥"
        ),
        "translit": (
            "Satsaṅgatve nissaṅgatvaṁ\n"
            "Nissaṅgatve nirmohatvam;\n"
            "Nirmohatve niścala-tattvaṁ\n"
            "Niścala-tattve jīvanmuktiḥ. (9)"
        ),
        "source": "Bhaja Govindam, Verse 9 (canonical) — Adi Shankaracharya (Public Domain)",
        "padavurai": "सत्सङ्गत्वे (நல்லோர் நட்பால்/கூட்டுறவால்); निस्सङ्गत्वम् (தீய பற்றுகள் நீங்குதல்); निर्मोहत्वम् (மயக்கமும் குழப்பமும் விலகுதல்); निश्चलतत्त्वम् (அசைக்க முடியாத மெய்யறிவு/மன உறுதி); जीवन्मुक्तिः (வாழும்போதே பெறும் உள்ளார்ந்த விடுதலையும் அமைதியும்).",
        "meaning_en": "From the company of the good (Satsanga) arises non-attachment; from non-attachment comes freedom from delusion; from freedom from delusion dawns steady, unshakable truth; and from steady truth comes inner freedom even while living (Jivanmukti).",
        "meaning_ta": "நல்லவர்களின் நட்பால் (சத்சங்கம்) தவறான பற்றுகள் நீங்கும்; அதனால் மன மயக்கம் விலகும்; மயக்கம் விலகினால் அசைக்க முடியாத உண்மையான அமைதி தோன்றும்; அந்த அமைதியே வாழும்போதே பெறும் உயர்ந்த விடுதலையாகும் (ஜீவன்முக்தி).",
        "meaning_hi": "सत्संगति से असंगति (अनावश्यक मोह से मुक्ति) आती है, उससे मोह-भ्रम दूर होता है, उससे निश्चल तत्वज्ञान प्राप्त होता है और उसी से जीते-जी मुक्ति (परम शांति) मिलती है।",
        "meaning_te": "సత్సంగం వల్ల అనవసర బంధాల నుండి విముక్తి కలుగుతుంది; దాని వల్ల మోహం నశిస్తుంది; మోహం నశించినపుడు నిశ్చలమైన సత్యజ్ఞానం లభిస్తుంది; అదే జీవితంలో పరమశాంతి (జీవన్ముక్తి).",
        "wbw": [
            ("सत्सङ्गत्वे", "through good company (satsanga)"),
            ("निस्सङ्गत्वम्", "detachment from unhealthy habits"),
            ("निर्मोहत्वम्", "freedom from confusion/delusion"),
            ("निश्चलतत्त्वम्", "steady, unshakable clarity"),
            ("जीवन्मुक्तिः", "living freedom & inner peace"),
        ],
        "deity_context": "நல்ல நட்பு மன அமைதியை எவ்வாறு உருவாக்குகிறது என்பதை விளக்கும்",
        "theme_en": "the power of good company (Satsanga)",
        "theme_ta": "நல்லோர் நட்பின் (சத்சங்கம்) வலிமை",
        "key_takeaway": "Choose uplifting friends, books, and media—good company builds steady clarity and lasting joy.",
        "commentary_ta": "இது ஒரு அழகான நான்கு-படி ஏணி: (1) நல்லோர் நட்பு → (2) தீய பழக்கங்களிலிருந்து விடுதலை → (3) தெளிந்த சிந்தனை → (4) அசைக்க முடியாத உள்ளார்ந்த அமைதி.",
        "commentary_en": "Think of this famous verse as a 4-step ladder to happiness: 1. Good company (Satsanga), 2. Letting go of unhelpful habits, 3. Clear thinking without confusion, 4. Calm, steady peace right here in daily life.",
        "recitation_note": "Notice the staircase link—each line begins with the last word of the previous line! Pause cleanly to feel the step upward.",
        "story_title": "நான்கு படிகள் கொண்ட அமைதி ஏணி",
        "story_source": "Advaita Pedagogy",
        "story_paragraphs": [
            "தீவிரமான போட்டி மற்றும் பரபரப்பான சூழலில் வாழ்ந்த ஒரு குடும்பம், வாரம் ஒருமுறை நண்பர்களுடன் சேர்ந்து 30 நிமிடங்கள் பஜனை, கதை, மற்றும் நல்ல உரையாடல் நடத்தத் தொடங்கியது.",
            "சில மாதங்களிலேயே குழந்தைகளுக்குத் தெளிந்த மனமும், பெரியவர்களுக்கு அமைதியான பொறுமையும் தானாக வளர்ந்தன.",
        ],
        "story_moral": "நல்ல நண்பர்கள், நல்ல நூல்கள், நல்ல சூழல் — இவையே சிறந்த வழிகாட்டிகள்.",
        "activity": "Draw a 4-step staircase and label each step: Good Friends → Less Worry → Clear Mind → Inner Peace.",
        "parent_note": "This verse is an ideal anchor for discussing digital habits, peer choices, and weekly family satsanga.",
    },
]

CHAPTER_DATA["4"] = [
    {
        "title_ta": "மகிஷாசுர மர்த்தினி (1): ஐகிரி நந்தினி",
        "title_en": "Aigiri Nandini v1 (Opening)",
        "original_lang": "sa",
        "original_script": (
            "अयि गिरिनन्दिनि नन्दितमेदिनि\n"
            "विश्वविनोदिनि नन्दिनुते ।\n"
            "गिरिवरविन्ध्यशिरोधिनिवासिनि\n"
            "विष्णुविलासिनि जिष्णुनुते ॥\n"
            "भगवति हे शितिकण्ठकुटुम्बिनि\n"
            "भूरिकुटुम्बिनि भूरिकृते ।\n"
            "जय जय हे महिषासुरमर्दिनि\n"
            "रम्यकपर्दिनि शैलसुते ॥ १ ॥"
        ),
        "translit": (
            "Ayi giri-nandini nandita-medini\n"
            "Viśva-vinodini nandi-nute,\n"
            "Giri-vara-vindhya-śirodhi-nivāsini\n"
            "Viṣṇu-vilāsini jiṣṇu-nute;\n"
            "Bhagavati he śiti-kaṇṭha-kuṭumbini\n"
            "Bhūri-kuṭumbini bhūri-kṛte,\n"
            "Jaya jaya he mahiṣāsura-mardini\n"
            "Ramya-kapardini śaila-sute. (1)"
        ),
        "source": "Mahishasura Mardini Stotram, Verse 1 — Traditional (Public Domain)",
        "padavurai": "गिरिनन्दिनि (மலைமகளே); नन्दितमेदिनि (பூமியை மகிழ்விப்பவளே); विश्वविनोदिनि (உலகை ஆனந்தப்படுத்துபவளே); विन्ध्यशिरोधिनिवासिनि (விந்திய மலையின் உச்சியில் வாழ்பவளே); शितिकण्ठकुटुम्बिनि (சிவபெருமானின் துணைவியே); भूरिकुटुम्बिनि (அனைத்து உயிர்களையும் தன் குடும்பமாகக் கொண்டவளே); जय जय हे महिषासुरमर्दिनि (தீமையை அழிக்கும் தாயே, வெற்றி உமதே!).",
        "meaning_en": "O Daughter of the Mountain, who brings joy to the Earth, delights the universe, and is praised by Nandi; dwelling atop the noble Vindhya peak, revered by Vishnu and Indra, consort of Shiva, Mother of a vast cosmic family—victory, victory to You, O slayer of Mahishasura, with lovely braided locks, O Daughter of the Himalayas!",
        "meaning_ta": "மலைமகளே, பூமிக்கு மகிழ்ச்சி தருபவளே, உலகை ஆனந்தப்படுத்துபவளே, நந்தியால் போற்றப்படுபவளே! விந்திய மலை உச்சியில் உறைபவளே, சிவபெருமானின் துணைவியே, அனைத்து உயிர்களையும் தன் பெரிய குடும்பமாகக் காப்பவளே! தீமையை அழிக்கும் மகிஷாசுர மர்த்தினியே, உமக்கு என்றும் வெற்றி!",
        "meaning_hi": "हे पर्वतपुत्री, पृथ्वी को आनंदित करने वाली, विश्व को हर्ष देने वाली, नंदी द्वारा स्तुत, विंध्य पर्वत शिखर पर निवास करने वाली, भगवान शिव की अर्धांगिनी और विशाल विश्व-परिवार की माता! हे महिषासुरमर्दिनी, आपकी सदैव जय हो!",
        "meaning_te": "ఓ పర్వత పుత్రికా, భూమికి ఆనందాన్ని కలిగించేదానా, విశ్వాన్ని మురిపించేదానా, వింధ్యగిరి శిఖరవాసినీ, శివుని ధర్మపత్నీ, సమస్త జగత్తును కుటుంబంగా కాపాడే తల్లీ! ఓ మహిషాసురమర్దినీ, నీకు నిత్యం జయము కలుగుగాక!",
        "wbw": [
            ("गिरिनन्दिनि", "Daughter of the Mountain (Parvati)"),
            ("नन्दितमेदिनि", "gladdener of the Earth"),
            ("भूरिकुटुम्बिनि", "Mother of a vast cosmic family"),
            ("जय जय हे", "victory, victory to You!"),
        ],
        "deity_context": "தீமையை அழித்து உலகிற்கு மகிழ்ச்சி தரும் அம்பிகையின் வீர–கருணை வடிவத்தை",
        "theme_en": "courage, joy, and universal family",
        "theme_ta": "தைரியம், மகிழ்ச்சி மற்றும் உலகக் குடும்பம்",
        "key_takeaway": "Devi is both fearless against harm and tender as the Mother of one vast world family ('bhuri-kutumbini').",
        "commentary_ta": "'ஐகிரி நந்தினி' பாடலின் துள்ளலான தாளம் குழந்தைகளுக்கு உடனடியாக உற்சாகத்தைத் தருகிறது. 'பூரி குடும்பினி' என்ற சொல் இந்தப் பூமியிலுள்ள அனைத்து மனிதர்களும் உயிர்களும் ஒரே பெரிய குடும்பம் என்பதைப் போதிக்கிறது.",
        "commentary_en": "The galloping rhythm of Aigiri Nandini feels like a celebration of courage. Notice 'bhūri-kuṭumbini'—the Goddess views all of us as one enormous family, encouraging global kids to embrace everyone with warmth.",
        "recitation_note": "Keep a lively, crisp 4-beat cadence, pausing joyfully before 'Jaya jaya he Mahiṣāsura-mardini'.",
        "story_title": "நவராத்திரியின் ஒன்பது இரவுகள்",
        "story_source": "Devi Mahatmyam / Navaratri Tradition",
        "story_paragraphs": [
            "மகிஷாசுரன் என்ற கொடிய ஆணவம் உலகைத் துன்புறுத்தியபோது, தேவர்களின் ஒருங்கிணைந்த நல்ல சக்தியாக அம்பிகை தோன்றினாள்.",
            "தீமை எவ்வளவு பெரிதாகத் தோன்றினாலும், நன்மையும் ஒற்றுமையும் இணைந்து நின்றால் எப்போதும் தர்மமே வெல்லும் என்பதே நவராத்திரியின் செய்தி.",
        ],
        "story_moral": "ஒற்றுமையான நன்மையின் சக்தி எப்போதும் தீமையை வெல்லும்.",
        "activity": "Clap along lightly with the family as you chant the closing refrain: 'Jaya jaya he Mahiṣāsura-mardini!'",
        "parent_note": "Great Navaratri family favorite! Explain 'Mahisha' symbolically as stubbornness, laziness, or bullying.",
    },
    {
        "title_ta": "மகிஷாசுர மர்த்தினி (2): சுரவர வர்ஷிணி",
        "title_en": "Aigiri Nandini v2 (Suravara Varshini)",
        "original_lang": "sa",
        "original_script": (
            "सुरवरवर्षिणि दुर्धरधर्षिणि\n"
            "दुर्मुखमर्षिणि हर्षरते ।\n"
            "त्रिभुवनपोषिणि शङ्करतोषिणि\n"
            "किल्बिषमोषिणि घोषरते ॥\n"
            "दनुजनिरोषिणि दितिसुतरोषिणि\n"
            "दुर्मदशोषिणि सिन्धुसुते ।\n"
            "जय जय हे महिषासुरमर्दिनि\n"
            "रम्यकपर्दिनि शैलसुते ॥ २ ॥"
        ),
        "translit": (
            "Suravara-varṣiṇi durdhara-dharṣiṇi\n"
            "Durmukha-marṣiṇi harṣa-rate,\n"
            "Tribhuvana-poṣiṇi śaṅkara-toṣiṇi\n"
            "Kilbiṣa-moṣiṇi ghoṣa-rate;\n"
            "Danuja-niroṣiṇi diti-suta-roṣiṇi\n"
            "Durmada-śoṣiṇi sindhu-sute,\n"
            "Jaya jaya he mahiṣāsura-mardini\n"
            "Ramya-kapardini śaila-sute. (2)"
        ),
        "source": "Mahishasura Mardini Stotram, Verse 2 — Traditional (Public Domain)",
        "padavurai": "सुरवरवर्षिणि (தேவர்களுக்கு வரம் பொழிபவளே); दुर्धरधर्षिणि (அடக்க முடியாத தீயவர்களை வெல்பவளே); त्रिभुवनपोषिणि (மூவுலகங்களையும் காத்துப் போஷிப்பவளே); शङ्करतोषिणि (சிவபெருமானை மகிழ்விப்பவளே); किल्बिषमोषिणि (குற்றங்களைப் போக்குபவளே); दुर्मदशोषिणि (தீய ஆணவத்தை வற்றச் செய்பவளே); सिन्धुसुते (பாற்கடல் திருமகளே).",
        "meaning_en": "O Showerer of boons upon the noble, conqueror of relentless foes, ever delighting in joy; nourisher of the three worlds, delight of Shiva, remover of faults, destroyer of arrogant pride—victory, victory to You, O slayer of Mahishasura, O Daughter of the Mountain!",
        "meaning_ta": "நல்லோர்களுக்கு வரங்களைப் பொழிபவளே, மூவுலகங்களையும் தாயைப் போல் போஷித்துப் பாதுகாப்பவளே, சிவபெருமானை மகிழ்விப்பவளே, தவறுகளை நீக்குபவளே, தீய ஆணவத்தை அழிப்பவளே — மகிஷாசுர மர்த்தினியே, உமக்கு என்றும் வெற்றி!",
        "meaning_hi": "हे देवताओं को श्रेष्ठ वरदान देने वाली, तीनों लोकों का पालन-पोषण करने वाली, भगवान शिव को प्रसन्न करने वाली, पापों को हरने वाली और अहंकार को समाप्त करने वाली! हे महिषासुरमर्दिनी, आपकी सदा जय हो!",
        "meaning_te": "దేవతలకు శ్రేష్ఠ వరాలను కురిపించేదానా, ముల్లోకాలను పోషించేదానా, శివునికి ఆనందాన్ని కలిగించేదానా, దోషాలను తొలగించేదానా, దుష్ట గర్వాన్ని అణచేదానా! ఓ మహిషాసురమర్దినీ, నీకు నిత్యం జయము!",
        "wbw": [
            ("सुरवरवर्षिणि", "showering boons upon the good"),
            ("त्रिभुवनपोषिणि", "nourisher of the three worlds"),
            ("किल्बिषमोषिणि", "remover of faults / impurities"),
            ("दुर्मदशोषिणि", "drier-up of toxic pride"),
        ],
        "deity_context": "மூவுலகங்களையும் காத்துப் போஷிக்கும் அன்னையின் கருணையை",
        "theme_en": "nourishing others while standing firm against wrong",
        "theme_ta": "பிறரைக் காத்துத் தீமையிடம் உறுதியாக நிற்றல்",
        "key_takeaway": "True courage protects and nourishes the gentle ('tribhuvana-poshini') while saying a firm no to bullying or pride.",
        "commentary_ta": "இப்பாடல் அன்னையின் இரு அழகிய பக்கங்களைக் காட்டுகிறது: நல்லோர்க்கு 'திரிபுவன போஷிணி' (மூவுலகையும் அன்போடு வளர்ப்பவள்), ஆணவத்திற்கு 'துர்மத சோஷிணி' (தீய கர்வத்தை நீக்குபவள்).",
        "commentary_en": "Real strength balances warmth with boundaries: nourish what is good ('tribhuvana-poṣiṇi') and peacefully stand firm against harmful ego ('durmada-śoṣiṇi').",
        "recitation_note": "Keep every '-iṇi' ending light and crisp like ankle bells while keeping a steady tempo.",
        "story_title": "தாயின் அன்பும் உறுதியும்",
        "story_source": "Family Virtue Reflection",
        "story_paragraphs": [
            "தாய் குழந்தைக்கு அன்போடு உணவூட்டுகிறாள்; அதே நேரத்தில் குழந்தை தீய பாதைக்குச் செல்லாமல் உறுதியாகத் தடுக்கவும் செய்கிறாள்.",
            "அம்பிகையின் இந்த இரு வடிவங்களும் நம் வாழ்க்கையில் கருணையையும் ஒழுக்கத்தையும் சமநிலையில் காக்கக் கற்றுத் தருகின்றன.",
        ],
        "story_moral": "அன்பும் நல்ஒழுக்கமும் சேர்ந்ததே உண்மையான பாதுகாப்பு.",
        "activity": "List two things you want to 'nourish' (good habits, friendships) and one habit you want to gently stop (procrastination, teasing).",
        "parent_note": "Point out the beautiful internal rhymes (-varṣiṇi, -dharṣiṇi, -poṣiṇi, -toṣiṇi) that make Sanskrit poetry sing.",
    },
    {
        "title_ta": "மகிஷாசுர மர்த்தினி (3): வெற்றிப் பல்லவி — ஐ ஜகதம்ப",
        "title_en": "Aigiri Nandini v3 (Victory Refrain)",
        "original_lang": "sa",
        "original_script": (
            "अयि जगदम्ब मदम्ब कदम्ब-\n"
            "वनप्रियवासिनि हासरते ।\n"
            "शिखरि शिरोमणि तुङ्गहिमालय-\n"
            "शृङ्गनिजालय मध्यगते ॥\n"
            "मधुमधुरे मधुकैटभगञ्जिनि\n"
            "कैटभभञ्जिनि रासरते ।\n"
            "जय जय हे महिषासुरमर्दिनि\n"
            "रम्यकपर्दिनि शैलसुते ॥ ३ ॥"
        ),
        "translit": (
            "Ayi jagadamba mad-amba kadamba-\n"
            "Vana-priya-vāsini hāsa-rate,\n"
            "Śikhari śiromaṇi tuṅga-himālaya-\n"
            "Śṛṅga-nijālaya madhya-gate;\n"
            "Madhu-madhure madhu-kaiṭabha-gañjini\n"
            "Kaiṭabha-bhañjini rāsa-rate,\n"
            "Jaya jaya he mahiṣāsura-mardini\n"
            "Ramya-kapardini śaila-sute. (3)"
        ),
        "source": "Mahishasura Mardini Stotram, Verse 3 (Victory Chorus) — Traditional (Public Domain)",
        "padavurai": "जगदम्ब (உலக அன்னையே); मदम्ब (என் தாயே); कदम्बवनप्रियवासिनि (கதம்ப வனத்தில் மகிழ்ந்து வாழ்பவளே); हासरते (புன்னகையால் ஒளிர்பவளே); तुङ्गहिमालयशृङ्ग (உயர்ந்த இமயமலைச் சிகரத்தில்); मधुमधुरे (தேனை விட இனிமையானவளே); जय जय हे महिषासुरमर्दिनि (என்றும் வெற்றி உமதே!).",
        "meaning_en": "O Mother of the Universe, my own Mother, who loves to dwell in the fragrant kadamba grove and delights in laughter; enthroned amid the towering peaks of the noble Himalayas, sweeter than honey, vanquisher of Madhu and Kaitabha—victory, victory to You, O slayer of Mahishasura!",
        "meaning_ta": "உலக அன்னையே, என் அன்னையே! மணம் வீசும் கதம்ப வனத்தில் மகிழ்ந்து வாழ்பவளே, எப்போதும் புன்னகை பூப்பவளே, உயர்ந்த இமயமலைச் சிகரத்தைத் தன் இல்லமாகக் கொண்டவளே, தேனை விட இனிமையானவளே — மகிஷாசுர மர்த்தினியே, உமக்கு என்றும் வெற்றி!",
        "meaning_hi": "हे जगन्माता, मेरी अपनी माता! कदंब वन में प्रसन्नतापूर्वक निवास करने वाली, मुस्कान से सुशोभित, ऊँचे हिमालय शिखर पर विराजमान, मधु से भी अधिक मधुर — हे महिषासुरमर्दिनी, आपकी सदैव जय हो!",
        "meaning_te": "ఓ జగదంబ, నా తల్లీ! కదంబ వనంలో ఆనందంగా నివసించేదానా, చిరునవ్వుతో శోభించేదానా, ఉన్నతమైన హిమాలయ శిఖరాలలో కొలువైనదానా, తేనెకంటే మధురమైనదానా! ఓ మహిషాసురమర్దినీ, నీకు నిత్యం జయము!",
        "wbw": [
            ("जगदम्ब मदम्ब", "Mother of the world, my own Mother"),
            ("हासरते", "delighting in gentle smiles"),
            ("मधुमधुरे", "sweeter than honey"),
            ("जय जय हे", "victory, victory!"),
        ],
        "deity_context": "உலக அன்னையைத் 'என் தாயே' என்று உரிமையோடு அழைக்கும்",
        "theme_en": "personal closeness and fearless joy",
        "theme_ta": "இறைவியோடு உரிமையான நெருக்கமும் மகிழ்ச்சியும்",
        "key_takeaway": "The Mother of the whole universe ('Jagadamba') is also warmly your own Mother ('Mad-amba').",
        "commentary_ta": "'ஜகதம்ப' (உலகத் தாய்) என்ற சொல்லுக்கடுத்தே 'மதம்ப' (என் தாய்) என்று அழைப்பது பக்தியின் மிக உயர்ந்த நெருக்கம். புன்னகைக்கும் இனிமைக்கும் இடையில் தர்ம வெற்றிப் பாடல் அமைந்துள்ளது.",
        "commentary_en": "Calling the cosmic Goddess 'mad-amba' (my own mother) bridges awe and intimacy. In global homes far from grandparents, this verse brings deep comfort and warmth.",
        "recitation_note": "Note the loving tone shift on 'Ayi jagadamba mad-amba' before rising into the energetic victory chorus.",
        "story_title": "கதம்ப வனமும் மதுரை மீனாட்சியும்",
        "story_source": "South Indian Sacred Heritage",
        "story_paragraphs": [
            "தென்னிந்தியப் பழம்பெரும் நகரான மதுரை, ஒரு காலத்தில் மணம் வீசும் 'கதம்ப வனமாக' இருந்தது; அங்கு அன்னை மீனாட்சி கருணையோடும் புன்னகையோடும் அருள்பாலிக்கிறாள்.",
            "இமயமலை தொடங்கி மதுரை வரை ஒரே அன்னையின் கருணை நமக்கெல்லாம் துணையாக உள்ளது.",
        ],
        "story_moral": "அன்புள்ள புன்னகையே இறைஅருளின் மிக அழகிய அடையாளம்.",
        "activity": "Sing the victory refrain together after finishing a challenging week of school or work.",
        "parent_note": "Connect 'kadamba-vana' with Madurai's temple heritage so kids link Sanskrit poetry and Tamil culture seamlessly.",
    },
    {
        "title_ta": "அன்னபூர்ணா ஸ்தோத்திரம் (1): நித்யானந்தகரீ",
        "title_en": "Annapurna Stotram v1: Nityanandakari",
        "original_lang": "sa",
        "original_script": (
            "नित्यानन्दकरी वराभयकरी सौन्दर्यरत्नाकरी\n"
            "निर्धूताखिलघोरपावनकरी प्रत्यक्षमाहेश्वरी ।\n"
            "प्रालेयाचलवंशपावनकरी काशीपुराधीश्वरी\n"
            "भिक्षां देहि कृपावलम्बनकरी मातान्नपूर्णेश्वरी ॥ १ ॥"
        ),
        "translit": (
            "Nityānandakarī varābhayakarī saundarya-ratnākarī\n"
            "Nirdhūtākhila-ghora-pāvanakarī pratyakṣa-māheśvarī;\n"
            "Prāleyācala-vaṁśa-pāvanakarī kāśīpurādhīśvarī\n"
            "Bhikṣāṁ dehi kṛpāvalambanakarī mātānnapūrṇeśvarī. (1)"
        ),
        "source": "Sri Annapurna Stotram, Verse 1 — Adi Shankaracharya (Public Domain)",
        "padavurai": "नित्यानन्दकरी (நித்திய ஆனந்தத்தைத் தருபவள்); वराभयकरी (வரமும் அபயமும் அளிப்பவள்); सौन्दर्यरत्नाकरी (அழகுக் கடலானவள்); काशीपुराधीश्वरी (காசி நகரின் தலைவி); भिक्षां देहि (அருளும் உணவும் பிச்சையாக அருளுங்கள்); कृपावलम्बनकरी (கருணையே ஆதாரமானவள்); माता अन्नपूर्णेश्वरी (தாய் அன்னபூரணி).",
        "meaning_en": "O Giver of eternal bliss, bestower of boons and fearlessness, ocean of radiant beauty, purifier of all distress, visible Supreme Mother, glory of the Himalayan lineage, Queen of Kashi, and pillar of mercy—O Mother Annapurneshwari, grant me Your sacred alms (of nourishment and wisdom)!",
        "meaning_ta": "நித்திய ஆனந்தத்தைத் தருபவளே, வரமும் அச்சமின்மையும் அருள்பவளே, அழகுக் கடலே, துன்பங்களைத் தூய்மைப்படுத்துபவளே, இமயமலை மரபின் பெருமையே, காசி நகரின் அரசியே, கருணையே ஆதாரமாகக் கொண்ட தாய் அன்னபூரணியே! எனக்கு ஞானமும் நலமும் நிறைந்த பிச்சையை (அருளை) வழங்குவாயாக!",
        "meaning_hi": "हे नित्य आनंद देने वाली, वर और अभय प्रदान करने वाली, सौंदर्य की सागर, पापों को शुद्ध करने वाली, काशी की अधीश्वरी, कृपा का सहारा देने वाली माता अन्नपूर्णेश्वरी! हमें ज्ञान एवं अन्न रूपी भिक्षा प्रदान करें।",
        "meaning_te": "నిత్యానందాన్ని కలిగించేదానా, వరము-అభయము ఇచ్చేదానా, సౌందర్య సముద్రురాలా, కాశీపుర అధీశ్వరీ, దయకు ఆధారమైన ఓ మాతా అన్నపూర్ణేశ్వరీ! మాకు జ్ఞానం మరియు అన్నం అనే భిక్షను ప్రసాదించు.",
        "wbw": [
            ("नित्यानन्दकरी", "giver of eternal joy"),
            ("वराभयकरी", "giver of boons and fearlessness"),
            ("काशीपुराधीश्वरी", "Queen of Kashi"),
            ("भिक्षां देहि", "grant us nourishment & grace"),
        ],
        "deity_context": "உணவு மற்றும் ஞானத்தைத் தாய்போல் வழங்கும் அன்னை அன்னபூரணியை",
        "theme_en": "gratitude for food and humble asking for wisdom",
        "theme_ta": "உணவிற்கான நன்றியும் ஞானத்திற்கான பணிவான வேண்டுதலும்",
        "key_takeaway": "Every meal is a gift from Mother Annapurna—eat with gratitude and waste nothing.",
        "commentary_ta": "காசியில் சிவபெருமானுக்கே அன்னபூரணி அன்னம் வழங்கிய வரலாறு, 'உணவே பிரம்மம்' (அன்னம் பிரம்மா) என்ற வேதத் தத்துவத்தை உயிர்ப்பிக்கிறது. நாம் சாப்பிடும் ஒவ்வொரு பருக்கையும் தாயின் கருணை.",
        "commentary_en": "Composed by Adi Shankaracharya in sacred Kashi, this hymn honors food as the foundation of life and clear thinking. Saying 'bhikṣāṁ dehi' teaches humility: everything we enjoy is a gift, never a guarantee.",
        "recitation_note": "Recite in the graceful Shardula-vikridita meter, dwelling gently on 'mātānnapūrṇeśvarī'.",
        "story_title": "காசியில் உணவின் பெருமை",
        "story_source": "Kashi Sacred Tradition",
        "story_paragraphs": [
            "உணவு இல்லாமல் உடலும் இல்லை, அறிவும் வளராது என்பதை உலகிற்கு உணர்த்த சிவபெருமானே ஒருநாள் அன்னபூரணியிடம் பிச்சைப் பாத்திரம் ஏந்தி நின்றதாகப் புராணங்கள் கூறுகின்றன.",
            "அன்றிலிருந்து உணவை மதிப்பதும் பகிர்ந்து உண்பதும் மிக உயர்ந்த அறமாகப் போற்றப்படுகிறது.",
        ],
        "story_moral": "உணவை ஒருபோதும் வீணாக்காமல், பகிர்ந்து உண்ணும் பழக்கத்தை வளர்ப்போம்.",
        "activity": "Finish everything on your plate thoughtfully this week and thank the person who cooked the meal.",
        "parent_note": "Great before family dinners—link 'bhiksam dehi' with appreciating farmers, cooks, and shared food.",
    },
    {
        "title_ta": "அன்னபூர்ணா ஸ்தோத்திரம் (2): நானாரத்ன விசித்ர",
        "title_en": "Annapurna Stotram v2: Nanaratna Vichitra",
        "original_lang": "sa",
        "original_script": (
            "नानारत्नविचित्रभूषणकरी हेमाम्बराडम्बरी\n"
            "मुक्ताहारविलम्बमानविलसद्वक्षोजकुम्भान्तरी ।\n"
            "काश्मीरागरुवासिता रुचिकरी काशीपुराधीश्वरी\n"
            "भिक्षां देहि कृपावलम्बनकरी मातान्नपूर्णेश्वरी ॥ २ ॥"
        ),
        "translit": (
            "Nānā-ratna-vicitra-bhūṣaṇakarī hemāmbarāḍambarī\n"
            "Muktāhāra-vilambamāna-vilasad-vakṣoja-kumbhāntarī;\n"
            "Kāśmīrāgaru-vāsitā rucikarī kāśīpurādhīśvarī\n"
            "Bhikṣāṁ dehi kṛpāvalambanakarī mātānnapūrṇeśvarī. (2)"
        ),
        "source": "Sri Annapurna Stotram, Verse 2 — Adi Shankaracharya (Public Domain)",
        "padavurai": "नानारत्नविचित्रभूषणकरी (பல வகை ரத்தின ஆபரணங்கள் அணிந்தவள்); हेमाम्बराडम्बरी (தங்க நிறப் பட்டாடை உடுத்தியவள்); मुक्ताहार (முத்து மாலை அணிந்தவள்); काश्मीरागरुवासिता (குங்குமப்பூ மற்றும் அகில் நறுமணம் கொண்டவள்); रुचिकरी (மனதிற்குப் பிடித்த அழகியவள்); माता अन्नपूर्णेश्वरी (அன்னை அன்னபூரணி).",
        "meaning_en": "Adorned with wonderfully varied jewels, robed in radiant golden silk, graced with gleaming pearl garlands, fragrant with saffron and agaru wood, pleasing and auspicious Queen of Kashi, pillar of mercy—O Mother Annapurneshwari, grant us Your sacred alms!",
        "meaning_ta": "பலவித நவரத்தின அணிகலன்களும் தங்க நிறப் பட்டாடையும் முத்து மாலையும் அணிந்து, குங்குமப்பூ மற்றும் அகில் நறுமணம் கமழும் அழகிய காசி நகரின் அரசியே, கருணையே ஆதாரமான தாய் அன்னபூரணியே! எங்களுக்கு அருளையும் உணவையும் வழங்குவாயாக!",
        "meaning_hi": "अनेक प्रकार के रत्न आभूषणों और स्वर्ण वस्त्रों से सुशोभित, मोतियों की माला धारण करने वाली, केसर और अगरु की सुगंध से युक्त काशी की स्वामिनी माता अन्नपूर्णेश्वरी! हमें अपनी कृपा रूपी भिक्षा प्रदान करें।",
        "meaning_te": "నానావిధ రత్నాభరణాలతో, బంగారు పట్టువస్త్రంతో, ముత్యాల హారంతో, కుంకుమపువ్వు-అగరు సువాసనలతో శోభిల్లే కాశీపుర అధీశ్వరీ, ఓ మాతా అన్నపూర్ణేశ్వరీ! మాకు కృపాభిక్షను ప్రసాదించు.",
        "wbw": [
            ("नानारत्न", "many varied jewels"),
            ("हेमाम्बर", "golden silk garment"),
            ("मुक्ताहार", "pearl garland"),
            ("रुचिकरी", "delightful, auspicious"),
        ],
        "deity_context": "இயற்கையின் செழுமையும் நறுமணமும் நிறைந்த அன்னபூரணியின் திருக்கோலத்தை",
        "theme_en": "appreciating abundance with humility",
        "theme_ta": "செழுமையைப் பணிவோடும் நன்றியோடும் ஏற்றுக்கொள்ளுதல்",
        "key_takeaway": "True prosperity ('anna-purna') shines brightest when paired with mercy ('krpa') and sharing.",
        "commentary_ta": "பொன்னும் முத்தும் நறுமணமும் இங்கு ஆடம்பரத்தின் அடையாளமல்ல; தாயின் வீட்டில் எல்லா வளங்களும் குறைவில்லாமல் இருப்பதன் குறியீடு — அதை அவள் அனைவருக்கும் அன்போடு பகிர்ந்தளிக்கிறாள்.",
        "commentary_en": "Gold, pearls, and saffron symbolize abundance—yet every verse ends by remembering mercy ('kṛpāvalambanakarī'). Abundance is meant to nourish and uplift, never to boast.",
        "recitation_note": "Keep a calm, reverent breath through the long Sanskrit compounds; pause slightly before 'kāśīpurādhīśvarī'.",
        "story_title": "விருந்துண்ட குழந்தையின் சிரிப்பு",
        "story_source": "Annadanam Tradition",
        "story_paragraphs": [
            "ஒரு திருவிழாவின்போது பெரியவர்கள் உணவை அழகாகவும் மரியாதையோடும் பரிமாறியதைக் கண்ட குழந்தை, 'நமக்குப் பிடித்த மாதிரி அலங்காரம் செய்து பரிமாறுவதும் ஒரு அன்பா?' என்று கேட்டது.",
            "உணவு மட்டும் அல்ல, அன்பான உபசரிப்பும் நறுமணமான சூழலும் அன்னபூரணியின் அருளை வெளிப்படுத்துகின்றன.",
        ],
        "story_moral": "கொடுக்கும்போது அழகாகவும் மரியாதையோடும் மகிழ்ச்சியாகவும் கொடுப்போம்.",
        "activity": "Help set the dinner table neatly tonight so your family enjoys mealtime in a calm, welcoming space.",
        "parent_note": "Encourage kids to notice how care in serving food expresses love just like saffron and pearls in poetry.",
    },
    {
        "title_ta": "அன்னபூர்ணா ஸ்தோத்திரம் (12): அன்னபூர்ணே சதாபூர்ணே",
        "title_en": "Annapurna Stotram v12: Annapurne Sadapurne",
        "original_lang": "sa",
        "original_script": (
            "अन्नपूर्णे सदापूर्णे शङ्करप्राणवल्लभे ।\n"
            "ज्ञानवैराग्यसिद्ध्यर्थं भिक्षां देहि च पार्वति ॥ १२ ॥"
        ),
        "translit": (
            "Annapūrṇe sadāpūrṇe śaṅkara-prāṇa-vallabhe,\n"
            "Jñāna-vairāgya-siddhyarthaṁ bhikṣāṁ dehi ca pārvati. (12)"
        ),
        "source": "Sri Annapurna Stotram, Closing Prayer (Verse 12) — Adi Shankaracharya (Public Domain)",
        "padavurai": "अन्नपूर्णे (உணவால் நிறைந்த தாயே); सदापूर्णे (எப்போதும் குறைவில்லாத நிறைவு உடையவளே); शङ्करप्राणवल्लभे (சிவபெருமானின் உயிர்த் துணைவியே); ज्ञान (மெய்யறிவு); वैराग्य (பற்றற்ற மன அமைதி); सिद्ध्यर्थम् (அடைவதற்காக); भिक्षां देहि (அருளைப் பிச்சையாகத் தாருங்கள்); पार्वति (பார்வதி தேவியே).",
        "meaning_en": "O Mother Annapurna, ever full and complete, beloved of Lord Shiva! Grant me Your sacred alms, O Parvati, for the attainment of true wisdom (Jnana) and calm inner freedom (Vairagya).",
        "meaning_ta": "உணவின் நிறைவானவளே, எப்போதும் குறையாத பூரணமே, சிவபெருமானின் உயிர்த் துணைவியே! பார்வதி தேவியே, எங்களுக்கு உண்மையான ஞானத்தையும் (அறிவு) பற்றற்ற மன அமைதியையும் (வைராக்கியம்) அடைவதற்கான அருளைப் பிச்சையாக வழங்குவாயாக!",
        "meaning_hi": "हे अन्नपूर्णे, हे सदैव पूर्ण रहने वाली, भगवान शिव की प्राणवल्लभा, हे पार्वती! मुझे ज्ञान और वैराग्य की सिद्धि हेतु अपनी कृपा रूपी भिक्षा प्रदान करें।",
        "meaning_te": "ఓ అన్నపూర్ణా, ఎల్లప్పుడూ సంపూర్ణురాలా, శివుని ప్రాణవల్లభా, ఓ పార్వతీ! నాకు జ్ఞానము మరియు వైరాగ్యము సిద్ధించేందుకు నీ కృపాభిక్షను ప్రసాదించు.",
        "wbw": [
            ("सदापूर्णे", "ever complete and abundant"),
            ("ज्ञान", "true wisdom / insight"),
            ("वैराग्य", "inner steadiness / non-attachment"),
            ("भिक्षां देहि", "grant us this sacred gift"),
        ],
        "deity_context": "பூரண நிறைவோடு ஞானமும் மன அமைதியும் தரும் அன்னை அன்னபூரணியை",
        "theme_en": "praying for wisdom and inner contentment",
        "theme_ta": "ஞானம் மற்றும் மன நிறைவிற்கான பிரார்த்தனை",
        "key_takeaway": "The highest nourishment is not just food for the body, but wisdom and steady contentment for the mind.",
        "commentary_ta": "இது அன்னபூர்ணா ஸ்தோத்திரத்தின் சிகர வரி. நாம் வெறும் உணவை மட்டும் கேட்கவில்லை — 'ஞானம்' (நல்லறிவு) மற்றும் 'வைராக்கியம்' (தெளிவான மன அமைதி) என்ற இரு ஆன்மீகச் செல்வங்களையே வேண்டுகிறோம்.",
        "commentary_en": "This beloved two-line closing is easy enough for a young child to memorize before dinner, yet deep enough for lifelong contemplation: nourish our body, yes, and nourish our mind with wisdom (jnana) and peaceful balance (vairagya).",
        "recitation_note": "Recite slowly and clearly before the main meal of the day; palms joined in gratitude.",
        "story_title": "இருவகைப் பசியைத் தீர்க்கும் தாய்",
        "story_source": "Vedantic Teaching",
        "story_paragraphs": [
            "மனிதனுக்கு இரண்டு பசிகள் உள்ளன: வயிற்றுப் பசி (உணவு), மற்றும் மனப் பசி (அறிவும் அமைதியும்).",
            "அன்னை அன்னபூரணி இரண்டையும் நிறைவு செய்யும் 'சதாபூர்ணை' ஆவாள்.",
        ],
        "story_moral": "உடலுக்கு நல்ல உணவும், மனதுக்கு நல்ல அறிவும் அமைதியும் அவசியம்.",
        "activity": "Memorize this short 2-line verse and recite it together before lunch or dinner this week.",
        "parent_note": "Pairs naturally with 'Brahmarpanam' from Level 1—now kids know both the Gita meal prayer and the Annapurna prayer!",
    },
    {
        "title_ta": "லலிதா பஞ்சரத்னம் (தொடக்கம்): பிராத: ஸ்மராமி லலிதா",
        "title_en": "Lalita Pancharatnam Opening (Devi Essence)",
        "original_lang": "sa",
        "original_script": (
            "प्रातः स्मरामि ललितावदनारविन्दं\n"
            "बिम्बाधरं पृथुलमौक्तिकशोभिनासम् ।\n"
            "आकर्णदीर्घनयनं मणिकुण्डलाढ्यं\n"
            "मन्दस्मितं मृगमदोज्ज्वलफालदेशम् ॥ १ ॥"
        ),
        "translit": (
            "Prātaḥ smarāmi lalitā-vadanāravindaṁ\n"
            "Bimbādharaṁ pṛthula-mauktika-śobhi-nāsam;\n"
            "Ākarṇa-dīrgha-nayanaṁ maṇi-kuṇḍalāḍhyaṁ\n"
            "Manda-smitaṁ mṛga-madojjvala-phāla-deśam. (1)"
        ),
        "source": "Sri Lalita Pancharatnam, Verse 1 — Adi Shankaracharya (Public Domain)",
        "padavurai": "प्रातः (அதிகாலையில்); स्मरामि (நினைக்கிறேன்); ललिता (அன்னை லலிதா திரிபுரசுந்தரி); वदनारविन्दम् (தாமரை போன்ற திருமுகத்தை); मन्दस्मितम् (மென்மையான புன்னகை); उज्ज्वलफालदेशम् (ஒளிரும் நெற்றிப் பகுதியை).",
        "meaning_en": "At dawn I remember the lotus-like face of Mother Lalita—with ruby-bright lips, a lustrous pearl nose-ornament, graceful wide eyes reaching toward the ears, sparkling gem earrings, a gentle serene smile, and a forehead glowing bright with tilaka.",
        "meaning_ta": "அதிகாலையில் நான் அன்னை லலிதாவின் தாமரை போன்ற திருமுகத்தை நினைக்கிறேன் — சிவந்த உதடுகள், ஒளிரும் முத்து மூக்குத்தி, காது வரை நீண்ட கருணைக் கண்கள், ரத்தினக் குண்டலங்கள், மென்மையான புன்னகை மற்றும் பிரகாசிக்கும் நெற்றித் திலகத்தோடு திகழும் அன்னையை வணங்குகிறேன்.",
        "meaning_hi": "मैं प्रातःकाल माता ललिता के कमल-समान मुख का स्मरण करता हूँ — जिनके अधर बिम्बफल से लाल हैं, नासिका मोती से सुशोभित है, नेत्र कानों तक विस्तृत हैं, कानों में रत्न-कुंडल हैं, मंद मुस्कान है और भालप्रदेश उज्ज्वल तिलक से चमक रहा है।",
        "meaning_te": "నేను ప్రాతఃకాలంలో మాతా లలిత యొక్క కమలం వంటి ముఖాన్ని స్మరిస్తున్నాను — అందమైన పెదవులు, మెరిసే ముత్యపు ముక్కుపుడక, కరుణతో కూడిన విశాల నేత్రాలు, రత్న కుండలాలు, చిరునవ్వు మరియు ప్రకాశించే నుదుటితో వెలిగే తల్లిని ధ్యానిస్తున్నాను.",
        "wbw": [
            ("प्रातः स्मरामि", "at dawn I remember"),
            ("वदनारविन्दम्", "lotus-like serene face"),
            ("मन्दस्मितम्", "gentle, calm smile"),
            ("उज्ज्वलफालदेशम्", "brightly glowing forehead"),
        ],
        "deity_context": "அதிகாலையில் மென்மையான புன்னகையுடன் அருளும் அன்னை லலிதாவை",
        "theme_en": "starting the morning with calm beauty",
        "theme_ta": "அமைதியான அழகோடு நாளைத் தொடங்குதல்",
        "key_takeaway": "Remembering a serene smiling presence at dawn ('manda-smitam') sets a peaceful tone for the whole day.",
        "commentary_ta": "'பிராத: ஸ்மராமி' (அதிகாலையில் நினைக்கிறேன்) என்று தொடங்கும் இப்பாடல், காலையில் கண் விழித்தவுடன் கவலைகளை நினைக்காமல், புன்னகையும் அருளும் நிறைந்த தாயின் திருமுகத்தை நினைக்கக் கற்றுத்தருகிறது.",
        "commentary_en": "In the serene Vasantatilaka meter, Adi Shankaracharya invites us to greet the morning with 'prātaḥ smarāmi'—remembering a gentle smile ('manda-smitam') and bright focus before checking phones or rushing.",
        "recitation_note": "Recite gently right after waking or before lighting the morning lamp; let 'manda-smitam' evoke a calm smile.",
        "story_title": "அதிகாலையின் முதல் எண்ணம்",
        "story_source": "Morning Sadhana Tradition",
        "story_paragraphs": [
            "ஒரு நாளின் முதல் எண்ணம் அந்த நாள் முழுவதன் மனநிலையைத் தீர்மானிக்கிறது. அவசரத்திற்கு முன் ஒரு புன்னகையையும் நன்றியையும் நினைத்தால் மனம் அமைதியாகிறது.",
            "அன்னை லலிதாவின் 'மந்தஸ்மிதம்' (மென்மையான புன்னகை) நமக்கு அந்த அமைதியான தொடக்கத்தைத் தருகிறது.",
        ],
        "story_moral": "அதிகாலையின் முதல் நிமிடத்தைப் புன்னகையோடும் அமைதியோடும் தொடங்குவோம்.",
        "activity": "Tomorrow morning, before speaking a word or looking at a screen, smile gently and say 'Prātaḥ smarāmi'.",
        "parent_note": "This bridges into Level 4's Lalita Sahasranama studies smoothly while remaining gentle and visual for elementary learners.",
    },
]


CHAPTER_DATA["5"] = [
    {
        "title_ta": "ஹனுமான் சாலீசா தோஹா 1: ஸ்ரீ குரு சரண சரோஜ ரஜ",
        "title_en": "Hanuman Chalisa Doha 1: Shri Guru Charana",
        "original_lang": "hi",
        "original_script": (
            "श्रीगुरु चरन सरोज रज, निज मनु मुकुरु सुधारि ।\n"
            "बरनउँ रघुबर बिमल जसु, जो दायकु फल चारि ॥\n"
            "बुद्धिहीन तनु जानिके, सुमिरौं पवन-कुमार ।\n"
            "बल बुद्धि बिद्या देहु मोहिं, हरहु कलेस बिकार ॥"
        ),
        "translit": (
            "Śrī guru carana saroja raja, nija manu mukuru sudhāri;\n"
            "Baranaũ raghubara bimala jasu, jo dāyaku phala cāri.\n"
            "Buddhi-hīna tanu jānike, sumiraũ pavana-kumāra;\n"
            "Bala buddhi bidyā dehu mohiṁ, harahu kalesa bikāra."
        ),
        "source": "Sri Hanuman Chalisa, Opening Dohas 1–2 — Goswami Tulsidas (Public Domain, Awadhi)",
        "padavurai": "श्रीगुरु चरन सरोज रज (குருவின் தாமரைப் பாதத் தூசியால்); निज मनु मुकुरु सुधारि (என் மனமெனும் கண்ணாடியைத் தூய்மைப்படுத்தி); रघुबर बिमल जसु (ஸ்ரீ ராமரின் தூய புகழை); फल चारि (அறம், பொருள், இன்பம், வீடு எனும் நான்கு பயன்கள்); बल बुद्धि बिद्या (வலிமை, அறிவு, கல்வி); हरहु कलेस बिकार (துன்பங்களையும் குறைகளையும் நீக்குக).",
        "meaning_en": "Cleansing the mirror of my mind with the sacred dust of my Guru's lotus feet, I sing the spotless glory of Sri Rama, which grants the four fruits of life (Dharma, Artha, Kama, Moksha). Knowing myself humble and limited in wisdom, I remember the Son of the Wind (Hanuman): please grant me strength, wisdom, and true learning, and remove my distress and faults.",
        "meaning_ta": "குருவின் தாமரைப் பாதத் தூசியால் என் மனமெனும் கண்ணாடியைத் தூய்மைப்படுத்தி, நான்கு புருஷார்த்தங்களைத் தரும் ஸ்ரீ ராமரின் மாசற்ற புகழைப் பாடுகிறேன். என் சிற்றறிவை உணர்ந்து வாயுபுத்திரனான ஹனுமானை நினைக்கிறேன்: எனக்கு வலிமை, புத்தி, கல்வி ஆகியவற்றை அருளி, என் துன்பங்களையும் குறைகளையும் நீக்கியருளுவாயாக.",
        "meaning_hi": "श्री गुरु के चरण-कमलों की धूल से अपने मन रूपी दर्पण को स्वच्छ करके मैं श्री रघुनाथजी के निर्मल यश का वर्णन करता हूँ, जो चारों फल देने वाला है। स्वयं को अल्पबुद्धि जानकर मैं पवनकुमार का स्मरण करता हूँ — हे प्रभो! मुझे बल, बुद्धि और विद्या दीजिए तथा मेरे क्लेश और विकार दूर कीजिए।",
        "meaning_te": "శ్రీ గురువుగారి పాదపద్మాల ధూళితో నా మనస్సు అనే అద్దాన్ని శుభ్రపరుచుకుని, నాలుగు పురుషార్థాలను ప్రసాదించే శ్రీరాముని నిర్మల కీర్తిని వర్ణిస్తున్నాను. నా అల్పబుద్ధిని తెలుసుకుని పవనకుమారుని స్మరిస్తున్నాను: నాకు బలం, బుద్ధి, విద్యలను ప్రసాదించి నా క్లేశాలను, దోషాలను తొలగించు.",
        "wbw": [
            ("मनु मुकुरु", "mirror of the mind"),
            ("सुधारि", "polishing / cleansing"),
            ("बल बुद्धि बिद्या", "strength, wisdom, and learning"),
            ("हरहु कलेस बिकार", "remove distress and inner faults"),
        ],
        "deity_context": "மனமெனும் கண்ணாடியைத் தூய்மைப்படுத்தி வலிமை, அறிவு, கல்வி வேண்டும்",
        "theme_en": "humble prayer for strength, wisdom, and learning",
        "theme_ta": "வலிமை, அறிவு, கல்விக்கான பணிவான பிரார்த்தனை",
        "key_takeaway": "Hanuman's gift is not just physical strength—it is 'Bala, Buddhi, Vidya': strength, wisdom, and learning together.",
        "commentary_ta": "துளசிதாசரின் ஹனுமான் சாலீசா, அவதி மொழியில் எழுதப்பட்ட மிகப் புகழ்பெற்ற பக்திப் பாடலாகும். மனதை 'முகுரு' (கண்ணாடி) என்று கூறுவது மிக அழகிய உவமை — கண்ணாடி தூய்மையாக இருந்தால்தான் நமது உண்மையான அழகு தெரியும்.",
        "commentary_en": "Tulsidas begins the Hanuman Chalisa with pure humility: wipe the dust off the mirror of your mind ('manu mukuru') with reverence for teachers, then ask Hanuman for the complete trio every student needs—Bala (strength), Buddhi (wisdom), and Vidya (learning).",
        "recitation_note": "Read slowly as a calm opening Doha before starting the faster Chaupai verses; pause gently at the commas.",
        "story_title": "மனமெனும் கண்ணாடி",
        "story_source": "Bhakti Pedagogy — Tulsidas Tradition",
        "story_paragraphs": [
            "தூசி படிந்த கண்ணாடியில் நம் முகம் தெளிவாகத் தெரியாது; ஆனால் ஒரு துணியால் துடைத்தால் தெளிவாகத் தெரியும்.",
            "அதுபோலவே குருவையும் பெரியோரையும் மதிக்கும் பணிவான மனதில்தான் நன்மை, வலிமை, கல்வி ஆகியவை தெளிவாகப் பிரதிபலிக்கும்.",
        ],
        "story_moral": "பணிவான மனமே அறிவின் சிறந்த கண்ணாடி.",
        "activity": "Write 'Bala • Buddhi • Vidya' on a bookmark and place it inside your favorite school textbook.",
        "parent_note": "Notice how Awadhi Devanagari shares its script with Sanskrit—let kids spot familiar words like 'guru', 'bala', 'buddhi', and 'vidya'!",
    },
    {
        "title_ta": "ஹனுமான் சாலீசா சௌபாயி 1–4: ஜய ஹனுமான்",
        "title_en": "Hanuman Chalisa Chaupai 1–4: Jai Hanuman",
        "original_lang": "hi",
        "original_script": (
            "जय हनुमान ज्ञान गुन सागर ।\n"
            "जय कपीस तिहुँ लोक उजागर ॥ १ ॥\n"
            "राम दूत अतुलित बल धामा ।\n"
            "अंजनि-पुत्र पवनसुत नामा ॥ २ ॥\n"
            "महाबीर बिक्रम बजरंगी ।\n"
            "कुमति निवार सुमति के संगी ॥ ३ ॥\n"
            "कंचन बरन बिराज सुबेसा ।\n"
            "कानन कुंडल कुंचित केसा ॥ ४ ॥"
        ),
        "translit": (
            "Jaya hanumāna jñāna guna sāgara,\n"
            "Jaya kapīsa tihũ loka ujāgara. (1)\n"
            "Rāma dūta atulita bala dhāmā,\n"
            "Añjani-putra pavanasuta nāmā. (2)\n"
            "Mahābīra bikrama bajarangī,\n"
            "Kumati nivāra sumati ke saṅgī. (3)\n"
            "Kañcana barana birāja subesā,\n"
            "Kānana kuṇḍala kuñcita kesā. (4)"
        ),
        "source": "Sri Hanuman Chalisa, Chaupais 1–4 — Goswami Tulsidas (Public Domain, Awadhi)",
        "padavurai": "ज्ञान गुन सागर (அறிவு மற்றும் நற்பண்புகளின் கடல்); तिहुँ लोक उजागर (மூவுலகையும் ஒளிரச் செய்பவர்); राम दूत (ஸ்ரீ ராமரின் தூதர்); अतुलित बल धामा (ஒப்பற்ற வலிமையின் இருப்பிடம்); कुमति निवार (தீய எண்ணங்களை நீக்குபவர்); सुमति के संगी (நல்ல அறிவின் துணைவன்); कंचन बरन (பொன் நிறம்).",
        "meaning_en": "Victory to Hanuman, ocean of wisdom and virtue, illuminating all three worlds! Messenger of Sri Rama, abode of incomparable strength, known as Anjani's son and son of the Wind! Great hero, mighty Vajra-bodied One, remover of harmful thoughts and companion of good wisdom! Radiant in golden hue, wearing fine attire, ear-rings, and softly curling hair.",
        "meaning_ta": "அறிவு மற்றும் நற்பண்புகளின் கடலான ஹனுமானுக்கு வெற்றி! மூவுலகையும் ஒளிரச் செய்யும் வானரத் தலைவனுக்கு வெற்றி! ஸ்ரீ ராமரின் தூதனும், ஒப்பற்ற வலிமையின் இருப்பிடமும், அஞ்சனையின் மகனும், வாயுபுத்திரனும் ஆனவனே! தீய எண்ணங்களை நீக்கி நல்ல புத்திக்குத் துணையாக நிற்கும் மஹாவீரனே! பொன்னிற அழகும் குண்டலங்களும் சுருண்ட கூந்தலும் கொண்டு ஒளிர்கின்றாய்.",
        "meaning_hi": "ज्ञान और गुणों के सागर श्री हनुमान की जय हो! तीनों लोकों को प्रकाशित करने वाले की जय हो! आप श्रीराम के दूत, अतुलनीय बल के धाम, अंजनि-पुत्र और पवनसुत हैं। आप महावीर, बजरंगी, कुबुद्धि दूर करने वाले और सुबुद्धि के साथी हैं। आपका शरीर स्वर्ण समान तेजस्वी है, कानों में कुंडल और बाल घुँघराले हैं।",
        "meaning_te": "జ్ఞాన మరియు సద్గుణాల సముద్రుడైన హనుమంతునికి జయము! ముల్లోకాలను ప్రకాశింపజేసేవాడా, శ్రీరామ దూతా, సాటిలేని బలానికి నిలయమా, అంజనీపుత్రా, పవనసుతా! చెడు ఆలోచనలను తొలగించి సద్బుద్ధికి తోడుగా నిలిచే మహావీరా! బంగారు వర్ణంతో, చెవుల కుండలాలతో, ఉంగరాల జుట్టుతో శోభిల్లే నీకు జయము.",
        "wbw": [
            ("ज्ञान गुन सागर", "ocean of wisdom and virtue"),
            ("राम दूत", "trusted messenger of Sri Rama"),
            ("कुमति निवार", "remover of harmful thoughts"),
            ("सुमति के संगी", "companion of good, clear thinking"),
        ],
        "deity_context": "அறிவுக்கடலும் நல்ல புத்தியின் தோழனுமான ஸ்ரீ ஹனுமானை",
        "theme_en": "strength guided by good wisdom",
        "theme_ta": "நல்லறிவால் வழிநடத்தப்படும் வலிமை",
        "key_takeaway": "Hanuman is celebrated FIRST as an ocean of wisdom and virtue ('jnana guna sagara'), and only then for His strength.",
        "commentary_ta": "'குமதி நிவார் சுமதி கே சங்கீ' — தீய எண்ணங்களைத் தள்ளிவிட்டு நல்ல எண்ணங்களுக்குத் தோழன் ஆகுபவரே ஹனுமான். வலிமையோடு பணிவும் அறிவும் இணையும்போதுதான் அது வீரமாகிறது.",
        "commentary_en": "Look at the order in verse 1: Tulsidas praises Hanuman's wisdom and virtue before His muscles! 'Kumati nivara sumati ke sangi' makes Him a wonderful role model for choosing good thoughts.",
        "recitation_note": "Recite in a lively rhythmic Chaupai pulse (4-4 beats per half-line) with joyful confidence.",
        "story_title": "ஹனுமானின் உண்மையான பலம்",
        "story_source": "Ramayana — Sundara Kanda",
        "story_paragraphs": [
            "இலங்கைக்குச் செல்லக் கடலைக் கடக்க வேண்டியபோது, ஹனுமான் தன் ஆணவத்தால் அல்ல, ஸ்ரீ ராமர் மேல் கொண்ட நம்பிக்கையாலும் தெளிந்த அறிவாலுமே மாபெரும் சாதனை புரிந்தார்.",
            "அவர் எப்போதும் தன்னைப் 'பக்தன் மற்றும் தூதன்' என்றே பணிவாக அறிமுகப்படுத்திக் கொண்டார்.",
        ],
        "story_moral": "அறிவும் பணிவும் கொண்ட வலிமையே உலகிற்கு நன்மை செய்யும்.",
        "activity": "Each time you feel worried or distracted, whisper 'Kumati nivāra, sumati ke saṅgī' and take one calm breath.",
        "parent_note": "Point out how Hanuman Chalisa connects North and South Indian devotion around the same beloved Sri Rama.",
    },
    {
        "title_ta": "ஹனுமான் சாலீசா சௌபாயி 13–16: சஹச பதன",
        "title_en": "Hanuman Chalisa Chaupai 13–16: Sahasa Badana",
        "original_lang": "hi",
        "original_script": (
            "सहस बदन तुम्हरो जस गावैं ।\n"
            "अस कहि श्रीपति कण्ठ लगावैं ॥ १३ ॥\n"
            "सनकादिक ब्रह्मादि मुनीसा ।\n"
            "नारद सारद सहित अहीसा ॥ १४ ॥\n"
            "जम कुबेर दिगपाल जहाँ ते ।\n"
            "कबि कोबिद कहि सके कहाँ ते ॥ १५ ॥\n"
            "तुम उपकार सुग्रीवहिं कीन्हा ।\n"
            "राम मिलाय राज पद दीन्हा ॥ १६ ॥"
        ),
        "translit": (
            "Sahasa badana tumharo jasa gāvaĩ,\n"
            "Asa kahi śrīpati kaṇṭha lagāvaĩ. (13)\n"
            "Sanakādika brahmādi munīsā,\n"
            "Nārada sārada sahita ahīsā. (14)\n"
            "Jama kubera digapāla jahā̃ te,\n"
            "Kabi kobida kahi sake kahā̃ te. (15)\n"
            "Tuma upakāra sugrīvahiṁ kīnhā,\n"
            "Rāma milāya rāja pada dīnhā. (16)"
        ),
        "source": "Sri Hanuman Chalisa, Chaupais 13–16 — Goswami Tulsidas (Public Domain, Awadhi)",
        "padavurai": "सहस बदन (ஆயிரம் முகங்கள் கொண்ட ஆதிசேஷன்); तुम्हरो जस गावैं (உன் புகழைப் பாடுகிறார்); श्रीपति कण्ठ लगावैं (ஸ்ரீ ராமரே உன்னை அன்போடு அணைத்துக் கொண்டார்); सनकादिक (சனகாதி முனிவர்கள்); तुम उपकार सुग्रीवहिं कीन्हा (நீர் சுக்ரீவருக்குப் பெரும் உதவி செய்தீர்); राम मिलाय (ராமருடன் இணைத்து).",
        "meaning_en": "'Even the thousand-headed serpent sings your glory,' said Sri Rama as He warmly embraced Hanuman! Sages like Sanaka, Brahma, Narada, Saraswati, and Shesha; Yama, Kubera, and guardians of the directions; even poets and scholars cannot fully capture your praise. You rendered great help to Sugriva, introducing him to Rama and restoring his kingdom.",
        "meaning_ta": "'ஆயிரம் முகங்கள் கொண்டவனும் உன் புகழைப் பாடுகிறான்' என்று கூறி ஸ்ரீ ராமரே ஹனுமானை அன்போடு அணைத்துக் கொண்டார்! சனகாதி முனிவர்கள், பிரம்மா, நாரதர், சரஸ்வதி, எமன், குபேரன், திக்பாலகர்கள், கவிஞர்கள் யாராலும் உன் பெருமையை முழுமையாகச் சொல்ல முடியாது. சுக்ரீவருக்கு நீ பெரும் உதவி செய்து, அவரை ராமருடன் இணைத்து ராஜ பதவியை மீட்டுத் தந்தாய்.",
        "meaning_hi": "श्रीराम ने कहा कि 'हजार मुख वाले शेषनाग भी तुम्हारा यश गाते हैं' और तुम्हें हृदय से लगा लिया। सनकादि मुनि, ब्रह्मा, नारद, सरस्वती, यम, कुबेर, दिग्पाल तथा कवि-विद्वान सब भी तुम्हारा पूर्ण गुणगान नहीं कर सकते। तुमने सुग्रीव पर बड़ा उपकार किया — उन्हें श्रीराम से मिलाकर राजपद दिलाया।",
        "meaning_te": "'వెయ్యి ముఖాలతో ఆదిశేషుడు కూడా నీ కీర్తిని గానం చేస్తున్నాడు' అని శ్రీరాముడు నిన్ను ప్రేమగా కౌగిలించుకున్నాడు! సనకాది మునులు, బ్రహ్మ, నారదుడు, సరస్వతి, యమ-కుబేర-దిక్పాలకులు మరియు కవులు కూడా నీ మహిమను పూర్తిగా వర్ణించలేరు. నీవు సుగ్రీవునికి గొప్ప ఉపకారం చేసి రామునితో కలిపి రాజ్యపదవిని అందించావు.",
        "wbw": [
            ("कण्ठ लगावैं", "embraces warmly to the heart"),
            ("तुम उपकार कीन्हा", "you did great selfless help"),
            ("राम मिलाय", "by introducing to Sri Rama"),
            ("कबि कोबिद", "poets and learned scholars"),
        ],
        "deity_context": "உண்மையான சேவையால் ஸ்ரீ ராமரின் அணைப்பைப் பெற்ற ஹனுமானை",
        "theme_en": "loyalty, helpfulness, and humility",
        "theme_ta": "விசுவாசம், பிறருக்கு உதவுதல் மற்றும் பணிவு",
        "key_takeaway": "The greatest reward in life is a heartfelt embrace for helping someone else rise ('tuma upakara').",
        "commentary_ta": "இங்கு ஹனுமானின் பெருமைக்கு இரு காரணங்கள் சொல்லப்படுகின்றன: (1) ஸ்ரீ ராமரின் அன்பான அணைப்பு, (2) சுக்ரீவர் போன்ற நண்பருக்கு ஆபத்தில் செய்த தன்னலமற்ற உதவி (உபகாரம்).",
        "commentary_en": "Two memorable moments appear here: Rama's heartfelt embrace and Hanuman's loyalty in introducing Sugriva to Rama. True greatness shines in how we uplift friends in trouble.",
        "recitation_note": "Keep a bright, celebratory voice on Chaupai 13 as if witnessing Rama's warm hug.",
        "story_title": "ஆபத்தில் உதவிய நண்பன்",
        "story_source": "Valmiki Ramayana — Kishkindha Kanda",
        "story_paragraphs": [
            "சுக்ரீவன் பயந்து மலைமீது ஒளிந்து வாழ்ந்தபோது, ஹனுமான் அவனுக்குத் தைரியம் சொல்லித் தோழனாக நின்றதோடு, ஸ்ரீ ராமரோடு இணைத்து வைத்தான்.",
            "இன்று வரை ஹனுமானின் அந்த உதவி, உலகிற்கு சிறந்த நட்பின் எடுத்துக்காட்டாக விளங்குகிறது.",
        ],
        "story_moral": "தன்னலமின்றி நண்பருக்கு உதவும் பண்பு எல்லோராலும் போற்றப்படும்.",
        "activity": "Think of one helpful bridge you can build—introduce two nice classmates or help a sibling with a tricky task.",
        "parent_note": "Notice the rhyme 'gāvaĩ / lagāvaĩ' and 'munīsā / ahīsā'—Awadhi couplets are wonderfully musical to recite aloud.",
    },
    {
        "title_ta": "ஹனுமான் சாலீசா சௌபாயி 25–28: நாசை ரோக & சங்கட",
        "title_en": "Hanuman Chalisa Chaupai 25–28: Sankata Kate (Focus)",
        "original_lang": "hi",
        "original_script": (
            "नासै रोग हरै सब पीरा ।\n"
            "जपत निरंतर हनुमत बीरा ॥ २५ ॥\n"
            "संकट तें हनुमान छुड़ावै ।\n"
            "मन क्रम बचन ध्यान जो लावै ॥ २६ ॥\n"
            "सब पर राम तपस्वी राजा ।\n"
            "तिन के काज सकल तुम साजा ॥ २७ ॥\n"
            "और मनोरथ जो कोई लावै ।\n"
            "सोइ अमित जीवन फल पावै ॥ २८ ॥"
        ),
        "translit": (
            "Nāsai roga harai saba pīrā,\n"
            "Japata nirantara hanumata bīrā. (25)\n"
            "Saṅkaṭa teṁ hanumāna chuḍāvai,\n"
            "Mana krama bacana dhyāna jo lāvai. (26)\n"
            "Saba para rāma tapasvī rājā,\n"
            "Tina ke kāja sakala tuma sājā. (27)\n"
            "Aura manoratha jo koī lāvai,\n"
            "Soi amita jīvana phala pāvai. (28)"
        ),
        "source": "Sri Hanuman Chalisa, Chaupais 25–28 (paired with v36 'संकट कटै मिटै सब पीरा' refrain) — Goswami Tulsidas (Public Domain)",
        "padavurai": "नासै रोग (நோய்களும் சோர்வுகளும் விலகும்); हरै सब पीरा (எல்லாத் துன்பங்களும் நீங்கும்); जपत निरंतर (தொடர்ந்து நினைக்கும்போது); संकट तें हनुमान छुड़ावै (ஆபத்திலிருந்து ஹனுமான் காப்பார்); मन क्रम बचन (மனதாலும் செயலாலும் சொல்லாலும்); सब पर राम तपस्वी राजा (எல்லோருக்கும் மேலான தவசி மன்னர் ஸ்ரீ ராமர்).",
        "meaning_en": "Illness and sorrow fade away when one constantly remembers the heroic Hanuman! Hanuman rescues from every crisis those who meditate upon Him in thought, word, and deed ('mana krama bacana'). Above all reigns Sri Rama, the austere righteous King—whose every noble task you accomplish. Whoever brings a pure wish receives boundless fruits in life.",
        "meaning_ta": "வீர ஹனுமானைத் தொடர்ந்து நினைக்கும்போது நோயும் எல்லாத் துயரங்களும் விலகும்! மனம், செயல், சொல் ஆகிய மூன்றாலும் அவரைத் தியானிப்போரை அனைத்து நெருக்கடிகளிலிருந்தும் ஹனுமான் விடுவிப்பார்! எல்லோருக்கும் மேலான தவசி மன்னரான ஸ்ரீ ராமரின் பணிகள் அனைத்தையும் நீ நிறைவேற்றினாய்; தூய விருப்பத்தோடு வருவோருக்கு அளவற்ற நற்பலன்கள் கிடைக்கின்றன.",
        "meaning_hi": "वीर हनुमान का निरंतर स्मरण करने से रोग और सब पीड़ा नष्ट हो जाती है। जो मन, कर्म और वचन से उनका ध्यान करता है, उसे हनुमान संकट से छुड़ाते हैं। सब पर तपस्वी राजा श्रीराम विराजते हैं, जिनके सभी कार्य तुमने पूर्ण किए। जो भी शुभ मनोरथ लेकर आता है, वह अमित जीवन-फल पाता है।",
        "meaning_te": "వీర హనుమంతుని నిరంతరం స్మరించినపుడు రోగాలు, సమస్త బాధలు తొలగిపోతాయి. మనస్సు, కర్మ, వాక్కులతో ధ్యానించేవారిని హనుమంతుడు కష్టాల నుండి రక్షిస్తాడు. అందరికీ అధిపతి అయిన తపస్వి రాజు శ్రీరాముని పనులన్నింటినీ నీవు నెరవేర్చావు. శుభమైన కోరికతో వచ్చేవారు అమితమైన జీవిత ఫలాన్ని పొందుతారు.",
        "wbw": [
            ("जपत निरंतर", "remembering constantly"),
            ("संकट तें छुड़ावै", "frees from troubles/crises"),
            ("मन क्रम बचन", "in thought, deed, and word"),
            ("तपस्वी राजा", "noble, self-disciplined King (Rama)"),
        ],
        "deity_context": "மனம், சொல், செயலால் நினைப்போரைத் துன்பத்திலிருந்து காக்கும் ஹனுமானை",
        "theme_en": "alignment of thought, word, and action",
        "theme_ta": "மனம், சொல், செயல் ஆகிய மூன்றின் ஒருமைப்பாடு",
        "key_takeaway": "Peace and courage grow when our thoughts, words, and deeds ('mana-krama-bacana') all point in the same honest direction.",
        "commentary_ta": "'மன க்ரம பசன' — எண்ணம், செயல், பேச்சு ஆகிய மூன்றும் ஒன்றாக இருக்கும்போது அச்சம் மறைந்து மனதில் வலிமையான நம்பிக்கை பிறக்கிறது. (சாலீசாவின் 36-ஆம் சௌபாயியான 'சங்கட கடை மிடை சப பீரா' என்பதும் இதே நம்பிக்கையை வலியுறுத்துகிறது.)",
        "commentary_en": "Chaupai 26 captures the secret of integrity: 'mana krama bacana'—think honestly, act kindly, speak truthfully. That alignment naturally steadies us during tough days.",
        "recitation_note": "Recite Chaupais 25–26 with reassuring steadiness, placing gentle emphasis on 'mana krama bacana'.",
        "story_title": "மூன்று நண்பர்கள்: மனம், சொல், செயல்",
        "story_source": "Universal Dharma Lesson",
        "story_paragraphs": [
            "நாம் ஒன்றை நினைத்து, வேறு ஒன்றைப் பேசி, இன்னொன்றைச் செய்தால் மனதில் குழப்பமே இருக்கும்.",
            "அதுவே மனம், சொல், செயல் மூன்றும் நேர்மையாக ஒரே திசையில் இருந்தால், அதுவே பெரிய துன்பத்திலிருந்தும் நம்மைக் காக்கும் கவசமாக மாறுகிறது.",
        ],
        "story_moral": "எண்ணம், சொல், செயல் ஆகிய மூன்றிலும் நேர்மையைக் காப்போம்.",
        "activity": "Check one promise you made this week: did your thought, words, and actions all match it?",
        "parent_note": "This verse is very comforting to children feeling nervous before tests, doctor visits, or performances.",
    },
    {
        "title_ta": "ஹனுமான் சாலீசா சௌபாயி 37–40: ஜோ சத பார",
        "title_en": "Hanuman Chalisa Chaupai 37–40: Jo Sata Bara",
        "original_lang": "hi",
        "original_script": (
            "जै जै जै हनुमान गोसाईं ।\n"
            "कृपा करहु गुरुदेव की नाईं ॥ ३७ ॥\n"
            "जो सत बार पाठ कर कोई ।\n"
            "छूटहि बंदि महा सुख होई ॥ ३८ ॥\n"
            "जो यह पढ़ै हनुमान चालीसा ।\n"
            "होय सिद्धि साखी गौरीसा ॥ ३९ ॥\n"
            "तुलसीदास सदा हरि चेरा ।\n"
            "कीजै नाथ हृदय महँ डेरा ॥ ४० ॥"
        ),
        "translit": (
            "Jai jai jai hanumāna gosāīṁ,\n"
            "Kṛpā karahu gurudeva kī nāīṁ. (37)\n"
            "Jo sata bāra pāṭha kara koī,\n"
            "Chūṭahi bandi mahā sukha hoī. (38)\n"
            "Jo yaha paḍhai hanumāna cālīsā,\n"
            "Hoya siddhi sākhī gaurīsā. (39)\n"
            "Tulasīdāsa sadā hari cerā,\n"
            "Kījai nātha hṛdaya mahã ḍerā. (40)"
        ),
        "source": "Sri Hanuman Chalisa, Closing Chaupais 37–40 — Goswami Tulsidas (Public Domain, Awadhi)",
        "padavurai": "कृपा करहु गुरुदेव की नाईं (குருதேவரைப் போல் அருள்புரிவீராக); सत बार पाठ (நூறு முறை அன்போடு ஓதுதல்); छूटहि बंदि (கட்டுகள்/கவலைகளிலிருந்து விடுதலை); साखी गौरीसा (சிவபெருமானே சாட்சி); सदा हरि चेरा (எப்போதும் இறைவனின் அடியான்); हृदय महँ डेरा (என் இதயத்தில் வாசம் செய்வீராக).",
        "meaning_en": "Victory, victory, victory to Lord Hanuman! Show Your grace just like a compassionate Guru! Whoever recites this a hundred times is freed from inner bonds and finds great joy. Whoever reads this Hanuman Chalisa attains fulfillment, with Lord Shiva (Gaurisa) as witness! Tulsidas is ever a humble servant of Sri Hari—O Lord, make Your dwelling within my heart!",
        "meaning_ta": "ஹனுமான் பெருமானுக்கு வெற்றி, வெற்றி, வெற்றி! ஒரு கருணையான குருதேவரைப் போல எங்களுக்கு அருள்புரிவாயாக! இதை அன்போடு நூறு முறை ஓதுபவர்கள் துயரக் கட்டுகளிலிருந்து விடுபட்டுப் பெரும் மகிழ்ச்சியை அடைவர். இதை ஓதுபவர்களுக்குச் சிவபெருமானே சாட்சியாக நல்வெற்றி கிட்டும்! எப்போதும் இறைவனின் அடியானாகிய துளசிதாசன் வேண்டுவது ஒன்றே: 'நாதா, என் இதயத்திலேயே எப்போதும் தங்கியிருங்கள்!'",
        "meaning_hi": "हे गोसाईं हनुमान, आपकी बारंबार जय हो! गुरुदेव की भाँति हम पर कृपा कीजिए। जो इसका सौ बार पाठ करता है, वह बंधनों से मुक्त होकर महासुख पाता है। जो इस हनुमान चालीसा को पढ़ता है, उसे गौरीपति शिवजी की साक्षी में सिद्धि मिलती है। तुलसीदास सदैव हरि के दास हैं — हे नाथ, मेरे हृदय में सदा निवास कीजिए।",
        "meaning_te": "హనుమాన్ గోసాయికి జయము, జయము! గురుదేవుని వలె మాపై దయ చూపండి. దీనిని వందసార్లు పఠించేవారు బంధాల నుండి విముక్తులై మహాసుఖాన్ని పొందుతారు. ఈ హనుమాన్ చాలీసాను చదివేవారికి శివుని సాక్షిగా సిద్ధి లభిస్తుంది. తులసీదాసు ఎల్లప్పుడూ హరి దాసుడే — ఓ నాథా, నా హృదయంలో నిత్యం నివసించండి!",
        "wbw": [
            ("गुरुदेव की नाईं", "like a compassionate Guru / teacher"),
            ("सौ/सत बार पाठ", "reciting a hundred times with devotion"),
            ("साखी गौरीसा", "with Lord Shiva as witness"),
            ("हृदय महँ डेरा", "make Your home inside my heart"),
        ],
        "deity_context": "இதயத்திற்குள்ளேயே குருவாகக் குடியிருக்கும் ஹனுமானைப் போற்றும்",
        "theme_en": "inviting goodness to dwell within the heart",
        "theme_ta": "இதயத்தில் இறைஅருள் எப்போதும் குடியிருக்க வேண்டுதல்",
        "key_takeaway": "The closing wish of the Hanuman Chalisa is simple and beautiful: 'Lord, make Your home inside my heart.'",
        "commentary_ta": "துளசிதாசர் செல்வமோ புகழோ கேட்காமல், 'கீஜை நாத ஹ்ருதய மஹம் டேரா' (என் இதயத்தையே உம் இல்லமாகக் கொள்ளுங்கள்) என்று கேட்பது பக்தியின் சிகரம்.",
        "commentary_en": "After 39 energetic verses of courage and devotion, Tulsidas asks for just one quiet blessing: make Your home inside my heart ('hṛdaya mahã ḍerā').",
        "recitation_note": "Let the closing line slow down gracefully, bowing silently at the end of 'hṛdaya mahã ḍerā'.",
        "story_title": "துளசிதாசரின் எளிய வேண்டுதல்",
        "story_source": "Awadhi Bhakti Tradition",
        "story_paragraphs": [
            "எந்தத் தடையிலும் அஞ்சாத துளசிதாசர், தன் கடைசி வரியில் குருவின் அருளையும், இதயத்தில் இறைவன் தங்கும் அமைதியையும் மட்டுமே கேட்டார்.",
            "இதயத்தில் நல்ல பண்புகள் குடியிருந்தால், எங்கும் எந்நேரமும் நாம் பாதுகாப்பாகவே இருப்போம்.",
        ],
        "story_moral": "வெளிப்புற வெற்றியை விட, தூய இதயத்தில் அமைதி குடியிருப்பதே பெரிய செல்வம்.",
        "activity": "Place your hand gently over your heart after chanting v40 and whisper: 'Be at home in my heart.'",
        "parent_note": "Encourage kids who enjoy reciting to memorize the opening Dohas and these closing 4 Chaupais first.",
    },
    {
        "title_ta": "சுப்ரமணிய புஜங்கம் (1): சதா பாலரூபாபி",
        "title_en": "Subrahmanya Bhujangam v1: Sada Balarupapi",
        "original_lang": "sa",
        "original_script": (
            "सदा बालरूपापि विघ्नाद्रिहन्त्री\n"
            "महादन्तिवक्त्रापि पञ्चास्यमान्या ।\n"
            "विधीन्द्रादिमृग्या गणेशाभिधा मे\n"
            "विधत्तां श्रियं कापि कल्याणमूर्तिः ॥ १ ॥"
        ),
        "translit": (
            "Sadā bāla-rūpāpi vighnādri-hantrī\n"
            "Mahā-danti-vaktrāpi pañcāsya-mānyā;\n"
            "Vidhīndrādi-mṛgyā gaṇeśābhidhā me\n"
            "Vidhattāṁ śriyaṁ kāpi kalyāṇa-mūrtiḥ. (1)"
        ),
        "source": "Sri Subrahmanya Bhujangam, Verse 1 — Adi Shankaracharya (Public Domain)",
        "padavurai": "सदा बालरूपापि (எப்போதும் இளமையான குழந்தை வடிவமாக இருந்தாலும்); विघ्नाद्रिहन्त्री (தடைகளெனும் மலைகளைத் தகர்ப்பவர்); महादन्तिवक्त्रापि (பெரிய யானை முகத்தவரானாலும்); पञ्चास्यमान्या (ஐந்து முகம் கொண்ட சிவனாலும் மதிக்கப்படுபவர்); गणेशाभिधा (கணேசன் என்ற பெயருடையவர்); कल्याणमूर्तिः (மங்கள வடிவானவர்); श्रियं विधत्ताम् (நலன்களை அருளுவாராக).",
        "meaning_en": "Though ever in childlike form, He shatters mountains of obstacles; though elephant-faced, He is honored even by five-faced Shiva; sought by Brahma and Indra—may that auspicious Lord known as Ganesha bestow enduring grace and prosperity upon me!",
        "meaning_ta": "எப்போதும் குழந்தை வடிவில் இருந்தாலும் தடைகளெனும் மலைகளைத் தகர்ப்பவரும், யானை முகம் கொண்டவரானாலும் சிவபெருமானால் போற்றப்படுபவரும், பிரம்மன்–இந்திரனால் வணங்கப்படுபவருமான மங்கள வடிவ கணேசர் (முருகப்பெருமானை வணங்கும் முன்) எனக்கு எல்லா நலன்களையும் அருளுவாராக!",
        "meaning_hi": "सदैव बालरूप होने पर भी जो विघ्नों के पर्वत को ध्वस्त करते हैं, गजमुख होने पर भी पंचमुख शिव द्वारा सम्मानित हैं, ब्रह्मा व इंद्र द्वारा पूजित हैं — वे कल्याणमूर्ति श्री गणेश मुझे शुभ समृद्धि प्रदान करें।",
        "meaning_te": "ఎల్లప్పుడూ బాలరూపంలో ఉన్నప్పటికీ విఘ్నాల పర్వతాలను ఛేదించేవాడు, గజముఖుడైనా పంచముఖ శివునిచే గౌరవింపబడేవాడు, బ్రహ్మేంద్రాదులచే పూజింపబడేవాడు అయిన కళ్యాణమూర్తి శ్రీ గణేశుడు నాకు శుభాలను ప్రసాదించుగాక!",
        "wbw": [
            ("सदा बालरूपापि", "though ever childlike in form"),
            ("विघ्नाद्रिहन्त्री", "shatterer of mountains of obstacles"),
            ("पञ्चास्यमान्या", "honored by five-faced Shiva"),
            ("कल्याणमूर्तिः", "embodiment of auspiciousness"),
        ],
        "deity_context": "முருகப்பெருமானைப் போற்றும் முன் மூத்த சகோதரர் விநாயகரை வணங்கும்",
        "theme_en": "respecting elders and siblings before new journeys",
        "theme_ta": "புதிய தொடக்கத்தில் மூத்தவர்களை மதித்தல்",
        "key_takeaway": "Even when singing a hymn to Murugan, Shankaracharya honors elder brother Ganesha first—showing humility and family love.",
        "commentary_ta": "திருச்செந்தூர் கடற்கரையில் ஆதி சங்கரர் அருளிய சுப்ரமணிய புஜங்கம், முதல் சுலோகத்திலேயே அண்ணன் கணேசரை அன்போடு வணங்கித் தொடங்குகிறது. இது குடும்ப ஒற்றுமைக்கும் மூத்தோர் மரியாதைக்கும் சிறந்த பாடம்.",
        "commentary_en": "Composed on the shores of Tiruchendur, Adi Shankaracharya's hymn to Lord Subrahmanya opens by warmly bowing to His elder brother Ganesha—a lovely lesson in sibling respect and starting every project with humility.",
        "recitation_note": "Recite in the brisk, oceanic wave rhythm of Bhujangaprayata meter, evoking the waves at Tiruchendur.",
        "story_title": "திருச்செந்தூர் கடற்கரையில் தோன்றிய பாடல்",
        "story_source": "Life of Adi Shankaracharya — Tiruchendur",
        "story_paragraphs": [
            "தென்னிந்தியாவின் புனிதத் தலமான திருச்செந்தூர் கடற்கரையில் ஆதி சங்கரர் நின்றபோது, அலைகளின் ஓசையைப் போலவே இனிய தாளத்துடன் சுப்ரமணிய புஜங்கம் அவரது நாவிலிருந்து பொழிந்தது.",
            "அவர் தன் இளைய தம்பி முருகனைப் பாடுவதற்கு முன்பு, மூத்த அண்ணன் விநாயகரை முதல் சுலோகத்திலேயே மரியாதையோடு போற்றினார்.",
        ],
        "story_moral": "எந்தப் பெரிய செயலையும் மூத்தவர்களையும் அன்பானவர்களையும் மதித்துத் தொடங்குவோம்.",
        "activity": "Say a kind word or thank you to an elder sibling, parent, or teacher before starting your next creative project.",
        "parent_note": "Connect Tiruchendur in Tamil Nadu with this gorgeous Sanskrit poem—one shared heritage!",
    },
    {
        "title_ta": "சுப்ரமணிய புஜங்கம்: மயூராதிரூடம் (ஞான முருகன்)",
        "title_en": "Subrahmanya Bhujangam: Mayuradhirudham",
        "original_lang": "sa",
        "original_script": (
            "मयूराधिरूढं महावाक्यगूढं\n"
            "मनोहारिदेहं महच्चित्तगेहम् ।\n"
            "महीदेवदेवं महावेदभावं\n"
            "महादेवबालं भजे लोकपालम् ॥ ११ ॥"
        ),
        "translit": (
            "Mayūrādhirūḍhaṁ mahāvākya-gūḍhaṁ\n"
            "Manohāri-dehaṁ mahac-citta-geham;\n"
            "Mahīdeva-devaṁ mahā-veda-bhāvaṁ\n"
            "Mahādeva-bālaṁ bhaje loka-pālam. (11)"
        ),
        "source": "Sri Subrahmanya Bhujangam, Verse 11 (canonical; famous Mayura verse) — Adi Shankaracharya (Public Domain)",
        "padavurai": "मयूराधिरूढम् (மயில் மீது எழுந்தருளியவர்); महावाक्यगूढम् (வேதத்தின் உயர்ந்த மஹாவாக்கியங்களில் மறைந்திருக்கும் ஞானம்); मनोहारिदेहम् (மனதைக் கவரும் அழகிய வடிவம்); महच्चित्तगेहम् (பெரியோர்களின் இதயத்தில் வாழ்பவர்); महादेवबालम् (சிவபெருமானின் இளைய புதல்வர்); लोकपालम् (உலகைக் காப்பவர்); भजे (வணங்குகிறேன்).",
        "meaning_en": "I worship Lord Subrahmanya, mounted upon the graceful peacock, hidden within the supreme Upanishadic Mahavakyas, enchanting in form, dwelling within noble hearts, the Lord of scholars, essence of the great Vedas, the young Son of Shiva, and protector of the world!",
        "meaning_ta": "மயில் மீது எழுந்தருளியவரும், வேதங்களின் உயரிய மஹாவாக்கியங்களில் மறைந்திருக்கும் ஞானப் பொருளும், மனதைக் கவரும் திருவுருவம் கொண்டவரும், பெரியோர்களின் தூய இதயத்தில் உறைபவரும், சிவபெருமானின் இளைய புதல்வரும், உலகைக் காப்பவருமான முருகப்பெருமானை நான் போற்றி வணங்குகிறேன்!",
        "meaning_hi": "मयूर पर आरूढ़, महावाक्यों के गूढ़ तत्व, मनोहारी रूप वाले, श्रेष्ठ हृदयों में निवास करने वाले, महान वेदों के सार, भगवान शिव के बालक और लोकपाल श्री सुब्रह्मण्य (कार्तिकेय) का मैं भजन करता हूँ।",
        "meaning_te": "నెమలిని అధిరోహించినవాడు, మహావాక్యాల గూఢార్థమైనవాడు, మనోహర రూపం కలవాడు, మహాత్ముల హృదయాలలో నివసించేవాడు, మహావేదాల సారమైనవాడు, శివుని కుమారుడు మరియు లోకపాలకుడు అయిన శ్రీ సుబ్రహ్మణ్యుని నేను భజిస్తున్నాను.",
        "wbw": [
            ("मयूराधिरूढम्", "riding upon the peacock"),
            ("महावाक्यगूढम्", "essence hidden in great Vedantic truths"),
            ("मनोहारिदेहम्", "captivating, radiant form"),
            ("महादेवबालम्", "beloved child of Lord Shiva"),
        ],
        "deity_context": "மயில் வாகனமும் ஞான வேலும் கொண்ட முருகப்பெருமானை",
        "theme_en": "youthful curiosity and deep wisdom",
        "theme_ta": "இளமையான ஆர்வமும் ஆழமான ஞானமும்",
        "key_takeaway": "Murugan represents joyful youth paired with sharp, fearless wisdom.",
        "commentary_ta": "'மயூராதிரூடம் மஹாவாக்ய கூடம்' — மயில் ஆணவத்தை அடக்கும் குறியீடு; வேல் கூர்மையான அறிவின் குறியீடு. துள்ளலான சந்தமும் ஆழமான வேதாந்தமும் இப்பாடலில் இணைகின்றன.",
        "commentary_en": "Every line starts with 'M' (Mayura, Mahavakya, Manohari, Mahac-citta, Mahideva, Mahaveda, Mahadeva)—a joyful sound tapestry! Note that this iconic verse is canonical v11 of the 33-verse Subrahmanya Bhujangam (canonical v2 is 'Na jānāmi śabdam').",
        "recitation_note": "Feel the buoyant rhythm of the seven 'M' words rolling like soft temple drums.",
        "story_title": "மயிலும் ஞான வேலும்",
        "story_source": "Skanda / Tamil Murugan Heritage",
        "story_paragraphs": [
            "தகப்பன் சிவபெருமானுக்கே பிரணவ மந்திரத்தின் பொருளைப் பணிவோடு உணர்த்திய சுவாமிநாதன், இளமையும் அறிவும் ஒன்றே எனக் காட்டினார்.",
            "கூர்மையான அறிவு (வேல்) மற்றும் அழகான அடக்கம் (மயில்) இரண்டும் நமது கல்வியின் சிறந்த துணையாக இருக்கட்டும்.",
        ],
        "story_moral": "இளம் வயதிலேயே ஆர்வத்தோடு நல்ல அறிவைத் தேடிப் பெறுவோம்.",
        "activity": "Spot all 7 Sanskrit words starting with 'ma' in this verse and say them smoothly in one breath!",
        "parent_note": "Kids love the alliteration challenge—it builds joyful Sanskrit fluency effortlessly.",
    },
]


CHAPTER_DATA["6"] = [
    {
        "title_ta": "கோளறு திருப்பதிகம் (1): வேயுறு தோளிபங்கன்",
        "title_en": "Kolaru Thiruppathigam v1: Veyuru Tholi Pangan",
        "original_lang": "ta",
        "original_script": (
            "வேயுறு தோளிபங்கன் விடமுண்ட கண்டன்\n"
            "மிகநல்ல வீணை தடவி\n"
            "மாசறு திங்கள்கங்கை முடிமேல் அணிந்தென்\n"
            "உளமே புகுந்த அதனால்\n"
            "ஞாயிறு திங்கள்செவ்வாய் புதன்வியாழம் வெள்ளி\n"
            "சனிபாம்பி ரண்டுமுடனே\n"
            "ஆசறு நல்லநல்ல அவைநல்ல நல்ல\n"
            "அடியா ரவர்க்கு மிகவே."
        ),
        "translit": (
            "Vēyuṟu tōḷipaṅgan viḍamuṇḍa kaṇḍan\n"
            "Miganalla vīṇai taḍavi\n"
            "Māsaṟu tiṅgaḷ-gaṅgai muḍimēl aṇinden\n"
            "Uḷamē pugunda adanāl\n"
            "Ñāyiṟu tiṅgaḷ-sevvāy budan-viyāzham veḷḷi\n"
            "Sani-pāmbi raṇḍumuḍanē\n"
            "Āsaṟu nalla-nalla avai-nalla nalla\n"
            "Aḍiyā ravarkku migavē."
        ),
        "source": "Thevaram (Thirumurai 2.85.1) — Thirugnanasambandar (Public Domain)",
        "padavurai": "வேயுறு தோளிபங்கன் (மூங்கில் போன்ற தோளுடைய உமையம்மையின் பாகத்தவர்); விடமுண்ட கண்டன் (நஞ்சுண்ட நீலகண்டன்); மாசறு திங்கள் (குற்றமற்ற பிறைச்சந்திரன்); உளமே புகுந்த அதனால் (என் உள்ளத்திலேயே குடியேறியதால்); ஞாயிறு... பாம்பிரண்டு (ஒன்பது கோள்களும்); ஆசறு நல்லநல்ல (குற்றமற்று மிகவும் நன்மையானவையே); அடியாரவர்க்கு (இறைவனின் அடியார்களுக்கு).",
        "meaning_en": "Because the Lord—who shares His form with Uma, holds the poison in His throat to save the world, plays the sweet veena, and wears the spotless crescent moon and Ganga upon His crown—has entered right into my heart, the Sun, Moon, Mars, Mercury, Jupiter, Venus, Saturn, Rahu, and Ketu are ALL exceedingly good and auspicious for His devotees!",
        "meaning_ta": "மூங்கில் போன்ற தோளுடைய உமையம்மையை இடப்பாகத்தில் கொண்டவரும், உலகைக் காக்க நஞ்சுண்ட கண்டத்தவரும், இனிய வீணை வாசிப்பவரும், மாசற்ற பிறைச்சந்திரனையும் கங்கையையும் முடியில் அணிந்தவருமான சிவபெருமான் என் உள்ளத்திலேயே குடியேறிவிட்டதால், ஞாயிறு முதல் சனி, ராகு, கேது வரையிலான ஒன்பது கோள்களும் அவருடைய அடியார்களுக்கு மிகவும் நல்லனவே ஆகும்!",
        "meaning_hi": "क्योंकि माता उमा को अर्धांग में धारण करने वाले, जगत-रक्षा हेतु विषपान करने वाले, वीणा बजाने वाले तथा निष्कलंक चंद्रमा व गंगा को जटाओं में धारण करने वाले भगवान शिव मेरे हृदय में बस गए हैं, इसलिए सूर्य से लेकर शनि, राहु व केतु तक सभी नवग्रह उनके भक्तों के लिए अत्यंत शुभ और मंगलमय हैं!",
        "meaning_te": "ఉమాదేవిని అర్ధభాగంలో ధరించినవాడు, లోకరక్షణ కోసం విషాన్ని కంఠంలో నిలిపినవాడు, వీణను మీటేవాడు, చంద్రుని మరియు గంగను శిరస్సుపై దాల్చిన శివుడు నా హృదయంలో ప్రవేశించినందున, సూర్యుని నుండి శని, రాహు-కేతువుల వరకు నవగ్రహాలన్నీ ఆయన భక్తులకు అత్యంత శుభప్రదమే!",
        "wbw": [
            ("மாசறு திங்கள்", "spotless crescent moon"),
            ("உளமே புகுந்த அதனால்", "because He entered my heart"),
            ("ஞாயிறு திங்கள்... சனி", "Sun, Moon, ... Saturn (Navagrahas)"),
            ("ஆசறு நல்லநல்ல", "flawlessly good, very good"),
        ],
        "deity_context": "அச்சத்தைப் போக்கி எல்லா நாட்களையும் நல்ல நாட்களாக மாற்றும் சிவபெருமானை",
        "theme_en": "fearlessness and turning every day auspicious",
        "theme_ta": "அச்சமின்மையும் எல்லா நாட்களையும் நன்னாளாக மாற்றும் நம்பிக்கையும்",
        "key_takeaway": "When God dwells in your heart, you need not fear bad luck—every day becomes 'nalla nalla' (truly good)!",
        "commentary_ta": "திருஞானசம்பந்தர் மதுரைக்குச் செல்லப் புறப்பட்டபோது 'இன்று கோள்நிலை சரியில்லை' என்று அப்பர் தயங்கிய வேளையில், அச்சத்தை நீக்கித் துணிவு தருவதற்காக அருளிய ஒப்பற்ற பதிகம் இது. வெளிநாட்டுக் குடும்பங்கள் பயணம், தேர்வு, புதிய வேலை தொடங்கும் முன் ஓதும் நம்பிக்கைப் பாடல்!",
        "commentary_en": "When the elders worried about unfavorable planetary signs before a journey to Madurai, young Thirugnanasambandar sang this fearless anthem: with divine grace inside your heart, every single day is auspicious ('nalla nalla').",
        "recitation_note": "Feel the joyful confidence rising on 'āsaṟu nalla-nalla avai-nalla nalla'. Name all nine planets clearly.",
        "story_title": "பாலகன் சம்பந்தரின் அச்சமற்ற பயணம்",
        "story_source": "Periya Puranam — Thirugnanasambandar",
        "story_paragraphs": [
            "மதுரைக்குப் புறப்படும் முன் அடியார்கள் 'இன்று கிரக நிலை சரியில்லை' எனக் கவலைப்பட்டனர். அப்போது இளவயது திருஞானசம்பந்தர் புன்னகைத்து 'வேயுறு தோளிபங்கன்' எனத் தொடங்கும் கோளறு திருப்பதிகத்தைப் பாடினார்.",
            "இறைவன் உள்ளத்தில் இருக்கும்போது எந்த நாளும் தீய நாள் இல்லை; அன்பும் நம்பிக்கையுமே நமக்குக் காப்பு என அனைவரும் உணர்ந்து தைரியமாகப் புறப்பட்டனர்.",
        ],
        "story_moral": "தூய நம்பிக்கையுடன் தொடங்கும் எந்த நாளும் நல்ல நாளே.",
        "activity": "List the 7 days of the week in Tamil (ஞாயிறு முதல் சனி வரை) alongside their planets using verse 1!",
        "parent_note": "Chant before flights, new school years, or big interviews—this is the beloved NRI travel-blessing hymn.",
    },
    {
        "title_ta": "கோளறு திருப்பதிகம் (2): என்பொடு கொம்பொடாமை",
        "title_en": "Kolaru Thiruppathigam v2: Enbodu Kombodaamai (Canonical v2)",
        "original_lang": "ta",
        "original_script": (
            "என்பொடு கொம்பொடாமை யிவைமார்பி லங்க\n"
            "எருதேறி யேழை யுடனே\n"
            "பொன்பொதி மத்தமாலை புனல்சூடி வந்தென்\n"
            "உளமே புகுந்த அதனால்\n"
            "ஒன்பதொ டொன்றொடேழு பதினெட்டொ டாறும்\n"
            "உடனாய நாள்க ளவைதாம்\n"
            "அன்பொடு நல்லநல்ல அவைநல்ல நல்ல\n"
            "அடியா ரவர்க்கு மிகவே."
        ),
        "translit": (
            "Enboḍu komboḍāmai yivai-mārbi laṅga\n"
            "Erudēṟi yēzhai yuḍanē\n"
            "Ponpodi mattamālai punalsūḍi vanden\n"
            "Uḷamē pugunda adanāl\n"
            "Onbado ḍonṟoḍēzhu padineṭṭo ḍāṟum\n"
            "Uḍanāya nāḷga ḷavaidām\n"
            "Anboḍu nalla-nalla avai-nalla nalla\n"
            "Aḍiyā ravarkku migavē."
        ),
        "source": "Thevaram (Thirumurai 2.85.2) — Thirugnanasambandar (Public Domain)",
        "padavurai": "எருதேறி (நந்தி வாகனத்தில் ஏறி); ஏழையுடனே (உமையம்மையுடன்); மத்தமாலை (ஊமத்தை மலர் மாலை); புனல்சூடி (கங்கையைச் சூடி); உளமே புகுந்த அதனால் (என் உள்ளத்தில் குடியேறியதால்); ஒன்பதொடு ஒன்றொடு ஏழு... (27 நட்சத்திரங்களும்); அன்பொடு நல்லநல்ல (அன்போடு மிகவும் நன்மையானவையே).",
        "meaning_en": "Because Lord Shiva—riding His sacred bull with Uma, adorned simply with wild blossoms and the river Ganga—has lovingly entered my heart, all the auspicious stars and days (referred to through the numbers 9, 1, 7, 18, and 6) are filled with love and exceedingly good for His devotees!",
        "meaning_ta": "நந்தி வாகனத்தில் உமையம்மையோடு எழுந்தருளி, ஊமத்தை மலரும் கங்கையும் சூடி சிவபெருமான் என் உள்ளத்திலேயே குடியேறிவிட்டதால், அத்தனை நட்சத்திரங்களும் நாட்களும் (அன்பொடு) அவருடைய அடியார்களுக்கு மிகவும் நல்லனவே ஆகும்!",
        "meaning_hi": "क्योंकि नंदी पर सवार होकर, माता उमा सहित, साधारण वन-पुष्पों और गंगा को धारण कर भगवान शिव मेरे हृदय में बस गए हैं, इसलिए सभी नक्षत्र और दिन उनके भक्तों के लिए प्रेमपूर्वक अत्यंत शुभ हैं!",
        "meaning_te": "నంది వాహనంపై ఉమాదేవితో కలిసి, గంగను శిరస్సుపై దాల్చి శివుడు నా హృదయంలో ప్రవేశించినందున, సమస్త నక్షత్రాలు మరియు దినాలన్నీ ఆయన భక్తులకు ప్రేమతో అత్యంత శుభప్రదమే!",
        "wbw": [
            ("எருதேறி", "riding upon the sacred bull (Nandi)"),
            ("புனல்சூடி", "wearing the sacred river (Ganga)"),
            ("உளமே புகுந்த அதனால்", "because He entered my heart"),
            ("அன்பொடு நல்லநல்ல", "with love, truly good and auspicious"),
        ],
        "deity_context": "எளிய மலரையும் நதியையும் சூடி உள்ளத்தில் வாழும் சிவபெருமானை",
        "theme_en": "turning worry about stars and days into loving confidence",
        "theme_ta": "நாள்–நட்சத்திர பயத்தை நீக்கி அன்பான நம்பிக்கையை வளர்த்தல்",
        "key_takeaway": "With love in your heart ('anbodu'), every star and every calendar day brings goodness.",
        "commentary_ta": "முதல் பாடலில் 9 கோள்களைச் சொன்ன சம்பந்தர், இரண்டாம் பாடலில் 27 நட்சத்திரங்களை எண்களின் நயத்தோடு ('ஒன்பதொடு ஒன்றொடு ஏழு...') குறிப்பிட்டு 'அன்பொடு நல்லநல்ல' எனப் பாடுகிறார். எளிய தமிழுக்குள் ஆழமான நம்பிக்கை!",
        "commentary_en": "After reassuring devotees about the 9 planets in v1, Sambandar now lovingly blesses all 27 nakshatras (stars) and calendar days—closing with the sweet refrain 'anboḍu nalla nalla' (good with love!).",
        "recitation_note": "Keep a cheerful, rhythmic swing on the playful number words 'Onbado ḍonṟoḍēzhu padineṭṭo ḍāṟum'.",
        "story_title": "எந்த நாளும் நன்னாள்",
        "story_source": "Tamil Saiva Tradition",
        "story_paragraphs": [
            "மனிதர்கள் சில சமயம் 'இன்று நல்ல நாளா? நாளை சரியாக வருமா?' என்று தயங்குவதுண்டு.",
            "அப்போது திருஞானசம்பந்தரின் பாடல் நமக்கு நினைவூட்டுகிறது: உள்ளத்தில் இறைவனையும் அன்பையும் வைத்துக் கொண்டால், எல்லா நாட்களும் நம் முன்னேற்றத்திற்குத் துணையாகும்.",
        ],
        "story_moral": "தயக்கத்தை விட்டுவிட்டு அன்போடும் நம்பிக்கையோடும் ஒவ்வொரு நாளையும் தொடங்குவோம்.",
        "activity": "Pick your birth month or favorite calendar day and write next to it: 'அன்பொடு நல்லநல்ல — truly good with love!'",
        "parent_note": "Note how v1 protects across the 7 weekdays/9 grahas and v2 reassures across all stars and days.",
    },
    {
        "title_ta": "கோளறு திருப்பதிகம் (3): உருவளர் பவளமேனி",
        "title_en": "Kolaru Thiruppathigam v3: Uruvalar Pavalameni (Canonical v3)",
        "original_lang": "ta",
        "original_script": (
            "உருவளர் பவளமேனி ஒளிநீ றணிந்து\n"
            "உமையோடு வெள்ளை விடைமேல்\n"
            "முருகலர் கொன்றைதிங்கள் முடிமேல் அணிந்தென்\n"
            "உளமே புகுந்த அதனால்\n"
            "திருமகள் கலையதூர்தி செயமாது பூமி\n"
            "திசைதெய்வ மான பலவும்\n"
            "அருநெதி நல்லநல்ல அவைநல்ல நல்ல\n"
            "அடியா ரவர்க்கு மிகவே."
        ),
        "translit": (
            "Uruvaḷar pavaḷamēni oḷinī ṟaṇindu\n"
            "Umaiyōḍu veḷḷai viḍaimēl\n"
            "Murugalar kondrai-tiṅgaḷ muḍimēl aṇinden\n"
            "Uḷamē pugunda adanāl\n"
            "Tirumagaḷ kalaiyadūrdi seyamādu bhūmi\n"
            "Disaideyva māna palavuṁ\n"
            "Arunedi nalla-nalla avai-nalla nalla\n"
            "Aḍiyā ravarkku migavē."
        ),
        "source": "Thevaram (Thirumurai 2.85.3) — Thirugnanasambandar (Public Domain)",
        "padavurai": "பவளமேனி (பவளம் போன்ற செந்நிறத் திருமேனி); ஒளிநீறணிந்து (ஒளிரும் திருநீறு அணிந்து); வெள்ளை விடைமேல் (வெள்ளை நந்தி வாகனத்தில்); கொன்றைதிங்கள் (கொன்றை மலரும் பிறையும்); திருமகள் (செல்வத்தின் தேவி லட்சுமி); கலையதூர்தி (கலைகளின் தேவி சரஸ்வதி); செயமாது (வெற்றித் தேவி); அருநெதி (அரிய செல்வங்கள்); நல்லநல்ல (மிகவும் நன்மையானவை).",
        "meaning_en": "Because the coral-hued Lord, gleaming with sacred white ash, riding His white bull with Uma, wearing fragrant kondrai blossoms and the crescent moon, has entered my heart—Lakshmi (prosperity), Saraswati (arts & learning), Victory, Mother Earth, and the guardians of all directions are ALL rare treasures of goodness for His devotees!",
        "meaning_ta": "பவளம் போன்ற செந்நிறத் திருமேனியில் ஒளிரும் திருநீறு அணிந்து, உமையம்மையோடு வெள்ளை நந்தியின் மேல் எழுந்தருளி, கொன்றை மலரும் பிறையும் சூடிய சிவபெருமான் என் உள்ளத்தே புகுந்ததால், திருமகள் (லட்சுமி), கலைமகள் (சரஸ்வதி), வெற்றித் தேவி, பூமித்தாய் மற்றும் அனைத்துத் திசைத் தெய்வங்களும் அவருடைய அடியார்களுக்கு அரிய செல்வமாகவும் மிகவும் நல்லனவாகவும் திகழ்கின்றன!",
        "meaning_hi": "क्योंकि प्रवाल-वर्णी, भस्म-विभूषित, श्वेत नंदी पर माता उमा के साथ विराजमान और कोंद्रै पुष्प व चंद्रमा धारण करने वाले भगवान शिव मेरे हृदय में बस गए हैं, इसलिए लक्ष्मी (समृद्धि), सरस्वती (विद्या), विजय, पृथ्वी माता और सभी दिशाओं के देवता उनके भक्तों के लिए अत्यंत शुभ एवं दुर्लभ निधि बन जाते हैं!",
        "meaning_te": "పగడం వంటి ఎర్రని మేనిపై విభూతిని ధరించి, తెల్లని నందిపై ఉమాదేవితో కలిసి, కొంద్రె పువ్వులు మరియు చంద్రుని శిరస్సుపై దాల్చిన శివుడు నా హృదయంలో ప్రవేశించినందున, లక్ష్మీదేవి, సరస్వతీదేవి, విజయదేవి, భూదేవి మరియు అన్ని దిక్కుల దేవతలూ ఆయన భక్తులకు అరుదైన సంపదగా శుభప్రదమవుతారు!",
        "wbw": [
            ("பவளமேனி", "coral-red radiant form"),
            ("திருமகள்", "Goddess of prosperity (Lakshmi)"),
            ("கலையதூர்தி", "Goddess of learning (Saraswati)"),
            ("அருநெதி நல்லநல்ல", "rare treasure, truly auspicious"),
        ],
        "deity_context": "கல்வி, செல்வம், வெற்றி மற்றும் திசைகள் அனைத்தும் அருளாக இணைவதை உணர்த்தும்",
        "theme_en": "harmony of prosperity, learning, and victory",
        "theme_ta": "கல்வி, செல்வம், வெற்றி ஆகிய மூன்றின் ஒற்றுமை",
        "key_takeaway": "Where devotion dwells, prosperity (Lakshmi), learning (Saraswati), and victory walk together peacefully.",
        "commentary_ta": "சம்பந்தரின் பார்வையில் சைவமும் வைணவமும் சாக்தமும் பிரிந்திருக்கவில்லை — சிவபெருமான் உள்ளத்தில் இருந்தால் திருமகள், கலைமகள், வெற்றித்தேவி, பூமித்தாய் என எல்லா அருட் சக்திகளும் ஒன்றாகத் துணை நிற்கின்றன!",
        "commentary_en": "In just one Tamil verse, Sambandar brings together Shiva, Uma, Lakshmi, Saraswati, Victory, and Mother Earth—teaching children a beautifully inclusive vision of Indian spirituality.",
        "recitation_note": "Recite the closing lines with warm gratitude—Lakshmi, Saraswati, and Earth all blessing every direction you travel.",
        "story_title": "மூன்று அருட்கொடைகள்",
        "story_source": "Tamil Bhakti Reflection",
        "story_paragraphs": [
            "வாழ்க்கைக்குக் கல்வி (கலைமகள்), வளமான நல்வாழ்வு (திருமகள்), மற்றும் துணிச்சலான வெற்றி (செயமாது) ஆகிய மூன்றும் தேவை.",
            "உள்ளத்தில் தூய அன்பையும் நன்றியையும் வைத்தால், எந்த நாட்டில் வாழ்ந்தாலும் எந்தத் திசையில் சென்றாலும் இவை அனைத்தும் நம்மைச் சூழ்ந்திருக்கும்.",
        ],
        "story_moral": "தூய உள்ளத்தோடு வாழ்வதே எல்லாத் திசைகளிலும் நமக்குப் பாதுகாப்பு.",
        "activity": "Draw a compass (N, S, E, W) and write one blessing you feel grateful for in every direction you travel.",
        "parent_note": "A wonderful verse for NRI families spread across continents—every direction ('disai') is blessed!",
    },
    {
        "title_ta": "நமச்சிவாயப் பதிகம்: காதலாகிக் கசிந்து (சம்பந்தர் 3.49.1)",
        "title_en": "Namachivaya Pathigam v1: Kaadhalagi Kasindhu",
        "original_lang": "ta",
        "original_script": (
            "காத லாகிக் கசிந்துகண் ணீர்மல்கி\n"
            "ஓது வார்தமை நன்னெறிக் குய்ப்பது\n"
            "வேதம் நான்கினும் மெய்ப்பொரு ளாவது\n"
            "நாதன் நாமம் நமச்சி வாயவே."
        ),
        "translit": (
            "Kādha lāgik kasindhukaṇ ṇīrmalgi\n"
            "Ōdhu vārdhamai nanneṟik kuyppadhu\n"
            "Vēdham nānginum meyp-poru ḷāvadhu\n"
            "Nādhan nāmam namacci vāyavē."
        ),
        "source": "Thevaram (Thirumurai 3.49.1 — Namachivaya Pathigam) — Thirugnanasambandar (Public Domain)",
        "padavurai": "காதலாகி (ஆழ்ந்த அன்போடு); கசிந்து (உள்ளம் உருகி); கண்ணீர் மல்கி (ஆனந்தக் கண்ணீருடன்); ஓதுவார்தமை (ஓதுபவர்களை); நன்னெறிக்கு உய்ப்பது (நல்ல பாதையில் வழிநடத்துவது); வேதம் நான்கினும் மெய்ப்பொருள் (நான்கு வேதங்களின் உண்மையான சாரம்); நாதன் நாமம் நமச்சிவாயவே (இறைவனின் திருநாமம் நமச்சிவாயமே).",
        "meaning_en": "Those who chant it with overflowing love, melted heart, and tears of joy are gently guided onto the righteous path! The true essence of all four Vedas is the Lord's sacred name: 'Namah Shivaya!'",
        "meaning_ta": "ஆழ்ந்த அன்போடு உள்ளம் உருகி ஆனந்தக் கண்ணீர் மல்கி ஓதுபவர்களை எப்போதும் நல்ல பாதையில் (நன்னெறியில்) வழிநடத்துவது, நான்கு வேதங்களின் உண்மையான சாரமாகத் திகழ்வது — நம் நாதனாகிய சிவபெருமானின் திருநாமம் 'நமச்சிவாயவே'!",
        "meaning_hi": "जो गहरे प्रेम, द्रवित हृदय और आनंद के अश्रुओं से इसका जप करते हैं, उन्हें यह सन्मार्ग की ओर ले जाता है! चारों वेदों का सच्चा सार प्रभु का पावन नाम 'नमः शिवाय' ही है।",
        "meaning_te": "లోతైన ప్రేమతో, కరిగిన హృదయంతో, ఆనందబాష్పాలతో దీనిని జపించేవారిని ఇది సన్మార్గంలో నడిపిస్తుంది! నాలుగు వేదాల సత్యసారం ప్రభువు పవిత్ర నామం 'నమః శివాయ'యే!",
        "wbw": [
            ("காதலாகிக் கசிந்து", "with overflowing love & melted heart"),
            ("நன்னெறிக்கு உய்ப்பது", "leads onto the noble/righteous path"),
            ("வேதம் நான்கினும்", "in all four Vedas"),
            ("மெய்ப்பொருளாவது", "that which is the true essence"),
        ],
        "deity_context": "நான்கு வேதங்களின் சாரமான 'நமச்சிவாய' என்ற ஐந்தெழுத்து மந்திரத்தைப் போற்றும்",
        "theme_en": "chanting with love, sincerity, and simplicity",
        "theme_ta": "உள்ளன்போடு எளிமையாக இறைநாமம் ஓதுதல்",
        "key_takeaway": "It is not how loudly or fast you chant—what matters is 'kādhalāgi kasindhu': reciting with genuine love.",
        "commentary_ta": "ஐந்தே எழுத்துள்ள 'நமச்சிவாய' என்ற மந்திரத்தை நான்கு வேதங்களின் சாரம் என்கிறார் திருஞானசம்பந்தர். ஆடம்பரம் இல்லாத உண்மையான அன்பு எப்போதும் நம்மை நல்ல பாதையில் (நன்னெறி) வழிநடத்தும்.",
        "commentary_en": "Four lines of pure crystal Tamil! This hymn teaches why sincerity ('kasindhu'—a softened, loving heart) makes even a tiny five-syllable mantra infinitely powerful. (Compare Appar's 'Kootrayinavaru' in Lesson 6.7 and 'Sotrunai Vedhiyan' in Lesson 6.5.)",
        "recitation_note": "Sing softly and slowly, pausing thoughtfully before the final line 'Nādhan nāmam Namaccivāyavē'.",
        "story_title": "ஐந்தெழுத்தின் எளிமை",
        "story_source": "Tamil Saiva Siddhanta Heritage",
        "story_paragraphs": [
            "பெரிய நூல்கள் அனைத்தையும் ஒரு வரியில் சுருக்கிக் கேட்டபோது, திருஞானசம்பந்தர் 'வேதம் நான்கினும் மெய்ப்பொருளாவது நாதன் நாமம் நமச்சிவாயவே' என அழகாகப் பாடினார்.",
            "சிறியவரோ பெரியவரோ, யார் அன்போடு 'நமச்சிவாய' என்று சொன்னாலும் அவர்களின் மனம் அமைதியடைந்து நன்னெறியில் செல்லும்.",
        ],
        "story_moral": "எளிமையான இறைநாமத்தை உண்மையான அன்போடு சொல்வதே சிறந்த சாதனை.",
        "activity": "Chant 'Om Namah Shivaya' slowly 5 times with your eyes closed and notice how calm your breath feels.",
        "parent_note": "This pairs beautifully with Lesson 6.5 (Appar's Namachivaya Pathigam 'Sotrunai Vedhiyan').",
    },
    {
        "title_ta": "சொற்றுணை வேதியன் (அப்பர் 4.11.1)",
        "title_en": "Sotrunai Vedhiyan (Appar 4.11.1)",
        "original_lang": "ta",
        "original_script": (
            "சொற்றுணை வேதியன் சோதி வானவன்\n"
            "பொற்றுணைத் திருந்தடி பொருந்தக் கைதொழக்\n"
            "கற்றுணைப் பூட்டியோர் கடலிற் பாய்ச்சினும்\n"
            "நற்றுணை யாவது நமச்சி வாயவே."
        ),
        "translit": (
            "Soṟṟuṇai vēdhiyan sōdhi vānavan\n"
            "Poṟṟuṇait tirundhaḍi porundhak kaidhozhak\n"
            "Kaṟṟuṇaip pūṭṭiyōr kaḍaliṟ pāyccinum\n"
            "Naṟṟuṇai yāvadhu namacci vāyavē."
        ),
        "source": "Thevaram (Thirumurai 4.11.1 — Namachivaya Pathigam) — Thirunavukkarasar / Appar (Public Domain)",
        "padavurai": "சொற்றுணை வேதியன் (வேதச் சொற்களுக்குத் துணையானவன்); சோதி வானவன் (ஒளிமயமான இறைவன்); பொற்றுணைத் திருந்தடி (பொன் போன்ற திருவடிகள்); கற்றுணைப் பூட்டி (கற்றூணில் கட்டி); கடலில் பாய்ச்சினும் (கடலில் தள்ளினாலும்); நற்றுணையாவது (உண்மையான நல்ல துணை); நமச்சிவாயவே.",
        "meaning_en": "When you join your palms in steady devotion to the golden sacred feet of the radiant Lord of the Vedas—even if someone ties you to a heavy stone pillar and casts you into the sea—your unfailing true companion is the name 'Namah Shivaya!'",
        "meaning_ta": "வேதங்களுக்குத் துணையாகத் திகழும் ஒளிமயமான சிவபெருமானின் பொன் போன்ற திருவடிகளைக் கைகூப்பித் தொழும்போது, ஒருவன் நம்மைக் கற்றூணில் கட்டி ஆழ்கடலில் தள்ளினாலும், நமக்கு என்றும் தவறாத நல்ல துணையாக நிற்பது 'நமச்சிவாய' என்ற திருநாமமே!",
        "meaning_hi": "जब हम वेदों के स्वामी, ज्योतिर्मय भगवान शिव के पावन चरणों को हाथ जोड़कर प्रणाम करते हैं, तब चाहे कोई भारी पत्थर से बाँधकर समुद्र में ही क्यों न फेंक दे, हमारा सच्चा रक्षक और साथी 'नमः शिवाय' नाम ही होता है!",
        "meaning_te": "వేదాలకు తోడైన జ్యోతిర్మయుడైన శివుని బంగారు పాదాలను చేతులు జోడించి నమస్కరించినపుడు, ఎవరైనా బండరాయికి కట్టి సముద్రంలో పడేసినా, మనకు ఎన్నటికీ వీడని సత్‌సహాయం 'నమః శివాయ'యే!",
        "wbw": [
            ("சொற்றுணை வேதியன்", "Lord who stands behind Vedic words"),
            ("கற்றுணைப் பூட்டி", "tied to a heavy stone pillar"),
            ("கடலில் பாய்ச்சினும்", "even if thrown into the sea"),
            ("நற்றுணையாவது", "that which is the true companion"),
        ],
        "deity_context": "மிகக் கடினமான சூழலிலும் கைவிடாத நல்ல துணையான சிவபெருமானை",
        "theme_en": "unshakable courage during difficult moments",
        "theme_ta": "கடினமான சூழல்களிலும் தளராத மன உறுதி",
        "key_takeaway": "Even when life feels heavy like a stone or vast like an ocean, faith in goodness is your truest companion ('natrunai').",
        "commentary_ta": "அப்பர் சுவாமிகளைக் கற்றூணில் கட்டி கடலில் தள்ளியபோது அவர் அஞ்சாமல் பாடிய உயிர்த் துடிப்புள்ள பாடல் இது. கஷ்டமான நேரத்தில் நமது நம்பிக்கைதான் நமக்கு மிகச் சிறந்த படகு.",
        "commentary_en": "Historically sung by Saint Appar when unjustly tied to a stone pillar and cast into the sea, this four-line gem became the supreme Tamil anthem of resilience: no storm can sink a steady, loving heart.",
        "recitation_note": "Recite with calm strength and clear pauses—especially on 'naṟṟuṇai yāvadhu Namaccivāyavē'.",
        "story_title": "கற்றூணே தெப்பமான அற்புதம்",
        "story_source": "Periya Puranam — Thirunavukkarasar (Appar)",
        "story_paragraphs": [
            "தனது நம்பிக்கையை விட மறுத்த அப்பர் சுவாமிகளைத் தீயவர்கள் ஒரு பெரிய கற்றூணில் கட்டி கடலில் தள்ளினார்கள். ஆனால் அவர் பயப்படாமல் உள்ளன்போடு 'நமச்சிவாய' எனப் பாடினார்.",
            "இறைவனின் கருணையால் அந்தக் கற்றூணே ஒரு மிதக்கும் தெப்பமாக மாறி, அப்பரைப் பாதுகாப்பாகக் கரைக்குக் கொண்டு சேர்த்தது!",
        ],
        "story_moral": "நேர்மையும் இறை நம்பிக்கையும் கொண்டவர்கள் எக்காலத்திலும் தனித்து விடப்படுவதில்லை.",
        "activity": "Recall one stressful moment you got through safely, and write a sentence thanking your inner courage and family support.",
        "parent_note": "Notice the unforgettable Tamil pun on 'tuṇai' (support/pillar/companion): soṟ-tuṇai, poṟ-tuṇai, kaṟ-tuṇai, naṟ-tuṇai!",
    },
    {
        "title_ta": "மாசில் வீணையும் (அப்பர் 5.90.1)",
        "title_en": "Maasil Veenaiyum (Appar 5.90.1)",
        "original_lang": "ta",
        "original_script": (
            "மாசில் வீணையும் மாலை மதியமும்\n"
            "வீசு தென்றலும் வீங்கிள வேனிலும்\n"
            "மூசு வண்டறை பொய்கையும் போன்றதே\n"
            "ஈசன் எந்தை இணையடி நீழலே."
        ),
        "translit": (
            "Māsil vīṇaiyum mālai madhiyamum\n"
            "Vīsu teṉṟalum vīṅgiḷa vēnilum\n"
            "Mūsu vaṇḍaṟai poygaiyum pōṉṟadhē\n"
            "Īsan endhai iṇaiyaḍi nīzhalē."
        ),
        "source": "Thevaram (Thirumurai 5.90.1) — Thirunavukkarasar / Appar (Public Domain)",
        "padavurai": "மாசில் வீணை (குற்றமற்ற இனிய வீணை இசை); மாலை மதியம் (மாலை நேரத்துக் குளிர்ந்த நிலவு); வீசு தென்றல் (மென்மையாக வீசும் தென்றல் காற்று); வீங்கிள வேனில் (மலர்கள் பூக்கும் இளவேனிற் காலம்); மூசு வண்டறை பொய்கை (வண்டுகள் பாடும் தாமரைக் குளம்); ஈசன் எந்தை இணையடி நீழல் (எம் தந்தை சிவபெருமானின் திருவடி நிழல்).",
        "meaning_en": "Like the pure sound of a spotless veena, like the cool evening moon, like a gently blowing southern breeze, like a flourishing spring morning, and like a lotus pond humming with bees—so soothing and joyful is the cool shade of the twin feet of my Father, Lord Shiva!",
        "meaning_ta": "குற்றமற்ற வீணையின் இனிமை, மாலை நேரத்துக் குளிர்ந்த நிலவு, மென்மையாக வீசும் தென்றல், அழகான இளவேனிற் காலம், வண்டுகள் ரீங்காரமிடும் தாமரைக் குளம் — இவை அனைத்தையும் போல் குளிர்ச்சியும் அமைதியும் தருவதே எம் தந்தையாகிய சிவபெருமானின் திருவடி நிழல்!",
        "meaning_hi": "निर्मल वीणा की मधुर ध्वनि, संध्या का शीतल चंद्रमा, मंद बहती सुहावनी हवा, खिलता हुआ वसंत और भौरों से गुंजायमान कमल-सरोवर के समान — मेरे पिता भगवान शिव के चरणों की छाया अत्यंत शीतल और सुखदायी है!",
        "meaning_te": "నిర్మలమైన వీణ మధురనాదం, సాయంత్రపు చల్లని వెన్నెల, మెల్లగా వీచే తెమ్మెర, వికసించిన వసంతకాలం మరియు తుమ్మెదలు పాడే తామరకొలను వలె — నా తండ్రి అయిన శివుని పాదాల నీడ అత్యంత శాంతిదాయకం!",
        "wbw": [
            ("மாசில் வீணை", "flawless, pure veena"),
            ("மாலை மதியம்", "cool evening moon"),
            ("வீசு தென்றல்", "gentle blowing breeze"),
            ("இணையடி நீழல்", "cooling shade of twin sacred feet"),
        ],
        "deity_context": "இயற்கையின் ஐந்து இனிமையான அனுபவங்களைப் போல் குளிர்ச்சி தரும் இறைவனை",
        "theme_en": "inner peace and harmony with nature",
        "theme_ta": "இயற்கை இனிமையும் உள்ளார்ந்த அமைதியும்",
        "key_takeaway": "True devotion feels cool, gentle, and refreshing—never harsh or frightening.",
        "commentary_ta": "சுண்ணாம்புக் காளவாயில் (கொதிக்கும் நெருப்புச் சூளையில்) அப்பர் சுவாமிகளைத் தள்ளியபோது, உள்ளத்தில் இறைவனின் நிழல் இருந்ததால் அந்த நெருப்பும் அவருக்குக் குளிர்ந்த நிலவாகவும் தென்றலாகவும் வீணையிசையாகவும் உணரப்பட்டது!",
        "commentary_en": "One of the most beloved nature poems in all of world literature! Appar names five gentle delights—music, moonlight, breeze, spring, and a lotus pond—to describe how peaceful a heart anchored in divine love feels.",
        "recitation_note": "Savor each nature image gently like a lullaby; let the words 'vīsu teṉṟalum' feel breezy and soft.",
        "story_title": "கொதிக்கும் சூளையிலும் குளிர்ந்த நிலவு",
        "story_source": "Periya Puranam — Appar",
        "story_paragraphs": [
            "அப்பர் சுவாமிகள் சுண்ணாம்புக் காளவாயில் இருந்தபோதும், தியானத்தில் மூழ்கியிருந்ததால் அவருக்கு வெளியே உள்ள வெப்பம் தெரியவே இல்லை.",
            "பாடும் வார்த்தைகளே குளிர்ந்த நிலவையும் வீணையையும் தாமரைக் குளத்தையும் நம் கண்முன்னே கொண்டு வருகின்றன.",
        ],
        "story_moral": "மனதில் அமைதி இருந்தால் எந்தக் கடினமான சூழலிலும் குளிர்ச்சி காணலாம்.",
        "activity": "Pick your favorite of the five soothing images (veena, moon, breeze, spring, lotus pond) and sketch it next to the Tamil verse.",
        "parent_note": "Try singing this verse softly at bedtime—it calms busy minds instantly.",
    },
    {
        "title_ta": "கூற்றாயினவாறு (அப்பர் 4.1.1)",
        "title_en": "Kootrayinavaru (Appar 4.1.1)",
        "original_lang": "ta",
        "original_script": (
            "கூற்றா யினவாறு விலக்ககிலீர்\n"
            "கொடுமை பலசெய்தன நானறியேன்\n"
            "ஏற்றாய் அடிக்கே இரவும்பகலும்\n"
            "பிரியாது வணங்குவன் எப்பொழுதும்\n"
            "தோற்றா தென்வயிற்றின் அகம்படியே\n"
            "குடரோடு துடக்கி முடக்கியிட\n"
            "ஆற்றேன் அடியேன் அதிகைக் கெடில\n"
            "வீரட்டா னத்துறை அம்மானே."
        ),
        "translit": (
            "Kūṟṟā yinavāṟu vilakkagilīr\n"
            "Koḍumai pala-seydhana nānaṟiyēn\n"
            "Ēṟṟāy aḍikkē iravum-pagalum\n"
            "Piriyādhu vaṇaṅguvan eppozhudhum\n"
            "Tōṟṟā dhen-vayiṟṟin agampaḍiyē\n"
            "Kuḍarōḍu tuḍakki muḍakkiyiḍa\n"
            "Āṟṟēn aḍiyēn adhigai keḍila\n"
            "Vīraṭṭā nadhuṟai ammānē."
        ),
        "source": "Thevaram (Thirumurai 4.1.1 — First Hymn of Appar) — Thirunavukkarasar / Appar (Public Domain)",
        "padavurai": "கூற்றாயினவாறு (எமன் போலத் துன்புறுத்தும் இந்நோயை); விலக்ககிலீர் (நீக்கி அருள்வீராக); இரவும் பகலும் (இரவு பகலாக); பிரியாது வணங்குவன் (எப்போதும் பிரிவின்றி வணங்குவேன்); ஆற்றேன் அடியேன் (தாங்க முடியாமல் தவிக்கிறேன்); அதிகைக் கெடில வீரட்டானத்துறை அம்மானே (திருவதிகை வீரட்டானத்தில் உறைந்திருக்கும் பெருமானே!).",
        "meaning_en": "O Lord abiding in Thiru-Adhigai Veerattanam by the river Kedilam! Please dispel this unbearable illness that came like death itself. I bow to Your sacred feet riding the bull, day and night, without ever parting—I cannot bear this pain alone, my Lord!",
        "meaning_ta": "கெடில நதிக்கரையில் அமைந்த திருவதிகை வீரட்டானத்தில் உறைந்திருக்கும் பெருமானே! எமன் போலத் தாக்கும் இக்கொடிய நோயைத் தயவுசெய்து நீக்கியருளுவீராக! நான் அறிந்தும் அறியாமலும் செய்த பிழைகளை மன்னியுங்கள்; இரவும் பகலும் பிரியாமல் உங்கள் திருவடிகளையே வணங்குவேன் — என்னால் இத்துயரைத் தாங்க இயலவில்லை!",
        "meaning_hi": "हे केडिल नदी के तट पर तिरुअधिगै वीरट्टानम् में विराजमान प्रभु! मृत्यु समान इस असह्य पीड़ा को कृपया दूर कीजिए। मैं दिन-रात अटूट भाव से आपके पावन चरणों की वंदना करूँगा — मैं इस वेदना को अकेले सहने में असमर्थ हूँ!",
        "meaning_te": "కెడిల నదీ తీరంలోని తిరుఅధిగై వీరట్టానంలో కొలువైన ప్రభూ! మృత్యువు వలె బాధిస్తున్న ఈ అనారోగ్యాన్ని దయచేసి తొలగించండి. రాత్రింబవళ్ళు విడివడకుండా మీ పాదాలకు నమస్కరిస్తాను — ఈ బాధను నేను ఒంటరిగా భరించలేకపోతున్నాను!",
        "wbw": [
            ("விலக்ககிலீர்", "please remove / dispel"),
            ("இரவும் பகலும்", "day and night"),
            ("பிரியாது வணங்குவன்", "I will worship without parting"),
            ("அதிகைக் கெடில வீரட்டானம்", "sacred temple of Thiru-Adhigai"),
        ],
        "deity_context": "நோயிலும் துன்பத்திலும் உண்மையாகக் கதறித் தஞ்சமடையும் பக்தனின் வேண்டுதலை ஏற்கும் சிவபெருமானை",
        "theme_en": "honest prayer and healing through humility",
        "theme_ta": "பணிவோடு செய்யும் நேர்மையான பிரார்த்தனை",
        "key_takeaway": "It is always okay to speak honestly to the Divine when you hurt or need help—that very honesty opens the door to healing.",
        "commentary_ta": "தமிழ்த் தேவார வரலாற்றின் திருப்புமுனையான பாடல் இது. தன் தமக்கை திலகவதியாரின் அன்பான வழிகாட்டலில் திருவதிகை கோயிலுக்குச் சென்ற அப்பர், தன் துயரத்தை மறைக்காமல் நேர்மையாகப் பாடியதும் அவரது சூலை நோய் நீங்கிப் 'திருநாவுக்கரசர்' என்ற திருநாமம் பெற்றார்.",
        "commentary_en": "This is the very first hymn ever sung by Saint Appar—the turning point that began the great Thevaram tradition! Unlike stiff formulas, Appar simply tells the truth of his pain and asks for mercy, showing kids that honest prayer is always heard.",
        "recitation_note": "Recite gently and sincerely, letting the closing plea 'āṟṟēn aḍiyēn' soften in humility.",
        "story_title": "திலகவதியாரின் அன்பும் அப்பரின் மறுபிறப்பும்",
        "story_source": "Periya Puranam — Thilagavathiyar & Appar",
        "story_paragraphs": [
            "மருள்நீக்கியார் தீராத வயிற்று வலியால் தவித்தபோது, அவரது அன்புத் தமக்கை திலகவதியார் திருநீறு பூசி இறைவனிடம் மனம் உருகிப் பிரார்த்திக்கச் சொன்னார்.",
            "உள்ளம் திறந்து பாடிய 'கூற்றாயினவாறு' பதிகமே அவரை நோயிலிருந்து விடுவித்து, தமிழுலகிற்குத் 'திருநாவுக்கரசர்' (அப்பர்) என்ற மாபெரும் அருளாளரைத் தந்தது.",
        ],
        "story_moral": "தவறை உணர்ந்து நேர்மையாக உதவி கேட்கும்போது, நிச்சயமாக நல்ல மாற்றம் பிறக்கும்.",
        "activity": "Whenever you feel upset or unwell, share it honestly with a trusted parent or teacher instead of hiding it inside.",
        "parent_note": "Note how this lesson introduces both sisterly love (Thilagavathiyar) and the power of honest vulnerability in prayer.",
    },
]

CHAPTER_DATA["7"] = [
    {
        "title_ta": "திருப்பாவை (1): மார்கழித் திங்கள்",
        "title_en": "Thiruppavai v1: Margazhi Thingal",
        "original_lang": "ta",
        "original_script": (
            "மார்கழித் திங்கள் மதிநிறைந்த நன்னாளால்\n"
            "நீராடப் போதுவீர் போதுமினோ நேரிழையீர்\n"
            "சீர்மல்கும் ஆய்ப்பாடிச் செல்வச் சிறுமீர்காள்\n"
            "கூர்வேல் கொடுந்தொழிலன் நந்தகோபன் குமரன்\n"
            "ஏரார்ந்த கண்ணி யசோதை இளஞ்சிங்கம்\n"
            "கார்மேனிச் செங்கண் கதிர்மதியம் போல்முகத்தான்\n"
            "நாரா யணனே நமக்கே பறைதருவான்\n"
            "பாரோர் புகழப் படிந்தேலோ ரெம்பாவாய்."
        ),
        "translit": (
            "Mārgazhit tiṅgaḷ madhiniṟaindha nannāḷāl\n"
            "Nīrāḍap pōdhuvīr pōdhuminō nērizhaiyīr\n"
            "Sīrmalgum āyppāḍic selvac siṟumīrgāḷ\n"
            "Kūrvēl koḍundhozhilan nandhagōpan kumaran\n"
            "Ērārdha kaṇṇi yasōdhai iḷañsiṅgam\n"
            "Kārmēnic seṅgaṇ kadhir-madhiyam pōlmugatthān\n"
            "Nārā yaṇanē namakkē paṟaidharuvān\n"
            "Pārōr pugazhap paḍindhēlō rempāvāy."
        ),
        "source": "Thiruppavai, Verse 1 — Sri Andal (Nalayira Divya Prabandham, Public Domain)",
        "padavurai": "மார்கழித் திங்கள் (மார்கழி மாதம்); மதிநிறைந்த நன்னாள் (பௌர்ணமி நிறைந்த நல்ல நாள்); நீராடப் போதுவீர் (அதிகாலையில் நீராட வாருங்கள்); செல்வச் சிறுமீர்காள் (நல்ல பண்புச்செல்வம் கொண்ட தோழியரே); யசோதை இளஞ்சிங்கம் (யசோதையின் சிங்கக்குட்டி கண்ணன்); கார்மேனி (மேக நிற மேனியன்); நாராயணனே நமக்கே பறை தருவான் (நாராயணனே நமக்கு வேண்டிய அருளைத் தருவான்).",
        "meaning_en": "In this auspicious full-moon month of Margazhi, come along, friends, for the sacred dawn bath! O blessed young maidens of prosperous Ayppadi—Sri Narayana Himself, the beloved son of Nandagopa and young lion of Yashoda, with rain-cloud complexion, lotus-red eyes, and face shining like both Sun and Moon together, will surely grant us our heartfelt boon! Come join the vow praised by the whole world, O Empavai!",
        "meaning_ta": "மார்கழி மாதத்துப் பௌர்ணமி நிறைந்த இந்த நல்ல நாளில், அதிகாலை நீராட விரும்பும் தோழியரே வாருங்கள்! வளமான ஆய்ப்பாடியின் நற்பண்பு நிறைந்த சிறுமியர்களே! நந்தகோபனின் புதல்வனும், யசோதையின் இளஞ்சிங்கமும், கார்மேகம் போன்ற திருமேனியும், சூரிய–சந்திரர் இணைந்தது போல் ஒளிரும் முகமும் உடைய நாராயணனே நமக்கு வேண்டிய அருளைத் தருவார்! உலகோர் போற்றும் இந்நோன்பைக் கடைப்பிடிப்போம்!",
        "meaning_hi": "मार्गशीर्ष (मार्गழி) मास की इस पावन पूर्णिमा पर, हे सखियो! प्रातः स्नान और व्रत हेतु आओ! समृद्ध आयप्पाडी की गुणवती कन्याओ! नंदगोप के पुत्र और यशोदा के युवा सिंह, मेघवर्ण, कमल-नयन और सूर्य-चंद्र के समान तेजस्वी मुख वाले श्री नारायण ही हमें शुभ वरदान प्रदान करेंगे! आओ, विश्व द्वारा प्रशंसित इस पावन व्रत का पालन करें!",
        "meaning_te": "మార్గశిర మాసపు ఈ శుభ పౌర్ణమి రోజున, ఓ చెలికత్తెలారా! ప్రాతః స్నానానికి మరియు వ్రతానికి రండి! సంపన్నమైన ఆయ్ప్పాడిలోని సద్గుణవతులైన బాలికలారా! నందగోపుని కుమారుడు, యశోదమ్మ యువ సింహం, మేఘవర్ణుడు, సూర్యచంద్రుల వలె ప్రకాశించే ముఖం గల శ్రీ నారాయణుడే మనకు కావలసిన వరాన్ని ప్రసాదిస్తాడు! లోకం పొగిడే ఈ వ్రతాన్ని ఆచరిద్దాం!",
        "wbw": [
            ("மார்கழித் திங்கள்", "sacred month of Margazhi (Dec–Jan)"),
            ("மதிநிறைந்த நன்னாள்", "auspicious full-moon day"),
            ("யசோதை இளஞ்சிங்கம்", "young lion cub of Yashoda (Krishna)"),
            ("நாராயணனே பறை தருவான்", "Narayana Himself grants our boon"),
        ],
        "deity_context": "மார்கழி விடியலில் தோழியரை அழைத்து கண்ணனைப் பாடும் ஆண்டாளின்",
        "theme_en": "joyful community prayer at dawn",
        "theme_ta": "அதிகாலைக் கூட்டுப் பிரார்த்தனையின் மகிழ்ச்சி",
        "key_takeaway": "Goodness is best enjoyed together—Andal invites all her friends to wake up early and pray as one community.",
        "commentary_ta": "ஆண்டாள் அருளிய 30 பாடல்கள் கொண்ட திருப்பாவை, மார்கழி மாதத்தின் அடையாளம். முதல் பாடலிலேயே தனித்துப் பிரார்த்திக்காமல் 'போதுவீர் போதுமினோ' என்று நண்பர்களையும் அழைக்கும் சமூக ஒற்றுமையின் அழகைக் காணலாம்.",
        "commentary_en": "Andal's 30-verse Thiruppavai is sung every dawn during Margazhi (Dec–Jan) across Tamil homes worldwide. Notice the very first theme: wake up joyfully, invite friends, and approach God together!",
        "recitation_note": "Recite in a lively, welcoming morning voice; let the refrain 'ēlōr empāvāy' ring gently.",
        "story_title": "ஆண்டாளின் மார்கழி அழைப்பு",
        "story_source": "Divya Prabandham — Srivilliputhur Tradition",
        "story_paragraphs": [
            "ஸ்ரீவில்லிபுத்தூரில் வாழ்ந்த சிறுமி ஆண்டாள், ஒவ்வொரு நாளும் விடியற்காலையில் எழுந்து தோழியர் வீட்டுக் கதவுகளைத் தட்டி அனைவரையும் சேர்ந்து கண்ணனைப் பாட அழைத்தாள்.",
            "இன்றும் உலகம் முழுவதும் வாழும் தமிழ் குடும்பங்கள் மார்கழி மாதத்தில் இப்பாடலைப் பாடி அந்தக் கூட்டு மகிழ்ச்சியைப் புதுப்பிக்கின்றன.",
        ],
        "story_moral": "நல்ல செயல்களைத் தனியாகச் செய்வதை விட நண்பர்களோடும் குடும்பத்தோடும் சேர்ந்து செய்வது இரட்டிப்பு மகிழ்ச்சி.",
        "activity": "Invite one friend or family member to recite Thiruppavai v1 together with you this weekend morning.",
        "parent_note": "Celebrate how Thiruppavai connects kids in any time zone to Margazhi dawn traditions in Tamil Nadu.",
    },
    {
        "title_ta": "திருப்பாவை (2): வையத்து வாழ்வீர்காள்",
        "title_en": "Thiruppavai v2: Vaiyaththu Vaazhveergaal",
        "original_lang": "ta",
        "original_script": (
            "வையத்து வாழ்வீர்காள் நாமும் நம் பாவைக்குச்\n"
            "செய்யும் கிரிசைகள் கேளீரோ பாற்கடலுள்\n"
            "பையத் துயின்ற பரமன் அடிபாடி\n"
            "நெய்யுண்ணோம் பாலுண்ணோம் நாட்காலே நீராடி\n"
            "மையிட்டு எழுதோம் மலரிட்டு நாம் முடியோம்\n"
            "செய்யா தனசெய்யோம் தீக்குறளை சென்றோதோம்\n"
            "ஐயமும் பிச்சையும் ஆந்தனையும் கைகாட்டி\n"
            "உய்யுமா றெண்ணி உகந்தேலோ ரெம்பாவாய்."
        ),
        "translit": (
            "Vaiyatthu vāzhvīrgāḷ nāmum nam pāvaikkuc\n"
            "Seyyum kirisaigaḷ kēḷīrō pāṟkaḍaluḷ\n"
            "Paiyat thuyindra paraman aḍipāḍi\n"
            "Neyyuṇṇōm pāluṇṇōm nāṭkālē nīrāḍi\n"
            "Maiyiṭṭu ezhudhōm malariṭṭu nām muḍiyōm\n"
            "Seyyādha naseyyōm tīkkuṟaḷai sendrōdhōm\n"
            "Aiyamum piccaiyum āndhanaiyum kaikāṭṭi\n"
            "Uyyumā ṟeṇṇi ugandhēlō rempāvāy."
        ),
        "source": "Thiruppavai, Verse 2 — Sri Andal (Nalayira Divya Prabandham, Public Domain)",
        "padavurai": "வையத்து வாழ்வீர்காள் (இவ்வுலகில் வாழும் அனைவரே!); பையத் துயின்ற பரமன் (பாற்கடலில் அமைதியாக யோக நித்திரை கொள்ளும் பரம்பொருள்); செய்யாதன செய்யோம் (செய்யக் கூடாத தீயவற்றைச் செய்யோம்); தீக்குறளை சென்றோதோம் (யாரைப் பற்றியும் கோள் சொல்ல மாட்டோம்); ஐயமும் பிச்சையும் (ஏழைகளுக்கும் தேவைப்படுவோர்க்கும்); ஆந்தனையும் கைகாட்டி (முடிந்த அளவு அன்போடு உதவி செய்து).",
        "meaning_en": "O people dwelling upon this Earth, listen to the simple discipline of our vow! Singing the feet of the Supreme Lord who rests serenely on the Milky Ocean, we rise early, practice simple living, refrain from what ought not to be done, never spread hurtful gossip ('theek-kuralai'), and give charity generously according to our means—walking joyfully on the path of uplift!",
        "meaning_ta": "இவ்வுலகில் வாழும் அனைவரே! எங்கள் மார்கழி நோன்பின் எளிய ஒழுக்கங்களைக் கேளுங்கள்: பாற்கடலில் அமைதியாக அறிதுயில் கொள்ளும் பரம்பொருளின் திருவடிகளைப் பாடி, அதிகாலையில் எழுந்து எளிமையாக வாழ்வோம்; செய்யத் தகாத தீய செயல்களைச் செய்யோம்; யாரைப் பற்றியும் கோள் சொல்ல மாட்டோம்; தேவைப்படுவோருக்கு முடிந்த அளவு தாராளமாகக் கொடுத்து உதவி, மகிழ்ச்சியாக வாழ்வோம்!",
        "meaning_hi": "हे पृथ्वी पर निवास करने वाले जनो! हमारे व्रत के सरल नियम सुनो: क्षीरसागर में शांत शयन करने वाले परम प्रभु के चरणों का गान करते हुए, हम प्रातः जागकर सादगी से रहेंगे, अनुचित कार्य नहीं करेंगे, किसी की चुगली नहीं करेंगे और यथाशक्ति दान-सेवा करके आनंदपूर्वक जीवन यापन करेंगे!",
        "meaning_te": "ఈ భూమిపై నివసించే ప్రజలారా! మా వ్రతం యొక్క సరళ నియమాలు వినండి: క్షీరసాగరంలో శాంతంగా శయనించిన పరమపురుషుని పాదాలను పాడుతూ, ప్రాతఃకాలంలో లేచి సాదాసీదాగా జీవిస్తాం, తగని పనులు చేయము, ఎవరిపైనా చాడీలు చెప్పము, శక్తిమేరకు దానధర్మాలు చేసి ఆనందంగా జీవిస్తాము!",
        "wbw": [
            ("வையத்து வாழ்வீர்காள்", "O people living on this Earth"),
            ("செய்யாதன செய்யோம்", "we will not do what is wrong"),
            ("தீக்குறளை சென்றோதோம்", "we will never gossip or backbite"),
            ("ஐயமும் பிச்சையும்", "charity and sharing with the needy"),
        ],
        "deity_context": "மனிதர்கள் அனைவரும் பின்பற்ற வேண்டிய எளிய அறநெறிகளை உரைக்கும் ஆண்டாளின்",
        "theme_en": "simple living, no gossip, and joyful generosity",
        "theme_ta": "எளிமையான வாழ்வு, புறங்கூறாமை மற்றும் ஈகைக் குணம்",
        "key_takeaway": "Three golden rules from Andal: avoid wrong deeds, stop hurtful gossip, and share generously ('aiyamum piccaiyum').",
        "commentary_ta": "'வையத்து வாழ்வீர்காள்' என்று ஆண்டாள் உலக மனிதர்கள் அனைவரையும் அழைக்கிறாள்! 'தீக்குறளை சென்றோதோம்' (யாரைப் பற்றியும் புறம் பேச மாட்டோம்) என்ற ஒரு வரியே பள்ளியிலும் பணியிடத்திலும் அமைதியை உருவாக்கும் சிறந்த நெறி.",
        "commentary_en": "Andal's second verse is a timeless ethical pledge for any global citizen: rise early, keep life simple, never gossip ('tīk-kuṟaḷai sendrōdhōm'), and give cheerfully to those in need.",
        "recitation_note": "Recite the ethical vows clearly and cheerfully: 'seyyādha naseyyōm, tīkkuṟaḷai sendrōdhōm'.",
        "story_title": "கோள் சொல்லாத நாவும் உதவும் கரமும்",
        "story_source": "Andal Ethical Tradition",
        "story_paragraphs": [
            "பள்ளியில் நண்பர்களைப் பற்றித் தவறாகப் பேசாமல் அமைதியாக இருந்த மாணவியை அனைவரும் நம்பினர்.",
            "இனிமையான நாக்கும் பிறருக்கு உதவும் கரமுமே ஒரு மனிதனைப் பெருமைப்படுத்தும் என ஆண்டாள் இப்பாடலில் மிக அழகாகப் பாடுகிறாள்.",
        ],
        "story_moral": "யாரைப் பற்றியும் குறை பேசாமல், முடிந்த அளவு பிறருக்கு உதவுவதே சிறந்த விரதம்.",
        "activity": "Take Andal's 24-hour 'No-Gossip Challenge' and donate or share one helpful item with someone who needs it.",
        "parent_note": "Kids immediately grasp 'no backbiting'—this verse makes Tamil devotion immediately practical at school.",
    },
    {
        "title_ta": "திருப்பாவை (3): ஓங்கி உலகளந்த உத்தமன்",
        "title_en": "Thiruppavai v3: Ongi Ulagalandha",
        "original_lang": "ta",
        "original_script": (
            "ஓங்கி உலகளந்த உத்தமன் பேர்பாடி\n"
            "நாங்கள் நம் பாவைக்குச் சாற்றி நீராடினால்\n"
            "தீங்கின்றி நாடெல்லாம் திங்கள் மும்மாரிபெய்து\n"
            "ஓங்கு பெருஞ்செந்நெல் ஊடுகய லுகளப்\n"
            "பூங்குவளைப் போதில் பொறிவண்டு கண்படுப்பத்\n"
            "தேங்காதே புக்கிருந்து சீர்த்த முலைபற்றி\n"
            "வாங்கக் குடம்நிறைக்கும் வள்ளல் பெரும்பசுக்கள்\n"
            "நீங்காத செல்வம் நிறைந்தேலோ ரெம்பாவாய்."
        ),
        "translit": (
            "Ōṅgi ulagaḷandha uttaman pērpāḍi\n"
            "Nāṅgaḷ nam pāvaikkuc sāṟṟi nīrāḍināl\n"
            "Tīṅgindri nāḍellām tiṅgaḷ mummāri-peydhu\n"
            "Ōṅgu peruñ-sennel ūḍugaya lugaḷap\n"
            "Pūṅguvaḷaip pōdhil poṟivaṇḍu kaṇbaḍuppath\n"
            "Tēṅgādhē pukkirundhu sīrttha mulaipaṟṟi\n"
            "Vāṅgak kuḍam-niṟaikkum vaḷḷal perumpasukkaḷ\n"
            "Nīṅgādha selvam niṟaindhēlō rempāvāy."
        ),
        "source": "Thiruppavai, Verse 3 — Sri Andal (Nalayira Divya Prabandham, Public Domain)",
        "padavurai": "ஓங்கி உலகளந்த உத்தமன் (வளர்ந்து மூவுலகையும் அளந்த திரிவிக்ரமன் / உத்தமன்); தீங்கின்றி நாடெல்லாம் (தீமையின்றி நாடு முழுவதும்); திங்கள் மும்மாரி பெய்து (மாதம் மும்முறை நல்ல மழை பெய்து); பெருஞ்செந்நெல் (வளமான செந்நெல் பயிர்); வள்ளல் பெரும்பசுக்கள் (வள்ளல் போல் பால் தரும் பசுக்கள்); நீங்காத செல்வம் நிறைந்து (அழியாத நல்வளம் நிறைந்து).",
        "meaning_en": "When we sing the names of the Supreme Lord who grew tall and measured all the worlds (Vamana-Trivikrama), the entire land flourishes free from harm! Three timely rains fall every month, lush red paddy grows tall with fish leaping between the stalks, bees slumber inside blooming kuvalai flowers, and generous cows fill pails with milk—bringing unceasing prosperity to all!",
        "meaning_ta": "மூவுலகையும் உயர்ந்து அளந்த உத்தமனாகிய திரிவிக்ரமப் பெருமானின் திருநாமங்களைப் பாடி நாம் விரதம் இருந்தால், தீமையின்றி நாடு முழுவதும் மாதம் மும்முறை நல்ல மழை பெய்யும்! உயர்ந்த செந்நெல் வயல்களில் மீன்கள் துள்ளி விளையாடும்; நீலக் குவளை மலர்களில் வண்டுகள் உறங்கும்; வள்ளல் குணம் கொண்ட பசுக்கள் குடங்கள் நிறையப் பால் தரும் — அழியாத நல்வளம் எங்கும் நிறையும்!",
        "meaning_hi": "जब हम तीनों लोकों को नापने वाले उत्तम प्रभु (वामन-त्रिविक्रम) का नाम गाते हैं, तो सारा देश निर्विघ्न समृद्ध होता है! महीने में तीन बार समय पर वर्षा होती है, धान के लहलहाते खेतों में मछलियाँ खेलती हैं, फूलों में भौंरे सोते हैं और उदार गाएँ घड़े भर दूध देती हैं — इस प्रकार अटूट समृद्धि सर्वत्र फैलती है!",
        "meaning_te": "ముల్లోకాలను కొలిచిన ఉత్తమ ప్రభువు (వామన-త్రివిక్రమ) నామాన్ని పాడినపుడు దేశమంతా ఆపదలు లేకుండా సుభిక్షంగా ఉంటుంది! నెలకు మూడుసార్లు సకాలంలో వర్షాలు కురుస్తాయి, వరిపొలాల్లో చేపలు గంతులేస్తాయి, పూలలో తుమ్మెదలు విశ్రమిస్తాయి మరియు ఉదారమైన ఆవులు బిందెల నిండా పాలు ఇస్తాయి — అక్షయమైన సంపద అంతటా నిండుతుంది!",
        "wbw": [
            ("உலகளந்த உத்தமன்", "noble Lord who measured the worlds"),
            ("திங்கள் மும்மாரி", "three timely rains every month"),
            ("வள்ளல் பெரும்பசுக்கள்", "generous cows giving abundant milk"),
            ("நீங்காத செல்வம்", "enduring, unceasing prosperity"),
        ],
        "deity_context": "மழையும் பயிரும் இயற்கை வளமும் பெருக வேண்டும் என்ற உலக நலப் பிரார்த்தனையை",
        "theme_en": "ecological abundance and praying for everyone's prosperity",
        "theme_ta": "இயற்கை வளமும் உலக மக்கள் அனைவருக்கான நல்வாழ்வும்",
        "key_takeaway": "True prayer asks not only for ourselves—it asks for rains, harvests, healthy animals, and prosperity for the entire land!",
        "commentary_ta": "'தீங்கின்றி நாடெல்லாம் திங்கள் மும்மாரி பெய்து' — ஆண்டாள் தன் சொந்த நலனுக்காக அல்ல, மழை, நெல், மீன், வண்டு, பசு, என இயற்கை முழுவதின் நலத்திற்காகவும் நாட்டு மக்களின் செழுமைக்காகவும் பிரார்த்திக்கிறாள்!",
        "commentary_en": "Notice what Andal prays for: timely rain, healthy crops, leaping fish, peaceful bees, and well-fed cows. Her prayer is an ancient ecological hymn asking for balance across all of nature.",
        "recitation_note": "Recite with joyful richness, letting the lovely visual words 'ōṅgu peruñ-sennel' and 'vaḷḷal perumpasukkaḷ' shine.",
        "story_title": "வள்ளல் பசுக்களும் இயற்கைச் சமநிலையும்",
        "story_source": "Vamana Avatara & Sangam Ecology",
        "story_paragraphs": [
            "தனக்காக மட்டுமே கேட்காமல் ஊர் முழுவதும் மழையும் விளைச்சலும் செழிக்க வேண்டுமென வேண்டுபவர்களே உண்மையான பெரியவர்கள்.",
            "பசுக்களையும் மரங்களையும் நதிகளையும் போற்றுவது நமது பூமியைக் காக்கும் மிகப் பழமையான அறம்.",
        ],
        "story_moral": "எல்லா உயிர்களும் நாடும் செழிக்க வேண்டும் என்ற பரந்த மனதுடன் பிரார்த்திப்போம்.",
        "activity": "Water a houseplant or garden bed today and say a thank-you wish for rain and healthy farms worldwide.",
        "parent_note": "Link 'tingal mummari' (timely rains) to water conservation and caring for the Earth.",
    },
    {
        "title_ta": "திருப்பாவை (4): ஆழி மழைக்கண்ணா",
        "title_en": "Thiruppavai v4: Aazhi Mazhaik Kanna",
        "original_lang": "ta",
        "original_script": (
            "ஆழி மழைக்கண்ணா ஒன்றுநீ கைகரவேல்\n"
            "ஆழிஉள் புக்கு முகந்துகொ டார்த்தேறி\n"
            "ஊழி முதல்வன் உருவம்போல் மெய்கறுத்துப்\n"
            "பாழியந் தோளுடைப் பற்பநா பன்கையில்\n"
            "ஆழிபோல் மின்னி வலம்புரிபோல் நின்றதிர்ந்து\n"
            "தாழாதே சார்ங்கம் உதைத்த சரமழைபோல்\n"
            "வாழ உலகினில் பெய்திடாய் நாங்களும்\n"
            "மார்கழி நீராட மகிழ்ந்தேலோ ரெம்பாவாய்."
        ),
        "translit": (
            "Āzhi mazhaikkaṇṇā onṟunī kaigaravēl\n"
            "Āzhiyuḷ pukku mugandhuko ḍārtthēṟi\n"
            "Ūzhi mudhalvan uruvampōl meygaṟutthup\n"
            "Pāzhiyan tōḷuḍaip paṟpanā bankaiyil\n"
            "Āzhipōl minni valamburipōl nindradhirndhu\n"
            "Tāzhādhē sārṅgam udhaitttha saramazhaipōl\n"
            "Vāzha ulaginil peydhidāy nāṅgaḷum\n"
            "Mārgazhi nīrāḍa magizhndhēlō rempāvāy."
        ),
        "source": "Thiruppavai, Verse 4 — Sri Andal (Nalayira Divya Prabandham, Public Domain)",
        "padavurai": "ஆழி மழைக்கண்ணா (கடல் போன்ற கருணை கொண்ட மழைக்கண்ணனே/வருணனே); ஒன்று நீ கைகரவேல் (எதையும் ஒளித்து வைக்காமல் தாராளமாகப் பொழிவாயாக); ஆழியுள் புக்கு (கடலில் புகுந்து நீரை முகந்து); ஊழி முதல்வன் உருவம் போல் (ஆதிப் பரம்பொருளின் கார்மேக நிறம் போல்); ஆழிபோல் மின்னி (சக்கரம் போல் மின்னலிட்டு); வலம்புரிபோல் அதிர்ந்து (சங்கு போல் இடி முழங்கி); வாழ உலகினில் பெய்திடாய் (உலகம் வாழ மழையைப் பொழிவாயாக).",
        "meaning_en": "O Lord of the rain-clouds, do not hold back anything! Enter the deep ocean, drink up the waters, roar upward, darken like the Primal Lord's rain-cloud form, flash with lightning like Padmanabha's discus, thunder like His Panchajanya conch, and without delay pour rain like arrows from His Sarnga bow—so the whole world may thrive and we may bathe joyfully in Margazhi!",
        "meaning_ta": "ஆழ்கடல் போன்ற கருணை கொண்ட மழைத்தேவனே, எதையும் ஒளித்து வைக்காமல் தாராளமாக வழங்கு! கடலில் புகுந்து நீரை முகந்து, வானத்தில் எழுந்து, ஆதி நாராயணனின் மேக வண்ணம் போல் கருமை கொண்டு, சக்கரம் போல் மின்னலிட்டு, வலம்புரிச் சங்கு போல் இடி முழங்கி, சார்ங்கம் வில்லிலிருந்து புறப்படும் அம்புகளைப் போல் தயங்காமல் மழை பொழிவாயாக — உலகம் செழிக்க, நாங்களும் மார்கழி நீராட மகிழ்வோம்!",
        "meaning_hi": "हे वर्षा के स्वामी! कुछ भी न छिपाकर उदारता से बरसो! गहरे समुद्र से जल भरकर आकाश में चढ़ो, आदि प्रभु के मेघवर्ण रूप की भाँति श्याम हो जाओ, सुदर्शन चक्र जैसी बिजली चमकाओ, पांचजन्य शंख जैसी गर्जना करो और शार्ङ्ग धनुष के बाणों की तरह तुरंत वर्षा करो — ताकि सारा जगत जीवित व प्रसन्न रहे!",
        "meaning_te": "ఓ వానదేవా! ఏదీ దాచుకోకుండా ఉదారంగా కురియుము! సముద్రం నుండి నీటిని గ్రహించి ఆకాశానికి ఎగసి, ఆది నారాయణుని మేఘవర్ణం వలె నల్లబడి, సుదర్శన చక్రం వలె మెరిసి, పాంచజన్య శంఖం వలె గర్జించి, శార్ङ्ग ధనుస్సు నుండి వెలువడే బాణాల వలె తక్షణం వర్షాన్ని కురిపించు — లోకమంతా సుఖంగా జీవించుగాక!",
        "wbw": [
            ("ஆழி மழைக்கண்ணா", "Lord of the rain-clouds"),
            ("கைகரவேல்", "do not hold back / be generous"),
            ("ஆழிபோல் மின்னி", "flashing like the sacred discus"),
            ("வலம்புரிபோல் அதிர்ந்து", "thundering like the conch"),
        ],
        "deity_context": "மழை மேகத்தைப் பார்த்தாலும் இறைவனின் திருவருளைக் காணும் ஆண்டாளின் கவிதைப் பார்வையை",
        "theme_en": "seeing the Divine in nature's water cycle",
        "theme_ta": "இயற்கையின் மழைச் சுழற்சியில் இறைவனைக் காணுதல்",
        "key_takeaway": "Andal describes evaporation, clouds, lightning, thunder, and rain—seeing every drop as generous divine grace!",
        "commentary_ta": "இது ஒரு அறிவியல்–கவிதை அதிசயம்! கடல் நீர் ஆவியாகி மேகமாதல், மின்னல், இடி, மழை பொழிதல் ஆகிய நீர் சுழற்சியைப் பத்மநாபனின் சங்கு–சக்கரம்–சார்ங்க வில் உவமைகளுடன் ஆண்டாள் அழகாகப் பாடுகிறாள்.",
        "commentary_en": "Kids studying the water cycle love this verse: ocean water rises, clouds gather, lightning flashes, thunder booms, and rain pours—all painted as Vishnu's cosmic generosity! 'Kai-karavēl' means: never hold back kindness.",
        "recitation_note": "Build dramatic joy gently—whisper 'mugandhu' and brighten cleanly on 'āzhipōl minni valamburipōl nindradhirndhu'.",
        "story_title": "மழை மேகமும் விஞ்ஞானக் கவிதையும்",
        "story_source": "Tamil Science & Bhakti Heritage",
        "story_paragraphs": [
            "பள்ளியில் நீர் சுழற்சி (Water Cycle) படித்த ஒரு மாணவன், வீட்டில் தன் பாட்டி 'ஆழி மழைக்கண்ணா' பாடுவதைக் கேட்டு வியந்தான்.",
            "கடலிலிருந்து நீர் முகந்து மேகமாகி மழையாகப் பொழியும் அதே அறிவியல் உண்மையை ஆண்டாள் ஆயிரம் ஆண்டுகளுக்கு முன்பே அழகிய தமிழ் பாடலாகப் பாடியுள்ளார்!",
        ],
        "story_moral": "அறிவியலும் பக்தியும் இயற்கையின் அழகை ஒன்றாகவே கொண்டாடுகின்றன.",
        "activity": "Draw the 4 steps of the water cycle (Ocean → Cloud → Lightning/Thunder → Rain) and match each with Andal's Tamil phrase.",
        "parent_note": "Highlight 'kaigaravēl' (don't hold back)—when you have something good to share, share it wholeheartedly.",
    },
    {
        "title_ta": "திருப்பாவை (29): சிற்றஞ் சிறுகாலே",
        "title_en": "Thiruppavai v29: Chitram Chiru Kaale",
        "original_lang": "ta",
        "original_script": (
            "சிற்றஞ் சிறுகாலே வந்துன்னைச் சேவித்துஉன்\n"
            "பொற்றா மரைஅடியே போற்றும் பொருள்கேளாய்\n"
            "பெற்றம்மேய்த் துண்ணும் குலத்திற் பிறந்துநீ\n"
            "குற்றேவல் எங்களைக் கொள்ளாமல் போகாது\n"
            "இற்றைப் பறைகொள்வான் அன்றுகாண் கோவிந்தா\n"
            "எற்றைக்கும் ஏழேழ் பிறவிக்கும் உன்தன்னோடு\n"
            "உற்றோமே ஆவோம் உனக்கே நாம் ஆட்செய்வோம்\n"
            "மற்றைநம் காமங்கள் மாற்றேலோ ரெம்பாவாய்."
        ),
        "translit": (
            "Siṟṟañ siṟugālē vandhunnais sēvitthu-un\n"
            "Poṟṟā maraiyaḍiyē pōṟṟum poruḷkēḷāy\n"
            "Peṟṟammēyt thuṇṇum kulatthiṟ piṟandhunī\n"
            "Kuṟṟēval eṅgaḷaik koḷḷāmal pōgādhu\n"
            "Iṟṟaip paṟaikoḷvān anṟugāṇ gōvindhā\n"
            "Eṟṟaikkum ēzhēzh piṟavikkum undhannōḍu\n"
            "Uṟṟōmē āvōm unakkē nām āṭseyvōm\n"
            "Maṟṟainam kāmangaḷ māṟṟēlō rempāvāy."
        ),
        "source": "Thiruppavai, Verse 29 — Sri Andal (Nalayira Divya Prabandham, Public Domain)",
        "padavurai": "சிற்றஞ் சிறுகாலே (அதிகாலையிலேயே); பொற்றாமரை அடியே போற்றும் (பொன் போன்ற தாமரைப் பாதங்களைப் போற்றும்); இற்றைப் பறை கொள்வான் அன்று காண் (இன்றைய சிறு பலனை மட்டுமே கேட்க வரவில்லை); கோவிந்தா (கோவிந்தனே); எற்றைக்கும் ஏழேழ் பிறவிக்கும் (எக்காலத்திலும், ஏழேழ் பிறவிகளிலும்); உனக்கே நாம் ஆட்செய்வோம் (உனக்கே தொண்டு செய்வோம்); மற்றை நம் காமங்கள் மாற்று (வேறு சுயநல ஆசைகளை மாற்றி அருள்வாயாக).",
        "meaning_en": "Hear why we came so early at dawn to praise Your golden lotus feet, O Govinda! Born among simple cowherds, You cannot refuse our humble loving service. We have not come merely for today's small drum or gift! Forever and through countless lifetimes, may we remain deeply connected to You and serve You alone—please transform all our other selfish desires!",
        "meaning_ta": "கோவிந்தா! அதிகாலையிலேயே வந்து உன் பொற்றாமரைப் பாதங்களை நாங்கள் போற்றும் நோக்கத்தைக் கேள்: இன்றைய சிறு பலனை மட்டும் பெறுவதற்காக வரவில்லை! எக்காலத்திலும், ஏழேழ் பிறவிகளிலும் உன்னோடு என்றும் பிரியாத உறவாக இருந்து உனக்கே அன்புத் தொண்டு செய்வோம்; எங்களின் பிற சுயநல ஆசைகளை மாற்றி அருள்வாயாக!",
        "meaning_hi": "हे गोविन्द! सुनो हम इस अत्यंत प्रातःकाल तुम्हारे स्वर्ण चरणकमलों की वंदना किस उद्देश्य से करने आए हैं: हम केवल आज का कोई छोटा फल लेने नहीं आए! सदा और अनेक जन्मों तक हम तुमसे जुड़े रहें और तुम्हारी ही निष्काम सेवा करें — हमारी अन्य स्वार्थी इच्छाओं को तुम शुद्ध कर दो!",
        "meaning_te": "ఓ గోవిందా! ఈ అతి ప్రాతఃకాలంలో వచ్చి నీ బంగారు పాదపద్మాలను మేము ఎందుకు స్తుతిస్తున్నామో వినుము: మేము కేవలం ఈనాటి చిన్న ఫలం కోసమే రాలేదు! ఎల్లప్పుడూ, ఏడేడు జన్మలకూ నీతోనే సంబంధం కలిగి ఉండి నీకే సేవ చేస్తాము — మా ఇతర స్వార్థ కోరికలను మార్చి అనుగ్రహించు!",
        "wbw": [
            ("சிற்றஞ் சிறுகாலே", "very early at dawn"),
            ("ஏழேழ் பிறவிக்கும்", "for seven-times-seven lifetimes (forever)"),
            ("உனக்கே நாம் ஆட்செய்வோம்", "we will lovingly serve You alone"),
            ("மற்றை நம் காமங்கள் மாற்று", "transform all other selfish desires"),
        ],
        "deity_context": "தன்னலமற்ற அன்பையும் தொண்டையும் மட்டுமே கோரும் ஆண்டாளின் சிகரப் பாடலை",
        "theme_en": "selfless love and service over small rewards",
        "theme_ta": "சிறு பலனைத் தாண்டிய தன்னலமற்ற அன்பும் தொண்டும்",
        "key_takeaway": "This is the heart of Thiruppavai: true devotion asks for lasting love and service, not just temporary favors.",
        "commentary_ta": "'சிற்றஞ் சிறுகாலே' பாடலைத் திருப்பாவையின் மணிமகுடம் என்பர் பெரியோர்கள். நாம் இறைவனிடம் பொருட்களைக் கேட்பதை விட, அவனோடு என்றும் இணைந்திருக்கும் தூய அன்பையும் தொண்டு மனப்பான்மையையும் வேண்டுவதே உயர்ந்த பக்தி.",
        "commentary_en": "Revered by scholars as the crown jewel of all 30 Thiruppavai verses, v29 transforms prayer from 'Give me this toy/reward' into 'Keep us close to goodness forever and transform our selfish wishes.'",
        "recitation_note": "Slow down warmly on 'eṟṟaikkum ēzhēzh piṟavikkum undhannōḍu uṟṟōmē āvōm'.",
        "story_title": "பரிசை விட நட்பே உயர்ந்தது",
        "story_source": "Bhakti Essence Parable",
        "story_paragraphs": [
            "ஒரு அரசன் தன் அன்பு நண்பனிடம் 'உனக்கு என்ன பரிசு வேண்டும்?' எனக் கேட்டான். நண்பன் 'எனக்கு எந்தப் பரிசும் வேண்டாம், உன் நட்பு எப்போதும் இருந்தால் போதும்!' என்றான்.",
            "அதேபோலவே ஆண்டாளும் கோவிந்தனிடம் சிறு பரிசுகளை விட என்றும் நீங்காத அன்பையும் தொண்டையுமே கேட்டாள்.",
        ],
        "story_moral": "தூய அன்பே எல்லாப் பரிசுகளையும் விட மிகப் பெரிய செல்வம்.",
        "activity": "Write down one selfless wish you have for your family or community—without asking for anything for yourself today.",
        "parent_note": "Explain 'kāmangaḷ mātṟu' simply as helping our wishes grow kinder and less selfish.",
    },
    {
        "title_ta": "திருப்பாவை (30): வங்கக் கடல்கடைந்த",
        "title_en": "Thiruppavai v30: Vanga Kadal Kadaindha",
        "original_lang": "ta",
        "original_script": (
            "வங்கக் கடல்கடைந்த மாதவனைக் கேசவனைத்\n"
            "திங்கள் திருமுகத்துச் சேயிழையார் சென்றிறைஞ்சி\n"
            "அங்கப் பறைகொண்ட ஆற்றை அணிபுதுவைப்\n"
            "பைங்கமலத் தண்தெரியல் பட்டர்பிரான் கோதைசொன்ன\n"
            "சங்கத் தமிழ்மாலை முப்பதும் தப்பாமே\n"
            "இங்கிப் பரிசுரைப்பார் ஈரிரண்டு மால்வரைத்தோள்\n"
            "செங்கண் திருமுகத்துச் செல்வத் திருமாலால்\n"
            "எங்கும் திருவருள் பெற்றுஇன்புறுவ ரெம்பாவாய்."
        ),
        "translit": (
            "Vaṅgak kaḍal-kaḍaindha mādhavanaik kēsavanait\n"
            "Tiṅgaḷ tirumugatthuc sēyizhaiyār sendṟiṟaiñji\n"
            "Aṅgap paṟaikoṇḍa āṟṟai aṇipudhuvaip\n"
            "Paiṅgamalat thaṇdheriyal paṭṭarpirān kōdhaisonna\n"
            "Saṅgat thamizhmālai muppadhum tappāmē\n"
            "Iṅgip parisu-raippār īriraṇḍu mālvaraittōḷ\n"
            "Seṅgaṇ tirumugatthuc selvat thirumālāl\n"
            "Eṅgum tiruvaruḷ peṟṟuinbuṟuva rempāvāy."
        ),
        "source": "Thiruppavai, Verse 30 (Phalasruti) — Sri Andal (Nalayira Divya Prabandham, Public Domain)",
        "padavurai": "வங்கக் கடல்கடைந்த (பாற்கடலைக் கடைந்த); மாதவனைக் கேசவனை (திருமகளைக் கொண்ட மாதவனை); அணிபுதுவை (அழகிய ஸ்ரீவில்லிபுத்தூர்); பட்டர்பிரான் கோதை (பெரியாழ்வாரின் மகள் கோதை/ஆண்டாள்); சங்கத் தமிழ்மாலை முப்பதும் (30 பாடல்கள் கொண்ட சங்கத் தமிழ் மாலை); தப்பாமே உரைப்பார் (குறைவின்றி ஓதுபவர்); எங்கும் திருவருள் பெற்று இன்புறுவர் (எல்லா இடங்களிலும் இறைஅருள் பெற்று மகிழ்வர்).",
        "meaning_en": "This garland of thirty classic Sangam-Tamil verses—sung by Kodhai (Andal), daughter of Periyazhwar (Bhattapiran) of lovely Srivilliputhur—recounts how the moon-faced maidens worshipped Madhava-Keshava who churned the great ocean. Whoever recites these thirty verses faithfully receives the abundant grace of lotus-eyed Thirumal everywhere and rejoices forever!",
        "meaning_ta": "அலைகள் நிறைந்த பாற்கடலைக் கடைந்த மாதவனை, கேசவனை, திங்கள் போன்ற முகம் கொண்ட தோழியர் சென்று வணங்கி அருள் பெற்றதைப் பற்றி, அழகிய ஸ்ரீவில்லிபுத்தூர் பெரியாழ்வாரின் திருமகளான கோதை (ஆண்டாள்) அருளிய இம்மூப்பது பாடல்கள் கொண்ட சங்கத் தமிழ் மாலையைக் குறைவின்றி ஓதுபவர்கள், எங்கும் திருமாலின் திருவருளைப் பெற்று எப்போதும் இன்பமாக வாழ்வார்கள்!",
        "meaning_hi": "समुद्र-मंथन करने वाले माधव-केशव की आराधना का यह वर्णन, सुंदर श्रीविल्लीपुत्तूर के पेरियाळवार की पुत्री कोदै (आण्डाळ) द्वारा रचित तीस तमिल गीतों की माला है। जो इसे श्रद्धापूर्वक गाते हैं, वे सर्वत्र श्री तिरुमाल की कृपा प्राप्त कर आनंदमय जीवन जीते हैं!",
        "meaning_te": "పాలసముద్రాన్ని మథించిన మాధవ-కేశవుని ఆరాధనను వర్ణిస్తూ, శ్రీవిల్లిపుత్తూరు పెరియాళ్వార్ కుమార్తె గోద (ఆండాళ్) రచించిన ఈ ముప్పై తమిళ గీతాల మాలను భక్తితో పఠించేవారు అంతటా శ్రీ తిరుమాలి కృపను పొంది ఆనందిస్తారు!",
        "wbw": [
            ("பட்டர்பிரான் கோதை", "Kodhai (Andal), daughter of Periyazhwar"),
            ("சங்கத் தமிழ்மாலை முப்பதும்", "garland of thirty classic Tamil verses"),
            ("தப்பாமே", "faithfully, without omission"),
            ("எங்கும் திருவருள் பெற்று", "receiving grace everywhere"),
        ],
        "deity_context": "ஆண்டாள் அருளிய முப்பது திருப்பாவை பாடல்களின் நிறைவுப் பலனைக் கூறும்",
        "theme_en": "grace that follows you everywhere in the world",
        "theme_ta": "உலகின் எந்தப் பகுதியிலும் துணையாக நிற்கும் திருவருள்",
        "key_takeaway": "'Engum tiruvarul petru inburuvar'—wherever in the world you live, sincere prayer surrounds you with grace and joy.",
        "commentary_ta": "'எங்கும் திருவருள் பெற்று இன்புறுவர்' என்பது வெளிநாட்டில் வாழும் அனைத்து இந்தியக் குடும்பங்களுக்கும் மிக அழகான ஆசீர்வாதம். நாம் எந்த நாட்டில் வாழ்ந்தாலும் இறைவனின் கருணை நம்மை எப்போதும் மகிழ்விக்கும்.",
        "commentary_en": "Notice the promise of the closing line: 'eṅgum tiruvaruḷ peṟṟu inbuṟuvar'—grace and joy *everywhere*. Whether in Chennai, London, Toronto, or Singapore, the melody of Andal's Tamil garland brings home right to your heart.",
        "recitation_note": "Recite proudly and joyfully, noticing Andal's signature naming her father Periyazhwar and hometown Srivilliputhur.",
        "story_title": "ஆண்டாளின் தமிழ் மாலை",
        "story_source": "Divya Prabandham Tradition",
        "story_paragraphs": [
            "தனது பாடலை நிறைவு செய்யும்போது, ஆண்டாள் தன்னைப் பாசத்தோடு வளர்த்த தந்தை பட்டர்பிரானையும் (பெரியாழ்வார்) தன் ஊரான ஸ்ரீவில்லிபுத்தூரையும் நன்றியுடன் நினைவுகூர்ந்தார்.",
            "பெற்றோரையும் பிறந்த ஊரையும் மதித்துப் பேசுவதே பண்பாட்டின் அழகான அடையாளம்.",
        ],
        "story_moral": "நாம் எவ்வளவு உயர்ந்தாலும் நம் பெற்றோரையும் வேர்களையும் நன்றியுடன் நினைப்போம்.",
        "activity": "Say aloud the name of your parents, grandparents, and ancestral hometown/city with gratitude after chanting v30.",
        "parent_note": "Encourage children to share one favorite memory about their grandparents' home or tradition.",
    },
    {
        "title_ta": "திருப்பல்லாண்டு (1): பல்லாண்டு பல்லாண்டு",
        "title_en": "Thiruppallandu v1: Pallandu Pallandu",
        "original_lang": "ta",
        "original_script": (
            "பல்லாண்டு பல்லாண்டு பல்லாயிரத்தாண்டு\n"
            "பலகோடி நூறாயிரம்\n"
            "மல்லாண்ட திண்தோள் மணிவண்ணா உன்\n"
            "சேவடி செவ்வி திருக்காப்பு."
        ),
        "translit": (
            "Pallāṇḍu pallāṇḍu pallāyiratthāṇḍu\n"
            "Palakōḍi nūṟāyiram\n"
            "Mallāṇḍa tiṇḍōḷ maṇivaṇṇā un\n"
            "Sēvaḍi sevvi tirukkāppu."
        ),
        "source": "Thiruppallandu, Verse 1 — Sri Periyazhwar (Nalayira Divya Prabandham, Public Domain)",
        "padavurai": "பல்லாண்டு (பல ஆண்டுகள்); பல்லாயிரத்தாண்டு (பல்லாயிரம் ஆண்டுகள்); பலகோடி நூறாயிரம் (பல கோடி நூறாயிரம் ஆண்டுகள்); மல்லாண்ட திண்தோள் மணிவண்ணா (வலிமையான தோள்களுடைய நீலமணி வண்ணனே); உன் சேவடி செவ்வி (உன் அழகிய செந்தாமரைத் திருவடிகளுக்கு); திருக்காப்பு (என்றும் மங்களக் காப்பு / வாழ்த்து).",
        "meaning_en": "For many years, for many years, for many thousands of years, for many crores and hundreds of thousands of years—O gem-hued Lord with strong shoulders, may Your graceful rosy feet be forever blessed and protected!",
        "meaning_ta": "பல ஆண்டுகள், பல்லாயிரம் ஆண்டுகள், பல கோடி நூறாயிரம் ஆண்டுகள் — வலிமையான தோள்களை உடைய நீலமணி வண்ணனே! உன் அழகிய செந்தாமரைத் திருவடிகளுக்கு என்றும் மங்களமும் நலமும் நிலைத்திருக்கட்டும்!",
        "meaning_hi": "अनेक वर्षों तक, अनेक हजार वर्षों तक, अनेक करोड़ और लाख वर्षों तक — हे बलशाली भुजाओं वाले नीलमणि-वर्णी प्रभु! आपके सुंदर पावन चरणों की सदैव मंगल-रक्षा हो!",
        "meaning_te": "ఎన్నో ఏళ్లు, ఎన్నో వేల ఏళ్లు, ఎన్నో కోట్ల లక్షల ఏళ్లు — బలమైన భుజాలు కల నీలమణి వర్ణుడా! నీ అందమైన పాదాలకు ఎల్లప్పుడూ మంగళకరమైన రక్షణ కలుగుగాక!",
        "wbw": [
            ("பல்லாண்டு பல்லாண்டு", "for many, many years"),
            ("மணிவண்ணா", "O gem-hued Lord (Vishnu/Krishna)"),
            ("சேவடி", "sacred rosy feet"),
            ("திருக்காப்பு", "auspicious blessing & protection"),
        ],
        "deity_context": "இறைவனிடம் வரம் கேட்பதற்குப் பதிலாக, இறைவனுக்கே வாழ்த்துப் பாடும் பெரியாழ்வாரின் அன்பை",
        "theme_en": "pure unconditional love and blessing others",
        "theme_ta": "எந்த எதிர்பார்ப்பும் இல்லாத தூய அன்பும் வாழ்த்தும்",
        "key_takeaway": "Periyazhwar's love is so pure that instead of asking God for gifts, he simply wishes God well forever ('Pallandu!')",
        "commentary_ta": "நாலாயிர திவ்யப் பிரபந்தத்தின் தொடக்கப் பாடலான இது, ஒரு அழகான தாயன்புக் காட்சியைக் காட்டுகிறது: பெரியாழ்வார் இறைவனை ஒரு குழந்தை போல் நேசித்து, 'பல்லாண்டு பல்லாண்டு' என்று மங்கள வாழ்த்துப் பாடுகிறார்!",
        "commentary_en": "What an unforgettable way to close Level 2! The entire 4,000-verse Divya Prabandham opens not with a shopping list of requests, but with pure unconditional love wishing the Beloved well for millions of years.",
        "recitation_note": "Sing warmly and joyfully—families love ending gatherings with 'Pallandu, pallandu!'",
        "story_title": "இறைவனுக்கே வாழ்த்துப் பாடிய பெரியாழ்வார்",
        "story_source": "Divya Prabandham — Madurai Tradition",
        "story_paragraphs": [
            "மதுரையில் பெரியாழ்வார் பகவான் கருட வாகனத்தில் எழுந்தருளியதைக் கண்டபோது, 'இவ்வளவு அழகான பெருமானுக்குக் கண் திருஷ்டி பட்டுவிடக் கூடாதே!' என்று தாய்மையன்போடு துடித்தார்.",
            "உடனே தனது யானையின் மணி ஓசையைத் தாளமாகக் கொண்டு 'பல்லாண்டு பல்லாண்டு' என்று மங்கள வாழ்த்துப் பாடினார்; அதுவே இன்றும் அனைத்துப் பெருமாள் கோயில்களின் முதல் பாடலாக ஒலிக்கிறது!",
        ],
        "story_moral": "எந்த எதிர்பார்ப்பும் இல்லாமல் பிறரை வாழ்த்தும் அன்பே மிக உயர்ந்த அன்பு.",
        "activity": "End your family chanting session tonight by smiling at everyone and wishing them 'Pallāṇḍu!' (long, blessed, happy years).",
        "parent_note": "Celebrate finishing all 49 lessons of Book 822! Your family is now ready to explore Level 3: Temple Pathigams & Wisdom Ashtakams.",
    },
]



def build_book() -> dict[str, Any]:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    meta = next(b for b in manifest["books"] if b["key"] == "822")

    chapters: list[dict[str, Any]] = []
    for ch_meta in meta["chapters"]:
        cnum = str(ch_meta["num"])
        intro_ta, outcomes, neri_badge = CHAPTER_INTROS[cnum]
        hero_img, _ = CH_IMAGES[cnum]
        raw_lessons = CHAPTER_DATA[cnum]
        assert len(raw_lessons) == 7, f"Ch{cnum} expected 7 lessons, got {len(raw_lessons)}"

        lessons = [make_lesson(cnum, i, item) for i, item in enumerate(raw_lessons, 1)]
        chapters.append(
            {
                "num": cnum,
                "ch_num": cnum,
                "neri_badge": neri_badge,
                "title_ta": ch_meta["title_ta"],
                "title_en": ch_meta["title_en"],
                "title_hi": ch_meta["title_hi"],
                "title_te": ch_meta["title_te"],
                "hero_image": hero_img,
                "intro": intro_ta,
                "learning_outcomes": outcomes,
                "lessons": lessons,
            }
        )

    book: dict[str, Any] = {
        "key": "822",
        "grade": "NRI-L2",
        "book_num": meta["book_num"],
        "level": meta["level"],
        "slug": meta["slug"],
        "series": meta["series_en"],
        "seriesId": meta["series_id"],
        "series_id": meta["series_id"],
        "series_ta": meta["series_ta"],
        "short_en": meta["short_en"],
        "isVedic": True,
        "tier": meta["tier"],
        "tier_ta": meta["tier_ta"],
        "title_ta": meta["title_ta"],
        "title_en": meta["title_en"],
        "title_hi": meta["title_hi"],
        "title_te": meta["title_te"],
        "subtitle_en": meta["subtitle_en"],
        "subtitle_ta": meta["subtitle_ta"],
        "subtitle_hi": meta["subtitle_hi"],
        "subtitle_te": meta["subtitle_te"],
        "course_tier": meta["course_tier"],
        "stage_ta": f"{meta['series_ta']} — {meta['wing_badge']}",
        "wing_badge": meta["wing_badge"],
        "sources_line": meta["sources_line"],
        "cover_image": meta["cover_image"],
        "layout_standard": manifest["layout_standard"],
        "curriculum_profile": {
            "audience": meta["course_tier"],
            "mode": "Left: Original Script (Devanagari / Tamil) + Transliteration | Right: 4-Language Meaning + Stories & Practice",
            "edition": "NRI 5-Level Chanting Series (Level 2 of 5 · Book 822)",
        },
        "chapters": chapters,
    }
    return book


def main() -> None:
    book = build_book()
    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(book, ensure_ascii=False, indent=2) + "\n"

    low = text.lower()
    for phrase in BANNED_PHRASES:
        if phrase.lower() in low:
            raise SystemExit(f"FATAL: Banned phrase found: {phrase!r}")

    OUT_PATH.write_text(text, encoding="utf-8")
    print(f"Wrote {OUT_PATH} ({OUT_PATH.stat().st_size // 1024} KB)")


if __name__ == "__main__":
    main()
