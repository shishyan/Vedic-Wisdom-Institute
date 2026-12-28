#!/usr/bin/env python3
"""
Register and integrate any completed wave (or subset of keys) of the 108-Book
Sacred Lives & Complete Essence Encyclopedia into gurukuladesam.org with FULL parity:
  1. Validates every book JSON with scripts/validate_vwi_book.py (strictly 0 errors)
  2. Generates Illuminated Scroll Atlas spec (data/diagrams/book_<KEY>.json) + .drawio + .jpg + .pdf
  3. Updates data/book_covers_meta.json, data/catalog.json, data/library_index.json, data/scroll_atlases.json
  4. Runs bespoke Nano Banana 3 painting generation (generate_82_nano3_paintings.py) + 4-lang covers (render_4lang_covers.py)
  5. Rebuilds Student-First AntV chapter infographics (build_chapter_infographics.py)
  6. Rebuilds full site HTML (build_academy_site.py)
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MANIFEST_PATH = REPO / "data" / "sacred_lives_108_manifest.json"
VENV_PY = Path("/home/shishyan/GuruKulaDesam_Local/.venv/bin/python")
PY = str(VENV_PY) if VENV_PY.exists() else sys.executable


def make_scroll_atlas_spec(book_spec: dict, book_data: dict) -> dict:
    bk = book_spec["key"]
    slug = book_spec["slug"]
    chs = book_data["chapters"]

    def ch_node(ch: dict, accent: str, edge: str) -> dict:
        les_titles = [l.get("title_en", "")[:48] for l in ch["lessons"][:2]]
        return {
            "title": f"Ch {ch['num']}: {ch['title_en'][:54]}",
            "badge": f"CHAPTER {ch['num']}",
            "lines": [
                les_titles[0] if len(les_titles) > 0 else ch["title_en"][:52],
                les_titles[1] if len(les_titles) > 1 else "7 lessons · 7W Q&A · 3Ds · Sacred Text Study",
            ],
            "accent": accent,
            "level": 4,
            "dashed": False,
            "edge_label": edge,
        }

    return {
        "book_key": bk,
        "slug": slug,
        "title": f"{book_spec['short_en']} — Sacred Autobiography & Essence",
        "subtitle_footer": f"BOOK {bk} · {book_spec['series_en'].upper()}",
        "sources": book_spec["sources_line"][:125],
        "root": {
            "badge": f"LEVEL 1 · BOOK {bk} SACRED AUTOBIOGRAPHY & ESSENCE",
            "title": book_spec["short_en"],
            "lines": [
                book_spec["subtitle_en"][:92],
                "7 Chapters · 49 Lessons · First-Person Life Chronicle + Complete Essence of Works",
            ],
            "accent": "indigo",
        },
        "pillars": [
            {
                "kicker": "PILLAR I · LIFE & AWAKENING",
                "title": "Sacred Autobiography & Spiritual Quest",
                "accent": "teal",
                "edge_label": "Life Journey",
                "lead": {
                    "badge": "LEVEL 3 · AUTOBIOGRAPHY",
                    "title": "Origins, Tapas & Inner Awakening",
                    "lines": [chs[0]["title_en"][:60], chs[1]["title_en"][:60]],
                },
                "nodes": [
                    ch_node(chs[0], "teal", "Origins"),
                    ch_node(chs[1], "emerald", "Awakening"),
                ],
            },
            {
                "kicker": "PILLAR II · COMPLETE ESSENCE OF WORKS",
                "title": "Canonical Treatises, Hymns & Philosophy",
                "accent": "indigo",
                "edge_label": "Works Essence",
                "lead": {
                    "badge": "LEVEL 3 · MASTERWORKS",
                    "title": "Doctrines, Scripture & Poetic Canon",
                    "lines": [chs[2]["title_en"][:60], chs[3]["title_en"][:60]],
                },
                "nodes": [
                    ch_node(chs[2], "indigo", "Canon I"),
                    ch_node(chs[3], "purple", "Canon II"),
                    ch_node(chs[4], "cobalt", "Dialogues"),
                ],
            },
            {
                "kicker": "PILLAR III · LIVING LEGACY",
                "title": "Lineage, Compassion & Daily Dharma",
                "accent": "gold",
                "edge_label": "Living Path",
                "lead": {
                    "badge": "LEVEL 3 · LIVING PRACTICE",
                    "title": "Institutional Heritage & 3Ds Integration",
                    "lines": [chs[5]["title_en"][:60], chs[6]["title_en"][:60]],
                },
                "nodes": [
                    ch_node(chs[5], "gold", "Legacy"),
                    ch_node(chs[6], "crimson", "Daily 3Ds"),
                ],
            },
        ],
        "synthesis": {
            "badge": "GURU KULA DESAM · DUTY · DIGNITY · DISCIPLINE",
            "title": f"Living the Timeless Wisdom of {book_spec['short_en']}",
            "lines": [
                "First-person autobiographical reflection united with primary verse-by-verse textual mastery",
                "4-Language Global Edition (Tamil · English · Hindi · Telugu) · Illuminated Scroll Atlas & Print Editions",
            ],
            "accent": "teal",
        },
    }


def upsert_by_key(items: list[dict], new_entries: list[dict], key_field: str = "key") -> list[dict]:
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


def run_cmd(cmd: list[str], label: str, check: bool = True) -> bool:
    print(f"\n>>> [{label}] {' '.join(cmd)}", flush=True)
    res = subprocess.run(cmd, cwd=str(REPO))
    if res.returncode != 0 and check:
        raise RuntimeError(f"[{label}] exited with code {res.returncode}")
    return res.returncode == 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", default="", help="Comma-separated book keys (e.g. 99,100,...)")
    ap.add_argument("--wave", type=int, default=0, help="Wave number 1..6")
    ap.add_argument("--skip-paintings", action="store_true")
    ap.add_argument("--skip-atlases", action="store_true")
    ap.add_argument("--skip-site", action="store_true")
    ap.add_argument("--profiles", default="sashanaga,gurukuladesam,shishyan,influenzian,lotusnaga")
    args = ap.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    by_key = {b["key"]: b for b in manifest["books"]}

    if args.keys:
        keys = [k.strip() for k in args.keys.split(",") if k.strip()]
    elif args.wave:
        keys = manifest["waves"][str(args.wave)]["keys"]
    else:
        keys = [b["key"] for b in manifest["books"] if (REPO / "data" / "books" / f"book{b['key']}.json").exists()]

    if not keys:
        sys.exit("No completed book JSONs found for requested selection.")

    book_paths = [REPO / "data" / "books" / f"book{k}.json" for k in keys]
    missing = [p for p in book_paths if not p.exists()]
    if missing:
        sys.exit(f"Missing book JSONs: {[m.name for m in missing]}")

    # 1. Strict validation
    run_cmd([PY, "scripts/validate_vwi_book.py", *[str(p) for p in book_paths]], "Validate VWI Books")

    loaded = {k: json.loads((REPO / "data" / "books" / f"book{k}.json").read_text(encoding="utf-8")) for k in keys}

    # 2. Update data/book_covers_meta.json
    meta_path = REPO / "data" / "book_covers_meta.json"
    covers_meta = json.loads(meta_path.read_text(encoding="utf-8"))
    for k in keys:
        sp = by_key[k]
        covers_meta[k] = {
            "key": k,
            "slug": sp["slug"],
            "title_en": sp["short_en"],
            "title_ta": sp["title_ta"].split("—")[0].strip(),
            "title_hi": sp["title_hi"].split("—")[0].strip(),
            "title_te": sp["title_te"].split("—")[0].strip(),
            "style_id": sp["style_id"],
            "style_name": sp["style_name"],
            "surface_tone": sp["surface_tone"],
            "nano3_prompt": sp["nano3_prompt"],
        }
    meta_path.write_text(json.dumps(covers_meta, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Updated data/book_covers_meta.json ({len(covers_meta)} entries)")

    # 3. Generate bespoke Nano-3 paintings & 4-lang hardcover covers
    if not args.skip_paintings:
        run_cmd(
            [PY, "scripts/generate_82_nano3_paintings.py", "--keys", ",".join(keys), "--profiles", args.profiles],
            "Nano-3 Cover Paintings",
            check=False,
        )
        # Fallback: for any painting that failed gflow quota/timeout, copy valid chapter hero image so 4-lang cover always builds cleanly
        raw_dir = REPO / "assets" / "covers" / "raw_nano3"
        raw_dir.mkdir(parents=True, exist_ok=True)
        for k in keys:
            raw_p = raw_dir / f"book_{k}.jpg"
            if not raw_p.exists() or raw_p.stat().st_size < 25000:
                fb = REPO / "assets" / "chapters" / by_key[k]["cover_image"]
                if fb.exists():
                    raw_p.write_bytes(fb.read_bytes())
                    print(f"  [fallback-art] Copied {fb.name} -> {raw_p.name}")
        run_cmd([PY, "scripts/render_4lang_covers.py", "--keys", ",".join(keys)], "Render 4-Lang Hardcover Covers")

    # 4. Generate Illuminated Scroll Atlas specs, .drawio, .jpg, .pdf
    if not args.skip_atlases:
        diag_dir = REPO / "data" / "diagrams"
        atlas_dir = REPO / "assets" / "diagrams" / "scroll_atlas"
        diag_dir.mkdir(parents=True, exist_ok=True)
        atlas_dir.mkdir(parents=True, exist_ok=True)
        for k in keys:
            sp = by_key[k]
            spec_obj = make_scroll_atlas_spec(sp, loaded[k])
            spec_path = diag_dir / f"book_{k}.json"
            spec_path.write_text(json.dumps(spec_obj, ensure_ascii=False, indent=2), encoding="utf-8")
            out_drawio = atlas_dir / f"book_{k}_{sp['slug']}.drawio"
            run_cmd([PY, "scripts/scroll_atlas_engine.py", str(spec_path), str(out_drawio)], f"Scroll Atlas DrawIO {k}")
        if not run_cmd([PY, "scripts/render_all_scroll_atlases.py", "--newer-only"], "Render Scroll Atlas JPG+PDF", check=False):
            run_cmd([PY, "scripts/render_all_scroll_atlases.py", "--newer-only"], "Retry Render Scroll Atlas JPG+PDF", check=False)

    # 5. Upsert data/catalog.json & data/library_index.json & data/scroll_atlases.json
    now_rev = datetime.now(timezone.utc).strftime("%Y.%m.%d.01")
    cat_path = REPO / "data" / "catalog.json"
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    existing_by_k = {str(b.get("key")): b for b in cat["books"]}

    new_cat_entries = []
    new_lib_entries = []
    for k in keys:
        sp = by_key[k]
        prev = existing_by_k.get(k, {})
        new_cat_entries.append({
            "key": k,
            "portal": "university",
            "tier": sp["tier"],
            "tier_ta": f"மகான் தன்வரலாறு & நூல்சாரம் (நூல் {k})",
            "series": sp["series_en"],
            "series_id": sp["series_id"],
            "series_num": sp["series_num"],
            "is_vedic": True,
            "is_comparative_esoteric": False,
            "title_ta": sp["title_ta"],
            "title_en": sp["title_en"],
            "title_hi": sp["title_hi"],
            "title_te": sp["title_te"],
            "chapters": 7,
            "lessons": 49,
            "has_json": True,
            "cover_thumb": f"assets/covers/en/book_{k}_en.jpg" if (REPO / f"assets/covers/en/book_{k}_en.jpg").exists() else sp["cover_image"],
            "pages_color": prev.get("pages_color", 0),
            "pdf_color": prev.get("pdf_color", ""),
            "pdf_bw": prev.get("pdf_bw", ""),
            "sources_line": sp["sources_line"],
            "chapters_count": 7,
            "lessons_count": 49,
            "web_json": f"books/book{k}.json",
            "color_pdf_id": prev.get("color_pdf_id", ""),
            "color_pdf_url": prev.get("color_pdf_url", ""),
            "bw_pdf_id": prev.get("bw_pdf_id", ""),
            "bw_pdf_url": prev.get("bw_pdf_url", ""),
            "revision": now_rev,
            "slug": sp["slug"],
        })
        new_lib_entries.append({
            "key": k,
            "slug": sp["slug"],
            "series": sp["series_en"],
            "series_id": sp["series_id"],
            "series_num": sp["series_num"],
            "is_vedic": True,
            "title_en": sp["short_en"],
            "desc_en": sp["subtitle_en"],
            "title_ta": sp["title_ta"],
            "title_hi": sp["title_hi"],
            "title_te": sp["title_te"],
            "tier": sp["tier"],
            "cert": "mastery",
            "level": sp["level"],
            "rank_en": "Vedic Wisdom Scholar" if sp["level"] == 6 else "Vedic Wisdom Fellow",
            "rank_ta": "வேத ஞான அறிஞர் (Scholar)" if sp["level"] == 6 else "வேத ஞான ஆய்வாளர் (Fellow)",
            "ribbon": sp["ribbon"],
            "chapters": 7,
            "cov": {
                "en": f"assets/covers/en/book_{k}_en.jpg?v=15.0",
                "ta": f"assets/covers/ta/book_{k}_ta.jpg?v=15.0",
                "hi": f"assets/covers/hi/book_{k}_hi.jpg?v=15.0",
                "te": f"assets/covers/te/book_{k}_te.jpg?v=15.0",
            },
        })

    cat["books"] = upsert_by_key(cat["books"], new_cat_entries, "key")
    cat["total_books"] = len(cat["books"])
    cat["total_chapters"] = sum(int(b.get("chapters", 7)) for b in cat["books"])
    cat["total_lessons"] = sum(int(b.get("lessons", 49)) for b in cat["books"])
    cat["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Updated data/catalog.json ({cat['total_books']} books, {cat['total_lessons']} lessons)")

    lib_path = REPO / "data" / "library_index.json"
    lib = json.loads(lib_path.read_text(encoding="utf-8"))
    lib = upsert_by_key(lib, new_lib_entries, "key")
    lib_path.write_text(json.dumps(lib, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
    print(f"[OK] Updated data/library_index.json ({len(lib)} books)")

    sa_path = REPO / "data" / "scroll_atlases.json"
    sa = json.loads(sa_path.read_text(encoding="utf-8"))
    for k in keys:
        sp = by_key[k]
        slug = sp["slug"]
        jpg_rel = f"assets/diagrams/scroll_atlas/book_{k}_{slug}.jpg"
        pdf_rel = f"assets/diagrams/scroll_atlas/book_{k}_{slug}.pdf"
        drawio_rel = f"assets/diagrams/scroll_atlas/book_{k}_{slug}.drawio"
        sa["books"][k] = {
            "key": k,
            "slug": slug,
            "title_en": sp["title_en"],
            "title_ta": sp["title_ta"],
            "jpg": jpg_rel if (REPO / jpg_rel).exists() else f"assets/chapters/{sp['cover_image']}",
            "pdf": pdf_rel if (REPO / pdf_rel).exists() else "",
            "drawio": drawio_rel if (REPO / drawio_rel).exists() else "",
            "bonus": [],
        }
    sa["total_books"] = len(sa["books"])
    sa_path.write_text(json.dumps(sa, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[OK] Updated data/scroll_atlases.json ({sa['total_books']} atlases)")

    # 6. Rebuild Student-First AntV chapter infographics
    run_cmd([PY, "scripts/build_chapter_infographics.py"], "Build AntV Chapter Infographics")

    # 7. Rebuild full academy site HTML
    if not args.skip_site:
        run_cmd([PY, "scripts/build_academy_site.py"], "Build Academy Site HTML")

    print(f"\n[SUCCESS] Integrated {len(keys)} books cleanly into gurukuladesam.org!")


if __name__ == "__main__":
    main()
