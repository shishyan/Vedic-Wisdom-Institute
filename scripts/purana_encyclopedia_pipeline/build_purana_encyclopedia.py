#!/usr/bin/env python3
"""
Guru Kula Desam — Unlimited-Shard Multi-Source Purana & Itihasa Compiler (Books 211–234)

Compiles Agent 2's 4 canonical data modules:
  - epics_part1_vaishnava_puranas.py      (Books 211–216)
  - epics_part2_brahma_puranas.py         (Books 217–222)
  - epics_part3_shaiva_puranas.py         (Books 223–228)
  - epics_part4_itihasas_grand_puranas.py (Books 229–234)

Combined with verified public-domain multi-source provenance from:
  - data/puranas/sources_registry.json (Archive.org + 3,053 Drive Notebooks + WisdomLib/Sacred-Texts/Project Madurai)

Produces ZERO-PAGE-LIMIT, instant-load (<200ms) architecture:
  1. data/puranas/<slug>/manifest.json + lazy per-chapter shards ch_001.json .. ch_NNN.json
     (preserves any Colab-expanded extended_episodes / extended_shards idempotently!)
  2. data/puranas/catalog.json & data/puranas/story_search_index.json (instant search across 1,200+ stories)
  3. data/books/book<key>.json (complete 25-key lesson schema supporting ALL canonical chapters, never capped at 7!)
  4. data/chapter_infographics/book_<key>.json + index registration
  5. 4-language Illuminated Scroll Atlas (data/diagrams/book_<key>.json, data/diagrams_i18n/book_<key>.json,
     assets/diagrams/scroll_atlas/book_<key>_<slug>.drawio) + data/scroll_atlases.json registration
  6. Dedicated books/<slug>/index.html (v24.0 chrome + prominent Open Unabridged Multi-Source Story Reader CTA)
  7. Idempotent registration of Books 211–234 into data/catalog.json & data/library_index.json
     WITHOUT EVER touching Books A..C, 1..98, or 99..206!

Usage:
  python3 scripts/purana_encyclopedia_pipeline/build_purana_encyclopedia.py [--dry-run] [--limit N] [--skip-drawio]
"""

from __future__ import annotations

import argparse
import html
import importlib.util
import json
import math
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
PIPELINE_DIR = REPO / "scripts" / "purana_encyclopedia_pipeline"
CHAPTER_IMG_DIR = REPO / "assets" / "chapters"
SOURCES_REG_PATH = REPO / "data" / "puranas" / "sources_registry.json"

ALLOWED_KEYS = {str(k) for k in range(211, 235)}

PART_MODULES = [
    "epics_part1_vaishnava_puranas.py",
    "epics_part2_brahma_puranas.py",
    "epics_part3_shaiva_puranas.py",
    "epics_part4_itihasas_grand_puranas.py",
]

CATEGORY_META = {
    "vaishnava_mahapurana": {
        "series_en": "Mahapurana & Itihasa Unabridged Encyclopedia · Vaishnava (Sattvic) Canon",
        "series_ta": "மகாபுராண & இதிகாசப் பேரகராதி · வைணவ (சாத்வீக) புராணங்கள்",
        "series_id": "purana-encyclopedia-vaishnava",
        "ribbon": "#1D4ED8",
        "palette": ["#2563eb", "#0284c7", "#0d9488", "#d97706", "#4f46e5", "#7c3aed", "#059669"],
        "accent": "cobalt",
        "default_img": "universal_anjali_prayer.jpg",
    },
    "brahma_mahapurana": {
        "series_en": "Mahapurana & Itihasa Unabridged Encyclopedia · Brahma (Rajasic) Canon",
        "series_ta": "மகாபுராண & இதிகாசப் பேரகராதி · பிரம்ம (ராஜச) புராணங்கள்",
        "series_id": "purana-encyclopedia-brahma",
        "ribbon": "#B45309",
        "palette": ["#d97706", "#ea580c", "#b45309", "#0f766e", "#7c3aed", "#2563eb", "#e11d48"],
        "accent": "gold",
        "default_img": "sage_sacred_scripture.jpg",
    },
    "shaiva_mahapurana": {
        "series_en": "Mahapurana & Itihasa Unabridged Encyclopedia · Shaiva (Tamasic) Canon",
        "series_ta": "மகாபுராண & இதிகாசப் பேரகராதி · சைவ மகாபுராணங்கள்",
        "series_id": "purana-encyclopedia-shaiva",
        "ribbon": "#6D28D9",
        "palette": ["#7c3aed", "#4f46e5", "#0d9488", "#e11d48", "#d97706", "#0284c7", "#059669"],
        "accent": "purple",
        "default_img": "nataraja_cosmic_dance.jpg",
    },
    "itihasa": {
        "series_en": "Mahapurana & Itihasa Unabridged Encyclopedia · Supreme Itihasas",
        "series_ta": "மகாபுராண & இதிகாசப் பேரகராதி · மாபெரும் இதிகாசங்கள்",
        "series_id": "purana-encyclopedia-itihasa",
        "ribbon": "#BE123C",
        "palette": ["#e11d48", "#d97706", "#4f46e5", "#0d9488", "#7c3aed", "#2563eb", "#059669"],
        "accent": "crimson",
        "default_img": "royal_administration_dharma.jpg",
    },
    "shakta_upapurana": {
        "series_en": "Mahapurana & Itihasa Unabridged Encyclopedia · Supreme Shakta Canon",
        "series_ta": "மகாபுராண & இதிகாசப் பேரகராதி · சாக்த தேவி புராணம்",
        "series_id": "purana-encyclopedia-shakta",
        "ribbon": "#9D174D",
        "palette": ["#be123c", "#c026d3", "#d97706", "#7c3aed", "#0d9488", "#4f46e5", "#059669"],
        "accent": "magenta",
        "default_img": "temple_architecture.jpg",
    },
    "tamil_grand_purana": {
        "series_en": "Mahapurana & Itihasa Unabridged Encyclopedia · Tamil Grand Puranas",
        "series_ta": "மகாபுராண & இதிகாசப் பேரகராதி · தமிழ் பெருங்காப்பியப் புராணங்கள்",
        "series_id": "purana-encyclopedia-tamil",
        "ribbon": "#0F766E",
        "palette": ["#0d9488", "#d97706", "#4f46e5", "#e11d48", "#059669", "#7c3aed", "#0284c7"],
        "accent": "teal",
        "default_img": "grade7_periyapuranam_sekkizhar.jpg",
    },
}

DEFAULT_FALLBACK_VERSES = {
    "vaishnava_mahapurana": (
        "ஓம் நமோ பகவதே வாசுதேவாய — சத்தியம், கருணை, அறம் ஆகியவற்றைக் காக்கும் பரந்தாமன் திருவடியே உயிர்களுக்குப் புகலிடம்.",
        "Oṁ Namo Bhagavate Vāsudevāya — The Supreme Lord of Truth, Compassion, and Dharma is the eternal refuge of all beings.",
    ),
    "brahma_mahapurana": (
        "சத்தியம் வத தர்மம் சர — படைப்பின் மூலமாம் சத்தியமும் அறமும் உலக ஒழுங்கைத் தாங்கி நிற்கின்றன.",
        "Satyam Vada Dharmam Chara — Speak truth and walk in Dharma; cosmic order rests upon eternal righteousness.",
    ),
    "shaiva_mahapurana": (
        "நமசிவாய வாஅழ்க நாதன் தாள் வாழ்க — இமைப்பொழுதும் என் நெஞ்சில் நீங்காதான் தாள் வாழ்க.",
        "Namaśivāya Vāḻka Nātaṉ Tāḷ Vāḻka — Hail the sacred Panchakshara and the timeless feet of the Supreme Lord Shiva.",
    ),
    "itihasa": (
        "யதோ தர்மஸ்ததோ ஜய: — எங்கே அறமும் வாய்மையும் நிலைத்திருக்கின்றனவோ அங்கே நிலையான வெற்றியும் அமைதியும் விளங்கும்.",
        "Yato Dharmas Tato Jayaḥ — Where Dharma and steadfast truth abide, enduring victory and inner peace surely prevail.",
    ),
    "shakta_upapurana": (
        "யா தேவீ ஸர்வபூதேஷு சக்திரூபேண ஸம்ஸ்திதா — அனைத்து உயிர்களிலும் அறிவும் கருணையும் ஆற்றலுமாய் விளங்கும் பராசக்தியை வணங்குகிறோம்.",
        "Yā Devī Sarvabhūteṣu Śakti-rūpeṇa Saṁsthitā — Salutations to the Divine Mother who abides as wisdom, mercy, and energy in all beings.",
    ),
    "tamil_grand_purana": (
        "உலகெலாம் உணர்ந்து ஓதற்கரியவன் — நிலவுலாவிய நீர்மலி வேணியன் அலகில் சோதியன் அம்பலத்தாடுவான்.",
        "Ulagelām Uṇarntu Ōtaṟkariyavaṉ — Beyond all worlds and words shines the boundless Grace that dances in the heart of devotion.",
    ),
}

ANTV_TEMPLATES = [
    "sequence-snake-steps-compact-card",
    "list-grid-badge-card",
    "hierarchy-mindmap-branch-gradient-capsule-item",
    "sequence-roadmap-vertical-simple",
]

ICON_RULES = [
    (r"earth|prithvi|forest|mountain|nature|river|ganga|ocean|sea", "globe"),
    (r"water|churn|samudra|flood|matsya|rain|tirtha", "droplets"),
    (r"fire|agni|sun|surya|light|jyoti|flame|lamp", "flame"),
    (r"love|bhakti|devot|grace|mercy|compassion|heart|nayanar", "heart"),
    (r"music|hymn|mantra|chant|stotra|song|gita|veda", "music"),
    (r"temple|shrine|kashi|madurai|ayodhya|dvaraka|palace|city", "landmark"),
    (r"book|purana|sutra|shastra|scripture|vyasa|valmiki|kamban|sekkizhar", "book open"),
    (r"yoga|meditat|tapas|sage|rishi|wisdom|jnana|mind|atman", "brain"),
    (r"king|dharma|justice|war|battle|kurukshetra|lanka|duty|kingdom", "scale"),
    (r"courage|hero|hanuman|arjuna|murugan|skanda|durga|shakti|shield", "shield check"),
    (r"family|mother|father|child|prahlada|dhruva|sita|rama|krishna", "users"),
    (r"avatar|cosmos|creation|kalpa|yuga|star|celestial|universe", "sparkles"),
]
FALLBACK_ICONS = ["sparkles", "book open", "compass", "star", "shield check", "heart", "landmark", "crown"]


def get_valid_images() -> tuple[list[str], set[str]]:
    imgs = sorted(
        [p.name for p in CHAPTER_IMG_DIR.glob("*.jpg")]
        + [p.name for p in CHAPTER_IMG_DIR.glob("*.png")]
    )
    return imgs, set(imgs)


def resolve_image(candidate: str | None, valid_set: set[str], fallback_pool: list[str], idx: int = 0) -> str:
    if candidate and candidate in valid_set:
        return candidate
    if candidate:
        stem = Path(candidate).stem
        for ext in (".jpg", ".png"):
            if f"{stem}{ext}" in valid_set:
                return f"{stem}{ext}"
    for p in fallback_pool:
        if p in valid_set:
            return fallback_pool[idx % len(fallback_pool)] if fallback_pool[idx % len(fallback_pool)] in valid_set else p
    for default in ("sage_sacred_scripture.jpg", "temple_architecture.jpg", "universal_anjali_prayer.jpg"):
        if default in valid_set:
            return default
    return sorted(valid_set)[0] if valid_set else "sage_sacred_scripture.jpg"


def clean_str(s: Any) -> str:
    if s is None:
        return ""
    return re.sub(r"\s+", " ", str(s)).strip()


