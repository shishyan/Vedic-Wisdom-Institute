#!/usr/bin/env python3
"""
Guru Kula Desam (https://gurukuladesam.org)
Colab GPU/CPU Worker: Google Drive PDF -> NotebookLM-Style Structured Knowledge Notebook JSON

Runs INSIDE a Google Colab GPU/CPU VM (dispatched by dispatch_7acct_colab_shards.py).
ZERO local workstation heavy processing; ZERO HDD usage.

Features:
  - Streams PDFs in small batches (--batch-size 10) from rclone remote (gdrive:) into /tmp/pdf_work
    and deletes /tmp/pdf_work immediately after every batch so Colab disk never fills up.
  - Page-by-page extraction via PyMuPDF (fitz) with automatic pytesseract OCR fallback
    (tam+hin+tel+eng) whenever average extracted text is < 80 chars/page.
  - Produces NotebookLM-style structured Knowledge Notebook JSON per PDF (notebook_<sha12>.json)
    mapped to the canonical 18-Guru Council (11 Rishis Intelligent Mind + 7 Annai Saptha Mathar Emotional Mind).
  - Two synthesis modes:
      * --mode fast-extract : Ultra-fast deterministic NLP/section/formula/QA extraction (~0.5-2s/PDF)
      * --mode slm-synth    : Local open-weight SLM (vLLM / transformers Qwen2.5-3B-Instruct or Qwen3-4B)
                              synthesizing deep summaries, Socratic Q&As, misconceptions, and audio briefings.
  - Per-PDF atomic checkpoint/resume + periodic sync back to
    gdrive:GuruKulaDesam/AI_Gurus_Vault/notebooks/<domain>/ every --sync-every PDFs (default 25).
"""

from __future__ import annotations

import argparse
import gc
import hashlib
import json
import math
import os
import re
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

# =============================================================================
# Safety Guard: Zero HDD Policy (GEMINI.md §1.0)
# =============================================================================
FORBIDDEN_HDD_PREFIXES = ("/media/shishyan/Shishyan", "/dev/sda3")


def assert_no_hdd_path(path_str: str, label: str = "path") -> None:
    if not path_str:
        return
    norm = os.path.abspath(os.path.expanduser(path_str))
    for bad in FORBIDDEN_HDD_PREFIXES:
        if norm.startswith(bad) or bad in path_str:
            raise ValueError(f"FORBIDDEN HDD path detected for {label}: {path_str}")


