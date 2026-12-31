#!/usr/bin/env python3
"""Phase 2 Tutorial Generator for the 200-Book Upanishad Digital Library (run ONLY AFTER standalone books exist).

Voice Routing (OmniVoice-First $0 -> ElevenLabs eleven_v4 Fallback ONLY on <88% QA):
  - Default Male (`167` books): `guru_ta_38` (GuruMale38) / `guru_en_02` -> presenter `guru` (`குரு ஆச்சாரியார்`)
  - Female (`33` Shakta/Devi Upanishads + female-sage dialogue chapters such as Uma Haimavati in Kena Ch 5,
    Gargi & Maitreyi in Brihadaranyaka Ch 3/5, Maitreyi in Maitreya Ch 5):
    `lotus_trained_omnivoice_ta` (#4 Lotus, 90% vocal pace) -> presenter `lotus` (`ஆசிரியை தாமரை`)
  - Music Stems: Untouched `1.00x` Thala Varalaru 4-stem studio pack (`Intro.wav`, `Interlude.wav`,
    `Background.wav`, `Outro.wav`).

Usage:
  # Generate tutorial scripts manifest for all completed Upanishad books (strictly book-first):
  python3 build_upanishad_tutorials_colab.py --prepare-only --keys 301,302,303,304,305,306,307,308,309,310
"""
from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MANIFEST_PATH = REPO / "data" / "upanishads_200_manifest.json"
TUTORIALS_DIR = REPO / "scripts" / "upanishads_pipeline" / "tutorial_manifests"

FEMALE_CHAPTER_OVERRIDES = {
    "302": {"5"},        # Kena Ch 5: Uma Haimavati teaching Indra
    "310": {"3", "5"},   # Brihadaranyaka Ch 3 & Ch 5: Gargi & Maitreyi
    "361": {"5"},        # Maitreya Ch 5: Maitreyi wisdom dialogue
}


def clean_spoken(txt: str) -> str:
    t = re.sub(r"\([^)]*\)", "", txt or "")
    # Strip Sanskrit phonetic superscript/subscript digits (e.g. உத்³கீ³த² -> உத்கீத)
    t = re.sub(r"[¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀]", "", t)
    t = t.replace("||", ". ").replace("|", ", ")
    t = t.replace("...", ".").replace("—", ", ").replace("–", ", ")
    t = re.sub(r"\s+", " ", t).strip()
    return t


def strip_english_echo(txt: str) -> str:
    """Keep pure Tamil sentences and control markers; drop duplicated or inline English translations."""
    tokens = re.split(r"(\[PAUSE:[0-9.]+\]|\[INTERLUDE\]|\[OUTRO_SONG\])", txt or "")
    kept = []
    for tok in tokens:
        t = tok.strip()
        if not t:
            continue
        if re.match(r"^\[(PAUSE:[0-9.]+|INTERLUDE|OUTRO_SONG)\]$", t):
            kept.append(t)
            continue
        # Drop quoted English spans ('...', "...", ‘...’, “...”) where Latin dominates Tamil
        def _drop_en_quote(m: re.Match) -> str:
            inner = m.group(0)
            return " " if len(re.findall(r"[A-Za-z]", inner)) > len(re.findall(r"[\u0B80-\u0BFF]", inner)) else inner
        t = re.sub(r"['‘\"“][^'’\"”]{10,}['’\"”]", _drop_en_quote, t)
        for sent in re.split(r"(?<=[.!?।])\s+", t):
            s = sent.strip()
            if not s:
                continue
            # Strip inline multi-word English phrases (e.g. "To them that Rishi said:")
            s = re.sub(r"(?:[A-Za-z][A-Za-z0-9'’]*[\s,;:—–-]+){2,}[A-Za-z][A-Za-z0-9'’]*[:;,.]?", " ", s)
            s = re.sub(r"\s+", " ", s).strip(" ,;:")
            ta_c = len(re.findall(r"[\u0B80-\u0BFF]", s))
            en_c = len(re.findall(r"[A-Za-z]", s))
            if ta_c >= 3 and ta_c >= en_c:
                kept.append(s)
    return re.sub(r"\s+", " ", " ".join(kept)).strip()


