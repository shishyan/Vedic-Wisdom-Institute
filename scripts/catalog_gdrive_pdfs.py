#!/usr/bin/env python3
"""
Catalog & Gap Analyzer for Google Drive + Local SSD Curriculum PDFs (Guru Kula Desam).

HARD INVARIANTS:
- ZERO HDD USAGE: Never touches, reads, lists, or references /media/shishyan/Shishyan or /dev/sda3.
- METADATA-ONLY FOR GOOGLE DRIVE: Uses `rclone lsjson -R --fast-list --files-only --hash` (no downloads).
- Outputs:
  1. Compact summary & gap report (< 200 KB):
     /home/shishyan/GitHub/GuruKulaDesam-University/data/gurus/gdrive_pdf_catalog_report.json
  2. Full deduplicated manifest JSONL (for 7-account Colab sharding & ingestion):
     /home/shishyan/.gemini/antigravity/brain/08e5ddbd-90c3-4488-90db-e3b69e877c06/scratch/gdrive_pdfs_full_manifest.jsonl
"""

from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
import re
import subprocess
import sys
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any

# ---------------------------------------------------------------------------
# Paths & Safety Guards
# ---------------------------------------------------------------------------
FORBIDDEN_PREFIXES = ("/media/shishyan/Shishyan", "/dev/sda3")

REPO_ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
GURU_REGISTRY_PATH = REPO_ROOT / "data/gurus/registry.json"
BOARDS_CATALOG_PATH = REPO_ROOT / "data/boards/catalog.json"
LIBRARY_INDEX_PATH = REPO_ROOT / "data/library_index.json"
CHAPTER_PDFS_PATH = REPO_ROOT / "data/chapter_pdfs.json"
SCROLL_ATLASES_PATH = REPO_ROOT / "data/scroll_atlases.json"
BOOKS_DIR = REPO_ROOT / "books"
COURSES_DIR = REPO_ROOT / "courses"

DEFAULT_RAW_CACHE = Path(
    "/home/shishyan/.gemini/antigravity/brain/08e5ddbd-90c3-4488-90db-e3b69e877c06/scratch/raw_gdrive_pdfs.json"
)
DEFAULT_MANIFEST_OUT = Path(
    "/home/shishyan/.gemini/antigravity/brain/08e5ddbd-90c3-4488-90db-e3b69e877c06/scratch/gdrive_pdfs_full_manifest.jsonl"
)
DEFAULT_REPORT_OUT = REPO_ROOT / "data/gurus/gdrive_pdf_catalog_report.json"

LOCAL_SSD_SCAN_ROOTS = [
    ("local_smart_classroom_ncert", Path("/home/shishyan/GitHub/Influenzian/Smart_Classroom_Studio/ncert_pdfs")),
    ("local_smart_classroom_tnscert", Path("/home/shishyan/GitHub/Influenzian/Smart_Classroom_Studio/tnscert_pdfs")),
    ("local_28_shaiva_agamas", Path("/home/shishyan/GuruKulaDesam_Local/28_Shaiva_Agamas")),
    ("local_ai_agents_books", Path("/home/shishyan/GitHub/gurukuladesam-ai-agents/books")),
    ("local_site_scroll_atlases", Path("/home/shishyan/GitHub/GuruKulaDesam-University/assets/diagrams/scroll_atlas")),
]


def assert_no_hdd(path_str: str) -> None:
    resolved = os.path.realpath(path_str) if os.path.exists(path_str) else path_str
    for bad in FORBIDDEN_PREFIXES:
        if path_str.startswith(bad) or resolved.startswith(bad):
            raise RuntimeError(f"HARD RULE VIOLATION: Refusing HDD path: {path_str} -> {resolved}")


def file_md5(path: Path) -> str:
    assert_no_hdd(str(path))
    h = hashlib.md5()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def normalize_filename(name: str) -> str:
    stem = re.sub(r"\.pdf$", "", name, flags=re.I)
    stem = re.sub(r"\s*\(\d+\)\s*$", "", stem)
    stem = re.sub(r"[^a-z0-9]+", "_", stem.lower()).strip("_")
    return stem


# ---------------------------------------------------------------------------
# Metadata Collection
# ---------------------------------------------------------------------------
def load_gdrive_metadata(cache_path: Path, refresh: bool = False) -> list[dict[str, Any]]:
    if not refresh and cache_path.exists():
        raw = json.loads(cache_path.read_text(encoding="utf-8"))
    else:
        cmd = [
            "rclone",
            "lsjson",
            "-R",
            "--fast-list",
            "--files-only",
            "--hash",
            "--no-mimetype",
            "--include",
            "*.[pP][dD][fF]",
            "gdrive:",
        ]
        res = subprocess.run(cmd, check=True, capture_output=True, text=True)
        raw = json.loads(res.stdout)
        cache_path.parent.mkdir(parents=True, exist_ok=True)
        cache_path.write_text(res.stdout, encoding="utf-8")

    records = []
    for item in raw:
        p = item["Path"]
        md5 = (item.get("Hashes") or {}).get("md5", "")
        records.append(
            {
                "source": "gdrive",
                "remote_path": f"gdrive:{p}",
                "rel_path": p,
                "name": item["Name"],
                "size": int(item.get("Size", 0)),
                "mod_time": item.get("ModTime", ""),
                "md5": md5,
                "gdrive_id": item.get("ID", ""),
                "top_folder": p.split("/")[0] if "/" in p else "(root)",
                "second_folder": "/".join(p.split("/")[:2]) if p.count("/") >= 2 else (p.split("/")[0] if "/" in p else "(root)"),
                "parent_dir": "/".join(p.split("/")[:-1]) if "/" in p else "(root)",
            }
        )
    return records


def load_local_ssd_metadata() -> list[dict[str, Any]]:
    records = []
    for source_tag, root in LOCAL_SSD_SCAN_ROOTS:
        assert_no_hdd(str(root))
        if not root.exists():
            continue
        for dirpath, _, filenames in os.walk(root):
            assert_no_hdd(dirpath)
            for fn in sorted(filenames):
                if not fn.lower().endswith(".pdf"):
                    continue
                fp = Path(dirpath) / fn
                assert_no_hdd(str(fp))
                st = fp.stat()
                rel = str(fp.relative_to(root))
                records.append(
                    {
                        "source": source_tag,
                        "remote_path": str(fp),
                        "rel_path": f"{source_tag}/{rel}",
                        "name": fn,
                        "size": int(st.st_size),
                        "mod_time": dt.datetime.fromtimestamp(st.st_mtime, tz=dt.timezone.utc).isoformat(),
                        "md5": file_md5(fp),
                        "gdrive_id": "",
                        "top_folder": source_tag,
                        "second_folder": f"{source_tag}/{rel.split('/')[0]}" if "/" in rel else source_tag,
                        "parent_dir": f"{source_tag}/{'/'.join(rel.split('/')[:-1])}" if "/" in rel else source_tag,
                    }
                )
    return records


