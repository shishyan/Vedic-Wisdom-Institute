#!/usr/bin/env python3
"""
Antigravity run_workflow script: Parallel Upanishad Standalone Book Authoring Engine (book301–book500).

For each Upanishad book key passed via Args={"keys": ["301", ...], "model": "inherit"}:
  1. Reads the exact Upanishad blueprint from data/upanishads_200_manifest.json
  2. Fans out 7 parallel Chapter-Author agents (one per chapter = 7 lessons -> 49 lessons per book)
     writing authentic, scholarly, warm Tamil + English bilingual textbooks grounded in:
       - Exact Vedic recension & Shanti Patha
       - Sri Upanishad Brahma Yogin (Adyar Library) & Adi Shankaracharya Bhashya tradition
       - Zero blind faith, Illara Dharma, Conscience-Defined Duty, 4D Ladder (Duty -> Dignity -> Discipline -> Divinity)
       - Authentic Sanskrit mantras in Tamil script + IAST transliteration + word-by-word padavurai + stories
  3. Validates every chapter immediately against scripts/validate_vwi_book.py (strictly 0 errors!)
  4. Assembles data/books/book<KEY>.json ready for Web Reader, 4-language Colab i18n, PDFs, and Tutorials.
"""
import json
import subprocess
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MANIFEST_PATH = REPO / "data" / "upanishads_200_manifest.json"
SKILLS_ROOT = Path("/home/shishyan/.gemini/config/skills")
CHAPTER_IMG_DIR = REPO / "assets" / "chapters"
BUILD_CACHE = Path("/tmp/upanishads_200_build")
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
STS_KEYS = ["text_type_ta", "tradition_ta", "stanzas_ta", "stanzas_en", "word_by_word", "deep_commentary", "recitation_note"]


def sanitize_chapter(ch: dict, ch_num: str, book_spec: dict, ch_spec: dict) -> dict:
    fb = book_spec["cover_image"] if book_spec["cover_image"] in VALID_IMAGE_SET else "sage_sacred_scripture.jpg"
    ch["num"] = ch_num
    ch["ch_num"] = ch_num
    ch.setdefault("neri_badge", f"{book_spec['title_ta'].split('—')[0].strip()} • {book_spec['key']}.{ch_num}")
    ch.setdefault("title_ta", ch_spec["title_ta"])
    ch.setdefault("title_en", ch_spec["title_en"])
    ch.setdefault("title_hi", ch_spec["title_hi"])
    ch.setdefault("title_te", ch_spec["title_te"])
    if ch.get("hero_image") not in VALID_IMAGE_SET:
        ch["hero_image"] = fb
    for li, ls in enumerate(ch.get("lessons", []), 1):
        ls["code"] = f"{ch_num}.{li}"
        if ls.get("image") not in VALID_IMAGE_SET:
            ls["image"] = fb
        if ls.get("image_2") not in VALID_IMAGE_SET:
            ls["image_2"] = "scholar_palm_manuscript.jpg" if fb != "scholar_palm_manuscript.jpg" else "sage_sacred_scripture.jpg"
        if ls.get("story_placement") not in ("addendum", "inline"):
            ls["story_placement"] = "addendum"
    return ch


def validate_chapter_dict(ch: dict, ch_num: str) -> list[str]:
    errs = []
    for k in ["num", "ch_num", "neri_badge", "title_ta", "title_en", "hero_image", "intro", "learning_outcomes", "lessons"]:
        if not ch.get(k):
            errs.append(f"Ch{ch_num} missing {k}")
    if ch.get("hero_image") not in VALID_IMAGE_SET:
        errs.append(f"Ch{ch_num} invalid hero_image")
    lessons = ch.get("lessons", [])
    if not isinstance(lessons, list) or len(lessons) != 7:
        errs.append(f"Ch{ch_num} expected 7 lessons, got {len(lessons) if isinstance(lessons, list) else type(lessons)}")
        return errs
    for li, ls in enumerate(lessons, 1):
        for k in REQ_LES:
            if k not in ls or not ls[k]:
                errs.append(f"Ch{ch_num}.L{li} missing {k}")
        for ik in ("image", "image_2"):
            if ls.get(ik) not in VALID_IMAGE_SET:
                errs.append(f"Ch{ch_num}.L{li} invalid {ik}")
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
        if not isinstance(ls.get("scholarly_reading"), list) or len(ls.get("scholarly_reading", [])) < 2:
            errs.append(f"Ch{ch_num}.L{li} scholarly_reading < 2")
        if not isinstance(ls.get("exposition_paragraphs"), list) or len(ls.get("exposition_paragraphs", [])) < 3:
            errs.append(f"Ch{ch_num}.L{li} exposition_paragraphs < 3")
    return errs