def build_chapter_tutorial_script(book_data: dict, ch_obj: dict, voice_preset: str) -> str:
    title_ta = book_data["title_ta"].split("—")[0].strip()
    ch_num = ch_obj["num"]
    ch_title = clean_spoken(ch_obj["title_ta"])
    intro = clean_spoken(ch_obj.get("intro", ""))
    lessons = ch_obj.get("lessons", [])

    parts = [
        f"வணக்கம் அன்பர்களே. [PAUSE:0.65] குருகுல தேசம் உபநிடத இணையப் பல்கலைக்கழக வகுப்பிற்கு உங்களை அன்போடு வரவேற்கிறேன். [PAUSE:0.85]",
        f"இன்று நாம் காண இருக்கும் புனித நூல், {title_ta}. [PAUSE:0.60] இதில் {ch_num}-ஆம் அத்தியாயமான {ch_title} என்ற பகுதியை ஆழமாக அறிவோம். [PAUSE:0.80]",
        f"{intro} [INTERLUDE]",
    ]
    for idx, ls in enumerate(lessons[:4], 1):
        lt = clean_spoken(ls.get("title_ta", ""))
        vta = clean_spoken(ls.get("verse_ta", "").replace("\n", " "))
        mta = clean_spoken(ls.get("meaning", ""))
        exp = clean_spoken((ls.get("exposition_paragraphs") or [""])[0])
        parts.append(f"பாடம் {idx}: {lt}. [PAUSE:0.55] {vta}. [PAUSE:0.60] {mta} [PAUSE:0.65] {exp} [PAUSE:0.75]")
    # Featured authentic Vedic story from lesson 1 or 5
    story_ls = next((l for l in lessons if l.get("story_paragraphs")), lessons[0] if lessons else {})
    if story_ls.get("story_paragraphs"):
        st_title = clean_spoken(story_ls.get("story_title", ""))
        st_body = " [PAUSE:0.65] ".join(clean_spoken(p) for p in story_ls["story_paragraphs"])
        st_moral = clean_spoken(story_ls.get("story_moral", ""))
        parts.append(f"[INTERLUDE] இந்த உபநிடதத்தின் மெய்ப்பொருளை {st_title} என்ற உயர்ந்த வேத வரலாற்றில் பார்ப்போம். [PAUSE:0.70] {st_body} [PAUSE:0.70] {st_moral} [PAUSE:0.85]")
    parts.append("இன்று குடும்பத்தோடு அமைதியாகச் சிந்தித்து, மனசாட்சிக் கடமை, கண்ணியம், கட்டுப்பாடு, தெய்வீகம் என்ற நான்கு படிநிலைகளில் இந்த உபநிடத ஞானத்தை வாழ்வில் கடைப்பிடிப்போம். [PAUSE:0.75] நன்றி, வணக்கம். [OUTRO_SONG]")
    return strip_english_echo(clean_spoken(" ".join(parts)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", default="", help="Comma-separated completed Upanishad book keys (e.g. 301,302,...)")
    ap.add_argument("--prepare-only", action="store_true", default=True)
    args = ap.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    by_key = {b["key"]: b for b in manifest["books"]}
    keys = [k.strip() for k in args.keys.split(",") if k.strip()] if args.keys else [
        b["key"] for b in manifest["books"] if (REPO / "data" / "books" / f"book{b['key']}.json").exists()
    ]
    TUTORIALS_DIR.mkdir(parents=True, exist_ok=True)
    total_eps = 0
    for k in keys:
        bp = REPO / "data" / "books" / f"book{k}.json"
        if not bp.exists():
            print(f"[SKIP] book{k}.json not built yet (strictly build standalone book first!)")
            continue
        bd = json.loads(bp.read_text(encoding="utf-8"))
        sp = by_key[k]
        va = sp["voice_assignment"]
        fem_chs = FEMALE_CHAPTER_OVERRIDES.get(k, set())
        eps = []
        for ch in bd.get("chapters", []):
            is_fem_ch = (va["presenter"] == "lotus") or (str(ch["num"]) in fem_chs)
            preset_ta = "lotus_trained_omnivoice_ta" if is_fem_ch else "guru_ta_38"
            preset_en = "lotus_en_01b" if is_fem_ch else "guru_en_02"
            presenter = "lotus" if is_fem_ch else "guru"
            eps.append({
                "episode_id": f"up_book{k}_ch{int(ch['num']):02d}",
                "book_key": k,
                "chapter_num": int(ch["num"]),
                "title_ta": ch["title_ta"],
                "title_en": ch["title_en"],
                "presenter": presenter,
                "voice_preset_ta": preset_ta,
                "voice_preset_en": preset_en,
                "vocal_tempo": 0.90 if is_fem_ch else 1.00,
                "music_stems_tempo": 1.00,
                "fallback_elevenlabs": "Lotus (aOrWgeWqWfcrISGWwF9O)" if is_fem_ch else "GuruKulaDesam (uFeQuyJntdNJxKblDVFm)",
                "voiceover_script_ta": build_chapter_tutorial_script(bd, ch, preset_ta),
            })
        out_m = TUTORIALS_DIR / f"book{k}_tutorials.json"
        out_m.write_text(json.dumps({"book_key": k, "short_en": sp["short_en"], "episodes": eps}, ensure_ascii=False, indent=2), encoding="utf-8")
        total_eps += len(eps)
        print(f"[OK] Prepared {len(eps)} tutorial episodes for book{k} ({sp['short_en']}) -> {out_m.name}")
    print(f"Total tutorial episodes prepared: {total_eps} across {len(keys)} completed Upanishad books.")


if __name__ == "__main__":
    main()