def pick_icon(text: str, idx: int) -> str:
    low = (text or "").lower()
    for pat, icon in ICON_RULES:
        if re.search(pat, low):
            return icon
    return FALLBACK_ICONS[idx % len(FALLBACK_ICONS)]


def load_sources_registry() -> dict[str, Any]:
    if not SOURCES_REG_PATH.exists():
        print(f"  [warn] {SOURCES_REG_PATH} not found; proceeding without harvested registry.", file=sys.stderr)
        return {"epics": {}, "by_key": {}, "aliases": {}}
    return json.loads(SOURCES_REG_PATH.read_text(encoding="utf-8"))


def lookup_registry_sources(epic: dict[str, Any], registry: dict[str, Any]) -> dict[str, Any]:
    """Match an epic to sources_registry.json by slug, alias, key (211..234), or title token."""
    epics_map = registry.get("epics", {})
    slug = str(epic.get("slug", "")).lower().strip()
    key = str(epic.get("key", "")).strip()

    if slug in epics_map:
        return epics_map[slug]
    aliases = registry.get("aliases", {})
    if slug in aliases and aliases[slug] in epics_map:
        return epics_map[aliases[slug]]
    # Fuzzy match by first significant token of slug or title_en
    title_low = str(epic.get("title_en", "")).lower()
    for alias_key, target_slug in aliases.items():
        if len(alias_key) >= 4 and (alias_key in slug or alias_key in title_low):
            if target_slug in epics_map:
                return epics_map[target_slug]
    by_key = registry.get("by_key", {})
    if key in by_key and by_key[key] in epics_map:
        return epics_map[by_key[key]]
    return {"archive_org_editions": [], "drive_notebooks": [], "canonical_web_references": []}


def load_epics_from_dir(epics_dir: Path) -> list[dict[str, Any]]:
    loaded: list[dict[str, Any]] = []
    missing_parts: list[str] = []
    for mod_file in PART_MODULES:
        fp = epics_dir / mod_file
        if not fp.exists():
            missing_parts.append(mod_file)
            continue
        spec = importlib.util.spec_from_file_location(fp.stem, fp)
        if spec is None or spec.loader is None:
            raise RuntimeError(f"Could not load module spec for {fp}")
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        epics_list = getattr(mod, "EPICS", None)
        if not isinstance(epics_list, list):
            raise ValueError(f"{fp.name} does not export a list named EPICS")
        loaded.extend(epics_list)

    if missing_parts:
        print(f"  [info] Missing part modules in {epics_dir}: {', '.join(missing_parts)}", file=sys.stderr)
    return loaded


def merge_sources(epic: dict[str, Any], reg_entry: dict[str, Any]) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    """Combine epic-declared multi-source traditions with harvested Archive.org, Drive Notebooks & Canonical Web links."""
    seen_urls: set[str] = set()
    unified: list[dict[str, Any]] = []

    for src in epic.get("sources", []) or []:
        u = str(src.get("url", "")).strip()
        if u:
            seen_urls.add(u)
        unified.append({
            "name": clean_str(src.get("name")),
            "tradition": clean_str(src.get("tradition")),
            "url": u,
            "note": clean_str(src.get("note")),
            "kind": "editorial",
        })

    for cw in reg_entry.get("canonical_web_references", []) or []:
        u = str(cw.get("url", "")).strip()
        if u and u not in seen_urls:
            seen_urls.add(u)
            unified.append({
                "name": clean_str(cw.get("name")),
                "tradition": clean_str(cw.get("tradition")),
                "url": u,
                "note": clean_str(cw.get("note")),
                "kind": "canonical_web",
            })

    archive_editions = reg_entry.get("archive_org_editions", []) or []
    for ed in archive_editions[:4]:
        u = str(ed.get("url", "")).strip()
        if u and u not in seen_urls:
            seen_urls.add(u)
            yr = f" ({ed['year']})" if ed.get("year") else ""
            pg = f" · {ed['pages']} pp." if ed.get("pages") else ""
            unified.append({
                "name": f"{ed.get('title', 'Archive.org Edition')}{yr}",
                "tradition": f"Internet Archive Public Domain · {ed.get('creator', 'Classical')}{pg}",
                "url": u,
                "note": ed.get("description") or "Verified public-domain edition harvested via Archive.org API.",
                "kind": "archive_org",
            })

    drive_notebooks = reg_entry.get("drive_notebooks", []) or []
    return unified, archive_editions, drive_notebooks


def make_7w_qa(epic: dict[str, Any], ch: dict[str, Any], st: dict[str, Any]) -> tuple[dict[str, str], dict[str, str]]:
    title_en = clean_str(st.get("title_en"))
    title_ta = clean_str(st.get("title_ta") or title_en)
    chars = ", ".join(st.get("characters") or []) or epic.get("narrator_listener_en", "Vedic sages and devotees")
    setting = clean_str(st.get("setting")) or clean_str(ch.get("khanda_label_en")) or "Sacred realms of Bharata"
    src_ref = clean_str(st.get("source_ref")) or clean_str(epic.get("title_en"))
    inner = clean_str(st.get("inner_meaning"))
    takeaway = clean_str(st.get("life_takeaway"))
    multi = clean_str(st.get("multi_source_note"))
    refl = clean_str(st.get("reflection_q"))
    first_para = clean_str((st.get("narrative_paragraphs") or [""])[0])

    questions = {
        "what": f"'{title_ta}' ({title_en}) நிகழ்வின் மையக் கதையும் அதன் புனித நோக்கமும் யாது? What is the central episode and purpose of '{title_en}'?",
        "how": f"இக்கதையில் தர்மமும் அருளும் எவ்வாறு வெளிப்படுகின்றன? How do Dharma and inner grace unfold through the events of '{title_en}'?",
        "who": f"இப்பகுதியில் இடம்பெறும் முதன்மைப் பாத்திரங்கள் யாவர்? Who are the principal figures in '{title_en}' and what virtues or trials do they embody?",
        "when": f"'{clean_str(ch.get('title_en'))}' பிரிவில் இச்சம்பவம் எப்போது, எத்தருணத்தில் நிகழ்கிறது? At what pivotal moment in {clean_str(ch.get('khanda_label_en'))} does this episode occur?",
        "where": f"இந்நிகழ்வு எந்தப் புனிதத் தலத்தில் அல்லது சூழலில் நடைபெறுகிறது? Where does this sacred episode take place ({setting})?",
        "why": f"பல்வேறு புராண மற்றும் தமிழ்–சமஸ்கிருத மரபுகள் இந்நிகழ்வை ஏன் போற்றுகின்றன? {refl or 'Why is this narrative preserved across Sanskrit and Tamil traditions?'}",
        "while": f"இந்நிகழ்வின் ஆன்மிகப் பொருளை அன்றாட இல்லற மற்றும் மாணவ வாழ்வில் கடைப்பிடிக்கும்போது நாம் என்ன மனநிலை கொள்ள வேண்டும்? While applying this story's teaching daily, what inner discipline sustains us?",
    }
    answers = {
        "what": first_para or f"{title_en} recounts a foundational teaching of {epic['title_en']}.",
        "how": inner or takeaway or f"Through steadfast devotion, discernment, and ethical courage narrated in {src_ref}.",
        "who": f"Principal figures: {chars}. Narrated within the tradition of {epic.get('narrator_listener_en', 'the Vedic sages')}.",
        "when": f"Recorded in {clean_str(ch.get('khanda_label_en'))} ({clean_str(ch.get('title_en'))}) — primary reference: {src_ref}.",
        "where": f"Sacred setting: {setting}.",
        "why": multi or inner or f"Both Sanskrit and regional Purana traditions preserve this episode to illuminate timeless Dharma and inner transformation.",
        "while": takeaway or "Practice humility, calm truthfulness, and compassionate service (Duty, Dignity, Discipline) in every daily responsibility.",
    }
    return questions, answers