# =============================================================================
# Canonical 18-Guru Council (aligned verbatim with data/gurus/registry.json)
# =============================================================================
GURU_COUNCIL: Dict[str, Dict[str, Any]] = {
    "rishi-vasishtar": {
        "id": "rishi-vasishtar",
        "nameEn": "Maharishi Vasishtar",
        "nameTa": "மகரிஷி வசிஷ்டர்",
        "mindType": "intelligent",
        "role": "Master Kulaguru & Cross-Board Orchestrator",
        "domain": "interdisciplinary",
        "keywords": [
            "vedanta", "yoga vasishtha", "gurukulam", "interdisciplinary", "curriculum",
            "syllabus", "education", "pedagogy", "general knowledge", "encyclopedia",
            "competitive", "upsc", "tnpsc", "aptitude", "reasoning", "research methodology",
        ],
    },
    "rishi-gauthamar": {
        "id": "rishi-gauthamar",
        "nameEn": "Maharishi Gauthamar",
        "nameTa": "மகரிஷி கௌதமர்",
        "mindType": "intelligent",
        "role": "Chair of Mathematics & Nyaya Logical Proof",
        "domain": "mathematics",
        "keywords": [
            "mathematics", "maths", "math", "algebra", "geometry", "trigonometry",
            "calculus", "arithmetic", "number theory", "nyaya", "logic", "proof",
            "theorem", "quadratic", "matrix", "matrices", "vector", "கணிதம்", "गणित",
        ],
    },
    "rishi-aththiri": {
        "id": "rishi-aththiri",
        "nameEn": "Maharishi Aththiri",
        "nameTa": "மகரிஷி அத்திரி",
        "mindType": "intelligent",
        "role": "Chair of Physics & Natural Law",
        "domain": "physics",
        "keywords": [
            "physics", "mechanics", "thermodynamics", "optics", "electromagnetism",
            "quantum", "relativity", "kinematics", "electricity", "magnetism",
            "semiconductor", "nuclear", "wave", "இயற்பியல்", "भौतिकी", "भौतिक विज्ञान",
        ],
    },
    "rishi-paraththuvasar": {
        "id": "rishi-paraththuvasar",
        "nameEn": "Maharishi Paraththuvasar",
        "nameTa": "மகரிஷி பரத்துவாசர்",
        "mindType": "intelligent",
        "role": "Chair of Integrated Science (Grades 6–10)",
        "domain": "science",
        "keywords": [
            "science", "general science", "integrated science", "laboratory", "experiment",
            "engineering", "technology", "mechanical", "civil", "electrical", "electronics",
            "அறிவியல்", "विज्ञान",
        ],
    },
    "rishi-kanadhar": {
        "id": "rishi-kanadhar",
        "nameEn": "Maharishi Kanadhar",
        "nameTa": "மகரிஷி கணாதர்",
        "mindType": "intelligent",
        "role": "Chair of Chemistry & Atomic Inquiry (Paramaanu Vichara)",
        "domain": "chemistry",
        "keywords": [
            "chemistry", "organic", "inorganic", "physical chemistry", "atom", "molecule",
            "periodic table", "stoichiometry", "chemical", "polymer", "electrochemistry",
            "acid", "base", "reaction", "வேதியியல்", "रसायन",
        ],
    },
    "rishi-visuvamiththirar": {
        "id": "rishi-visuvamiththirar",
        "nameEn": "Maharishi Visuvamiththirar",
        "nameTa": "மகரிஷி விசுவாமித்திரர்",
        "mindType": "intelligent",
        "role": "Chair of Computer Science, Informatics & AI",
        "domain": "computer-science",
        "keywords": [
            "computer", "programming", "python", "java", "javascript", "c++", "algorithm",
            "data structure", "machine learning", "deep learning", "artificial intelligence",
            "neural network", "database", "sql", "linux", "cloud", "cybersecurity",
            "informatics", "software", "coding", "llm", "transformer", "கணினி",
        ],
    },
    "rishi-kasyapar": {
        "id": "rishi-kasyapar",
        "nameEn": "Maharishi Kasyapar",
        "nameTa": "மகரிஷி காசியபர்",
        "mindType": "intelligent",
        "role": "Chair of Economics & Resource Equilibrium",
        "domain": "economics",
        "keywords": [
            "economics", "macroeconomics", "microeconomics", "gdp", "inflation",
            "monetary", "fiscal", "banking", "trade", "market", "finance", "investment",
            "economic", "பொருளியல்", "பொருளாதாரம்", "अर्थशास्त्र",
        ],
    },
    "rishi-jamadagni": {
        "id": "rishi-jamadagni",
        "nameEn": "Maharishi Jamadagni",
        "nameTa": "மகரிஷி ஜமதக்னி",
        "mindType": "intelligent",
        "role": "Chair of Accountancy & Financial Integrity",
        "domain": "accountancy",
        "keywords": [
            "accountancy", "accounting", "balance sheet", "ledger", "journal", "audit",
            "taxation", "gst", "bookkeeping", "cost accounting", "financial statement",
            "கணக்குப்பதிவியல்", "लेखाशास्त्र",
        ],
    },
    "rishi-kautilyar": {
        "id": "rishi-kautilyar",
        "nameEn": "Maharishi Kautilyar",
        "nameTa": "மகரிஷி கௌடில்யர்",
        "mindType": "intelligent",
        "role": "Chair of Commerce, Management & Business Studies",
        "domain": "commerce",
        "keywords": [
            "commerce", "business", "management", "arthashastra", "chanakya", "strategy",
            "leadership", "entrepreneurship", "marketing", "operations", "governance",
            "public administration", "law", "legal", "corporate", "வணிகவியல்",
        ],
    },
    "rishi-aryabhattar": {
        "id": "rishi-aryabhattar",
        "nameEn": "Maharishi Aryabhattar",
        "nameTa": "மகரிஷி ஆரியபட்டர்",
        "mindType": "intelligent",
        "role": "Chair of Applied Mathematics, Statistics, Astronomy & Data Science",
        "domain": "astronomy-data",
        "keywords": [
            "statistics", "probability", "data science", "analytics", "astronomy",
            "astrophysics", "panchangam", "jyotisha", "ephemeris", "cosmology",
            "applied math", "numerical methods", "வானியல்", "ஜோதிடம்", "ज्योतिष",
        ],
    },
    "rishi-agaththiyar": {
        "id": "rishi-agaththiyar",
        "nameEn": "Maharishi Agaththiyar",
        "nameTa": "மகரிஷி அகத்தியர்",
        "mindType": "intelligent",
        "role": "Chair of Classical Grammar, Tamil Ilakkanam & Linguistics Inquiry",
        "domain": "classical-grammar",
        "keywords": [
            "ilakkanam", "tolkappiyam", "nannul", "grammar", "linguistics", "sanskrit grammar",
            "panini", "ashtadhyayi", "etymology", "lexicon", "dictionary", "nigandu",
            "epigraphy", "inscription", "manuscript", "philology", "இலக்கணம்", "தொல்காப்பியம்",
            "அகராதி", "நிகண்டு", "சங்க இலக்கியம்", "sangam",
        ],
    },
    "matha-pirami": {
        "id": "matha-pirami",
        "nameEn": "Annai Pirami",
        "nameTa": "அன்னை பிராமி",
        "mindType": "emotional",
        "role": "Chair of Languages, Literature & Expressive Voice",
        "domain": "languages-literature",
        "keywords": [
            "literature", "poetry", "prose", "novel", "story", "stories", "english",
            "tamil", "hindi", "telugu", "kannada", "malayalam", "sanskrit", "kambaramayanam",
            "thirukkural", "kural", "silappathikaram", "essay", "composition", "reading",
            "இலக்கியம்", "கவிதை", "கதை", "திருக்குறள்", "தமிழ்", "साहित्य",
        ],
    },
    "matha-varahi": {
        "id": "matha-varahi",
        "nameEn": "Annai Varahi",
        "nameTa": "அன்னை வாராகி",
        "mindType": "emotional",
        "role": "Chair of Biology, Bio-Botany, Bio-Zoology & Living Ecology",
        "domain": "biology-health",
        "keywords": [
            "biology", "botany", "zoology", "ecology", "environment", "evs", "genetics",
            "anatomy", "physiology", "medicine", "ayurveda", "siddha", "herbal", "nutrition",
            "agriculture", "farming", "biodiversity", "health", "medical", "உயிரியல்",
            "தாவரவியல்", "விலங்கியல்", "ஆயுர்வேதம்", "சித்த மருத்துவம்", "जीव विज्ञान",
        ],
    },
    "matha-vaishnavi": {
        "id": "matha-vaishnavi",
        "nameEn": "Annai Vaishnavi",
        "nameTa": "அன்னை வைஷ்ணவி",
        "mindType": "emotional",
        "role": "Chair of Social Science (History, Civics, Geography & Society)",
        "domain": "social-science",
        "keywords": [
            "history", "civics", "geography", "political science", "social science",
            "sociology", "constitution", "india", "chola", "pandya", "pallava", "civilization",
            "archaeology", "temple history", "sthala puranam", "heritage site", "world history",
            "வரலாறு", "புவியியல்", "குடிமையியல்", "இதிகாசம்", "इतिहास", "भूगोल",
        ],
    },
    "matha-samundi": {
        "id": "matha-samundi",
        "nameEn": "Annai Samundi",
        "nameTa": "அன்னை சாமுண்டி",
        "mindType": "emotional",
        "role": "Chair of Psychology, Exam-Anxiety & Emotional Resilience Sanctuary",
        "domain": "psychology-counseling",
        "keywords": [
            "psychology", "counseling", "counselling", "mental health", "anxiety", "stress",
            "addiction", "recovery", "sobriety", "de-addiction", "anger", "grief", "trauma",
            "emotional", "resilience", "mindfulness", "therapy", "nimhans", "psychiatry",
            "உளவியல்", "மனநலம்",
        ],
    },
    "matha-kaumari": {
        "id": "matha-kaumari",
        "nameEn": "Annai Kaumari",
        "nameTa": "அன்னை கௌமாரி",
        "mindType": "emotional",
        "role": "Chair of Student Focus, Study Habits & NIOS Bridge Guidance",
        "domain": "student-habits",
        "keywords": [
            "study habit", "study skills", "focus", "concentration", "memory", "exam prep",
            "nios", "parenting", "youth", "brahmacharya", "dinacharya", "habit", "character",
            "discipline", "student", "motivation", "time management", "மாணவர்", "ஒழுக்கம்",
        ],
    },
    "matha-indhirani": {
        "id": "matha-indhirani",
        "nameEn": "Annai Indhirani",
        "nameTa": "அன்னை இந்திராணி",
        "mindType": "emotional",
        "role": "Chair of Fine Arts, Music, Heritage, Ethics & Communication",
        "domain": "arts-music-heritage",
        "keywords": [
            "music", "carnatic", "bharatanatyam", "dance", "yal", "pann", "raga", "tala",
            "silpa", "shilpa", "architecture", "vastu", "iconography", "sculpture", "painting",
            "fine arts", "theatre", "drama", "communication", "rhetoric", "temple art",
            "இசை", "நாட்டியம்", "சிற்பம்", "கலை", "ஆலயம்", "திருமுறை", "தேவாரம்", "திருப்புகழ்",
        ],
    },
    "matha-mahesuwari": {
        "id": "matha-mahesuwari",
        "nameEn": "Annai Mahesuwari",
        "nameTa": "அன்னை மகேசுவரி",
        "mindType": "emotional",
        "role": "Chair of Philosophy, Classical Reflection & Senior Mentorship",
        "domain": "philosophy-spirituality",
        "keywords": [
            "philosophy", "upanishad", "gita", "bhagavad gita", "brahma sutra", "advaita",
            "saiva siddhanta", "siddhanta", "vedic", "veda", "purana", "ramayana", "mahabharata",
            "shankaracharya", "sivananda", "vivekananda", "ramana", "vallalar", "thiruvarutpa",
            "tirumantiram", "agama", "bhakti", "yoga", "pranayama", "meditation", "dharma",
            "spirituality", "theology", "தத்துவம்", "வேதாந்தம்", "சைவ சித்தாந்தம்", "ஆன்மீகம்",
            "பக்தி", "திருமந்திரம்", "திருவாசகம்", "பகவத் கீதை", "दर्शन", "वेदांत",
        ],
    },
}

# Precompiled regexes & heuristics
HEADING_RE = re.compile(
    r"^(?:"
    r"(?:CHAPTER|UNIT|LESSON|MODULE|SECTION|PART|ADHYAYA|SUTRA|EPISODE|APPENDIX)\s+[0-9IVXLC]+[:.\-\s]*.*|"
    r"(?:இயல்|அலகு|பாடம்|பகுதி|அதிகாரம்|படலம்|காண்டம்)\s*[0-9०-९]*[:.\-\s]*.*|"
    r"(?:अध्याय|इकाई|पाठ|भाग)\s*[0-9०-९]*[:.\-\s]*.*|"
    r"[0-9]{1,2}(?:\.[0-9]{1,2}){0,2}\s+[A-Z\u0B80-\u0BFF\u0900-\u097F\u0C00-\u0C7F][^\n]{3,95}"
    r")$",
    re.IGNORECASE,
)

FORMULA_RE = re.compile(
    r"(?:"
    r"[A-Za-z][A-Za-z0-9_]{0,8}\s*=\s*[-+A-Za-z0-9_().\s/*^√∑∫πΔθλμΩ±÷×]{2,70}|"
    r"(?:Formula|Equation|Theorem|Law|Identity|Rule|Principle|Corollary|சூத்திரம்|விதி)\s*[:\-–]\s*[^\n]{8,160}"
    r")",
    re.IGNORECASE,
)

DEFINITION_RE = re.compile(
    r"([A-Z][A-Za-z0-9\s\-()/]{2,48})\s*(?::|—|–|\bis defined as\b|\brefers to\b|\bmeans\b|\bdenotes\b)\s*([^.\n]{18,220}\.?)"
)