# ---------------------------------------------------------------------------
# Priority Ranking for Deduplication Canonical Path Selection
# ---------------------------------------------------------------------------
def path_priority(rec: dict[str, Any]) -> tuple[int, int, str]:
    p = rec["rel_path"]
    src = rec["source"]
    # Lower number = higher priority
    if src == "gdrive":
        if p.startswith("Research/28_Shaiva_Agamas/Series_28_Agamas_Master/"):
            rank = 7
        elif p.startswith("Research/28_Shaiva_Agamas/compiled_pdfs/"):
            rank = 8
        elif p.startswith("Research/28_Shaiva_Agamas/chapters/"):
            rank = 9
        elif p.startswith("Research/28_Shaiva_Agamas/"):
            rank = 14
        elif p.startswith("GuruKulaDesam/AI_Agents_Counseling_And_Vedic_Skills/"):
            rank = 11
        elif p.startswith("Influenzian/Smart_Classroom_Library/"):
            rank = 12
        elif p.startswith("Vedic_777_Books/Final_15_Book_K12_Iyal_Series/") and "_Archive" not in p:
            rank = 13
        elif p.startswith("Vedic_777_Books/University_UG_PG_PhD_Series/"):
            rank = 14
        elif p.startswith("Vedic_777_Books/Final_10_Book_Magazine_Series/"):
            rank = 15
        elif p.startswith("GuruKulaDesam/Vedic_777_Books/Chapter_PDFs/"):
            rank = 16
        elif p.startswith("Diagrams/"):
            rank = 17
        elif p.startswith("Vedic_777_Books/output/"):
            rank = 25
        elif "_Archive" in p or "Sample" in p:
            rank = 40
        elif p.startswith("Downloads/"):
            rank = 50
        else:
            rank = 30
        return (0, rank, p)
    # Local SSD sources
    if src in ("local_smart_classroom_ncert", "local_smart_classroom_tnscert"):
        return (1, 10, p)
    if src == "local_28_shaiva_agamas" and "raw_pdfs/" in p:
        return (1, 11, p)
    return (2, 20, p)


# ---------------------------------------------------------------------------
# Quarantine / Draft / Variant Detection
# ---------------------------------------------------------------------------
PERSONAL_EXCLUDE_PATTERNS = [
    r"shobana_a_frontend_sql_resume",
    r"confirmationpage-\d+",
    r"sasha-jee-application",
    r"^receipt(-\d+)*\.pdf$",
    r"^profile\.pdf$",
    r"2d niche prompt for claude",
    r"^benefits_of_ur\.pdf$",
    r"^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}_sample\.pdf$",
]


def is_personal_or_non_curriculum(rec: dict[str, Any]) -> bool:
    low_name = rec["name"].lower()
    low_path = rec["rel_path"].lower()
    if "career_assistance/" in low_path:
        return True
    return any(re.search(pat, low_name) for pat in PERSONAL_EXCLUDE_PATTERNS)


def detect_variant_status(rec: dict[str, Any]) -> str:
    """Classify whether a PDF is canonical_active, bw_print_variant, archive_or_draft, or personal_quarantined."""
    if is_personal_or_non_curriculum(rec):
        return "personal_quarantined"
    p = rec["rel_path"]
    n = rec["name"]
    low_p = p.lower()
    low_n = n.lower()

    if "_archive_previous_versions" in low_p:
        return "archive_or_draft"
    if any(tok in low_p for tok in ("sample_review/", "samples_v22", "samples_v23", "samples_v25", "samples_v26", "qa_covers/")):
        return "archive_or_draft"
    if re.search(r"(_qa\.pdf|_qa_test\.pdf|^sample_|_proof\.pdf|_preview\.pdf|_v[2-6]\.pdf| \(\d+\)\.pdf)", low_n):
        return "archive_or_draft"
    if low_p.startswith("downloads/") and (
        low_n.startswith("grade") or low_n.startswith("sample_") or "final_15_book_k12_iyal_series" in low_p
    ):
        return "archive_or_draft"
    if "bw_print" in low_n or "homeprint_bw" in low_n or "/bw_print_editions/" in low_p:
        return "bw_print_variant"
    if low_p.startswith("vedic_777_books/grade_books/") and not low_n.endswith("_final.pdf"):
        return "archive_or_draft"
    if low_p.startswith("vedic_777_books/output/typst_magazine/"):
        # Canonical finals live in Final_15_Book / University_UG_PG_PhD / Final_10_Book.
        # Keep alternate-title Final books (Vidhiyiyal, Neriyiyal, Iraiyiyal, Araviyal, Ulaviyal, Thathuvaviyal, Grade06_Yogaviyal, Grade12_Gnanaviyal)
        # as archival companion editions, not broken drafts.
        if re.match(r"^grade(10|12|a)\.pdf$", low_n):
            return "archive_or_draft"
        if "_final.pdf" in low_n:
            return "archive_or_draft"
    return "canonical_active"


# ---------------------------------------------------------------------------
# Domain + Exact 18-Guru Mapping + Site Cross-Check
# ---------------------------------------------------------------------------
NCERT_PREFIX_TO_GURU = {
    "aejm": ("rishi-gauthamar", "NCERT Class 1 Mathematics (Joyful Mathematics)"),
    "bejm": ("rishi-gauthamar", "NCERT Class 2 Mathematics (Joyful Mathematics)"),
    "fecu": ("rishi-paraththuvasar", "NCERT Class 6 Science (Curiosity)"),
    "jemh": ("rishi-gauthamar", "NCERT Class 10 Mathematics"),
    "jesc": ("rishi-paraththuvasar", "NCERT Class 10 Science"),
    "jess": ("matha-vaishnavi", "NCERT Class 10 Social Science"),
    "jeff": ("matha-pirami", "NCERT Class 10 English (First Flight)"),
    "lemh": ("rishi-gauthamar", "NCERT Class 12 Mathematics"),
    "leph": ("rishi-aththiri", "NCERT Class 12 Physics"),
    "lech": ("rishi-kanadhar", "NCERT Class 12 Chemistry"),
    "lebo": ("matha-varahi", "NCERT Class 12 Biology"),
    "leec": ("rishi-kasyapar", "NCERT Class 12 Economics"),
    "lecs": ("rishi-visuvamiththirar", "NCERT Class 12 Computer Science"),
    "lefl": ("matha-pirami", "NCERT Class 12 English (Flamingo)"),
}

BOOK_SLUG_TO_GURU = {
    "anbiyal": "matha-pirami",
    "ezhuthiyal": "matha-pirami",
    "enniyal": "rishi-aryabhattar",
    "kanithaviyal": "rishi-aryabhattar",
    "sathakaviyal": "rishi-aryabhattar",
    "vinniyal": "rishi-aryabhattar",
    "panbiyal": "matha-indhirani",
    "gunaviyal": "matha-indhirani",
    "panpattiyal": "matha-indhirani",
    "kalaiyiyal": "matha-indhirani",
    "isaiyiyal": "matha-indhirani",
    "oviyaviyal": "matha-indhirani",
    "nadakaviyal": "matha-indhirani",
    "narthanaviyal": "matha-indhirani",
    "nattiyaviyal": "matha-indhirani",
    "keerthanaviyal": "matha-indhirani",
    "sirpaviyal": "matha-indhirani",
    "moorthiyiyal": "matha-indhirani",
    "manaiyiyal": "matha-indhirani",
    "agamaviyal": "matha-indhirani",
    "agamaviyal-28": "matha-indhirani",
    "kovil-agama-dharma": "matha-indhirani",
    "sengunthaviyal": "matha-indhirani",
    "oliyiyal-nada": "matha-indhirani",
    "oliyiyal-jyoti": "rishi-aththiri",
    "andaviyal": "rishi-aththiri",
    "boothaviyal": "rishi-kanadhar",
    "maruthuvayiyal": "matha-varahi",
    "unaviyal": "matha-varahi",
    "upavedaviyal": "matha-varahi",
    "poruliyal": "rishi-kautilyar",
    "atchiyiyal": "rishi-kautilyar",
    "ilakkanaviyal": "rishi-agaththiyar",
    "olai-chuvadiyiyal": "rishi-agaththiyar",
    "vedangaviyal": "rishi-agaththiyar",
    "agathiyiyal": "rishi-agaththiyar",
    "ilakkiyaviyal": "matha-pirami",
    "kaviyaviyal": "matha-pirami",
    "chintamaniyiyal": "matha-pirami",
    "ramayanaviyal": "matha-vaishnavi",
    "bharataviyal": "matha-vaishnavi",
    "itihasaviyal": "matha-vaishnavi",
    "puranaviyal": "matha-vaishnavi",
    "poorvikaviyal": "matha-vaishnavi",
    "thalapuranaviyal": "matha-vaishnavi",
    "theerthamiyal": "matha-vaishnavi",
    "ulaviyal": "matha-samundi",
    "purana-vasishthaviyal": "rishi-vasishtar",
    "gurugnanaviyal": "rishi-vasishtar",
    "upadesaviyal": "rishi-vasishtar",
    "vada-shastra": "rishi-gauthamar",
}

