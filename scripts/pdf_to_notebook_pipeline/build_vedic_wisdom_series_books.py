#!/usr/bin/env python3
"""
Guru Kula Desam (https://gurukuladesam.org)
82-Book Quality Standard & Multi-Series Book Compiler
=====================================================

Compiles Drive + OneDrive NotebookLM JSONs (`notebook_<sha12>.json`) into full
82-book-standard Books, Chapters (7/book) & Lessons (7/chapter = 49/book)
passing `scripts/validate_vwi_book.py` with 0 errors.

Key Invariants:
  1. STRICT SERIES SEPARATION — Never mixes non-Vedic, clinical counseling,
     language-bridge, or Western esoteric material into `Vedic Wisdom Series`.
       - Series 1: `Vedic Wisdom Series` (Volumes 1..12+) — strictly authentic
                   Vedic, Shaiva Agama, Prasthanatraya Vedanta, Eelam Saiva Neri,
                   Surrendering Self Tamil Saiva/Siddha, Kaumara/Shaktha,
                   Thirumurai/Agathiyar, Thirukkural, Itihasa/63 Nayanars,
                   Kautilya Arthashastra, Charaka Ayurveda, Vedic Archives &
                   Chennai/Sengunthar Heritage.
       - Series 2: `Dharmic Counseling & Clinical Wellness Series` (Book 1) —
                   NHSRC/NIMHANS MNS manual + Swami Sivananda mind/anger/fear/
                   brahmacharya counseling guides.
       - Series 3: `Indian Language & School Bridge Series` (Books 1–2) —
                   Learn Hindi self-study manual & GKD illustrated magazine
                   bridge companions.
       - Series 4: `Karmic Genie & Humantics Modern Wisdom Series` (Book 1) —
                   Cosmic Yuga time cycles, 36 Tattvas & modern consciousness
                   synthesis (strictly stripped of utility/driver/loan PDFs).
       - Series 5 (EXPLICITLY FLAGGED NON-VEDIC — opt-in via
                   `--include-comparative-esoteric`, excluded by default and
                   by `--vedic-only`):
                   `Comparative Metaphysics & Global Consciousness Series`
                   (Books 1–2) — Ashayana Deane / MCEO / Kathara / Keylontic
                   Science & Edgar Cayce archives, tagged with an explicit
                   NON-VEDIC comparative provenance banner.
  2. ZERO DESTRUCTION OF EXISTING 82 BOOKS — Books `A..C` and `1..79` are never
     overwritten. New series volumes continue sequentially at `max_num + 1`
     (`80`, `81`, ...) and update idempotently by `slug`.
  3. FULL 82-BOOK PARITY — For every generated book:
       - `data/books/book<key>.json` (strictly passes `validate_vwi_book.py`:
         7 chapters × 7 lessons = 49 lessons, all required keys, verified
         `assets/chapters/*.jpg` imagery, 7W questions & answers, 3Ds
         Duty/Dignity/Discipline, sacred_text_study, scholarly_reading >= 2)
       - `data/chapter_infographics/book_<key>.json` + `index.json` update
       - `data/diagrams/book_<key>.json` + `data/diagrams_i18n/book_<key>.json`
         + `assets/diagrams/scroll_atlas/book_<key>_<slug>.drawio`
         + `data/scroll_atlases.json` registration
       - `books/<slug>/index.html` (exact v24.0 editorial layout of
         `books/agamaviyal-28/index.html`)
       - Idempotent updates to `data/catalog.json` & `data/library_index.json`
       - Build manifest at `data/vedic_wisdom_series_manifest.json`
  4. ZERO HDD USAGE — Enforces strict SSD + Google Drive invariant.
  5. TSCII & OCR HYGIENE — Automatically decodes Project Madurai TSCII 1.7
     legacy Tamil encodings into clean UTF-8 Tamil and strips OCR garbage.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import importlib.util
import json
import os
import re
import subprocess
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Sequence, Set, Tuple

# =============================================================================
# Core Constants & Paths
# =============================================================================
FORBIDDEN_HDD_PREFIXES = ("/media/shishyan/Shishyan", "/dev/sda3")
DEFAULT_SITE_ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
DEFAULT_NOTEBOOKS_DIR = Path("/tmp/gkd_notebooks_wave5")
COMPILER_TAG = "vedic_wisdom_series_compiler_v1"

LEVEL_META: Dict[int, Dict[str, str]] = {
    1: {
        "slug": "level-1-seeker",
        "rank_en": "Vedic Wisdom Seeker",
        "rank_ta": "வேத ஞான ஆர்வலர் (Seeker)",
        "color_name": "Brown",
        "ribbon": "#7C4A21",
        "tint": "#FDF8F3",
        "border": "#E8D5C4",
        "dot_border": "#7C4A21",
        "cert": "foundation",
        "age_band": "Ages 4–8 & Beginners",
        "overview": "Foundational virtues, joyful storytelling, language fluency, and daily family habits.",
    },
    2: {
        "slug": "level-2-disciple",
        "rank_en": "Vedic Wisdom Disciple",
        "rank_ta": "வேத ஞான மாணவர் (Disciple)",
        "color_name": "Blue",
        "ribbon": "#1D4ED8",
        "tint": "#EFF6FF",
        "border": "#BFDBFE",
        "dot_border": "#1D4ED8",
        "cert": "foundation",
        "age_band": "Ages 7–12 & Youth",
        "overview": "Structured language bridges, character stories, everyday Karma awareness, and joyful study.",
    },
    3: {
        "slug": "level-3-apprentice",
        "rank_en": "Vedic Wisdom Apprentice",
        "rank_ta": "வேத ஞானப் பயிற்சியாளர் (Apprentice)",
        "color_name": "Green",
        "ribbon": "#047857",
        "tint": "#ECFDF5",
        "border": "#A7F3D0",
        "dot_border": "#047857",
        "cert": "advanced",
        "age_band": "Ages 10–15 & Families",
        "overview": "Dharma in action, calm mental focus, devotional harmony, and practical self-discipline.",
    },
    4: {
        "slug": "level-4-practitioner",
        "rank_en": "Vedic Wisdom Practitioner",
        "rank_ta": "வேத ஞான சாதகர் (Practitioner)",
        "color_name": "Gold",
        "ribbon": "#0F766E",
        "tint": "#F0FDFA",
        "border": "#99F6E4",
        "dot_border": "#0F766E",
        "cert": "advanced",
        "age_band": "Teens, Adults & Householders",
        "overview": "Applied daily living, emotional steadiness, ethical counseling, and balanced wellness.",
    },
    5: {
        "slug": "level-5-master",
        "rank_en": "Vedic Wisdom Master",
        "rank_ta": "வேத ஞான ஆசாரிய மாணவர் (Master)",
        "color_name": "Indigo",
        "ribbon": "#3730A3",
        "tint": "#EEF2FF",
        "border": "#C7D2FE",
        "dot_border": "#3730A3",
        "cert": "mastery",
        "age_band": "Senior Youth & Adults",
        "overview": "Systematic scriptural study, classical ethics, Tamil devotional canons, and reflective inquiry.",
    },
    6: {
        "slug": "level-6-scholar",
        "rank_en": "Vedic Wisdom Scholar",
        "rank_ta": "வேத ஞான அறிஞர் (Scholar)",
        "color_name": "Violet",
        "ribbon": "#6D28D9",
        "tint": "#F8F5FF",
        "border": "#DFD4FE",
        "dot_border": "#6D28D9",
        "cert": "mastery",
        "age_band": "Adults & Senior Seekers",
        "overview": "Research-grade scriptural mastery across Agamas, Itihasas, Arthashastra, Ayurveda, and Tamil heritage.",
    },
    7: {
        "slug": "level-7-fellow",
        "rank_en": "Vedic Wisdom Fellow",
        "rank_ta": "வேத ஞான வித்வான் / சாத்திர சாதகர் (Fellow)",
        "color_name": "White",
        "ribbon": "#FFFFFF",
        "tint": "#F8FAFC",
        "border": "#CBD5E1",
        "dot_border": "#475569",
        "cert": "mastery",
        "age_band": "Advanced Scholars & Researchers",
        "overview": "Deep fellowship-level synthesis of Prasthanatraya Vedanta, Agamic Padas, Siddha treatises, and primary manuscripts.",
    },
}

PALETTES = [
    ["#0d9488", "#2563eb", "#d97706", "#7c3aed", "#e11d48", "#059669", "#4f46e5"],
    ["#4f46e5", "#0284c7", "#0d9488", "#d97706", "#7c3aed", "#e11d48", "#059669"],
    ["#7c3aed", "#e11d48", "#d97706", "#059669", "#0284c7", "#4f46e5", "#0d9488"],
    ["#2563eb", "#059669", "#ea580c", "#7c3aed", "#0284c7", "#e11d48", "#0d9488"],
    ["#b45309", "#0f766e", "#4338ca", "#be123c", "#1d4ed8", "#047857", "#6d28d9"],
]

ANTV_TEMPLATES = [
    "sequence-snake-steps-compact-card",
    "list-grid-badge-card",
    "hierarchy-mindmap-branch-gradient-capsule-item",
    "sequence-roadmap-vertical-simple",
]

ICON_RULES: List[Tuple[str, str]] = [
    (r"earth|prithvi|nature|eco|forest|tree|herb|நிலம்|இயற்கை", "globe"),
    (r"water|river|ocean|rain|ganga|kaveri|theerth|நீர்|நதி|தீர்த்தம்", "droplets"),
    (r"fire|agni|flame|lamp|light|jyoti|sun|solar|அக்னி|ஒளி|சூரிய", "flame"),
    (r"air|wind|breath|prana|pranayama|vayu|காற்று|மூச்சு|பிராண", "wind"),
    (r"space|sky|cosmos|universe|yuga|kalpa|star|time|பிரபஞ்ச|யுகம்", "sparkles"),
    (r"love|compassion|bhakti|devot|surrender|grace|அன்பு|பக்தி|சரணாகதி", "heart"),
    (r"music|song|hymn|chant|mantra|stotra|thirumurai|இசை|மந்திர|திருமுறை|பாடல்", "music"),
    (r"temple|kovil|agama|gopuram|shrine|sanctum|vastu|ஆலய|ஆகம|கோயில்", "landmark"),
    (r"book|veda|upanishad|sutra|shastra|scripture|manuscript|வேத|நூல்|சாத்திர|சுவடி", "book open"),
    (r"mind|meditat|yoga|focus|calm|wisdom|vedanta|gnana|advaita|யோக|தியான|ஞான|வேதாந்த", "brain"),
    (r"king|state|govern|arthashastra|dharma|justice|ethics|duty|அரச|நீதி|தர்ம|ஆட்சி", "scale"),
    (r"food|health|medic|ayurveda|charaka|siddha|heal|counsel|மருத்து|ஆயுர்வேத|உடல்", "leaf"),
    (r"family|parent|teacher|guru|lineage|nayanar|saint|குரு|குடும்ப|நாயன்மார்", "users"),
    (r"discipline|control|anger|fear|brahmacharya|vairagya|கட்டுப்பாடு|உறுதி", "shield check"),
    (r"letter|hindi|tamil|language|grammar|word|speech|மொழி|எழுத்து", "feather"),
    (r"liberat|moksha|mukti|self|atma|brahman|முக்தி|ஆத்மா|பிரம்மம்", "sun"),
]
FALLBACK_ICONS = ["sparkles", "book open", "compass", "lightbulb", "star", "shield check", "heart"]

# Utility / personal / non-wisdom files that must NEVER enter any published book
JUNK_FILE_PATTERNS = [
    re.compile(r"installationguide_", re.I),
    re.compile(r"yamaha.*steinberg", re.I),
    re.compile(r"usb\s*driver", re.I),
    re.compile(r"releasenotes\.pdf$", re.I),
    re.compile(r"kyndryl|dell\s+laptop\s+authorization", re.I),
    re.compile(r"lic\s*payment|repayment\.pdf$|loan\s+status", re.I),
    re.compile(r"rally\s+point\s+serving\s+diagram", re.I),
    re.compile(r"vendor-bios\.pdf$", re.I),
    re.compile(r"holodomor\.pdf$", re.I),
    re.compile(r"alternative\s+workshops\s+links", re.I),
    re.compile(r"mail\s*-\s*nagarajan.*outlook", re.I),
    re.compile(r"10\.1037_1089-2680", re.I),
    re.compile(r"list-of-emotions-and-feeling-words", re.I),
    re.compile(r"mtr_redacted|-mtr\.pdf$|submission\s+sjc\s+ssci|hsgac.*finance\s+joint", re.I),
    re.compile(r"fbi_special_agent|john_podesta|susan_rice|jeff_sessions|john_carlin|matthew_tait", re.I),
    re.compile(r"vladimir\s+lenin|maurice\s+hinchey|ernst\s+zundel|children\s+in\s+the\s+military", re.I),
    re.compile(r"effect\s+of\s+calcifediol|acgxxxxx|^\d{11,}_|\b8086164459731122020\b", re.I),
]

# Non-Vedic Western Esoteric & Star-Lineage patterns (Ashayana Deane / MCEO / Kathara / Walter Russell / Edgar Cayce)
ESOTERIC_PATTERNS = [
    re.compile(r"ashayana\s+deane|anna\s+hayes|azurtanya|arhayas|arhaya|amcc-mceo|mceo", re.I),
    re.compile(r"kathara|keylontic|keylonta|veca\s+codes|zendradon|maharic\s+seal|tan-tri-ahu-ra", re.I),
    re.compile(r"anuhazi|voyagers|12\s+tribes\s+volume|sacred-psonns|krystal\s+river", re.I),
    re.compile(r"flame\s+body\s+activation|shadow\s+body\s+healing|ascension\s+mechanics", re.I),
    re.compile(r"consciousness\s+of\s+ascension|healing\s+the\s+wounds\s+of\s+time", re.I),
    re.compile(r"tangible\s+structure\s+of\s+the\s+soul|vows\s+of\s+rhayas|standard\s+bearers\s+of\s+the\s+host", re.I),
    re.compile(r"time,\s*anatomy\s+of\s+the\s+now\s+moment|august\s+2013\s+workshop", re.I),
    re.compile(r"angelic[\s+]+realities|architects\s+of\s+light|master\s+templar\s+mechanics|tauren\s+part", re.I),
    re.compile(r"engaging\s+the\s+gods\s+languages|ancient\s+rights\s+of\s+passage|twelve[\s+]+attitudes", re.I),
    re.compile(r"universal\s*one.*walter\s*russell|walter\s*russell", re.I),
    re.compile(r"edgar\s+cayce|atlantis\s+readings", re.I),
]

# Already-live site collections that should NOT become duplicate books
ALREADY_COVERED_DIRS = {
    "ncert-cbse-textbooks-classroom-scripts",
    "illuminated-scroll-atlases-cosmology-dia",
}

# =============================================================================
# TSCII 1.7 -> Tamil Unicode Decoder (for Project Madurai Legacy Tamil PDFs)
# =============================================================================
_TSCII_CONSONANTS: Dict[str, str] = {
    "\xb8": "க", "\xb9": "ங", "\xba": "ச", "\xbb": "ஞ", "\xbc": "ட", "\xbd": "ண",
    "\xbe": "த", "\xbf": "ந", "\xc0": "ப", "\xc1": "ம", "\xc2": "ய", "\xc3": "ர",
    "\xc4": "ல", "\xc5": "வ", "\xc6": "ழ", "\xc7": "ள", "\xc8": "ற", "\xc9": "ன",
    "\x83": "ஜ", "\x84": "ஷ", "\x85": "ஸ", "\x86": "ஹ", "\x87": "க்ஷ",
}
_TSCII_MEI: Dict[str, str] = {
    "\xec": "க்", "\xed": "ங்", "\xee": "ச்", "\xef": "ஞ்", "\xf0": "ட்", "\xf1": "ண்",
    "\xf2": "த்", "\xf3": "ந்", "\xf4": "ப்", "\xf5": "ம்", "\xf6": "ய்", "\xf7": "ர்",
    "\xf8": "ல்", "\xf9": "வ்", "\xfa": "ழ்", "\xfb": "ள்", "\xfc": "ற்", "\xfd": "ன்",
    "\x88": "ஜ்", "\x89": "ஷ்", "\x8a": "ஸ்", "\x8b": "ஹ்", "\x8c": "க்ஷ்",
}
_TSCII_VOWELS: Dict[str, str] = {
    "\xab": "அ", "\xac": "ஆ", "\xfe": "இ", "\xad": "ஈ", "\xae": "ஈ",
    "\xaf": "உ", "\xb0": "ஊ", "\xb1": "எ", "\xb2": "ஏ", "\xb3": "ஐ",
    "\xb4": "ஒ", "\xb5": "ஓ", "\xb6": "ஔ", "\xb7": "ஃ",
}
_TSCII_UKARAM: Dict[str, str] = {
    "\xcc": "கு", "\xcd": "ஙு", "\xce": "சு", "\xcf": "ஞு", "\xd0": "டு", "\xd1": "ணு",
    "\xd2": "து", "\xd3": "நு", "\xd4": "பு", "\xd5": "மு", "\xd6": "யு", "\xd7": "ரு",
    "\xd8": "லு", "\xd9": "வு", "\xda": "ழு", "\xdb": "ளு", "\xdc": "று", "\xdd": "னு",
    "\xca": "டி", "\xcb": "டீ",
}
_TSCII_OOKARAM: Dict[str, str] = {
    "\xde": "கூ", "\xdf": "ஙூ", "\xe0": "சூ", "\xe1": "ஞூ", "\xe2": "டூ", "\xe3": "ணூ",
    "\xe4": "தூ", "\xe5": "நூ", "\xe6": "பூ", "\xe7": "மூ", "\xe8": "யூ", "\xe9": "ரூ",
    "\xea": "லூ", "\xeb": "வூ", "\x9c": "ழூ", "\x9d": "ளூ", "\x9e": "றூ", "\x9f": "னூ",
}
_TSCII_POST_MATRAS: Dict[str, str] = {
    "\xa1": "ா", "\xa2": "ி", "\xa3": "ீ", "\xa4": "ு", "\xa5": "ூ", "\xaa": "ள",
}
_TSCII_PRE_MATRAS = {"\xa6": "ெ", "\xa7": "ே", "\xa8": "ை"}
_TSCII_SIG_CHARS = set("¸ºÀ¾¿þ«¬¯°±¢¡¨§¦îôõ÷ùûüý")


def looks_like_tscii(text: str) -> bool:
    if not text or len(text) < 8:
        return False
    hits = sum(1 for ch in text if ch in _TSCII_SIG_CHARS)
    return hits >= 4 and (hits / max(1, len(text))) >= 0.08


def decode_tscii(text: str) -> str:
    """Decode Project Madurai TSCII 1.7 legacy Tamil text into clean UTF-8 Tamil."""
    if not looks_like_tscii(text):
        return text
    out: List[str] = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        # Pre-matras (ெ, ே, ை) + consonant (+ optional ா / ள for ஒ/ஓ/ஔ)
        if ch in _TSCII_PRE_MATRAS and i + 1 < n and text[i + 1] in _TSCII_CONSONANTS:
            cons = _TSCII_CONSONANTS[text[i + 1]]
            if ch == "\xa6" and i + 2 < n and text[i + 2] == "\xa1":
                out.append(cons + "ொ")
                i += 3
                continue
            if ch == "\xa7" and i + 2 < n and text[i + 2] == "\xa1":
                out.append(cons + "ோ")
                i += 3
                continue
            if ch == "\xa6" and i + 2 < n and text[i + 2] == "\xaa":
                out.append(cons + "ௌ")
                i += 3
                continue
            out.append(cons + _TSCII_PRE_MATRAS[ch])
            i += 2
            continue
        if ch in _TSCII_CONSONANTS:
            cons = _TSCII_CONSONANTS[ch]
            if i + 1 < n and text[i + 1] in _TSCII_POST_MATRAS:
                out.append(cons + _TSCII_POST_MATRAS[text[i + 1]])
                i += 2
                continue
            out.append(cons)
            i += 1
            continue
        if ch in _TSCII_MEI:
            out.append(_TSCII_MEI[ch])
        elif ch in _TSCII_VOWELS:
            out.append(_TSCII_VOWELS[ch])
        elif ch in _TSCII_UKARAM:
            out.append(_TSCII_UKARAM[ch])
        elif ch in _TSCII_OOKARAM:
            out.append(_TSCII_OOKARAM[ch])
        elif ch == "\x82":
            out.append("ஸ்ரீ")
        elif ch in _TSCII_POST_MATRAS:
            out.append(_TSCII_POST_MATRAS[ch])
        else:
            out.append(ch)
        i += 1
    return "".join(out)


def clean_text(raw: Any, max_len: int = 0) -> str:
    """Decode TSCII if present, strip OCR glyph gibberish & normalize whitespace."""
    if not raw:
        return ""
    s = str(raw)
    if looks_like_tscii(s):
        s = decode_tscii(s)
    # Remove control chars except newlines/tabs
    s = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]", " ", s)
    # Drop lines that are clearly broken Devanagari-as-ASCII OCR garbage
    cleaned_lines: List[str] = []
    for line in s.splitlines():
        ln = re.sub(r"\s+", " ", line).strip()
        if not ln:
            continue
        # High density of random punctuation/tildes/backslashes indicates OCR noise
        weird = sum(1 for c in ln if c in "~`^\\|{}[]<>")
        if len(ln) > 12 and (weird / len(ln)) > 0.14:
            continue
        cleaned_lines.append(ln)
    s = " ".join(cleaned_lines)
    s = re.sub(r"\s+", " ", s).strip()
    # Remove leftover lone Latin-1 mojibake symbols if any survived
    s = re.sub(r"[\x80-\x9f]", "", s).strip()
    if max_len and len(s) > max_len:
        # Trim cleanly at sentence or word boundary without awkward cuts
        cut = s[:max_len]
        for end in (". ", "। ", "! ", "? ", "; "):
            idx = cut.rfind(end)
            if idx >= int(max_len * 0.55):
                return cut[: idx + 1].strip()
        idx = cut.rfind(" ")
        if idx >= int(max_len * 0.65):
            return cut[:idx].strip()
        return cut.strip()
    return s


def is_readable_prose(text: str, min_len: int = 24) -> bool:
    """Return True if text is clean readable English/Tamil/Indic prose (not OCR gibberish)."""
    if not text or len(text) < min_len:
        return False
    letters = sum(1 for ch in text if ch.isalpha())
    if letters / max(1, len(text)) < 0.48:
        return False
    # Reject high stray Latin-1 accented mojibake density
    mojibake = sum(1 for ch in text if 0x00A1 <= ord(ch) <= 0x00FF)
    if mojibake / max(1, len(text)) > 0.12:
        return False
    return True


def assert_no_hdd_path(path_str: str, label: str = "path") -> None:
    if not path_str:
        return
    norm = os.path.abspath(os.path.expanduser(path_str))
    for bad in FORBIDDEN_HDD_PREFIXES:
        if norm.startswith(bad) or bad in path_str:
            raise ValueError(f"FORBIDDEN HDD path detected for {label}: {path_str}")


def slugify(text: str, max_len: int = 64) -> str:
    norm = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", norm.lower()).strip("-")
    if not slug:
        slug = "volume-" + hashlib.sha1((text or "x").encode("utf-8")).hexdigest()[:8]
    return slug[:max_len].strip("-")


def esc(text: Any) -> str:
    return html.escape(str(text or ""), quote=True)


def pick_icon(text: str, idx: int) -> str:
    low = (text or "").lower()
    for pat, icon in ICON_RULES:
        if re.search(pat, low):
            return icon
    return FALLBACK_ICONS[idx % len(FALLBACK_ICONS)]


def pick_template(ch_title_en: str, ch_idx: int) -> str:
    low = (ch_title_en or "").lower()
    if any(k in low for k in ("cosmos", "structure", "hierarchy", "overview", "synthesis", "system", "tattva")):
        return "hierarchy-mindmap-branch-gradient-capsule-item"
    if any(k in low for k in ("path", "journey", "step", "yoga", "practice", "sadhana", "chronicle", "history")):
        return "sequence-snake-steps-compact-card" if ch_idx % 2 == 0 else "sequence-roadmap-vertical-simple"
    if any(k in low for k in ("hymn", "mantra", "temple", "virtue", "art", "canon", "scripture", "remedy")):
        return "list-grid-badge-card"
    return ANTV_TEMPLATES[ch_idx % len(ANTV_TEMPLATES)]


# =============================================================================
# Authentic Multi-Series Catalog Blueprints
# =============================================================================
# Each blueprint defines:
#   - series_id, series_name_en, series_name_ta, series_name_hi, series_name_te
#   - series_num (1..N within that series)
#   - is_vedic (True for Series 1; False for specialized/comparative series 2..5)
#   - is_comparative_esoteric (True ONLY for Series 5 — held back unless opt-in!)
#   - slug, tier, tier_ta, portal, level, guru_id
#   - title_en, short_en, title_ta, title_hi, title_te, subtitle_en, subtitle_ta
#   - stage_ta, sources_line, provenance_notice
#   - cover_image, image_pool (all verified files in assets/chapters/)
#   - chapter_themes: 7 curated thematic arcs [(ch_en, ch_ta, ch_hi, ch_te, keywords_tuple, hero_image)]
#   - tradition_ta, text_type_ta, anchor_verse_ta, anchor_translit

SERIES_BOOK_SPECS: List[Dict[str, Any]] = [
    # =========================================================================
    # SERIES 1: VEDIC WISDOM SERIES (12 Authentic Volumes)
    # =========================================================================
    {
        "spec_id": "vws_01",
        "series_id": "vedic-wisdom-series",
        "series_name_en": "Vedic Wisdom Series",
        "series_name_ta": "வேத ஞானத் தொடர்",
        "series_name_hi": "वैदिक ज्ञान शृंखला",
        "series_name_te": "వైదిక జ్ఞాన శ్రేణి",
        "series_num": 1,
        "is_vedic": True,
        "is_comparative_esoteric": False,
        "slug": "vedic-wisdom-series-1",
        "tier": "Research",
        "tier_ta": "வேத ஞானத் தொடர் 1",
        "portal": "university",
        "level": 6,
        "guru_id": "matha-indhirani",
        "short_en": "Vedic Wisdom Series 1: The 28 Shaiva Agamas & Temple Architecture",
        "title_en": "Vedic Wisdom Series 1: The 28 Shaiva Agamas & Temple Architecture — Master Compendium from Kamika to Vatula",
        "title_ta": "வேத ஞானத் தொடர் 1: 28 சைவ ஆகமங்களும் ஆலய அறிவியலும்",
        "title_hi": "वैदिक ज्ञान शृंखला 1: अट्ठाईस शैव आगम एवं मन्दिर वास्तुशास्त्र",
        "title_te": "వైదిక జ్ఞాన శ్రేణి 1: ఇరవై ఎనిమిది శైవ ఆగమాలు & ఆలయ వాస్తుశాస్త్రం",
        "subtitle_en": "Systematic study of the 28 Mula Shaiva Agamas, temple consecration, iconography, and Charya–Kriya–Yoga–Jnana liturgy",
        "subtitle_ta": "காமிகம் முதல் வாதுளம் வரையிலான 28 மூல சைவ ஆகமங்கள், ஆலய வாஸ்து, பிரதிஷ்டை மற்றும் சதுஷ்பாத வழிபாட்டு அறிவியல்",
        "stage_ta": "28 சைவ ஆகம மூல நூல்களும் ஆலயக் கட்டடக்கலை–வழிபாட்டு நெறிகளும்",
        "tradition_ta": "சைவ சித்தாந்தம் — 28 மூல சைவ ஆகம மரபு",
        "text_type_ta": "சைவ மூல ஆகம ஆய்வுப் பகுதி",
        "anchor_verse_ta": "ஆகதம் ஶிவவக்த்ரேப்யோ கதம் ச கிரிஜாஶ்ருதௌ |\nமதம் ச வாஸுதேவஸ்ய தஸ்மாதாகம உச்யதே ||",
        "anchor_translit": "Agatam shiva-vaktrebhyo gatam cha girija-shrutau | Matam cha vasudevasya tasmad agama uchyate ||",
        "cover_image": "grade9_saiva_agamas.jpg",
        "image_pool": [
            "grade9_saiva_agamas.jpg", "temple_architecture.jpg", "grade3_pancha_bhuta_temples.jpg",
            "nataraja_cosmic_dance.jpg", "panchakshara_mandala.jpg", "shiva_tripundram.jpg",
            "temple_bell_morning.jpg", "grade10_temple_chariot_festival.jpg", "scholar_palm_manuscript.jpg",
        ],
        "chapter_themes": [
            ("Kailasa Origins & the Sadyojata Pentad (Kamika to Ajita)", "கயிலாயத் தோற்றமும் சத்யோஜாத ஐந்தாகமங்களும்", "कैलास उद्भव एवं सद्योजात पञ्चक", "కైలాస ఆవిర్భావం & సద్యోజాత పంచకం", ("kamika", "yogaja", "cintya", "karana", "ajita", "origin", "kailasa"), "grade9_saiva_agamas.jpg"),
            ("Vamadeva Shiva-Bheda Agamas (Dipta to Suprabheda)", "வாமதேவ சிவபேத ஆகமங்கள் (தீப்தம் முதல் சுப்ரபேதம்)", "वामदेव शिव-भेद आगम (दीप्त से सुप्रभेद)", "వామదేవ శివభేద ఆగమాలు (దీప్త నుండి సుప్రభేద)", ("dipta", "sukshma", "sahasra", "amsumat", "suprabheda"), "temple_architecture.jpg"),
            ("Aghora Rudra-Bheda Agamas (Vijaya to Raurava)", "அகோர ருத்ரபேத ஆகமங்கள் (விஜயம் முதல் ரௌரவம்)", "अघोर रुद्र-भेद आगम (विजय से रौरव)", "అఘోర రుద్రభేద ఆగమాలు (విజయ నుండి రౌరవ)", ("vijaya", "nisvasa", "svayambhuva", "anala", "vira", "raurava"), "grade3_pancha_bhuta_temples.jpg"),
            ("Tatpurusha Liturgical & Aesthetic Agamas (Makuta to Mukhabimba)", "தத்புருஷ ஆகமங்களும் ஆலய அழகியலும்", "तत्पुरुष आगम एवं मन्दिर सौन्दर्य", "తత్పురుష ఆగమాలు & ఆలయ సౌందర్యం", ("makuta", "vimala", "candrajnana", "chandrajnana", "mukhabimba"), "nataraja_cosmic_dance.jpg"),
            ("Isana Zenith Agamas (Prodgita, Lalita, Siddha to Vatula)", "ஈசான உச்சி ஆகமங்கள் (புரோத்கீதம் முதல் வாதுளம்)", "ईशान शिखर आगम (प्रोद्गीत से वातुल)", "ఈశాన శిఖర ఆగమాలు (ప్రోద్గీత నుండి వాతుళ)", ("prodgita", "lalita", "siddha", "santana", "sarvokta", "paramesvara", "kirana", "vatula"), "panchakshara_mandala.jpg"),
            ("Sacred Vastu, Iconography & Linga Consecration", "ஆலய வாஸ்து, சிற்ப அளவியல் & பிரதிஷ்டை", "पवित्र वास्तु, प्रतिमा एवं प्रतिष्ठापन", "పవిత్ర వాస్తు, శిల్పశాస్త్రం & ప్రతిష్ఠాపన", ("vastu", "linga", "pratishtha", "temple", "shilpa", "consecration"), "grade10_temple_chariot_festival.jpg"),
            ("Living Temple Puja, Festivals & Kumbhabhishekam", "ஆறுகால பூஜை, திருவிழாக்கள் & கும்பாபிஷேகம்", "दैनिक पूजा, उत्सव एवं कुम्भाभिषेक", "నిత్య పూజ, ఉత్సవాలు & కుంభాభిషేకం", ("puja", "festival", "utsava", "diksha", "mantra", "kumbhabhishekam"), "temple_bell_morning.jpg"),
        ],
    },
    {
        "spec_id": "vws_02",
        "series_id": "vedic-wisdom-series",
        "series_name_en": "Vedic Wisdom Series",
        "series_name_ta": "வேத ஞானத் தொடர்",
        "series_name_hi": "वैदिक ज्ञान शृंखला",
        "series_name_te": "వైదిక జ్ఞాన శ్రేణి",
        "series_num": 2,
        "is_vedic": True,
        "is_comparative_esoteric": False,
        "slug": "vedic-wisdom-series-2",
        "tier": "Research",
        "tier_ta": "வேத ஞானத் தொடர் 2",
        "portal": "university",
        "level": 7,
        "guru_id": "matha-indhirani",
        "short_en": "Vedic Wisdom Series 2: Translated Shaiva Agama Padas",
        "title_en": "Vedic Wisdom Series 2: Translated Shaiva Agama Padas — Kamika, Raurava, Mrigendra & Sarvajnanottara Chapters",
        "title_ta": "வேத ஞானத் தொடர் 2: மொழிபெயர்க்கப்பட்ட சைவ ஆகம பாதங்கள்",
        "title_hi": "वैदिक ज्ञान शृंखला 2: अनूदित शैव आगम पाद (कामिक, रौरव एवं सर्वज्ञानोत्तर)",
        "title_te": "వైదిక జ్ఞాన శ్రేణి 2: అనువదిత శైవ ఆగమ పాదాలు (కామిక, రౌరవ & సర్వజ్ఞానోత్తర)",
        "subtitle_en": "Verse-grounded chapter studies of Vidya, Kriya, Yoga, and Charya Padas across translated Shaiva Agamas",
        "subtitle_ta": "காமிகம், ரௌரவம், மிருகேந்திரம் மற்றும் சர்வஞானோத்தர ஆகமங்களின் வித்யா–கிரியா–யோக–சரியா பாதங்களின் அத்தியாய ஆய்வு",
        "stage_ta": "மொழிபெயர்க்கப்பட்ட சைவ ஆகம பாதங்களின் ஆழ்ந்த அத்தியாய ஆராய்ச்சி",
        "tradition_ta": "சைவ ஆகம சதுஷ்பாத மரபு (வித்யா, கிரியா, யோக, சரியா பாதம்)",
        "text_type_ta": "ஆகம பாத மூல அத்தியாய உரை",
        "anchor_verse_ta": "வேதமொ டாகமம் மெய்யாம் இறைவன்நூல்\nஓதும் பொதுவும் சிறப்புமென் றுன்னுக.",
        "anchor_translit": "Vedamodu Agamam meyyaam Iraivan-nool | Othum podhuvum sirappum enru unnuga.",
        "cover_image": "grade12_jivanmukti_36tattvas.jpg",
        "image_pool": [
            "grade12_jivanmukti_36tattvas.jpg", "scholar_palm_manuscript.jpg", "grade9_saiva_agamas.jpg",
            "panchakshara_mandala.jpg", "thavam_tapas_meditation.jpg", "grade10_pati_pasu_pasam.jpg",
            "shiva_tripundram.jpg", "sage_sacred_scripture.jpg",
        ],
        "chapter_themes": [
            ("Raurava Vidya Pada — 36 Siva Tattvas & Cosmic Emission", "ரௌரவ வித்யா பாதம் — 36 சிவதத்துவங்கள்", "रौरव विद्या पाद — 36 शिव तत्त्व", "రౌరవ విద్యా పాదం — 36 శివ తత్త్వాలు", ("raurava", "tattva", "vidya", "emission", "creation"), "grade12_jivanmukti_36tattvas.jpg"),
            ("Sarvajnanottara Vidya Pada — Self, Mantra & Non-Dual Knowledge", "சர்வஞானோத்தர வித்யா பாதம் — ஆன்மாவும் மந்திரமும்", "सर्वज्ञानोत्तर विद्या पाद — आत्मा एवं मन्त्र", "సర్వజ్ఞానోత్తర విద్యా పాదం — ఆత్మ & మంత్రం", ("sarvajnanottara", "self", "mantra", "atman", "non-dual"), "panchakshara_mandala.jpg"),
            ("Sarvajnanottara Yoga Pada — Breath, Nadis & Inner Union", "சர்வஞானோத்தர யோக பாதம் — நாடியும் பிராணனும்", "सर्वज्ञानोत्तर योग पाद — नाड़ी एवं प्राण", "సర్వజ్ఞానోత్తర యోగ పాదం — నాడులు & ప్రాణం", ("yoga", "prana", "nadi", "meditation", "dhyana"), "thavam_tapas_meditation.jpg"),
            ("Kamika Purva & Uttara Padas — Sacred Architecture & Rituals", "காமிக பூர்வ & உத்தர பாதங்கள் — ஆலயக் கிரியைகள்", "कामिक पूर्व एवं उत्तर पाद — आलय क्रियाएँ", "కామిక పూర్వ & ఉత్తర పాదాలు — ఆలయ క్రియలు", ("kamika", "purva", "uttara", "ritual", "puja"), "grade9_saiva_agamas.jpg"),
            ("Mrigendra & Ajita Agamic Frameworks — Pati, Pasu & Pasa", "மிருகேந்திர & அஜித ஆகம தத்துவக் கட்டமைப்பு", "मृगेन्द्र एवं अजित आगम — पति, पशु, पाश", "మృగేంద్ర & అజిత ఆగమ — పతి, పశు, పాశ", ("mrigendra", "mrugendra", "ajita", "pati", "pasu", "pasa"), "grade10_pati_pasu_pasam.jpg"),
            ("Diksha, Purification & Initiation Ceremonies", "தீக்ஷை, ஆத்மசுத்தி & ஆசாரிய மரபு", "दीक्षा, शुद्धि एवं आचार्य विधि", "దీక్ష, ఆత్మశుద్ధి & ఆచార్య విధానం", ("diksha", "initiation", "purification", "acharya", "abhisheka"), "shiva_tripundram.jpg"),
            ("Liberation, Final Absorption & Living Agamic Synthesis", "ஆன்ம ஈடேற்றமும் வாழும் ஆகம ஒருங்கிணைப்பும்", "मोक्ष, परम लय एवं आगम समन्वय", "మోక్షం, పరమ లయం & ఆగమ సమన్వయం", ("liberation", "moksha", "absorption", "mukti", "synthesis"), "sage_sacred_scripture.jpg"),
        ],
    },
    {
        "spec_id": "vws_03",
        "series_id": "vedic-wisdom-series",
        "series_name_en": "Vedic Wisdom Series",
        "series_name_ta": "வேத ஞானத் தொடர்",
        "series_name_hi": "वैदिक ज्ञान शृंखला",
        "series_name_te": "వైదిక జ్ఞాన శ్రేణి",
        "series_num": 3,
        "is_vedic": True,
        "is_comparative_esoteric": False,
        "slug": "vedic-wisdom-series-3",
        "tier": "Research",
        "tier_ta": "வேத ஞானத் தொடர் 3",
        "portal": "university",
        "level": 7,
        "guru_id": "matha-mahesuwari",
        "short_en": "Vedic Wisdom Series 3: Prasthanatraya & Advaita Vedanta Classics",
        "title_en": "Vedic Wisdom Series 3: Prasthanatraya & Advaita Vedanta Classics — Gita, Shankaracharya, Yoga Vasishtha & Narada Bhakti",
        "title_ta": "வேத ஞானத் தொடர் 3: பிரஸ்தானத்ரயமும் அத்வைத வேதாந்த நூல்களும்",
        "title_hi": "वैदिक ज्ञान शृंखला 3: प्रस्थानत्रयी एवं अद्वैत वेदान्त ग्रन्थावली",
        "title_te": "వైదిక జ్ఞాన శ్రేణి 3: ప్రస్థానత్రయం & అద్వైత వేదాంత గ్రంథావళి",
        "subtitle_en": "Direct study of Bhagavad Gita, Aparokshanubhuti, Atmabodha, Laghu Yoga Vasishtha, Patanjali Raja Yoga, and Narada Bhakti Sutras",
        "subtitle_ta": "பகவத் கீதை, அபரோக்ஷானுபூதி, ஆத்மபோதம், லகு யோக வாசிஷ்டம், ராஜயோகம், நாரத பக்தி சூத்திரம் & காமகோடி பிரதீபம்",
        "stage_ta": "உபநிடத–கீதை–பிரம்மசூத்திர அத்வைத வேதாந்தம் மற்றும் பக்தி–ராஜயோக ஒருமை",
        "tradition_ta": "பிரஸ்தானத்ரயம் — அத்வைத வேதாந்தம் & பக்தி–யோக ஒருமை",
        "text_type_ta": "வேதாந்தப் பிரகரண & பிரஸ்தானத்ரய உரை",
        "anchor_verse_ta": "ப்ரஹ்ம ஸத்யம் ஜகந்மித்யா ஜீவோ ப்ரஹ்மைவ நாபர: |\nஅநேந வேத்யம் ஸச்சாஸ்த்ரமிதி வேதாந்தடிண்டிம: ||",
        "anchor_translit": "Brahma satyam jagan-mithya jivo brahmaiva naparah | Anena vedyam sac-chastram iti vedanta-dindimah ||",
        "cover_image": "grade11_pancha_koshas.jpg",
        "image_pool": [
            "grade11_pancha_koshas.jpg", "grade11_nachiketas_yama.jpg", "grade12_nachiketas_return_enlightened.jpg",
            "thavam_tapas_meditation.jpg", "sage_sacred_scripture.jpg", "disciples_under_sacred_tree.jpg",
            "mountain_cave_tapas.jpg", "grade9_shaddarshanas_dialogue.jpg",
        ],
        "chapter_themes": [
            ("Sanatana Dharma Foundations & the Four Paths of Yoga", "சனாதன தர்ம அடித்தளமும் நான்கு யோகப் பாதைகளும்", "सनातन धर्म आधार एवं चतुर्योग", "సనాతన ధర్మ పునాది & చతుర్యోగ మార్గాలు", ("hinduism", "sanatana", "dharma", "quintessence", "beginner"), "disciples_under_sacred_tree.jpg"),
            ("Bhagavad Gita — Duty, Equanimity & Self-Surrender", "பகவத் கீதை — கடமை, சமநிலை & சரணாகதி", "भगवद्गीता — कर्तव्य, समत्व एवं शरणागति", "భగవద్గీత — కర్తవ్యం, సమత్వం & శరణాగతి", ("gita", "bhagavad", "karma", "krishna", "arjuna"), "sage_sacred_scripture.jpg"),
            ("Adi Shankaracharya's Atmabodha & Aparokshanubhuti", "ஆதி சங்கரரின் ஆத்மபோதமும் அபரோக்ஷானுபூதியும்", "आदि शंकराचार्य — आत्मबोध एवं अपरोक्षानुभूति", "ఆది శంకరాచార్యుల ఆత్మబోధ & అపరోక్షానుభూతి", ("shankara", "sankaracharya", "atmabodha", "aparokshanubhuti", "self-knowledge", "self-realization"), "grade11_pancha_koshas.jpg"),
            ("Laghu Yoga Vasishtha — Mind Mastery & Seven Jnana Bhumikas", "லகு யோக வாசிஷ்டம் — மனோநாசமும் ஞான பூமிகளும்", "लघु योगवासिष्ठ — मनोनाश एवं सप्त ज्ञानभूमिकाएँ", "లఘు యోగవాసిష్ఠం — మనోనాశం & సప్త జ్ఞానభూమికలు", ("vasishtha", "vasishta", "bhumika", "rama", "vasana"), "mountain_cave_tapas.jpg"),
            ("Raja Yoga & Patanjali Samadhi Pada — Chitta Vritti Nirodha", "ராஜயோகம் & பதஞ்சலி சமாதி பாதம்", "राजयोग एवं पतञ्जलि समाधि पाद", "రాజయోగం & పతంజలి సమాధి పాదం", ("raja yoga", "samadhi", "patanjali", "vritti", "dharana"), "thavam_tapas_meditation.jpg"),
            ("Narada Bhakti Sutras — Supreme Devotion & Eleven Asaktis", "நாரத பக்தி சூத்திரம் — பராபக்தியும் பதினொரு ஆசக்திகளும்", "नारद भक्ति सूत्र — पराभक्ति एवं एकादश आसक्तियाँ", "నారద భక్తి సూత్రాలు — పరాభక్తి & ఏకాదశ ఆసక్తులు", ("narada", "bhakti", "devotion", "love", "sutra"), "grade11_nachiketas_yama.jpg"),
            ("Living Advaita, Kanchi Kamakoti Wisdom & Jivanmukti", "வாழும் அத்வைதம், காஞ்சி காமகோடி மரபு & ஜீவன்முக்தி", "जीवन्त अद्वैत, काञ्ची कामकोटि एवं जीवन्मुक्ति", "జీవంత అద్వైతం, కాంచీ కామకోటి & జీవన్ముక్తి", ("kamakoti", "kanchi", "jivanmukti", "vedanta", "brahman"), "grade12_nachiketas_return_enlightened.jpg"),
        ],
    },
    {
        "spec_id": "vws_04",
        "series_id": "vedic-wisdom-series",
        "series_name_en": "Vedic Wisdom Series",
        "series_name_ta": "வேத ஞானத் தொடர்",
        "series_name_hi": "वैदिक ज्ञान शृंखला",
        "series_name_te": "వైదిక జ్ఞాన శ్రేణి",
        "series_num": 4,
        "is_vedic": True,
        "is_comparative_esoteric": False,
        "slug": "vedic-wisdom-series-4",
        "tier": "Research",
        "tier_ta": "வேத ஞானத் தொடர் 4",
        "portal": "university",
        "level": 5,
        "guru_id": "matha-mahesuwari",
        "short_en": "Vedic Wisdom Series 4: Eelam Saiva Neri & Siva Gnana Bodham",
        "title_en": "Vedic Wisdom Series 4: Eelam Saiva Neri & Siva Gnana Bodham — Jaffna & Sri Lankan Saiva Siddhanta Curriculum",
        "title_ta": "வேத ஞானத் தொடர் 4: ஈழத்துச் சைவ நெறியும் சிவஞான போதமும்",
        "title_hi": "वैदिक ज्ञान शृंखला 4: ईलम शैव नेरि एवं शिवज्ञान बोधम्",
        "title_te": "వైదిక జ్ఞాన శ్రేణి 4: ఈళం శైవ నెరి & శివజ్ఞాన బోధం",
        "subtitle_en": "Structured study of Sri Lankan & Jaffna Saiva Neri textbooks, Arumuka Navalar's methodology, Pancha Ishwarams, and Saiva Siddhanta",
        "subtitle_ta": "இலங்கை மற்றும் யாழ்ப்பாணச் சைவ நெறிப் பாடநூல்கள், ஆறுமுக நாவலர் மரபு, பஞ்ச ஈச்சரங்கள் மற்றும் பதி–பசு–பாச தத்துவம்",
        "stage_ta": "ஈழத்துச் சைவ நெறிப் பாடத்திட்டம், நாவலர் நெறி & சைவ சித்தாந்த அடிப்படை",
        "tradition_ta": "ஈழத்துச் சைவ சித்தாந்தம் — ஆறுமுக நாவலர் மரபு",
        "text_type_ta": "ஈழத்துச் சைவ நெறிப் பாடநூல் பகுதி",
        "anchor_verse_ta": "அவன் அவள் அது எனும் அவை மூவினைமையின்\nதோற்றிய திதியே ஒடுங்கி மலத்து உளதாம்\nஅந்தம் ஆதி என்மனார் புலவர்.",
        "anchor_translit": "Avan aval adhu enum avai moovinaimaiyin | Thotriya thithiye odungi malaththu uladhaam | Antham aadhi enmanaar pulavar.",
        "cover_image": "grade10_pati_pasu_pasam.jpg",
        "image_pool": [
            "grade10_pati_pasu_pasam.jpg", "grade8_meykanda_sastras.jpg", "grade3_naalvar_saints.jpg",
            "dharma_07_family_evening_thevaram.jpg", "dharma_17_learning_scriptures_olai_chuvadi.jpg",
            "shiva_tripundram.jpg", "temple_bell_morning.jpg", "grade4_appar_service.jpg",
        ],
        "chapter_themes": [
            ("Foundations of Saiva Neri — Daily Sacred Habits & Vibhuti", "சைவ நெறி அடிப்படை — திருநீறு & அன்றாட வழிபாடு", "शैव नेरि आधार — विभूति एवं नित्य आचार", "శైవ నెరి పునాది — విభూతి & నిత్య ఆచారం", ("saiva", "neri", "vibhuti", "grade 6", "grade 7", "daily"), "shiva_tripundram.jpg"),
            ("Pati, Pasu & Pasa — Core Saiva Siddhanta Metaphysics", "பதி, பசு, பாசம் — சைவ சித்தாந்த முப்பொருள் உண்மை", "पति, पशु एवं पाश — शैव सिद्धान्त तत्त्व", "పతి, పశు & పాశం — శైవ సిద్ధాంత తత్త్వం", ("pati", "pasu", "pasa", "siddhanta", "bodham", "tattva"), "grade10_pati_pasu_pasam.jpg"),
            ("The Four Paths — Charya, Kriya, Yoga & Jnana in Practice", "சரியை, கிரியை, யோகம், ஞானம் — நால்வகை நெறிகள்", "चर्या, क्रिया, योग एवं ज्ञान — चतुर्मार्ग", "చర్య, క్రియ, యోగం & జ్ఞానం — నాలుగు మార్గాలు", ("charya", "kriya", "yoga", "jnana", "path", "grade 8"), "grade8_meykanda_sastras.jpg"),
            ("Saiva Samaya Kuravars & Panniru Thirumurai Heritage", "சமயக் குரவர் நால்வரும் பன்னிரு திருமுறை மரபும்", "शैव समय कुरवर एवं पन्निरु तिरुमुरै", "శైవ సమయ కురవర్లు & పన్నిరు తిరుమురై", ("sambandar", "appar", "sundarar", "manikkavasagar", "thirumurai", "grade 9"), "grade3_naalvar_saints.jpg"),
            ("Temple Worship, Festivals, Vows & Sacred Calendar", "திருக்கோயில் வழிபாடு, விரதங்கள் & திருவிழாக்கள்", "मन्दिर उपासना, व्रत एवं उत्सव", "ఆలయ ఆరాధన, వ్రతాలు & ఉత్సవాలు", ("temple", "viratham", "festival", "puja", "shivaratri", "grade 10"), "temple_bell_morning.jpg"),
            ("Arumuka Navalar, Eelam Saiva Revival & Pancha Ishwarams", "ஆறுமுக நாவலர், ஈழத்துச் சைவ மறுமலர்ச்சி & பஞ்ச ஈச்சரங்கள்", "आरुमुग नावलर, ईलम शैव पुनर्जागरण एवं पञ्च ईश्वरम्", "ఆరుముగ నావలర్, ఈళం శైవ పునరుజ్జీవనం & పంచ ఈశ్వరాలు", ("navalar", "eelam", "jaffna", "ishwaram", "grade 11", "srilanka"), "dharma_17_learning_scriptures_olai_chuvadi.jpg"),
            ("Saiva Ethical Citizenship, Compassion & Family Dharma", "சைவ அறவாழ்வு, ஜீவகாருண்யம் & குடும்ப தர்மம்", "शैव नैतिक जीवन, करुणा एवं पारिवारिक धर्म", "శైవ నైతిక జీవనం, కరుణ & కుటుంబ ధర్మం", ("ethics", "compassion", "family", "sinthanaigal", "dharma", "virtue"), "dharma_07_family_evening_thevaram.jpg"),
        ],
    },
    {
        "spec_id": "vws_05",
        "series_id": "vedic-wisdom-series",
        "series_name_en": "Vedic Wisdom Series",
        "series_name_ta": "வேத ஞானத் தொடர்",
        "series_name_hi": "वैदिक ज्ञान शृंखला",
        "series_name_te": "వైదిక జ్ఞాన శ్రేణి",
        "series_num": 5,
        "is_vedic": True,
        "is_comparative_esoteric": False,
        "slug": "vedic-wisdom-series-5",
        "tier": "Research",
        "tier_ta": "வேத ஞானத் தொடர் 5",
        "portal": "university",
        "level": 6,
        "guru_id": "matha-mahesuwari",
        "short_en": "Vedic Wisdom Series 5: Surrendering Self — Tamil Saiva & Siddha Devotional Treasury",
        "title_en": "Vedic Wisdom Series 5: Surrendering Self — Tamil Saiva, Sangam, Purana & Siddha Devotional Treasury",
        "title_ta": "வேத ஞானத் தொடர் 5: சரணாகதி — தமிழ் சைவ & சித்தர் பக்திக் கருவூலம்",
        "title_hi": "वैदिक ज्ञान शृंखला 5: शरणागति — तमिल शैव एवं सिद्ध भक्ति कोष",
        "title_te": "వైదిక జ్ఞాన శ్రేణి 5: శరణాగతి — తమిళ శైవ & సిద్ధ భక్తి నిధి",
        "subtitle_en": "Curated synthesis of 1,700+ digitized Project Madurai & Tamil spiritual classics spanning Kanda Puranam, Sangam ethics, Alwars, Nayanars, and Siddhar wisdom",
        "subtitle_ta": "மதுரைத் திட்டம் மற்றும் தமிழ் ஆன்மிகப் பெருநூல்களிலிருந்து தொகுக்கப்பட்ட கந்த புராணம், சங்க அறம், திருமுறை, ஆழ்வார் மற்றும் சித்தர் சரணாகதிக் கருவூலம்",
        "stage_ta": "தமிழ் சைவ–வைணவ–சங்க–சித்தர் ஆன்மிகப் பெருங்கருவூலம்",
        "tradition_ta": "தமிழ் பக்தி, சங்க அறம் & சித்தர் சரணாகதி மரபு",
        "text_type_ta": "தமிழ் ஆன்மிக & இலக்கிய மூலத் தொகுப்பு",
        "anchor_verse_ta": "அன்பே சிவமாவது ஆரும் அறிகிலார்\nஅன்பே சிவமாவது ஆரும் அறிந்தபின்\nஅன்பே சிவமாய் அமர்ந்திருப் பாரே.",
        "anchor_translit": "Anbe Sivam aavadhu aarum arigilaar | Anbe Sivam aavadhu aarum arindhapin | Anbe Sivamaay amarndhiruppaare.",
        "cover_image": "grade5_manikkavasagar_thiruvasagam.jpg",
        "image_pool": [
            "grade5_manikkavasagar_thiruvasagam.jpg", "grade12_thayumanavar_universal.jpg",
            "grade12_vallalar_light_dissolution.jpg", "grade8_pattinathar_renunciation.jpg",
            "grade8_karaikkal_ammaiyar_kailash.jpg", "grade7_periyapuranam_sekkizhar.jpg",
            "grade3_avvaiyar_athiyaman_amla.jpg", "universal_anjali_prayer.jpg",
        ],
        "chapter_themes": [
            ("Saranagathi & Grace in Thirumurai & Thiruvasagam", "திருமுறை மற்றும் திருவாசகத்தில் சரணாகதி அருள்", "तिरुमुरै एवं तिरुवाचगम् में शरणागति", "తిరుమురై & తిరువాచకంలో శరణాగతి", ("thiruvasagam", "thevaram", "siva", "surrender", "bhakti", "thirumurai"), "grade5_manikkavasagar_thiruvasagam.jpg"),
            ("Kanda Puranam, Periyapuranam & Sacred Tamil Puranas", "கந்த புராணம், பெரியபுராணம் & தமிழ் புராண மரபு", "कन्द पुराण, पेरियपुराणम् एवं तमिल पुराण", "కంద పురాణం, పెరియపురాణం & తమిళ పురాణాలు", ("puranam", "kanda", "kantapuranam", "periyapuranam", "murugan"), "grade7_periyapuranam_sekkizhar.jpg"),
            ("Sangam Virtue, Patinenkilkanakku & Didactic Ethics", "சங்க அறம் & பதினெண்கீழ்க்கணக்கு நீதி நூல்கள்", "संगम नैतिकता एवं नीति ग्रन्थ", "సంగం ధర్మం & నీతి గ్రంథాలు", ("sangam", "avvaiyar", "naladiyar", "purananuru", "kural", "ethics"), "grade3_avvaiyar_athiyaman_amla.jpg"),
            ("Divya Prabandham, Alwar Bhakti & Vaishnava Surrender", "திவ்வியப் பிரபந்தம் & ஆழ்வார்களின் சரணாகதி நெறி", "दिव्य प्रबन्धम् एवं आलवार भक्ति", "దివ్య ప్రబంధం & ఆళ్వార్ల శరణాగతి", ("alwar", "azhwar", "prabandham", "vishnu", "krishna", "rama", "kamba"), "universal_anjali_prayer.jpg"),
            ("Tamil Siddhar Mysticism, Pattinathar & Thayumanavar", "தமிழ் சித்தர் மெய்ஞ்ஞானம், பட்டினத்தார் & தாயுமானவர்", "तमिल सिद्ध रहस्यवाद, पट्टिनत्तार एवं तायुमानवर", "తమిళ సిద్ధుల తత్త్వం, పట్టినత్తార్ & తాయుమానవర్", ("siddhar", "pattinathar", "thayumanavar", "tirumantiram", "mystic"), "grade12_thayumanavar_universal.jpg"),
            ("Vallalar's Thiruvarutpa & Universal Compassion (Sanmargam)", "வள்ளலாரின் திருவருட்பா & ஜீவகாருண்ய சன்மார்க்கம்", "वल्लालर का तिरुवरुट्पा एवं जीवकारुण्य", "వళ్ళలార్ తిరువరుట్పా & జీవకారుణ్య సన్మార్గం", ("vallalar", "thiruvarutpa", "arutpa", "compassion", "jyothi"), "grade12_vallalar_light_dissolution.jpg"),
            ("Living Surrender — Integrating Tamil Classics in Daily Life", "வாழும் சரணாகதி — அன்றாட வாழ்வில் தமிழ் ஞானம்", "जीवन्त शरणागति — दैनिक जीवन में तमिल ज्ञान", "జీవంత శరణాగతి — నిత్య జీవనంలో తమిళ జ్ఞానం", ("daily", "life", "peace", "truth", "devotion", "guru"), "grade8_karaikkal_ammaiyar_kailash.jpg"),
        ],
    },
    {
        "spec_id": "vws_06",
        "series_id": "vedic-wisdom-series",
        "series_name_en": "Vedic Wisdom Series",
        "series_name_ta": "வேத ஞானத் தொடர்",
        "series_name_hi": "वैदिक ज्ञान शृंखला",
        "series_name_te": "వైదిక జ్ఞాన శ్రేణి",
        "series_num": 6,
        "is_vedic": True,
        "is_comparative_esoteric": False,
        "slug": "vedic-wisdom-series-6",
        "tier": "Research",
        "tier_ta": "வேத ஞானத் தொடர் 6",
        "portal": "university",
        "level": 6,
        "guru_id": "matha-indhirani",
        "short_en": "Vedic Wisdom Series 6: Kaumara & Shaktha Classical Hymns",
        "title_en": "Vedic Wisdom Series 6: Kaumara, Shaktha & Saintly Arivurai Classical Hymns",
        "title_ta": "வேத ஞானத் தொடர் 6: கௌமார, சாக்த & நாயன்மார் அறிவுரை நூல்கள்",
        "title_hi": "वैदिक ज्ञान शृंखला 6: कौमार, शाक्त एवं सन्त उपदेश स्तोत्र",
        "title_te": "వైదిక జ్ఞాన శ్రేణి 6: కౌమార, శాక్త & మహాత్ముల ఉపదేశ స్తోత్రాలు",
        "subtitle_en": "Devotional blessings, Kaumara grace, Shaktha radiance, and Mahan Nayanar & Alwar Arivurai Aasi Nool wisdom discourses",
        "subtitle_ta": "முருகன் அருள், சக்தி வழிபாடு மற்றும் நாயன்மார்–ஆழ்வார் மகான்கள் அருளிய அறிவுரை ஆசி நூல்களின் ஆழ்ந்த தொகுப்பு",
        "stage_ta": "கௌமார–சாக்த பக்திப் பாடல்களும் மகான்கள் அருளிய அறிவுரை ஆசி நூல்களும்",
        "tradition_ta": "கௌமார, சாக்த & நாயன்மார்–ஆழ்வார் அருளுரை மரபு",
        "text_type_ta": "கௌமார–சாக்த & மகான் அறிவுரை ஆசி நூல்",
        "anchor_verse_ta": "உருவாய் அருவாய் உளதாய் இலதாய்\nமருவாய் மலராய் மணியாய் ஒளியாய்\nகருவாய் உயிராய் கதியாய் விதியாய்\nகுருவாய் வருவாய் அருள்வாய் குகனே.",
        "anchor_translit": "Uruvaay aruvaay uladhaay iladhaay | Maruvaay malaraay maniyaay oliyaay | Karuvaay uyiraay kadhiyaay vidhiyaay | Guruvaay varuvaay arulvaay Guhane.",
        "cover_image": "grade10_arunagirinathar_murugan_grace.jpg",
        "image_pool": [
            "grade10_arunagirinathar_murugan_grace.jpg", "sacred_peacock_grove.jpg",
            "grade7_kannappa_nayanar_supreme_love.jpg", "grade4_nandanar_nandi_miracle.jpg",
            "grade5_sundarar_thiruvarur.jpg", "grade3_sambandar_divine_milk.jpg",
            "grade9_siruthondar_divine_guest.jpg", "temple_bell_morning.jpg",
        ],
        "chapter_themes": [
            ("Kaumara Grace — Lord Murugan, Vel & Arunagirinathar", "கௌமார அருள் — முருகப்பெருமான் & அருணகிரிநாதர்", "कौमार कृपा — भगवान मुरुगन एवं अरुणगिरिनाथर", "కౌమార అనుగ్రహం — మురుగన్ & అరుణగిరినాథర్", ("muruga", "murugan", "kandhar", "anuboothi", "kaumara", "vel"), "grade10_arunagirinathar_murugan_grace.jpg"),
            ("Shaktha Radiance — Devi, Abhirami & Divine Mother Grace", "சாக்த ஒளி — அம்பிகை & அபிராமி அருள்", "शाक्त तेज — देवी एवं दिव्य मातृ कृपा", "శాక్త తేజస్సు — దేవీ & దివ్య మాతృ కృప", ("shaktha", "devi", "amman", "andaal", "andal", "mother"), "sacred_peacock_grove.jpg"),
            ("Nayanar Saints' Arivurai — Fearless Devotion & Service", "நாயன்மார்கள் அறிவுரை — அஞ்சா பக்தியும் தொண்டும்", "नयनमार सन्तों का उपदेश — निर्भय भक्ति एवं सेवा", "నాయనార్ల ఉపదేశం — నిర్భయ భక్తి & సేవ", ("nayanar", "pugalthunai", "narasinga", "siruthondar", "appar"), "grade7_kannappa_nayanar_supreme_love.jpg"),
            ("Alwar Saints' Arivurai — Periyalwar, Nammalwar & Andal", "ஆழ்வார்கள் அறிவுரை — பெரியாழ்வார், நம்மாழ்வார் & ஆண்டாள்", "आलवार सन्तों का उपदेश — पेरियालवार, नम्मालवार एवं आण्डाल", "ఆళ్వార్ల ఉపదేశం — పెరియాళ్వార్, నమ్మాళ్వార్ & ఆండాళ్", ("alwar", "aalwar", "periyaalwar", "nammaalwar", "andaal"), "grade3_sambandar_divine_milk.jpg"),
            ("Siddha-Nayanar Synthesis — Thirumoolar & Mystical Blessings", "சித்த–நாயன்மார் ஒருமை — திருமூலர் ஆசி நூல்", "सिद्ध-नयनमार समन्वय — तिरुमूलर आशीर्वाद", "సిద్ధ-నాయనార్ సమన్వయం — తిరుమూలర్ ఆశీర్వచనం", ("thirumoola", "moolar", "siddha", "siva", "aasi"), "grade5_sundarar_thiruvarur.jpg"),
            ("Discipline of Speech, Humility & Temple Service", "சொல் தூய்மை, பணிவு & திருக்கோயில் தொண்டு", "वाणी शुद्धि, विनम्रता एवं मन्दिर सेवा", "వాక్శుద్ధి, వినయం & ఆలయ సేవ", ("service", "humility", "temple", "arivurai", "virtue"), "grade4_nandanar_nandi_miracle.jpg"),
            ("Blessings for Daily Righteous Living (Aasi Nool Synthesis)", "அன்றாட அறவாழ்விற்கான மகான்கள் ஆசி நூல் தொகுப்பு", "दैनिक धर्ममय जीवन हेतु सन्त आशीर्वाद", "నిత్య ధర్మ జీవనానికి మహాత్ముల ఆశీస్సులు", ("aasi", "asi", "nool", "mahan", "blessing"), "grade9_siruthondar_divine_guest.jpg"),
        ],
    },
    {
        "spec_id": "vws_07",
        "series_id": "vedic-wisdom-series",
        "series_name_en": "Vedic Wisdom Series",
        "series_name_ta": "வேத ஞானத் தொடர்",
        "series_name_hi": "वैदिक ज्ञान शृंखला",
        "series_name_te": "వైదిక జ్ఞాన శ్రేణి",
        "series_num": 7,
        "is_vedic": True,
        "is_comparative_esoteric": False,
        "slug": "vedic-wisdom-series-7",
        "tier": "Research",
        "tier_ta": "வேத ஞானத் தொடர் 7",
        "portal": "university",
        "level": 7,
        "guru_id": "rishi-agaththiyar",
        "short_en": "Vedic Wisdom Series 7: Thirumurai, Agathiyar & Guru Kudil Vasam Heritage",
        "title_en": "Vedic Wisdom Series 7: Thirumurai, Agathiyar & Guru Kudil Vasam Heritage — First Thirumurai, Siddha Wisdom & Chinmaya Theepikai",
        "title_ta": "வேத ஞானத் தொடர் 7: திருமுறை, அகத்தியர் & குரு குடில் வாசம் மரபு",
        "title_hi": "वैदिक ज्ञान शृंखला 7: तिरुमुरै, अगस्त्य एवं गुरु कुटिल वासम परम्परा",
        "title_te": "వైదిక జ్ఞాన శ్రేణి 7: తిరుమురై, అగస్త్య & గురు కుటిల్ వాసం వారసత్వం",
        "subtitle_en": "Mudhal Thirumurai (Sambandar), Agathiyar Poorana Soothram 216, Sivavaakkiyam, Korakkar, Nandheesar & Chinmaya Theepikai",
        "subtitle_ta": "முதல் திருமுறைப் பதிகங்கள், அகத்தியர் பூரண சூத்திரம் 216, சிவவாக்கியம், கோரக்கர், நந்தீசர் அட்டமா சித்து & சின்மய தீபிகை",
        "stage_ta": "முதல் திருமுறைப் பதிகங்களும் பதினெண் சித்தர் அகத்தியர் ஞான மரபும்",
        "tradition_ta": "பதினெண் சித்தர் — அகத்தியர் & திருஞானசம்பந்தர் திருமுறை மரபு",
        "text_type_ta": "திருமுறை & சித்தர் ஞான சூத்திர உரை",
        "anchor_verse_ta": "தோடுடைய செவியன் விடையேறி ஓர் தூவெண் மதிசூடிக்\nகாடுடைய சுடலைப் பொடிபூசி என் உள்ளம் கவர் கள்வன்.",
        "anchor_translit": "Thodudaiya seviyan vidaiyeri or thooven madhisoodi | Kaadudaiya sudalaip podipoosi en ullam kavar kalvan.",
        "cover_image": "grade6_thirumoolar_tapas.jpg",
        "image_pool": [
            "grade6_thirumoolar_tapas.jpg", "grade3_sambandar_divine_milk.jpg", "mountain_cave_tapas.jpg",
            "western_ghats_hermitage.jpg", "siddha_herbal_wisdom.jpg", "grade9_body_is_temple.jpg",
            "grade6_thirumoolar_cattle_compassion.jpg", "thavam_tapas_meditation.jpg",
        ],
        "chapter_themes": [
            ("Mudhal Thirumurai Part I — Sambandar's Sacred Pathigams (1–66)", "முதல் திருமுறை முதற்பகுதி — சம்பந்தர் பதிகங்கள் (1–66)", "प्रथम तिरुमुरै भाग 1 — सम्बन्दर पदिगम्", "మొదటి తిరుమురై భాగం 1 — సంబంధర్ పదిగాలు", ("thirumurai01_1", "முதற்பகுதி", "sambandar", "1 - 66"), "grade3_sambandar_divine_milk.jpg"),
            ("Mudhal Thirumurai Part II — Temple Praise & Sonic Grace (67–136)", "முதல் திருமுறை இரண்டாம் பகுதி — திருத்தலப் பதிகங்கள் (67–136)", "प्रथम तिरुमुरै भाग 2 — तीर्थ स्तुति", "మొదటి తిరుమురై భాగం 2 — క్షేత్ర స్తుతి", ("thirumurai01_2", "இரண்டாம் பகுதி", "67 - 136"), "grade6_thirumoolar_cattle_compassion.jpg"),
            ("Agathiyar Poorana Soothram 216 & Siththukkal", "அகத்தியர் பூரண சூத்திரம் 216 & சித்துக்கள்", "अगस्त्य पूर्ण सूत्र 216 एवं सिद्धियाँ", "అగస్త్య పూర్ణ సూత్రం 216 & సిద్ధులు", ("agathiyar", "akathiyar", "poorana", "soothram", "siththukkal", "aarudam"), "western_ghats_hermitage.jpg"),
            ("Sivavaakkiyam — Direct Inner Realization Beyond Form", "சிவவாக்கியம் — அகக்கோயில் மெய்ஞ்ஞானம்", "शिववाक्यम् — अन्तर्मन्दिर आत्मज्ञान", "శివవాక్యం — అంతరాలయ ఆత్మజ్ఞానం", ("sivavaakkiyam", "சிவவாக்கியம்", "inner"), "grade9_body_is_temple.jpg"),
            ("Korakkar Ravimekalai & Nandheesar Ashtama Siddhu", "கோரக்கர் ரவிமேகலை 75 & நந்தீசர் அட்டமா சித்து", "कोरक्कर रविमेखलै एवं नन्दीश्वर अष्टमहासिद्धि", "కోరక్కర్ రవిమేఖలై & నందీశ్వర అష్టమహాసిద్ధులు", ("ravimekalai", "korakkar", "nandheesar", "ashtama", "siddhu"), "mountain_cave_tapas.jpg"),
            ("Subramaniar Gnanam & Chinmaya Theepikai", "சுப்ரமணியர் ஞானம் & சின்மய தீபிகை", "सुब्रह्मण्यर ज्ञानम् एवं चिन्मय दीपिका", "సుబ్రహ్మణ్యర్ జ్ఞానం & చిన్మయ దీపిక", ("subramaniar", "amuthkalai", "chinmaya", "theepikai"), "grade6_thirumoolar_tapas.jpg"),
            ("Guru Kudil Vasam — Integrating Siddha Discipline & Time-Cycles", "குரு குடில் வாசம் — சித்தர் ஒழுக்கமும் பஞ்சபட்சி மரபும்", "गुरु कुटिल वासम — सिद्ध अनुशासन समन्वय", "గురు కుటిల్ వాసం — సిద్ధ క్రమశిక్షణ సమన్వయం", ("kudil", "vasam", "பஞ்ச", "pancha", "guru"), "thavam_tapas_meditation.jpg"),
        ],
    },
    {
        "spec_id": "vws_08",
        "series_id": "vedic-wisdom-series",
        "series_name_en": "Vedic Wisdom Series",
        "series_name_ta": "வேத ஞானத் தொடர்",
        "series_name_hi": "वैदिक ज्ञान शृंखला",
        "series_name_te": "వైదిక జ్ఞాన శ్రేణి",
        "series_num": 8,
        "is_vedic": True,
        "is_comparative_esoteric": False,
        "slug": "vedic-wisdom-series-8",
        "tier": "Research",
        "tier_ta": "வேத ஞானத் தொடர் 8",
        "portal": "university",
        "level": 5,
        "guru_id": "matha-pirami",
        "short_en": "Vedic Wisdom Series 8: Thirukkural Comparative Editions & Sacred Stotras",
        "title_en": "Vedic Wisdom Series 8: Thirukkural Comparative Editions, Tamil Ethical Manuals & Sacred Stotras",
        "title_ta": "வேத ஞானத் தொடர் 8: திருக்குறள் ஒப்பீட்டுப் பதிப்புகளும் ஸ்தோத்திரங்களும்",
        "title_hi": "वैदिक ज्ञान शृंखला 8: तिरुक्कुरल तुलनात्मक संस्करण एवं पावन स्तोत्र",
        "title_te": "వైదిక జ్ఞాన శ్రేణి 8: తిరుక్కురల్ తులనాత్మక సంపుటి & పవిత్ర స్తోత్రాలు",
        "subtitle_en": "Thirukkural (Arathuppal, Porutpal, Kamathuppal), Thirumurugaatruppadai, Vishnu Sahasranama, Avvaiyar Nalvazhi, Nanneri & VOC Meyyaram",
        "subtitle_ta": "திருக்குறள் முப்பால், திருமுருகாற்றுப்படை, விஷ்ணு சஹஸ்ரநாமம், ஔவையார் நல்வழி, நன்னெறி மற்றும் வ.உ.சி. மெய்யறம்",
        "stage_ta": "திருக்குறள், தமிழ் நீதி இலக்கியம் & புனித ஸ்தோத்திர மரபு",
        "tradition_ta": "திருவள்ளுவர், நக்கீரர், ஔவையார் & வேத ஸ்தோத்திர மரபு",
        "text_type_ta": "அறநூல் & புனித ஸ்தோத்திர உரை",
        "anchor_verse_ta": "அகர முதல எழுத்தெல்லாம் ஆதி\nபகவன் முதற்றே உலகு.",
        "anchor_translit": "Agara mudhala ezhuththellaam aadhi | Bhagavan mudhatre ulagu.",
        "cover_image": "thirukkural_valluvar.jpg",
        "image_pool": [
            "thirukkural_valluvar.jpg", "wise_counsel_nobility.jpg", "dharma_01_morning_parent_reverence.jpg",
            "dharma_10_truthful_merchant_dharma.jpg", "dharma_18_forgiveness_resolving_dispute.jpg",
            "dharma_19_frugal_noble_living.jpg", "universal_anjali_prayer.jpg", "grade3_avvaiyar_athiyaman_amla.jpg",
        ],
        "chapter_themes": [
            ("Thirukkural Arathuppal — Domestic & Ascetic Virtue", "திருக்குறள் அறத்துப்பால் — இல்லறமும் துறவறமும்", "तिरुक्कुरल अरत्तुप्पाल — गृहस्थ एवं संन्यास धर्म", "తిరుక్కురల్ అరత్తుప్పాల్ — గృహస్థ & తపోధర్మం", ("thirukkural", "kural", "virtue", "aram", "dharma"), "thirukkural_valluvar.jpg"),
            ("Thirukkural Porutpal — Civic Wisdom, Friendship & Nobility", "திருக்குறள் பொருட்பால் — அறிவுடைமை, நட்பு & சான்றாண்மை", "तिरुक्कुरल पोरुट्पाल — विवेक, मित्रता एवं सज्जनता", "తిరుక్కురల్ పొరుట్పాల్ — వివేకం, మైత్రి & సజ్జనత్వం", ("porutpal", "wisdom", "friend", "king", "civic"), "wise_counsel_nobility.jpg"),
            ("VOC Meyyaram — Student Character & Ethical Self-Governance", "வ.உ.சி. மெய்யறம் — மாணவரியலும் அற ஒழுக்கமும்", "व.उ.चि. मैय्यरम् — विद्यार्थी चरित्र एवं नैतिकता", "వ.ఉ.చి. మెయ్యరం — విద్యార్థి శీలం & నైతికత", ("மெய்யறம்", "meyyaram", "student", "மாணவரியல்"), "dharma_01_morning_parent_reverence.jpg"),
            ("Avvaiyar Nalvazhi & Sivaprakasar Nanneri", "ஔவையார் நல்வழி & சிவப்பிரகாசர் நன்னெறி", "औवैयार नल्वड़ि एवं नन्नेरि नीति", "అవ్వైయార్ నల్వళి & నన్నెరి నీతి", ("nalvali", "நல்வழி", "நன்னெறி", "nanneri", "avvaiyar"), "grade3_avvaiyar_athiyaman_amla.jpg"),
            ("Thirumurugaatruppadai — Nakkeerar's Guide to the Six Abodes", "திருமுருகாற்றுப்படை — அறுபடை வீடு வழிகாட்டி", "तिरुमुरुगाट्रुप्पडै — षड्-आधार दर्शन", "తిరుమురుగాట్రుపడై — ఆరు క్షేత్రాల దర్శనం", ("thirumurukarupaddai", "திருமுறுகற்றுபடை", "muruga", "nakkeerar", "navalar"), "dharma_10_truthful_merchant_dharma.jpg"),
            ("Vishnu Sahasranama Stotram — Thousand Names of Cosmic Order", "விஷ்ணு சஹஸ்ரநாம ஸ்தோத்திரம் — ஆயிரம் திருநாமங்கள்", "विष्णु सहस्रनाम स्तोत्रम् — सहस्र दिव्य नाम", "విష్ణు సహస్రనామ స్తోత్రం — వేయి దివ్య నామాలు", ("vishnu", "sahasranama", "saharanama", "stothram", "mantra"), "universal_anjali_prayer.jpg"),
            ("Kandhar Anubhoothi & Daily Stotra Contemplation", "கந்தர் அனுபூதி & அன்றாட ஸ்தோத்திர சிந்தனை", "कन्दर अनुभूति एवं दैनिक स्तोत्र मनन", "కందర్ అనుభూతి & నిత్య స్తోత్ర ధ్యానం", ("anuboothi", "கந்தர்", "mantras", "stotra", "prayer"), "dharma_19_frugal_noble_living.jpg"),
        ],
    },
    {
        "spec_id": "vws_09",
        "series_id": "vedic-wisdom-series",
        "series_name_en": "Vedic Wisdom Series",
        "series_name_ta": "வேத ஞானத் தொடர்",
        "series_name_hi": "वैदिक ज्ञान शृंखला",
        "series_name_te": "వైదిక జ్ఞాన శ్రేణి",
        "series_num": 9,
        "is_vedic": True,
        "is_comparative_esoteric": False,
        "slug": "vedic-wisdom-series-9",
        "tier": "Research",
        "tier_ta": "வேத ஞானத் தொடர் 9",
        "portal": "university",
        "level": 5,
        "guru_id": "matha-vaishnavi",
        "short_en": "Vedic Wisdom Series 9: Itihasa Dharma, Lord Siva Worship & 63 Nayanars",
        "title_en": "Vedic Wisdom Series 9: Itihasa Dharma, Lord Siva Worship, Sanmarga Stories & 63 Nayanar Saints",
        "title_ta": "வேத ஞானத் தொடர் 9: இதிகாச தர்மம், சிவவழிபாடு & அறுபத்து மூவர்",
        "title_hi": "वैदिक ज्ञान शृंखला 9: इतिहास धर्म, शिव उपासना एवं 63 नयनमार सन्त",
        "title_te": "వైదిక జ్ఞాన శ్రేణి 9: ఇతిహాస ధర్మం, శివారాధన & 63 నాయనార్లు",
        "subtitle_en": "Lives of the 63 Nayanar Saints, Swami Sivananda's Lord Siva and His Worship, Sanmarga Bodhini & Eelam moral tales",
        "subtitle_ta": "அறுபத்து மூன்று நாயன்மார்கள் வரலாறு, சிவபெருமான் வழிபாட்டு தத்துவம், சன்மார்க்க போதினி & ஈழத்து அறக்கதைகள்",
        "stage_ta": "இதிகாச தர்மம், சிவவழிபாட்டுப் பொருள் & நாயன்மார் பக்தி வரலாறு",
        "tradition_ta": "பெரியபுராணம், இதிகாச தர்மம் & சைவ பக்தி மரபு",
        "text_type_ta": "நாயன்மார் வரலாறு & சிவவழிபாட்டு உரை",
        "anchor_verse_ta": "உலகெலாம் உணர்ந்து ஓதற்கரியவன்\nநிலவுலாவிய நீர்மலி வேணியன்\nஅலகில் சோதியன் அம்பலத்தாடுவான்\nமலர் சிலம்படி வாழ்த்தி வணங்குவாம்.",
        "anchor_translit": "Ulagelaam unarndhu odharkariyavan | Nilavulaaviya neermali veniyan | Alagil sodhiyan ambalaththaaduvaan | Malar silambadi vaazhththi vananguvaam.",
        "cover_image": "grade7_sekkizhar_periyapuranam_recital.jpg",
        "image_pool": [
            "grade7_sekkizhar_periyapuranam_recital.jpg", "grade7_kannappa_nayanar_supreme_love.jpg",
            "grade4_appar_lime_kiln.jpg", "grade5_markandeya_yama_victory.jpg",
            "grade11_harischandra_truth_triumph.jpg", "grade11_shravana_kumara_devotion.jpg",
            "grade9_siruthondar_divine_guest.jpg", "dharma_04_feeding_hungry_guest.jpg",
        ],
        "chapter_themes": [
            ("Lord Siva — Symbolism of Linga, Nataraja & Five-Syllable Mantra", "சிவபெருமான் — லிங்கம், நடராஜர் & பஞ்சாட்சர தத்துவம்", "भगवान शिव — लिंग, नटराज एवं पञ्चाक्षर तत्त्व", "శివతత్త్వం — లింగం, నటరాజ & పంచాక్షరి", ("lord siva", "siva", "linga", "nataraja", "panchakshara", "worship"), "grade5_markandeya_yama_victory.jpg"),
            ("Sixty-Three Nayanars I — Kannappar, Appar & Sambandar", "அறுபத்து மூவர் 1 — கண்ணப்பர், அப்பர் & சம்பந்தர்", "तिरसठ नयनमार 1 — कण्णप्प, अप्पर एवं सम्बन्दर", "అరవై ముగ్గురు నాయనార్లు 1 — కన్నప్ప, అప్పర్ & సంబంధర్", ("nayanar", "kannappa", "appar", "sambandar", "saint"), "grade7_kannappa_nayanar_supreme_love.jpg"),
            ("Sixty-Three Nayanars II — Sundarar, Karaikkal Ammaiyar & Nandanar", "அறுபத்து மூவர் 2 — சுந்தரர், காரைக்கால் அம்மையார் & நந்தனார்", "तिरसठ नयनमार 2 — सुन्दरर, कारैक्काल अम्मैयार एवं नन्दनार", "నాయనార్లు 2 — సుందరర్, కారైక్కాల్ అమ్మయార్ & నందనార్", ("sundarar", "karaikkal", "nandanar", "periyapuranam", "sekkizhar"), "grade7_sekkizhar_periyapuranam_recital.jpg"),
            ("Householder Devotion — Hospitality, Truth & Steadfast Vows", "இல்லற பக்தி — விருந்தோம்பல், வாய்மை & விரத உறுதி", "गृहस्थ भक्ति — आतिथ्य, सत्य एवं व्रत निष्ठा", "గృహస్థ భక్తి — ఆతిథ్యం, సత్యం & వ్రత నిష్ఠ", ("siruthondar", "hospitality", "guest", "vow", "shivaratri", "pradosha"), "grade9_siruthondar_divine_guest.jpg"),
            ("Sanmarga Bodhini — Graded Dharmic Character Education", "சன்மார்க்க போதினி — படிநிலை அறநெறிக் கல்வி", "सन्मार्ग बोधिनी — क्रमिक धर्म शिक्षा", "సన్మార్గ బోధిని — క్రమబద్ధ ధర్మ విద్య", ("சன்மார்க்க", "போதினி", "sanmarga", "bodhini"), "grade11_harischandra_truth_triumph.jpg"),
            ("Eelam & South Indian Moral Storytelling Heritage", "ஈழம் & தென்னிந்திய அறநெறிக் கதை மரபு", "ईलम एवं दक्षिण भारतीय नीति कथा परम्परा", "ఈళం & దక్షిణ భారత నీతి కథా వారసత్వం", ("கதைகள்", "இலங்கை", "தெனாலிராமன்", "story", "stories"), "grade11_shravana_kumara_devotion.jpg"),
            ("Living Bhakti — Transforming Service into Worship", "வாழும் பக்தி — தொண்டினை வழிபாடாக உயர்த்துதல்", "जीवन्त भक्ति — सेवा को उपासना बनाना", "జీవంత భక్తి — సేవను ఆరాధనగా మార్చడం", ("service", "devotion", "bhakti", "grace", "temple"), "dharma_04_feeding_hungry_guest.jpg"),
        ],
    },
    {
        "spec_id": "vws_10",
        "series_id": "vedic-wisdom-series",
        "series_name_en": "Vedic Wisdom Series",
        "series_name_ta": "வேத ஞானத் தொடர்",
        "series_name_hi": "वैदिक ज्ञान शृंखला",
        "series_name_te": "వైదిక జ్ఞాన శ్రేణి",
        "series_num": 10,
        "is_vedic": True,
        "is_comparative_esoteric": False,
        "slug": "vedic-wisdom-series-10",
        "tier": "Research",
        "tier_ta": "வேத ஞானத் தொடர் 10",
        "portal": "university",
        "level": 6,
        "guru_id": "rishi-kautilyar",
        "short_en": "Vedic Wisdom Series 10: Kautilya's Arthashastra & Dharmic Governance",
        "title_en": "Vedic Wisdom Series 10: Kautilya's Arthashastra, Professional Ethics & Dharmic Governance",
        "title_ta": "வேத ஞானத் தொடர் 10: கௌடில்யர் அர்த்தசாத்திரமும் தர்ம ஆட்சியியலும்",
        "title_hi": "वैदिक ज्ञान शृंखला 10: कौटिल्य अर्थशास्त्र एवं धर्मयुक्त शासन",
        "title_te": "వైదిక జ్ఞాన శ్రేణి 10: కౌటిల్య అర్థశాస్త్రం & ధర్మ పాలన",
        "subtitle_en": "R. Shamasastry's complete Arthashastra alongside Dharmic leadership, Saptanga statecraft, treasury ethics, and civic justice",
        "subtitle_ta": "கௌடில்யர் அர்த்தசாத்திரம் (சப்தாங்கம், வினயாதிகரணம், கருவூலம், நீதி, ஷட்குண்யம்) மற்றும் தர்மத் தலைமைத்துவ ஒழுக்கம்",
        "stage_ta": "கௌடில்யர் அர்த்தசாத்திரம், சப்தாங்க அரசு & தொழில்முறை அறநெறி",
        "tradition_ta": "கௌடில்யர் அர்த்தசாத்திரம் & பாரத ராஜதர்ம மரபு",
        "text_type_ta": "அர்த்தசாத்திரம் & ஆட்சியியல் மூல உரை",
        "anchor_verse_ta": "ப்ரஜாஸுகே ஸுகம் ராஜ்ஞ: ப்ரஜாநாம் ச ஹிதே ஹிதம் |\nநாத்மப்ரியம் ஹிதம் ராஜ்ஞ: ப்ரஜாநாம் து ப்ரியம் ஹிதம் ||",
        "anchor_translit": "Praja-sukhe sukham rajnah prajanam cha hite hitam | Natma-priyam hitam rajnah prajanam tu priyam hitam ||",
        "cover_image": "royal_administration_dharma.jpg",
        "image_pool": [
            "royal_administration_dharma.jpg", "gentle_justice_governance.jpg", "chola_anicut_engineers.jpg",
            "hill_fortress_vigilance.jpg", "dharma_10_truthful_merchant_dharma.jpg", "agrarian_abundance.jpg",
            "wise_counsel_nobility.jpg", "industrious_diligent_artisan.jpg",
        ],
        "chapter_themes": [
            ("Vinayadhikarana — Leader's Discipline & the Four Sciences", "வினயாதிகரணம் — தலைவனின் புலனடக்கமும் நான்கு கலைகளும்", "विनयाधिकरण — शासक का अनुशासन एवं चार विद्याएँ", "వినయాధికరణం — నాయకుని క్రమశిక్షణ & నాలుగు విద్యలు", ("discipline", "sciences", "king", "indriya", "education", "book i"), "royal_administration_dharma.jpg"),
            ("Adhyakshaprachara — Treasury, Agriculture & Public Works", "அத்யக்ஷப்ரச்சாரம் — கருவூலம், வேளாண்மை & பொதுப்பணி", "अध्यक्षप्रचार — कोष, कृषि एवं लोक निर्माण", "అధ్యక్షప్రచారం — ఖజానా, వ్యవసాయం & ప్రజా పనులు", ("treasury", "superintendent", "revenue", "tax", "agriculture", "book ii"), "chola_anicut_engineers.jpg"),
            ("Dharmasthiya — Civil Law, Contracts & Equitable Justice", "தர்மஸ்தீயம் — சிவில் சட்டம், ஒப்பந்தம் & நடுநிலை நீதி", "धर्मस्थीय — दीवानी विधि, अनुबन्ध एवं निष्पक्ष न्याय", "ధర్మస్థీయం — పౌర న్యాయం, ఒప్పందాలు & సమన్యాయం", ("law", "court", "justice", "contract", "witness", "book iii"), "gentle_justice_governance.jpg"),
            ("Kantakashodhana — Civic Safety, Market Integrity & Consumer Protection", "கண்டகசோதனம் — சந்தை நேர்மை & குடிமக்கள் பாதுகாப்பு", "कण्टकशोधन — बाजार शुचिता एवं नागरिक सुरक्षा", "కంటకశోధనం — మార్కెట్ నిజాయితీ & పౌర రక్షణ", ("merchant", "market", "artisan", "protection", "crime", "book iv"), "dharma_10_truthful_merchant_dharma.jpg"),
            ("Saptanga — Seven Limbs of a Resilient State & Ministers", "சப்தாங்கம் — அரசின் ஏழு உறுப்புகளும் அமைச்சுத் திறனும்", "सप्ताङ्ग — राज्य के सात अंग एवं मन्त्रिपरिषद", "సప్తాంగం — రాజ్య సప్తాంగాలు & మంత్రిమండలి", ("minister", "saptanga", "council", "ally", "fort", "book v", "book vi"), "wise_counsel_nobility.jpg"),
            ("Shadgunya — Sixfold Diplomacy, Peace Treaties & Strategic Balance", "ஷட்குண்யம் — அறுவகை வெளியுறவு & அமைதி உடன்படிக்கை", "षाड्गुण्य — षड्विध कूटनीति एवं सन्धि नीति", "షాడ్గుణ్యం — ఆరు విధాల దౌత్యం & శాంతి ఒప్పందాలు", ("peace", "treaty", "diplomacy", "policy", "circle", "mandala", "book vii"), "hill_fortress_vigilance.jpg"),
            ("Human Values, Professional Ethics & Citizen Welfare", "மனித விழுமியங்கள், தொழில்முறை அறம் & மக்கள் நலன்", "मानव मूल्य, व्यावसायिक नीति एवं लोक कल्याण", "మానవ విలువలు, వృత్తిపరమైన నైతికత & ప్రజా సంక్షేమం", ("ethics", "values", "virtues", "professional", "welfare", "handbook"), "agrarian_abundance.jpg"),
        ],
    },
    {
        "spec_id": "vws_11",
        "series_id": "vedic-wisdom-series",
        "series_name_en": "Vedic Wisdom Series",
        "series_name_ta": "வேத ஞானத் தொடர்",
        "series_name_hi": "वैदिक ज्ञान शृंखला",
        "series_name_te": "వైదిక జ్ఞాన శ్రేణి",
        "series_num": 11,
        "is_vedic": True,
        "is_comparative_esoteric": False,
        "slug": "vedic-wisdom-series-11",
        "tier": "Research",
        "tier_ta": "வேத ஞானத் தொடர் 11",
        "portal": "university",
        "level": 6,
        "guru_id": "matha-varahi",
        "short_en": "Vedic Wisdom Series 11: Charaka Samhita, Ayurveda & Science of Pranayama",
        "title_en": "Vedic Wisdom Series 11: Charaka Samhita, Practice of Ayurveda, Dinacharya & Traditional Wellness Heritage",
        "title_ta": "வேத ஞானத் தொடர் 11: சரக சம்ஹிதை, ஆயுர்வேதம் & பிராணாயாம அறிவியல்",
        "title_hi": "वैदिक ज्ञान शृंखला 11: चरक संहिता, आयुर्वेद एवं प्राणायाम विज्ञान",
        "title_te": "వైదిక జ్ఞాన శ్రేణి 11: చరక సంహిత, ఆయుర్వేదం & ప్రాణాయామ శాస్త్రం",
        "subtitle_en": "Holistic lifestyle education from Charaka Samhita, Swami Sivananda's Practice of Ayurveda, Tridosha balance, Sattvic Ahara & Tamil wellness heritage (non-diagnostic)",
        "subtitle_ta": "சரக சம்ஹிதை, சுவாமி சிவானந்தரின் ஆயுர்வேதப் பயிற்சி, திரிதோஷ சமநிலை, சாத்வீக உணவு, தினசரி ஒழுக்கம் & தமிழ் வைத்திய மரபு (மருத்துவ அறிவுரையல்ல, கல்வி நோக்கம் மட்டுமே)",
        "stage_ta": "ஆயுர்வேத–சித்த நலவாழ்வு மரபு, திரிதோஷம், தினசரி ஒழுக்கம் & பிராணாயாமம் (கல்வி நோக்கம்)",
        "tradition_ta": "ஆயுர்வேதம் (சரக சம்ஹிதை) & தமிழ் சித்த நலவாழ்வு மரபு",
        "text_type_ta": "ஆயுர்வேத & நலவாழ்வு மரபுக் கல்வி உரை",
        "anchor_verse_ta": "ஸமதோஷ: ஸமாக்நிஶ்ச ஸமதாதுமலக்ரிய: |\nப்ரஸந்நாத்மேந்த்ரியமநா: ஸ்வஸ்த இத்யபிதீயதே ||",
        "anchor_translit": "Sama-doshah samagnish cha sama-dhatu-mala-kriyah | Prasannatmendriya-manah svastha ityabhidhiyate ||",
        "cover_image": "siddha_herbal_wisdom.jpg",
        "image_pool": [
            "siddha_herbal_wisdom.jpg", "dharma_08_satvik_food_preparation.jpg", "grade9_body_is_temple.jpg",
            "wildlife_stream_harmony.jpg", "dharma_05_sandhyavandanam_riverbank.jpg", "mindfulness_vigilance.jpg",
            "noble_feast_ahimsa.jpg", "dharma_15_planting_shade_trees.jpg",
        ],
        "chapter_themes": [
            ("Foundations of Ayurveda — Tridosha, Panchamahabhutas & Prakriti", "ஆயுர்வேத அடிப்படை — திரிதோஷம், ஐம்பூதம் & பிரகிருதி", "आयुर्वेद आधार — त्रिदोष, पञ्चमहाभूत एवं प्रकृति", "ఆయుర్వేద పునాది — త్రిదోషాలు, పంచమహాభూతాలు & ప్రకృతి", ("dosha", "vata", "pitta", "kapha", "ayurveda", "prakriti"), "siddha_herbal_wisdom.jpg"),
            ("Charaka Samhita — Vital Signs, Sensory Clarity & Life Balance", "சரக சம்ஹிதை — புலன் தெளிவும் உயிர் சமநிலையும்", "चरक संहिता — इन्द्रिय स्पष्टता एवं जीवन सन्तुलन", "చరక సంహిత — ఇంద్రియ స్పష్టత & జీవన సమతుల్యత", ("caraka", "charaka", "indriya", "senses", "vital", "life"), "grade9_body_is_temple.jpg"),
            ("Sattvic Ahara, Six Rasas & Agni (Digestive Fire)", "சாத்வீக உணவு, அறுசுவை & ஜடராக்னி சமநிலை", "सात्त्विक आहार, षड्रस एवं जठराग्नि", "సాత్విక ఆహారం, షడ్రుచులు & జఠరాగ్ని", ("food", "diet", "rasa", "agni", "digestion", "ahara"), "dharma_08_satvik_food_preparation.jpg"),
            ("Dinacharya & Ritucharya — Daily and Seasonal Alignment", "தினசரியையும் ரிதுசரியையும் — அன்றாட & பருவகால ஒழுக்கம்", "दिनचर्या एवं ऋतुचर्या — दैनिक व ऋतु सामञ्जस्य", "దినచర్య & ఋతుచర్య — నిత్య మరియు ఋతు సమతుల్యత", ("daily", "routine", "season", "sleep", "bath", "morning"), "dharma_05_sandhyavandanam_riverbank.jpg"),
            ("Pranayama, Nadis & Mind-Body Sattvavajaya Harmony", "பிராணாயாமம், நாடி சுத்தி & சத்வாவஜய மன அமைதி", "प्राणायाम, नाड़ी शुद्धि एवं सत्त्वावजय सन्तुलन", "ప్రాణాయామం, నాడీ శుద్ధి & సత్త్వావజయ ప్రశాంతత", ("prana", "breath", "mind", "sattva", "calm", "yoga"), "mindfulness_vigilance.jpg"),
            ("Herbal & Botanical Heritage (Cultural & Historical Study)", "மூலிகை & இயற்கை மரபு (பண்பாட்டு & வரலாற்றுப் பார்வை)", "वनौषधि एवं प्राकृतिक धरोहर (सांस्कृतिक अध्ययन)", "మూలికా & ప్రకృతి వారసత్వం (సాంస్కృతిక అధ్యయనం)", ("herb", "plant", "vaithiyam", "வைத்தியம்", "remedy", "botanical"), "dharma_15_planting_shade_trees.jpg"),
            ("Holistic Wellness & Ethical Self-Care (Non-Diagnostic Companion)", "முழுமை நலவாழ்வும் அறவழி சுயபராமரிப்பும்", "समग्र स्वास्थ्य एवं नैतिक आत्म-देखभाल", "సమగ్ర ఆరోగ్యం & నైతిక స్వీయ సంరక్షణ", ("health", "wellness", "longevity", "prevention", "harmony"), "wildlife_stream_harmony.jpg"),
        ],
    },
    {
        "spec_id": "vws_12",
        "series_id": "vedic-wisdom-series",
        "series_name_en": "Vedic Wisdom Series",
        "series_name_ta": "வேத ஞானத் தொடர்",
        "series_name_hi": "वैदिक ज्ञान शृंखला",
        "series_name_te": "వైదిక జ్ఞాన శ్రేణి",
        "series_num": 12,
        "is_vedic": True,
        "is_comparative_esoteric": False,
        "slug": "vedic-wisdom-series-12",
        "tier": "Research",
        "tier_ta": "வேத ஞானத் தொடர் 12",
        "portal": "university",
        "level": 7,
        "guru_id": "rishi-vasishtar",
        "short_en": "Vedic Wisdom Series 12: Vedic Study Archives, Chennai Manuscripts & Sengunthar Heritage",
        "title_en": "Vedic Wisdom Series 12: Rig Veda Archives, Chennai Rare Manuscripts, Gurukulam Pedagogy & Sengunthar Heritage",
        "title_ta": "வேத ஞானத் தொடர் 12: வேத ஆய்வுக் கருவூலம், சென்னைச் சுவடிகள் & செங்குந்தர் மரபு",
        "title_hi": "वैदिक ज्ञान शृंखला 12: ऋग्वेद संहिता, चेन्नई दुर्लभ पाण्डुलिपियाँ एवं सेंगुन्दर विरासत",
        "title_te": "వైదిక జ్ఞాన శ్రేణి 12: ఋగ్వేద అధ్యయనం, చెన్నై అరుదైన గ్రంథాలు & సెంగుందర్ వారసత్వం",
        "subtitle_en": "Rig Veda Mandalas (with Vedic accents), Tirumantiram, RMRL rare Tamil manuscripts, Bharathiar Puthiya Aathichudi, Vedic education & Sengunthar classics",
        "subtitle_ta": "ரிக் வேத மண்டலங்கள், திருமூலர் திருமந்திரம், ரோஜா முத்தையா அரிய சுவடிகள், பாரதியார் புதிய ஆத்திசூடி, வேதக் கல்வி முறை & செங்குந்தர் துகில்விடு தூது",
        "stage_ta": "ரிக் வேத மண்டலங்கள், சென்னை அரிய நூலகச் சுவடிகள் & செங்குந்தர் தமிழ் மரபு",
        "tradition_ta": "ரிக் வேத சம்ஹிதை, திருமந்திரம் & சென்னை அரிய சுவடி மரபு",
        "text_type_ta": "வேத சம்ஹிதை & அரிய சுவடி ஆய்வுரை",
        "anchor_verse_ta": "ஆ நோ பத்ரா: க்ரதவோ யந்து விஶ்வத: |\nயாதும் ஊரே யாவரும் கேளிர்.",
        "anchor_translit": "Aa no bhadrah kratavo yantu vishvatah | Yaadhum oore yaavarum kelir.",
        "cover_image": "scholar_palm_manuscript.jpg",
        "image_pool": [
            "scholar_palm_manuscript.jpg", "dharma_17_learning_scriptures_olai_chuvadi.jpg",
            "gurukulam_sacred_refuge.jpg", "grade6_rajaraja_chola_temple_dedication.jpg",
            "dharma_03_pancha_maha_yajna_offering.jpg", "dharma_09_guru_dakshina_reverence.jpg",
            "sage_universal_compassion.jpg", "gurukula-banyan-tree-bg.jpg",
        ],
        "chapter_themes": [
            ("Rig Veda Samhita — Accented Hymns of Mandalas 2, 3 & 8", "ரிக் வேத சம்ஹிதை — மண்டலம் 2, 3 & 8 ஸ்வரப் பாடல்கள்", "ऋग्वेद संहिता — मण्डल 2, 3 एवं 8 के सस्वर सूक्त", "ఋగ్వేద సంహిత — మండలం 2, 3 & 8 స్వర సూక్తాలు", ("rik", "rig", "ऋग्", "veda", "sammulas", "mandala"), "dharma_03_pancha_maha_yajna_offering.jpg"),
            ("Core Vedic Primer & Answering Foundational Questions on Dharma", "வேத அடிப்படைக் கையேடும் தர்ம வினா–விடைத் தெளிவும்", "वैदिक परिचय एवं धर्म के मूल प्रश्नोत्तर", "వైదిక పరిచయం & ధర్మ మూల ప్రశ్నోత్తరాలు", ("primer", "hindu", "trutharya", "questions", "வேத நூல்"), "gurukulam_sacred_refuge.jpg"),
            ("Ancient Vedic Gurukulam Education System & Pedagogy", "பண்டைய வேத குருகுலக் கல்வி முறையும் ஆசிரியர் மரபும்", "प्राचीन वैदिक गुरुकुल शिक्षा प्रणाली", "ప్రాచీన వైదిక గురుకుల విద్యా విధానం", ("vediceducation", "education", "system", "gurukulam", "guru"), "dharma_09_guru_dakshina_reverence.jpg"),
            ("Tirumantiram — Saint Tirumular's 3,000 Verses of Yoga & Love", "திருமூலர் திருமந்திரம் — அன்பும் யோகமும்", "तिरुमन्दिरम् — सन्त तिरुमूलर का योग एवं प्रेम", "తిరుమందిరం — తిరుమూలర్ యోగం & ప్రేమ", ("திருமந்திரம்", "திருமூலர", "tirumantiram", "pm0100"), "sage_universal_compassion.jpg"),
            ("Roja Muthiah & Chennai Historic Rare Tamil Manuscripts", "ரோஜா முத்தையா & சென்னை அரிய தமிழ் சுவடிகள்", "रोजा मुत्तैया एवं चेन्नई दुर्लभ तमिल पाण्डुलिपियाँ", "రోజా ముత్తయ్య & చెన్నై అరుదైన తమిళ గ్రంథాలు", ("rmrl", "dli", "உரோமரிஷி", "முனீஸ்வரர்", "அங்ககுறி", "கெவுளி"), "scholar_palm_manuscript.jpg"),
            ("Sengunthar Literary Heritage & Classical Prabandham", "செங்குந்தர் இலக்கிய மரபும் துகில்விடு தூதும்", "सेंगुन्दर साहित्यिक विरासत एवं शास्त्रीय प्रबन्धम्", "సెంగుందర్ సాహిత్య వారసత్వం & శాస్త్రీయ ప్రబంధం", ("sengunthar", "thugil", "thoothu", "செங்குந்தர்"), "grade6_rajaraja_chola_temple_dedication.jpg"),
            ("Bharathiar's Puthiya Aathichudi & Fearless Modern Civic Virtue", "பாரதியார் புதிய ஆத்திசூடி & நவீன அறநெறி", "भारतियार का पुदिय आत्तिचूडि एवं आधुनिक सद्गुण", "భారతియార్ పుదియ ఆత్తిచూడి & ఆధునిక సద్గుణం", ("bharathiar", "aathichudi", "modern", "courage"), "dharma_17_learning_scriptures_olai_chuvadi.jpg"),
        ],
    },

    # =========================================================================
    # SERIES 2: DHARMIC COUNSELING & CLINICAL WELLNESS SERIES (Separate!)
    # =========================================================================
    {
        "spec_id": "dccw_01",
        "series_id": "dharmic-counseling-clinical-wellness-series",
        "series_name_en": "Dharmic Counseling & Clinical Wellness Series",
        "series_name_ta": "தர்ம வழித்துணை & மனநலத் தொடர்",
        "series_name_hi": "धार्मिक परामर्श एवं मानसिक स्वास्थ्य शृंखला",
        "series_name_te": "ధార్మిక కౌన్సెలింగ్ & మానసిక ఆరోగ్య శ్రేణి",
        "series_num": 1,
        "is_vedic": False,
        "is_comparative_esoteric": False,
        "slug": "dharmic-counseling-series-1",
        "tier": "Research",
        "tier_ta": "வழித்துணை & மனநலத் தொடர் 1",
        "portal": "university",
        "level": 4,
        "guru_id": "matha-samundi",
        "short_en": "Dharmic Counseling & Clinical Wellness Series 1: Mind Mastery, Resilience & MNS Care",
        "title_en": "Dharmic Counseling & Clinical Wellness Series 1: Mind Mastery, Emotional Resilience, Family Harmony & Clinical MNS Care",
        "title_ta": "தர்ம வழித்துணை & மனநலத் தொடர் 1: மனக் கட்டுப்பாடு, உணர்ச்சி உறுதி & மருத்துவ மனநல வழிகாட்டி",
        "title_hi": "धार्मिक परामर्श एवं मानसिक स्वास्थ्य शृंखला 1: मन नियंत्रण, भावनात्मक दृढ़ता एवं क्लिनिकल MNS देखभाल",
        "title_te": "ధార్మిక కౌన్సెలింగ్ & మానసిక ఆరోగ్య శ్రేణి 1: మనోనియంత్రణ, భావోద్వేగ స్థైర్యం & క్లినికల్ MNS సంరక్షణ",
        "subtitle_en": "Bridging NHSRC/NIMHANS Mental, Neurological & Substance-Use (MNS) community care guidelines with Swami Sivananda's practical mind-mastery & resilience classics",
        "subtitle_ta": "NHSRC/NIMHANS சமூக மனநல வழிகாட்டுதல்களுடன் சுவாமி சிவானந்தரின் மனக் கட்டுப்பாடு, சினம்–அச்சம் வெல்லல், இளைஞர் வெற்றி & இல்லற அமைதி நூல்களின் ஒருங்கிணைப்பு",
        "stage_ta": "நடைமுறை மனநல ஆலோசனை, உணர்ச்சி சமநிலை, மாணவர் வெற்றி & குடும்ப அமைதி (மருத்துவ அவசரத்திற்கு நிபுணரை அணுகவும்)",
        "tradition_ta": "தர்ம வழித்துணை & NHSRC/NIMHANS சமூக மனநலக் கல்வி",
        "text_type_ta": "வழித்துணை & மனநல வழிகாட்டுதல் பகுதி",
        "anchor_verse_ta": "மனத்துக்கண் மாசிலன் ஆதல் அனைத்தறன்\nஆகுல நீர பிற.",
        "anchor_translit": "Manaththukkan maasilan aadhal anaiththaran | Aagula neera pira.",
        "cover_image": "mindfulness_vigilance.jpg",
        "image_pool": [
            "mindfulness_vigilance.jpg", "dharma_12_mutual_respect_spouses.jpg",
            "dharma_18_forgiveness_resolving_dispute.jpg", "dharma_08_elder_care_veneration.jpg",
            "dharma_20_peaceful_fulfillment_old_age.jpg", "grade12_grihastha_nirvana.jpg",
            "harvest_triumph_effort.jpg", "thavam_tapas_meditation.jpg",
        ],
        "chapter_themes": [
            ("Mind Mysteries & Thought Power — Building Mental Clarity", "மனதின் நுட்பங்களும் எண்ண ஆற்றலும்", "मन के रहस्य एवं विचार शक्ति", "మనస్సు రహస్యాలు & ఆలోచనా శక్తి", ("mind", "thought", "power", "control", "mysteries"), "mindfulness_vigilance.jpg"),
            ("Conquest of Anger & Emotional De-escalation", "சினம் வெல்லலும் உணர்ச்சி சமநிலையும்", "क्रोध पर विजय एवं भावनात्मक सन्तुलन", "కోపంపై విజయం & భావోద్వేగ సమతుల్యత", ("anger", "conquest", "forgiveness", "patience"), "dharma_18_forgiveness_resolving_dispute.jpg"),
            ("Conquest of Fear & Cultivating Inner Courage", "அச்சம் வெல்லலும் அகத் துணிவும்", "भय पर विजय एवं आन्तरिक साहस", "భయంపై విజయం & అంతరంగ ధైర్యం", ("fear", "courage", "anxiety", "confidence"), "thavam_tapas_meditation.jpg"),
            ("Youth Success, Higher Values & Vital Energy (Brahmacharya)", "இளைஞர் வெற்றி, உயர்ந்த விழுமியங்கள் & ஆற்றல் காப்பு", "युवा सफलता, उच्च मूल्य एवं ब्रह्मचर्य", "యువత విజయం, ఉన్నత విలువలు & బ్రహ్మచర్యం", ("success", "young", "brahmacharya", "celibacy", "higher values"), "harvest_triumph_effort.jpg"),
            ("Ideal of Married Life & Compassionate Family Harmony", "இல்லற மாண்பும் குடும்ப ஒற்றுமையும்", "आदर्श दाम्पत्य एवं पारिवारिक सामञ्जस्य", "ఆదర్శ దాంపత్యం & కుటుంబ సామరస్యం", ("married", "family", "home", "spouse", "grihastha"), "dharma_12_mutual_respect_spouses.jpg"),
            ("Vairagya & Twenty Spiritual Instructions for Daily Resilience", "வைராக்கியமும் இருபது அன்றாட ஆன்மிக நெறிகளும்", "वैराग्य एवं बीस दैनिक आध्यात्मिक निर्देश", "వైరాగ్యం & ఇరవై నిత్య ఆధ్యాत्मిక సూచనలు", ("vairagya", "twenty", "instructions", "dispassion"), "grade12_grihastha_nirvana.jpg"),
            ("Clinical MNS Care Awareness & Safe Escalation (NHSRC/NIMHANS)", "சமூக மனநல விழிப்புணர்வும் மருத்துவப் பரிந்துரையும் (NHSRC/NIMHANS)", "क्लिनिकल MNS देखभाल जागरूकता एवं सुरक्षित परामर्श", "క్లినికల్ MNS సంరక్షణ అవగాహన & సురక్షిత మార్గదర్శనం", ("nhsrc", "nimhans", "mns", "clinical", "manual", "care"), "dharma_08_elder_care_veneration.jpg"),
        ],
    },

    # =========================================================================
    # SERIES 3: INDIAN LANGUAGE & SCHOOL BRIDGE SERIES (2 Books — Separate!)
    # =========================================================================
    {
        "spec_id": "ilsb_01",
        "series_id": "indian-language-school-bridge-series",
        "series_name_en": "Indian Language & School Bridge Series",
        "series_name_ta": "இந்திய மொழி & பள்ளிப் பாலத் தொடர்",
        "series_name_hi": "भारतीय भाषा एवं विद्यालय सेतु शृंखला",
        "series_name_te": "భారతీయ భాషా & పాఠశాల సేతు శ్రేణి",
        "series_num": 1,
        "is_vedic": False,
        "is_comparative_esoteric": False,
        "slug": "indian-language-bridge-series-1",
        "tier": "School",
        "tier_ta": "மொழிப் பாலத் தொடர் 1",
        "portal": "school",
        "level": 2,
        "guru_id": "matha-pirami",
        "short_en": "Indian Language & School Bridge Series 1: Essential Hindi & Tamil Foundations",
        "title_en": "Indian Language & School Bridge Series 1: Essential Hindi Self-Study, Tamil Primer & Multilingual Communication",
        "title_ta": "இந்திய மொழி & பள்ளிப் பாலத் தொடர் 1: எளிய இந்தி & தமிழ் அடிப்படைக் கையேடு",
        "title_hi": "भारतीय भाषा एवं विद्यालय सेतु शृंखला 1: व्यावहारिक हिन्दी एवं तमिल आधार",
        "title_te": "భారతీయ భాషా & పాఠశాల సేతు శ్రేణి 1: సులభ హిందీ & తమిళ ప్రాథమిక కరదీపిక",
        "subtitle_en": "Practical conversational Hindi, Devanagari & Tamil early-literacy foundations for Indian learners and families",
        "subtitle_ta": "மாணவர்கள் மற்றும் குடும்பங்களுக்கான அன்றாட இந்தி உரையாடல், தமிழ் அடிப்படை எழுத்தறிவு மற்றும் பன்மொழிப் பாலம்",
        "stage_ta": "இந்தி–தமிழ் அடிப்படை மொழித் திறன் & அன்றாட உரையாடல் பயிற்சி",
        "tradition_ta": "இந்திய பன்மொழிப் பாலக் கல்வி (தமிழ் · இந்தி · ஆங்கிலம்)",
        "text_type_ta": "மொழிப் பயிற்சி & உரையாடல் கையேடு",
        "anchor_verse_ta": "எண்ணென்ப ஏனை எழுத்தென்ப இவ்விரண்டும்\nகண்ணென்ப வாழும் உயிர்க்கு.",
        "anchor_translit": "Ennenba yenai ezhuththenba ivvirandum | Kannenba vaazhum uyirkku.",
        "cover_image": "dharma_17_learning_scriptures_olai_chuvadi.jpg",
        "image_pool": [
            "dharma_17_learning_scriptures_olai_chuvadi.jpg", "children_feeding_creatures.jpg",
            "dharma_01_morning_parent_reverence.jpg", "dharma_02_kolam_courtyard_sanctity.jpg",
            "dharma_09_guru_dakshina_reverence.jpg", "disciples_under_sacred_tree.jpg",
            "gurukulam_sacred_refuge.jpg",
        ],
        "chapter_themes": [
            ("Sounds, Scripts & Courteous Greetings (Hindi & Tamil)", "ஒலிகள், எழுத்துகள் & இனிய வாழ்த்துகள்", "ध्वनियाँ, लिपि एवं शिष्ट अभिवादन", "ధ్వనులు, లిపి & మర్యాదపూర్వక పలకరింపులు", ("hindi", "greeting", "pronunciation", "alphabet", "abc"), "dharma_17_learning_scriptures_olai_chuvadi.jpg"),
            ("Family, Home & Respectful Everyday Expressions", "குடும்பம், இல்லம் & மரியாதைச் சொற்கள்", "परिवार, घर एवं सम्मानजनक अभिव्यक्तियाँ", "కుటుంబం, ఇల్లు & గౌరవప్రదమైన మాటలు", ("family", "home", "polite", "people", "kinship"), "dharma_01_morning_parent_reverence.jpg"),
            ("Numbers, Time, Days & Calendar Vocabulary", "எண்கள், நேரம், கிழமைகள் & காலச் சொற்கள்", "संख्याएँ, समय, दिन एवं पञ्चाङ्ग शब्दावली", "సంఖ్యలు, సమయం, రోజులు & కాల పదాలు", ("number", "time", "day", "date", "calendar"), "dharma_02_kolam_courtyard_sanctity.jpg"),
            ("Travel, Pilgrimage & Asking Clear Directions", "பயணம், திருத்தல யாத்திரை & வழிகேட்டல்", "यात्रा, तीर्थाटन एवं दिशा संवाद", "ప్రయాణం, తీర్థయాత్ర & దారి అడగడం", ("travel", "direction", "train", "road", "city"), "disciples_under_sacred_tree.jpg"),
            ("Food, Market & Hospitality Phrases", "உணவு, சந்தை & விருந்தோம்பல் உரையாடல்", "भोजन, बाजार एवं आतिथ्य संवाद", "ఆహారం, బజారు & ఆతిథ్య సంభాషణ", ("food", "market", "water", "shop", "eat"), "children_feeding_creatures.jpg"),
            ("Early Literacy & Primary Language Stories (Tamil & Hindi)", "தொடக்கக் கல்வி வாசிப்பும் சிறு கதைகளும்", "प्रारम्भिक पठन एवं बाल कथाएँ", "ప్రాథమిక పఠనం & బాలల కథలు", ("ஆரம்ப", "கல்வி", "tamil", "story", "primary"), "gurukulam_sacred_refuge.jpg"),
            ("Core Grammar Patterns & Polite Multilingual Fluency", "அடிப்படை இலக்கண அமைப்பும் பன்மொழிச் சரளமும்", "मूल व्याकरण एवं बहुभाषी प्रवाह", "మూల వ్యాకరణం & బహుభాషా నైపుణ్యం", ("grammar", "verb", "sentence", "phrase", "dictionary"), "dharma_09_guru_dakshina_reverence.jpg"),
        ],
    },
    {
        "spec_id": "ilsb_02",
        "series_id": "indian-language-school-bridge-series",
        "series_name_en": "Indian Language & School Bridge Series",
        "series_name_ta": "இந்திய மொழி & பள்ளிப் பாலத் தொடர்",
        "series_name_hi": "भारतीय भाषा एवं विद्यालय सेतु शृंखला",
        "series_name_te": "భారతీయ భాషా & పాఠశాల సేతు శ్రేణి",
        "series_num": 2,
        "is_vedic": False,
        "is_comparative_esoteric": False,
        "slug": "indian-language-bridge-series-2",
        "tier": "School",
        "tier_ta": "பள்ளிப் பாலத் தொடர் 2",
        "portal": "school",
        "level": 2,
        "guru_id": "rishi-aryabhattar",
        "short_en": "Indian Language & School Bridge Series 2: GKD Illustrated Magazine Companion",
        "title_en": "Indian Language & School Bridge Series 2: GKD Illustrated Gurukulam Magazine & Family Activity Companion",
        "title_ta": "இந்திய மொழி & பள்ளிப் பாலத் தொடர் 2: குருகுலச் சித்திர இதழ் & குடும்பப் பயிற்சித் தொகுப்பு",
        "title_hi": "भारतीय भाषा एवं विद्यालय सेतु शृंखला 2: गुरुकुल सचित्र पत्रिका सहचर",
        "title_te": "భారతీయ భాషా & పాఠశాల సేతు శ్రేణి 2: గురుకుల సచిత్ర పత్రికా సహచరి",
        "subtitle_en": "Companion edition distilled from GKD illustrated magazines covering Tamil Mei virtues, Kondrai Vendhan numbers, Karma stories & Vedic cosmology for young learners",
        "subtitle_ta": "மொட்டு மெய் எழுத்து நற்பண்புகள், மலர் கொன்றை வேந்தன் எண்கள், கன்ம அறக்கதைகள் மற்றும் அண்டவியல் சித்திர இதழ்களின் ஒருங்கிணைந்த துணைநூல்",
        "stage_ta": "குழந்தைகள் மற்றும் பள்ளி மாணவர்களுக்கான சித்திர இதழ் வழி அறக்கல்வி",
        "tradition_ta": "குரு குல தேசம் பாலர் & தொடக்கப் பள்ளிச் சித்திர இதழ் மரபு",
        "text_type_ta": "சித்திர இதழ் & குழந்தைகள் கற்றல் பகுதி",
        "anchor_verse_ta": "அன்னையும் பிதாவும் முன்னறி தெய்வம்\nஆலயம் தொழுவது சாலவும் நன்று.",
        "anchor_translit": "Annaiyum pidhaavum munnari dheivam | Aalayam thozhuvadhu saalavum nandru.",
        "cover_image": "children_feeding_creatures.jpg",
        "image_pool": [
            "children_feeding_creatures.jpg", "animals_peaceful_sanctuary.jpg", "dharma_cow_calf.jpg",
            "dharma_02_rice_flour_kolam_creatures.jpg", "dharma_03_bird_water_pot_summer.jpg",
            "dharma_06_cow_calf_gopuja.jpg", "dharma_11_ahimsa_protecting_creatures.jpg",
            "harvesting_family_dharma.jpg",
        ],
        "chapter_themes": [
            ("Mottu Tamil Mei Virtues — Gentle Letters & Kind Actions", "மொட்டு மெய் எழுத்து நற்பண்புகள்", "मोट्टु तमिल व्यञ्जन सद्गुण", "మొట్టు తమిళ హల్లుల సుగుణాలు", ("mottu", "gradeb", "mei", "letter"), "children_feeding_creatures.jpg"),
            ("Malar Kondrai Vendhan — Sacred Numbers 1 to 10", "மலர் கொன்றை வேந்தன் & அற எண்கள் 1–10", "मलर कोन्रै वेन्दन एवं पवित्र संख्याएँ", "మలర్ కొన్ఱై వేందన్ & పవిత్ర సంఖ్యలు", ("malar", "gradec", "kondrai", "number"), "dharma_02_rice_flour_kolam_creatures.jpg"),
            ("Seeds of Karma — How Small Choices Shape Tomorrow", "கன்ம விதைகள் — சிறு செயல்களின் பெரும் பயன்", "कर्म के बीज — छोटे कार्यों का बड़ा फल", "కర్మ విత్తనాలు — చిన్న పనుల గొప్ప ఫలితం", ("karma", "grade3", "choice", "action"), "harvesting_family_dharma.jpg"),
            ("Care for Nature, Birds & Gentle Creatures", "இயற்கை, பறவைகள் & உயிர்களிடத்து அன்பு", "प्रकृति, पक्षियों एवं जीवों के प्रति करुणा", "ప్రకృతి, పక్షులు & జీవుల పట్ల కరుణ", ("nature", "bird", "animal", "cow", "ahimsa"), "dharma_03_bird_water_pot_summer.jpg"),
            ("Vedic Universe & Cosmic Harmony for Young Explorers", "இளம் ஆய்வாளர்களுக்கான வேத அண்டவியல்", "बाल जिज्ञासुओं हेतु वैदिक ब्रह्माण्ड", "బాల అన్వేషకులకు వైదిక విశ్వశాస్త్రం", ("universe", "grade5", "vedicuniverse", "cosmos", "planet"), "animals_peaceful_sanctuary.jpg"),
            ("Illustrated Family Stories & Visual Memory Games", "சித்திரக் குடும்பக் கதைகளும் நினைவாற்றல் விளையாட்டும்", "सचित्र पारिवारिक कथाएँ एवं स्मृति अभ्यास", "సచిత్ర కుటుంబ కథలు & జ్ఞాపకశక్తి అభ్యాసాలు", ("story", "magazine", "family", "parent"), "dharma_06_cow_calf_gopuja.jpg"),
            ("Weekly Gurukulam Family Practice & Reflection Chart", "வாராந்திர குருகுலக் குடும்பப் பயிற்சி அட்டவணை", "साप्ताहिक गुरुकुल पारिवारिक अभ्यास तालिका", "వారపు గురుకుల కుటుంబ అభ్యాస పట్టిక", ("practice", "habit", "discipline", "dignity"), "dharma_11_ahimsa_protecting_creatures.jpg"),
        ],
    },

    # =========================================================================
    # SERIES 4: KARMIC GENIE & HUMANTICS MODERN WISDOM SERIES (Separate!)
    # =========================================================================
    {
        "spec_id": "kghm_01",
        "series_id": "karmic-genie-humantics-modern-wisdom-series",
        "series_name_en": "Karmic Genie & Humantics Modern Wisdom Series",
        "series_name_ta": "கார்மிக் ஜீனி & ஹியூமான்டிக்ஸ் நவீன ஞானத் தொடர்",
        "series_name_hi": "कार्मिक जीनी एवं ह्यूमैन्टिक्स आधुनिक ज्ञान शृंखला",
        "series_name_te": "కార్మిక్ జీనీ & హ్యూమాంటిక్స్ ఆధునిక జ్ఞాన శ్రేణి",
        "series_num": 1,
        "is_vedic": False,
        "is_comparative_esoteric": False,
        "slug": "karmic-genie-humantics-series-1",
        "tier": "Research",
        "tier_ta": "கார்மிக் ஜீனி & ஹியூமான்டிக்ஸ் 1",
        "portal": "university",
        "level": 5,
        "guru_id": "rishi-vasishtar",
        "short_en": "Karmic Genie & Humantics Series 1: Cosmic Time, Yugas, Tattvas & Consciousness",
        "title_en": "Karmic Genie & Humantics Modern Wisdom Series 1: Vedic Cosmic Time, Yuga Cycles, 36 Tattvas & Consciousness Inquiry",
        "title_ta": "கார்மிக் ஜீனி & ஹியூமான்டிக்ஸ் தொடர் 1: யுகக் காலக் கணக்கீடும் பிரபஞ்ச தத்துவ ஆய்வும்",
        "title_hi": "कार्मिक जीनी एवं ह्यूमैन्टिक्स शृंखला 1: युग कालगणना, 36 तत्त्व एवं चेतना विमर्श",
        "title_te": "కార్మిక్ జీనీ & హ్యూమాంటిక్స్ శ్రేణి 1: యుగ కాలగణన, 36 తత్త్వాలు & చైతన్య విచారం",
        "subtitle_en": "Modern science-meets-wisdom bridge exploring Vedic units of time, Manvantara & Kalpa scales, three bodies & 36 Tattvas, Tamil linguistics, and consciousness laws",
        "subtitle_ta": "வேத கால அளவீடுகள், மன்வந்தர–கல்ப யுகக் கணக்கீடு, மூவுடல் & 36 தத்துவங்கள், தேவநேயப் பாவாணர் தமிழ் ஆய்வு மற்றும் உணர்வுநிலை விதிகள்",
        "stage_ta": "நவீன அறிவியலும் பிரபஞ்சக் காலக் கணக்கீடும் — யுகங்கள், தத்துவங்கள் & ஆன்மப் பயணம்",
        "tradition_ta": "கார்மிக் ஜீனி & ஹியூமான்டிக்ஸ் — அறிவியல்–மெய்யியல் பாலம்",
        "text_type_ta": "நவீன பிரபஞ்சவியல் & தத்துவ ஒப்பீட்டு ஆய்வு",
        "anchor_verse_ta": "காலம் நுட்பம் அளந்திடும் வேதமும்\nஅண்டம் யாவும் அறிந்திடும் ஞானமும்.",
        "anchor_translit": "Kaalam nutpam alandhidum vedamum | Andam yaavum arindhidum gnanamum.",
        "cover_image": "nataraja_cosmic_dance.jpg",
        "image_pool": [
            "nataraja_cosmic_dance.jpg", "grade12_jivanmukti_36tattvas.jpg", "grade11_pancha_koshas.jpg",
            "western-ghats-peak.jpg", "panchakshara_mandala.jpg", "sage_universal_compassion.jpg",
            "grade9_shaddarshanas_dialogue.jpg",
        ],
        "chapter_themes": [
            ("Micro-to-Macro Vedic Time — From Truti & Nimesha to Muhurta", "நுண்காலம் முதல் முகூர்த்தம் வரை வேத கால அளவீடு", "त्रुटि एवं निमेष से मुहूर्त तक वैदिक कालमान", "త్రుటి & నిమేషం నుండి ముహూర్తం వరకు వైదిక కాలమానం", ("units of time", "vedic time", "nimesha", "muhurta", "clock"), "western-ghats-peak.jpg"),
            ("Yugas, Manvantaras & Kalpas — Deep Cosmic Astronomy", "சதுர்யுகம், மன்வந்தரம் & கல்பம் — பிரபஞ்சக் காலச் சுழற்சி", "युग, मन्वन्तर एवं कल्प — ब्रह्माण्डीय चक्र", "యుగాలు, మన్వంతరాలు & కల్పాలు — విశ్వ కాలచక్రం", ("yuga", "manvantara", "kalpa", "divinity", "calculations"), "nataraja_cosmic_dance.jpg"),
            ("Three Bodies & the 36 Tattvas — Architecture of Experience", "மூவுடலும் 36 தத்துவங்களும் — அனுபவக் கட்டமைப்பு", "त्रिदेह एवं 36 तत्त्व — अनुभव की संरचना", "త్రిశరీరాలు & 36 తత్త్వాలు — అనుభవ నిర్మాణం", ("three bodies", "tattvas", "thaththuvangal", "sharanagadhi"), "grade12_jivanmukti_36tattvas.jpg"),
            ("Tamil Etymology & Root Consciousness (Devaneya Pavanar)", "செந்தமிழ் வேர்ச்சொல் ஆய்வும் தேவநேயப் பாவாணர் மரபும்", "तमिल व्युत्पत्ति एवं देवनेय पावाणर विमर्श", "తమిళ వ్యుత్పత్తి & దేవనేయ పావాణర్ విశ్లేషణ", ("பாவாணர்", "தேவநேய", "tamil", "linguist"), "grade9_shaddarshanas_dialogue.jpg"),
            ("Consciousness, Karma & Subtle Realms Inquiry", "உணர்வுநிலை, கர்ம விதி & நுண்ணுலக ஆய்வு", "चेतना, कर्म एवं सूक्ष्म लोक विमर्श", "చైతన్యం, కర్మ & సూక్ష్మ లోకాల పరిశీలన", ("spirit", "laws", "soul", "karma", "world"), "grade11_pancha_koshas.jpg"),
            ("Humantics — Bridging AI-Era Technology with Ethical Humanity", "ஹியூமான்டிக்ஸ் — தொழில்நுட்ப யுகத்தில் அறமனிதநேயம்", "ह्यूमैन्टिक्स — तकनीकी युग में नैतिक मानवता", "హ్యూమాంటిక్స్ — సాంకేతిక యుగంలో నైతిక మానవత్వం", ("humantics", "human", "modern", "science", "dharma"), "panchakshara_mandala.jpg"),
            ("The Karmic Genie Synthesis — Cause, Consequence & Awakened Choice", "கார்மிக் ஜீனி ஒருங்கிணைப்பு — வினை, விளைவு & விழிப்புத் தேர்வு", "कार्मिक जीनी समन्वय — कारण, परिणाम एवं जागरूक चयन", "కార్మిక్ జీనీ సమన్వయం — కారణం, ఫలితం & చైతన్యవంతమైన ఎంపిక", ("karmic", "genie", "choice", "destiny", "synthesis"), "sage_universal_compassion.jpg"),
        ],
    },

    # =========================================================================
    # SERIES 4B: DHARMIC WISDOM SERIES — THE DHAMMAPADA (Book 96)
    # =========================================================================
    {
        "spec_id": "dws_01",
        "series_id": "dharmic-wisdom-dhammapada-series",
        "series_name_en": "Dharmic Wisdom Series",
        "series_name_ta": "தர்ம ஞானத் தொடர் (தம்மபதம் — புத்தரின் அறநெறி)",
        "series_name_hi": "धार्मिक ज्ञान शृंखला (धम्मपद — बुद्ध का मार्ग)",
        "series_name_te": "ధార్మిక జ్ఞాన శ్రేణి (ధమ్మపదం — బుద్ధుని మార్గం)",
        "series_num": 1,
        "is_vedic": False,
        "is_comparative_esoteric": False,
        "provenance_notice": (
            "DHARMIC WISDOM ARCHIVE: Synthesized from the multi-volume Dhammapada "
            "(The Way of the Buddha) collection — celebrating India's timeless heritage of "
            "mindful awareness, compassion, non-violence, and liberation from craving."
        ),
        "slug": "dhammapada-way-of-buddha",
        "tier": "Research",
        "tier_ta": "தர்ம ஞானத் தொடர் 1",
        "portal": "university",
        "level": 5,
        "guru_id": "matha-mahesuwari",
        "short_en": "Dharmic Wisdom Series 1: The Dhammapada — The Way of the Buddha",
        "title_en": "Dharmic Wisdom Series 1: The Dhammapada — The Way of the Buddha, Mindful Virtue & Liberation",
        "title_ta": "தர்ம ஞானத் தொடர் 1: தம்மபதம் — புத்தரின் அறவழி, விழிப்புணர்வு & விடுதலை",
        "title_hi": "धार्मिक ज्ञान शृंखला 1: धम्मपद — बुद्ध का मार्ग, सचेतन शील एवं निर्वाण",
        "title_te": "ధార్మిక జ్ఞాన శ్రేణి 1: ధమ్మపదం — బుద్ధుని మార్గం, జాగృత శీలం & విముక్తి",
        "subtitle_en": "Seven thematic chapters distilled from the multi-volume Dhammapada archive — mind mastery, watchfulness, non-hatred, the wise sage, and freedom from suffering",
        "subtitle_ta": "மனதை வெல்லுதல், விழிப்புணர்வு, பகையின்மை, அறிஞனின் பாதை மற்றும் துன்ப விடுதலை குறித்த தம்மபதப் பேரறிவுத் தொகுப்பு",
        "stage_ta": "தர்ம ஞான ஆய்வு — விழிப்புணர்வு & அறநெறிப் பாதை",
        "tradition_ta": "பாரதீய தர்ம மரபு — தம்மபதம் (பௌத்த அறநூல்)",
        "text_type_ta": "தம்மபத அறநூல் & விழிப்புணர்வு உரை ஆய்வு",
        "anchor_verse_ta": "அனைத்திற்கும் மனமே முன்னோடி; மனமே முதன்மையானது; தூய மனதுடன் பேசினால் அல்லது செயல்பட்டால் நிழல் போல இன்பம் தொடரும்.",
        "anchor_translit": "Manopubbangama dhamma manosettha manomaya | Manasa ce pasannena bhasati va karoti va, tato nam sukham anveti chaya va anapayini.",
        "cover_image": "mindfulness_vigilance.jpg",
        "image_pool": [
            "mindfulness_vigilance.jpg", "sage_universal_compassion.jpg", "grade9_shaddarshanas_dialogue.jpg",
            "scholar_palm_manuscript.jpg", "wildlife_stream_harmony.jpg", "western-ghats-peak.jpg",
            "panchakshara_mandala.jpg",
        ],
        "chapter_themes": [
            ("Twin Verses & The Sovereignty of Mind", "இரட்டைப் பாடல்களும் மனதின் தலைமையும்", "यमक वग्ग एवं मन की प्रधानता", "యమక వగ్గ & మనస్సు యొక్క ప్రాధాన్యత", ("mind", "thought", "twin", "vol 1", "buddha"), "mindfulness_vigilance.jpg"),
            ("Appamada — Heedfulness, Vigilance & Awakening", "அப்பமாதம் — விழிப்புணர்வும் அக எச்சரிக்கையும்", "अप्पमाद — सतर्कता एवं जागरण", "అప్పమాదం — జాగరూకత & మేల్కొలుపు", ("awareness", "vigilance", "awake", "vol 2", "watch"), "western-ghats-peak.jpg"),
            ("Conquering Hatred Through Love & Non-Violence", "பகையை அன்பால் வெல்லும் அகிம்சை நெறி", "प्रेम और अहिंसा से वैर पर विजय", "ప్రేమ & అహింసతో వైరాన్ని జయించుట", ("love", "hatred", "compassion", "peace", "vol 3"), "sage_universal_compassion.jpg"),
            ("The Fool, The Wise & Noble Companionship", "அறியாமையும் அறிஞரின் நல்லிணக்கமும்", "मूर्ख, पण्डित एवं सत्संगति", "అజ్ఞాని, పండితుడు & సత్సంగం", ("wise", "master", "knowledge", "trust", "vol 4"), "grade9_shaddarshanas_dialogue.jpg"),
            ("Freedom from Craving, Anger & Attachment", "ஆசை, சினம் & பற்றிலிருந்து விடுதலை", "तृष्णा, क्रोध एवं आसक्ति से मुक्ति", "తృష్ణ, కోపం & ఆసక్తి నుండి విముక్తి", ("happiness", "freedom", "craving", "desire", "vol 5"), "wildlife_stream_harmony.jpg"),
            ("The Eightfold Path & Self-Mastery", "எண்வகை அறவழியும் தன்னடக்கமும்", "अष्टांगिक मार्ग एवं आत्म-संयम", "అష్టాంగ మార్గం & ఆత్మసంయమనం", ("path", "discipline", "silence", "meditation", "vol 6"), "panchakshara_mandala.jpg"),
            ("The Brahmana & The Fragrance of Nirvana", "மெய்ஞானியும் நிர்வாணப் பேரமைதியும்", "सच्चा ब्राह्मण एवं निर्वाण की सुगंध", "నిజమైన బ్రహ్మజ్ఞాని & నిర్వాణ శాంతి", ("nirvana", "liberation", "world", "nothing", "life"), "scholar_palm_manuscript.jpg"),
        ],
    },
    # =========================================================================
    # SERIES 5: COMPARATIVE METAPHYSICS & STAR-LINEAGE CONSCIOUSNESS SERIES
    # *** DISTINCT NON-VEDIC COMPARATIVE SECTION (Moveable Anytime) ***
    # =========================================================================
    {
        "spec_id": "cmgc_01",
        "series_id": "comparative-metaphysics-global-consciousness-series",
        "series_name_en": "Comparative Metaphysics & Star-Lineage Consciousness Series",
        "series_name_ta": "ஒப்பீட்டு நுண்பொருளியல் & விண்மீன் உணர்வுநிலைத் தொடர் (வேதமல்லாத ஒப்பீட்டுப் பிரிவு)",
        "series_name_hi": "तुलनात्मक पराभौतिकी एवं ब्रह्माण्डीय चेतना शृंखला (गैर-वैदिक तुलनात्मक वर्ग)",
        "series_name_te": "తులనాత్మక పరాభౌతిక & నక్షత్ర చైతన్య శ్రేణి (వైదికేతర తులనాత్మక విభాగం)",
        "series_num": 1,
        "is_vedic": False,
        "is_comparative_esoteric": True,
        "provenance_notice": (
            "COMPARATIVE METAPHYSICS & STAR-LINEAGE ARCHIVE (NON-VEDIC): This volume explores "
            "modern Western esoteric cosmology — Ashayana Deane / MCEO / Kathara / Keylontic Science, "
            "Voyagers star-lineage narratives, and Walter Russell's The Universal One. Clearly separated "
            "from Indian Vedic/Agamic scriptures as a comparative cosmic-consciousness study (portable "
            "to its own dedicated section anytime)."
        ),
        "slug": "comparative-metaphysics-series-1",
        "tier": "Research",
        "tier_ta": "ஒப்பீட்டு நுண்பொருளியல் 1 (விண்மீன் ஆய்வு)",
        "portal": "university",
        "level": 7,
        "guru_id": "rishi-vasishtar",
        "short_en": "Comparative Metaphysics Series 1: Keylontic Science, Kathara & Star-Lineage Cosmology",
        "title_en": "Comparative Metaphysics & Star-Lineage Consciousness Series 1: Keylontic Science, Kathara & Cosmic Creation",
        "title_ta": "ஒப்பீட்டு நுண்பொருளியல் தொடர் 1: கீலான்டிக் அறிவியல், கதாரா & விண்மீன் பிரபஞ்ச ஆய்வு (வேதமல்லாத பிரிவு)",
        "title_hi": "तुलनात्मक पराभौतिकी शृंखला 1: कीलॉन्टिक विज्ञान, कथारा एवं नक्षत्र-चेतना (गैर-वैदिक वर्ग)",
        "title_te": "తులనాత్మక పరాభౌతిక శ్రేణి 1: కీలాంటిక్ సైన్స్, కథారా & నక్షత్ర విశ్వ అధ్యయనం (వైదికేతర విభాగం)",
        "subtitle_en": "Comparative study of Western esoteric star-lineage cosmology (Keylontic Science, Kathara 12-Tree Grid, Voyagers, and Walter Russell's Universal One) — preserved clearly outside the Vedic canon",
        "subtitle_ta": "வேத மரபிற்கு அப்பாற்பட்ட நவீன மேலைநாட்டு நுண்பொருளியல் (Ashayana Deane / MCEO / Kathara) ஒப்பீட்டு ஆய்வுத் தொகுப்பு",
        "stage_ta": "வேதமல்லாத ஒப்பீட்டு நுண்பொருளியல் ஆய்வு (Comparative Esoteric Research Only)",
        "tradition_ta": "வேதமல்லாத நவீன மேலைநாட்டு ஒப்பீட்டு நுண்பொருளியல் (Non-Vedic)",
        "text_type_ta": "ஒப்பீட்டு நுண்பொருளியல் ஆவண ஆய்வு",
        "anchor_verse_ta": "எப்பொருள் யார்யார்வாய்க் கேட்பினும் அப்பொருள்\nமெய்ப்பொருள் காண்ப தறிவு.",
        "anchor_translit": "Epporul yaaryaarvaayk ketpinum apporul | Meypporul kaanbadhu arivu.",
        "cover_image": "western-ghats-bg.jpg",
        "image_pool": [
            "western-ghats-bg.jpg", "western-ghats-peak.jpg", "grade9_shaddarshanas_dialogue.jpg",
            "mindfulness_vigilance.jpg", "panchakshara_mandala.jpg", "scholar_palm_manuscript.jpg",
            "sage_universal_compassion.jpg",
        ],
        "chapter_themes": [
            ("Comparative Introduction & Keylontic Morphogenetic Concepts", "ஒப்பீட்டு அறிமுகமும் கீலான்டிக் கருத்துருக்களும்", "तुलनात्मक परिचय एवं कीलॉन्टिक अवधारणाएँ", "తులనాత్మక పరిచయం & కీలాంటిక్ భావనలు", ("keylontic", "creation", "morphogenetic", "introduction", "science"), "western-ghats-bg.jpg"),
            ("Kathara Grid Models & Bio-Spiritual Energy Frameworks", "கதாரா கட்டமைப்பும் நுண்ணாற்றல் மாதிரிகளும்", "कथारा संरचना एवं जैव-आध्यात्मिक मॉडल", "కథారా నిర్మాణం & జీవ-ఆధ్యాత్మిక నమూనాలు", ("kathara", "zendradon", "tangible", "soul", "grid"), "panchakshara_mandala.jpg"),
            ("Time Mechanics, Now-Moment Anatomy & Historical Chronologies", "கால அமைப்பியலும் வரலாற்று ஒப்பீட்டுக் குறிப்புகளும்", "काल संरचना एवं कार्यशाला कालक्रम", "కాల నిర్మాణం & కాలక్రమ విశ్లేషణ", ("time", "chronology", "wounds", "historical", "origins"), "western-ghats-peak.jpg"),
            ("Ascension Mechanics, Seals & Consciousness Frameworks", "மேனிலை உணர்வு மாதிரிகளும் தியான உத்திகளும்", "आरोहण यान्त्रिकी एवं चेतना रूपरेखा", "ఆరోహణ యాంత్రికత & చైతన్య నమూనాలు", ("ascension", "veca", "maharic", "seal", "flame"), "mindfulness_vigilance.jpg"),
            ("Invocations, Attitudes, Vows & Workshop Techniques", "பிரார்த்தனை முறைகள், விரதங்கள் & பயிற்சிக் குறிப்புகள்", "प्रार्थना क्रम, संकल्प एवं अभ्यास विधियाँ", "ప్రార్థన క్రమాలు, ప్రతిజ్ఞలు & అభ్యాసాలు", ("psonns", "vows", "prayer", "tan-tri", "mceo", "technique"), "scholar_palm_manuscript.jpg"),
            ("Comparative Cosmology — Voyagers & Symbolic Narratives", "ஒப்பீட்டுப் பிரபஞ்சக் கதைகள் & குறியீட்டுப் பார்வை", "तुलनात्मक ब्रह्माण्ड कथाएँ एवं प्रतीकात्मक अध्ययन", "తులనాత్మక విశ్వ కథనాలు & ప్రతీకాత్మక అధ్యయనం", ("voyagers", "tribes", "rites", "rights", "arhayas"), "grade9_shaddarshanas_dialogue.jpg"),
            ("Critical Discernment — Comparing Western Esotericism with Vedic Epistemology", "பகுத்தறிவு ஒப்பீடு — மேலை நுண்பொருளியலும் வேத பிரமாணமும்", "विवेकपूर्ण तुलना — पाश्चात्य गूढ़वाद बनाम वैदिक प्रमाण", "వివేచన తులన — పాశ్చాత్య గూఢవాదం vs వైదిక ప్రమాణం", ("compare", "epistemology", "discernment", "synthesis"), "sage_universal_compassion.jpg"),
        ],
    },
    {
        "spec_id": "cmgc_02",
        "series_id": "comparative-metaphysics-global-consciousness-series",
        "series_name_en": "Comparative Metaphysics & Star-Lineage Consciousness Series",
        "series_name_ta": "ஒப்பீட்டு நுண்பொருளியல் & விண்மீன் உணர்வுநிலைத் தொடர் (வேதமல்லாத ஒப்பீட்டுப் பிரிவு)",
        "series_name_hi": "तुलनात्मक पराभौतिकी एवं ब्रह्माण्डीय चेतना शृंखला (गैर-वैदिक तुलनात्मक वर्ग)",
        "series_name_te": "తులనాత్మక పరాభౌతిక & నక్షత్ర చైతన్య శ్రేణి (వైదికేతర తులనాత్మక విభాగం)",
        "series_num": 2,
        "is_vedic": False,
        "is_comparative_esoteric": True,
        "provenance_notice": (
            "NON-VEDIC COMPARATIVE ARCHIVE NOTICE: This volume indexes 20th-century Western holistic "
            "and metaphysical readings by Edgar Cayce (A.R.E. Press archives). These materials are NOT "
            "Vedic scriptures and are strictly separated from the Vedic Wisdom Series for comparative "
            "study only; all wellness descriptions are historical/educational and non-diagnostic."
        ),
        "slug": "comparative-metaphysics-series-2",
        "tier": "Research",
        "tier_ta": "ஒப்பீட்டு நுண்பொருளியல் 2 (வேதமல்லாதது)",
        "portal": "university",
        "level": 6,
        "guru_id": "matha-varahi",
        "short_en": "Comparative Metaphysics Series 2: Edgar Cayce Holistic Archives (Non-Vedic)",
        "title_en": "Comparative Metaphysics & Global Consciousness Series 2: Edgar Cayce Readings & Holistic Remedies (Non-Vedic Comparative Study)",
        "title_ta": "ஒப்பீட்டு நுண்பொருளியல் தொடர் 2: எட்கர் கேசி முழுமை நலவாழ்வு ஒப்பீட்டு ஆய்வு (வேதமல்லாத பிரிவு)",
        "title_hi": "तुलनात्मक पराभौतिकी शृंखला 2: एडगर केसी समग्र उपचार अभिलेख (गैर-वैदिक तुलनात्मक अध्ययन)",
        "title_te": "తులనాత్మక పరాభౌతిక శ్రేణి 2: ఎడ్గర్ కేసీ సమగ్ర ఆరోగ్య గ్రంథాలు (వైదికేతర తులనాత్మక అధ్యయనం)",
        "subtitle_en": "NON-VEDIC comparative reference study of Edgar Cayce's holistic remedies, color/aura essays, and historical readings — strictly outside the Vedic canon",
        "subtitle_ta": "வேத மரபிற்கு அப்பாற்பட்ட எட்கர் கேசியின் முழுமை நலவாழ்வு, நிற ஒளி ஆய்வு மற்றும் வரலாற்று வாசிப்புகளின் ஒப்பீட்டுத் தொகுப்பு",
        "stage_ta": "வேதமல்லாத ஒப்பீட்டு நலவாழ்வு & நுண்பொருளியல் ஆய்வு (Non-Vedic Comparative Archive)",
        "tradition_ta": "வேதமல்லாத 20-ஆம் நூற்றாண்டு மேலைநாட்டு ஒப்பீட்டு நலவாழ்வு மரபு",
        "text_type_ta": "ஒப்பீட்டு வரலாற்று & நலவாழ்வு ஆவண ஆய்வு",
        "anchor_verse_ta": "எப்பொருள் யார்யார்வாய்க் கேட்பினும் அப்பொருள்\nமெய்ப்பொருள் காண்ப தறிவு.",
        "anchor_translit": "Epporul yaaryaarvaayk ketpinum apporul | Meypporul kaanbadhu arivu.",
        "cover_image": "wildlife_stream_harmony.jpg",
        "image_pool": [
            "wildlife_stream_harmony.jpg", "siddha_herbal_wisdom.jpg", "mindfulness_vigilance.jpg",
            "dharma_08_satvik_food_preparation.jpg", "western-ghats-bg.jpg", "scholar_palm_manuscript.jpg",
            "sage_universal_compassion.jpg",
        ],
        "chapter_themes": [
            ("The Edgar Cayce Companion — Overview of the A.R.E. Readings", "எட்கர் கேசி கையேடு — வாசிப்புத் தொகுப்பின் அறிமுகம்", "एडगर केसी सहचर — अभिलेखों का परिचय", "ఎడ్గర్ కేసీ సహచరి — గ్రంథాల పరిచయం", ("companion", "cayce", "readings", "overview"), "scholar_palm_manuscript.jpg"),
            ("Holistic Packs, Poultices & Traditional Home Comfort Practices", "இயற்கைப் பற்றுகள் & பாரம்பரிய நலவாழ்வுப் பயிற்சிகள்", "प्राकृतिक पट्टियाँ एवं पारम्परिक देखभाल", "సహజ పట్లు & సాంప్రదాయ సంరక్షణ అభ్యాసాలు", ("remedies", "packs", "poultices", "castor", "holistic"), "siddha_herbal_wisdom.jpg"),
            ("Diet, Assimilation & Alkaline–Acid Lifestyle Balance", "உணவு, செரிமானம் & அன்றாட வாழ்க்கைச் சமநிலை", "आहार, पाचन एवं जीवनशैली सन्तुलन", "ఆహారం, జీర్ణక్రియ & జీవనశైలి సమతుల్యత", ("diet", "food", "alkaline", "nutrition", "body"), "dharma_08_satvik_food_preparation.jpg"),
            ("Mind, Dreams, Prayer & Attunement Reflections", "மனம், கனவு, பிரார்த்தனை & அக அமைதிச் சிந்தனைகள்", "मन, स्वप्न, प्रार्थना एवं आन्तरिक सामञ्जस्य", "మనస్సు, కలలు, ప్రార్థన & అంతరంగ ప్రశాంతత", ("mind", "dream", "meditation", "prayer", "attunement"), "mindfulness_vigilance.jpg"),
            ("Auras & Symbolism of Color in Comparative Thought", "நிற ஒளி & குறியீட்டுப் பார்வை (ஒப்பீட்டு ஆய்வு)", "आभामण्डल एवं रंगों का प्रतीकात्मक अध्ययन", "ఆరా & రంగుల ప్రతీకాత్మక అధ్యయనం", ("auras", "color", "light", "essay"), "western-ghats-bg.jpg"),
            ("The Atlantis Readings — Comparative Symbolic Geography", "அட்லாண்டிஸ் வாசிப்புகள் — ஒப்பீட்டுக் குறியீட்டு வரலாறு", "अटलाण्टिस अभिलेख — तुलनात्मक प्रतीकात्मक इतिहास", "అట్లాంటిస్ రీడింగ్స్ — తులనాత్మక ప్రతీకాత్మక చరిత్ర", ("atlantis", "ancient", "civilization", "history"), "wildlife_stream_harmony.jpg"),
            ("Comparative Reflection — Holistic Habits vs. Classical Ayurveda", "ஒப்பீட்டுத் தொகுப்பு — மேலை நலவாழ்வும் பாரத ஆயுர்வேதமும்", "तुलनात्मक विमर्श — पाश्चात्य समग्र देखभाल बनाम आयुर्वेद", "తులనాత్మక సమీక్ష — పాశ్చాత్య సమగ్ర ఆరోగ్యం vs ఆయుర్వేదం", ("compare", "ayurveda", "harmony", "synthesis"), "sage_universal_compassion.jpg"),
        ],
    },
]


# =============================================================================
# Notebook Loader & Authentic Multi-Series Router
# =============================================================================
def is_junk_notebook(nb: Dict[str, Any]) -> Tuple[bool, str]:
    probe = f"{nb.get('sourcePath', '')} {nb.get('sourceFileName', '')} {nb.get('title', '')}"
    for pat in JUNK_FILE_PATTERNS:
        if pat.search(probe):
            return True, f"utility/personal file matched `{pat.pattern}`"
    return False, ""


def is_esoteric_notebook(nb: Dict[str, Any]) -> bool:
    col = str(nb.get("collectionSlug") or nb.get("domain") or "").lower()
    if col == "comparative-spiritual-healing-archives":
        return True
    probe = f"{nb.get('sourcePath', '')} {nb.get('sourceFileName', '')} {nb.get('title', '')}"
    return any(pat.search(probe) for pat in ESOTERIC_PATTERNS)


def classify_notebook_to_spec_id(nb: Dict[str, Any]) -> Tuple[Optional[str], str]:
    """
    Route every compiled notebook JSON into its exact authentic Series Book spec_id,
    or return (None, reason) if excluded (already covered on site / utility junk).
    """
    junk, reason = is_junk_notebook(nb)
    if junk:
        return None, f"excluded_junk: {reason}"

    domain = str(nb.get("domain") or "").strip().lower()
    col_slug = str(nb.get("collectionSlug") or "").strip().lower()
    fn = str(nb.get("sourceFileName") or "").lower()
    sp = str(nb.get("sourcePath") or "").lower()
    title = str(nb.get("title") or "").lower()
    probe = f"{sp} {fn} {title}"

    if domain in ALREADY_COVERED_DIRS:
        return None, f"already_live_on_site: {domain}"

    # 1. Explicit Non-Vedic Comparative Esoteric (Series 5)
    if col_slug == "comparative-spiritual-healing-archives" or "edger cayce" in sp or "cayce" in probe:
        return "cmgc_02", "series5_cayce"
    if is_esoteric_notebook(nb):
        return "cmgc_01", "series5_keylontic_kathara"

    # 2. Direct Collection Mappings
    if domain == "28-shaiva-agamas-temple-agama-shastra":
        if col_slug == "shaiva-agamas-28-master-compendium" or "series_28_agamas_master" in sp:
            return "vws_01", "series1_agamas_master"
        return "vws_02", "series1_agamas_padas"

    if domain == "vedic-scriptures-upanishads-gita-brahma":
        return "vws_03", "series1_prasthanatraya"

    if domain == "eelam-tamil-saiva-neri-textbooks":
        return "vws_04", "series1_eelam_saiva"

    if domain == "guru-kuga-desam-surrendering-self-librar":
        # Route Dhammapada multi-volume archive into its own dedicated Dharmic Wisdom Series volume!
        if "dhammapad" in fn or "dhammapad" in title:
            return "dws_01", "series4b_dhammapada"
        return "vws_05", "series1_surrendering_self"

    if domain == "kaumara-shaktha-tamil-classics":
        return "vws_06", "series1_kaumara_shaktha"

    if domain == "guru-kudil-vasam-tamil-siddha-thirumurai":
        return "vws_07", "series1_guru_kudil"

    if domain == "tamil-classics-thirukkural-nayanar-devot":
        if col_slug == "itihasa-yaksha-prashna-and-63-nayanar-anthology" or "nayanar" in fn or "lord_siva" in fn:
            return "vws_09", "series1_itihasa_nayanars"
        return "vws_08", "series1_thirukkural_stotras"

    if domain == "arthashastra-governance-niti-ethics":
        return "vws_10", "series1_arthashastra"

    if domain == "ayurveda-siddha-yoga-pranayama":
        return "vws_11", "series1_ayurveda"

    if domain in ("vedic-study-materials-archive", "chennai-historic-library-rare-texts", "sengunthar-history-inscriptions"):
        return "vws_12", "series1_vedic_archives_chennai_sengunthar"

    if domain == "counseling-psychology-addiction-student":
        return "dccw_01", "series2_counseling_clinical"

    if domain == "learn-hindi-self-study-manuals":
        return "ilsb_01", "series3_language_bridge"

    if domain == "guru-kula-desam-k-12-university-textbook":
        return "ilsb_02", "series3_illustrated_magazines"

    if domain == "karmic-genie-humantics-wisdom":
        return "kghm_01", "series4_karmic_genie_humantics"

    # 3. Smart Per-File Routing for Mixed Research Vault (`guru-kula-desam-research-vault`)
    if domain == "guru-kula-desam-research-vault":
        if "dhammapad" in probe:
            return "dws_01", "series4b_dhammapada"
        if "yoga sutra" in probe or "samadhi pada" in probe or "vethathiri" in probe or "வவதாத்திரி" in probe or "வேதாத்திரி" in probe:
            return "vws_03", "series1_vault_yoga_vedanta"
        if any(k in probe for k in ("thiruvarutpaa", "சிவ நெறி", "நித்திய கரும", "ஆன-மீக-சூட-சும")):
            return "vws_05", "series1_vault_saiva_devotion"
        if any(k in probe for k in ("subrahmanya", "பிள்ளையார்", "பூமி புராணம்")):
            return "vws_06", "series1_vault_kaumara_purana"
        if any(k in probe for k in ("மெய்யறம்", "நன்னெறி", "நல்வழி", "anuboothi", "திருமுறுகற்றுபடை", "important-mantras", "thirukkural", "திருக்குறள்", "vaakkund", "ஔவையார்", "பழமொழி", "neethibothani", "manaiatchi", "maanputai", "neeinda")):
            return "vws_08", "series1_vault_tamil_ethics_stotras"
        if any(k in probe for k in ("சன்மார்க்க போதினி", "தமிழ் கதைகள்", "தெனாலிராமன்", "குரு வாக்கியம்", "புத்தர்", "இதிகாசங்கள்", "காப்பிய")):
            return "vws_09", "series1_vault_sanmarga_stories"
        if any(k in probe for k in ("virtues and ethics", "human values", "ethics_manual", "professional-ethics")):
            return "vws_10", "series1_vault_ethics_governance"
        if any(k in probe for k in ("வைத்தியம்", "ருது நூல்")):
            return "vws_11", "series1_vault_traditional_wellness"
        if any(k in probe for k in ("abc_tamil", "ஆரம்ப கல்வி", "advance_ebook", "தமிழ் பாடம்")):
            return "ilsb_01", "series3_vault_tamil_primer"
        if any(k in probe for k in ("vedic", "வேத நூல்", "rmrl", "dli.", "tva_bok", "தமிழ் மதம்", "noolaham", "sarweshwaran")) or re.search(r"[\u0B80-\u0BFF]", probe):
            return "vws_12", "series1_vault_vedic_tamil_archives"
        # Remaining unclassified western metaphysical docs in vault go to Series 5
        return "cmgc_01", "series5_vault_comparative"

    # 4. Forward-compatibility for any future Wave 6 collection directories
    if any(k in domain for k in ("agama", "shaiva", "temple")):
        return "vws_01", "wave6_agamas"
    if any(k in domain for k in ("vedanta", "upanishad", "gita", "brahma")):
        return "vws_03", "wave6_vedanta"
    if any(k in domain for k in ("siddha", "thirumurai", "tamil")):
        return "vws_05", "wave6_tamil_saiva"
    if any(k in domain for k in ("ayurveda", "yoga", "pranayama")):
        return "vws_11", "wave6_ayurveda"
    if any(k in domain for k in ("counsel", "mental", "psych")):
        return "dccw_01", "wave6_counseling"
    if any(k in domain for k in ("hindi", "language", "school")):
        return "ilsb_01", "wave6_language"
    return "vws_12", "wave6_vedic_archive"


def load_all_notebooks(notebooks_dir: Path) -> List[Dict[str, Any]]:
    assert_no_hdd_path(str(notebooks_dir), "notebooks-dir")
    if not notebooks_dir.exists():
        raise FileNotFoundError(f"Notebooks directory not found: {notebooks_dir}")
    out: List[Dict[str, Any]] = []
    seen: Set[str] = set()
    for p in sorted(notebooks_dir.rglob("notebook_*.json")):
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
            if not isinstance(obj, dict):
                continue
            nid = str(obj.get("notebookId") or p.stem)
            if nid in seen:
                continue
            seen.add(nid)
            obj["_dirName"] = p.parent.name
            out.append(obj)
        except Exception as exc:
            print(f"[WARN] Skipping unreadable JSON {p}: {exc}", flush=True)
    return out


# =============================================================================
# Source Unit Extractor (Turns 1..1,700 Notebooks into 49 Rich Lesson Seeds)
# =============================================================================
def _human_source_title(nb: Dict[str, Any]) -> str:
    raw_t = clean_text(nb.get("title") or "")
    fn = clean_text(Path(str(nb.get("sourceFileName") or "")).stem.replace("_", " ").replace("-", " "))
    # Avoid unhelpful PDF metadata titles like "PowerPoint Presentation", "Full page photo", "Firefox", "Chapter 11.pmd"
    bad_titles = ("powerpoint presentation", "full page photo", "firefox", "text contents", "microsoft word", "untitled", "adobe")
    if (
        not raw_t
        or len(raw_t) < 4
        or any(b in raw_t.lower() for b in bad_titles)
        or raw_t.lower().endswith(".pmd")
        or re.match(r"^[a-z]:\\", raw_t, re.I)
        or (fn and len(raw_t) < 15 and fn.lower().startswith(raw_t.lower()) and len(fn) > len(raw_t) + 3)
    ):
        # Prefer descriptive filename stem if raw title was a truncated prefix
        if fn and len(raw_t) >= 4 and fn.lower().startswith(raw_t.lower()) and len(fn) > len(raw_t) + 3:
            return fn[:95]
        # Try chapterOutline[0].heading if meaningful
        co = nb.get("chapterOutline") or []
        if co and isinstance(co[0], dict):
            h0 = clean_text(co[0].get("heading") or "", 90)
            if is_readable_prose(h0, 10) and not h0.lower().startswith("section 1:"):
                return h0
        return fn[:95] if fn else "Classical Source Treatise"
    # For Project Madurai pm0273-style titles, enrich from chapterOutline or executiveSummary
    if re.match(r"^pm(?:kindle)?\d+", raw_t, re.I):
        co = nb.get("chapterOutline") or []
        if co and isinstance(co[0], dict):
            kps = [clean_text(k, 80) for k in (co[0].get("keyPoints") or []) if is_readable_prose(clean_text(k), 8)]
            if kps:
                return f"{kps[0]} ({raw_t})"
        return f"Tamil Classical Treatise ({raw_t})"
    return raw_t[:95]


def _notebook_richness_score(nb: Dict[str, Any]) -> Tuple[int, int, int]:
    """Rank notebooks by clean content richness so the best sources anchor the 49 lessons."""
    cps = nb.get("citedPassages") or []
    qas = nb.get("studyGuideQA") or []
    gls = nb.get("glossary") or []
    good_cp = sum(1 for c in cps if is_readable_prose(clean_text(c.get("excerpt") or ""), 40))
    good_qa = sum(1 for q in qas if is_readable_prose(clean_text(q.get("answer") or ""), 25))
    pages = int(nb.get("pageCount") or 0)
    return (good_cp * 3 + good_qa * 2 + len(gls), min(pages, 400), len(nb.get("chapterOutline") or []))


def extract_lesson_seeds_for_book(
    notebooks: List[Dict[str, Any]],
    chapter_themes: List[Tuple[str, str, str, str, Tuple[str, ...], str]],
) -> List[List[Dict[str, Any]]]:
    """
    Distribute real source passages, sections, Q&As, glossary items, and formulas
    across exactly 7 chapters × 7 lessons = 49 distinct lesson seeds.
    Handles BOTH:
      - Large 1-to-2-book collections (e.g., Arthashastra 614p, Charaka 574p) by
        expanding their `chapterOutline`, `citedPassages`, `studyGuideQA`, and
        `glossary` into 49 granular chapter/page-cited lesson units.
      - Massive 100-to-1,721-notebook collections (e.g., Surrendering Self, Eelam)
        by selecting the highest-richness unique notebooks matched to each of the
        7 chapter themes with zero duplication.
    """
    ranked = sorted(notebooks, key=_notebook_richness_score, reverse=True)

    # First, assign notebooks into 7 thematic buckets
    buckets: List[List[Dict[str, Any]]] = [[] for _ in range(7)]
    unmatched: List[Dict[str, Any]] = []
    for nb in ranked:
        probe = (
            f"{nb.get('title', '')} {nb.get('sourceFileName', '')} "
            f"{' '.join(nb.get('keywords') or [])} "
            f"{clean_text(nb.get('executiveSummary') or '', 220)}"
        ).lower()
        best_ci = -1
        best_hits = 0
        for ci, theme in enumerate(chapter_themes):
            kws = theme[4]
            hits = sum(1 for kw in kws if kw.lower() in probe)
            if hits > best_hits:
                best_hits = hits
                best_ci = ci
        if best_ci >= 0:
            buckets[best_ci].append(nb)
        else:
            unmatched.append(nb)

    # Balance buckets using unmatched notebooks (round-robin into smallest buckets)
    for nb in unmatched:
        min_ci = min(range(7), key=lambda idx: len(buckets[idx]))
        buckets[min_ci].append(nb)

    # If any bucket is still empty (e.g., collection has only 1–6 PDFs), share ranked notebooks
    for ci in range(7):
        if not buckets[ci]:
            buckets[ci] = [ranked[ci % len(ranked)]]

    # Build a flat pool of granular source units per chapter (each unit = notebook + specific passage/section/qa slice)
    chapter_units: List[List[Dict[str, Any]]] = []
    for ci in range(7):
        b_nbs = buckets[ci]
        units: List[Dict[str, Any]] = []

        if len(b_nbs) >= 7:
            # Diverse notebooks: pick 7 distinct top notebooks (avoid duplicate titles!)
            used_titles: Set[str] = set()
            chosen: List[Dict[str, Any]] = []
            for nb in b_nbs:
                ht = _human_source_title(nb)
                if ht.lower() in used_titles and len(b_nbs) > 12:
                    continue
                used_titles.add(ht.lower())
                chosen.append(nb)
                if len(chosen) == 7:
                    break
            while len(chosen) < 7:
                chosen.append(b_nbs[len(chosen) % len(b_nbs)])
            for li, nb in enumerate(chosen):
                units.append(_slice_notebook_into_unit(nb, slice_idx=0, total_slices=1, fallback_idx=ci * 7 + li))
        else:
            # Few notebooks (1..6): expand each notebook's outline sections & citedPassages into 7 distinct page-cited slices!
            per_nb = max(1, (7 + len(b_nbs) - 1) // len(b_nbs))
            for nb in b_nbs:
                for s_idx in range(per_nb):
                    units.append(_slice_notebook_into_unit(nb, slice_idx=s_idx + ci, total_slices=max(per_nb, 7), fallback_idx=ci * 7 + len(units)))
                    if len(units) >= 7:
                        break
                if len(units) >= 7:
                    break
            while len(units) < 7:
                nb = b_nbs[len(units) % len(b_nbs)]
                units.append(_slice_notebook_into_unit(nb, slice_idx=len(units) + ci * 3, total_slices=12, fallback_idx=ci * 7 + len(units)))

        chapter_units.append(units[:7])

    return chapter_units


def _slice_notebook_into_unit(nb: Dict[str, Any], slice_idx: int, total_slices: int, fallback_idx: int) -> Dict[str, Any]:
    """Extract a rich, page-cited slice from a single NotebookLM JSON."""
    src_title = _human_source_title(nb)
    src_file = str(nb.get("sourceFileName") or "")
    pages = int(nb.get("pageCount") or 1)
    keywords = [clean_text(k, 40) for k in (nb.get("keywords") or []) if is_readable_prose(clean_text(k), 3)]

    # Outline section
    outline = nb.get("chapterOutline") or []
    section_heading = ""
    section_points: List[str] = []
    start_page = 1
    if outline:
        sec = outline[slice_idx % len(outline)]
        if isinstance(sec, dict):
            h = clean_text(sec.get("heading") or "", 95)
            if is_readable_prose(h, 6):
                section_heading = h
            start_page = int(sec.get("startPage") or 1)
            for kp in (sec.get("keyPoints") or []):
                ck = clean_text(kp, 180)
                if is_readable_prose(ck, 14):
                    section_points.append(ck)

    # Cited passages (pick 2–3 readable excerpts rotated by slice_idx)
    raw_cps = nb.get("citedPassages") or []
    good_cps: List[Dict[str, Any]] = []
    for cp in raw_cps:
        if not isinstance(cp, dict):
            continue
        ex = clean_text(cp.get("excerpt") or "", 420)
        if is_readable_prose(ex, 35):
            good_cps.append({
                "page": int(cp.get("page") or start_page),
                "section": clean_text(cp.get("section") or section_heading, 90),
                "excerpt": ex,
                "tags": [clean_text(t, 30) for t in (cp.get("tags") or []) if clean_text(t)],
            })
    selected_cps: List[Dict[str, Any]] = []
    if good_cps:
        off = slice_idx % len(good_cps)
        for j in range(min(3, len(good_cps))):
            selected_cps.append(good_cps[(off + j) % len(good_cps)])
        start_page = selected_cps[0]["page"]

    # Glossary items
    raw_gl = nb.get("glossary") or []
    good_gl: List[Tuple[str, str]] = []
    for g in raw_gl:
        if isinstance(g, dict):
            term = clean_text(g.get("term") or g.get("word") or "", 50)
            defn = clean_text(g.get("definition") or g.get("meaning") or "", 180)
            if is_readable_prose(term, 3) and is_readable_prose(defn, 12):
                good_gl.append((term, defn))
    if good_gl:
        off = (slice_idx * 2) % len(good_gl)
        good_gl = good_gl[off:] + good_gl[:off]

    # Key formulas / definitions
    raw_kf = nb.get("keyFormulasAndDefinitions") or []
    good_kf: List[str] = []
    for kf in raw_kf:
        if isinstance(kf, dict):
            nm = clean_text(kf.get("name") or kf.get("term") or "", 70)
            ex = clean_text(kf.get("expression") or kf.get("definition") or kf.get("statement") or "", 200)
            txt = f"{nm}: {ex}" if nm and ex else (nm or ex)
        else:
            txt = clean_text(kf, 200)
        if is_readable_prose(txt, 14):
            good_kf.append(txt)

    # Study guide Q&A
    raw_qa = nb.get("studyGuideQA") or []
    good_qa: List[Tuple[str, str]] = []
    for qa in raw_qa:
        if isinstance(qa, dict):
            q = clean_text(qa.get("question") or "", 180)
            a = clean_text(qa.get("answer") or "", 280)
            if is_readable_prose(q, 12) and is_readable_prose(a, 18):
                good_qa.append((q, a))
    if good_qa:
        off = slice_idx % len(good_qa)
        good_qa = good_qa[off:] + good_qa[:off]

    # Misconceptions
    raw_mc = nb.get("misconceptions") or []
    good_mc: List[Tuple[str, str]] = []
    for mc in raw_mc:
        if isinstance(mc, dict):
            myth = clean_text(mc.get("myth") or mc.get("misconception") or "", 160)
            corr = clean_text(mc.get("correction") or mc.get("reality") or mc.get("clarification") or "", 220)
            if is_readable_prose(myth, 12) and is_readable_prose(corr, 16):
                good_mc.append((myth, corr))

    exec_sum = clean_text(nb.get("executiveSummary") or "", 420)
    if not is_readable_prose(exec_sum, 30):
        exec_sum = f"Source study of {src_title} ({pages} pages), preserving classical insights and textual citations."

    audio_script = clean_text(nb.get("audioOverviewScript") or "", 380)
    if not is_readable_prose(audio_script, 30):
        audio_script = ""

    return {
        "notebookId": str(nb.get("notebookId") or f"nb_{fallback_idx}"),
        "sourceTitle": src_title,
        "sourceFileName": src_file,
        "pageCount": pages,
        "startPage": start_page,
        "sectionHeading": section_heading,
        "sectionPoints": section_points,
        "executiveSummary": exec_sum,
        "citedPassages": selected_cps,
        "glossary": good_gl[:6],
        "formulas": good_kf[:4],
        "studyGuideQA": good_qa[:7],
        "misconceptions": good_mc[:3],
        "audioScript": audio_script,
        "keywords": keywords[:10],
        "guruId": str(nb.get("guruId") or ""),
        "guruNameEn": str(nb.get("guruNameEn") or ""),
        "guruNameTa": str(nb.get("guruNameTa") or ""),
    }


# =============================================================================
# 82-Book-Standard JSON Compiler (Passes validate_vwi_book.py with 0 Errors!)
# =============================================================================
def build_book_json(
    book_key: str,
    spec: Dict[str, Any],
    notebooks: List[Dict[str, Any]],
    valid_images: Set[str],
    gurus_map: Dict[str, Dict[str, Any]],
) -> Dict[str, Any]:
    guru = gurus_map.get(spec["guru_id"], {})
    guru_en = guru.get("nameEn") or spec["guru_id"]
    guru_ta = guru.get("nameTa") or guru_en

    # Resolve verified cover_image & image_pool against assets/chapters/
    fallback_img = sorted(valid_images)[0]
    cover_img = spec["cover_image"] if spec["cover_image"] in valid_images else fallback_img
    img_pool = [im for im in spec["image_pool"] if im in valid_images] or [cover_img]

    # Collect top unique source titles for sources_line & sources array
    unique_sources: List[str] = []
    seen_src: Set[str] = set()
    for nb in sorted(notebooks, key=_notebook_richness_score, reverse=True):
        st = _human_source_title(nb)
        if st.lower() not in seen_src:
            seen_src.add(st.lower())
            unique_sources.append(st)
        if len(unique_sources) >= 12:
            break
    sources_line = " • ".join(unique_sources[:8]) if unique_sources else spec["subtitle_en"]
    if len(notebooks) > 8:
        sources_line += f" • (+{len(notebooks) - 8} additional source manuscripts/PDFs)"

    chapter_themes = spec["chapter_themes"]
    chapter_seeds = extract_lesson_seeds_for_book(notebooks, chapter_themes)

    chapters_out: List[Dict[str, Any]] = []
    for ci in range(7):
        cnum = ci + 1
        ch_en, ch_ta, ch_hi, ch_te, ch_kws, raw_hero = chapter_themes[ci]
        hero_img = raw_hero if raw_hero in valid_images else img_pool[ci % len(img_pool)]
        seeds = chapter_seeds[ci]

        ch_sources_preview = ", ".join(dict.fromkeys(s["sourceTitle"] for s in seeds[:4]))
        provenance_prefix = f"[{spec['provenance_notice']}] " if spec.get("provenance_notice") else ""
        ch_intro = (
            f"{provenance_prefix}இயல் {cnum}: {ch_ta} — {spec['title_ta']} நூலின் இப்பாடப்பகுதி "
            f"({ch_sources_preview}) முதலிய மூல ஆவணங்களிலிருந்து 7 ஆழ்ந்த பாடங்களாகத் தொகுக்கப்பட்டுள்ளது. "
            f"Chapter {cnum} explores {ch_en} through 7 source-cited lessons grounded in {ch_sources_preview}."
        )
        outcomes = [
            f"{ch_ta} ({ch_en}) குறித்த மூல ஆவணச் சான்றுகளையும் மையக் கோட்பாடுகளையும் தெளிவாக விளக்குதல்.",
            f"{ch_sources_preview} ஆகிய மூல நூல்களிலிருந்து முக்கிய கலைச்சொற்கள், மேற்கோள்கள் மற்றும் வினா–விடைகளைப் பகுத்தாய்தல்.",
            f"கடமை (Duty), கண்ணியம் (Dignity), கட்டுப்பாடு (Discipline) ஆகிய முப்பெரும் அறநெறிகளோடு இப்பாடக் கருத்துகளை அன்றாட வாழ்வில் பொருத்துதல்.",
        ]

        lessons_out: List[Dict[str, Any]] = []
        for li in range(7):
            lnum = li + 1
            code = f"{cnum}.{lnum}"
            u = seeds[li]
            les_img1 = img_pool[(ci * 3 + li) % len(img_pool)]
            les_img2 = img_pool[(ci * 3 + li + 2) % len(img_pool)]
            if les_img2 == les_img1 and len(img_pool) > 1:
                les_img2 = img_pool[(ci * 3 + li + 3) % len(img_pool)]

            src_t = u["sourceTitle"]
            sec_h = u["sectionHeading"]
            spg = u["startPage"]
            pg_cnt = u["pageCount"]
            kws = u["keywords"] or list(ch_kws[:5])
            kw_str = ", ".join(kws[:5])

            # Craft crisp, unique lesson title (NEVER generic!)
            if sec_h and sec_h.lower() not in src_t.lower() and not sec_h.lower().startswith("section "):
                les_title_en = f"{src_t} — {sec_h}"
            else:
                focus_kw = kws[li % len(kws)].title() if kws else f"Core Theme {lnum}"
                les_title_en = f"{src_t} — {focus_kw} & Textual Synthesis (p. {spg})"
            les_title_en = clean_text(les_title_en, 125)
            les_title_ta = f"{ch_ta.split('—')[0].strip()} ({code}): {les_title_en[:85]}"

            # Primary passage & source citation
            cp0 = u["citedPassages"][0] if u["citedPassages"] else None
            cp1 = u["citedPassages"][1] if len(u["citedPassages"]) > 1 else None
            cp2 = u["citedPassages"][2] if len(u["citedPassages"]) > 2 else None
            source_cite = f"{src_t} (p. {cp0['page'] if cp0 else spg} of {pg_cnt} · {u['sourceFileName']})"

            # Verse / anchor aphorism + transliteration
            verse_ta = spec["anchor_verse_ta"]
            if cp0 and any("\u0b80" <= ch <= "\u0bff" for ch in cp0["excerpt"]):
                verse_ta = clean_text(cp0["excerpt"], 220)
            translit = u["formulas"][0] if u["formulas"] else (
                f"{spec['anchor_translit']} [Key concepts: {kw_str}]"
            )

            # Padavurai (word-by-word glossary breakdown)
            if u["glossary"]:
                padavurai = "; ".join(f"{t} = {d}" for t, d in u["glossary"][:4])
            else:
                padavurai = "; ".join(f"{k.title()} = Core textual concept in {src_t} (p. {spg})" for k in kws[:4])

            # Meaning
            meaning_parts = [
                f"இப்பாடம் '{src_t}' (பக்கம் {spg}/{pg_cnt}) என்ற மூல ஆவணத்தின் அடிப்படையில் {ch_ta} தொடர்பான நுட்பங்களைத் தெளிவுபடுத்துகிறது.",
                u["executiveSummary"],
            ]
            if cp0:
                meaning_parts.append(f"Primary passage (p. {cp0['page']}): \"{clean_text(cp0['excerpt'], 240)}\"")
            meaning = " ".join(meaning_parts)

            # Exposition paragraphs (3 rich paragraphs grounded in real citations!)
            exp1 = (
                f"In '{src_t}' ({pg_cnt} pages, indexed under {guru_en} / {guru_ta}), this study examines "
                f"{sec_h or ch_en} with focus on {kw_str}. "
                + (
                    f"A direct passage from page {cp0['page']} ({cp0['section'] or src_t}) states: "
                    f"\"{clean_text(cp0['excerpt'], 340)}\""
                    if cp0
                    else u["executiveSummary"]
                )
            )
            if cp1:
                exp2 = (
                    f"Expanding this teaching on page {cp1['page']}, the source further clarifies: "
                    f"\"{clean_text(cp1['excerpt'], 340)}\" "
                    f"Together with the section key points ({'; '.join(u['sectionPoints'][:3]) or kw_str}), "
                    f"this establishes a structured link between scriptural principles and disciplined practice."
                )
            elif u["sectionPoints"]:
                exp2 = (
                    f"The structural outline of '{src_t}' highlights essential pillars including: "
                    f"{' | '.join(u['sectionPoints'][:4])}. "
                    f"Studying these points in sequence ensures accurate comprehension without losing textual context."
                )
            else:
                exp2 = (
                    f"Across its {pg_cnt} pages, '{src_t}' weaves together {kw_str} to guide learners from "
                    f"foundational concepts toward mature insight under the guidance of {guru_en}."
                )

            if cp2:
                exp3 = (
                    f"Further textual evidence on page {cp2['page']} reinforces the practical dimension: "
                    f"\"{clean_text(cp2['excerpt'], 300)}\" "
                    f"In the Gurukulam framework of Duty, Dignity, and Discipline, students apply this insight "
                    f"through steady daily study and respectful inquiry."
                )
            elif u["formulas"]:
                exp3 = (
                    f"Key definitions and principles documented in '{src_t}' include: "
                    f"{' ; '.join(u['formulas'][:3])}. "
                    f"Reflecting on these principles bridges academic reading with lived clarity."
                )
            elif u["audioScript"]:
                exp3 = (
                    f"Mentor Briefing Synthesis ({guru_en}): {clean_text(u['audioScript'], 320)}"
                )
            else:
                exp3 = (
                    f"தமிழ்–வேத குருகுலப் பார்வையில், '{src_t}' எடுத்துரைக்கும் {kw_str} ஆகிய கோட்பாடுகள் "
                    f"வெறும் நூலறிவாக நின்றுவிடாமல், அன்றாட ஒழுக்கம், பணிவு மற்றும் சமூக நலனாக மலர வேண்டும்."
                )

            key_takeaway = (
                f"From {src_t} (p. {spg}): Master {kw_str} through clear source comprehension and steady Duty, Dignity & Discipline."
            )
            if u["formulas"]:
                key_takeaway = clean_text(f"{u['formulas'][0]} ({src_t}, p. {spg})", 220)

            # Story / Contextual Case Study Addendum (grounded in source + Guru lineage)
            story_title = f"Gurukulam Reflection on {src_t} ({guru_en})"
            story_source = f"{src_t} (p. {spg}) & {spec['tradition_ta']}"
            story_p1 = (
                f"In the serene Gurukulam study circle guided by {guru_en} ({guru_ta}), a seeker opened "
                f"'{src_t}' at page {spg} and asked how the teaching on {sec_h or ch_en} applies amid modern distractions."
            )
            story_p2 = (
                f"Pointing directly to the text's core terms ({kw_str}), {guru_en} explained: "
                + (
                    f"\"{clean_text(u['studyGuideQA'][0][1], 240)}\" "
                    if u["studyGuideQA"]
                    else f"\"Authentic mastery begins when we read primary sources patiently instead of rushing past their context.\" "
                )
                + f"Seeing how every principle connects back to daily character, the learner resolved to practice one concrete step each day."
            )
            story_moral = f"Patient study of authentic sources ({src_t}) turns scattered information into calm, actionable wisdom."
            story_questions = [
                f"How does the passage on page {spg} of '{src_t}' connect {kws[0] if kws else 'its core theme'} to daily conduct?",
                f"What misconception might arise if someone reads '{sec_h or src_t}' without guidance from a disciplined lineage?",
            ]

            # 7W Questions & Answers (ALL 7 keys mandatory: what, how, who, when, where, why, while)
            q_slots = ["what", "how", "who", "when", "where", "why", "while"]
            default_qa: Dict[str, Tuple[str, str]] = {
                "what": (
                    f"What is the central teaching of '{src_t}' (p. {spg}) in the context of {ch_en}?",
                    clean_text(u["executiveSummary"], 260),
                ),
                "how": (
                    f"How does '{src_t}' structure and demonstrate the concepts of {kw_str}?",
                    clean_text(
                        (cp0["excerpt"] if cp0 else f"It unfolds systematically across {pg_cnt} pages using textual analysis, key definitions, and applied reflection."),
                        260,
                    ),
                ),
                "who": (
                    f"Who preserves and guides the study of this treatise within the Guru Kula Desam Council?",
                    f"{guru_en} ({guru_ta}) serves as the guiding Chair for this collection, honoring the classical lineage of '{src_t}'.",
                ),
                "when": (
                    f"When should a learner study and apply the lessons of '{sec_h or src_t}'?",
                    f"During dedicated daily study hours (Swadhyaya) and whenever ethical decisions involving {kw_str} arise.",
                ),
                "where": (
                    f"Where in the source corpus is this specific teaching documented?",
                    f"In '{src_t}' (file: {u['sourceFileName']}), beginning around page {spg} of {pg_cnt} ({sec_h or 'primary section'}).",
                ),
                "why": (
                    f"Why are primary citations and accurate definitions essential when studying {ch_en}?",
                    (
                        f"Because they prevent distortion: {u['misconceptions'][0][1]}"
                        if u["misconceptions"]
                        else f"Because grounding study in '{src_t}' prevents hearsay and preserves authentic lineage meaning."
                    ),
                ),
                "while": (
                    f"While practicing the principles of '{src_t}', what inner attitude should a student maintain?",
                    "Maintain humility (Vinaya), calm attentiveness, respect for the textual tradition, and consistency in daily duty.",
                ),
            }
            questions: Dict[str, str] = {}
            question_answers: Dict[str, str] = {}
            for qi, qk in enumerate(q_slots):
                if qi < len(u["studyGuideQA"]):
                    questions[qk] = u["studyGuideQA"][qi][0]
                    question_answers[qk] = u["studyGuideQA"][qi][1]
                else:
                    questions[qk], question_answers[qk] = default_qa[qk]

            # 3Ds: Duty (kadamai), Discipline (kattuppadu), Dignity (kanniyam)
            duty_3ds = {
                "kadamai": f"கடமை (Duty): '{src_t}' (ப. {spg}) உணர்த்தும் {kw_str} ஆகிய நெறிகளைக் கற்று, குடும்பத்திலும் சமூகத்திலும் பொறுப்புடன் நடைமுறைப்படுத்துதல்.",
                "kattuppadu": f"கட்டுப்பாடு (Discipline): மூல நூலின் ஒழுங்கை மாற்றாமல், அன்றாட வாசிப்பு, சிந்தனை மற்றும் புலனடக்கத்துடன் {ch_ta.split('—')[0].strip()} பயிற்சியைத் தொடர்தல்.",
                "kanniyam": f"கண்ணியம் (Dignity): குருமரபு, மூல ஆசிரியர்கள் மற்றும் சக மாணவர்களைப் பணிவுடனும் கண்ணியத்துடனும் மதித்தல்.",
            }

            activity = (
                f"Create a 1-page structured study note summarizing page {spg} of '{src_t}' — map 3 key terms "
                f"({', '.join(kws[:3])}) to 1 concrete daily practice in your own life. "
                f"('{src_t}' பக்கம் {spg}-இன் 3 முக்கிய கருத்துகளை அன்றாட ஒழுக்கத்துடன் இணைத்து அட்டவணை உருவாக்குக.)"
            )
            parent_note = (
                f"Mentor / Family Guide: Discuss '{src_t}' ({ch_en}) together for 5 minutes and invite learners "
                f"to explain '{kws[0] if kws else ch_en}' in their own words."
            )

            # Sacred Text Study (ALL 7 mandatory keys!)
            wbw = [f"{t} — {d}" for t, d in u["glossary"][:5]]
            if len(wbw) < 3:
                for kw in kws[:5]:
                    entry = f"{kw.title()} — Essential term analyzed in {src_t} (p. {spg})"
                    if entry not in wbw:
                        wbw.append(entry)
            deep_comm = [
                f"Textual Provenance: '{src_t}' ({pg_cnt} pages, {u['sourceFileName']}) anchors Lesson {code} within {spec['short_en']}. "
                + (f"On page {cp0['page']}, the text emphasizes: \"{clean_text(cp0['excerpt'], 260)}\"" if cp0 else u["executiveSummary"]),
                f"Pedagogical Integration ({guru_en}): By pairing primary citations with the 3D pillar of Duty, Dignity, and Discipline, "
                f"learners gain both intellectual precision and living ethical clarity across {kw_str}.",
            ]
            sacred_text_study = {
                "text_type_ta": spec["text_type_ta"],
                "tradition_ta": spec["tradition_ta"],
                "stanzas_ta": verse_ta,
                "stanzas_en": f"{spec['anchor_translit']}\nSource Focus ({src_t}, p. {spg}): {clean_text(cp0['excerpt'] if cp0 else u['executiveSummary'], 260)}",
                "word_by_word": wbw[:5],
                "deep_commentary": deep_comm,
                "recitation_note": f"Read the source citation from '{src_t}' (p. {spg}) slowly with calm breath, pausing to reflect on each key term ({', '.join(kws[:3])}).",
            }

            # Scholarly Reading (>= 2 structured sections!)
            mc_note = (
                f"Common Misconception Clarified — Myth: \"{u['misconceptions'][0][0]}\" Correction: {u['misconceptions'][0][1]}"
                if u["misconceptions"]
                else f"Critical Reading Note: Always read '{src_t}' in full textual context ({sec_h or ch_en}) rather than isolating single phrases."
            )
            scholarly_reading = [
                {
                    "heading_ta": f"மூல ஆவண ஆய்வு: {src_t} (பக்கம் {spg})",
                    "kind": "essay",
                    "paragraphs": [
                        exp1,
                        mc_note,
                    ],
                    "callout_ta": f"மூலச் சான்று: {src_t} (ப. {spg}/{pg_cnt}) — {guru_ta} வழிகாட்டல்.",
                },
                {
                    "heading_ta": f"குருகுல ஒருங்கிணைப்பு: {ch_ta.split('—')[0].strip()} ({code})",
                    "kind": "synthesis",
                    "paragraphs": [
                        exp2,
                        f"Across {spec['short_en']}, Lesson {code} bridges classical textual depth with practical clarity for modern learners, "
                        f"reinforcing Duty (கடமை), Dignity (கண்ணியம்), and Discipline (கட்டுப்பாடு).",
                    ],
                    "callout_ta": key_takeaway,
                },
            ]

            lessons_out.append({
                "code": code,
                "title_ta": les_title_ta,
                "title_en": les_title_en,
                "verse_ta": verse_ta,
                "translit": translit,
                "source": source_cite,
                "padavurai": padavurai,
                "meaning": meaning,
                "exposition_paragraphs": [exp1, exp2, exp3],
                "key_takeaway": key_takeaway,
                "story_placement": "addendum",
                "story_title": story_title,
                "story_source": story_source,
                "story_paragraphs": [story_p1, story_p2],
                "story_moral": story_moral,
                "story_questions": story_questions,
                "image": les_img1,
                "image_2": les_img2,
                "questions": questions,
                "question_answers": question_answers,
                "duty_3ds": duty_3ds,
                "activity": activity,
                "parent_note": parent_note,
                "sacred_text_study": sacred_text_study,
                "scholarly_reading": scholarly_reading,
            })

        chapters_out.append({
            "num": str(cnum),
            "ch_num": str(cnum),
            "neri_badge": f"{spec['title_ta'].split(':')[0].strip()} • {book_key}.{cnum} {ch_ta.split('—')[0].strip()}",
            "title_ta": ch_ta,
            "title_en": ch_en,
            "title_hi": ch_hi,
            "title_te": ch_te,
            "hero_image": hero_img,
            "intro": ch_intro,
            "learning_outcomes": outcomes,
            "lessons": lessons_out,
        })

    return {
        "key": book_key,
        "grade": book_key,
        "book_num": book_key,
        "slug": spec["slug"],
        "series": spec["series_name_en"],
        "seriesId": spec["series_id"],
        "seriesNum": spec["series_num"],
        "series_ta": spec["series_name_ta"],
        "isVedic": spec["is_vedic"],
        "isComparativeEsoteric": spec["is_comparative_esoteric"],
        "provenanceNotice": spec.get("provenance_notice", ""),
        "tier": spec["tier"],
        "tier_ta": spec["tier_ta"],
        "title_ta": spec["title_ta"],
        "title_en": spec["title_en"],
        "title_hi": spec["title_hi"],
        "title_te": spec["title_te"],
        "subtitle_en": spec["subtitle_en"],
        "subtitle_ta": spec["subtitle_ta"],
        "stage_en": spec["subtitle_en"],
        "stage_ta": spec["stage_ta"],
        "sources_line": sources_line,
        "sources": unique_sources,
        "sourceNotebookCount": len(notebooks),
        "guruId": spec["guru_id"],
        "guruNameEn": guru_en,
        "guruNameTa": guru_ta,
        "cover_image": cover_img,
        "generated_by": COMPILER_TAG,
        "curriculum_profile": {
            "grade": book_key,
            "story_pct": 25,
            "stage_focus": spec["subtitle_en"],
            "stage_focus_ta": spec["stage_ta"],
            "stage_focus_en": spec["title_en"],
        },
        "chapters": chapters_out,
    }


# =============================================================================
# AntV Chapter Infographics Builder (`data/chapter_infographics/book_<key>.json`)
# =============================================================================
def build_chapter_infographic_json(book_data: Dict[str, Any], palette_idx: int) -> Dict[str, Any]:
    key = str(book_data["key"])
    palette = PALETTES[palette_idx % len(PALETTES)]
    chapters_ig: List[Dict[str, Any]] = []
    for ci, ch in enumerate(book_data["chapters"]):
        cnum = ci + 1
        ch_en = clean_text(ch.get("title_en") or f"Chapter {cnum}", 140)
        ch_ta = clean_text(ch.get("title_ta") or ch_en, 140)
        ch_hi = clean_text(ch.get("title_hi") or f"अध्याय {cnum}: {ch_en}", 140)
        ch_te = clean_text(ch.get("title_te") or f"అధ్యాయం {cnum}: {ch_en}", 140)
        items: List[Dict[str, Any]] = []
        for li, les in enumerate(ch["lessons"]):
            code = les["code"]
            l_en = clean_text(les["title_en"], 90)
            l_ta = clean_text(les["title_ta"], 90)
            if " — " in l_en:
                lbl_en, desc_en = [p.strip() for p in l_en.split(" — ", 1)]
            else:
                lbl_en, desc_en = l_en, clean_text(les["key_takeaway"], 130)
            if ": " in l_ta:
                lbl_ta, desc_ta = [p.strip() for p in l_ta.split(": ", 1)]
            else:
                lbl_ta, desc_ta = l_ta, clean_text(les["key_takeaway"], 130)
            items.append({
                "code": code,
                "lesson_index": li,
                "icon": pick_icon(f"{l_en} {ch_en}", li),
                "label": {
                    "en": lbl_en,
                    "ta": lbl_ta,
                    "hi": f"पाठ {code}: {lbl_en}",
                    "te": f"పాఠం {code}: {lbl_en}",
                },
                "desc": {
                    "en": clean_text(desc_en, 140),
                    "ta": clean_text(desc_ta, 140),
                    "hi": clean_text(desc_en, 140),
                    "te": clean_text(desc_en, 140),
                },
            })
        chapters_ig.append({
            "ch_index": ci,
            "ch_num": cnum,
            "template": pick_template(ch_en, ci),
            "hero_image": ch["hero_image"],
            "title": {"en": ch_en, "ta": ch_ta, "hi": ch_hi, "te": ch_te},
            "big_idea": {
                "en": clean_text(f"7 source-cited lessons across {ch_en}", 165),
                "ta": clean_text(ch["intro"], 165),
                "hi": clean_text(f"{ch_hi} — 7 प्रमाणित पाठों का दृश्य मानचित्र", 165),
                "te": clean_text(f"{ch_te} — 7 ప్రామాణిక పాఠాల దృశ్య సారాంశం", 165),
            },
            "items": items,
            "compare": None,
        })
    return {
        "book_key": key,
        "slug": book_data["slug"],
        "book_title": {
            "en": book_data["title_en"].split(" — ")[0].strip(),
            "ta": book_data["title_ta"],
            "hi": book_data["title_hi"],
            "te": book_data["title_te"],
        },
        "palette": palette,
        "chapters": chapters_ig,
    }


# =============================================================================
# Illuminated Scroll Atlas Specs (`data/diagrams/book_<key>.json` + `_i18n`)
# =============================================================================
def build_scroll_atlas_specs(
    book_data: Dict[str, Any],
    site_root: Path,
) -> Tuple[Dict[str, Any], Dict[str, Any]]:
    key = str(book_data["key"])
    short_en = book_data["title_en"].split(" — ")[0].strip()
    chs = book_data["chapters"]
    art_path = str(site_root / "assets" / "chapters" / book_data["cover_image"])

    # Group 7 chapters into 4 balanced pillars: (Ch1-2), (Ch3-4), (Ch5-6), (Ch7)
    pillar_groups = [
        ("PILLAR I", "தூண் 1", "स्तंभ 1", "స్తంభం 1", "teal", "emerald", [0, 1]),
        ("PILLAR II", "தூண் 2", "स्तंभ 2", "స్తంభం 2", "purple", "indigo", [2, 3]),
        ("PILLAR III", "தூண் 3", "स्तंभ 3", "స్తంభం 3", "gold", "solar", [4, 5]),
        ("PILLAR IV", "தூண் 4", "स्तंभ 4", "స్తంభం 4", "sky", "cobalt", [6]),
    ]

    pillars_en: List[Dict[str, Any]] = []
    pillars_i18n: List[Dict[str, Any]] = []

    for pk_en, pk_ta, pk_hi, pk_te, acc, node_acc, idxs in pillar_groups:
        c_range = f"Ch {idxs[0]+1}–{idxs[-1]+1}" if len(idxs) > 1 else f"Ch {idxs[0]+1}"
        lead_ch = chs[idxs[0]]
        lead_en = lead_ch["title_en"].split(" — ")[0].strip()
        lead_ta = lead_ch["title_ta"].split(" — ")[0].strip()
        lead_hi = lead_ch.get("title_hi", lead_en).split(" — ")[0].strip()
        lead_te = lead_ch.get("title_te", lead_en).split(" — ")[0].strip()

        nodes_en: List[Dict[str, Any]] = []
        nodes_i18n: List[Dict[str, Any]] = []
        for idx in idxs:
            c = chs[idx]
            c_en = c["title_en"].split(" — ")[0].strip()
            c_ta = c["title_ta"].split(" — ")[0].strip()
            c_hi = c.get("title_hi", c_en).split(" — ")[0].strip()
            c_te = c.get("title_te", c_en).split(" — ")[0].strip()
            l1 = c["lessons"][0]["title_en"].split(" — ")[0].strip()[:62]
            l2 = c["lessons"][-1]["title_en"].split(" — ")[0].strip()[:62]
            nodes_en.append({
                "title": f"Ch {idx+1}: {c_en[:56]}",
                "badge": f"CHAPTER {idx+1} · 7 LESSONS",
                "lines": [f"Core focus: {l1}", f"Culmination: {l2}"],
                "accent": node_acc,
                "level": 4,
                "dashed": False,
                "edge_label": f"Ch {idx+1}",
            })
            nodes_i18n.append({
                "title": {
                    "en": f"Ch {idx+1}: {c_en[:56]}",
                    "ta": f"இயல் {idx+1}: {c_ta[:56]}",
                    "hi": f"अ. {idx+1}: {c_hi[:56]}",
                    "te": f"అ. {idx+1}: {c_te[:56]}",
                },
                "badge": {
                    "en": f"CHAPTER {idx+1}",
                    "ta": f"இயல் {idx+1}",
                    "hi": f"अध्याय {idx+1}",
                    "te": f"అధ్యాయం {idx+1}",
                },
                "lines": {
                    "en": [f"Core focus: {l1}", f"Culmination: {l2}"],
                    "ta": [f"மையம்: {c_ta[:64]}", f"7 மூலப் பாடங்கள் · {l1[:48]}"],
                    "hi": [f"मुख्य विषय: {c_hi[:64]}", f"7 प्रमाणित पाठ · {l1[:48]}"],
                    "te": [f"ప్రధాన అంశం: {c_te[:64]}", f"7 ప్రామాణిక పాఠాలు · {l1[:48]}"],
                },
                "accent": node_acc,
                "level": 4,
                "dashed": False,
                "edge_label": {"en": f"Ch {idx+1}", "ta": f"இயல் {idx+1}", "hi": f"अ. {idx+1}", "te": f"అ. {idx+1}"},
            })

        pillars_en.append({
            "kicker": pk_en,
            "title": f"{c_range}: {lead_en[:46]}",
            "accent": acc,
            "edge_label": c_range,
            "lead": {
                "badge": f"LEVEL 3 · {pk_en}",
                "title": lead_en[:54],
                "lines": [
                    f"{len(idxs)*7} structured lessons guided by {book_data['guruNameEn']}",
                    clean_text(lead_ch["learning_outcomes"][0], 78),
                ],
            },
            "nodes": nodes_en,
        })
        pillars_i18n.append({
            "kicker": {"en": pk_en, "ta": pk_ta, "hi": pk_hi, "te": pk_te},
            "title": {
                "en": f"{c_range}: {lead_en[:46]}",
                "ta": f"{c_range}: {lead_ta[:46]}",
                "hi": f"{c_range}: {lead_hi[:46]}",
                "te": f"{c_range}: {lead_te[:46]}",
            },
            "accent": acc,
            "edge_label": {"en": c_range, "ta": c_range, "hi": c_range, "te": c_range},
            "lead": {
                "badge": {
                    "en": f"LEVEL 3 · {pk_en}",
                    "ta": f"நிலை 3 · {pk_ta}",
                    "hi": f"स्तर 3 · {pk_hi}",
                    "te": f"స్థాయి 3 · {pk_te}",
                },
                "title": {"en": lead_en[:54], "ta": lead_ta[:54], "hi": lead_hi[:54], "te": lead_te[:54]},
                "lines": {
                    "en": [f"{len(idxs)*7} lessons · {book_data['guruNameEn']}", clean_text(book_data["subtitle_en"], 76)],
                    "ta": [f"{len(idxs)*7} பாடங்கள் · {book_data['guruNameTa']}", clean_text(book_data["stage_ta"], 76)],
                    "hi": [f"{len(idxs)*7} पाठ · {book_data['guruNameEn']}", clean_text(book_data["title_hi"], 76)],
                    "te": [f"{len(idxs)*7} పాఠాలు · {book_data['guruNameEn']}", clean_text(book_data["title_te"], 76)],
                },
            },
            "nodes": nodes_i18n,
        })

    spec_en = {
        "book_key": key,
        "slug": book_data["slug"],
        "title": book_data["title_en"],
        "subtitle_footer": f"{book_data['series'].upper()} · BOOK {key} · 7 CHAPTERS / 49 LESSONS",
        "sources": clean_text(book_data["sources_line"], 120),
        "artwork": art_path,
        "root": {
            "badge": f"LEVEL 1 · {book_data['series'].upper()}",
            "title": short_en,
            "lines": [
                clean_text(book_data["subtitle_en"], 90),
                f"Guided by {book_data['guruNameEn']} ({book_data['guruNameTa']}) · {book_data['sourceNotebookCount']} Source Notebooks",
            ],
            "accent": "indigo",
        },
        "pillars": pillars_en,
        "synthesis": {
            "badge": "DUTY · DIGNITY · DISCIPLINE — LIVING SYNTHESIS",
            "title": f"Integrating {short_en} into Daily Gurukulam Life",
            "lines": [
                f"49 source-cited lessons uniting authentic texts, 7W Q&A, and 3D character reflection",
                "Open-access scholarship for lifelong seekers across English, Tamil, Hindi & Telugu",
            ],
            "accent": "gold",
        },
    }

    spec_i18n = {
        "book_key": key,
        "slug": book_data["slug"],
        "title": {
            "en": book_data["title_en"],
            "ta": book_data["title_ta"],
            "hi": book_data["title_hi"],
            "te": book_data["title_te"],
        },
        "subtitle_footer": {
            "en": f"{book_data['series'].upper()} · BOOK {key}",
            "ta": f"{book_data['series_ta']} · நூல் {key}",
            "hi": f"{book_data['series']} · ग्रन्थ {key}",
            "te": f"{book_data['series']} · గ్రంథం {key}",
        },
        "sources": {
            "en": clean_text(book_data["sources_line"], 120),
            "ta": clean_text(book_data["sources_line"], 120),
            "hi": clean_text(book_data["sources_line"], 120),
            "te": clean_text(book_data["sources_line"], 120),
        },
        "root": {
            "badge": {
                "en": f"LEVEL 1 · {book_data['series'].upper()}",
                "ta": f"நிலை 1 · {book_data['series_ta']}",
                "hi": f"स्तर 1 · {book_data['series']}",
                "te": f"స్థాయి 1 · {book_data['series']}",
            },
            "title": {
                "en": short_en,
                "ta": book_data["title_ta"],
                "hi": book_data["title_hi"],
                "te": book_data["title_te"],
            },
            "lines": {
                "en": [clean_text(book_data["subtitle_en"], 90), f"Chair: {book_data['guruNameEn']} · 7 Chapters / 49 Lessons"],
                "ta": [clean_text(book_data["subtitle_ta"], 90), f"குரு: {book_data['guruNameTa']} · 7 இயல்கள் / 49 பாடங்கள்"],
                "hi": [clean_text(book_data["title_hi"], 90), f"आचार्य: {book_data['guruNameEn']} · 7 अध्याय / 49 पाठ"],
                "te": [clean_text(book_data["title_te"], 90), f"ఆచార్యులు: {book_data['guruNameEn']} · 7 అధ్యాయాలు / 49 పాఠాలు"],
            },
            "accent": "indigo",
        },
        "pillars": pillars_i18n,
        "synthesis": {
            "badge": {
                "en": "DUTY · DIGNITY · DISCIPLINE",
                "ta": "கடமை · கண்ணியம் · கட்டுப்பாடு",
                "hi": "कर्तव्य · गरिमा · अनुशासन",
                "te": "కర్తవ్యం · గౌరవం · క్రమశిక్షణ",
            },
            "title": {
                "en": f"Living Synthesis — {short_en}",
                "ta": f"வாழ்வியல் ஒருங்கிணைப்பு — {book_data['title_ta']}",
                "hi": f"जीवन्त समन्वय — {book_data['title_hi']}",
                "te": f"జీవన సమన్వయం — {book_data['title_te']}",
            },
            "lines": {
                "en": ["49 source-cited lessons with 7W Q&A & scholarly commentary", "Open-access 4-language Gurukulam textbook edition"],
                "ta": ["49 மூல ஆதாரப் பாடங்கள், 7W வினா–விடை & ஆய்வுரைகள்", "4 மொழிகளிலும் அனைவருக்கும் திறந்த குருகுலப் பாடநூல்"],
                "hi": ["49 प्रमाणित पाठ, 7W प्रश्नोत्तर एवं शोध टीका", "चार भाषाओं में मुक्त गुरुकुल पाठ्यपुस्तक"],
                "te": ["49 ప్రామాణిక పాఠాలు, 7W ప్రశ్నోత్తరాలు & వ్యాఖ్యానం", "నాలుగు భాషల్లో ఉచిత గురుకుల పాఠ్యపుస్తకం"],
            },
            "accent": "gold",
        },
    }
    return spec_en, spec_i18n


# =============================================================================
# Dedicated Book Landing Page Builder (`books/<slug>/index.html` — v24.0 Parity)
# =============================================================================
def extract_site_chrome(site_root: Path) -> Tuple[str, str]:
    """Extract live <head>+<header> and <footer>+<scripts> chrome from books/agamaviyal-28/index.html."""
    ref = site_root / "books" / "agamaviyal-28" / "index.html"
    if not ref.exists():
        raise FileNotFoundError(f"Reference v24.0 book page missing: {ref}")
    raw = ref.read_text(encoding="utf-8")
    m_main_open = re.search(r"<main[^>]*>", raw)
    m_main_close = re.search(r"</main>", raw)
    if not m_main_open or not m_main_close:
        raise RuntimeError(f"Could not locate <main> markers in {ref}")
    head_header = raw[: m_main_open.end()]
    footer_tail = raw[m_main_close.start() :]
    return head_header, footer_tail


def bi4(en: str, ta: str, hi: Optional[str] = None, te: Optional[str] = None) -> str:
    h = hi if hi is not None else en
    t = te if te is not None else en
    return (
        f'<span class="t-en">{esc(en)}</span>'
        f'<span class="t-ta">{esc(ta)}</span>'
        f'<span class="t-hi">{esc(h)}</span>'
        f'<span class="t-te">{esc(t)}</span>'
    )


def render_book_landing_html(
    book_data: Dict[str, Any],
    spec: Dict[str, Any],
    head_header_tpl: str,
    footer_tail_tpl: str,
    site_root: Path,
    prev_book: Optional[Dict[str, str]] = None,
    next_book: Optional[Dict[str, str]] = None,
) -> str:
    key = str(book_data["key"])
    slug = book_data["slug"]
    short_en = spec["short_en"]
    lvl_num = int(spec["level"])
    lvl = LEVEL_META[lvl_num]

    # Patch <title> and <meta name="description">
    head_header = re.sub(
        r"<title>.*?</title>",
        f"<title>{esc(short_en)} ({esc(book_data['title_ta'])}) | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.</title>",
        head_header_tpl,
        count=1,
        flags=re.S,
    )
    head_header = re.sub(
        r'<meta name="description" content="[^"]*">',
        f'<meta name="description" content="{esc(book_data["title_en"])}">',
        head_header,
        count=1,
    )

    # Resolve cover visual (4-lang cover if present, else verified chapter artwork)
    cov_rel = f"assets/chapters/{book_data['cover_image']}"
    en_cov = site_root / "assets" / "covers" / "en" / f"book_{key}_en.jpg"
    if en_cov.exists():
        cover_html = (
            f'<span class="gkd-cover-dual">'
            f'<img class="t-en" src="../../assets/covers/en/book_{esc(key)}_en.jpg?v=12.0" alt="{esc(short_en)}" loading="lazy">'
            f'<img class="t-ta" src="../../assets/covers/ta/book_{esc(key)}_ta.jpg?v=12.0" alt="{esc(book_data["title_ta"])}" loading="lazy">'
            f'<img class="t-hi" src="../../assets/covers/hi/book_{esc(key)}_hi.jpg?v=12.0" alt="{esc(book_data["title_hi"])}" loading="lazy">'
            f'<img class="t-te" src="../../assets/covers/te/book_{esc(key)}_te.jpg?v=12.0" alt="{esc(book_data["title_te"])}" loading="lazy">'
            f'</span>'
        )
    else:
        cover_html = (
            f'<div class="vwa-monograph-plate" style="position:relative;overflow:hidden;border-radius:12px;background:#1E1B4B;">'
            f'<img src="../../{esc(cov_rel)}" alt="{esc(short_en)}" loading="lazy" style="width:100%;height:auto;display:block;opacity:0.92;">'
            f'<div style="padding:12px 14px;background:linear-gradient(135deg,#1E1B4B 0%,#312E81 100%);color:#FFF;">'
            f'<div style="font-size:0.7rem;letter-spacing:0.08em;text-transform:uppercase;color:#FCD34D;font-weight:700;">{esc(spec["series_name_en"])} · Book {esc(key)}</div>'
            f'<div style="font-size:0.92rem;font-weight:700;margin-top:4px;">{bi4(short_en, book_data["title_ta"], book_data["title_hi"], book_data["title_te"])}</div>'
            f'</div></div>'
        )

    # Non-Vedic Comparative Provenance Notice Banner (Series 5 ONLY)
    provenance_html = ""
    if book_data.get("provenanceNotice"):
        provenance_html = f'''
        <div class="vwa-card" style="padding:16px 20px;margin-bottom:18px;background:#FEF2F2;border:2px solid #DC2626;border-radius:12px;">
          <div style="font-size:0.78rem;font-weight:800;letter-spacing:0.06em;text-transform:uppercase;color:#B91C1C;margin-bottom:4px;">
            ⚠ {bi4("NON-VEDIC COMPARATIVE ARCHIVE", "வேதமல்லாத ஒப்பீட்டுப் பிரிவு", "गैर-वैदिक तुलनात्मक अभिलेख", "వైదికేతర తులనాత్మక విభాగం")}
          </div>
          <p style="margin:0;font-size:0.9rem;color:#7F1D1D;line-height:1.55;">{esc(book_data["provenanceNotice"])}</p>
        </div>'''

    # Scroll Atlas Mount (renders interactive 4-language SVG via scroll-atlas-viewer.js!)
    atlas_drawio_rel = f"assets/diagrams/scroll_atlas/book_{key}_{slug}.drawio"
    atlas_jpg_rel = f"assets/diagrams/scroll_atlas/book_{key}_{slug}.jpg"
    atlas_pdf_rel = f"assets/diagrams/scroll_atlas/book_{key}_{slug}.pdf"
    atlas_img_src = f"../../{atlas_jpg_rel}?v=2026.2" if (site_root / atlas_jpg_rel).exists() else f"../../{cov_rel}"
    pdf_atlas_btn = (
        f'<a class="vwa-btn vwa-btn-primary vwa-btn-sm" href="../../{esc(atlas_pdf_rel)}" target="_blank" rel="noopener">{bi4("Atlas PDF", "வரைபட PDF", "मानचित्र PDF", "అట్లాస్ PDF")}</a>'
        if (site_root / atlas_pdf_rel).exists()
        else ""
    )
    atlas_html = f'''
    <div id="visual-scroll-atlas" style="margin:22px 0 26px;">
      <figure class="vwa-card" style="padding:18px 20px;margin:0 0 18px;background:#ffffff;border:1px solid #cbd5e1;break-inside:avoid;">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:12px;">
          <div>
            <div class="vwa-eyebrow" style="margin-bottom:3px;color:#1e40af;">{bi4("Illuminated Visual Scroll Atlas · Book Map", "காட்சி ஓலைச்சுவடி வரைபடம் · நூல் அமைப்பு", "सचित्र ताड़पत्र मानचित्र · ग्रंथ रूपरेखा", "సచిత్ర తాళపత్ర చిత్రపటం · గ్రంథ నక్షా")}</div>
            <figcaption style="font-size:1.02rem;font-weight:800;color:#0f172a;margin:0;">{bi4(book_data["title_en"], book_data["title_ta"], book_data["title_hi"], book_data["title_te"])}</figcaption>
          </div>
          <div style="display:flex;gap:8px;flex-wrap:wrap;">
            <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" data-open-atlas-modal="book_{esc(key)}">{bi4("Zoom & Explore (70%)", "பெரிதாக்கிப் பார் (70%)", "ज़ूम करके देखें (70%)", "జూమ్ చేసి చూడండి (70%)")}</button>
            {pdf_atlas_btn}
            <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="../../{esc(atlas_drawio_rel)}" download>{bi4("Editable .drawio", ".drawio கோப்பு", "संपादन योग्य .drawio", "సవరించదగిన .drawio")}</a>
          </div>
        </div>
        <div class="gkd-scroll-atlas-mount" data-atlas-spec="book_{esc(key)}">
          <img src="{esc(atlas_img_src)}" alt="{esc(short_en)}" loading="lazy" style="width:100%;height:auto;display:block;border-radius:8px;">
        </div>
      </figure>
    </div>'''

    # Syllabus Accordions (7 Chapters × 7 Lessons = 49 Lessons + Chapter Infographics!)
    syllabus_blocks: List[str] = []
    for ci, ch in enumerate(book_data["chapters"]):
        cnum = ci + 1
        les_items: List[str] = []
        for li, les in enumerate(ch["lessons"]):
            les_items.append(
                f'<li><a class="vwa-lesson-link" href="../../reader/?book={esc(key)}&amp;ch={cnum}&amp;lesson={li+1}">'
                f'<span style="display:flex;align-items:baseline;gap:10px;"><span class="vwa-lesson-code">{esc(les["code"])}</span>'
                f'<span><strong>{bi4(les["title_en"], les["title_ta"])}</strong> · '
                f'<span style="color:var(--ink-muted);font-size:0.82rem;">{esc(les["source"][:90])}</span></span></span>'
                f'<span style="font-size:0.78rem;color:var(--crimson);font-weight:600;white-space:nowrap;">'
                f'{bi4("Read →", "படி →", "पढ़ें →", "చదవండి →")}</span></a></li>'
            )
        syllabus_blocks.append(f'''<details class="vwa-ch-acc" {"open" if ci == 0 else ""}>
          <summary>
            <div>
              <span class="vwa-ch-num">{bi4(f"Chapter {cnum} · {len(ch['lessons'])} Lessons", f"இயல் {cnum} · {len(ch['lessons'])} பாடங்கள்", f"अध्याय {cnum} · {len(ch['lessons'])} पाठ", f"అధ్యాయం {cnum} · {len(ch['lessons'])} పాఠాలు")}</span>
              <div class="vwa-ch-title">{bi4(ch["title_en"], ch["title_ta"], ch.get("title_hi", ch["title_en"]), ch.get("title_te", ch["title_en"]))}</div>
            </div>
            <span style="font-size:0.8rem;color:var(--ink-muted);">▾</span>
          </summary>
          <div class="vwa-ch-body">
            <p class="vwa-ch-intro">{esc(ch["intro"])}</p>
            <div class="gkd-ch-infographic-mount" data-book-key="{esc(key)}" data-ch-index="{ci}"></div>
            <ul class="vwa-lesson-list">{''.join(les_items)}</ul>
            <div style="margin-top:14px;display:flex;gap:10px;flex-wrap:wrap;">
              <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="../../reader/?book={esc(key)}&amp;ch={cnum}">{bi4(f"Read Full Chapter {cnum}", f"இயல் {cnum} முழுதும் படி", f"पूरा अध्याय {cnum} पढ़ें", f"పూర్తి అధ్యాయం {cnum} చదవండి")}</a>
              <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="../../my-learning/?quiz={esc(key)}&amp;ch={cnum}">{bi4(f"Chapter {cnum} Quiz", f"இயல் {cnum} தேர்வு", f"अध्याय {cnum} प्रश्नोत्तरी", f"అధ్యాయం {cnum} క్విజ్")}</a>
            </div>
          </div>
        </details>''')

    prev_html = (
        f'<a class="vwa-btn vwa-btn-outline" href="../../books/{esc(prev_book["slug"])}/">← {bi4(prev_book["short_en"], prev_book["title_ta"])}</a>'
        if prev_book
        else f'<a class="vwa-btn vwa-btn-outline" href="../../books/">← {bi4("Sacred Library", "புனித நூலகம்", "पावन पुस्तकालय", "పవిత్ర గ్రంథాలయం")}</a>'
    )
    next_html = (
        f'<a class="vwa-btn vwa-btn-primary" href="../../books/{esc(next_book["slug"])}/">{bi4(next_book["short_en"], next_book["title_ta"])} →</a>'
        if next_book
        else f'<a class="vwa-btn vwa-btn-primary" href="../../books/">{bi4("All Library Books →", "அனைத்து நூல்களும் →", "सभी पुस्तकें →", "అన్ని పుస్తకాలు →")}</a>'
    )

    body = f'''
        <section class="vwa-section-sm">
          <div class="vwa-container">
            <nav class="vwa-breadcrumb"><a href="../../">{bi4("Home", "முகப்பு", "मुखपृष्ठ", "హోమ్")}</a> <span>/</span> <a href="../../books/">{bi4("Books", "நூல்கள்", "पुस्तकें", "పుస్తకాలు")}</a> <span>/</span> <span>{bi4(short_en, book_data["title_ta"], book_data["title_hi"], book_data["title_te"])}</span></nav>
            <div class="vwa-book-detail-grid">
              <aside class="vwa-book-sticky">
                <div class="vwa-book-hero-cover">{cover_html}</div>
                <div class="vwa-action-card">
                  <a class="vwa-btn vwa-btn-crimson" href="../../reader/?book={esc(key)}&amp;ch=1">{bi4("Start Reading Chapter 1", "இயல் 1 படிக்கத் தொடங்கு", "अध्याय 1 पढ़ना प्रारंभ करें", "అధ్యాయం 1 చదవడం ప్రారంభించండి")}</a>
                  <a class="vwa-btn vwa-btn-outline" href="../../reader/?book={esc(key)}&amp;ch=1&amp;view=book">{bi4("Flipbook Reader", "புத்தக வாசிப்பு (Flipbook)", "फ्लिपबुक रीडर", "ఫ్లిప్‌బుక్ రీడర్")}</a>
                  <a class="vwa-btn vwa-btn-outline" href="../../reader/?book={esc(key)}&amp;ch=1&amp;view=doc">{bi4("Document Reader", "ஆவண வாசிப்பு", "दस्तावेज़ रीडर", "డాక్యుమెంట్ రీడర్")}</a>
                  <button type="button" id="vwaBookPlanBtn" class="vwa-btn vwa-btn-outline" data-plan-book="{esc(key)}" data-plan-level="{lvl_num}">{bi4("Add to Study Plan", "பாடத்திட்டத்தில் சேர்", "अध्ययन योजना में जोड़ें", "అధ్యయన ప్రణాళికలో చేర్చండి")}</button>
                  <a class="vwa-btn vwa-btn-outline" href="../../my-learning/?quiz={esc(key)}&amp;ch=1">{bi4("Take Chapter Quiz", "இயல் தேர்வு எழுதுக", "अध्याय प्रश्नोत्तरी लें", "అధ్యాయ క్విజ్ తీసుకోండి")}</a>
                  <div class="vwa-meta-list">
                    <div class="vwa-meta-row"><span>{bi4("Series", "தொடர்", "शृंखला", "శ్రేణి")}</span><strong>{bi4(spec["series_name_en"], spec["series_name_ta"], spec["series_name_hi"], spec["series_name_te"])}</strong></div>
                    <div class="vwa-meta-row"><span>{bi4("Guiding Guru", "வழிகாட்டும் குரு", "मार्गदर्शक गुरु", "మార్గదర్శక గురువు")}</span><strong><a href="../../gurus/" style="color:var(--crimson);text-decoration:none;">{bi4(book_data["guruNameEn"], book_data["guruNameTa"])}</a></strong></div>
                    <div class="vwa-meta-row"><span>{bi4("Access", "அணுகல்", "पहुँच", "అందుబాటు")}</span><strong style="color:var(--emerald);">{bi4("Open Access", "அனைவருக்கும் திறந்த கல்வி", "मुक्त पहुँच", "ఉచిత ప్రవేశం")}</strong></div>
                    <div class="vwa-meta-row"><span>{bi4("Chapters", "இயல்கள்", "अध्याय", "అధ్యాయాలు")}</span><strong>7</strong></div>
                    <div class="vwa-meta-row"><span>{bi4("Lessons", "பாடங்கள்", "पाठ", "పాఠాలు")}</span><strong>49</strong></div>
                    <div class="vwa-meta-row"><span>{bi4("Source PDFs", "மூல ஆவணங்கள்", "स्रोत ग्रंथ", "మూల గ్రంథాలు")}</span><strong>{book_data["sourceNotebookCount"]}</strong></div>
                    <div class="vwa-meta-row"><span>{bi4("Level", "நிலை", "स्तर", "స్థాయి")}</span><strong><a href="../../levels/{lvl['slug']}/" style="color:var(--crimson);text-decoration:none;">{bi4(f"Level {lvl_num} ({lvl['color_name']})", f"நிலை {lvl_num}")}</a></strong></div>
                  </div>
                </div>
              </aside>
              <div>
                <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;margin-bottom:14px;">
                  <a class="vwa-crest-pill" href="../../levels/{lvl['slug']}/" style="background:{lvl['tint']};border-color:{lvl['border']};margin:0;">
                    <span class="vwa-dot" style="background:{lvl['ribbon']};border:1px solid {lvl['dot_border']};"></span>
                    {bi4(f"Level {lvl_num}: {lvl['rank_en']} · {lvl['color_name']}", f"நிலை {lvl_num}: {lvl['rank_ta'].split('(')[0].strip()}")}
                  </a>
                  <span class="vwa-crest-pill" style="background:#FFFBEB;border-color:#FDE68A;color:#92400E;margin:0;">
                    ✦ {bi4(f"{spec['series_name_en']} · Vol. {spec['series_num']}", f"{spec['series_name_ta']} · தொகுதி {spec['series_num']}")}
                  </span>
                </div>
                {provenance_html}
                <h1 class="vwa-h1" style="margin-bottom:8px;">{bi4(short_en, book_data["title_ta"], book_data["title_hi"], book_data["title_te"])}</h1>
                <p style="font-size:1.08rem;color:var(--ink-2);margin:0 0 20px;">{bi4(book_data["subtitle_en"], book_data["subtitle_ta"], book_data["title_hi"], book_data["title_te"])}</p>

                <div class="vwa-card" style="padding:20px 22px;margin-bottom:18px;background:var(--bg-soft);">
                  <div class="vwa-eyebrow" style="margin-bottom:6px;">{bi4("Overview, Readiness & Guiding Chair", "பாட நோக்கம் & வழிகாட்டும் ஆசாரியர்", "अवलोकन एवं मार्गदर्शक आचार्य", "సమీక్ష & మార్గదర్శక ఆచార్యులు")}</div>
                  <p style="margin:0 0 8px;font-size:0.92rem;color:var(--ink-2);">{esc(lvl["overview"])} {esc(book_data["subtitle_en"])}</p>
                  <p style="margin:0;font-size:0.86rem;color:#0F766E;font-weight:600;">☸ {bi4(f"Assigned Chair: {book_data['guruNameEn']} ({book_data['guruNameTa']}) · Compiled from {book_data['sourceNotebookCount']} verified source notebooks.", f"வழிகாட்டும் குரு: {book_data['guruNameTa']} ({book_data['guruNameEn']}) · {book_data['sourceNotebookCount']} மூல ஆவணங்களிலிருந்து தொகுக்கப்பட்டது.")}</p>
                </div>
                <p style="font-size:0.86rem;color:var(--ink-muted);margin:0 0 22px;border-left:2px solid var(--ink);padding-left:12px;"><strong style="color:var(--ink);">{bi4("Sources:", "மூல நூல்கள்:", "स्रोत:", "మూలాలు:")}</strong> {esc(book_data["sources_line"])}</p>
                {atlas_html}
                <div style="display:flex;justify-content:space-between;align-items:flex-end;flex-wrap:wrap;gap:12px;margin-top:24px;">
                  <div><div class="vwa-eyebrow" style="margin-bottom:4px;">{bi4("Syllabus", "பாடத்திட்டம்", "पाठ्यक्रम", "పాఠ్యప్రణాళిక")}</div><h2 class="vwa-h2" style="margin:0;">{bi4("Table of Contents (7 Chapters · 49 Lessons)", "பொருளடக்கம் (7 இயல்கள் · 49 பாடங்கள்)", "विषय-सूची (7 अध्याय · 49 पाठ)", "విషయ సూచిక (7 అధ్యాయాలు · 49 పాఠాలు)")}</h2></div>
                  <div style="display:flex;gap:10px;align-items:center;">
                    <button type="button" id="vwaToggleSyllabusBtn" class="vwa-btn vwa-btn-outline vwa-btn-sm">{bi4("Expand All Chapters", "அனைத்தையும் விரி", "सभी अध्याय खोलें", "అన్ని అధ్యాయాలను విస్తరించండి")}</button>
                    <a class="vwa-section-link" href="../../study-plan/?level={lvl_num}&amp;addBook={esc(key)}">{bi4("Study Plan →", "பாடத்திட்டம் →", "अध्ययन योजना →", "అధ్యయన ప్రణాళిక →")}</a>
                  </div>
                </div>
                <div class="vwa-syllabus">{''.join(syllabus_blocks)}</div>
                <div class="vwa-pager-bar">{prev_html}<a class="vwa-section-link" href="../../levels/{lvl['slug']}/">{bi4(f"Back to Level {lvl_num}", f"நிலை {lvl_num} திரும்பு")}</a>{next_html}</div>
              </div>
            </div>
          </div>
        </section>
    '''
    return head_header + body + footer_tail_tpl


# =============================================================================
# Catalog, Library Index, Scroll Atlas & Infographics Idempotent Updaters
# =============================================================================
def allocate_book_keys(
    existing_catalog: Dict[str, Any],
    selected_specs: List[Dict[str, Any]],
) -> Dict[str, str]:
    """
    Allocate sequential numeric book keys starting strictly after the highest
    existing non-compiler book key (e.g., 79 -> 80, 81, ...), while remaining
    100% idempotent by `slug` across re-runs!
    """
    books = existing_catalog.get("books", [])
    existing_by_slug: Dict[str, str] = {}
    max_base_num = 0
    for b in books:
        k_str = str(b.get("key", ""))
        sl = str(b.get("slug", ""))
        if b.get("generated_by") == COMPILER_TAG:
            existing_by_slug[sl] = k_str
        elif k_str.isdigit():
            max_base_num = max(max_base_num, int(k_str))

    used_keys: Set[str] = {str(b.get("key", "")) for b in books if b.get("generated_by") != COMPILER_TAG}
    next_num = max_base_num + 1
    alloc: Dict[str, str] = {}
    for sp in selected_specs:
        sl = sp["slug"]
        if sl in existing_by_slug and existing_by_slug[sl] not in used_keys:
            k = existing_by_slug[sl]
        else:
            while str(next_num) in used_keys:
                next_num += 1
            k = str(next_num)
            next_num += 1
        used_keys.add(k)
        alloc[sp["spec_id"]] = k
    return alloc


def build_catalog_entry(book_data: Dict[str, Any], spec: Dict[str, Any], site_root: Path) -> Dict[str, Any]:
    key = str(book_data["key"])
    now_rev = datetime.now(timezone.utc).strftime("%Y.%m.%d.01")
    en_cov = site_root / "assets" / "covers" / "en" / f"book_{key}_en.jpg"
    cov_path = f"assets/covers/en/book_{key}_en.jpg" if en_cov.exists() else f"assets/chapters/{book_data['cover_image']}"
    return {
        "key": key,
        "portal": spec["portal"],
        "tier": spec["tier"],
        "tier_ta": spec["tier_ta"],
        "series": spec["series_name_en"],
        "series_id": spec["series_id"],
        "series_num": spec["series_num"],
        "is_vedic": spec["is_vedic"],
        "is_comparative_esoteric": spec["is_comparative_esoteric"],
        "guru_id": spec["guru_id"],
        "title_ta": book_data["title_ta"],
        "title_en": book_data["title_en"],
        "chapters": 7,
        "lessons": 49,
        "has_json": True,
        "cover_thumb": book_data["cover_image"],
        "pages_color": 0,
        "pdf_color": "",
        "pdf_bw": "",
        "sources_line": book_data["sources_line"],
        "chapters_count": 7,
        "lessons_count": 49,
        "web_json": f"books/book{key}.json",
        "color_pdf_id": "",
        "color_pdf_url": "",
        "bw_pdf_id": "",
        "bw_pdf_url": "",
        "revision": now_rev,
        "slug": book_data["slug"],
        "primary_level": int(spec["level"]),
        "cover": cov_path,
        "short_en": spec["short_en"],
        "short_hi": book_data["title_hi"],
        "short_te": book_data["title_te"],
        "title_hi": book_data["title_hi"],
        "title_te": book_data["title_te"],
        "generated_by": COMPILER_TAG,
    }


def build_library_index_entry(book_data: Dict[str, Any], spec: Dict[str, Any], site_root: Path) -> Dict[str, Any]:
    key = str(book_data["key"])
    lvl_num = int(spec["level"])
    lvl = LEVEL_META[lvl_num]
    fallback_cov = f"assets/chapters/{book_data['cover_image']}"

    def cov_for(lang: str) -> str:
        p = site_root / "assets" / "covers" / lang / f"book_{key}_{lang}.jpg"
        return f"assets/covers/{lang}/book_{key}_{lang}.jpg?v=12.0" if p.exists() else fallback_cov

    return {
        "key": key,
        "slug": book_data["slug"],
        "series": spec["series_name_en"],
        "series_id": spec["series_id"],
        "series_num": spec["series_num"],
        "is_vedic": spec["is_vedic"],
        "title_en": spec["short_en"],
        "desc_en": book_data["subtitle_en"],
        "title_ta": book_data["title_ta"],
        "title_hi": book_data["title_hi"],
        "title_te": book_data["title_te"],
        "tier": spec["tier"],
        "cert": lvl["cert"],
        "level": lvl_num,
        "rank_en": lvl["rank_en"],
        "rank_ta": lvl["rank_ta"],
        "ribbon": lvl["ribbon"],
        "chapters": 7,
        "cov": {
            "en": cov_for("en"),
            "ta": cov_for("ta"),
            "hi": cov_for("hi"),
            "te": cov_for("te"),
        },
        "generated_by": COMPILER_TAG,
    }


def load_scroll_atlas_generator(site_root: Path):
    eng_path = site_root / "scripts" / "scroll_atlas_engine.py"
    if not eng_path.exists():
        return None
    try:
        sp = importlib.util.spec_from_file_location("scroll_atlas_engine", str(eng_path))
        if sp and sp.loader:
            mod = importlib.util.module_from_spec(sp)
            sp.loader.exec_module(mod)
            return getattr(mod, "generate_scroll_atlas", None)
    except Exception as exc:
        print(f"[WARN] Could not import scroll_atlas_engine.py: {exc}", flush=True)
    return None


def run_validator(site_root: Path, book_paths: List[Path]) -> Tuple[bool, str]:
    validator = site_root / "scripts" / "validate_vwi_book.py"
    cmd = [sys.executable, str(validator)] + [str(p) for p in book_paths]
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    out = (res.stdout or "") + (res.stderr or "")
    return (res.returncode == 0), out.strip()


# =============================================================================
# Main Orchestrator
# =============================================================================
def main() -> int:
    parser = argparse.ArgumentParser(
        description="Compile Drive + OneDrive NotebookLM JSONs into 82-Book-Standard Multi-Series Books."
    )
    parser.add_argument(
        "--notebooks-dir",
        type=Path,
        default=DEFAULT_NOTEBOOKS_DIR,
        help="Directory containing compiled notebook_<sha12>.json folders (default: /tmp/gkd_notebooks_wave5).",
    )
    parser.add_argument(
        "--site-root",
        type=Path,
        default=DEFAULT_SITE_ROOT,
        help="Path to GuruKulaDesam-University repository root.",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Analyze, classify, and report the complete Multi-Series catalog without writing any repo files.",
    )
    parser.add_argument(
        "--vedic-only",
        action="store_true",
        help="Generate ONLY Series 1 (Vedic Wisdom Series 1..12) and skip specialized/comparative series 2..5.",
    )
    parser.add_argument(
        "--include-comparative-esoteric",
        action="store_true",
        help="Also generate Series 5 (NON-VEDIC Comparative Metaphysics: Ashayana Deane/MCEO/Kathara & Edgar Cayce) with explicit provenance banner.",
    )
    parser.add_argument(
        "--test-sample-dir",
        type=Path,
        default=None,
        help="Non-destructive sandbox test: write 1 sample book + infographic + atlas + HTML into this temp dir and run validate_vwi_book.py on it.",
    )
    parser.add_argument(
        "--test-spec-id",
        type=str,
        default="vws_01",
        help="Which book spec_id to build during --test-sample-dir (default: vws_01).",
    )
    args = parser.parse_args()

    assert_no_hdd_path(str(args.notebooks_dir), "notebooks-dir")
    assert_no_hdd_path(str(args.site_root), "site-root")
    if args.test_sample_dir:
        assert_no_hdd_path(str(args.test_sample_dir), "test-sample-dir")

    site_root: Path = args.site_root.resolve()
    chapter_img_dir = site_root / "assets" / "chapters"
    valid_images = {p.name for p in chapter_img_dir.glob("*.jpg")} | {p.name for p in chapter_img_dir.glob("*.png")}
    if not valid_images:
        raise RuntimeError(f"No valid chapter images found in {chapter_img_dir}")

    # Load existing catalog & 18-Guru registry
    catalog_path = site_root / "data" / "catalog.json"
    existing_catalog = json.loads(catalog_path.read_text(encoding="utf-8"))
    registry_path = site_root / "data" / "gurus" / "registry.json"
    gurus_map: Dict[str, Dict[str, Any]] = {}
    if registry_path.exists():
        reg = json.loads(registry_path.read_text(encoding="utf-8"))
        for g in reg.get("gurus", []):
            gurus_map[str(g.get("id"))] = g

    # Load & classify all compiled notebooks
    all_notebooks = load_all_notebooks(args.notebooks_dir)
    grouped: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    excluded_reasons: Counter = Counter()
    excluded_samples: List[Tuple[str, str]] = []

    for nb in all_notebooks:
        spec_id, reason = classify_notebook_to_spec_id(nb)
        if spec_id is None:
            excluded_reasons[reason.split(":")[0]] += 1
            if len(excluded_samples) < 20:
                excluded_samples.append((str(nb.get("sourceFileName") or nb.get("title")), reason))
        else:
            grouped[spec_id].append(nb)

    # Filter specs based on active notebooks & CLI flags
    active_specs: List[Dict[str, Any]] = []
    held_back_esoteric: List[Tuple[Dict[str, Any], int]] = []
    skipped_non_vedic: List[Tuple[Dict[str, Any], int]] = []

    for sp in SERIES_BOOK_SPECS:
        cnt = len(grouped.get(sp["spec_id"], []))
        if cnt == 0:
            continue
        if sp["is_comparative_esoteric"]:
            if args.vedic_only or not args.include_comparative_esoteric:
                held_back_esoteric.append((sp, cnt))
                continue
        elif not sp["is_vedic"] and args.vedic_only:
            skipped_non_vedic.append((sp, cnt))
            continue
        active_specs.append(sp)

    key_alloc = allocate_book_keys(existing_catalog, active_specs)

    # Print transparent Multi-Series Catalog Report
    print("=" * 84)
    print("GURU KULA DESAM — 82-BOOK QUALITY & MULTI-SERIES COMPILER")
    print("=" * 84)
    print(f"Notebooks dir     : {args.notebooks_dir} ({len(all_notebooks)} total JSONs)")
    print(f"Existing catalog  : {len(existing_catalog.get('books', []))} books (A..C + 1..79 preserved untouched)")
    print(f"Mode              : {'DRY-RUN' if args.dry_run else ('SANDBOX-TEST' if args.test_sample_dir else 'LIVE WRITE')}")
    print(f"Series filter     : {'VEDIC-ONLY' if args.vedic_only else ('ALL + NON-VEDIC SERIES 5' if args.include_comparative_esoteric else 'SERIES 1-4 (Series 5 held back — pass --include-comparative-esoteric to enable)')}")
    print("-" * 84)

    by_series: Dict[str, List[Tuple[str, Dict[str, Any], int]]] = defaultdict(list)
    for sp in active_specs:
        by_series[sp["series_name_en"]].append((key_alloc[sp["spec_id"]], sp, len(grouped[sp["spec_id"]])))

    for s_name, rows in by_series.items():
        tag = "CANONICAL VEDIC" if rows[0][1]["is_vedic"] else ("NON-VEDIC COMPARATIVE" if rows[0][1]["is_comparative_esoteric"] else "SPECIALIZED SERIES")
        print(f"\n[{tag}] {s_name} ({len(rows)} volume(s)):")
        for k, sp, cnt in rows:
            print(f"  Book {k:>2s} | {sp['slug']:34s} | {cnt:4d} PDFs | L{sp['level']} | {sp['guru_id']:17s} | {sp['short_en']}")

    if held_back_esoteric:
        print("\n[!] FLAGGED NON-VEDIC WESTERN ESOTERIC — HELD BACK (NOT IN VEDIC WISDOM SERIES):")
        for sp, cnt in held_back_esoteric:
            print(f"  HOLD    | {sp['slug']:34s} | {cnt:4d} PDFs | {sp['short_en']}")
        print("  -> Pass --include-comparative-esoteric to compile these strictly under Series 5 with NON-VEDIC banner.")

    if skipped_non_vedic:
        print("\n[i] SPECIALIZED NON-VEDIC SERIES SKIPPED DUE TO --vedic-only:")
        for sp, cnt in skipped_non_vedic:
            print(f"  SKIP    | {sp['slug']:34s} | {cnt:4d} PDFs | {sp['short_en']}")

    if excluded_reasons:
        print(f"\n[HYGIENE] Filtered out {sum(excluded_reasons.values())} non-book / already-live / junk PDFs: {dict(excluded_reasons)}")
        for fn, rs in excluded_samples[:8]:
            print(f"    - {fn[:60]:60s} ({rs})")

    # Sandbox Single-Book Verification Mode (--test-sample-dir)
    if args.test_sample_dir:
        out_dir = args.test_sample_dir.resolve()
        out_dir.mkdir(parents=True, exist_ok=True)
        target_sp = next((s for s in active_specs if s["spec_id"] == args.test_spec_id), active_specs[0])
        k = key_alloc[target_sp["spec_id"]]
        nbs = grouped[target_sp["spec_id"]]
        print(f"\n[SANDBOX TEST] Compiling Book {k} ({target_sp['slug']}) from {len(nbs)} notebooks -> {out_dir}")
        b_json = build_book_json(k, target_sp, nbs, valid_images, gurus_map)
        ig_json = build_chapter_infographic_json(b_json, 0)
        atlas_en, atlas_i18n = build_scroll_atlas_specs(b_json, site_root)
        head_tpl, foot_tpl = extract_site_chrome(site_root)
        page_html = render_book_landing_html(b_json, target_sp, head_tpl, foot_tpl, site_root)

        book_p = out_dir / f"book{k}.json"
        ig_p = out_dir / f"chapter_infographics_book_{k}.json"
        atlas_en_p = out_dir / f"diagram_book_{k}.json"
        atlas_i18n_p = out_dir / f"diagram_i18n_book_{k}.json"
        html_p = out_dir / f"{target_sp['slug']}_index.html"
        drawio_p = out_dir / f"book_{k}_{target_sp['slug']}.drawio"

        book_p.write_text(json.dumps(b_json, ensure_ascii=False, indent=2), encoding="utf-8")
        ig_p.write_text(json.dumps(ig_json, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        atlas_en_p.write_text(json.dumps(atlas_en, ensure_ascii=False, indent=2), encoding="utf-8")
        atlas_i18n_p.write_text(json.dumps(atlas_i18n, ensure_ascii=False, indent=2), encoding="utf-8")
        html_p.write_text(page_html, encoding="utf-8")

        gen_atlas = load_scroll_atlas_generator(site_root)
        if gen_atlas:
            gen_atlas(atlas_en, drawio_p)

        ok, val_out = run_validator(site_root, [book_p])
        print(f"[VALIDATOR] {val_out}")
        print(f"[SANDBOX ARTIFACTS] book={book_p.stat().st_size//1024}KB | ig={ig_p.stat().st_size//1024}KB | atlas_i18n={atlas_i18n_p.stat().st_size//1024}KB | drawio={drawio_p.stat().st_size//1024 if drawio_p.exists() else 0}KB | html={html_p.stat().st_size//1024}KB")
        return 0 if ok else 1

    if args.dry_run:
        print("\n[DRY-RUN COMPLETE] Zero files modified. Re-run without --dry-run to write all books, infographics, atlases, HTML pages, and catalogs.")
        return 0

    # =========================================================================
    # LIVE WRITE MODE — Full Idempotent 82-Book-Standard Production Build
    # =========================================================================
    head_tpl, foot_tpl = extract_site_chrome(site_root)
    gen_atlas = load_scroll_atlas_generator(site_root)

    written_book_paths: List[Path] = []
    compiled_records: List[Tuple[str, Dict[str, Any], Dict[str, Any]]] = []

    for idx, sp in enumerate(active_specs):
        k = key_alloc[sp["spec_id"]]
        nbs = grouped[sp["spec_id"]]
        b_json = build_book_json(k, sp, nbs, valid_images, gurus_map)
        compiled_records.append((k, sp, b_json))

        # 1. Book JSON (`data/books/book<key>.json`)
        b_path = site_root / "data" / "books" / f"book{k}.json"
        b_path.write_text(json.dumps(b_json, ensure_ascii=False, indent=2), encoding="utf-8")
        written_book_paths.append(b_path)

        # 2. Chapter Infographics (`data/chapter_infographics/book_<key>.json`)
        ig_json = build_chapter_infographic_json(b_json, idx)
        ig_path = site_root / "data" / "chapter_infographics" / f"book_{k}.json"
        ig_path.parent.mkdir(parents=True, exist_ok=True)
        ig_path.write_text(json.dumps(ig_json, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

        # 3. Illuminated Scroll Atlas Specs + Editable `.drawio`
        atlas_en, atlas_i18n = build_scroll_atlas_specs(b_json, site_root)
        (site_root / "data" / "diagrams" / f"book_{k}.json").write_text(
            json.dumps(atlas_en, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        (site_root / "data" / "diagrams_i18n" / f"book_{k}.json").write_text(
            json.dumps(atlas_i18n, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        drawio_path = site_root / "assets" / "diagrams" / "scroll_atlas" / f"book_{k}_{sp['slug']}.drawio"
        if gen_atlas:
            try:
                gen_atlas(atlas_en, drawio_path)
            except Exception as exc:
                print(f"[WARN] Scroll atlas .drawio generation failed for Book {k}: {exc}", flush=True)

    # 4. Dedicated Landing Pages (`books/<slug>/index.html`) with Prev/Next links
    for idx, (k, sp, b_json) in enumerate(compiled_records):
        prev_rec = {"slug": compiled_records[idx - 1][1]["slug"], "short_en": compiled_records[idx - 1][1]["short_en"], "title_ta": compiled_records[idx - 1][2]["title_ta"]} if idx > 0 else None
        next_rec = {"slug": compiled_records[idx + 1][1]["slug"], "short_en": compiled_records[idx + 1][1]["short_en"], "title_ta": compiled_records[idx + 1][2]["title_ta"]} if idx + 1 < len(compiled_records) else None
        html_str = render_book_landing_html(b_json, sp, head_tpl, foot_tpl, site_root, prev_rec, next_rec)
        pg_path = site_root / "books" / sp["slug"] / "index.html"
        pg_path.parent.mkdir(parents=True, exist_ok=True)
        pg_path.write_text(html_str, encoding="utf-8")

    # 5. Idempotent Update: `data/catalog.json` (PRESERVES existing 82 books untouched!)
    base_books = [b for b in existing_catalog.get("books", []) if b.get("generated_by") != COMPILER_TAG]
    new_cat_entries = [build_catalog_entry(b_json, sp, site_root) for _, sp, b_json in compiled_records]
    merged_books = base_books + new_cat_entries
    existing_catalog["books"] = merged_books
    existing_catalog["total_books"] = len(merged_books)
    existing_catalog["total_chapters"] = sum(int(b.get("chapters_count") or b.get("chapters") or 0) for b in merged_books)
    existing_catalog["total_lessons"] = sum(int(b.get("lessons_count") or b.get("lessons") or 0) for b in merged_books)
    existing_catalog["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    catalog_path.write_text(json.dumps(existing_catalog, ensure_ascii=False, indent=2), encoding="utf-8")

    # 6. Idempotent Update: `data/library_index.json`
    lib_path = site_root / "data" / "library_index.json"
    lib_rows = json.loads(lib_path.read_text(encoding="utf-8")) if lib_path.exists() else []
    base_lib = [r for r in lib_rows if r.get("generated_by") != COMPILER_TAG]
    new_lib_entries = [build_library_index_entry(b_json, sp, site_root) for _, sp, b_json in compiled_records]
    lib_path.write_text(
        json.dumps(base_lib + new_lib_entries, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # 7. Idempotent Update: `data/chapter_infographics/index.json`
    ig_idx_path = site_root / "data" / "chapter_infographics" / "index.json"
    if ig_idx_path.exists():
        ig_idx = json.loads(ig_idx_path.read_text(encoding="utf-8"))
    else:
        ig_idx = {"version": "2026.1", "total_books": 0, "total_chapters": 0, "books": {}}
    for k, sp, b_json in compiled_records:
        ig_idx["books"][k] = {
            "slug": sp["slug"],
            "chapters": 7,
            "file": f"data/chapter_infographics/book_{k}.json",
        }
    ig_idx["total_books"] = len(ig_idx["books"])
    ig_idx["total_chapters"] = sum(int(v.get("chapters", 7)) for v in ig_idx["books"].values())
    ig_idx_path.write_text(json.dumps(ig_idx, ensure_ascii=False, indent=2), encoding="utf-8")

    # 8. Idempotent Update: `data/scroll_atlases.json`
    sa_path = site_root / "data" / "scroll_atlases.json"
    sa_data = json.loads(sa_path.read_text(encoding="utf-8")) if sa_path.exists() else {"version": "2026.1", "total_books": 0, "books": {}}
    for k, sp, b_json in compiled_records:
        slug = sp["slug"]
        jpg_rel = f"assets/diagrams/scroll_atlas/book_{k}_{slug}.jpg"
        pdf_rel = f"assets/diagrams/scroll_atlas/book_{k}_{slug}.pdf"
        drawio_rel = f"assets/diagrams/scroll_atlas/book_{k}_{slug}.drawio"
        sa_data["books"][k] = {
            "key": k,
            "slug": slug,
            "title_en": b_json["title_en"],
            "title_ta": b_json["title_ta"],
            "jpg": jpg_rel if (site_root / jpg_rel).exists() else f"assets/chapters/{b_json['cover_image']}",
            "pdf": pdf_rel if (site_root / pdf_rel).exists() else "",
            "drawio": drawio_rel if (site_root / drawio_rel).exists() else "",
            "bonus": [],
        }
    sa_data["total_books"] = len(sa_data["books"])
    sa_path.write_text(json.dumps(sa_data, ensure_ascii=False, indent=2), encoding="utf-8")

    # 9. Write Build Manifest (`data/vedic_wisdom_series_manifest.json`)
    manifest = {
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "compiler": COMPILER_TAG,
        "notebooks_dir": str(args.notebooks_dir),
        "total_notebooks_scanned": len(all_notebooks),
        "total_books_generated": len(compiled_records),
        "total_chapters_generated": len(compiled_records) * 7,
        "total_lessons_generated": len(compiled_records) * 49,
        "books": [
            {
                "key": k,
                "slug": sp["slug"],
                "series": sp["series_name_en"],
                "series_num": sp["series_num"],
                "is_vedic": sp["is_vedic"],
                "is_comparative_esoteric": sp["is_comparative_esoteric"],
                "provenance_notice": sp.get("provenance_notice", ""),
                "title_en": sp["short_en"],
                "title_ta": sp["title_ta"],
                "guru_id": sp["guru_id"],
                "level": sp["level"],
                "source_notebooks": b_json["sourceNotebookCount"],
            }
            for k, sp, b_json in compiled_records
        ],
        "held_back_non_vedic_comparative": [
            {"slug": sp["slug"], "title_en": sp["short_en"], "source_notebooks": cnt}
            for sp, cnt in held_back_esoteric
        ],
        "filtered_out_summary": dict(excluded_reasons),
    }
    (site_root / "data" / "vedic_wisdom_series_manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # 10. Automatic Strict Validation (`scripts/validate_vwi_book.py`)
    print("\n" + "=" * 84)
    print(f"RUNNING STRICT 82-BOOK VALIDATOR ON {len(written_book_paths)} GENERATED BOOKS...")
    print("=" * 84)
    ok, val_out = run_validator(site_root, written_book_paths)
    print(val_out)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