TAMIL_DEF_RE = re.compile(
    r"([\u0B80-\u0BFF\s]{3,42})\s*(?:என்பது|எனப்படுவது|:|–)\s*([^\n.।]{15,200})"
)

MISCONCEPTION_CUES = (
    "common mistake", "misconception", "do not confuse", "often confused",
    "caution", "warning", "pitfall", "trap", "important note", "remember that",
    "unlike ", "whereas ", "in contrast", "exception:", "be careful", "avoid ",
    "கவனிக்க", "தவறாக", "வேறுபாடு", "குறிப்பு:",
)

SCRIPT_RANGES = [
    ("ta", re.compile(r"[\u0B80-\u0BFF]")),
    ("hi", re.compile(r"[\u0900-\u097F]")),
    ("te", re.compile(r"[\u0C00-\u0C7F]")),
    ("kn", re.compile(r"[\u0C80-\u0CFF]")),
    ("ml", re.compile(r"[\u0D00-\u0D7F]")),
    ("bn", re.compile(r"[\u0980-\u09FF]")),
    ("gu", re.compile(r"[\u0A80-\u0AFF]")),
    ("pa", re.compile(r"[\u0A00-\u0A7F]")),
    ("or", re.compile(r"[\u0B00-\u0B7F]")),
    ("ur", re.compile(r"[\u0600-\u06FF]")),
    ("en", re.compile(r"[A-Za-z]")),
]

STOPWORDS = {
    "the", "and", "for", "that", "this", "with", "from", "have", "are", "was", "were",
    "been", "will", "into", "their", "about", "which", "when", "where", "there", "these",
    "those", "such", "also", "more", "most", "some", "many", "very", "only", "other",
    "than", "then", "them", "they", "what", "your", "each", "both", "between", "through",
    "during", "before", "after", "above", "below", "under", "again", "further", "once",
    "here", "page", "chapter", "section", "unit", "book", "pdf", "edition", "press",
}


# =============================================================================
# Text & Metadata Utilities
# =============================================================================
def slugify(text: str, max_len: int = 64) -> str:
    norm = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", norm.lower()).strip("-")
    if not slug:
        slug = "collection-" + hashlib.sha1((text or "x").encode("utf-8")).hexdigest()[:8]
    return slug[:max_len].strip("-")


def clean_whitespace(text: str) -> str:
    if not text:
        return ""
    text = text.replace("\x00", " ").replace("\r\n", "\n").replace("\r", "\n")
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def compute_sha12(source_path: str, file_id: str = "", md5_hash: str = "") -> str:
    key = md5_hash or file_id or source_path
    return hashlib.sha256(key.encode("utf-8")).hexdigest()[:12]


def detect_languages(text: str, path_hint: str = "") -> Tuple[str, List[str]]:
    sample = (text[:12000] if text else "") + " " + path_hint
    counts: List[Tuple[str, int]] = []
    for code, pat in SCRIPT_RANGES:
        c = len(pat.findall(sample))
        if c > 0:
            counts.append((code, c))
    if not counts:
        return "en", ["en"]
    counts.sort(key=lambda x: x[1], reverse=True)
    total = sum(c for _, c in counts)
    detected = [code for code, c in counts if c >= max(20, int(total * 0.08))]
    if not detected:
        detected = [counts[0][0]]
    primary = detected[0]
    # Distinguish Sanskrit vs Hindi in Devanagari if cues exist
    if primary == "hi":
        low = (path_hint + " " + text[:4000]).lower()
        if any(k in low for k in ("sanskrit", "shloka", "sloka", "upanishad", "sutra", "bhashya", "संस्कृत")):
            primary = "sa"
            detected = ["sa" if d == "hi" else d for d in detected]
    return primary, detected[:3]


def infer_collection(source_path: str, manifest_entry: Dict[str, Any]) -> Tuple[str, str]:
    """Derive a clean collection slug & display title from manifest or Drive folder hierarchy."""
    explicit_col = (
        manifest_entry.get("collectionTitle")
        or manifest_entry.get("collection")
        or manifest_entry.get("category")
        or manifest_entry.get("folder")
    )
    if explicit_col and isinstance(explicit_col, str) and explicit_col.strip():
        title = explicit_col.strip().replace("_", " ")
        return slugify(title), title

    parts = [p for p in source_path.replace("\\", "/").split("/") if p]
    if len(parts) >= 3:
        # Use top 2 meaningful folder names (skip generic roots like GuruKulaDesam or PDFs)
        skip = {"gurukuladesam", "pdfs", "pdf", "books", "library", "drive", "my drive", "ssd_offload"}
        meaningful = [p for p in parts[:-1] if p.lower() not in skip]
        chosen = meaningful[:2] if meaningful else parts[:-1][:2]
        title = " — ".join(p.replace("_", " ").replace("-", " ").strip() for p in chosen)
        return slugify(title), title
    if len(parts) == 2:
        title = parts[0].replace("_", " ").replace("-", " ").strip()
        return slugify(title), title
    return "general-archive", "General Archive"


def infer_title(source_path: str, manifest_entry: Dict[str, Any], pdf_meta_title: str = "") -> str:
    cand = (manifest_entry.get("title") or "").strip()
    if cand and len(cand) >= 4:
        return cand
    if pdf_meta_title and len(pdf_meta_title.strip()) >= 5 and not pdf_meta_title.lower().startswith(("microsoft", "untitled", "adobe", "document")):
        return clean_whitespace(pdf_meta_title)[:140]
    fname = os.path.basename(source_path)
    stem = re.sub(r"\.pdf$", "", fname, flags=re.IGNORECASE)
    stem = re.sub(r"[_\-]+", " ", stem)
    stem = re.sub(r"\s{2,}", " ", stem).strip()
    return stem[:140] or "Untitled Study Document"


def classify_guru_and_domain(
    source_path: str,
    title: str,
    text_sample: str,
    manifest_entry: Dict[str, Any],
) -> Tuple[str, str, str]:
    """Return (guru_id, domain, mind_type) aligned with the 18-Guru Council."""
    explicit_guru = manifest_entry.get("guruId") or manifest_entry.get("guru_id")
    if explicit_guru in GURU_COUNCIL:
        g = GURU_COUNCIL[explicit_guru]
        dom = manifest_entry.get("domain") or g["domain"]
        return g["id"], slugify(dom, 40), g["mindType"]

    haystack_meta = f"{source_path} {title} {manifest_entry.get('domain', '')} {manifest_entry.get('collection', '')}".lower()
    haystack_body = (text_sample[:6000] if text_sample else "").lower()

    best_id = "rishi-vasishtar"
    best_score = 0.0
    for gid, info in GURU_COUNCIL.items():
        score = 0.0
        for kw in info["keywords"]:
            kw_l = kw.lower()
            if kw_l in haystack_meta:
                score += 5.0
            if kw_l in haystack_body:
                score += min(4.0, haystack_body.count(kw_l) * 0.8)
        if score > best_score:
            best_score = score
            best_id = gid

    g = GURU_COUNCIL[best_id]
    explicit_domain = manifest_entry.get("domain")
    domain = slugify(explicit_domain, 40) if explicit_domain else g["domain"]
    return g["id"], domain, g["mindType"]


