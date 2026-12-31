#!/usr/bin/env python3
"""Apply authentic meaning-based book titles across EN, HI, and TE (ZERO Tamil transliterations)
to every single book (82 books: A, B, C, 1..79) across:
  1. data/catalog.json (title_en, title_hi, title_te, short_en, short_hi, short_te)
  2. data/i18n/hi_books.json & data/i18n/te_books.json
  3. data/diagrams/book_*.json (English static Draw.io specs)
  4. data/diagrams_i18n/book_*.json (4-language live Vector Scroll Atlas specs)
"""

from __future__ import annotations

import json
import re
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")

# Canonical meaning-based book names (Tamil is the source; EN/HI/TE convey its exact meaning, never transliterating -iyal)
BOOK_MEANINGS: dict[str, dict[str, str]] = {
    "A":  {"ta": "வேத எழுத்துகள்", "en": "Vedic Alphabets", "hi": "वैदिक वर्णमाला", "te": "వేద వర్ణమాల"},
    "B":  {"ta": "எழுத்தியல்", "en": "Science of Letters", "hi": "अक्षर विज्ञान", "te": "అక్షర శాస్త్రం"},
    "C":  {"ta": "எண்ணியல்", "en": "Science of Numbers", "hi": "संख्या विज्ञान", "te": "సంఖ్యా శాస్త్రం"},
    "1":  {"ta": "பண்பியல்", "en": "Character & Virtue", "hi": "सद्गुण शास्त्र", "te": "సద్గుణ శాస్త్రం"},
    "2":  {"ta": "குணவியல்", "en": "Nature & Temperament", "hi": "गुण विज्ञान", "te": "గుణ శాస్త్రం"},
    "3":  {"ta": "கன்மவியல்", "en": "Science of Karma", "hi": "कर्म विज्ञान", "te": "కర్మ శాస్త్రం"},
    "4":  {"ta": "தன்மவியல்", "en": "Science of Dharma", "hi": "धर्म शास्त्र", "te": "ధర్మ శాస్త్రం"},
    "5":  {"ta": "அண்டவியல்", "en": "Cosmology", "hi": "ब्रह्माण्ड विज्ञान", "te": "విశ్వశాస్త్రం"},
    "6":  {"ta": "பக்தியியல்", "en": "Science of Devotion", "hi": "भक्ति शास्त्र", "te": "భక్తి శాస్త్రం"},
    "7":  {"ta": "வாழ்வியல்", "en": "Art of Living", "hi": "जीवन शास्त्र", "te": "జీవన శాస్త్రం"},
    "8":  {"ta": "பொருளியல்", "en": "Economics & Prosperity", "hi": "अर्थशास्त्र", "te": "అర్థశాస్త్రం"},
    "9":  {"ta": "இன்பவியல்", "en": "Aesthetics & Sacred Joy", "hi": "रस एवं आनन्द शास्त्र", "te": "ఆనంద రస శాస్త్రం"},
    "10": {"ta": "மெய்யியல்", "en": "Philosophy of Truth", "hi": "तत्त्वदर्शन", "te": "తత్త్వశాస్త్రం"},
    "11": {"ta": "ஞானவியல்", "en": "Supreme Wisdom", "hi": "ज्ञान विज्ञान", "te": "జ్ఞాన శాస్త్రం"},
    "12": {"ta": "யோகவியல்", "en": "Science of Yoga", "hi": "योग विज्ञान", "te": "యోగ శాస్త్రం"},
    "13": {"ta": "சூத்திரவியல்", "en": "Aphorisms & Logic", "hi": "सूत्र एवं न्याय शास्त्र", "te": "సూత్ర న్యాయ శాస్త్రం"},
    "14": {"ta": "வேதாங்கவியல்", "en": "Vedic Limbs & Sciences", "hi": "वेदांग विज्ञान", "te": "వేదాంగ శాస్త్రం"},
    "15": {"ta": "இராமாயணவியல்", "en": "Ramayana Studies", "hi": "रामायण विमर्श", "te": "రామాయణ శాస్త్రం"},
    "16": {"ta": "பாரதவியல்", "en": "Mahabharata Studies", "hi": "महाभारत विमर्श", "te": "మహాభారత శాస్త్రం"},
    "17": {"ta": "இலக்கணவியல்", "en": "Grammar & Poetics", "hi": "व्याकरण एवं काव्यशास्त्र", "te": "వ్యాకరణ కావ్య శాస్త్రం"},
    "18": {"ta": "சாத்திரவியல்", "en": "Sacred Treatises", "hi": "शास्त्र विज्ञान", "te": "శాస్త్ర విజ్ఞానం"},
    "19": {"ta": "வேதமந்திரவியல்", "en": "Vedic Hymns & Mantras", "hi": "वेदमन्त्र विज्ञान", "te": "వేదమంత్ర శాస్త్రం"},
    "20": {"ta": "ஆகமவியல்", "en": "Temple Agamas", "hi": "आगम शास्त्र", "te": "ఆగమ శాస్త్రం"},
    "21": {"ta": "பாடியவியல்", "en": "Scriptural Commentaries", "hi": "भाष्य विज्ञान", "te": "భాష్య శాస్త్రం"},
    "22": {"ta": "உபவேதவியல்", "en": "Applied Vedic Sciences", "hi": "उपवेद विज्ञान", "te": "ఉపవేద శాస్త్రం"},
    "23": {"ta": "புராண-வாசிஷ்டவியல்", "en": "Puranas & Yoga Vasishtha", "hi": "पुराण एवं योगवासिष्ठ", "te": "పురాణ యోగవాసిష్ఠ శాస్త్రం"},
    "24": {"ta": "மடாலய-மரபியல்", "en": "Monastic Traditions", "hi": "मठ एवं सम्प्रदाय परम्परा", "te": "మఠ సంప్రదాయ శాస్త్రం"},
    "25": {"ta": "வாத-சாத்திர ஆய்வு", "en": "Philosophical Debate Research", "hi": "वाद-शास्त्र शोध", "te": "వాద-శాస్త్ర పరిశోధన"},
    "26": {"ta": "ஓலைச்சுவடியியல் & உரைமரபு", "en": "Manuscriptology & Commentaries", "hi": "पाण्डुलिपि एवं टीका परम्परा", "te": "తాళపత్ర గ్రంథ పరిశోధన"},
    "27": {"ta": "சமரச-சம்பிரதாய ஆய்வு", "en": "Comparative Traditions Research", "hi": "समरस सम्प्रदाय शोध", "te": "సమరస సంప్రదాయ పరిశోధన"},
    "28": {"ta": "கோயில்-ஆகம-தர்ம ஆய்வு", "en": "Temple Architecture & Heritage Research", "hi": "मन्दिर आगम एवं धर्म शोध", "te": "ఆలయ ఆగమ ధర్మ పరిశోధన"},
    "29": {"ta": "ஆகமவியல் (28 சைவ ஆகமங்கள்)", "en": "Twenty-Eight Shaiva Agamas", "hi": "अट्ठाईस शैव आगम", "te": "ఇరవై ఎనిమిది శైవ ఆగమాలు"},
    "30": {"ta": "சாத்திரவியல்", "en": "Vedic Shastra Encyclopedia", "hi": "समग्र शास्त्र कोष", "te": "సమగ్ర శాస్త్ర విజ్ఞానం"},
    "31": {"ta": "சூத்திரவியல்", "en": "Master Sutra Corpus", "hi": "बृहत् सूत्र संहिता", "te": "మహా సూత్ర సంహిత"},
    "32": {"ta": "மந்திரவியல்", "en": "Science of Mantras", "hi": "मन्त्र शास्त्र", "te": "మంత్ర శాస్త్రం"},
    "33": {"ta": "தந்திரவியல்", "en": "Science of Tantra", "hi": "तन्त्र विज्ञान", "te": "తంత్ర శాస్త్రం"},
    "34": {"ta": "கலையியல்", "en": "The Sixty-Four Classical Arts", "hi": "चौंसठ कला विज्ञान", "te": "అరవై నాలుగు కళా శాస్త్రం"},
    "35": {"ta": "காவியவியல்", "en": "Classical Epic Poetry", "hi": "महाकाव्य शास्त्र", "te": "కావ్య శాస్త్రం"},
    "36": {"ta": "ஓவியவியல்", "en": "Sacred Painting", "hi": "चित्रकला शास्त्र", "te": "చిత్రకళా శాస్త్రం"},
    "37": {"ta": "சிற்பவியல்", "en": "Sacred Sculpture", "hi": "शिल्प शास्त्र", "te": "శిల్ప శాస్త్రం"},
    "38": {"ta": "உணவியல்", "en": "Sacred Nutrition & Dietetics", "hi": "आहार विज्ञान", "te": "ఆహార శాస్త్రం"},
    "39": {"ta": "ஆத்மவியல்", "en": "Science of the Self", "hi": "आत्मविद्या", "te": "ఆత్మవిద్య"},
    "40": {"ta": "பிரம்மவியல்", "en": "Science of the Absolute", "hi": "ब्रह्मविद्या", "te": "బ్రహ్మవిద్య"},
    "41": {"ta": "சக்தியியல்", "en": "Science of Divine Power", "hi": "शक्ति दर्शन", "te": "శక్తి శాస్త్రం"},
    "42": {"ta": "முக்தியியல்", "en": "Science of Liberation", "hi": "मोक्ष शास्त्र", "te": "మోక్ష శాస్త్రం"},
    "43": {"ta": "இசையியல்", "en": "Sacred Musicology", "hi": "संगीत शास्त्र", "te": "సంగీత శాస్త్రం"},
    "44": {"ta": "நாடகவியல்", "en": "Sacred Theatre & Drama", "hi": "नाट्य शास्त्र", "te": "నాట్య శాస్త్రం"},
    "45": {"ta": "நர்த்தனவியல்", "en": "Sacred Classical Dance", "hi": "नर्तन शास्त्र", "te": "నృత్య శాస్త్రం"},
    "46": {"ta": "இதிகாசவியல்", "en": "Epic History & Statecraft", "hi": "इतिहास शास्त्र", "te": "ఇతిహాస శాస్త్రం"},
    "47": {"ta": "புராணவியல்", "en": "Sacred Chronicles & Puranas", "hi": "पुराण विज्ञान", "te": "పురాణ శాస్త్రం"},
    "48": {"ta": "உபதேசவியல் (108 உபநிடதங்கள்)", "en": "Sacred Teachings & Upanishads", "hi": "उपदेश एवं उपनिषद् विज्ञान", "te": "ఉపదేశ ఉపనిషత్ శాస్త్రం"},
    "49": {"ta": "மருத்துவயியல்", "en": "Traditional Medicine & Wellness", "hi": "आयुर्वेद एवं सिद्ध चिकित्सा", "te": "వైద్య ఆరోగ్య శాస్త్రం"},
    "50": {"ta": "சிந்தாமணியியல்", "en": "Encyclopedic Wisdom", "hi": "विश्वकोश एवं चिन्तामणि परम्परा", "te": "విజ్ఞాన సర్వస్వ సంప్రదాయం"},
    "51": {"ta": "இலக்கியவியல்", "en": "Classical Literature", "hi": "शास्त्रीय साहित्य", "te": "సంప్రదాయ సాహిత్యం"},
    "52": {"ta": "இலக்கணவியல்", "en": "Five-Fold Grammar & Logic", "hi": "पंच-व्याकरण एवं प्रमाण शास्त्र", "te": "పంచ-వ్యాకరణ ప్రమాణ శాస్త్రం"},
    "53": {"ta": "தலபுராணவியல்", "en": "Sacred Temple Legends", "hi": "स्थलपुराण विज्ञान", "te": "స్థలపురాణ శాస్త్రం"},
    "54": {"ta": "மூர்த்தியியல்", "en": "Sacred Iconography", "hi": "मूर्ति विज्ञान", "te": "మూర్తి విజ్ఞానం"},
    "55": {"ta": "சன்மார்க்கவியல்", "en": "Path of Pure Compassion", "hi": "शुद्ध सन्मार्ग दर्शन", "te": "శుద్ధ సన్మార్గ దర్శనం"},
    "56": {"ta": "பூர்வீகவியல்", "en": "Ancient Heritage & Epigraphy", "hi": "प्राचीन विरासत एवं शिलालेख", "te": "ప్రాచీన వారసత్వ శాసన శాస్త్రం"},
    "57": {"ta": "சித்தாந்தவியல்", "en": "Saiva Siddhanta Philosophy", "hi": "शैव सिद्धान्त दर्शन", "te": "శైవ సిద్ధాంత దర్శనం"},
    "58": {"ta": "செங்குந்தவியல்", "en": "Sengunthar Cultural Heritage", "hi": "सेंगुन्दर साहित्य एवं संस्कृति", "te": "సెంగుందర్ సాంస్కృతిక వారసత్వం"},
    "59": {"ta": "கீர்த்தனவியல்", "en": "Devotional Hymnology", "hi": "कीर्तन एवं भक्ति संगीत", "te": "కీర్తన భక్తి సంగీతం"},
    "60": {"ta": "ஆதினவியல்", "en": "Sacred Abbeys & Lineages", "hi": "आधीनम् एवं मठ इतिहास", "te": "పీఠాధిపతి మఠ సంప్రదాయం"},
    "61": {"ta": "ஒலியியல்", "en": "Science of Sacred Sound", "hi": "नाद एवं ध्वनि विज्ञान", "te": "నాద ధ్వని శాస్త్రం"},
    "62": {"ta": "ஒளியியல்", "en": "Science of Supreme Light", "hi": "परम ज्योति विज्ञान", "te": "పరమ జ్యోతి శాస్త్రం"},
    "63": {"ta": "சைவவியல்", "en": "Shaivism", "hi": "शैव दर्शन", "te": "శైవ దర్శనం"},
    "64": {"ta": "வைணவவியல்", "en": "Vaishnavism", "hi": "वैष्णव दर्शन", "te": "వైష్ణవ దర్శనం"},
    "65": {"ta": "கௌமாரவியல்", "en": "Murugan & Kaumara Tradition", "hi": "कौमार दर्शन", "te": "కౌమార దర్శనం"},
    "66": {"ta": "கணாபத்தியியல்", "en": "Ganapati Tradition", "hi": "गाणपत्य दर्शन", "te": "గాణపత్య దర్శనం"},
    "67": {"ta": "சௌரவியல்", "en": "Solar Wisdom & Worship", "hi": "सौर दर्शन", "te": "సౌర దర్శనం"},
    "68": {"ta": "குருஞானவியல்", "en": "Wisdom of Great Masters", "hi": "गुरुज्ञान परम्परा", "te": "గురుజ్ఞాన సంప్రదాయం"},
    "69": {"ta": "யாகவியல்", "en": "Science of Sacred Rituals", "hi": "यज्ञ विज्ञान", "te": "యజ్ఞ శాస్త్రం"},
    "70": {"ta": "சாதகவியல்", "en": "Vedic Astrology", "hi": "ज्योतिष एवं जातक शास्त्र", "te": "జ్యోతిష జాతక శాస్త్రం"},
    "71": {"ta": "விண்ணியல்", "en": "Sacred Astronomy", "hi": "खगोल विज्ञान", "te": "ఖగోళ శాస్త్రం"},
    "72": {"ta": "கணிதவியல்", "en": "Sacred Mathematics", "hi": "गणित शास्त्र", "te": "గణిత శాస్త్రం"},
    "73": {"ta": "அகத்தியல்", "en": "Sage Agastya Tradition", "hi": "महर्षि अगस्त्य परम्परा", "te": "మహర్షి అగస్త్య సంప్రదాయం"},
    "74": {"ta": "மனையியல்", "en": "Domestic Architecture & Vastu", "hi": "गृह वास्तुशास्त्र", "te": "గృహ వాస్తుశాస్త్రం"},
    "75": {"ta": "தீர்த்தமியல்", "en": "Sacred Waters & Pilgrimage", "hi": "तीर्थ विज्ञान", "te": "తీర్థ క్షేత్ర శాస్త్రం"},
    "76": {"ta": "விரதமியல்", "en": "Sacred Vows & Festivals", "hi": "व्रत एवं उत्सव शास्त्र", "te": "వ్రత ఉత్సవ శాస్త్రం"},
    "77": {"ta": "பண்பாட்டியல்", "en": "Cultural Civilization", "hi": "संस्कृति एवं सभ्यता शास्त्र", "te": "సంస్కృతి నాగరికత శాస్త్రం"},
    "78": {"ta": "பூதவியல்", "en": "Science of the Five Elements", "hi": "पंचमहाभूत विज्ञान", "te": "పంచమహాభూత శాస్త్రం"},
    "79": {"ta": "ஆட்சியியல்", "en": "Statecraft & Governance", "hi": "राजनीति एवं शासन शास्त्र", "te": "రాజనీతి పాలనా శాస్త్రం"},
}