BOOK_NUM_TO_SLUG = {
    "A": "anbiyal",
    "B": "ezhuthiyal",
    "C": "enniyal",
    "1": "panbiyal",
    "2": "gunaviyal",
    "3": "kanmaviyal",
    "4": "thanmaviyal",
    "5": "andaviyal",
    "6": "bhakthiyiyal",
    "7": "vazhviyal",
    "8": "poruliyal",
    "9": "inbaviyal",
    "10": "meiyiyal",
    "11": "gnanaviyal",
    "12": "yogaviyal",
    "13": "sutraviyal",
    "14": "vedangaviyal",
    "15": "ramayanaviyal",
    "16": "bharataviyal",
    "17": "ilakkanaviyal",
    "18": "shastraviyal",
    "19": "veda-mantraviyal",
    "20": "agamaviyal",
    "21": "bhashyaviyal",
    "22": "upavedaviyal",
    "23": "purana-vasishthaviyal",
    "24": "madalaya-marabiyal",
    "25": "vada-shastra",
    "26": "olai-chuvadiyiyal",
    "27": "samarasa-sampradaya",
    "28": "kovil-agama-dharma",
}


def guru_for_book_slug(slug: str) -> str:
    s = slug.lower().replace("_", "-")
    if s in BOOK_SLUG_TO_GURU:
        return BOOK_SLUG_TO_GURU[s]
    for k, g in BOOK_SLUG_TO_GURU.items():
        if k.replace("-", "") in s.replace("-", ""):
            return g
    return "matha-mahesuwari"