# =============================================================================
# Manifest Loading (Supports JSONL or JSON array from Agent 2)
# =============================================================================
def normalize_manifest_record(rec: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    if rec.get("exclude_from_public"):
        return None
    path = (
        rec.get("rel_path")
        or rec.get("sourcePath")
        or rec.get("remote_path")
        or rec.get("Path")
        or rec.get("path")
        or ""
    ).strip()
    if path.startswith("gdrive:"):
        path = path[len("gdrive:"):].lstrip("/")
    if not path:
        return None
    if not path.lower().endswith(".pdf"):
        return None
    file_id = str(rec.get("gdrive_id") or rec.get("ID") or rec.get("id") or rec.get("file_id") or "")
    hashes = rec.get("Hashes") or rec.get("hashes") or {}
    md5_hash = str(rec.get("md5") or (hashes.get("md5") if isinstance(hashes, dict) else "") or "")
    size = int(rec.get("size_bytes") or rec.get("Size") or rec.get("size") or 0)
    sha12 = str(rec.get("sha12") or compute_sha12(path, file_id, md5_hash))

    out = dict(rec)
    out["sourcePath"] = path
    out["size"] = size
    out["fileId"] = file_id
    out["md5"] = md5_hash
    out["sha12"] = sha12
    if rec.get("collection_id") and not out.get("collection"):
        out["collection"] = rec["collection_id"]
    if rec.get("site_status") == "unique_new_page_candidate":
        out["isUniqueCollection"] = True
    return out


def load_manifest_shard(manifest_path: str) -> List[Dict[str, Any]]:
    assert_no_hdd_path(manifest_path, "manifest_shard")
    raw = Path(manifest_path).read_text(encoding="utf-8").strip()
    if not raw:
        return []
    records: List[Dict[str, Any]] = []
    if raw.startswith("["):
        arr = json.loads(raw)
        for item in arr:
            if isinstance(item, dict):
                norm = normalize_manifest_record(item)
                if norm:
                    records.append(norm)
    else:
        for line_no, line in enumerate(raw.splitlines(), 1):
            line = line.strip()
            if not line:
                continue
            try:
                obj = json.loads(line)
                if isinstance(obj, dict):
                    norm = normalize_manifest_record(obj)
                    if norm:
                        records.append(norm)
            except json.JSONDecodeError as exc:
                print(f"[WARN] Skipping malformed JSONL line {line_no}: {exc}", flush=True)
    return records


# =============================================================================
# PDF Text Extraction + Smart Tesseract OCR Fallback
# =============================================================================
def get_available_tesseract_langs(desired: str = "tam+hin+tel+eng") -> str:
    try:
        res = subprocess.run(
            ["tesseract", "--list-langs"],
            capture_output=True,
            text=True,
            timeout=10,
            check=False,
        )
        avail = {ln.strip() for ln in (res.stdout + "\n" + res.stderr).splitlines() if ln.strip()}
        chosen = [lang for lang in desired.split("+") if lang in avail]
        return "+".join(chosen) if chosen else "eng"
    except Exception:
        return "eng"


def select_page_indices(total_pages: int, max_pages: int) -> List[int]:
    if total_pages <= max_pages:
        return list(range(total_pages))
    # Front (intro/TOC) + evenly spaced interior + tail (glossary/summary)
    front_n = min(10, max(3, max_pages // 4))
    tail_n = min(5, max(2, max_pages // 6))
    mid_n = max(1, max_pages - front_n - tail_n)
    indices = set(range(front_n))
    indices.update(range(max(0, total_pages - tail_n), total_pages))
    start_mid = front_n
    end_mid = max(front_n + 1, total_pages - tail_n)
    span = end_mid - start_mid
    for i in range(mid_n):
        idx = start_mid + int((i + 0.5) * span / mid_n)
        indices.add(min(total_pages - 1, idx))
    return sorted(indices)


def extract_pdf_pages(
    pdf_path: str,
    max_pages: int = 400,
    max_ocr_pages: int = 25,
    ocr_langs: str = "tam+hin+tel+eng",
) -> Tuple[List[Tuple[int, str]], List[Tuple[int, str, int]], Dict[str, Any]]:
    """
    Extract pages as [(1-based page_num, text)], TOC as [(level, title, page)],
    and metadata dict. Automatically falls back to pytesseract when avg chars/page < 80.
    """
    import fitz  # PyMuPDF

    doc = fitz.open(pdf_path)
    try:
        total_pages = len(doc)
        meta = dict(doc.metadata or {})
        toc_raw = doc.get_toc() or []
        toc: List[Tuple[int, str, int]] = [
            (int(item[0]), clean_whitespace(str(item[1])), max(1, int(item[2])))
            for item in toc_raw
            if len(item) >= 3 and str(item[1]).strip()
        ]

        if total_pages == 0:
            return [], toc, {"pageCount": 0, "title": meta.get("title", ""), "method": "empty"}

        page_indices = select_page_indices(total_pages, max_pages)
        extracted: List[Tuple[int, str]] = []
        total_nonws = 0
        for idx in page_indices:
            txt = clean_whitespace(doc[idx].get_text("text") or "")
            extracted.append((idx + 1, txt))
            total_nonws += len(re.sub(r"\s+", "", txt))

        avg_chars = total_nonws / max(1, len(extracted))
        method = "pymupdf"

        if avg_chars < 80 and max_ocr_pages > 0:
            try:
                import pytesseract
                from PIL import Image
                import io

                ocr_lang_arg = get_available_tesseract_langs(ocr_langs)
                ocr_indices = select_page_indices(total_pages, min(max_ocr_pages, total_pages))
                ocr_map: Dict[int, str] = {}
                for idx in ocr_indices:
                    existing_txt = clean_whitespace(doc[idx].get_text("text") or "")
                    if len(re.sub(r"\s+", "", existing_txt)) >= 120:
                        ocr_map[idx + 1] = existing_txt
                        continue
                    pix = doc[idx].get_pixmap(dpi=200, alpha=False)
                    img = Image.open(io.BytesIO(pix.tobytes("png")))
                    ocr_txt = clean_whitespace(
                        pytesseract.image_to_string(img, lang=ocr_lang_arg, config="--psm 6")
                    )
                    ocr_map[idx + 1] = ocr_txt or existing_txt

                # Merge OCR results into extracted pages
                merged_map = {pno: txt for pno, txt in extracted}
                merged_map.update(ocr_map)
                extracted = sorted(merged_map.items(), key=lambda x: x[0])
                method = f"pymupdf+ocr({ocr_lang_arg})"
            except Exception as ocr_exc:
                method = f"pymupdf(ocr_unavailable:{type(ocr_exc).__name__})"

        return extracted, toc, {
            "pageCount": total_pages,
            "title": str(meta.get("title") or ""),
            "author": str(meta.get("author") or ""),
            "method": method,
            "avgCharsPerPage": round(avg_chars, 1),
        }
    finally:
        doc.close()


# =============================================================================
# Fast-Extract Deterministic NotebookLM Synthesizer
# =============================================================================
def split_sentences(text: str) -> List[str]:
    if not text:
        return []
    parts = re.split(r"(?<=[.!?।])\s+|\n+", text)
    out = []
    for p in parts:
        s = clean_whitespace(p)
        if 28 <= len(s) <= 340:
            out.append(s)
    return out


def extract_top_keywords(full_text: str, top_n: int = 16) -> List[str]:
    tokens = re.findall(r"[A-Za-z][A-Za-z\-]{3,}|[\u0B80-\u0BFF]{3,}|[\u0900-\u097F]{3,}|[\u0C00-\u0C7F]{3,}", full_text[:60000])
    freq: Counter[str] = Counter()
    for tok in tokens:
        low = tok.lower()
        if low in STOPWORDS or low.isdigit():
            continue
        freq[low] += 1
    return [w for w, _ in freq.most_common(top_n)]


def build_chapter_outline(
    pages: List[Tuple[int, str]],
    toc: List[Tuple[int, str, int]],
    total_pages: int,
) -> List[Dict[str, Any]]:
    page_lookup = {pno: txt for pno, txt in pages}
    outline: List[Dict[str, Any]] = []

    if toc:
        # Prefer top-level + level-2 entries, cap at 20
        top_toc = [item for item in toc if item[0] <= 2][:20]
        if not top_toc:
            top_toc = toc[:20]
        for idx, (_, heading, start_p) in enumerate(top_toc):
            end_p = (top_toc[idx + 1][2] - 1) if idx + 1 < len(top_toc) else total_pages
            end_p = max(start_p, min(total_pages, end_p))
            kp = _sample_key_points_for_range(pages, start_p, end_p, limit=3)
            outline.append({
                "heading": heading[:120],
                "startPage": start_p,
                "endPage": end_p,
                "keyPoints": kp,
            })
        return outline

    # Heuristic heading scan from extracted pages
    detected: List[Tuple[int, str]] = []
    seen_heads = set()
    for pno, txt in pages:
        for line in txt.splitlines()[:18]:
            ln = clean_whitespace(line)
            if not (6 <= len(ln) <= 105):
                continue
            if HEADING_RE.match(ln):
                key = ln.lower()
                if key not in seen_heads:
                    seen_heads.add(key)
                    detected.append((pno, ln))
                    break
        if len(detected) >= 16:
            break

    if detected:
        for idx, (start_p, heading) in enumerate(detected):
            end_p = (detected[idx + 1][0] - 1) if idx + 1 < len(detected) else total_pages
            end_p = max(start_p, min(total_pages, end_p))
            outline.append({
                "heading": heading[:120],
                "startPage": start_p,
                "endPage": end_p,
                "keyPoints": _sample_key_points_for_range(pages, start_p, end_p, limit=3),
            })
        return outline

    # Fallback: divide document into 4-6 logical study sections
    n_sections = min(6, max(1, math.ceil(total_pages / 15)))
    chunk = max(1, math.ceil(total_pages / n_sections))
    for i in range(n_sections):
        sp = i * chunk + 1
        ep = min(total_pages, (i + 1) * chunk)
        if sp > total_pages:
            break
        first_txt = page_lookup.get(sp, "")
        first_line = next((clean_whitespace(l) for l in first_txt.splitlines() if 8 <= len(l.strip()) <= 90), f"Section {i + 1}")
        outline.append({
            "heading": f"Section {i + 1}: {first_line[:85]}",
            "startPage": sp,
            "endPage": ep,
            "keyPoints": _sample_key_points_for_range(pages, sp, ep, limit=3),
        })
    return outline


def _sample_key_points_for_range(
    pages: List[Tuple[int, str]],
    start_p: int,
    end_p: int,
    limit: int = 3,
) -> List[str]:
    pts: List[str] = []
    for pno, txt in pages:
        if pno < start_p or pno > end_p:
            continue
        for sent in split_sentences(txt):
            if any(bad in sent.lower() for bad in ("copyright", "all rights reserved", "isbn", "printed at")):
                continue
            pts.append(sent[:190])
            if len(pts) >= limit:
                return pts
    return pts


def extract_cited_passages(
    pages: List[Tuple[int, str]],
    keywords: List[str],
    outline: List[Dict[str, Any]],
    max_passages: int = 12,
) -> List[Dict[str, Any]]:
    kw_set = set(keywords[:12])
    scored: List[Tuple[float, int, str, List[str]]] = []

    for pno, txt in pages:
        if len(txt) < 80:
            continue
        # Chunk into compact paragraphs (~220-450 chars)
        paras = [clean_whitespace(p) for p in re.split(r"\n\s*\n", txt) if len(clean_whitespace(p)) >= 70]
        if not paras:
            paras = [txt[:420]]
        for para in paras[:6]:
            low = para.lower()
            if any(b in low for b in ("all rights reserved", "isbn", "table of contents", "printed in india", "http://www.")):
                continue
            matched_tags = [k for k in kw_set if k in low]
            score = len(matched_tags) * 2.2
            if any(c in low for c in ("therefore", "defined as", "theorem", "principle", "law", "important", "shows that", "means", "என்பது", "விதி")):
                score += 3.0
            if "=" in para or "→" in para:
                score += 1.5
            # Prefer well-proportioned excerpts
            if 120 <= len(para) <= 440:
                score += 1.5
            scored.append((score, pno, para[:420], matched_tags[:4]))

    scored.sort(key=lambda x: (-x[0], x[1]))
    chosen: List[Dict[str, Any]] = []
    used_pages: Counter[int] = Counter()

    def section_for_page(p: int) -> str:
        for ch in outline:
            if ch["startPage"] <= p <= ch["endPage"]:
                return ch["heading"]
        return "Document Core"

    for _, pno, excerpt, tags in scored:
        if used_pages[pno] >= 2:
            continue
        used_pages[pno] += 1
        chosen.append({
            "citationId": f"P{len(chosen) + 1}",
            "page": pno,
            "section": section_for_page(pno),
            "excerpt": excerpt,
            "tags": tags,
        })
        if len(chosen) >= max_passages:
            break

    chosen.sort(key=lambda x: x["page"])
    for idx, item in enumerate(chosen, 1):
        item["citationId"] = f"P{idx}"
    return chosen


def extract_formulas_and_glossary(
    pages: List[Tuple[int, str]],
) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    formulas: List[Dict[str, Any]] = []
    glossary: List[Dict[str, Any]] = []
    misconceptions: List[Dict[str, Any]] = []
    seen_f = set()
    seen_g = set()
    seen_m = set()

    for pno, txt in pages:
        if len(formulas) < 12:
            for m in FORMULA_RE.finditer(txt):
                expr = clean_whitespace(m.group(0))
                if len(expr) < 6 or expr.lower() in seen_f:
                    continue
                if re.match(r"^[0-9\s=]+$", expr):
                    continue
                seen_f.add(expr.lower())
                term = expr.split(":", 1)[0].split("=", 1)[0].strip()[:48]
                formulas.append({"term": term or "Formula", "expression": expr[:180], "page": pno})
                if len(formulas) >= 12:
                    break

        if len(glossary) < 16:
            for m in DEFINITION_RE.finditer(txt):
                term = clean_whitespace(m.group(1))
                defn = clean_whitespace(m.group(2))
                key = term.lower()
                if key in seen_g or len(term.split()) > 6 or key in STOPWORDS:
                    continue
                seen_g.add(key)
                glossary.append({"term": term[:60], "definition": defn[:220], "page": pno})
                if len(glossary) >= 16:
                    break
            for m in TAMIL_DEF_RE.finditer(txt):
                term = clean_whitespace(m.group(1))
                defn = clean_whitespace(m.group(2))
                if term in seen_g or len(term) < 3:
                    continue
                seen_g.add(term)
                glossary.append({"term": term[:60], "definition": defn[:220], "page": pno})
                if len(glossary) >= 16:
                    break

        if len(misconceptions) < 6:
            for sent in split_sentences(txt):
                low = sent.lower()
                if any(cue in low for cue in MISCONCEPTION_CUES):
                    sig = low[:55]
                    if sig not in seen_m:
                        seen_m.add(sig)
                        misconceptions.append({
                            "misconception": f"Clarification needed around page {pno} concept",
                            "clarification": sent[:260],
                            "page": pno,
                        })
                        if len(misconceptions) >= 6:
                            break

    return formulas, glossary, misconceptions


def build_grounded_study_qa(
    title: str,
    outline: List[Dict[str, Any]],
    glossary: List[Dict[str, Any]],
    formulas: List[Dict[str, Any]],
    passages: List[Dict[str, Any]],
) -> List[Dict[str, Any]]:
    qa: List[Dict[str, Any]] = []

    # 1. Definition-based Q&As
    for item in glossary[:3]:
        qa.append({
            "question": f"How does \"{title}\" define {item['term']}?",
            "answer": f"{item['term']}: {item['definition']} [p. {item['page']}]",
            "page": item["page"],
            "difficulty": "foundation",
        })

    # 2. Formula / law Q&As
    for f in formulas[:2]:
        qa.append({
            "question": f"What key relation or principle governs {f['term']} in this text?",
            "answer": f"The text states: {f['expression']} [p. {f['page']}]",
            "page": f["page"],
            "difficulty": "application",
        })

    # 3. Chapter / passage-based Q&As up to 7 total
    for ch in outline:
        if len(qa) >= 7:
            break
        if ch.get("keyPoints"):
            qa.append({
                "question": f"What are the main ideas introduced in \"{ch['heading']}\" (pp. {ch['startPage']}–{ch['endPage']})?",
                "answer": " ".join(ch["keyPoints"][:2]) + f" [pp. {ch['startPage']}–{ch['endPage']}]",
                "page": ch["startPage"],
                "difficulty": "synthesis",
            })

    for p in passages:
        if len(qa) >= 6:
            break
        qa.append({
            "question": f"What core insight appears on page {p['page']} under \"{p['section']}\"?",
            "answer": f"{p['excerpt']} [p. {p['page']}]",
            "page": p["page"],
            "difficulty": "core",
        })

    return qa[:8]


def build_executive_summary(
    title: str,
    guru: Dict[str, Any],
    total_pages: int,
    outline: List[Dict[str, Any]],
    passages: List[Dict[str, Any]],
    keywords: List[str],
) -> str:
    sec_names = [c["heading"] for c in outline[:5]]
    kw_str = ", ".join(keywords[:8]) if keywords else guru["domain"]
    lead = (
        f"\"{title}\" is a {total_pages}-page source study indexed under {guru['nameEn']} "
        f"({guru['role']}). Core concepts span {kw_str}."
    )
    if sec_names:
        lead += " Major sections cover: " + "; ".join(sec_names) + "."
    if passages:
        first_ex = passages[0]["excerpt"][:240]
        lead += f" Key opening insight (p. {passages[0]['page']}): {first_ex}"
    return lead[:900]


def build_audio_overview_script(
    title: str,
    guru: Dict[str, Any],
    executive_summary: str,
    outline: List[Dict[str, Any]],
    study_qa: List[Dict[str, Any]],
    misconceptions: List[Dict[str, Any]],
) -> Dict[str, Any]:
    chapters_brief = ", ".join(c["heading"] for c in outline[:4]) or "the core chapters"
    qa_highlight = ""
    if study_qa:
        qa_highlight = f"A central question to keep in mind is: {study_qa[0]['question']} {study_qa[0]['answer']}"
    trap_highlight = ""
    if misconceptions:
        trap_highlight = f"Watch carefully for this common point of confusion on page {misconceptions[0]['page']}: {misconceptions[0]['clarification']}"

    script = (
        f"Namaskaram, dear learner. I am {guru['nameEn']}, guiding you through our two-minute "
        f"Guru Kula Desam Notebook Audio Briefing on \"{title}\". "
        f"{executive_summary} "
        f"As you explore this notebook, move patiently across {chapters_brief}. "
        f"{qa_highlight} "
        f"{trap_highlight} "
        f"Use the page-cited passages below to verify every idea directly in the source text, "
        f"and open a live Socratic dialogue with me anytime you wish to test your understanding. "
        f"Duty, Dignity, and Discipline — let us study with calm clarity."
    )
    script = clean_whitespace(script)
    word_count = len(script.split())
    est_sec = max(60, min(180, int(word_count / 2.2)))
    return {
        "durationEstimateSec": est_sec,
        "speakerGuruId": guru["id"],
        "speakerName": guru["nameEn"],
        "script": script,
    }


# =============================================================================
# Optional Local Open-Weight SLM Synthesizer (--mode slm-synth on Colab GPU)
# =============================================================================
class LocalSLMSynthesizer:
    """Loads open-weight SLM (Qwen2.5-3B-Instruct / Qwen3-4B) via vLLM or transformers on Colab GPU."""

    def __init__(self, model_name: str, prefer_vllm: bool = True):
        self.model_name = model_name
        self.backend = None
        self.llm = None
        self.tokenizer = None
        self.sampling_params = None
        self._load(prefer_vllm)

    def _load(self, prefer_vllm: bool) -> None:
        if prefer_vllm:
            try:
                from vllm import LLM, SamplingParams
                print(f"[SLM] Loading {self.model_name} via vLLM...", flush=True)
                self.llm = LLM(
                    model=self.model_name,
                    dtype="half",
                    max_model_len=4096,
                    gpu_memory_utilization=0.82,
                    trust_remote_code=True,
                )
                self.sampling_params = SamplingParams(temperature=0.25, top_p=0.9, max_tokens=1200)
                self.backend = "vllm"
                print(f"[SLM] Ready (vLLM): {self.model_name}", flush=True)
                return
            except Exception as exc:
                print(f"[SLM] vLLM unavailable ({exc}); falling back to transformers...", flush=True)

        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer

        print(f"[SLM] Loading {self.model_name} via transformers...", flush=True)
        self.tokenizer = AutoTokenizer.from_pretrained(self.model_name, trust_remote_code=True)
        dtype = torch.bfloat16 if (torch.cuda.is_available() and torch.cuda.is_bf16_supported()) else (
            torch.float16 if torch.cuda.is_available() else torch.float32
        )
        self.llm = AutoModelForCausalLM.from_pretrained(
            self.model_name,
            torch_dtype=dtype,
            device_map="auto",
            trust_remote_code=True,
        )
        self.backend = "transformers"
        print(f"[SLM] Ready (transformers/{dtype}): {self.model_name}", flush=True)

    def enhance_notebook(self, notebook: Dict[str, Any]) -> Dict[str, Any]:
        guru_name = notebook["guruNameEn"]
        passages_ctx = "\n".join(
            f"[p.{p['page']}] ({p['section']}): {p['excerpt'][:260]}"
            for p in notebook.get("citedPassages", [])[:8]
        )
        outline_ctx = "\n".join(
            f"- {c['heading']} (pp.{c['startPage']}-{c['endPage']})"
            for c in notebook.get("chapterOutline", [])[:8]
        )
        prompt = (
            f"You are {guru_name} at Guru Kula Desam. Grounded STRICTLY in the excerpts below from "
            f"\"{notebook['title']}\", return ONLY valid JSON with keys:\n"
            f"  \"executiveSummary\": concise 3-4 sentence scholarly overview,\n"
            f"  \"studyGuideQA\": array of 6 objects {{\"question\", \"answer\", \"page\" (int), \"difficulty\"}},\n"
            f"  \"misconceptions\": array of 3 objects {{\"misconception\", \"clarification\", \"page\" (int)}},\n"
            f"  \"audioOverviewScript\": 220-word warm spoken briefing script in {guru_name}'s voice.\n"
            f"NEVER invent facts or page numbers not present below.\n\n"
            f"OUTLINE:\n{outline_ctx}\n\nEXCERPTS:\n{passages_ctx}\n\nJSON:"
        )
        try:
            raw_out = self._generate(prompt)
            match = re.search(r"\{.*\}", raw_out, re.DOTALL)
            if not match:
                return notebook
            parsed = json.loads(match.group(0))
            if isinstance(parsed.get("executiveSummary"), str) and len(parsed["executiveSummary"]) > 40:
                notebook["executiveSummary"] = clean_whitespace(parsed["executiveSummary"])[:1000]
            if isinstance(parsed.get("studyGuideQA"), list) and len(parsed["studyGuideQA"]) >= 3:
                clean_qa = []
                for q in parsed["studyGuideQA"][:8]:
                    if isinstance(q, dict) and q.get("question") and q.get("answer"):
                        clean_qa.append({
                            "question": str(q["question"])[:220],
                            "answer": str(q["answer"])[:420],
                            "page": int(q.get("page") or 1),
                            "difficulty": str(q.get("difficulty") or "core"),
                        })
                if clean_qa:
                    notebook["studyGuideQA"] = clean_qa
            if isinstance(parsed.get("misconceptions"), list) and parsed["misconceptions"]:
                clean_m = []
                for m in parsed["misconceptions"][:5]:
                    if isinstance(m, dict) and m.get("clarification"):
                        clean_m.append({
                            "misconception": str(m.get("misconception") or "Common trap")[:180],
                            "clarification": str(m["clarification"])[:320],
                            "page": int(m.get("page") or 1),
                        })
                if clean_m:
                    notebook["misconceptions"] = clean_m
            if isinstance(parsed.get("audioOverviewScript"), str) and len(parsed["audioOverviewScript"]) > 80:
                scr = clean_whitespace(parsed["audioOverviewScript"])
                notebook["audioOverviewScript"]["script"] = scr
                notebook["audioOverviewScript"]["durationEstimateSec"] = max(60, min(180, int(len(scr.split()) / 2.2)))
            notebook["slmModel"] = self.model_name
        except Exception as exc:
            notebook["slmFallbackNote"] = f"fast-extract retained ({type(exc).__name__})"
        return notebook

    def _generate(self, prompt: str) -> str:
        if self.backend == "vllm":
            outputs = self.llm.generate([prompt], self.sampling_params)
            return outputs[0].outputs[0].text
        import torch

        messages = [{"role": "user", "content": prompt}]
        if hasattr(self.tokenizer, "apply_chat_template"):
            text = self.tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
        else:
            text = prompt
        inputs = self.tokenizer([text], return_tensors="pt").to(self.llm.device)
        with torch.no_grad():
            gen = self.llm.generate(
                **inputs,
                max_new_tokens=1100,
                do_sample=True,
                temperature=0.25,
                top_p=0.9,
            )
        new_tokens = gen[0][inputs["input_ids"].shape[1]:]
        return self.tokenizer.decode(new_tokens, skip_special_tokens=True)


# =============================================================================
# Build Single Notebook JSON
# =============================================================================
def build_notebook_from_pdf(
    local_pdf_path: str,
    manifest_entry: Dict[str, Any],
    mode: str,
    max_pages: int,
    max_ocr_pages: int,
    slm: Optional[LocalSLMSynthesizer] = None,
) -> Dict[str, Any]:
    source_path = manifest_entry["sourcePath"]
    sha12 = manifest_entry["sha12"]

    pages, toc, meta = extract_pdf_pages(
        local_pdf_path,
        max_pages=max_pages,
        max_ocr_pages=max_ocr_pages,
    )
    full_text = "\n\n".join(txt for _, txt in pages if txt)
    title = infer_title(source_path, manifest_entry, meta.get("title", ""))
    col_slug, col_title = infer_collection(source_path, manifest_entry)
    primary_lang, detected_langs = detect_languages(full_text, source_path)
    guru_id, domain, mind_type = classify_guru_and_domain(source_path, title, full_text, manifest_entry)
    guru = GURU_COUNCIL[guru_id]

    keywords = extract_top_keywords(full_text, top_n=16)
    outline = build_chapter_outline(pages, toc, meta["pageCount"])
    cited_passages = extract_cited_passages(pages, keywords, outline, max_passages=12)
    formulas, glossary, misconceptions = extract_formulas_and_glossary(pages)
    study_qa = build_grounded_study_qa(title, outline, glossary, formulas, cited_passages)
    summary = build_executive_summary(title, guru, meta["pageCount"], outline, cited_passages, keywords)
    audio_script = build_audio_overview_script(title, guru, summary, outline, study_qa, misconceptions)

    is_unique = manifest_entry.get("isUniqueCollection")
    if is_unique is None:
        is_unique = manifest_entry.get("is_unique", True)

    notebook: Dict[str, Any] = {
        "schemaVersion": "1.0.0",
        "notebookId": f"nb_{sha12}",
        "sha12": sha12,
        "sourcePath": source_path,
        "sourceFileName": os.path.basename(source_path),
        "sourceFileId": manifest_entry.get("fileId", ""),
        "sourceSizeBytes": manifest_entry.get("size", 0),
        "collectionSlug": col_slug,
        "collectionTitle": col_title,
        "title": title,
        "language": primary_lang,
        "languagesDetected": detected_langs,
        "pageCount": meta["pageCount"],
        "extractionMethod": meta["method"],
        "processingMode": mode,
        "domain": domain,
        "guruId": guru_id,
        "guruNameEn": guru["nameEn"],
        "guruNameTa": guru["nameTa"],
        "mindType": mind_type,
        "isUniqueCollection": bool(is_unique),
        "keywords": keywords,
        "executiveSummary": summary,
        "chapterOutline": outline,
        "citedPassages": cited_passages,
        "keyFormulasAndDefinitions": formulas,
        "glossary": glossary,
        "studyGuideQA": study_qa,
        "misconceptions": misconceptions,
        "audioOverviewScript": audio_script,
        "generatedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
    }

    if mode == "slm-synth" and slm is not None and full_text:
        notebook = slm.enhance_notebook(notebook)

    return notebook


# =============================================================================
# Streaming Batch Download (rclone) & Periodic Upload Back to Google Drive
# =============================================================================
def rclone_fetch_batch(
    batch: List[Dict[str, Any]],
    rclone_remote: str,
    work_dir: Path,
    local_pdf_root: Optional[str] = None,
    full_drive_root: bool = False,
) -> Dict[str, Path]:
    """Download a small batch of PDFs into /tmp/pdf_work using rclone copy --files-from."""
    if work_dir.exists():
        shutil.rmtree(work_dir, ignore_errors=True)
    work_dir.mkdir(parents=True, exist_ok=True)

    result_map: Dict[str, Path] = {}
    if local_pdf_root:
        assert_no_hdd_path(local_pdf_root, "local_pdf_root")
        root_p = Path(local_pdf_root)
        for rec in batch:
            src = root_p / rec["sourcePath"]
            if src.exists():
                dst = work_dir / f"{rec['sha12']}.pdf"
                shutil.copy2(src, dst)
                result_map[rec["sha12"]] = dst
        return result_map

    remote = rclone_remote.rstrip(":") + ":"
    # Split batch into default-root records vs full-drive-root (OneDrive/etc.) records cleanly
    groups = [
        (False, [r for r in batch if not full_drive_root and r.get("source") != "gdrive_root"]),
        (True, [r for r in batch if full_drive_root or r.get("source") == "gdrive_root"]),
    ]
    for idx_g, (use_full_root, sub_batch) in enumerate(groups):
        if not sub_batch:
            continue
        files_from = work_dir / f"_batch_files_{idx_g}.txt"
        rel_paths = [rec["sourcePath"].lstrip("/") for rec in sub_batch]
        files_from.write_text("\n".join(rel_paths) + "\n", encoding="utf-8")

        cmd = [
            "rclone", "copy",
            remote, str(work_dir),
            "--files-from", str(files_from),
            "--transfers", "6",
            "--checkers", "8",
            "--retries", "3",
            "--low-level-retries", "5",
            "--contimeout", "30s",
            "--timeout", "600s",
        ]
        if use_full_root:
            cmd.extend(["--drive-root-folder-id", ""])
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode != 0:
            print(f"[WARN] Batch rclone copy (full_root={use_full_root}) returned {res.returncode}: {res.stderr[-300:]}", flush=True)

    for rec in batch:
        rel = rec["sourcePath"].lstrip("/")
        candidate = work_dir / rel
        if candidate.exists() and candidate.stat().st_size > 0:
            result_map[rec["sha12"]] = candidate
    return result_map


def rclone_sync_notebooks(
    out_dir: Path,
    rclone_remote: str,
    sync_remote_root: str,
    domains_touched: set[str],
) -> None:
    if not domains_touched:
        return
    remote_base = f"{rclone_remote.rstrip(':')}:{sync_remote_root.strip('/')}"
    for dom in sorted(domains_touched):
        local_dom = out_dir / dom
        if not local_dom.exists():
            continue
        cmd = [
            "rclone", "copy",
            str(local_dom),
            f"{remote_base}/{dom}",
            "--transfers", "8",
            "--retries", "3",
        ]
        res = subprocess.run(cmd, capture_output=True, text=True, check=False)
        if res.returncode == 0:
            print(f"[SYNC] Uploaded domain '{dom}' -> {remote_base}/{dom}", flush=True)
        else:
            print(f"[WARN] Sync failed for '{dom}': {res.stderr[-250:]}", flush=True)


# =============================================================================
# Atomic Checkpoint Management
# =============================================================================
def load_checkpoint(path: Path) -> Dict[str, Any]:
    if path.exists():
        try:
            return json.loads(path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"completed": {}, "failed": {}, "startedAt": datetime.now(timezone.utc).isoformat()}


def save_checkpoint(path: Path, state: Dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    state["updatedAt"] = datetime.now(timezone.utc).isoformat()
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(state, ensure_ascii=False, indent=2), encoding="utf-8")
    os.replace(tmp, path)


# =============================================================================
# Main Worker Loop
# =============================================================================
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Colab GPU/CPU Worker: Stream Google Drive PDFs -> NotebookLM Knowledge Brain JSONs"
    )
    p.add_argument("--manifest-shard", required=True, help="Path to shard JSONL/JSON manifest")
    p.add_argument("--rclone-remote", default="gdrive:", help="rclone remote name (default: gdrive:)")
    p.add_argument("--out-dir", default="/content/notebooks_out", help="Output directory for notebook_<sha12>.json")
    p.add_argument("--mode", choices=["fast-extract", "slm-synth"], default="fast-extract")
    p.add_argument("--base-model", default="Qwen/Qwen2.5-3B-Instruct", help="Open-weight HF model for --mode slm-synth")
    p.add_argument("--checkpoint", default="/content/checkpoint_00.json", help="Checkpoint JSON path for resume")
    p.add_argument("--batch-size", type=int, default=10, help="PDFs per rclone streaming batch (default: 10)")
    p.add_argument("--sync-every", type=int, default=25, help="Sync notebooks to gdrive every N PDFs (default: 25)")
    p.add_argument(
        "--sync-remote-root",
        default="GuruKulaDesam/AI_Gurus_Vault/notebooks",
        help="Remote Google Drive root folder for completed notebooks",
    )
    p.add_argument("--max-ocr-pages", type=int, default=25, help="Max pages to OCR on scanned PDFs")
    p.add_argument("--max-pages", type=int, default=400, help="Max pages extracted per PDF")
    p.add_argument("--work-dir", default="/tmp/pdf_work", help="Ephemeral batch scratch directory (wiped every batch)")
    p.add_argument("--local-pdf-root", default=None, help="Optional local PDF root for testing (bypasses rclone fetch)")
    p.add_argument("--no-sync", action="store_true", help="Skip rclone upload back to Drive (useful for local tests)")
    p.add_argument("--full-drive-root", action="store_true", help="Pass --drive-root-folder-id='' when fetching PDFs (for OneDrive/root Drive folders)")
    p.add_argument("--no-vllm", action="store_true", help="Force transformers instead of vLLM in slm-synth mode")
    p.add_argument("--heartbeat-sec", type=float, default=10.0, help="Progress heartbeat interval in seconds")
    p.add_argument("--dry-run", action="store_true", help="Inspect shard & exit without downloading or processing")
    return p.parse_args()


def main() -> int:
    args = parse_args()
    for p_str, lbl in [
        (args.manifest_shard, "manifest-shard"),
        (args.out_dir, "out-dir"),
        (args.checkpoint, "checkpoint"),
        (args.work_dir, "work-dir"),
    ]:
        assert_no_hdd_path(p_str, lbl)

    records = load_manifest_shard(args.manifest_shard)
    ckpt_path = Path(args.checkpoint)
    ckpt = load_checkpoint(ckpt_path)
    done_set = set(ckpt.get("completed", {}).keys())
    pending = [r for r in records if r["sha12"] not in done_set]

    print(
        f"[WORKER] shard={args.manifest_shard} total={len(records)} "
        f"already_done={len(done_set)} pending={len(pending)} mode={args.mode}",
        flush=True,
    )

    if args.dry_run:
        print("[DRY-RUN] Sample pending PDFs:")
        for rec in pending[:5]:
            gid, dom, mind = classify_guru_and_domain(rec["sourcePath"], rec.get("title", ""), "", rec)
            print(f"  - {rec['sha12']} | {rec['sourcePath']} -> {gid} ({dom}, {mind})")
        print("=== DRY_RUN_OK ===", flush=True)
        return 0

    if not pending:
        print("[WORKER] All PDFs in shard already checkpointed.", flush=True)
        print("=== SHARD_COMPLETE ===", flush=True)
        return 0

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    work_dir = Path(args.work_dir)

    slm: Optional[LocalSLMSynthesizer] = None
    if args.mode == "slm-synth":
        slm = LocalSLMSynthesizer(args.base_model, prefer_vllm=not args.no_vllm)

    t0 = time.time()
    last_hb = t0
    processed_since_sync = 0
    domains_since_sync: set[str] = set()
    ok_count = 0
    err_count = 0

    # Sort smallest PDFs first so digital textbooks/texts complete rapidly & never OOM on huge scans
    pending.sort(key=lambda r: int(r.get("size") or r.get("size_bytes") or 0))
    # Never let a single batch exceed 55 MB total download footprint (prevents OOM on 12-20 MB OneDrive PDFs)
    batches: List[List[Dict[str, Any]]] = []
    cur_b: List[Dict[str, Any]] = []
    cur_bytes = 0
    for r in pending:
        sz = int(r.get("size") or r.get("size_bytes") or 500_000)
        if cur_b and (len(cur_b) >= max(1, args.batch_size) or cur_bytes + sz > 55 * 1024 * 1024):
            batches.append(cur_b)
            cur_b = []
            cur_bytes = 0
        cur_b.append(r)
        cur_bytes += sz
    if cur_b:
        batches.append(cur_b)

    for b_idx, batch in enumerate(batches):
        print(
            f"[BATCH {b_idx + 1}/{len(batches)}] "
            f"Fetching {len(batch)} PDFs into {work_dir}...",
            flush=True,
        )
        local_files = rclone_fetch_batch(batch, args.rclone_remote, work_dir, args.local_pdf_root, full_drive_root=args.full_drive_root)

        try:
            for rec in batch:
                sha12 = rec["sha12"]
                local_pdf = local_files.get(sha12)
                if not local_pdf or not local_pdf.exists():
                    err_count += 1
                    ckpt["failed"][sha12] = {"path": rec["sourcePath"], "error": "download_missing"}
                    save_checkpoint(ckpt_path, ckpt)
                    continue
                try:
                    # Guard against OOM, CPU starvation & corrupted-PDF hangs with size-adaptive limits
                    pdf_bytes = local_pdf.stat().st_size
                    if pdf_bytes < 100:
                        raise ValueError(f"Empty/corrupt PDF stub ({pdf_bytes} bytes)")
                    pdf_mb = pdf_bytes / (1024 * 1024)
                    eff_ocr = 0 if pdf_mb > 15 else min(args.max_ocr_pages, 1)
                    if pdf_mb > 110:
                        eff_pages = min(args.max_pages, 20)
                        pdf_timeout = 180
                    elif pdf_mb > 35:
                        eff_pages = min(args.max_pages, 60)
                        pdf_timeout = 60
                    elif pdf_mb > 10:
                        eff_pages = min(args.max_pages, 90)
                        pdf_timeout = 35
                    else:
                        eff_pages = min(args.max_pages, 200)
                        pdf_timeout = 25

                    def _pdf_timeout_handler(signum, frame):
                        raise TimeoutError(f"PDF extraction exceeded {pdf_timeout}s limit ({pdf_mb:.1f} MB)")

                    old_handler = signal.signal(signal.SIGALRM, _pdf_timeout_handler)
                    signal.alarm(pdf_timeout)
                    try:
                        nb = build_notebook_from_pdf(
                            str(local_pdf),
                            rec,
                            mode=args.mode,
                            max_pages=eff_pages,
                            max_ocr_pages=eff_ocr,
                            slm=slm,
                        )
                    finally:
                        signal.alarm(0)
                        signal.signal(signal.SIGALRM, old_handler)
                    gc.collect()
                    dom = nb["domain"]
                    dom_dir = out_dir / dom
                    dom_dir.mkdir(parents=True, exist_ok=True)
                    out_file = dom_dir / f"notebook_{sha12}.json"
                    out_file.write_text(json.dumps(nb, ensure_ascii=False, indent=2), encoding="utf-8")

                    ckpt["completed"][sha12] = {
                        "path": rec["sourcePath"],
                        "domain": dom,
                        "guruId": nb["guruId"],
                        "pages": nb["pageCount"],
                        "method": nb["extractionMethod"],
                    }
                    ckpt["failed"].pop(sha12, None)
                    save_checkpoint(ckpt_path, ckpt)

                    ok_count += 1
                    processed_since_sync += 1
                    domains_since_sync.add(dom)
                except Exception as exc:
                    err_count += 1
                    ckpt["failed"][sha12] = {
                        "path": rec["sourcePath"],
                        "error": f"{type(exc).__name__}: {str(exc)[:200]}",
                    }
                    save_checkpoint(ckpt_path, ckpt)
                    print(f"[ERR] {rec['sourcePath']}: {exc}", flush=True)

                now = time.time()
                if now - last_hb >= args.heartbeat_sec:
                    elapsed = int(now - t0)
                    rate = ok_count / max(1.0, now - t0)
                    print(
                        f"[heartbeat {elapsed}s] ok={ok_count}/{len(pending)} "
                        f"err={err_count} rate={rate:.2f} pdf/s",
                        flush=True,
                    )
                    last_hb = now

                if processed_since_sync >= max(1, args.sync_every):
                    if not args.no_sync:
                        rclone_sync_notebooks(out_dir, args.rclone_remote, args.sync_remote_root, domains_since_sync)
                    processed_since_sync = 0
                    domains_since_sync.clear()
        finally:
            # Always wipe /tmp/pdf_work immediately after every batch so Colab disk never fills up!
            shutil.rmtree(work_dir, ignore_errors=True)

    # Final sync
    if not args.no_sync and domains_since_sync:
        rclone_sync_notebooks(out_dir, args.rclone_remote, args.sync_remote_root, domains_since_sync)

    elapsed_total = time.time() - t0
    print(
        f"[DONE] ok={ok_count} err={err_count} elapsed={elapsed_total:.1f}s "
        f"out_dir={out_dir}",
        flush=True,
    )
    print("=== SHARD_COMPLETE ===", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
