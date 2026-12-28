#!/usr/bin/env python3
"""
Antigravity run_workflow script: Parallel Sacred-Lives Book Authoring Engine.

For each book key passed via Args={"keys": ["99", ...], "model": "inherit"}:
  1. Reads the book blueprint from data/sacred_lives_108_manifest.json
  2. Gathers primary reference snippets from matching ~/.gemini/config/skills/gkd-* skills
     and data/gurus/notebooks/ so every lesson cites authentic verses, works, and biographies
  3. Fans out 7 parallel Chapter-Author agents (one per chapter = 7 lessons each)
     writing museum-grade Hybrid Sacred Autobiography ("நான்..." / "I am...") + Scholarly Essence
     matching data/books/book75.json & scripts/validate_vwi_book.py (strictly 0 errors!)
  4. Validates each chapter JSON immediately (auto-retrying once if schema validation catches any flaw)
  5. Assembles data/books/book<KEY>.json and runs scripts/validate_vwi_book.py
"""
import json
import os
import re
import subprocess
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MANIFEST_PATH = REPO / "data" / "sacred_lives_108_manifest.json"
SKILLS_ROOT = Path("/home/shishyan/.gemini/config/skills")
CHAPTER_IMG_DIR = REPO / "assets" / "chapters"
BUILD_CACHE = Path("/tmp/sacred_lives_build")
BUILD_CACHE.mkdir(parents=True, exist_ok=True)

VALID_IMAGES = sorted(
    [p.name for p in CHAPTER_IMG_DIR.glob("*.jpg")]
    + [p.name for p in CHAPTER_IMG_DIR.glob("*.png")]
)
VALID_IMAGE_SET = set(VALID_IMAGES)

REQ_LES = [
    "code", "title_ta", "title_en", "verse_ta", "translit", "source",
    "padavurai", "meaning", "exposition_paragraphs", "key_takeaway",
    "story_placement", "story_title", "story_source", "story_paragraphs",
    "story_moral", "story_questions", "image", "image_2",
    "questions", "question_answers", "duty_3ds", "activity", "parent_note",
    "sacred_text_study", "scholarly_reading",
]
Q_KEYS = ["what", "how", "who", "when", "where", "why", "while"]
D3_KEYS = ["kadamai", "kattuppadu", "kanniyam"]
STS_KEYS = [
    "text_type_ta", "tradition_ta", "stanzas_ta", "stanzas_en",
    "word_by_word", "deep_commentary", "recitation_note",
]


def load_skill_context(skill_names: list[str], max_chars: int = 4500) -> str:
    chunks = []
    used = 0
    for sname in skill_names:
        sp = SKILLS_ROOT / sname / "SKILL.md"
        if sp.exists():
            txt = sp.read_text(encoding="utf-8", errors="ignore")[:1800]
            block = f"=== SKILL {sname} ===\n{txt}\n"
            if used + len(block) <= max_chars:
                chunks.append(block)
                used += len(block)
    return "\n".join(chunks)


def sanitize_chapter(ch: dict, ch_num: str, book_spec: dict, ch_spec: dict) -> dict:
    """Repair trivial image/code fields while preserving rich authored text."""
    fallback_img = book_spec["cover_image"] if book_spec["cover_image"] in VALID_IMAGE_SET else "sage_sacred_scripture.jpg"
    ch["num"] = ch_num
    ch["ch_num"] = ch_num
    ch.setdefault("neri_badge", f"{book_spec['title_ta'].split('—')[0].strip()} • {book_spec['key']}.{ch_num}")
    ch.setdefault("title_ta", ch_spec["title_ta"])
    ch.setdefault("title_en", ch_spec["title_en"])
    ch.setdefault("title_hi", ch_spec["title_hi"])
    ch.setdefault("title_te", ch_spec["title_te"])
    if ch.get("hero_image") not in VALID_IMAGE_SET:
        ch["hero_image"] = fallback_img
    lessons = ch.get("lessons", [])
    for li, ls in enumerate(lessons, 1):
        ls["code"] = f"{ch_num}.{li}"
        if ls.get("image") not in VALID_IMAGE_SET:
            ls["image"] = fallback_img
        if ls.get("image_2") not in VALID_IMAGE_SET:
            ls["image_2"] = "sage_sacred_scripture.jpg" if fallback_img != "sage_sacred_scripture.jpg" else "scholar_palm_manuscript.jpg"
        if ls.get("story_placement") not in ("addendum", "inline"):
            ls["story_placement"] = "addendum"
    return ch