def compile_epic(
    epic: dict[str, Any],
    registry: dict[str, Any],
    valid_imgs: list[str],
    valid_img_set: set[str],
    dry_run: bool = False,
) -> dict[str, Any]:
    key = str(epic["key"]).strip()
    if key not in ALLOWED_KEYS:
        raise ValueError(f"REFUSED: Epic key {key!r} is outside allowed range 211..234 (zero-collision guard!)")

    slug = clean_str(epic["slug"])
    category = clean_str(epic.get("category", "vaishnava_mahapurana"))
    cmeta = CATEGORY_META.get(category, CATEGORY_META["vaishnava_mahapurana"])

    reg_entry = lookup_registry_sources(epic, registry)
    unified_sources, archive_editions, drive_notebooks = merge_sources(epic, reg_entry)

    # Validate cover_image and image_pool
    raw_pool = [p for p in (epic.get("image_pool") or []) if p in valid_img_set]
    if not raw_pool:
        raw_pool = [cmeta["default_img"], "sage_sacred_scripture.jpg", "temple_architecture.jpg", "universal_anjali_prayer.jpg"]
        raw_pool = [p for p in raw_pool if p in valid_img_set] or valid_imgs[:8]
    cover_img = resolve_image(epic.get("cover_image"), valid_img_set, raw_pool, 0)

    fallback_verse_ta, fallback_translit = DEFAULT_FALLBACK_VERSES.get(
        category, DEFAULT_FALLBACK_VERSES["vaishnava_mahapurana"]
    )
    anchor_verse_ta = clean_str(epic.get("anchor_verse_ta")) or fallback_verse_ta
    anchor_translit = clean_str(epic.get("anchor_translit")) or fallback_translit

    chapters_in = epic.get("chapters") or []
    total_chapters = len(chapters_in)
    if total_chapters == 0:
        raise ValueError(f"Epic {key} ({slug}) has 0 chapters!")

    shard_dir = REPO / "data" / "puranas" / slug
    if not dry_run:
        shard_dir.mkdir(parents=True, exist_ok=True)

    chapters_toc: list[dict[str, Any]] = []
    book_chapters: list[dict[str, Any]] = []
    infographic_chapters: list[dict[str, Any]] = []
    search_entries: list[dict[str, Any]] = []

    total_stories = 0
    total_canonical_adhyayas = 0
    total_words = 0

    for ci, ch in enumerate(chapters_in, 1):
        ch_num = int(ch.get("num", ci))
        ch_str = str(ch_num)
        shard_file = f"ch_{ch_num:03d}.json"
        ch_hero = resolve_image(ch.get("hero_image"), valid_img_set, raw_pool, ci)
        khanda_en = clean_str(ch.get("khanda_label_en") or f"Section {ch_num}")
        khanda_ta = clean_str(ch.get("khanda_label_ta") or f"பகுதி {ch_num}")
        ch_title_en = clean_str(ch.get("title_en") or khanda_en)
        ch_title_ta = clean_str(ch.get("title_ta") or ch_title_en)
        ch_title_hi = clean_str(ch.get("title_hi") or ch_title_en)
        ch_title_te = clean_str(ch.get("title_te") or ch_title_en)
        ch_intro_en = clean_str(ch.get("intro_en"))
        ch_intro_ta = clean_str(ch.get("intro_ta") or ch_intro_en)
        canonical_adhyayas = int(ch.get("canonical_adhyayas") or 12)
        total_canonical_adhyayas += canonical_adhyayas

        # Preserve any existing Colab-expanded episodes in this shard if rebuilding idempotently
        existing_extended_episodes: list[dict[str, Any]] = []
        existing_extended_shards: list[str] = []
        shard_path = shard_dir / shard_file
        if shard_path.exists():
            try:
                old_shard = json.loads(shard_path.read_text(encoding="utf-8"))
                if isinstance(old_shard.get("extended_episodes"), list):
                    existing_extended_episodes = old_shard["extended_episodes"]
                if isinstance(old_shard.get("extended_shards"), list):
                    existing_extended_shards = old_shard["extended_shards"]
            except Exception:
                pass

        stories_in = ch.get("stories") or []
        shard_stories: list[dict[str, Any]] = []
        book_lessons: list[dict[str, Any]] = []
        infog_items: list[dict[str, Any]] = []
        story_titles_toc: list[dict[str, Any]] = []

        for si, st in enumerate(stories_in, 1):
            total_stories += 1
            st_title_en = clean_str(st.get("title_en") or f"Episode {ch_num}.{si}")
            st_title_ta = clean_str(st.get("title_ta") or st_title_en)
            chars = [clean_str(c) for c in (st.get("characters") or []) if clean_str(c)]
            setting = clean_str(st.get("setting") or khanda_en)
            verse_ta = clean_str(st.get("verse_ta")) or anchor_verse_ta
            translit = clean_str(st.get("translit")) or anchor_translit
            source_ref = clean_str(st.get("source_ref") or f"{epic['title_en']} · {khanda_en}")
            narr_paras = [clean_str(p) for p in (st.get("narrative_paragraphs") or []) if clean_str(p)]
            if not narr_paras:
                narr_paras = [ch_intro_en or f"Sacred narrative of {st_title_en} from {epic['title_en']}."]
            multi_note = clean_str(st.get("multi_source_note")) or (
                f"Synthesized across classical Sanskrit Mahapurana recensions and regional Tamil/Indian living traditions ({source_ref})."
            )
            inner_meaning = clean_str(st.get("inner_meaning")) or (
                f"Symbolically reveals how inner steadiness, devotion, and ethical clarity triumph over ego and confusion."
            )
            life_takeaway = clean_str(st.get("life_takeaway")) or (
                f"Apply the lesson of {st_title_en} with calm duty, dignity toward all beings, and daily self-discipline."
            )
            reflection_q = clean_str(st.get("reflection_q")) or (
                f"How can the core dharma demonstrated in '{st_title_en}' guide a challenging decision in your life today?"
            )

            st_img = resolve_image(st.get("image"), valid_img_set, raw_pool, ci + si)
            st_img_2 = resolve_image(st.get("image_2"), valid_img_set, raw_pool, ci + si + 1)
            if st_img_2 == st_img and len(raw_pool) > 1:
                st_img_2 = raw_pool[(ci + si + 2) % len(raw_pool)]

            q7, qa7 = make_7w_qa(epic, ch, st)

            story_words = sum(len(p.split()) for p in narr_paras) + len(multi_note.split()) + len(inner_meaning.split()) + len(life_takeaway.split())
            total_words += story_words

            story_id = f"{slug}-ch{ch_num:03d}-s{si:02d}"
            shard_stories.append({
                "story_num": si,
                "id": story_id,
                "code": f"{ch_num}.{si}",
                "title_en": st_title_en,
                "title_ta": st_title_ta,
                "characters": chars,
                "setting": setting,
                "verse_ta": verse_ta,
                "translit": translit,
                "source_ref": source_ref,
                "narrative_paragraphs": narr_paras,
                "multi_source_note": multi_note,
                "inner_meaning": inner_meaning,
                "life_takeaway": life_takeaway,
                "reflection_q": reflection_q,
                "image": st_img,
                "questions_7w": q7,
                "question_answers_7w": qa7,
                "reading_minutes": max(2, round(story_words / 180)),
            })

            story_titles_toc.append({
                "num": si,
                "title_en": st_title_en,
                "title_ta": st_title_ta,
            })

            # Compact story search entry
            search_entries.append({
                "epic_slug": slug,
                "epic_key": key,
                "epic_title_en": clean_str(epic["title_en"]),
                "epic_title_ta": clean_str(epic["title_ta"]),
                "category": category,
                "ch_num": ch_num,
                "khanda_en": khanda_en,
                "story_num": si,
                "title_en": st_title_en,
                "title_ta": st_title_ta,
                "characters": chars[:6],
                "setting": setting[:80],
                "source_ref": source_ref[:120],
                "summary": (narr_paras[0][:190] + ("..." if len(narr_paras[0]) > 190 else "")),
            })

            # Compile complete 25-key lesson for data/books/book<key>.json (loaded by univ-portal.js)
            expo_paras = list(narr_paras[:2])
            if len(expo_paras) < 2:
                expo_paras.append(inner_meaning)
            expo_paras.append(f"Multi-Source & Adhyatmic Insight: {inner_meaning} {multi_note}")

            story_paras_for_book = list(narr_paras)
            if len(story_paras_for_book) < 2:
                story_paras_for_book.append(life_takeaway)

            book_lessons.append({
                "code": f"{ch_num}.{si}",
                "title_ta": st_title_ta,
                "title_en": st_title_en,
                "verse_ta": verse_ta,
                "translit": translit,
                "source": source_ref,
                "padavurai": f"{st_title_ta} — மூல ஆதாரம்: {source_ref}. கதைக்களம்: {setting}. முதன்மைப் பாத்திரங்கள்: {', '.join(chars) if chars else epic.get('narrator_listener_en', '')}.",
                "meaning": f"{inner_meaning} | {life_takeaway}",
                "exposition_paragraphs": expo_paras,
                "key_takeaway": life_takeaway,
                "story_placement": "inline",
                "story_title": f"{st_title_ta} — {st_title_en}",
                "story_source": source_ref,
                "story_paragraphs": story_paras_for_book,
                "story_moral": life_takeaway,
                "story_questions": [
                    reflection_q,
                    f"How do different Purana or Tamil traditions illuminate the characters of {', '.join(chars[:3]) if chars else st_title_en}?",
                ],
                "image": st_img,
                "image_2": st_img_2,
                "questions": q7,
                "question_answers": qa7,
                "duty_3ds": {
                    "kadamai": f"கடமை (Duty): {life_takeaway}",
                    "kattuppadu": f"கட்டுப்பாடு (Discipline): Study '{st_title_en}' contemplatively and practice inner steadiness amidst impulse, anger, or doubt.",
                    "kanniyam": f"கண்ணியம் (Dignity): Honor every being with humility and reverence as illuminated in {epic['title_en']} ({source_ref}).",
                },
                "activity": f"Reflect & Family Storytelling Circle: Retell '{st_title_en}' ({st_title_ta}) in your own words at home and discuss: {reflection_q}",
                "parent_note": f"Share this episode from {epic['title_en']} ({khanda_en}) with children and elders together. Highlight how the story teaches practical character without preaching.",
                "sacred_text_study": {
                    "text_type_ta": f"{epic.get('guna_group_ta', 'மகாபுராணப் பாடல்')} · {khanda_ta}",
                    "tradition_ta": f"{epic['title_ta']} — {epic.get('narrator_listener_ta', '')}",
                    "stanzas_ta": verse_ta,
                    "stanzas_en": f"{translit}\nPrimary Reference: {source_ref}",
                    "word_by_word": [
                        f"கதைத் தலைப்பு — {st_title_ta} ({st_title_en})",
                        f"கண்டம் / பிரிவு — {khanda_ta} ({khanda_en})",
                        f"புனிதக் களம் — {setting}",
                        f"மூல ஆதாரம் — {source_ref}",
                    ],
                    "deep_commentary": [
                        inner_meaning,
                        multi_note,
                    ],
                    "recitation_note": f"Read the anchor verse aloud calmly before beginning '{st_title_en}', contemplating both its literal narrative and inner spiritual symbolism.",
                },
                "scholarly_reading": [
                    {
                        "heading_ta": f"பன்முக மூல ஒப்பீடு — Multi-Source Synthesis ({st_title_en})",
                        "kind": "essay",
                        "paragraphs": [
                            multi_note,
                            f"Primary citation: {source_ref}. Preserved across Sanskrit Mahapurana manuscripts, public-domain translations, and living Indian storytelling traditions.",
                        ],
                        "callout_ta": f"Multi-Source Reference: {source_ref}",
                    },
                    {
                        "heading_ta": f"அத்யாத்மிக உட்பொருள் — Inner Philosophical Meaning",
                        "kind": "synthesis",
                        "paragraphs": [
                            inner_meaning,
                            f"Living Practice: {life_takeaway} Contemplate: {reflection_q}",
                        ],
                        "callout_ta": life_takeaway,
                    },
                ],
            })

            # Chapter infographic item
            infog_items.append({
                "code": f"{ch_num}.{si}",
                "lesson_index": si - 1,
                "icon": pick_icon(f"{st_title_en} {setting} {' '.join(chars)}", si - 1),
                "label": {
                    "en": st_title_en[:72],
                    "ta": st_title_ta[:72],
                    "hi": st_title_en[:72],
                    "te": st_title_en[:72],
                },
                "desc": {
                    "en": (life_takeaway or setting)[:140],
                    "ta": (st_title_ta or setting)[:140],
                    "hi": (life_takeaway or setting)[:140],
                    "te": (life_takeaway or setting)[:140],
                },
            })

        # Write lazy-loaded per-chapter shard: data/puranas/<slug>/ch_NNN.json
        shard_obj = {
            "schema_version": "2026.1",
            "epic_key": key,
            "epic_slug": slug,
            "epic_title_en": clean_str(epic["title_en"]),
            "epic_title_ta": clean_str(epic["title_ta"]),
            "guru_id": clean_str(epic.get("guru_id") or "rishi-vasishtar"),
            "chapter_num": ch_num,
            "total_chapters": total_chapters,
            "prev_shard": f"ch_{ch_num - 1:03d}.json" if ch_num > 1 else None,
            "next_shard": f"ch_{ch_num + 1:03d}.json" if ch_num < total_chapters else None,
            "khanda_label_en": khanda_en,
            "khanda_label_ta": khanda_ta,
            "title_en": ch_title_en,
            "title_ta": ch_title_ta,
            "title_hi": ch_title_hi,
            "title_te": ch_title_te,
            "intro_en": ch_intro_en,
            "intro_ta": ch_intro_ta,
            "canonical_adhyayas": canonical_adhyayas,
            "hero_image": ch_hero,
            "story_count": len(shard_stories),
            "stories": shard_stories,
            "archive_refs": archive_editions[:4],
            "notebook_citations": drive_notebooks[:4],
            "extended_episodes": existing_extended_episodes,
            "extended_shards": existing_extended_shards,
        }
        if not dry_run:
            shard_path.write_text(json.dumps(shard_obj, ensure_ascii=False, indent=2), encoding="utf-8")

        chapters_toc.append({
            "num": ch_num,
            "shard_file": shard_file,
            "khanda_label_en": khanda_en,
            "khanda_label_ta": khanda_ta,
            "title_en": ch_title_en,
            "title_ta": ch_title_ta,
            "title_hi": ch_title_hi,
            "title_te": ch_title_te,
            "intro_en": ch_intro_en[:240],
            "intro_ta": ch_intro_ta[:240],
            "canonical_adhyayas": canonical_adhyayas,
            "hero_image": ch_hero,
            "story_count": len(shard_stories),
            "extended_count": len(existing_extended_episodes),
            "stories": story_titles_toc,
        })

        book_chapters.append({
            "num": ch_str,
            "ch_num": ch_str,
            "neri_badge": f"{khanda_ta} • {key}.{ch_str}",
            "title_ta": ch_title_ta,
            "title_en": ch_title_en,
            "title_hi": ch_title_hi,
            "title_te": ch_title_te,
            "hero_image": ch_hero,
            "intro": f"{ch_intro_ta}\n\n{ch_intro_en}" if ch_intro_ta != ch_intro_en else ch_intro_en,
            "learning_outcomes": [
                f"Master all {len(shard_stories)} iconic episodes of {khanda_en} ({ch_title_en}) across {canonical_adhyayas} canonical Adhyayas.",
                f"Compare Sanskrit Mahapurana recensions with Tamil and pan-Indian living heritage.",
                f"Translate timeless epic dilemmas into calm daily Duty, Dignity, and Discipline (3Ds).",
            ],
            "lessons": book_lessons,
        })

        infographic_chapters.append({
            "ch_index": ci - 1,
            "ch_num": ch_num,
            "template": ANTV_TEMPLATES[(ci - 1) % len(ANTV_TEMPLATES)],
            "hero_image": ch_hero,
            "title": {
                "en": f"{khanda_en}: {ch_title_en}",
                "ta": f"{khanda_ta}: {ch_title_ta}",
                "hi": f"अध्याय {ch_num}: {ch_title_hi}",
                "te": f"అధ్యాయం {ch_num}: {ch_title_te}",
            },
            "big_idea": {
                "en": ch_intro_en[:180] or f"Visual story map of {ch_title_en}",
                "ta": ch_intro_ta[:180] or f"{ch_title_ta} — கதை வரைபடம்",
                "hi": f"{ch_title_hi} — सभी {len(shard_stories)} कथाओं का दृश्य सार",
                "te": f"{ch_title_te} — {len(shard_stories)} కథల దృశ్య సారాంశం",
            },
            "items": infog_items,
            "compare": None,
        })

    estimated_pages = max(total_stories * 3, round(total_words / 260) + total_chapters * 4)
    sources_line = " • ".join([s["name"] for s in unified_sources[:6] if s.get("name")]) or epic["title_en"]

    # 1. Write data/puranas/<slug>/manifest.json
    manifest_obj = {
        "schema_version": "2026.1",
        "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "key": key,
        "slug": slug,
        "category": category,
        "guna_group_en": clean_str(epic.get("guna_group_en")),
        "guna_group_ta": clean_str(epic.get("guna_group_ta")),
        "title_en": clean_str(epic["title_en"]),
        "title_ta": clean_str(epic["title_ta"]),
        "title_hi": clean_str(epic.get("title_hi") or epic["title_en"]),
        "title_te": clean_str(epic.get("title_te") or epic["title_en"]),
        "short_en": clean_str(epic.get("short_en") or epic["title_en"]),
        "subtitle_en": clean_str(epic.get("subtitle_en")),
        "subtitle_ta": clean_str(epic.get("subtitle_ta")),
        "subtitle_hi": clean_str(epic.get("subtitle_hi") or epic.get("subtitle_en")),
        "subtitle_te": clean_str(epic.get("subtitle_te") or epic.get("subtitle_en")),
        "canonical_verses": int(epic.get("canonical_verses") or 0),
        "canonical_structure_en": clean_str(epic.get("canonical_structure_en")),
        "canonical_structure_ta": clean_str(epic.get("canonical_structure_ta")),
        "narrator_listener_en": clean_str(epic.get("narrator_listener_en")),
        "narrator_listener_ta": clean_str(epic.get("narrator_listener_ta")),
        "guru_id": clean_str(epic.get("guru_id") or "rishi-vasishtar"),
        "cover_image": cover_img,
        "anchor_verse_ta": anchor_verse_ta,
        "anchor_translit": anchor_translit,
        "overview_paragraphs": [clean_str(p) for p in (epic.get("overview_paragraphs") or []) if clean_str(p)],
        "sources": unified_sources,
        "archive_org_editions": archive_editions,
        "drive_notebooks": drive_notebooks,
        "canonical_web_references": reg_entry.get("canonical_web_references", []),
        "chapters_toc": chapters_toc,
        "stats": {
            "total_chapters": total_chapters,
            "total_stories": total_stories,
            "total_canonical_adhyayas": total_canonical_adhyayas,
            "estimated_pages": estimated_pages,
            "total_words": total_words,
            "archive_editions": len(archive_editions),
            "drive_notebooks": len(drive_notebooks),
        },
        "expansion_status": {
            "unlimited_sharding": True,
            "engine": "purana_shard_v1",
            "colab_worker": "scripts/purana_encyclopedia_pipeline/colab_expand_purana_chapters.py",
            "extended_shards": [],
        },
    }
    if not dry_run:
        (shard_dir / "manifest.json").write_text(json.dumps(manifest_obj, ensure_ascii=False, indent=2), encoding="utf-8")

    # 2. Write data/books/book<key>.json (complete Reader schema with ALL canonical chapters!)
    book_obj = {
        "key": key,
        "grade": key,
        "book_num": key,
        "slug": slug,
        "series": cmeta["series_en"],
        "seriesId": cmeta["series_id"],
        "seriesNum": int(key) - 210,
        "series_ta": cmeta["series_ta"],
        "isVedic": True,
        "isPuranaEncyclopedia": True,
        "tier": "Research",
        "tier_ta": f"மகாபுராண & இதிகாசப் பேரகராதி (நூல் {key})",
        "title_ta": clean_str(epic["title_ta"]),
        "title_en": clean_str(epic["title_en"]),
        "title_hi": clean_str(epic.get("title_hi") or epic["title_en"]),
        "title_te": clean_str(epic.get("title_te") or epic["title_en"]),
        "subtitle_en": clean_str(epic.get("subtitle_en")),
        "subtitle_ta": clean_str(epic.get("subtitle_ta")),
        "stage_en": clean_str(epic.get("subtitle_en")),
        "stage_ta": clean_str(epic.get("subtitle_ta") or epic["title_ta"]),
        "sources_line": sources_line,
        "cover_image": cover_img,
        "unabridged_reader_url": f"puranas/reader.html?epic={slug}&ch=1",
        "generated_by": "purana_encyclopedia_shard_compiler_v1",
        "curriculum_profile": {
            "grade": key,
            "story_pct": 65,
            "stage_focus": clean_str(epic.get("subtitle_en")),
            "stage_focus_ta": clean_str(epic.get("subtitle_ta")),
            "stage_focus_en": clean_str(epic["title_en"]),
        },
        "chapters": book_chapters,
    }
    if not dry_run:
        book_path = REPO / "data" / "books" / f"book{key}.json"
        book_path.parent.mkdir(parents=True, exist_ok=True)
        book_path.write_text(json.dumps(book_obj, ensure_ascii=False, indent=2), encoding="utf-8")

    # 3. Write data/chapter_infographics/book_<key>.json
    infog_obj = {
        "book_key": key,
        "slug": slug,
        "book_title": {
            "en": clean_str(epic["title_en"]),
            "ta": clean_str(epic["title_ta"]),
            "hi": clean_str(epic.get("title_hi") or epic["title_en"]),
            "te": clean_str(epic.get("title_te") or epic["title_en"]),
        },
        "palette": cmeta["palette"],
        "chapters": infographic_chapters,
    }
    if not dry_run:
        infog_path = REPO / "data" / "chapter_infographics" / f"book_{key}.json"
        infog_path.parent.mkdir(parents=True, exist_ok=True)
        infog_path.write_text(json.dumps(infog_obj, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    return {
        "key": key,
        "slug": slug,
        "category": category,
        "cmeta": cmeta,
        "epic": epic,
        "cover_img": cover_img,
        "sources_line": sources_line,
        "manifest": manifest_obj,
        "book_obj": book_obj,
        "search_entries": search_entries,
        "total_chapters": total_chapters,
        "total_stories": total_stories,
        "estimated_pages": estimated_pages,
    }


def build_scroll_atlas_files(compiled: dict[str, Any], skip_drawio: bool = False, dry_run: bool = False) -> dict[str, str]:
    """Generate data/diagrams/book_<key>.json, data/diagrams_i18n/book_<key>.json, and .drawio."""
    key = compiled["key"]
    slug = compiled["slug"]
    epic = compiled["epic"]
    cmeta = compiled["cmeta"]
    cover_img = compiled["cover_img"]
    chs = compiled["manifest"]["chapters_toc"]

    # Partition ALL canonical chapters (6..18) cleanly into 3 or 4 balanced pillars!
    n_pillars = 4 if len(chs) >= 10 else 3
    chunk_size = math.ceil(len(chs) / n_pillars)
    groups = [chs[i : i + chunk_size] for i in range(0, len(chs), chunk_size)]
    pillar_accents = ["teal", "indigo", "gold", "crimson"]
    roman = ["I", "II", "III", "IV"]

    pillars_en = []
    pillars_i18n = []

    for gi, grp in enumerate(groups):
        acc = pillar_accents[gi % len(pillar_accents)]
        first_c, last_c = grp[0], grp[-1]
        range_label_en = f"Ch {first_c['num']}–{last_c['num']}" if first_c["num"] != last_c["num"] else f"Ch {first_c['num']}"
        range_label_ta = f"பகுதி {first_c['num']}–{last_c['num']}" if first_c["num"] != last_c["num"] else f"பகுதி {first_c['num']}"

        # Keep up to 4 readable nodes per pillar (grouping extra chapters concisely into last node if >4)
        nodes_en = []
        nodes_i18n = []
        shown = grp[:3]
        rest = grp[3:]
        for idx, c in enumerate(shown):
            s_titles = [s["title_en"][:44] for s in c["stories"][:2]]
            s_titles_ta = [s["title_ta"][:44] for s in c["stories"][:2]]
            nodes_en.append({
                "title": f"{c['khanda_label_en'][:24]}: {c['title_en'][:44]}",
                "badge": f"CH {c['num']} · {c['story_count']} STORIES",
                "lines": s_titles or [c["title_en"][:52]],
                "accent": acc,
                "level": 4,
                "dashed": False,
                "edge_label": f"Part {c['num']}",
            })
            nodes_i18n.append({
                "badge": {
                    "en": f"CH {c['num']} · {c['story_count']} STORIES",
                    "ta": f"பகுதி {c['num']} · {c['story_count']} கதைகள்",
                    "hi": f"अध्याय {c['num']} · {c['story_count']} कथाएँ",
                    "te": f"అధ్యాయం {c['num']} · {c['story_count']} కథలు",
                },
                "title": {
                    "en": f"{c['khanda_label_en'][:22]}: {c['title_en'][:44]}",
                    "ta": f"{c['khanda_label_ta'][:22]}: {c['title_ta'][:44]}",
                    "hi": f"अध्याय {c['num']}: {c['title_hi'][:44]}",
                    "te": f"అధ్యాయం {c['num']}: {c['title_te'][:44]}",
                },
                "lines": {
                    "en": s_titles or [c["title_en"][:52]],
                    "ta": s_titles_ta or [c["title_ta"][:52]],
                    "hi": s_titles or [c["title_hi"][:52]],
                    "te": s_titles or [c["title_te"][:52]],
                },
                "accent": acc,
                "level": 4,
                "dashed": False,
            })
        if rest:
            r_nums = f"{rest[0]['num']}–{rest[-1]['num']}" if len(rest) > 1 else str(rest[0]["num"])
            r_stories = sum(x["story_count"] for x in rest)
            r_names = " · ".join(x["title_en"][:28] for x in rest[:2])
            r_names_ta = " · ".join(x["title_ta"][:28] for x in rest[:2])
            nodes_en.append({
                "title": f"Ch {r_nums}: {r_names[:50]}",
                "badge": f"CH {r_nums} · {r_stories} STORIES",
                "lines": [f"{len(rest)} canonical sections · {r_stories} unabridged episodes"],
                "accent": acc,
                "level": 4,
                "dashed": True,
                "edge_label": f"Ch {r_nums}",
            })
            nodes_i18n.append({
                "badge": {
                    "en": f"CH {r_nums} · {r_stories} STORIES",
                    "ta": f"பகுதி {r_nums} · {r_stories} கதைகள்",
                    "hi": f"अध्याय {r_nums} · {r_stories} कथाएँ",
                    "te": f"అధ్యాయం {r_nums} · {r_stories} కథలు",
                },
                "title": {
                    "en": f"Ch {r_nums}: {r_names[:50]}",
                    "ta": f"பகுதி {r_nums}: {r_names_ta[:50]}",
                    "hi": f"अध्याय {r_nums}: {r_names[:50]}",
                    "te": f"అధ్యాయం {r_nums}: {r_names[:50]}",
                },
                "lines": {
                    "en": [f"{len(rest)} canonical sections · {r_stories} unabridged episodes"],
                    "ta": [f"{len(rest)} மூலப் பிரிவுகள் · {r_stories} விரிவான கதைகள்"],
                    "hi": [f"{len(rest)} प्रामाणिक खंड · {r_stories} कथाएँ"],
                    "te": [f"{len(rest)} ప్రామాణిక భాగాలు · {r_stories} కథలు"],
                },
                "accent": acc,
                "level": 4,
                "dashed": True,
            })

        pillars_en.append({
            "kicker": f"PILLAR {roman[gi]} · {range_label_en.upper()}",
            "title": first_c["title_en"][:52],
            "accent": acc,
            "edge_label": range_label_en,
            "lead": {
                "badge": f"LEVEL 3 · {range_label_en.upper()}",
                "title": f"{first_c['khanda_label_en']} to {last_c['khanda_label_en']}"[:58],
                "lines": [first_c["title_en"][:58], last_c["title_en"][:58]],
            },
            "nodes": nodes_en,
        })
        pillars_i18n.append({
            "kicker": {
                "en": f"PILLAR {roman[gi]}",
                "ta": f"தூண் {roman[gi]}",
                "hi": f"स्तम्भ {roman[gi]}",
                "te": f"స్తంభం {roman[gi]}",
            },
            "title": {
                "en": first_c["title_en"][:52],
                "ta": first_c["title_ta"][:52],
                "hi": first_c["title_hi"][:52],
                "te": first_c["title_te"][:52],
            },
            "accent": acc,
            "edge_label": {
                "en": range_label_en,
                "ta": range_label_ta,
                "hi": f"अ. {first_c['num']}–{last_c['num']}",
                "te": f"అ. {first_c['num']}–{last_c['num']}",
            },
            "lead": {
                "badge": {
                    "en": f"LEVEL 3 · {range_label_en.upper()}",
                    "ta": f"நிலை 3 · {range_label_ta}",
                    "hi": f"स्तर 3 · अ. {first_c['num']}–{last_c['num']}",
                    "te": f"స్థాయి 3 · అ. {first_c['num']}–{last_c['num']}",
                },
                "title": {
                    "en": f"{first_c['khanda_label_en']} — {last_c['khanda_label_en']}"[:56],
                    "ta": f"{first_c['khanda_label_ta']} — {last_c['khanda_label_ta']}"[:56],
                    "hi": f"अध्याय {first_c['num']}–{last_c['num']}: {first_c['title_hi'][:38]}",
                    "te": f"అధ్యాయం {first_c['num']}–{last_c['num']}: {first_c['title_te'][:38]}",
                },
                "lines": {
                    "en": [first_c["title_en"][:58], last_c["title_en"][:58]],
                    "ta": [first_c["title_ta"][:58], last_c["title_ta"][:58]],
                    "hi": [first_c["title_hi"][:58], last_c["title_hi"][:58]],
                    "te": [first_c["title_te"][:58], last_c["title_te"][:58]],
                },
                "accent": acc,
            },
            "nodes": nodes_i18n,
        })

    spec_en = {
        "book_key": key,
        "slug": slug,
        "title": f"{epic['title_en']} — Unabridged Multi-Source Story Atlas",
        "subtitle_footer": f"BOOK {key} · {epic.get('guna_group_en', 'MAHAPURANA & ITIHASA').upper()}",
        "sources": compiled["sources_line"][:125],
        "artwork": str(CHAPTER_IMG_DIR / cover_img),
        "root": {
            "badge": f"LEVEL 1 · BOOK {key} UNABRIDGED CANON",
            "title": epic["title_en"],
            "lines": [
                f"{epic.get('canonical_structure_en', '')} · {compiled['total_stories']} Unabridged Stories",
                epic.get("narrator_listener_en", "")[:92],
            ],
            "accent": cmeta["accent"],
        },
        "pillars": pillars_en,
        "synthesis": {
            "badge": "GURU KULA DESAM · UNABRIDGED MULTI-SOURCE EDITION",
            "title": f"Living the Timeless Stories of {epic.get('short_en') or epic['title_en']}",
            "lines": [
                "Synthesized from Sanskrit Mahapuranas, Archive.org Public-Domain Editions & Tamil Living Traditions",
                "Unlimited Lazy-Sharded Reader · 7W Inquiry · Adhyatmic Symbolism · AI Guru Dialogue",
            ],
            "accent": "gold",
        },
    }

    spec_i18n = {
        "book_key": key,
        "slug": slug,
        "artwork_web": f"assets/chapters/{cover_img}",
        "title": {
            "en": f"{epic['title_en']} — Unabridged Story Atlas",
            "ta": f"{epic['title_ta']} — முழுப் புராணக் கதை வரைபடம்",
            "hi": f"{epic.get('title_hi') or epic['title_en']} — सम्पूर्ण कथा मानचित्र",
            "te": f"{epic.get('title_te') or epic['title_en']} — సంపూర్ణ కథా చిత్రపటం",
        },
        "subtitle_footer": {
            "en": f"BOOK {key} · {epic.get('guna_group_en', 'MAHAPURANA & ITIHASA')}",
            "ta": f"நூல் {key} · {epic.get('guna_group_ta', 'மகாபுராணம் & இதிகாசம்')}",
            "hi": f"पुस्तक {key} · महापुराण एवं इतिहास विश्वकोश",
            "te": f"పుస్తకం {key} · మహాపురాణ & ఇతిహాస విజ్ఞాన కోశం",
        },
        "sources": {
            "en": compiled["sources_line"][:140],
            "ta": compiled["sources_line"][:140],
            "hi": compiled["sources_line"][:140],
            "te": compiled["sources_line"][:140],
        },
        "root": {
            "badge": {
                "en": f"BOOK {key} · {epic.get('canonical_structure_en', '')}",
                "ta": f"நூல் {key} · {epic.get('canonical_structure_ta', '')}",
                "hi": f"पुस्तक {key} · {epic.get('canonical_structure_en', '')}",
                "te": f"పుస్తకం {key} · {epic.get('canonical_structure_en', '')}",
            },
            "title": {
                "en": epic["title_en"],
                "ta": epic["title_ta"],
                "hi": epic.get("title_hi") or epic["title_en"],
                "te": epic.get("title_te") or epic["title_en"],
            },
            "lines": {
                "en": [f"{compiled['total_chapters']} Canonical Sections · {compiled['total_stories']} Unabridged Stories", epic.get("narrator_listener_en", "")[:92]],
                "ta": [f"{compiled['total_chapters']} மூலப் பிரிவுகள் · {compiled['total_stories']} விரிவான கதைகள்", epic.get("narrator_listener_ta", "")[:92]],
                "hi": [f"{compiled['total_chapters']} प्रामाणिक खंड · {compiled['total_stories']} सम्पूर्ण कथाएँ", epic.get("narrator_listener_en", "")[:92]],
                "te": [f"{compiled['total_chapters']} ప్రామాణిక భాగాలు · {compiled['total_stories']} సంపూర్ణ కథలు", epic.get("narrator_listener_en", "")[:92]],
            },
            "accent": cmeta["accent"],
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
                "en": f"Unabridged Multi-Source Wisdom of {epic.get('short_en') or epic['title_en']}",
                "ta": f"{epic['title_ta']} — பன்முக மூலக் கதைகள் & வாழ்வியல் தெளிவு",
                "hi": f"{epic.get('title_hi') or epic['title_en']} — बहु-स्रोत कथा एवं जीवन-दर्शन",
                "te": f"{epic.get('title_te') or epic['title_en']} — బహుళ-మూల కథలు & జీవన దర్శనం",
            },
            "lines": {
                "en": ["Sanskrit Mahapuranas, Archive.org Public-Domain Editions & Tamil Heritage", "Instant Lazy-Sharded Unabridged Reader + AI Guru Guided Exploration"],
                "ta": ["வடமொழி மகாபுராணங்கள், Archive.org பொது நூலகம் & தமிழ் மரபு", "தடையற்ற முழுப் புராண வாசிப்பகம் + AI குரு வழிகாட்டல்"],
                "hi": ["संस्कृत महापुराण, Archive.org लोक-संग्रह एवं तमिल परंपरा", "त्वरित असीमित रीडर + AI गुरु संवाद"],
                "te": ["సంస్కృత మహాపురాణాలు, Archive.org ఉచిత గ్రంథాలు & తమిళ సంప్రదాయం", "వేగవంతమైన అపరిమిత రీడర్ + AI గురు సంభాషణ"],
            },
            "accent": "gold",
        },
    }

    drawio_rel = f"assets/diagrams/scroll_atlas/book_{key}_{slug}.drawio"
    jpg_rel = f"assets/diagrams/scroll_atlas/book_{key}_{slug}.jpg"
    pdf_rel = f"assets/diagrams/scroll_atlas/book_{key}_{slug}.pdf"

    if not dry_run:
        diag_dir = REPO / "data" / "diagrams"
        diag_i18n_dir = REPO / "data" / "diagrams_i18n"
        atlas_dir = REPO / "assets" / "diagrams" / "scroll_atlas"
        diag_dir.mkdir(parents=True, exist_ok=True)
        diag_i18n_dir.mkdir(parents=True, exist_ok=True)
        atlas_dir.mkdir(parents=True, exist_ok=True)

        spec_path = diag_dir / f"book_{key}.json"
        spec_path.write_text(json.dumps(spec_en, ensure_ascii=False, indent=2), encoding="utf-8")
        (diag_i18n_dir / f"book_{key}.json").write_text(json.dumps(spec_i18n, ensure_ascii=False, indent=2), encoding="utf-8")

        if not skip_drawio:
            drawio_out = REPO / drawio_rel
            try:
                if str(REPO / "scripts") not in sys.path:
                    sys.path.insert(0, str(REPO / "scripts"))
                import scroll_atlas_engine  # type: ignore
                if hasattr(scroll_atlas_engine, "build_drawio"):
                    xml_str = scroll_atlas_engine.build_drawio(spec_en)
                    drawio_out.write_text(xml_str, encoding="utf-8")
                else:
                    import subprocess
                    subprocess.run(
                        [sys.executable, str(REPO / "scripts" / "scroll_atlas_engine.py"), str(spec_path), str(drawio_out)],
                        check=False,
                        cwd=str(REPO),
                    )
            except Exception as exc:
                print(f"  [warn] DrawIO generation skipped for book {key}: {exc}", file=sys.stderr)

    return {
        "jpg": jpg_rel if (REPO / jpg_rel).exists() else f"assets/chapters/{cover_img}",
        "pdf": pdf_rel if (REPO / pdf_rel).exists() else "",
        "drawio": drawio_rel if (REPO / drawio_rel).exists() else "",
    }


def extract_v24_chrome() -> tuple[str, str]:
    """Extract live v24.0 <header>...</header> and <footer>...</footer> from comparative/index.html,
    rewriting '../' relative links to '../../' for books/<slug>/index.html."""
    ref_file = REPO / "comparative" / "index.html"
    if not ref_file.exists():
        return "<header class='vwa-header'></header>", "<footer class='vwa-footer'></footer>"
    raw = ref_file.read_text(encoding="utf-8")
    hm = re.search(r"(<header class=\"vwa-header[\s\S]*?</header>)", raw)
    fm = re.search(r"(<footer class=\"vwa-footer[\s\S]*?</footer>)", raw)
    header_html = hm.group(1) if hm else "<header class='vwa-header'></header>"
    footer_html = fm.group(1) if fm else "<footer class='vwa-footer'></footer>"

    # Rewrite relative paths from depth-1 (../) to depth-2 (../../)
    def bump_depth(fragment: str) -> str:
        fragment = fragment.replace('href="../', 'href="../../')
        fragment = fragment.replace('src="../', 'src="../../')
        # Set Library trigger active and remove active from AI Gurus
        fragment = fragment.replace('href="../../gurus/" class="vwa-mega-trigger active"', 'href="../../gurus/" class="vwa-mega-trigger"')
        return fragment

    return bump_depth(header_html), bump_depth(footer_html)


def render_book_html(compiled: dict[str, Any], header_html: str, footer_html: str, atlas_paths: dict[str, str]) -> str:
    """Render dedicated books/<slug>/index.html matching v24.0 chrome + Unabridged Story Reader CTA."""
    key = compiled["key"]
    slug = compiled["slug"]
    epic = compiled["epic"]
    man = compiled["manifest"]
    cmeta = compiled["cmeta"]
    cover_img = compiled["cover_img"]
    e = html.escape

    title_en = e(man["title_en"])
    title_ta = e(man["title_ta"])
    title_hi = e(man["title_hi"])
    title_te = e(man["title_te"])
    sub_en = e(man["subtitle_en"])
    sub_ta = e(man["subtitle_ta"])
    sub_hi = e(man["subtitle_hi"])
    sub_te = e(man["subtitle_te"])
    guna_en = e(man["guna_group_en"] or "Mahapurana & Itihasa Canon")
    guna_ta = e(man["guna_group_ta"] or "மகாபுராண & இதிகாசக் கருவூலம்")
    struct_en = e(man["canonical_structure_en"] or f"{compiled['total_chapters']} Chapters")
    struct_ta = e(man["canonical_structure_ta"] or f"{compiled['total_chapters']} பகுதிகள்")
    narr_en = e(man["narrator_listener_en"] or "Classical Vedic Sage Dialogue")
    narr_ta = e(man["narrator_listener_ta"] or "வேத முனிவர் உரையாடல்")
    guru_id = e(man["guru_id"] or "rishi-vasishtar")
    verses_fmt = f"{man['canonical_verses']:,}" if man.get("canonical_verses") else "Unabridged"

    overview_html = "".join(
        f'<p style="margin:0 0 10px;font-size:0.94rem;line-height:1.72;color:var(--ink-2);">{e(p)}</p>'
        for p in (man.get("overview_paragraphs") or [man["subtitle_en"]])
    )

    # Multi-source cards (Archive.org + Canonical Web + Editorial + Drive Notebooks)
    source_rows = []
    for s in (man.get("sources") or [])[:8]:
        sname = e(s.get("name", ""))
        strad = e(s.get("tradition", ""))
        surl = e(s.get("url", ""))
        snote = e(s.get("note", ""))
        link_open = f'<a href="{surl}" target="_blank" rel="noopener" style="color:var(--crimson);font-weight:700;text-decoration:none;">{sname} ↗</a>' if surl else f'<strong>{sname}</strong>'
        source_rows.append(
            f'<li style="margin-bottom:8px;line-height:1.55;">{link_open} '
            f'<span style="color:var(--ink-muted);font-size:0.84rem;">— {strad}</span>'
            f'{f"<div style=margin-top:2px;font-size:0.82rem;color:var(--ink-2);>{snote}</div>" if snote else ""}'
            f'</li>'
        )
    nb_count = len(man.get("drive_notebooks") or [])
    if nb_count:
        source_rows.append(
            f'<li style="margin-bottom:4px;"><strong>Gurukulam Research Notebooks ({nb_count} matched manuscripts)</strong> '
            f'— <a href="../../notebooks/" style="color:var(--crimson);font-weight:600;">Explore 3,053 Searchable Notebooks →</a></li>'
        )
    sources_list_html = f'<ul style="margin:8px 0 0;padding-left:18px;font-size:0.88rem;">{"".join(source_rows)}</ul>'

    # Chapters accordion (ALL canonical chapters!)
    acc_blocks = []
    for idx, c in enumerate(man["chapters_toc"]):
        cnum = c["num"]
        is_open = " open" if idx == 0 else ""
        story_lis = []
        for s in c["stories"]:
            snum = s["num"]
            story_lis.append(
                f'<li><a class="vwa-lesson-link" href="../../puranas/reader.html?epic={e(slug)}&amp;ch={cnum}&amp;story={snum}">'
                f'<span style="display:flex;align-items:baseline;gap:10px;">'
                f'<span class="vwa-lesson-code">{cnum}.{snum}</span>'
                f'<span><strong><span class="t-en">{e(s["title_en"])}</span>'
                f'<span class="t-ta">{e(s["title_ta"])}</span>'
                f'<span class="t-hi">{e(s["title_en"])}</span>'
                f'<span class="t-te">{e(s["title_en"])}</span></strong></span></span>'
                f'<span style="font-size:0.78rem;color:var(--crimson);font-weight:700;white-space:nowrap;">'
                f'<span class="t-en">Read Story →</span><span class="t-ta">கதை படி →</span>'
                f'<span class="t-hi">कथा पढ़ें →</span><span class="t-te">కథ చదవండి →</span></span></a></li>'
            )
        acc_blocks.append(f"""<details class="vwa-ch-acc"{is_open}>
              <summary>
                <div>
                  <span class="vwa-ch-num"><span class="t-en">{e(c['khanda_label_en'])} · {c['story_count']} Stories ({c['canonical_adhyayas']} Adhyayas)</span><span class="t-ta">{e(c['khanda_label_ta'])} · {c['story_count']} கதைகள் ({c['canonical_adhyayas']} அத்தியாயங்கள்)</span><span class="t-hi">{e(c['khanda_label_en'])} · {c['story_count']} कथाएँ</span><span class="t-te">{e(c['khanda_label_en'])} · {c['story_count']} కథలు</span></span>
                  <div class="vwa-ch-title"><span class="t-en">{e(c['title_en'])}</span><span class="t-ta">{e(c['title_ta'])}</span><span class="t-hi">{e(c['title_hi'])}</span><span class="t-te">{e(c['title_te'])}</span></div>
                </div>
                <span style="font-size:0.8rem;color:var(--ink-muted);">▾</span>
              </summary>
              <div class="vwa-ch-body">
                <p class="vwa-ch-intro"><span class="t-en">{e(c['intro_en'])}</span><span class="t-ta">{e(c['intro_ta'])}</span><span class="t-hi">{e(c['intro_en'])}</span><span class="t-te">{e(c['intro_en'])}</span></p>
                <div class="gkd-ch-infographic-mount" data-book-key="{e(key)}" data-ch-index="{idx}"></div>
                <ul class="vwa-lesson-list">{''.join(story_lis)}</ul>
                <div style="margin-top:14px;display:flex;gap:10px;flex-wrap:wrap;">
                  <a class="vwa-btn vwa-btn-crimson vwa-btn-sm" href="../../puranas/reader.html?epic={e(slug)}&amp;ch={cnum}"><span class="t-en">Open {e(c['khanda_label_en'])} in Unabridged Reader →</span><span class="t-ta">{e(c['khanda_label_ta'])} — முழு வாசிப்பகத்தில் திற →</span><span class="t-hi">सम्पूर्ण रीडर में खोलें →</span><span class="t-te">సంపూర్ణ రీడర్‌లో తెరవండి →</span></a>
                  <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="../../reader/?book={e(key)}&amp;ch={cnum}"><span class="t-en">Gurukulam Textbook View</span><span class="t-ta">குருகுலப் பாடநூல் பார்வை</span><span class="t-hi">पाठ्यपुस्तक दृश्य</span><span class="t-te">పాఠ్యపుస్తక వీక్షణ</span></a>
                </div>
              </div>
            </details>""")

    drawio_btn = (
        f'<a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="../../{e(atlas_paths["drawio"])}" download>'
        f'<span class="t-en">Editable .drawio</span><span class="t-ta">.drawio கோப்பு</span>'
        f'<span class="t-hi">संपादन योग्य .drawio</span><span class="t-te">సవరించదగిన .drawio</span></a>'
        if atlas_paths.get("drawio") else ""
    )

    return f"""<!DOCTYPE html>
<html lang="en" data-lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{title_en} ({title_ta}) | Guru Kula Desam — Duty. Dignity. Discipline.</title>
  <meta name="description" content="{sub_en}">
  <link rel="icon" type="image/png" href="../../assets/logo.png">
  <script>
    (function(){{
      try {{
        var p = new URLSearchParams(location.search).get("lang");
        var ok = (p === "ta" || p === "en" || p === "hi" || p === "te");
        var saved = localStorage.getItem("vwa_lang_v5");
        var l = ok ? p : ((saved === "ta" || saved === "en" || saved === "hi" || saved === "te") ? saved : "en");
        document.documentElement.dataset.lang = l;
        document.documentElement.lang = l;
        var sess = JSON.parse(localStorage.getItem("gkd_auth_session_v1") || "null");
        document.documentElement.dataset.role = (sess && sess.role) ? sess.role : "admin";
        var pr = JSON.parse(localStorage.getItem("gkd_user_prefs_v1") || "{{}}");
        if (pr.theme) document.documentElement.dataset.theme = pr.theme;
        if (pr.mandala) document.documentElement.dataset.mandala = pr.mandala;
        if (pr.tamilFont) document.documentElement.dataset.tamilFont = pr.tamilFont;
        if (pr.reducedMotion) document.documentElement.dataset.reducedMotion = "1";
        if (pr.fontScale) document.documentElement.style.fontSize = pr.fontScale + "%";
      }} catch(e) {{}}
    }})();
  </script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800;900&family=Inter:wght@400;500;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&family=Noto+Serif+Devanagari:wght@700;800;900&family=Noto+Sans+Tamil:wght@400;500;600;700&family=Noto+Serif+Tamil:wght@600;800;900&family=Noto+Sans+Telugu:wght@400;600;700&family=Noto+Serif+Telugu:wght@700;800;900&family=Playfair+Display:wght@600;700&family=Tiro+Tamil:ital@0;1&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="../../assets/css/editorial.css?v=24.0">
</head>
<body class="vwa-site">
  {header_html}

  <main style="flex:1;">
    <section class="vwa-section-sm">
      <div class="vwa-container">
        <nav class="vwa-breadcrumb">
          <a href="../../"><span class="t-en">Home</span><span class="t-ta">முகப்பு</span><span class="t-hi">मुखपृष्ठ</span><span class="t-te">హోమ్</span></a>
          <span>/</span>
          <a href="../../puranas/"><span class="t-en">Puranas &amp; Itihasas</span><span class="t-ta">புராணங்கள் &amp; இதிகாசங்கள்</span><span class="t-hi">पुराण एवं इतिहास</span><span class="t-te">పురాణాలు &amp; ఇతిహాసాలు</span></a>
          <span>/</span>
          <span><span class="t-en">{title_en}</span><span class="t-ta">{title_ta}</span><span class="t-hi">{title_hi}</span><span class="t-te">{title_te}</span></span>
        </nav>

        <div class="vwa-book-detail-grid">
          <aside class="vwa-book-sticky">
            <div class="vwa-book-hero-cover">
              <span class="gkd-cover-dual">
                <img src="../../assets/chapters/{e(cover_img)}" alt="{title_en}" loading="lazy">
              </span>
            </div>
            <div class="vwa-action-card">
              <a class="vwa-btn vwa-btn-crimson" style="font-weight:700;box-shadow:0 4px 14px rgba(153,27,27,0.22);" href="../../puranas/reader.html?epic={e(slug)}&amp;ch=1">
                <span class="t-en">Open Unabridged Multi-Source Story Reader →</span>
                <span class="t-ta">முழுப் புராணக் கதை வாசிப்பகத்தைத் திற →</span>
                <span class="t-hi">सम्पूर्ण बहु-स्रोत कथा रीडर खोलें →</span>
                <span class="t-te">సంపూర్ణ బహుళ-మూల కథా రీడర్ తెరవండి →</span>
              </a>
              <a class="vwa-btn vwa-btn-outline" href="../../reader/?book={e(key)}&amp;ch=1">
                <span class="t-en">Read in Gurukulam Textbook Reader</span>
                <span class="t-ta">குருகுலப் பாடநூல் வாசிப்பகத்தில் படி</span>
                <span class="t-hi">गुरुकुल पाठ्यपुस्तक रीडर में पढ़ें</span>
                <span class="t-te">గురుకుల పాఠ్యపుస్తక రీడర్‌లో చదవండి</span>
              </a>
              <a class="vwa-btn vwa-btn-outline" href="../../gurus/?guru={guru_id}&amp;q={e(man['title_en'])}">
                <span class="t-en">Ask an AI Guru About This Epic →</span>
                <span class="t-ta">இப்புராணம் குறித்து AI குருவிடம் கேட்க →</span>
                <span class="t-hi">इस ग्रंथ पर AI गुरु से पूछें →</span>
                <span class="t-te">ఈ గ్రంథంపై AI గురువును అడగండి →</span>
              </a>
              <button type="button" id="vwaBookPlanBtn" class="vwa-btn vwa-btn-outline" data-plan-book="{e(key)}" data-plan-level="6">
                <span class="t-en">Add to Study Plan</span><span class="t-ta">பாடத்திட்டத்தில் சேர்</span><span class="t-hi">अध्ययन योजना में जोड़ें</span><span class="t-te">అధ్యయన ప్రణాళికలో చేర్చండి</span>
              </button>
              <div class="vwa-meta-list">
                <div class="vwa-meta-row"><span><span class="t-en">Book Code</span><span class="t-ta">நூல் எண்</span><span class="t-hi">पुस्तक संख्या</span><span class="t-te">పుస్తక సంఖ్య</span></span><strong>Book {e(key)} · Unabridged</strong></div>
                <div class="vwa-meta-row"><span><span class="t-en">Canonical Verses</span><span class="t-ta">மூல ஸ்லோகங்கள்</span><span class="t-hi">मूल श्लोक</span><span class="t-te">మూల శ్లోకాలు</span></span><strong>{verses_fmt}</strong></div>
                <div class="vwa-meta-row"><span><span class="t-en">Structure</span><span class="t-ta">அமைப்பு</span><span class="t-hi">संरचना</span><span class="t-te">నిర్మాణం</span></span><strong><span class="t-en">{struct_en}</span><span class="t-ta">{struct_ta}</span><span class="t-hi">{struct_en}</span><span class="t-te">{struct_en}</span></strong></div>
                <div class="vwa-meta-row"><span><span class="t-en">Chapters / Stories</span><span class="t-ta">பகுதிகள் / கதைகள்</span><span class="t-hi">खंड / कथाएँ</span><span class="t-te">భాగాలు / కథలు</span></span><strong>{compiled['total_chapters']} · {compiled['total_stories']} Stories</strong></div>
                <div class="vwa-meta-row"><span><span class="t-en">Access</span><span class="t-ta">அணுகல்</span><span class="t-hi">पहुँच</span><span class="t-te">అందుబాటు</span></span><strong style="color:var(--emerald);"><span class="t-en">Open Access · Unlimited Shards</span><span class="t-ta">அனைவருக்கும் இலவசம்</span><span class="t-hi">मुक्त पहुँच</span><span class="t-te">ఉచిత ప్రవేశం</span></strong></div>
              </div>
            </div>
          </aside>

          <div>
            <a class="vwa-crest-pill" href="../../puranas/" style="margin-bottom:14px;background:#FBF6F1;border-color:#E3CEB9;">
              <span class="vwa-dot" style="background:{cmeta['ribbon']};border:1px solid {cmeta['ribbon']};"></span>
              <span class="t-en">{guna_en} · Book {e(key)}</span>
              <span class="t-ta">{guna_ta} · நூல் {e(key)}</span>
              <span class="t-hi">{guna_en} · पुस्तक {e(key)}</span>
              <span class="t-te">{guna_en} · పుస్తకం {e(key)}</span>
            </a>

            <h1 class="vwa-h1" style="margin-bottom:8px;">
              <span class="t-en">{title_en}</span>
              <span class="t-ta">{title_ta}</span>
              <span class="t-hi">{title_hi}</span>
              <span class="t-te">{title_te}</span>
            </h1>
            <p style="font-size:1.08rem;color:var(--ink-2);margin:0 0 18px;line-height:1.6;">
              <span class="t-en">{sub_en}</span>
              <span class="t-ta">{sub_ta}</span>
              <span class="t-hi">{sub_hi}</span>
              <span class="t-te">{sub_te}</span>
            </p>

            <div class="vwa-card" style="padding:18px 22px;margin-bottom:18px;background:linear-gradient(135deg,#FFFDF7 0%,#F9F3E3 100%);border-left:4px solid #D97706;">
              <div class="vwa-eyebrow" style="margin-bottom:6px;color:#92400E;">
                <span class="t-en">Sacred Anchor Invocation · {narr_en}</span>
                <span class="t-ta">புனித மங்கல வாக்கு · {narr_ta}</span>
                <span class="t-hi">मंगल स्तुति · {narr_en}</span>
                <span class="t-te">మంగళ స్తుతి · {narr_en}</span>
              </div>
              <p style="margin:0 0 6px;font-family:var(--font-serif);font-size:1.02rem;font-weight:700;color:var(--ink);">{e(man['anchor_verse_ta'])}</p>
              <p style="margin:0;font-size:0.86rem;font-style:italic;color:var(--ink-2);">{e(man['anchor_translit'])}</p>
            </div>

            <div class="vwa-card" style="padding:20px 22px;margin-bottom:18px;background:var(--bg-soft);">
              <div class="vwa-eyebrow" style="margin-bottom:8px;">
                <span class="t-en">Overview &amp; Multi-Source Synthesis</span>
                <span class="t-ta">நூல் அறிமுகம் &amp; பன்முக மூல இணைப்பு</span>
                <span class="t-hi">अवलोकन एवं बहु-स्रोत संश्लेषण</span>
                <span class="t-te">పరిచయం &amp; బహుళ-మూల సంశ్లేషణ</span>
              </div>
              {overview_html}
            </div>

            <div class="vwa-card" style="padding:18px 22px;margin-bottom:22px;">
              <div class="vwa-eyebrow" style="margin-bottom:4px;">
                <span class="t-en">Verified Primary &amp; Public-Domain Sources ({len(man.get('sources') or [])} Traditions &amp; Editions)</span>
                <span class="t-ta">அங்கீகரிக்கப்பட்ட மூல நூல்கள் &amp; பொது ஆவணங்கள்</span>
                <span class="t-hi">प्रामाणिक एवं लोक-संग्रह स्रोत</span>
                <span class="t-te">ప్రామాణిక &amp; ఉచిత పబ్లిక్ డొమైన్ మూలాలు</span>
              </div>
              {sources_list_html}
            </div>

            <div id="visual-scroll-atlas" style="margin:22px 0 26px;">
              <figure class="vwa-card" style="padding:18px 20px;margin:0 0 18px;background:#ffffff;border:1px solid #cbd5e1;break-inside:avoid;">
                <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:12px;">
                  <div>
                    <div class="vwa-eyebrow" style="margin-bottom:3px;color:#1e40af;"><span class="t-en">Illuminated Visual Scroll Atlas · Epic Architecture</span><span class="t-ta">காட்சி ஓலைச்சுவடி வரைபடம் · புராண அமைப்பு</span><span class="t-hi">सचित्र ताड़पत्र मानचित्र · ग्रंथ रूपरेखा</span><span class="t-te">సచిత్ర తాళపత్ర చిత్రపటం · గ్రంథ నక్షా</span></div>
                    <figcaption style="font-size:1.02rem;font-weight:800;color:#0f172a;margin:0;"><span class="t-en">{title_en}</span><span class="t-ta">{title_ta}</span><span class="t-hi">{title_hi}</span><span class="t-te">{title_te}</span></figcaption>
                  </div>
                  <div style="display:flex;gap:8px;flex-wrap:wrap;">
                    <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" data-open-atlas-modal="book_{e(key)}"><span class="t-en">Zoom &amp; Explore</span><span class="t-ta">பெரிதாக்கிப் பார்</span><span class="t-hi">ज़ूम करके देखें</span><span class="t-te">జూమ్ చేసి చూడండి</span></button>
                    {drawio_btn}
                  </div>
                </div>
                <div class="gkd-scroll-atlas-mount" data-atlas-spec="book_{e(key)}">
                  <img src="../../{e(atlas_paths['jpg'])}" alt="{title_en}" loading="lazy" style="width:100%;height:auto;display:block;border-radius:8px;">
                </div>
              </figure>
            </div>

            <div style="display:flex;justify-content:space-between;align-items:flex-end;flex-wrap:wrap;gap:12px;margin-top:24px;">
              <div>
                <div class="vwa-eyebrow" style="margin-bottom:4px;"><span class="t-en">Complete Unabridged Table of Contents</span><span class="t-ta">முழுப் பொருளடக்கம்</span><span class="t-hi">सम्पूर्ण विषय-सूची</span><span class="t-te">సంపూర్ణ విషయ సూచిక</span></div>
                <h2 class="vwa-h2" style="margin:0;"><span class="t-en">All {compiled['total_chapters']} Canonical Sections · {compiled['total_stories']} Iconic Stories</span><span class="t-ta">{compiled['total_chapters']} மூலப் பிரிவுகள் · {compiled['total_stories']} முழுக் கதைகள்</span><span class="t-hi">सभी {compiled['total_chapters']} खंड · {compiled['total_stories']} कथाएँ</span><span class="t-te">అన్ని {compiled['total_chapters']} భాగాలు · {compiled['total_stories']} కథలు</span></h2>
              </div>
              <div style="display:flex;gap:10px;align-items:center;">
                <button type="button" id="vwaToggleSyllabusBtn" class="vwa-btn vwa-btn-outline vwa-btn-sm"><span class="t-en">Expand All Sections</span><span class="t-ta">அனைத்தையும் விரி</span><span class="t-hi">सभी खंड खोलें</span><span class="t-te">అన్ని భాగాలను విస్తరించండి</span></button>
                <a class="vwa-section-link" href="../../puranas/reader.html?epic={e(slug)}&amp;ch=1"><span class="t-en">Unabridged Reader →</span><span class="t-ta">முழு வாசிப்பகம் →</span><span class="t-hi">सम्पूर्ण रीडर →</span><span class="t-te">సంపూర్ణ రీడర్ →</span></a>
              </div>
            </div>

            <div class="vwa-syllabus">
              {''.join(acc_blocks)}
            </div>
          </div>
        </div>
      </div>
    </section>
  </main>

  {footer_html}

  <script>window.VWA_ROOT = "../..";</script>
  <script src="../../assets/js/editorial.js?v=24.0"></script>
  <script src="../../assets/js/scroll-atlas-viewer.js?v=12.1" defer></script>
  <script src="../../assets/js/chapter-infographic-engine.js?v=2.0" defer></script>
</body>
</html>
"""


def upsert_by_key(items: list[dict[str, Any]], new_entries: list[dict[str, Any]], key_field: str = "key") -> list[dict[str, Any]]:
    by_k = {str(x.get(key_field)): idx for idx, x in enumerate(items)}
    out = list(items)
    for ent in new_entries:
        k = str(ent[key_field])
        if k in by_k:
            out[by_k[k]] = ent
        else:
            by_k[k] = len(out)
            out.append(ent)
    return out


def register_sitewide_indexes(compiled_list: list[dict[str, Any]], atlas_map: dict[str, dict[str, str]], dry_run: bool = False) -> None:
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    now_rev = datetime.now(timezone.utc).strftime("%Y.%m.%d.01")

    # 1. data/puranas/catalog.json & data/puranas/story_search_index.json
    purana_catalog_entries = []
    all_search_entries: list[dict[str, Any]] = []
    for c in compiled_list:
        man = c["manifest"]
        purana_catalog_entries.append({
            "key": c["key"],
            "slug": c["slug"],
            "category": c["category"],
            "guna_group_en": man["guna_group_en"],
            "guna_group_ta": man["guna_group_ta"],
            "title_en": man["title_en"],
            "title_ta": man["title_ta"],
            "title_hi": man["title_hi"],
            "title_te": man["title_te"],
            "short_en": man["short_en"],
            "subtitle_en": man["subtitle_en"],
            "subtitle_ta": man["subtitle_ta"],
            "canonical_verses": man["canonical_verses"],
            "canonical_structure_en": man["canonical_structure_en"],
            "canonical_structure_ta": man["canonical_structure_ta"],
            "narrator_listener_en": man["narrator_listener_en"],
            "narrator_listener_ta": man["narrator_listener_ta"],
            "guru_id": man["guru_id"],
            "cover_image": c["cover_img"],
            "ribbon": c["cmeta"]["ribbon"],
            "chapters_count": c["total_chapters"],
            "stories_count": c["total_stories"],
            "estimated_pages": c["estimated_pages"],
            "sources_count": len(man.get("sources") or []),
            "archive_editions_count": len(man.get("archive_org_editions") or []),
            "drive_notebooks_count": len(man.get("drive_notebooks") or []),
            "manifest_path": f"data/puranas/{c['slug']}/manifest.json",
            "reader_url": f"puranas/reader.html?epic={c['slug']}&ch=1",
            "book_page_url": f"books/{c['slug']}/",
            "chapters": [
                {
                    "num": ch["num"],
                    "khanda_label_en": ch["khanda_label_en"],
                    "khanda_label_ta": ch["khanda_label_ta"],
                    "title_en": ch["title_en"],
                    "title_ta": ch["title_ta"],
                    "title_hi": ch["title_hi"],
                    "title_te": ch["title_te"],
                    "story_count": ch["story_count"],
                }
                for ch in man.get("chapters_toc", [])
            ],
        })
        all_search_entries.extend(c["search_entries"])

    purana_catalog = {
        "schema_version": "2026.1",
        "generated_at": now_iso,
        "total_epics": len(purana_catalog_entries),
        "total_chapters": sum(x["chapters_count"] for x in purana_catalog_entries),
        "total_stories": sum(x["stories_count"] for x in purana_catalog_entries),
        "total_canonical_verses": sum(int(x.get("canonical_verses") or 0) for x in purana_catalog_entries),
        "total_estimated_pages": sum(x["estimated_pages"] for x in purana_catalog_entries),
        "unlimited_sharding": True,
        "epics": purana_catalog_entries,
    }
    search_index = {
        "schema_version": "2026.1",
        "generated_at": now_iso,
        "total_stories": len(all_search_entries),
        "stories": all_search_entries,
    }

    if not dry_run:
        pdir = REPO / "data" / "puranas"
        pdir.mkdir(parents=True, exist_ok=True)
        (pdir / "catalog.json").write_text(json.dumps(purana_catalog, ensure_ascii=False, indent=2), encoding="utf-8")
        (pdir / "story_search_index.json").write_text(json.dumps(search_index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    # 2. Idempotently upsert Books 211..234 into data/catalog.json (NEVER touching A..C, 1..98, 99..206!)
    cat_path = REPO / "data" / "catalog.json"
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    existing_by_k = {str(b.get("key")): b for b in cat["books"]}

    new_cat_entries = []
    new_lib_entries = []
    for c in compiled_list:
        k = c["key"]
        slug = c["slug"]
        man = c["manifest"]
        cmeta = c["cmeta"]
        prev = existing_by_k.get(k, {})
        cover_rel = f"assets/chapters/{c['cover_img']}"

        new_cat_entries.append({
            "key": k,
            "portal": "university",
            "tier": "Research",
            "tier_ta": f"மகாபுராண & இதிகாசப் பேரகராதி (நூல் {k})",
            "series": cmeta["series_en"],
            "series_id": cmeta["series_id"],
            "series_num": int(k) - 210,
            "is_vedic": True,
            "is_purana_encyclopedia": True,
            "is_comparative_esoteric": False,
            "title_ta": man["title_ta"],
            "title_en": man["title_en"],
            "title_hi": man["title_hi"],
            "title_te": man["title_te"],
            "short_en": man["short_en"],
            "chapters": c["total_chapters"],
            "lessons": c["total_stories"],
            "has_json": True,
            "cover_thumb": c["cover_img"],
            "cover": cover_rel,
            "pages_color": prev.get("pages_color", c["estimated_pages"]),
            "pdf_color": prev.get("pdf_color", ""),
            "pdf_bw": prev.get("pdf_bw", ""),
            "sources_line": c["sources_line"],
            "chapters_count": c["total_chapters"],
            "lessons_count": c["total_stories"],
            "web_json": f"books/book{k}.json",
            "unabridged_reader_url": f"puranas/reader.html?epic={slug}&ch=1",
            "color_pdf_id": prev.get("color_pdf_id", ""),
            "color_pdf_url": prev.get("color_pdf_url", ""),
            "bw_pdf_id": prev.get("bw_pdf_id", ""),
            "bw_pdf_url": prev.get("bw_pdf_url", ""),
            "revision": now_rev,
            "slug": slug,
            "primary_level": 6,
        })

        new_lib_entries.append({
            "key": k,
            "slug": slug,
            "series": cmeta["series_en"],
            "series_id": cmeta["series_id"],
            "series_num": int(k) - 210,
            "is_vedic": True,
            "is_purana_encyclopedia": True,
            "title_en": man["short_en"],
            "desc_en": man["subtitle_en"],
            "title_ta": man["title_ta"],
            "title_hi": man["title_hi"],
            "title_te": man["title_te"],
            "tier": "Research",
            "cert": "mastery",
            "level": 6,
            "rank_en": "Vedic Wisdom Scholar",
            "rank_ta": "வேத ஞான அறிஞர் (Scholar)",
            "ribbon": cmeta["ribbon"],
            "chapters": c["total_chapters"],
            "cov": {
                "en": cover_rel,
                "ta": cover_rel,
                "hi": cover_rel,
                "te": cover_rel,
            },
        })

    if not dry_run:
        cat["books"] = upsert_by_key(cat["books"], new_cat_entries, "key")
        cat["total_books"] = len(cat["books"])
        cat["total_chapters"] = sum(int(b.get("chapters", 7)) for b in cat["books"])
        cat["total_lessons"] = sum(int(b.get("lessons", 49)) for b in cat["books"])
        cat["updated_at"] = now_iso
        cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=2), encoding="utf-8")

        # 3. data/library_index.json
        lib_path = REPO / "data" / "library_index.json"
        lib = json.loads(lib_path.read_text(encoding="utf-8"))
        lib = upsert_by_key(lib, new_lib_entries, "key")
        lib_path.write_text(json.dumps(lib, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

        # 4. data/chapter_infographics/index.json
        ci_path = REPO / "data" / "chapter_infographics" / "index.json"
        ci_idx = json.loads(ci_path.read_text(encoding="utf-8"))
        for c in compiled_list:
            ci_idx["books"][c["key"]] = {
                "slug": c["slug"],
                "chapters": c["total_chapters"],
                "file": f"data/chapter_infographics/book_{c['key']}.json",
            }
        ci_idx["total_books"] = len(ci_idx["books"])
        ci_idx["total_chapters"] = sum(int(v.get("chapters", 7)) for v in ci_idx["books"].values())
        ci_path.write_text(json.dumps(ci_idx, ensure_ascii=False, indent=2), encoding="utf-8")

        # 5. data/scroll_atlases.json
        sa_path = REPO / "data" / "scroll_atlases.json"
        sa = json.loads(sa_path.read_text(encoding="utf-8"))
        for c in compiled_list:
            k = c["key"]
            ap = atlas_map[k]
            sa["books"][k] = {
                "key": k,
                "slug": c["slug"],
                "title_en": c["manifest"]["title_en"],
                "title_ta": c["manifest"]["title_ta"],
                "jpg": ap["jpg"],
                "pdf": ap["pdf"],
                "drawio": ap["drawio"],
                "bonus": [],
            }
        sa["total_books"] = len(sa["books"])
        sa_path.write_text(json.dumps(sa, ensure_ascii=False, indent=2), encoding="utf-8")

    print(
        f"[INDEXES {'DRY-RUN' if dry_run else 'UPDATED'}] "
        f"Purana catalog: {len(purana_catalog_entries)} epics, "
        f"{purana_catalog['total_chapters']} chapters, "
        f"{purana_catalog['total_stories']} stories, "
        f"{len(all_search_entries)} searchable story entries.",
        flush=True,
    )


def main() -> None:
    ap = argparse.ArgumentParser(description="Compile 24 Monumental Puranas & Itihasas (Books 211–234) into unlimited shards & site pages.")
    ap.add_argument("--dry-run", action="store_true", help="Validate and compile in memory without writing files")
    ap.add_argument("--limit", type=int, default=0, help="Only process first N epics (for quick testing)")
    ap.add_argument("--skip-drawio", action="store_true", help="Skip .drawio XML generation")
    ap.add_argument("--epics-dir", default=str(PIPELINE_DIR), help="Directory containing epics_part1..4.py")
    args = ap.parse_args()

    valid_imgs, valid_img_set = get_valid_images()
    registry = load_sources_registry()
    epics = load_epics_from_dir(Path(args.epics_dir))

    if not epics:
        print(
            "[READY] No epics_part1..4.py modules found yet in "
            f"{args.epics_dir}. Once Agent 2 writes epics_part1..4.py, re-run this compiler!",
            flush=True,
        )
        sys.exit(0)

    if args.limit > 0:
        epics = epics[: args.limit]

    # Sort deterministically by numeric book key (211..234)
    epics.sort(key=lambda x: int(str(x["key"])))
    header_html, footer_html = extract_v24_chrome()

    compiled_list: list[dict[str, Any]] = []
    atlas_map: dict[str, dict[str, str]] = {}

    for epic in epics:
        res = compile_epic(epic, registry, valid_imgs, valid_img_set, dry_run=args.dry_run)
        ap_paths = build_scroll_atlas_files(res, skip_drawio=args.skip_drawio, dry_run=args.dry_run)
        atlas_map[res["key"]] = ap_paths

        if not args.dry_run:
            book_html = render_book_html(res, header_html, footer_html, ap_paths)
            book_dir = REPO / "books" / res["slug"]
            book_dir.mkdir(parents=True, exist_ok=True)
            (book_dir / "index.html").write_text(book_html, encoding="utf-8")

        compiled_list.append(res)
        print(
            f"  [{'DRY' if args.dry_run else 'OK '}] Book {res['key']} ({res['slug']}): "
            f"{res['total_chapters']} chapters, {res['total_stories']} stories, "
            f"~{res['estimated_pages']} pp., {len(res['manifest']['archive_org_editions'])} Archive.org + "
            f"{len(res['manifest']['drive_notebooks'])} Drive notebooks",
            flush=True,
        )

    register_sitewide_indexes(compiled_list, atlas_map, dry_run=args.dry_run)
    print(f"\n[SUCCESS] Compiled {len(compiled_list)} Monumental Purana & Itihasa Books cleanly!", flush=True)


if __name__ == "__main__":
    main()