def build_chapter_prompt(book_spec: dict, ch_spec: dict, out_path: Path, extra_fix: str = "") -> str:
    ch_num = ch_spec["num"]
    imgs = ", ".join(VALID_IMAGES[:55])
    imgs2 = ", ".join(VALID_IMAGES[55:])
    va = book_spec["voice_assignment"]
    return f"""Author Chapter {ch_num} (all 7 complete lessons: {ch_num}.1 through {ch_num}.7) of Guru Kula Desam's dedicated standalone Upanishad textbook Book {book_spec['key']}:
**{book_spec['title_en']}** ({book_spec['title_ta']})

### Upanishad Blueprint
- Upanishad #{book_spec['upanishad_seq']:03d} of 200 | Book Key: `book{book_spec['key']}`
- Vedic Recension: **{book_spec['veda']}** | Shanti Patha: **{book_spec['shanti_patha']}**
- Adyar Wing: **{book_spec['series_en']}** ({book_spec['series_ta']})
- Core Focus: {book_spec['focus_en']}
- Chapter {ch_num} of 7: **{ch_spec['title_ta']}** / **{ch_spec['title_en']}**
- Tutorial Voice Profile: `{va['presenter']}` (`{va['primary_ta']}`) {('| ' + va['female_dialogue_note']) if va.get('female_dialogue_note') else ''}
- Recommended Hero Image: `{book_spec['cover_image']}`

### Strict Pedagogical & Scriptural Standard
1. **Primary Language**: Warm, dignified, scholarly **Tamil** (பண்பட்ட தெளிவான தமிழ்) paired with accurate **English** meanings/titles (`title_en`, `meaning`, `stanzas_en`) — ready for both Web Reader and 4-language (`ta/en/hi/te`) translation.
2. **Authentic Mantras & Upanishad Brahma Yogin / Shankara Tradition**:
   - Cite authentic Sanskrit mantras of **{book_spec['short_en']}** rendered cleanly in Tamil script (`verse_ta`) + clean IAST/phonetic `translit` + exact `source` (mantra/section reference) + word-by-word `padavurai` + lucid `meaning`.
   - Ground commentary in Sri Upanishad Brahma Yogin's Adyar *Vivarana* (*Anubandha Chatushtaya*) and Adi Shankaracharya's Advaita Vedanta (never fabricate non-existent verses; if a rare *Aprakashita* Upanishad is terse, anchor directly in its documented core theme, *Shanti Patha*, and authentic Vedic parallels).
3. **Philosophy & Ethics**:
   - Zero blind faith or mechanical ritualism; ground every lesson in **Illara Dharma (*இல்லற அறம்*)**, conscience-defined Duty, and the exact 4D order (**Duty → Dignity → Discipline → Divinity**) harmonized with *திருவருட்பயன் / வீடுபேறு*.
4. **Authentic Vedic / Upanishadic Stories (`story_paragraphs`, 2–3 vivid Tamil paragraphs)**:
   - Use ONLY real Rishi-Shishya dialogues, Upanishadic parables, Itihasa/Purana/Tamil-Saint historical incidents — ZERO invented modern office/apartment stories!
5. **Complete Schema**:
   - `exposition_paragraphs`: 3 rich Tamil paragraphs per lesson (1. Mantra Context & Seer Setting, 2. Core Vedantic & Commentarial Exposition, 3. Living Application & 4D Dharma).
   - `questions` & `question_answers`: ALL 7 keys (`what`, `how`, `who`, `when`, `where`, `why`, `while`) filled in substantive Tamil.
   - `duty_3ds`: `kadamai`, `kattuppadu`, `kanniyam`.
   - `sacred_text_study`: `text_type_ta`, `tradition_ta`, `stanzas_ta`, `stanzas_en`, `word_by_word` (4–5 items), `deep_commentary` (2 paragraphs), `recitation_note`.
   - `scholarly_reading`: 2 objects (`kind: "essay"` and `kind: "synthesis"`), each with `heading_ta`, `paragraphs` (2 paragraphs), `callout_ta`.
   - Valid images ONLY from:
     - {imgs}
     - {imgs2}
   - Strictly non-diagnostic on Ayurveda/Yoga; NEVER use "Divine Music" or "தெய்வீக இசை".
{extra_fix}

### Output Action (MANDATORY)
Write the complete valid UTF-8 JSON object for Chapter {ch_num} directly to `{out_path}` using `write_file` (`Overwrite: true`), verify via a quick Python check that it parses cleanly with exactly 7 lessons and all required keys, then call `finish` with `"OK:{out_path}"`.
"""


manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
by_key = {b["key"]: b for b in manifest["books"]}

target_keys = [str(k) for k in args.get("keys", [])]
model_tier = args.get("model", "inherit")
force_rewrite = bool(args.get("force", False))
book_concurrency = int(args.get("book_concurrency", 2))

if not target_keys:
    raise ValueError("Provide Args={'keys': ['301', ...]}")

phase(f"Authoring {len(target_keys)} Standalone Upanishad Books ({target_keys[0]}..{target_keys[-1]})")
log(f"Target keys: {target_keys} | model={model_tier} | book_concurrency={book_concurrency}")