def validate_chapter_dict(ch: dict, ch_num: str) -> list[str]:
    errs = []
    for k in ["num", "ch_num", "neri_badge", "title_ta", "title_en", "hero_image", "intro", "learning_outcomes", "lessons"]:
        if not ch.get(k):
            errs.append(f"Ch{ch_num} missing {k}")
    if ch.get("hero_image") not in VALID_IMAGE_SET:
        errs.append(f"Ch{ch_num} invalid hero_image: {ch.get('hero_image')}")
    lessons = ch.get("lessons", [])
    if not isinstance(lessons, list) or len(lessons) != 7:
        errs.append(f"Ch{ch_num} expected 7 lessons, got {len(lessons) if isinstance(lessons, list) else type(lessons)}")
        return errs
    for li, ls in enumerate(lessons, 1):
        for k in REQ_LES:
            if k not in ls or not ls[k]:
                errs.append(f"Ch{ch_num}.L{li} missing/empty {k}")
        for ik in ("image", "image_2"):
            if ls.get(ik) not in VALID_IMAGE_SET:
                errs.append(f"Ch{ch_num}.L{li} invalid {ik}: {ls.get(ik)}")
        for qd in ("questions", "question_answers"):
            d = ls.get(qd, {})
            for qk in Q_KEYS:
                if not isinstance(d, dict) or not str(d.get(qk, "")).strip():
                    errs.append(f"Ch{ch_num}.L{li} missing {qd}.{qk}")
        d3 = ls.get("duty_3ds", {})
        for dk in D3_KEYS:
            if not isinstance(d3, dict) or not str(d3.get(dk, "")).strip():
                errs.append(f"Ch{ch_num}.L{li} missing duty_3ds.{dk}")
        sts = ls.get("sacred_text_study", {})
        for sk in STS_KEYS:
            if not isinstance(sts, dict) or not sts.get(sk):
                errs.append(f"Ch{ch_num}.L{li} missing sacred_text_study.{sk}")
        sr = ls.get("scholarly_reading", [])
        if not isinstance(sr, list) or len(sr) < 2:
            errs.append(f"Ch{ch_num}.L{li} scholarly_reading must have >=2 sections")
        ep = ls.get("exposition_paragraphs", [])
        if not isinstance(ep, list) or len(ep) < 3:
            errs.append(f"Ch{ch_num}.L{li} exposition_paragraphs must have >=3 rich paragraphs")
    return errs