def classify_pdf(rec: dict[str, Any], existing_books: set[str]) -> dict[str, Any]:
    p = rec["rel_path"]
    n = rec["name"]
    low_p = p.lower()
    low_n = n.lower()

    variant = detect_variant_status(rec)
    if variant == "personal_quarantined":
        return {
            "domain": "Personal / Private / Non-Curriculum (Quarantined)",
            "collection_id": "quarantined_personal_files",
            "guru_id": None,
            "secondary_guru_ids": [],
            "site_status": "exclude_from_site",
            "variant_status": variant,
            "site_match": None,
            "exclude_from_public": True,
        }

    # 1. Local NCERT PDFs
    if rec["source"] == "local_smart_classroom_ncert":
        pref = low_n[:4]
        guru, label = NCERT_PREFIX_TO_GURU.get(pref, ("rishi-vasishtar", "NCERT Textbook"))
        return {
            "domain": "NCERT / CBSE Textbooks & Classroom Scripts",
            "collection_id": "ncert_official_textbooks_local",
            "guru_id": guru,
            "secondary_guru_ids": [],
            "site_status": "enriches_existing_site",
            "variant_status": variant,
            "site_match": f"boards/cbse ({label})",
            "exclude_from_public": False,
        }

    # 2. Local TNSCERT Samacheer PDFs
    if rec["source"] == "local_smart_classroom_tnscert":
        if "maths" in low_n:
            guru = "rishi-gauthamar"
        elif "physics" in low_n:
            guru = "rishi-aththiri"
        elif "chemistry" in low_n:
            guru = "rishi-kanadhar"
        elif "biobotany" in low_n or "biozoology" in low_n:
            guru = "matha-varahi"
        elif "science" in low_n:
            guru = "rishi-paraththuvasar"
        elif "social" in low_n:
            guru = "matha-vaishnavi"
        elif "english" in low_n:
            guru = "matha-pirami"
        elif "accountancy" in low_n:
            guru = "rishi-jamadagni"
        elif "commerce" in low_n:
            guru = "rishi-kautilyar"
        elif "economics" in low_n:
            guru = "rishi-kasyapar"
        elif "_cs_" in low_n:
            guru = "rishi-visuvamiththirar"
        else:
            guru = "rishi-vasishtar"
        return {
            "domain": "TNSCERT Samacheer Textbooks",
            "collection_id": "tnscert_samacheer_textbooks_local",
            "guru_id": guru,
            "secondary_guru_ids": [],
            "site_status": "enriches_existing_site",
            "variant_status": variant,
            "site_match": "boards/tn_samacheer",
            "exclude_from_public": False,
        }

    # 3. Influenzian Smart Classroom CBSE Voiceover Scripts
    if low_p.startswith("influenzian/smart_classroom_library/"):
        if "00_master_cbse" in low_n:
            guru, sec = "rishi-vasishtar", ["matha-kaumari"]
        elif "01_science_and_evs" in low_n:
            guru, sec = "rishi-paraththuvasar", ["matha-varahi", "rishi-aththiri"]
        elif "mathematics" in low_p or "_maths_" in low_n:
            guru, sec = "rishi-gauthamar", []
        elif "evs" in low_p or "_evs_" in low_n:
            guru, sec = "matha-varahi", ["rishi-paraththuvasar"]
        elif "physics" in low_p or "_physics_" in low_n:
            guru, sec = "rishi-aththiri", []
        elif "science" in low_p or "_science_" in low_n:
            guru, sec = "rishi-paraththuvasar", []
        else:
            guru, sec = "rishi-vasishtar", []
        return {
            "domain": "NCERT / CBSE Textbooks & Classroom Scripts",
            "collection_id": "cbse_professor_lotus_voiceover_scripts",
            "guru_id": guru,
            "secondary_guru_ids": sec,
            "site_status": "unique_new_page_candidate",
            "variant_status": variant,
            "site_match": "boards/cbse (only 8 of 32 script PDFs ingested into catalog.json; no dedicated Classroom Scripts Hub)",
            "exclude_from_public": False,
        }

    # 4. 28 Shaiva Agamas (Drive + Local Raw Archival PDFs)
    if "28_shaiva_agamas/" in low_p:
        if "raw_pdfs/" in low_p or "00_compendium_the_saivagamas_arunachalam" in low_n:
            coll = "shaiva_agamas_25_archival_primary_volumes"
            sec = ["matha-mahesuwari", "rishi-agaththiyar"]
        elif "compiled_pdfs/" in low_p or "chapters/" in low_p:
            coll = "shaiva_agamas_5_translated_padas_and_chapters"
            sec = ["matha-mahesuwari"]
        elif "series_28_agamas_master/" in low_p:
            coll = "shaiva_agamas_28_master_compendium"
            sec = ["matha-mahesuwari"]
        else:
            coll = "shaiva_agamas_notebooklm_45_study_set"
            sec = ["matha-mahesuwari"]
        return {
            "domain": "28 Shaiva Agamas & Temple Agama Shastra",
            "collection_id": coll,
            "guru_id": "matha-indhirani",
            "secondary_guru_ids": sec,
            "site_status": "unique_new_page_candidate",
            "variant_status": variant,
            "site_match": "Only 1 summary book books/agamaviyal-28 exists; NO 28-Agama chapter reader or archival Sanskrit/Tamil Agama library",
            "exclude_from_public": False,
        }

    # 5. AI Agents 14 Classical Skill Book Collections (63 primary treatises)
    if "ai_agents_counseling_and_vedic_skills/books/" in low_p or rec["source"] == "local_ai_agents_books":
        if "01_counselor_l1_student_life_coach" in low_p:
            return {
                "domain": "Counseling / Psychology / Addiction / Student Coaching",
                "collection_id": "counseling_clinical_and_vedic_source_library",
                "guru_id": "matha-kaumari",
                "secondary_guru_ids": ["matha-samundi"],
                "site_status": "unique_new_page_candidate",
                "variant_status": variant,
                "site_match": "Powers ai.gurukuladesam.org only; no public Source Reference Reader on gurukuladesam.org",
                "exclude_from_public": False,
            }
        if "02_counselor_l2_life_counseling" in low_p or "03_counselor_l3_addiction_recovery" in low_p:
            return {
                "domain": "Counseling / Psychology / Addiction / Student Coaching",
                "collection_id": "counseling_clinical_and_vedic_source_library",
                "guru_id": "matha-samundi",
                "secondary_guru_ids": ["matha-varahi"] if "03_counselor" in low_p else ["matha-mahesuwari"],
                "site_status": "unique_new_page_candidate",
                "variant_status": variant,
                "site_match": "Includes NHSRC/NIMHANS MNS clinical manual + Sivananda psychology classics; no public reference page on gurukuladesam.org",
                "exclude_from_public": False,
            }
        if any(tag in low_p for tag in ("04_vedic_l1", "05_vedic_l2", "06_vedic_l3", "09_skill_adi_shankaracharya", "10_skill_brahma_sutras", "11_skill_ashtavakra_avadhuta_gita")):
            return {
                "domain": "Vedic Scriptures / Upanishads / Gita / Brahma Sutras",
                "collection_id": "primary_vedanta_prasthanatraya_source_library",
                "guru_id": "matha-mahesuwari",
                "secondary_guru_ids": ["rishi-vasishtar"],
                "site_status": "unique_new_page_candidate",
                "variant_status": variant,
                "site_match": "Primary classics (Shankara Prakaranas, Brahma Sutras, Ashtavakra/Avadhuta Gita, Secret of the Veda, Patanjali Yoga); no public source-text reader on gurukuladesam.org",
                "exclude_from_public": False,
            }
        if "12_skill_yoga_vasishtha" in low_p:
            return {
                "domain": "Vedic Scriptures / Upanishads / Gita / Brahma Sutras",
                "collection_id": "primary_vedanta_prasthanatraya_source_library",
                "guru_id": "rishi-vasishtar",
                "secondary_guru_ids": ["matha-mahesuwari"],
                "site_status": "unique_new_page_candidate",
                "variant_status": variant,
                "site_match": "Laghu Yoga Vasishtha (Adyar & Narayanaswami Aiyer primary texts); no primary-text reader on gurukuladesam.org",
                "exclude_from_public": False,
            }
        if "07_skill_thirukkural" in low_p:
            return {
                "domain": "Tamil Classics / Thirukkural / Nayanar / Devotional",
                "collection_id": "thirukkural_3edition_and_tamil_devotional_classics",
                "guru_id": "matha-pirami",
                "secondary_guru_ids": ["rishi-agaththiyar", "matha-indhirani"],
                "site_status": "unique_new_page_candidate",
                "variant_status": variant,
                "site_match": "3 complete Thirukkural editions (Drew-Lazarus, G.U. Pope, Project Madurai); no dedicated 1,330 Kural comparative study page on gurukuladesam.org",
                "exclude_from_public": False,
            }
        if "08_skill_chanakya_vidura_niti" in low_p:
            return {
                "domain": "Arthashastra / Governance / Niti / Ethics",
                "collection_id": "kautilya_arthashastra_and_chanakya_niti_portal",
                "guru_id": "rishi-kautilyar",
                "secondary_guru_ids": ["rishi-kasyapar", "matha-vaishnavi"],
                "site_status": "unique_new_page_candidate",
                "variant_status": variant,
                "site_match": "Kautilya Arthashastra (Shamasastry 1915) + Chanakya Niti; zero dedicated Arthashastra/Niti portal on gurukuladesam.org",
                "exclude_from_public": False,
            }
        if "13_skill_itihasa_dharma" in low_p:
            return {
                "domain": "Tamil Classics / Thirukkural / Nayanar / Devotional",
                "collection_id": "itihasa_yaksha_prashna_and_63_nayanar_anthology",
                "guru_id": "matha-vaishnavi",
                "secondary_guru_ids": ["matha-mahesuwari", "matha-indhirani"],
                "site_status": "unique_new_page_candidate",
                "variant_status": variant,
                "site_match": "Yaksha Prashna (2 editions), 63 Nayanar Saints, Uddhava Gita, Essence of Ramayana, Parables; no dedicated anthology page on gurukuladesam.org",
                "exclude_from_public": False,
            }
        if "14_skill_ayurveda_sattvavajaya" in low_p:
            return {
                "domain": "Ayurveda / Siddha / Yoga / Pranayama",
                "collection_id": "ayurveda_charaka_samhita_and_pranayama_library",
                "guru_id": "matha-varahi",
                "secondary_guru_ids": ["matha-samundi"],
                "site_status": "unique_new_page_candidate",
                "variant_status": variant,
                "site_match": "Charaka Samhita Sutrasthanam + Practice of Ayurveda + Science of Pranayama; no dedicated primary-text Ayurveda/Pranayama reader on gurukuladesam.org",
                "exclude_from_public": False,
            }

    # 6. Diagrams & Illuminated Scroll Atlases
    if "satya_yuga_earth_kingdom_hierarchy" in low_n:
        return {
            "domain": "Illuminated Scroll Atlases & Cosmology Diagrams",
            "collection_id": "satya_yuga_earth_kingdom_hierarchy_atlas",
            "guru_id": "matha-vaishnavi",
            "secondary_guru_ids": ["rishi-vasishtar", "matha-indhirani"],
            "site_status": "unique_new_page_candidate",
            "variant_status": variant,
            "site_match": "83rd Scroll Atlas PDF (4 variants in Diagrams/) with NO dedicated page in /books/ (only 82 books exist)",
            "exclude_from_public": False,
        }
    if "scroll_atlases" in low_p or rec["source"] == "local_site_scroll_atlases":
        m = re.match(r"book_[^_]+_(.+)\.pdf$", low_n)
        slug = m.group(1) if m else ""
        return {
            "domain": "Illuminated Scroll Atlases & Cosmology Diagrams",
            "collection_id": "gkd_82_books_illuminated_scroll_atlases",
            "guru_id": guru_for_book_slug(slug),
            "secondary_guru_ids": ["matha-indhirani"],
            "site_status": "enriches_existing_site",
            "variant_status": variant,
            "site_match": f"books/{slug}" if slug in existing_books else "data/scroll_atlases.json",
            "exclude_from_public": False,
        }

    # 7. Downloads standalone gems (devotional texts + CBSE 2027 circulars)
    if low_p.startswith("downloads/"):
        if "thirumurukarupaddai" in low_n or "vishnusahasranama" in low_n:
            return {
                "domain": "Tamil Classics / Thirukkural / Nayanar / Devotional",
                "collection_id": "thirukkural_3edition_and_tamil_devotional_classics",
                "guru_id": "matha-pirami" if "thirumurukarupaddai" in low_n else "matha-indhirani",
                "secondary_guru_ids": ["matha-indhirani", "matha-mahesuwari"],
                "site_status": "unique_new_page_candidate",
                "variant_status": variant,
                "site_match": "Standalone classical devotional PDFs (Thirumurugatrupadai & Vishnu Sahasranama) not on gurukuladesam.org",
                "exclude_from_public": False,
            }
        if "kamakoti-pradeepam" in low_n:
            return {
                "domain": "Vedic Scriptures / Upanishads / Gita / Brahma Sutras",
                "collection_id": "sri_kamakoti_pradeepam_periodicals",
                "guru_id": "matha-mahesuwari",
                "secondary_guru_ids": ["matha-indhirani"],
                "site_status": "unique_new_page_candidate",
                "variant_status": variant,
                "site_match": "Sri Kamakoti Pradeepam spiritual periodicals (May 2025 & Aug 2026); not on gurukuladesam.org",
                "exclude_from_public": False,
            }
        if "datesheet_classx" in low_n or "marks_bifurcation" in low_n:
            return {
                "domain": "NCERT / CBSE Textbooks & Classroom Scripts",
                "collection_id": "cbse_2027_board_exam_circulars",
                "guru_id": "matha-kaumari",
                "secondary_guru_ids": ["rishi-vasishtar"],
                "site_status": "unique_new_page_candidate",
                "variant_status": variant,
                "site_match": "Official CBSE 2026-2027 Class X/XII Datesheet & Marks Bifurcation; no live CBSE 2027 Exam Circulars page on gurukuladesam.org",
                "exclude_from_public": False,
            }

    # 8. Guru Kula Desam K-12 & University Textbooks (Chapter PDFs, Iyal Series, UG/PG/PhD, Magazine Series)
    if "vedic_777_books/" in low_p or low_p.startswith("downloads/"):
        # Chapter PDFs (Book_1..28, Book_A..C)
        m_ch = re.search(r"chapter_pdfs/book_([0-9]+|[abc])/", low_p)
        if m_ch:
            bkey = m_ch.group(1).upper()
            slug = BOOK_NUM_TO_SLUG.get(bkey, "")
            return {
                "domain": "Guru Kula Desam K-12 & University Textbooks (Iyal / Magazine / Chapter PDFs)",
                "collection_id": "gkd_31_books_chapter_pdfs",
                "guru_id": guru_for_book_slug(slug),
                "secondary_guru_ids": [],
                "site_status": "enriches_existing_site",
                "variant_status": variant,
                "site_match": f"books/{slug} + data/chapter_pdfs.json",
                "exclude_from_public": False,
            }

        # 10-Book Magazine Series (companion visual magazine editions)
        if "final_10_book_magazine_series/" in low_p or "magazine_final" in low_n or "flagship_textbooks_pod" in low_n or "book1_virtues_" in low_n:
            guru = "matha-indhirani" if any(k in low_n for k in ("virtue", "vice", "arumbu", "mottu")) else (
                "rishi-aryabhattar" if "numbers" in low_n or "malar_kondrai" in low_n else (
                    "rishi-aththiri" if "universe" in low_n else "matha-mahesuwari"
                )
            )
            return {
                "domain": "Guru Kula Desam K-12 & University Textbooks (Iyal / Magazine / Chapter PDFs)",
                "collection_id": "gkd_10_book_illustrated_magazine_series",
                "guru_id": guru,
                "secondary_guru_ids": ["matha-pirami"],
                "site_status": "unique_new_page_candidate",
                "variant_status": variant,
                "site_match": "10-Book Illustrated Magazine Series (Pre-KG Arumbu/Mottu/Malar + Grades 1-7 Virtues..Liberation); no dedicated Magazine Rack page on gurukuladesam.org",
                "exclude_from_public": False,
            }

        # Extract book slug from filename (e.g. Grade01_Panbiyal_Final.pdf, UG03_Book15_Ramayanaviyal_Final.pdf)
        slug_match = re.search(r"(?:grade(?:[0-9]{2}|[abc])|ug\d+_book\d+|pg\d+_book\d+|phd\d+_book\d+)_([a-z]+)", low_n)
        slug = slug_match.group(1) if slug_match else ""
        # Check if it's an alternate-title historical edition (e.g. Vidhiyiyal, Neriyiyal, Iraiyiyal, Araviyal, Ulaviyal, Thathuvaviyal)
        alt_titles = {"vidhiyiyal", "neriyiyal", "iraiyiyal", "araviyal", "ulaviyal", "thathuvaviyal"}
        matched_book = next((b for b in existing_books if b.replace("-", "") == slug), None)
        return {
            "domain": "Guru Kula Desam K-12 & University Textbooks (Iyal / Magazine / Chapter PDFs)",
            "collection_id": (
                "gkd_alternate_iyal_archive_editions"
                if slug in alt_titles
                else "gkd_31_textbooks_full_color_and_bw_editions"
            ),
            "guru_id": guru_for_book_slug(matched_book or slug),
            "secondary_guru_ids": [],
            "site_status": "enriches_existing_site",
            "variant_status": variant,
            "site_match": f"books/{matched_book}" if matched_book else "books/ (31-book core K-12 + University series)",
            "exclude_from_public": False,
        }

    return {
        "domain": "Other / Unclassified",
        "collection_id": "other_unclassified",
        "guru_id": "rishi-vasishtar",
        "secondary_guru_ids": [],
        "site_status": "enriches_existing_site",
        "variant_status": variant,
        "site_match": None,
        "exclude_from_public": False,
    }