def split_title_sub(raw: str) -> tuple[str, str]:
    for sep in (" — ", " – ", ": "):
        if sep in raw:
            a, b = raw.split(sep, 1)
            return a.strip(), b.strip()
    return raw.strip(), ""


def replace_prefix_in_footer(raw: str, new_name: str, uppercase: bool = False) -> str:
    rep = new_name.upper() if uppercase else new_name
    for sep in (" · ", " | ", " — ", " - "):
        if sep in raw:
            _, rest = raw.split(sep, 1)
            return f"{rep}{sep}{rest}"
    return rep


def replace_last_segment_in_badge(raw: str, old_prefix: str, new_name: str, uppercase: bool = False) -> str:
    if not raw or not old_prefix:
        return raw
    rep = new_name.upper() if uppercase else new_name
    # Case-insensitive replacement of old transliterated prefix if present
    pat = re.compile(re.escape(old_prefix), re.IGNORECASE)
    if pat.search(raw):
        return pat.sub(rep, raw)
    return raw


def main() -> None:
    cat_path = REPO / "data" / "catalog.json"
    cat = json.loads(cat_path.read_text(encoding="utf-8"))

    hi_books_path = REPO / "data" / "i18n" / "hi_books.json"
    te_books_path = REPO / "data" / "i18n" / "te_books.json"
    hi_books = json.loads(hi_books_path.read_text(encoding="utf-8")) if hi_books_path.exists() else {}
    te_books = json.loads(te_books_path.read_text(encoding="utf-8")) if te_books_path.exists() else {}

    old_short_map: dict[str, str] = {}

    # 1. Update data/catalog.json & build old->new map
    for b in cat["books"]:
        key = str(b["key"])
        m = BOOK_MEANINGS[key]
        old_full_en = b.get("title_en", "")
        old_short_en, sub_en = split_title_sub(old_full_en)
        old_short_map[key] = old_short_en

        new_short_en = m["en"]
        new_full_en = f"{new_short_en} — {sub_en}" if sub_en else new_short_en

        b["title_en"] = new_full_en
        b["short_en"] = new_short_en
        b["short_hi"] = m["hi"]
        b["short_te"] = m["te"]

        # Update hi_books / te_books lookup entries for BOTH old & new English keys
        for en_key in (old_short_en, new_short_en):
            hi_books[en_key] = m["hi"]
            te_books[en_key] = m["te"]

        # Update full EN title mappings in hi_books / te_books if present
        old_hi_full = hi_books.get(old_full_en, "")
        old_te_full = te_books.get(old_full_en, "")
        if old_hi_full:
            _, hi_sub = split_title_sub(old_hi_full)
            new_hi_full = f"{m['hi']} — {hi_sub}" if hi_sub else m["hi"]
            hi_books[new_full_en] = new_hi_full
            hi_books[old_full_en] = new_hi_full
            b["title_hi"] = new_hi_full
        else:
            b["title_hi"] = m["hi"]

        if old_te_full:
            _, te_sub = split_title_sub(old_te_full)
            new_te_full = f"{m['te']} — {te_sub}" if te_sub else m["te"]
            te_books[new_full_en] = new_te_full
            te_books[old_full_en] = new_te_full
            b["title_te"] = new_te_full
        else:
            b["title_te"] = m["te"]

        # Also update "TA — EN" subtitle pattern used in build_academy_site.py
        old_combo = f"{b['title_ta']} — {old_full_en}"
        new_combo = f"{b['title_ta']} — {new_full_en}"
        if old_combo in hi_books:
            _, c_sub = split_title_sub(hi_books[old_combo])
            hi_books[new_combo] = f"{m['hi']} — {c_sub}" if c_sub else b["title_hi"]
        else:
            hi_books[new_combo] = b["title_hi"]
        if old_combo in te_books:
            _, c_sub = split_title_sub(te_books[old_combo])
            te_books[new_combo] = f"{m['te']} — {c_sub}" if c_sub else b["title_te"]
        else:
            te_books[new_combo] = b["title_te"]

    cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=2), encoding="utf-8")
    hi_books_path.write_text(json.dumps(hi_books, ensure_ascii=False, indent=2), encoding="utf-8")
    te_books_path.write_text(json.dumps(te_books, ensure_ascii=False, indent=2), encoding="utf-8")

    # 2. Update all 82 data/diagrams/book_*.json & data/diagrams_i18n/book_*.json
    diag_dir = REPO / "data" / "diagrams"
    i18n_dir = REPO / "data" / "diagrams_i18n"

    updated_diag = 0
    updated_i18n = 0

    for key, m in BOOK_MEANINGS.items():
        old_en_prefix = old_short_map.get(key, "")

        # Static English spec
        dp = diag_dir / f"book_{key}.json"
        if dp.exists():
            d = json.loads(dp.read_text(encoding="utf-8"))
            orig_t = d.get("title", "")
            old_t_prefix, t_sub = split_title_sub(orig_t)
            d["title"] = f"{m['en']} — {t_sub}" if t_sub else m["en"]
            if "subtitle_footer" in d:
                d["subtitle_footer"] = replace_prefix_in_footer(d["subtitle_footer"], m["en"], uppercase=True)
            if isinstance(d.get("synthesis"), dict) and isinstance(d["synthesis"].get("badge"), str):
                d["synthesis"]["badge"] = replace_last_segment_in_badge(
                    d["synthesis"]["badge"], old_t_prefix or old_en_prefix, m["en"], uppercase=True
                )
            dp.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
            updated_diag += 1

        # 4-language i18n spec
        ip = i18n_dir / f"book_{key}.json"
        if ip.exists():
            d = json.loads(ip.read_text(encoding="utf-8"))
            # Capture old localized prefixes before updating title so we can clean synthesis badge too
            old_prefixes: dict[str, str] = {}
            if isinstance(d.get("title"), dict):
                for lang in ("en", "ta", "hi", "te"):
                    cur_t = d["title"].get(lang, "")
                    old_p, sub = split_title_sub(cur_t)
                    old_prefixes[lang] = old_p
                    target_name = m[lang]
                    # Avoid redundant subtitle if subtitle equals target_name
                    if sub and sub.lower() != target_name.lower():
                        d["title"][lang] = f"{target_name} — {sub}"
                    else:
                        d["title"][lang] = target_name

            if isinstance(d.get("subtitle_footer"), dict):
                for lang in ("en", "ta", "hi", "te"):
                    cur_f = d["subtitle_footer"].get(lang, "")
                    d["subtitle_footer"][lang] = replace_prefix_in_footer(
                        cur_f, m[lang], uppercase=(lang == "en")
                    )

            if isinstance(d.get("synthesis"), dict) and isinstance(d["synthesis"].get("badge"), dict):
                for lang in ("en", "ta", "hi", "te"):
                    cur_b = d["synthesis"]["badge"].get(lang, "")
                    d["synthesis"]["badge"][lang] = replace_last_segment_in_badge(
                        cur_b, old_prefixes.get(lang, ""), m[lang], uppercase=(lang == "en")
                    )

            ip.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding="utf-8")
            updated_i18n += 1

    print(f"Updated catalog.json (82 books), hi_books.json, te_books.json, {updated_diag} static specs, {updated_i18n} i18n specs.")


if __name__ == "__main__":
    main()