async def author_one_chapter(book_spec: dict, ch_spec: dict) -> dict:
    bk = book_spec["key"]
    ch_num = ch_spec["num"]
    ch_dir = BUILD_CACHE / f"book{bk}"
    ch_dir.mkdir(parents=True, exist_ok=True)
    ch_path = ch_dir / f"ch{ch_num}.json"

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
        prompt = build_chapter_prompt(book_spec, ch_spec, ch_path, extra_fix)
        for tr_try in range(3):
            try:
                await agent(
                    prompt,
                    schema={"type": "string"},
                    role=f"Book {bk} ({book_spec['short_en'][:18]}) Ch{ch_num}",
                    model=model_tier,
                )
                break
            except Exception as ex:
                msg = str(ex)
                if "RESOURCE_EXHAUSTED" in msg or "429" in msg or tr_try == 2:
                    raise
                log(f"  [TRANSIENT RETRY {tr_try+1}/3] Book {bk} Ch{ch_num}: {msg[:120]}")
        try:
            data = sanitize_chapter(json.loads(ch_path.read_text(encoding="utf-8")), ch_num, book_spec, ch_spec)
            ch_path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            errs = validate_chapter_dict(data, ch_num)
            if not errs:
                log(f"  [PASS] Book {bk} Ch{ch_num} ({ch_path.stat().st_size//1024} KB)")
                return data
            extra_fix = "\n### FIX THESE VALIDATION ERRORS:\n" + "\n".join(f"- {e}" for e in errs[:12])
            log(f"  [RETRY] Book {bk} Ch{ch_num}: {errs[:3]}")
        except Exception as ex:
            extra_fix = f"\n### FIX JSON PARSE ERROR: {ex}"
            log(f"  [RETRY] Book {bk} Ch{ch_num} parse err: {ex}")
    raise RuntimeError(f"Book {bk} Ch{ch_num} failed validation")


async def author_one_book(bk: str) -> dict:
    book_spec = by_key[bk]
    out_book = REPO / "data" / "books" / f"book{bk}.json"
    if not force_rewrite and out_book.exists():
        rc = subprocess.run(["python3", str(REPO / "scripts/validate_vwi_book.py"), str(out_book)], capture_output=True)
        if rc.returncode == 0:
            log(f"[SKIP-DONE] book{bk}.json ({book_spec['short_en']}) already valid!")
            return {"key": bk, "status": "already_done"}

    chapters = await parallel(book_spec["chapters"], lambda cs: author_one_chapter(book_spec, cs))
    book_obj = {
        "key": bk,
        "grade": 12,
        "book_num": book_spec["book_num"],
        "upanishad_seq": book_spec["upanishad_seq"],
        "wave": book_spec["wave"],
        "slug": book_spec["slug"],
        "series": book_spec["series_en"],
        "seriesId": book_spec["series_id"],
        "seriesNum": book_spec["series_num"],
        "series_ta": book_spec["series_ta"],
        "isVedic": True,
        "isUpanishad": True,
        "veda": book_spec["veda"],
        "shanti_patha": book_spec["shanti_patha"],
        "wing": book_spec["wing"],
        "tier": book_spec["tier"],
        "tier_ta": book_spec["tier_ta"],
        "title_ta": book_spec["title_ta"],
        "title_en": book_spec["title_en"],
        "title_hi": book_spec["title_hi"],
        "title_te": book_spec["title_te"],
        "subtitle_en": book_spec["subtitle_en"],
        "subtitle_ta": book_spec["subtitle_ta"],
        "stage_en": f"Upanishad University Library · {book_spec['series_en']}",
        "stage_ta": f"உபநிடதப் பல்கலைக்கழக நூலகம் · {book_spec['series_ta']}",
        "sources_line": book_spec["sources_line"],
        "cover_image": book_spec["cover_image"],
        "voice_assignment": book_spec["voice_assignment"],
        "generated_by": "upanishads_200_pipeline_v1",
        "curriculum_profile": {
            "track": "Upanishad Complete Library (200 Books)",
            "veda": book_spec["veda"],
            "wing": book_spec["wing"],
            "chapters": 7,
            "lessons": 49,
        },
        "chapters": chapters,
    }
    out_book.write_text(json.dumps(book_obj, ensure_ascii=False, indent=2), encoding="utf-8")
    v = subprocess.run(["python3", str(REPO / "scripts/validate_vwi_book.py"), str(out_book)], capture_output=True, text=True)
    if v.returncode != 0:
        raise RuntimeError(f"validate_vwi_book failed for book{bk}: {v.stdout[-600:]}")
    log(f"[BOOK PASS] book{bk}.json ({book_spec['short_en']}) -> {out_book.stat().st_size//1024} KB (0 errors)")
    return {"key": bk, "status": "written", "kb": out_book.stat().st_size // 1024}


# Process books in waves of `book_concurrency` to keep parallel agent fan-out super fast & clean (14-21 agents at a time)
all_res = []
for i in range(0, len(target_keys), book_concurrency):
    chunk = target_keys[i : i + book_concurrency]
    res_chunk = await parallel(chunk, author_one_book)
    all_res.extend(res_chunk)

log(f"ALL {len(all_res)} UPANISHAD BOOKS AUTHORED & VALIDATED (0 ERRORS)!")
print(json.dumps({"completed": len(all_res), "books": all_res}, indent=2))