# ---------------------------------------------------------------------------
# Curated Metadata for Unique New Page Collections
# ---------------------------------------------------------------------------
COLLECTION_DESCRIPTIONS = {
    "shaiva_agamas_28_master_compendium": {
        "title": "28 Shaiva Agamas Master Compendium",
        "proposed_route": "/agamas/",
        "priority_rank": 1,
        "rationale": "All 28 canonical Shaiva Agamas (Kamika through Vatula) already exist as structured master PDFs in Drive (`Series_28_Agamas_Master`), whereas gurukuladesam.org only has a single summary book (`books/agamaviyal-28`).",
    },
    "shaiva_agamas_5_translated_padas_and_chapters": {
        "title": "5 Translated Shaiva Agama Padas & 61 Chapter Readers (Kamika, Raurava, Mrugendra, Sarvajnanottara)",
        "proposed_route": "/agamas/reader/",
        "priority_rank": 2,
        "rationale": "Complete English chapter-by-chapter translations of Kamika Purva/Uttara, Raurava Vidya Pada, Mrugendra Vidya Pada, and Sarvajnanottara Agama (66 PDFs) ready for interactive chapter pages and Guru RAG.",
    },
    "shaiva_agamas_25_archival_primary_volumes": {
        "title": "25 Archival Primary Agama Volumes & Agama Kosa (Sanskrit / Tamil / IFP — Local SSD Vault)",
        "proposed_route": "/agamas/archive/",
        "priority_rank": 3,
        "rationale": "1.8 GB of primary-source Agama Kosa Vol 1–2, Tamil Kriya/Jnana Padas, IFP editions, and original Sanskrit Moolas currently stored ONLY on local SSD (`/home/shishyan/GuruKulaDesam_Local/28_Shaiva_Agamas/raw_pdfs/`) — not yet synced to Drive or published on the site.",
    },
    "primary_vedanta_prasthanatraya_source_library": {
        "title": "Primary Vedanta & Prasthanatraya Source Library (Adi Shankaracharya, Brahma Sutras, Ashtavakra/Avadhuta Gita, Yoga Vasishtha, Patanjali & Secret of the Veda)",
        "proposed_route": "/library/classics/",
        "priority_rank": 4,
        "rationale": "27 landmark primary treatises powering `ai.gurukuladesam.org` skills (Shankara's 5 Prakaranas, Sivananda & Vireswarananda Brahma Sutras, Ashtavakra & Avadhuta Gita, Narada Bhakti Sutras, Laghu Yoga Vasishtha, Vivekananda Raja Yoga, Sri Aurobindo's Secret of the Veda) have zero public source-text study pages on `gurukuladesam.org`.",
    },
    "counseling_clinical_and_vedic_source_library": {
        "title": "Clinical + Vedic Counseling & Recovery Reference Hub (NHSRC/NIMHANS MNS Manual + Sivananda/Vivekananda)",
        "proposed_route": "/counseling/references/",
        "priority_rank": 5,
        "rationale": "19 authoritative source texts — including the clinical NHSRC/NIMHANS Mental, Neurological & Substance Use Care Manual, Vivekananda's *My Idea of Education*, and 17 Sivananda behavioral/mind-mastery manuals — currently invisible to `gurukuladesam.org` visitors.",
    },
    "cbse_professor_lotus_voiceover_scripts": {
        "title": "Professor Lotus CBSE Classes 1–12 Live Voiceover Scripts & Classroom Script Library",
        "proposed_route": "/classroom/scripts/",
        "priority_rank": 6,
        "rationale": "32 unique CBSE Classes 1–12 live voiceover script PDFs (including 2 master compendiums across Maths, EVS, Science & Physics), of which `data/boards/catalog.json` has only ingested 8 so far (`ingestedCbseScripts: 8`).",
    },
    "kautilya_arthashastra_and_chanakya_niti_portal": {
        "title": "Kautilya's Arthashastra & Chanakya Niti — Dharmic Statecraft, Economics & Strategy Portal",
        "proposed_route": "/library/arthashastra/",
        "priority_rank": 7,
        "rationale": "Shamasastry's 1915 *Kautilya Arthashastra* and Satya Vrat Shastri's *Chanakya Niti* (89 MB) have no dedicated primary-source portal on `gurukuladesam.org` — natural anchor for `rishi-kautilyar` and `rishi-kasyapar`.",
    },
    "itihasa_yaksha_prashna_and_63_nayanar_anthology": {
        "title": "Itihasa Dharma, Yaksha Prashna & 63 Nayanar Saints Primary Anthology",
        "proposed_route": "/library/itihasa-saints/",
        "priority_rank": 8,
        "rationale": "7 primary treatises including 2 editions of *Yaksha Prashna* (BVB & KBISE), *Sixty-Three Nayanar Saints*, *Lord Krishna Lilas & Uddhava Gita*, *Lord Siva & His Worship*, and *Essence of Ramayana*.",
    },
    "thirukkural_3edition_and_tamil_devotional_classics": {
        "title": "Thirukkural 3-Edition Comparative Reader + Thirumurugatrupadai & Vishnu Sahasranama",
        "proposed_route": "/library/thirukkural/",
        "priority_rank": 9,
        "rationale": "Drew-Lazarus, G.U. Pope, and Project Madurai complete Thirukkural PDFs plus *Thirumurugatrupadai* and *Vishnu Sahasranama* — zero dedicated 1,330 Kural comparative reader on `gurukuladesam.org` yet.",
    },
    "ayurveda_charaka_samhita_and_pranayama_library": {
        "title": "Ayurveda, Charaka Samhita & Science of Pranayama Primary Library",
        "proposed_route": "/library/ayurveda-pranayama/",
        "priority_rank": 10,
        "rationale": "*Charaka Samhita Sutrasthanam* and *Practice of Ayurveda* (plus *Science of Pranayama* and *Karma & Disease*, deduplicated under Counseling L3 where identical MD5 copies also live) — natural primary-text anchor for `matha-varahi`.",
    },
    "gkd_10_book_illustrated_magazine_series": {
        "title": "Guru Kula Desam 10-Book Illustrated Magazine Rack (Pre-KG Arumbu/Mottu/Malar + Grades 1–7)",
        "proposed_route": "/magazines/",
        "priority_rank": 11,
        "rationale": "10 completed high-resolution Typst Magazine Editions (`Final_10_Book_Magazine_Series`) plus POD Flagship editions — distinct illustrated magazine format not exposed as its own rack on `gurukuladesam.org`.",
    },
    "shaiva_agamas_notebooklm_45_study_set": {
        "title": "Shaiva Agamas 45-File Curated Study & Audio-Briefing Set (+ Arunachalam Compendium)",
        "proposed_route": "/agamas/study-pack/",
        "priority_rank": 12,
        "rationale": "45 upload-ready curated Agama briefs (including M. Arunachalam's *The Saivagamas* compendium) ideal for instant NotebookLM / Guru study downloads.",
    },
    "satya_yuga_earth_kingdom_hierarchy_atlas": {
        "title": "Satya Yuga Earth Kingdom Hierarchy — Interactive Cosmology & Yuga Atlas",
        "proposed_route": "/atlases/satya-yuga-hierarchy/",
        "priority_rank": 13,
        "rationale": "The 83rd Scroll Atlas PDF (4 light/dark/scroll variants in `Diagrams/`) — no matching page exists in `/books/` (82 books).",
    },
    "cbse_2027_board_exam_circulars": {
        "title": "CBSE 2027 Board Exam Datesheet & Marks Bifurcation Command Center",
        "proposed_route": "/boards/cbse/2027-exams/",
        "priority_rank": 14,
        "rationale": "Official CBSE Class X & XII 2027 Datesheet and Marks Bifurcation PDFs found in Drive — directly actionable for students & parents via `matha-kaumari`.",
    },
    "sri_kamakoti_pradeepam_periodicals": {
        "title": "Sri Kamakoti Pradeepam Spiritual Periodicals Archive",
        "proposed_route": "/library/periodicals/",
        "priority_rank": 15,
        "rationale": "2 Kanchi Matha *Sri Kamakoti Pradeepam* issues (May 2025 & Aug 2026) found in Drive.",
    },
}