def build_chapter_prompt(book_spec: dict, ch_spec: dict, out_path: Path, skill_ctx: str, extra_fix_note: str = "") -> str:
    ch_num = ch_spec["num"]
    img_sample = ", ".join(VALID_IMAGES[:45])
    img_sample_2 = ", ".join(VALID_IMAGES[45:])
    return f"""Author Chapter {ch_num} (all 7 complete lessons: {ch_num}.1 through {ch_num}.7) of Guru Kula Desam's Vedic Wisdom Institute textbook Book {book_spec['key']}:
**{book_spec['title_en']}** ({book_spec['title_ta']})

### Chapter Blueprint
- Chapter Number: {ch_num} of 7
- Chapter Title (TA): {ch_spec['title_ta']}
- Chapter Title (EN): {ch_spec['title_en']}
- Chapter Title (HI): {ch_spec['title_hi']}
- Chapter Title (TE): {ch_spec['title_te']}
- Book Subtitle (EN): {book_spec['subtitle_en']}
- Book Subtitle (TA): {book_spec['subtitle_ta']}
- Primary Canonical Sources: {book_spec['sources_line']}
- Recommended Hero Image: {book_spec['cover_image']}

### Narrative & Pedagogical Standard (STRICT — Hybrid Sacred Autobiography + Complete Scholarly Essence)
1. **Primary Language**: Rich, dignified, literary **Tamil** (matching the gold standard of `data/books/book75.json`), paired with crisp **English** translations in `meaning`, `stanzas_en`, `title_en`, and bilingual synthesis where appropriate.
2. **Hybrid Autobiographical Voice ("I am..." / "நான்...") + Complete Essence of Works**:
   - In every lesson's `exposition_paragraphs` (STRICTLY 3 substantial paragraphs per lesson, 3–5 sentences each):
     - **Paragraph 1 (First-Person Sacred Autobiography)**: Narrate this life milestone, spiritual discovery, or moment of composition directly in the authentic, humble first-person voice of {book_spec['short_en']} (*"நான்..." / evocative first-person Tamil voice grounded strictly in canonical biography, never invented fiction*).
     - **Paragraph 2 (Complete Essence of the Work / Doctrine)**: Present the scholarly essence of the specific hymn, sutra, treatise, or teaching tied to this lesson—citing exact text names, chapter/verse numbers, key technical terms, and philosophical architecture.
     - **Paragraph 3 (Living Gurukulam Application)**: Connect this biographical insight and textual essence to modern life, clarity of mind, ethical strength, and Sanatana Dharma.
3. **Authentic Verses**: Every lesson MUST include an authentic Tamil or Sanskrit-in-Tamil-script verse (`verse_ta`), accurate IAST/readable transliteration (`translit`), exact primary `source`, detailed word-by-word Tamil gloss (`padavurai`), and Tamil + English `meaning`.
4. **Authentic Biographical Story**: Each lesson's `story_paragraphs` (2–3 vivid Tamil paragraphs) must recount a real biographical incident, disciple dialogue, or historical episode of {book_spec['short_en']} with `story_title`, `story_source`, `story_moral`, and 2 reflective `story_questions`.
5. **7W Questions & Answers**: Fill ALL 7 keys (`what`, `how`, `who`, `when`, `where`, `why`, `while`) in BOTH `questions` AND `question_answers` in rich Tamil with substantive, accurate answers.
6. **3Ds Pillar (`duty_3ds`)**: Fill `kadamai` (Duty), `kattuppadu` (Discipline), and `kanniyam` (Dignity) specifically grounded in this lesson.
7. **Sacred Text Study (`sacred_text_study`)**: Include `text_type_ta`, `tradition_ta`, `stanzas_ta` (2–4 lines), `stanzas_en` (transliteration + crisp English translation), `word_by_word` (list of 4–5 `"சொல் — பொருள் (English)"` items), `deep_commentary` (list of 2 rich Tamil paragraphs), and `recitation_note`.
8. **Scholarly Reading (`scholarly_reading`)**: List of 2 objects (`kind: "essay"` and `kind: "synthesis"`), each with `heading_ta`, `paragraphs` (2 rich Tamil paragraphs), and `callout_ta`.
9. **Strictly Valid Image Filenames**: `hero_image`, `image`, and `image_2` MUST be chosen ONLY from this exact list of existing files in `assets/chapters/`:
   - Set A: {img_sample}
   - Set B: {img_sample_2}
10. **Strict Non-Diagnostic Safety Rule**: Whenever mentioning Ayurveda, Siddha herbs, or classical medicine, present it strictly as cultural & philosophical heritage—never as medical diagnosis or prescriptive clinical treatment.
11. **Strictly Banned Phrases**: NEVER use "Divine Music", "Divine Tamil Music", or "தெய்வீக இசை".

### Reference Skill Notes
{skill_ctx if skill_ctx else "(Use canonical primary Tamil & Sanskrit scriptural scholarship.)"}
{extra_fix_note}

### Output Action (MANDATORY)
Write the complete, valid JSON object for Chapter {ch_num} directly to:
`{out_path}`
using `write_file` (with `Overwrite: true`).

Top-level keys of `{out_path}` MUST be:
```json
{{
  "num": "{ch_num}",
  "ch_num": "{ch_num}",
  "neri_badge": "...",
  "title_ta": "{ch_spec['title_ta']}",
  "title_en": "{ch_spec['title_en']}",
  "title_hi": "{ch_spec['title_hi']}",
  "title_te": "{ch_spec['title_te']}",
  "hero_image": "{book_spec['cover_image']}",
  "intro": "...",
  "learning_outcomes": ["...", "...", "..."],
  "lessons": [ ... exactly 7 complete lesson objects ({ch_num}.1 to {ch_num}.7) ... ]
}}
```
After writing `{out_path}`, verify with a quick python check via `run_command` that it parses cleanly as UTF-8 JSON with exactly 7 lessons and all required keys, then call `finish` with `"OK:{out_path}"`.
"""


manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
by_key = {b["key"]: b for b in manifest["books"]}

target_keys = [str(k) for k in args.get("keys", [])]
model_tier = args.get("model", "inherit")
force_rewrite = bool(args.get("force", False))
book_concurrency = int(args.get("book_concurrency", 2))

if not target_keys:
    raise ValueError("Provide Args={'keys': ['99', ...]}")

phase(f"Authoring {len(target_keys)} Sacred-Lives Books ({target_keys[0]}..{target_keys[-1]})")
log(f"Target keys: {target_keys} | model={model_tier} | book_concurrency={book_concurrency}")