def main() -> None:
    parser = argparse.ArgumentParser(description="Catalog and gap-analyze Google Drive + local SSD PDFs for Guru Kula Desam.")
    parser.add_argument("--refresh-gdrive", action="store_true", help="Re-run rclone lsjson instead of using cached raw_gdrive_pdfs.json")
    parser.add_argument("--cache", type=Path, default=DEFAULT_RAW_CACHE)
    parser.add_argument("--manifest-out", type=Path, default=DEFAULT_MANIFEST_OUT)
    parser.add_argument("--report-out", type=Path, default=DEFAULT_REPORT_OUT)
    args = parser.parse_args()

    # Load official 18-Guru registry
    registry = json.loads(GURU_REGISTRY_PATH.read_text(encoding="utf-8"))
    guru_meta = {g["id"]: g for g in registry["gurus"]}
    valid_guru_ids = set(guru_meta.keys())
    assert len(valid_guru_ids) == 18, f"Expected 18 Gurus, found {len(valid_guru_ids)}"

    # Load existing site footprint
    boards_catalog = json.loads(BOARDS_CATALOG_PATH.read_text(encoding="utf-8"))
    library_index = json.loads(LIBRARY_INDEX_PATH.read_text(encoding="utf-8"))
    chapter_pdfs = json.loads(CHAPTER_PDFS_PATH.read_text(encoding="utf-8"))
    existing_books = {d.name for d in BOOKS_DIR.iterdir() if d.is_dir()}
    existing_courses = {d.name for d in COURSES_DIR.iterdir() if d.is_dir()}

    # Collect metadata (ZERO HDD)
    gdrive_records = load_gdrive_metadata(args.cache, refresh=args.refresh_gdrive)
    local_records = load_local_ssd_metadata()
    all_raw = gdrive_records + local_records

    # Deduplicate by MD5 (fallback: normalized_filename + size)
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for rec in all_raw:
        key = f"md5:{rec['md5']}" if rec["md5"] else f"ns:{normalize_filename(rec['name'])}|{rec['size']}"
        groups[key].append(rec)

    deduped_records: list[dict[str, Any]] = []
    exact_duplicates_removed = 0
    for key, members in groups.items():
        members_sorted = sorted(members, key=path_priority)
        canonical = dict(members_sorted[0])
        dups = [m["remote_path"] for m in members_sorted[1:]]
        exact_duplicates_removed += len(dups)
        cls = classify_pdf(canonical, existing_books)
        if cls["guru_id"] is not None:
            assert cls["guru_id"] in valid_guru_ids, f"Invalid guru_id: {cls['guru_id']}"
        for sg in cls["secondary_guru_ids"]:
            assert sg in valid_guru_ids, f"Invalid secondary guru_id: {sg}"

        entry = {
            "dedup_key": key,
            "source": canonical["source"],
            "remote_path": canonical["remote_path"],
            "rel_path": canonical["rel_path"],
            "name": canonical["name"],
            "size_bytes": canonical["size"],
            "size_mb": round(canonical["size"] / (1024 * 1024), 3),
            "mod_time": canonical["mod_time"],
            "md5": canonical["md5"],
            "gdrive_id": canonical["gdrive_id"],
            "top_folder": canonical["top_folder"],
            "second_folder": canonical["second_folder"],
            "duplicate_count": len(dups),
            "duplicate_paths": dups,
            **cls,
        }
        deduped_records.append(entry)

    deduped_records.sort(key=lambda r: (r["exclude_from_public"], r["site_status"] != "unique_new_page_candidate", r["domain"], r["rel_path"]))

    # Write full manifest JSONL (for Agent 3's 7-account Colab sharder)
    args.manifest_out.parent.mkdir(parents=True, exist_ok=True)
    with args.manifest_out.open("w", encoding="utf-8") as mf:
        for row in deduped_records:
            mf.write(json.dumps(row, ensure_ascii=False) + "\n")

    # Aggregate statistics for compact report
    gdrive_top_folders = Counter(r["top_folder"] for r in gdrive_records)
    gdrive_second_folders = Counter(r["second_folder"] for r in gdrive_records)
    gdrive_top_sizes = defaultdict(int)
    for r in gdrive_records:
        gdrive_top_sizes[r["top_folder"]] += r["size"]

    local_by_source = Counter(r["source"] for r in local_records)
    local_sizes = defaultdict(int)
    for r in local_records:
        local_sizes[r["source"]] += r["size"]

    variant_counts = Counter(r["variant_status"] for r in deduped_records)
    site_status_counts = Counter(r["site_status"] for r in deduped_records)
    site_status_active_counts = Counter(
        r["site_status"] for r in deduped_records if r["variant_status"] == "canonical_active"
    )

    # Category / Domain breakdown
    domain_stats: dict[str, dict[str, Any]] = {}
    for r in deduped_records:
        dom = r["domain"]
        st = domain_stats.setdefault(
            dom,
            {
                "unique_pdfs": 0,
                "canonical_active_pdfs": 0,
                "bw_or_draft_pdfs": 0,
                "total_mb": 0.0,
                "unique_new_page_candidate_pdfs": 0,
                "enriches_existing_site_pdfs": 0,
                "primary_gurus": Counter(),
                "sample_files": [],
            },
        )
        st["unique_pdfs"] += 1
        if r["variant_status"] == "canonical_active":
            st["canonical_active_pdfs"] += 1
        elif r["variant_status"] in ("bw_print_variant", "archive_or_draft"):
            st["bw_or_draft_pdfs"] += 1
        st["total_mb"] = round(st["total_mb"] + r["size_mb"], 2)
        if r["site_status"] == "unique_new_page_candidate":
            st["unique_new_page_candidate_pdfs"] += 1
        elif r["site_status"] == "enriches_existing_site":
            st["enriches_existing_site_pdfs"] += 1
        if r["guru_id"]:
            st["primary_gurus"][r["guru_id"]] += 1
        if len(st["sample_files"]) < 5 and r["variant_status"] == "canonical_active":
            st["sample_files"].append(r["name"])

    domain_breakdown = []
    for dom, st in sorted(domain_stats.items(), key=lambda kv: (-kv[1]["canonical_active_pdfs"], -kv[1]["unique_pdfs"])):
        domain_breakdown.append(
            {
                "domain": dom,
                "unique_pdfs": st["unique_pdfs"],
                "canonical_active_pdfs": st["canonical_active_pdfs"],
                "bw_or_draft_pdfs": st["bw_or_draft_pdfs"],
                "total_mb": st["total_mb"],
                "unique_new_page_candidate_pdfs": st["unique_new_page_candidate_pdfs"],
                "enriches_existing_site_pdfs": st["enriches_existing_site_pdfs"],
                "primary_gurus": dict(st["primary_gurus"].most_common()),
                "sample_files": st["sample_files"],
            }
        )

    # Exact 18-Guru distribution
    guru_dist: dict[str, dict[str, Any]] = {}
    for gid in sorted(valid_guru_ids):
        gm = guru_meta[gid]
        guru_dist[gid] = {
            "guru_id": gid,
            "name_en": gm["name"]["en"] if isinstance(gm.get("name"), dict) else gm.get("name", gid),
            "role": gm.get("role", ""),
            "primary_unique_pdfs": 0,
            "primary_canonical_active_pdfs": 0,
            "primary_new_page_candidate_pdfs": 0,
            "secondary_mentions": 0,
            "total_mb": 0.0,
            "top_domains": Counter(),
            "sample_canonical_pdfs": [],
        }

    for r in deduped_records:
        gid = r["guru_id"]
        if gid and gid in guru_dist:
            gd = guru_dist[gid]
            gd["primary_unique_pdfs"] += 1
            gd["total_mb"] = round(gd["total_mb"] + r["size_mb"], 2)
            gd["top_domains"][r["domain"]] += 1
            if r["variant_status"] == "canonical_active":
                gd["primary_canonical_active_pdfs"] += 1
                if len(gd["sample_canonical_pdfs"]) < 5:
                    gd["sample_canonical_pdfs"].append(r["name"])
            if r["site_status"] == "unique_new_page_candidate" and r["variant_status"] == "canonical_active":
                gd["primary_new_page_candidate_pdfs"] += 1
        for sg in r["secondary_guru_ids"]:
            if sg in guru_dist:
                guru_dist[sg]["secondary_mentions"] += 1

    guru_distribution_list = []
    for gid, gd in sorted(guru_dist.items(), key=lambda kv: (-kv[1]["primary_canonical_active_pdfs"], -kv[1]["primary_unique_pdfs"])):
        gd["top_domains"] = dict(gd["top_domains"].most_common(4))
        guru_distribution_list.append(gd)

    # Ranked Unique New Page Collections
    coll_buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in deduped_records:
        if r["site_status"] == "unique_new_page_candidate" and r["variant_status"] == "canonical_active":
            coll_buckets[r["collection_id"]].append(r)

    unique_collections = []
    for cid, items in coll_buckets.items():
        meta = COLLECTION_DESCRIPTIONS.get(
            cid,
            {"title": cid, "proposed_route": f"/library/{cid}/", "priority_rank": 99, "rationale": ""},
        )
        gurus = Counter(i["guru_id"] for i in items if i["guru_id"])
        sources = Counter(i["source"] for i in items)
        unique_collections.append(
            {
                "priority_rank": meta["priority_rank"],
                "collection_id": cid,
                "title": meta["title"],
                "proposed_route": meta["proposed_route"],
                "site_status": "unique_new_page_candidate",
                "canonical_pdf_count": len(items),
                "total_mb": round(sum(i["size_mb"] for i in items), 2),
                "sources": dict(sources),
                "primary_gurus": dict(gurus.most_common()),
                "rationale": meta["rationale"],
                "sample_files": [i["name"] for i in items[:10]],
                "sample_paths": [i["remote_path"] for i in items[:5]],
            }
        )
    unique_collections.sort(key=lambda c: (c["priority_rank"], -c["canonical_pdf_count"]))

    # Enriches-existing-site clusters summary
    enrich_buckets: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for r in deduped_records:
        if r["site_status"] == "enriches_existing_site" and r["variant_status"] == "canonical_active":
            enrich_buckets[r["collection_id"]].append(r)
    enriches_existing_clusters = [
        {
            "collection_id": cid,
            "canonical_pdf_count": len(items),
            "total_mb": round(sum(i["size_mb"] for i in items), 2),
            "sources": dict(Counter(i["source"] for i in items)),
            "primary_gurus": dict(Counter(i["guru_id"] for i in items if i["guru_id"]).most_common(6)),
            "site_match_sample": items[0]["site_match"],
            "sample_files": [i["name"] for i in items[:6]],
        }
        for cid, items in sorted(enrich_buckets.items(), key=lambda kv: -len(kv[1]))
    ]

    # Quarantined personal files list (names only, flagged so Agent 3 skips them)
    quarantined_files = [
        {"name": r["name"], "remote_path": r["remote_path"], "size_mb": r["size_mb"]}
        for r in deduped_records
        if r["exclude_from_public"]
    ]

    report = {
        "schema_version": "1.0.0",
        "generated_at": dt.datetime.now(tz=dt.timezone.utc).isoformat(),
        "zero_hdd_verified": True,
        "rclone_remotes": ["gdrive:"],
        "gdrive_mount_info": {
            "mount_path": "/home/shishyan/GoogleDrive_GuruKulaDesam",
            "mount_type": "fuse.rclone (direct mirror of gdrive:)",
            "scan_method": "rclone lsjson -R --fast-list --files-only --hash --no-mimetype gdrive: (metadata-only, zero downloads)",
        },
        "full_manifest_jsonl": str(args.manifest_out),
        "totals": {
            "gdrive_raw_pdfs": len(gdrive_records),
            "gdrive_raw_gb": round(sum(r["size"] for r in gdrive_records) / (1024**3), 2),
            "local_ssd_raw_pdfs": len(local_records),
            "local_ssd_raw_gb": round(sum(r["size"] for r in local_records) / (1024**3), 2),
            "combined_raw_pdfs": len(all_raw),
            "exact_duplicates_removed": exact_duplicates_removed,
            "unique_pdfs_by_md5": len(deduped_records),
            "unique_total_gb": round(sum(r["size_bytes"] for r in deduped_records) / (1024**3), 2),
            "canonical_active_pdfs": variant_counts["canonical_active"],
            "bw_print_variants": variant_counts["bw_print_variant"],
            "archive_or_draft_variants": variant_counts["archive_or_draft"],
            "personal_quarantined_excluded": variant_counts["personal_quarantined"],
            "canonical_unique_new_page_candidates": site_status_active_counts["unique_new_page_candidate"],
            "canonical_enriches_existing_site": site_status_active_counts["enriches_existing_site"],
            "all_unique_by_site_status": dict(site_status_counts),
        },
        "existing_site_baseline": {
            "domain": "https://gurukuladesam.org",
            "boards_catalog_version": boards_catalog.get("version"),
            "total_boards": boards_catalog.get("totalBoards"),
            "total_board_subjects": boards_catalog.get("totalSubjects"),
            "total_board_chapters": boards_catalog.get("totalChapters"),
            "ingested_blueprints": boards_catalog.get("ingestedBlueprints"),
            "ingested_pdf_excerpts": boards_catalog.get("ingestedPdfExcerpts"),
            "ingested_cbse_scripts": boards_catalog.get("ingestedCbseScripts"),
            "existing_books_pages": len(existing_books),
            "library_index_books": len(library_index),
            "chapter_pdf_books_indexed": len(chapter_pdfs),
            "existing_courses_pages": len(existing_courses),
            "guru_council_count": len(valid_guru_ids),
        },
        "gdrive_top_folders": [
            {
                "folder": k,
                "raw_pdf_count": v,
                "total_gb": round(gdrive_top_sizes[k] / (1024**3), 2),
            }
            for k, v in gdrive_top_folders.most_common()
        ],
        "gdrive_second_level_folders_top25": [
            {"folder": k, "raw_pdf_count": v} for k, v in gdrive_second_folders.most_common(25)
        ],
        "local_ssd_curriculum_sources": [
            {
                "source": k,
                "raw_pdf_count": v,
                "total_mb": round(local_sizes[k] / (1024 * 1024), 2),
            }
            for k, v in local_by_source.most_common()
        ],
        "domain_breakdown": domain_breakdown,
        "guru_distribution_18_council": guru_distribution_list,
        "unique_new_page_collections_ranked": unique_collections,
        "enriches_existing_site_clusters": enriches_existing_clusters,
        "quarantined_personal_files": quarantined_files,
    }

    args.report_out.parent.mkdir(parents=True, exist_ok=True)
    report_json = json.dumps(report, indent=2, ensure_ascii=False)
    args.report_out.write_text(report_json + "\n", encoding="utf-8")

    report_kb = len(report_json.encode("utf-8")) / 1024
    print(f"Wrote compact report: {args.report_out} ({report_kb:.1f} KB)")
    print(f"Wrote full manifest : {args.manifest_out} ({len(deduped_records)} unique records)")
    print(
        f"Totals: gdrive_raw={len(gdrive_records)}, local_ssd_raw={len(local_records)}, "
        f"exact_dups_removed={exact_duplicates_removed}, unique_md5={len(deduped_records)}, "
        f"canonical_active={variant_counts['canonical_active']}, "
        f"new_page_candidates={site_status_active_counts['unique_new_page_candidate']}, "
        f"enriches_existing={site_status_active_counts['enriches_existing_site']}, "
        f"quarantined={variant_counts['personal_quarantined']}"
    )


if __name__ == "__main__":
    main()