async def author_one_chapter(book_spec: dict, ch_spec: dict, skill_ctx: str) -> dict:
    bk = book_spec["key"]
    ch_num = ch_spec["num"]
    ch_dir = BUILD_CACHE / f"book{bk}"
    ch_dir.mkdir(parents=True, exist_ok=True)
    ch_path = ch_dir / f"ch{ch_num}.json"

    # Resume cleanly if chapter already exists and validates with 0 errors
    if not force_rewrite and ch_path.exists():
        try:
            existing = sanitize_chapter(json.loads(ch_path.read_text(encoding="utf-8")), ch_num, book_spec, ch_spec)
            if not validate_chapter_dict(existing, ch_num):
                log(f"  [cache-hit] Book {bk} Ch{ch_num} valid")
                return existing
        except Exception:
            pass

    extra_fix = ""
    for attempt in range(2):
        prompt = build_chapter_prompt(book_spec, ch_spec, ch_path, skill_ctx, extra_fix)
        res = await agent(
            prompt,
            schema={"type": "string"},
            role=f"Book {bk} ({book_spec['slug'][:18]}) Ch{ch_num}",
            model=model_tier,
        )
        try:
            data = json.loads(ch_path.read_text(encoding="utf-8"))
            data = sanitize_chapter(data, ch_num, book_spec, ch_spec)
            ch_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            errs = validate_chapter_dict(data, ch_num)
            if not errs:
                log(f"  [PASS] Book {bk} Ch{ch_num} (attempt {attempt+1}, {ch_path.stat().st_size//1024} KB)")
                return data
            extra_fix = f"\n### PREVIOUS ATTEMPT VALIDATION ERRORS (FIX ALL OF THESE):\n" + "\n".join(f"- {e}" for e in errs[:12])
            log(f"  [RETRY] Book {bk} Ch{ch_num} had {len(errs)} errors: {errs[:3]}")
        except Exception as ex:
            extra_fix = f"\n### PREVIOUS ATTEMPT FAILED JSON PARSE: {ex}\nEnsure valid UTF-8 JSON written cleanly to {ch_path}."
            log(f"  [RETRY] Book {bk} Ch{ch_num} parse error: {ex}")
    raise RuntimeError(f"Book {bk} Ch{ch_num} failed validation after 2 attempts")


async def author_one_book(bk: str) -> str:
    book_spec = by_key[bk]
    out_book = REPO / "data" / "books" / f"book{bk}.json"
    if not force_rewrite and out_book.exists():
        chk = subprocess.run(
            ["python3", str(REPO / "scripts" / "validate_vwi_book.py"), str(out_book)],
            capture_output=True, text=True
        )
        if chk.returncode == 0:
            log(f"[SKIP-VALID] {out_book.name}: {chk.stdout.strip()}")
            return f"CACHED:{bk}"

    skill_ctx = load_skill_context(book_spec.get("primary_skills", []))
    chapters = await parallel(
        book_spec["chapters"],
        lambda ch_spec: author_one_chapter(book_spec, ch_spec, skill_ctx),
    )

    book_obj = {
        "key": bk,
        "grade": bk,
        "book_num": bk,
        "slug": book_spec["slug"],
        "series": book_spec["series_en"],
        "seriesId": book_spec["series_id"],
        "seriesNum": book_spec["series_num"],
        "series_ta": book_spec["series_ta"],
        "isVedic": True,
        "isSacredAutobiography": True,
        "tier": book_spec["tier"],
        "tier_ta": f"மகான் தன்வரலாறு & நூல்சாரம் (நூல் {bk})",
        "title_ta": book_spec["title_ta"],
        "title_en": book_spec["title_en"],
        "title_hi": book_spec["title_hi"],
        "title_te": book_spec["title_te"],
        "subtitle_en": book_spec["subtitle_en"],
        "subtitle_ta": book_spec["subtitle_ta"],
        "stage_en": book_spec["subtitle_en"],
        "stage_ta": book_spec["stage_ta"],
        "sources_line": book_spec["sources_line"],
        "cover_image": book_spec["cover_image"],
        "generated_by": "sacred_lives_108_encyclopedia_v1",
        "curriculum_profile": {
            "grade": bk,
            "story_pct": 30,
            "stage_focus": book_spec["subtitle_en"],
            "stage_focus_ta": book_spec["stage_ta"],
            "stage_focus_en": book_spec["title_en"],
        },
        "chapters": chapters,
    }
    out_book.write_text(json.dumps(book_obj, ensure_ascii=False, indent=2), encoding="utf-8")

    val = subprocess.run(
        ["python3", str(REPO / "scripts" / "validate_vwi_book.py"), str(out_book)],
        capture_output=True, text=True
    )
    if val.returncode != 0:
        raise RuntimeError(f"validate_vwi_book FAILED for book{bk}.json:\n{val.stdout}\n{val.stderr}")
    log(f"[BOOK PASS] {val.stdout.strip()}")
    return f"BUILT:{bk}"


# Process target_keys in clean parallel batches of `book_concurrency`
results = []
for i in range(0, len(target_keys), book_concurrency):
    batch = target_keys[i : i + book_concurrency]
    phase(f"Batch {i // book_concurrency + 1}: Books {', '.join(batch)}")
    batch_res = await parallel(batch, author_one_book)
    results.extend(batch_res)

phase("Summary")
log(f"Completed {len(results)}/{len(target_keys)} books: {results}")
print(json.dumps({"completed": results}))
