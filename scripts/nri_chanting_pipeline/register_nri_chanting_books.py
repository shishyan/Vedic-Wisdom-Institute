#!/usr/bin/env python3
"""Register the 5-Level NRI Slokas, Mantras & Pathigams Series (book821–book825) into gurukuladesam.org:
1. Validate all 5 book JSONs with scripts/validate_vwi_book.py (strictly 0 errors).
2. Build hash-keyed 4-language .json.gz prose overlays (data/books/i18n/{en,hi,te}/book<KEY>.json.gz)
   matching hashProseKey() in assets/js/univ-portal.js.
3. Update data/book_covers_meta.json and render 4-language hardcover covers (en/ta/hi/te).
4. Generate Illuminated Scroll Atlas specs (data/diagrams/book_<KEY>.json) & update data/scroll_atlases.json.
5. Generate AntV Chapter Infographics (data/chapter_infographics/book_<KEY>.json).
6. Upsert into data/catalog.json and data/library_index.json.
7. Build /books/<slug>/index.html for all 5 books.
8. Build /chanting/index.html — interactive 5-level NRI portal with live side-by-side viewer
   (LEFT: original Sanskrit Devanagari / Tamil lyrics as-is; RIGHT: English + local language meaning).
"""
from __future__ import annotations

import gzip
import html
import json
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from script_utils import translit_script
from local_foundation_gems import LOCAL_FOUNDATION_GEMS

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MANIFEST_PATH = REPO / "data" / "nri_chanting_5_manifest.json"
VENV_PY = Path("/home/shishyan/GuruKulaDesam_Local/.venv/bin/python")
PY = str(VENV_PY) if VENV_PY.exists() else sys.executable

B36 = "0123456789abcdefghijklmnopqrstuvwxyz"


def esc(s) -> str:
    return html.escape(str(s or ""))


def to_base36(n: int) -> str:
    n &= 0xFFFFFFFF
    if n == 0:
        return "0"
    chars = []
    while n:
        n, r = divmod(n, 36)
        chars.append(B36[r])
    return "".join(reversed(chars))


def hash_prose_key(s: str) -> str:
    norm = re.sub(r"\s+", " ", str(s or "")).strip()
    h1 = 0x811C9DC5
    h2 = 0x9E3779B9
    u16 = norm.encode("utf-16-le")
    for idx in range(0, len(u16), 2):
        c = u16[idx] | (u16[idx + 1] << 8)
        i = idx // 2
        h1 = ((h1 ^ c) * 0x01000193) & 0xFFFFFFFF
        h2 = ((h2 ^ (c + i)) * 0x85EBCA6B) & 0xFFFFFFFF
    return f"{to_base36(h1)}_{to_base36(h2)}"


def build_i18n_overlays(book_spec: dict, book_data: dict) -> dict[str, int]:
    """Generate data/books/i18n/{en,hi,te}/book<KEY>.json.gz directly from structured 4-language book JSON."""
    bk = book_spec["key"]
    maps: dict[str, dict[str, str]] = {"en": {}, "hi": {}, "te": {}}

    def add_pair(src: str, en: str = "", hi: str = "", te: str = ""):
        src_n = re.sub(r"\s+", " ", str(src or "")).strip()
        if len(src_n) < 2:
            return
        hk = hash_prose_key(src_n)
        if en:
            maps["en"][hk] = str(en).strip()
        if hi:
            maps["hi"][hk] = str(hi).strip()
        if te:
            maps["te"][hk] = str(te).strip()

    add_pair(book_data.get("title_ta", ""), book_spec["title_en"], book_spec["title_hi"], book_spec["title_te"])
    add_pair(book_data.get("tier_ta", ""), book_spec["course_tier"], book_spec["title_hi"], book_spec["title_te"])

    for ci, ch in enumerate(book_data.get("chapters", [])):
        cspec = book_spec["chapters"][ci] if ci < len(book_spec["chapters"]) else {}
        add_pair(ch.get("title_ta", ""), cspec.get("title_en", ch.get("title_en", "")), cspec.get("title_hi", ""), cspec.get("title_te", ""))
        for ls in ch.get("lessons", []):
            add_pair(ls.get("title_ta", ""), ls.get("title_en", ""), ls.get("title_hi", ls.get("title_en", "")), ls.get("title_te", ls.get("title_en", "")))
            add_pair(
                ls.get("meaning", ""),
                ls.get("meaning_en", ""),
                f"{ls.get('meaning_en', '')}\n\n{ls.get('meaning_hi', '')}".strip() if ls.get("meaning_hi") else ls.get("meaning_en", ""),
                f"{ls.get('meaning_en', '')}\n\n{ls.get('meaning_te', '')}".strip() if ls.get("meaning_te") else ls.get("meaning_en", ""),
            )
            if ls.get("meaning_ta"):
                add_pair(
                    ls.get("meaning_ta", ""),
                    ls.get("meaning_en", ""),
                    ls.get("meaning_hi", ls.get("meaning_en", "")),
                    ls.get("meaning_te", ls.get("meaning_en", "")),
                )

    counts = {}
    for lang, mapping in maps.items():
        out_dir = REPO / "data" / "books" / "i18n" / lang
        out_dir.mkdir(parents=True, exist_ok=True)
        out_p = out_dir / f"book{bk}.json.gz"
        with gzip.open(out_p, "wt", encoding="utf-8", compresslevel=9) as gz:
            json.dump(mapping, gz, ensure_ascii=False, separators=(",", ":"))
        counts[lang] = len(mapping)
    return counts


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


def ensure_cover_source_and_render(manifest: dict):
    """Ensure raw_nano3 source exists for book821–825 (sourced from curated chapter hero art) and render 4-lang covers."""
    raw_dir = REPO / "assets" / "covers" / "raw_nano3"
    raw_dir.mkdir(parents=True, exist_ok=True)
    meta_path = REPO / "data" / "book_covers_meta.json"
    meta = json.loads(meta_path.read_text(encoding="utf-8")) if meta_path.exists() else {}

    keys = []
    for b in manifest["books"]:
        bk = b["key"]
        keys.append(bk)
        raw_p = raw_dir / f"book_{bk}.jpg"
        if not raw_p.exists():
            src = REPO / "assets" / "chapters" / b["cover_image"]
            if src.exists():
                img = Image.open(src).convert("RGB")
                # Center crop to 2:3 vertical cover aspect
                tw, th = 1000, 1500
                w, h = img.size
                target_r = tw / th
                cur_r = w / h
                if cur_r > target_r:
                    nw = int(h * target_r)
                    img = img.crop(((w - nw) // 2, 0, (w - nw) // 2 + nw, h))
                else:
                    nh = int(w / target_r)
                    img = img.crop((0, (h - nh) // 2, w, (h - nh) // 2 + nh))
                img.resize((tw, th), Image.Resampling.LANCZOS).save(raw_p, "JPEG", quality=92)
        meta[bk] = {
            "key": bk,
            "raw_file": f"book_{bk}.jpg",
            "fallback_image": b["cover_image"],
            "title_en": b["short_en"],
            "title_ta": b["title_ta"].split("—")[0].strip(),
            "title_hi": b["title_hi"].split("—")[0].strip(),
            "title_te": b["title_te"].split("—")[0].strip(),
            "subtitle_en": f"Level {b['level']} · Original Script + 4-Lang Meaning",
            "subtitle_ta": f"நிலை {b['level']} · மூலமும் 4-மொழிப் பொருளும்",
            "subtitle_hi": f"स्तर {b['level']} · मूल एवं 4-भाषा अर्थ",
            "subtitle_te": f"స్థాయి {b['level']} · మూలం & 4-భాషా అర్థం",
            "palette": "royal_gold",
        }
    meta_path.write_text(json.dumps(meta, ensure_ascii=False, indent=2), encoding="utf-8")

    # Render 4-language covers via existing tool
    r = subprocess.run(
        [PY, str(REPO / "scripts" / "render_4lang_covers.py"), "--keys", ",".join(keys)],
        cwd=str(REPO),
        capture_output=True,
        text=True,
    )
    print(f"[covers] rc={r.returncode} stdout={r.stdout[-300:].strip()} stderr={r.stderr[-300:].strip()}")


def make_scroll_atlas(b: dict, bdata: dict) -> dict:
    bk = b["key"]
    chs = bdata["chapters"]

    def node(ch: dict, accent: str, edge: str) -> dict:
        lt = [l.get("title_en", "")[:46] for l in ch["lessons"][:2]]
        return {
            "title": f"Ch {ch['num']}: {ch['title_en'][:50]}",
            "badge": f"CHAPTER {ch['num']}",
            "lines": [lt[0] if lt else "", lt[1] if len(lt) > 1 else ""],
            "accent": accent,
            "level": 4,
            "dashed": False,
            "edge_label": edge,
        }

    return {
        "book_key": bk,
        "slug": b["slug"],
        "title": f"{b['short_en']} — Side-by-Side Original Script & Meaning",
        "subtitle_footer": f"BOOK {bk} · NRI LEVEL {b['level']}",
        "sources": b["sources_line"][:125],
        "root": {
            "badge": f"LEVEL {b['level']} · BOOK {bk} NRI CHANTING SERIES",
            "title": b["short_en"],
            "lines": [b["course_tier"], "7 Chapters · 49 Lessons · Left: Original Script | Right: English + Local Meaning"],
            "accent": "indigo",
        },
        "pillars": [
            {
                "kicker": "PILLAR I · OPENING CHANTS",
                "title": "Invocations & Daily Rhythm",
                "accent": "teal",
                "edge_label": "Begin",
                "lead": {"badge": "LEVEL 3", "title": "Foundation Hymns", "lines": [chs[0]["title_en"][:52], chs[1]["title_en"][:52]]},
                "nodes": [node(chs[0], "teal", "Ch 1"), node(chs[1], "emerald", "Ch 2")],
            },
            {
                "kicker": "PILLAR II · CORE TRADITION",
                "title": "Devotion & Deep Meaning",
                "accent": "indigo",
                "edge_label": "Study",
                "lead": {"badge": "LEVEL 3", "title": "Original Script + Padavurai", "lines": [chs[2]["title_en"][:52], chs[3]["title_en"][:52]]},
                "nodes": [node(chs[2], "indigo", "Ch 3"), node(chs[3], "purple", "Ch 4"), node(chs[4], "cobalt", "Ch 5")],
            },
            {
                "kicker": "PILLAR III · MASTERY & CLOSING",
                "title": "Contemplation & Practice",
                "accent": "gold",
                "edge_label": "Practice",
                "lead": {"badge": "LEVEL 3", "title": "Living Integration", "lines": [chs[5]["title_en"][:52], chs[6]["title_en"][:52]]},
                "nodes": [node(chs[5], "gold", "Ch 6"), node(chs[6], "crimson", "Ch 7")],
            },
        ],
        "synthesis": {
            "badge": "GURU KULA DESAM · 4-LANGUAGE CHANTING COMPANION",
            "title": f"Chanting with Understanding: Level {b['level']}",
            "lines": [b["subtitle_en"][:110], "EN · TA · HI · TE Side-by-Side Edition"],
        },
    }


def make_chapter_infographics(b: dict, bdata: dict) -> dict:
    chapters = []
    for ch in bdata["chapters"]:
        items = [
            {
                "label": ls.get("title_en", "")[:42],
                "desc": (ls.get("meaning_en", "") or ls.get("key_takeaway", ""))[:90],
            }
            for ls in ch.get("lessons", [])
        ]
        chapters.append({
            "ch_num": ch["num"],
            "title_en": ch["title_en"],
            "title_ta": ch["title_ta"],
            "template": "sequence-snake-steps-compact-card",
            "items": items,
        })
    return {
        "book_key": b["key"],
        "slug": b["slug"],
        "title_en": b["short_en"],
        "chapters": chapters,
    }


def write_book_landing_html(b: dict, pdf_links: dict):
    bk = b["key"]
    slug = b["slug"]
    out_dir = REPO / "books" / slug
    out_dir.mkdir(parents=True, exist_ok=True)
    primary = f"/reader/?book={bk}&ch=1&view=book"
    web = f"/reader/?book={bk}&ch=1&view=web"
    cov = f"/assets/covers/en/book_{bk}_en.jpg"
    pdf_btns = "".join(
        f'<a class="btn sec" href="{esc(url)}" target="_blank" rel="noopener">{lbl}</a>'
        for lbl, url in pdf_links.items() if url
    )
    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(b['title_en'])} | Guru Kula Desam</title>
  <meta name="description" content="{esc(b['subtitle_en'])}" />
  <meta http-equiv="refresh" content="0; url={primary}" />
  <link rel="icon" type="image/png" href="../../assets/logo.png" />
  <style>
    body {{ margin:0; background:#0d0917; color:#f8fafc; font-family:Inter,'Noto Sans Tamil','Noto Sans Devanagari','Noto Sans Telugu',sans-serif; min-height:100vh; display:flex; align-items:center; justify-content:center; padding:24px; }}
    .card {{ max-width:560px; width:100%; background:#181228; border:1px solid rgba(245,200,91,.42); border-radius:20px; padding:26px; text-align:center; box-shadow:0 24px 60px rgba(0,0,0,.55); }}
    .card img {{ width:170px; height:255px; object-fit:cover; border-radius:10px; border:2px solid #f5c85b; margin-bottom:16px; }}
    h1 {{ font-size:20px; margin:0 0 6px; color:#fde68a; }}
    p {{ font-size:14px; color:#cbd5e1; margin:0 0 18px; line-height:1.5; }}
    .btn {{ display:inline-block; padding:11px 18px; margin:5px; border-radius:10px; text-decoration:none; font-weight:700; font-size:13.5px; }}
    .btn.pri {{ background:linear-gradient(135deg,#e11d48,#f59e0b); color:#fff; }}
    .btn.sec {{ background:rgba(255,255,255,.1); color:#fde68a; border:1px solid rgba(245,200,91,.4); }}
  </style>
  <script>location.replace("{primary}");</script>
</head>
<body>
  <div class="card">
    <img src="{cov}" alt="{esc(b['short_en'])}" />
    <h1>{esc(b['short_en'])}</h1>
    <p>{esc(b['title_ta'])}<br/>{esc(b['course_tier'])}<br/>Opening in <strong>3D Book Reader</strong>…</p>
    <div>
      <a class="btn pri" href="{primary}">Open Book Reader →</a>
      <a class="btn sec" href="{web}">Web Reader</a>
      <a class="btn sec" href="/chanting/">All 5 Levels</a>
    </div>
    <div style="margin-top:8px;">{pdf_btns}</div>
  </div>
</body>
</html>
"""
    (out_dir / "index.html").write_text(html_doc, encoding="utf-8")


def write_chanting_portal(manifest: dict, books_data: dict[str, dict], pdf_map: dict[str, dict]):
    """Create /chanting/index.html with an interactive side-by-side reader
    (LEFT = Original Sanskrit Devanagari / Tamil script as-is; RIGHT = English + local language meaning).
    """
    compact_books = []
    for b in manifest["books"]:
        bk = b["key"]
        bd = books_data[bk]
        chapters = []
        for ci, ch in enumerate(bd["chapters"]):
            cspec = b["chapters"][ci] if ci < len(b["chapters"]) else {}
            lessons = []
            for ls in ch["lessons"]:
                orig = ls.get("original_script") or ls.get("verse_ta", "")
                ol = ls.get("original_lang", "sa")
                tr = ls.get("translit", "")
                lessons.append({
                    "code": ls["code"],
                    "title_en": ls.get("title_en", ""),
                    "title_ta": ls.get("title_ta", ""),
                    "source": ls.get("source", ""),
                    "orig": orig,
                    "orig_lang": ol,
                    "s_ta": translit_script(orig, ol, "ta", existing_iast=tr),
                    "s_hi": translit_script(orig, ol, "hi", existing_iast=tr),
                    "s_te": translit_script(orig, ol, "te", existing_iast=tr),
                    "s_en": translit_script(orig, ol, "en", existing_iast=tr),
                    "img": f"/assets/chapters/{ls.get('image','')}" if ls.get("image") else "",
                    "translit": tr,
                    "padavurai": ls.get("padavurai", ""),
                    "m_en": ls.get("meaning_en") or ls.get("meaning", ""),
                    "m_ta": ls.get("meaning_ta") or ls.get("meaning", ""),
                    "m_hi": ls.get("meaning_hi") or "",
                    "m_te": ls.get("meaning_te") or "",
                    "takeaway": ls.get("key_takeaway", ""),
                })
            chapters.append({
                "num": ch["num"],
                "title_en": ch.get("title_en", ""),
                "title_ta": ch.get("title_ta", ""),
                "title_hi": cspec.get("title_hi", ch.get("title_en", "")),
                "title_te": cspec.get("title_te", ch.get("title_en", "")),
                "lessons": lessons,
            })
        compact_books.append({
            "key": bk,
            "level": b["level"],
            "slug": b["slug"],
            "course_tier": b["course_tier"],
            "short_en": b["short_en"],
            "title_en": b["title_en"],
            "title_ta": b["title_ta"],
            "title_hi": b["title_hi"],
            "title_te": b["title_te"],
            "subtitle_en": b["subtitle_en"],
            "cover": f"/assets/covers/en/book_{bk}_en.jpg" if (REPO / f"assets/covers/en/book_{bk}_en.jpg").exists() else f"/assets/chapters/{b['cover_image']}",
            "pdfs": pdf_map.get(bk, {}),
            "chapters": chapters,
        })

    data_json = json.dumps(compact_books, ensure_ascii=False)
    gems_json = json.dumps(LOCAL_FOUNDATION_GEMS, ensure_ascii=False)
    out_dir = REPO / "chanting"
    out_dir.mkdir(parents=True, exist_ok=True)
    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Slokas, Mantras &amp; Pathigams — 5-Level NRI Chanting Series (4 Languages) | Guru Kula Desam</title>
  <meta name="description" content="5-Level progressive chanting library for Non-Resident Indians: original Sanskrit Devanagari & Tamil lyrics on the left, full English + Tamil/Hindi/Telugu meaning on the right." />
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;800&family=Inter:wght@400;600;700;800&family=Noto+Sans+Tamil:wght@400;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&family=Noto+Sans+Telugu:wght@400;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {{ --bg:#0d0917; --card:#181228; --panel:#201836; --gold:#f5c85b; --crimson:#e11d48; --teal:#14b8a6; --text:#f8fafc; --muted:#cbd5e1; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:radial-gradient(circle at top,#2a1440,#0d0917 65%); color:var(--text); font-family:'Inter','Noto Sans Tamil','Noto Sans Devanagari','Noto Sans Telugu',sans-serif; min-height:100vh; }}
    .wrap {{ max-width:1380px; margin:0 auto; padding:26px 20px 64px; }}
    .hero {{ background:linear-gradient(135deg,rgba(245,200,91,.16),rgba(225,29,72,.18)); border:1.5px solid rgba(245,200,91,.42); border-radius:22px; padding:28px; margin-bottom:20px; }}
    .kicker {{ color:var(--gold); font-size:12.5px; font-weight:800; letter-spacing:1.2px; text-transform:uppercase; }}
    h1 {{ font-family:'Cinzel','Noto Sans Tamil',serif; font-size:clamp(22px,3.2vw,36px); margin:8px 0; }}
    .sub {{ color:var(--muted); font-size:15px; line-height:1.55; max-width:960px; margin:0 0 14px; }}
    .top-bar {{ display:flex; flex-wrap:wrap; gap:10px; align-items:center; justify-content:space-between; }}
    .lang-switch {{ display:flex; gap:6px; flex-wrap:wrap; }}
    .lang-btn {{ background:rgba(255,255,255,.08); color:#fef3c7; border:1px solid rgba(245,200,91,.38); border-radius:999px; padding:8px 14px; font-weight:700; cursor:pointer; font-size:13px; }}
    .lang-btn.active {{ background:linear-gradient(135deg,#e11d48,#f59e0b); color:#fff; border-color:transparent; }}
    .levels {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(235px,1fr)); gap:14px; margin-bottom:22px; }}
    .lvl-card {{ background:var(--card); border:1.5px solid rgba(245,200,91,.22); border-radius:16px; padding:14px; cursor:pointer; transition:all .16s; display:flex; flex-direction:column; gap:8px; }}
    .lvl-card:hover, .lvl-card.active {{ border-color:var(--gold); background:#23183b; transform:translateY(-2px); }}
    .lvl-top {{ display:flex; gap:10px; align-items:center; }}
    .lvl-top img {{ width:54px; height:81px; object-fit:cover; border-radius:6px; border:1px solid rgba(245,200,91,.45); flex-shrink:0; }}
    .lvl-badge {{ font-size:11px; font-weight:800; color:#fde68a; text-transform:uppercase; }}
    .lvl-title {{ font-size:14.5px; font-weight:800; line-height:1.25; }}
    .lvl-tier {{ font-size:11.8px; color:var(--muted); }}
    .lvl-actions {{ display:flex; flex-wrap:wrap; gap:6px; margin-top:auto; }}
    .chip-link {{ font-size:11.5px; padding:5px 9px; border-radius:8px; text-decoration:none; font-weight:700; background:rgba(255,255,255,.09); color:#fef3c7; border:1px solid rgba(245,200,91,.3); }}
    .chip-link.pri {{ background:linear-gradient(135deg,#e11d48,#f59e0b); color:#fff; border:none; }}
    .ch-tabs {{ display:flex; flex-wrap:wrap; gap:8px; margin:14px 0 18px; }}
    .ch-tab {{ background:var(--card); border:1px solid rgba(245,200,91,.28); color:#e2e8f0; border-radius:10px; padding:8px 13px; cursor:pointer; font-size:13px; font-weight:700; }}
    .ch-tab.active {{ background:#f5c85b; color:#181228; border-color:#f5c85b; }}
    .spread {{ display:grid; grid-template-columns:1fr 1fr; border:1.5px solid rgba(245,200,91,.32); border-radius:18px; overflow:hidden; margin-bottom:16px; background:var(--card); }}
    @media (max-width:860px) {{ .spread {{ grid-template-columns:1fr; }} }}
    .col-left {{ padding:22px; background:#f8fafc; color:#0f172a; border-right:2px solid #1e3a8a; }}
    .col-right {{ padding:22px; background:#1c1430; color:#f8fafc; }}
    .col-label {{ font-size:11px; font-weight:800; letter-spacing:1px; text-transform:uppercase; margin-bottom:8px; }}
    .col-left .col-label {{ color:#1e3a8a; }}
    .col-right .col-label {{ color:#f5c85b; }}
    .les-head {{ font-size:16.5px; font-weight:800; margin-bottom:10px; color:#0f172a; }}
    .orig-text {{ position:relative; font-size:21px; line-height:1.8; font-weight:700; white-space:pre-line; font-family:'Noto Sans Tamil','Noto Sans Devanagari','Noto Sans Telugu',serif; color:#0f172a; background:#eef2ff; border-left:5px solid #1e3a8a; border:1px solid #c7d2fe; border-left-width:5px; border-left-color:#1e3a8a; border-radius:0 10px 10px 0; padding:16px 16px 14px 34px; box-shadow:0 3px 10px rgba(30,58,138,.08); }}
    .orig-text::before {{ content:"“"; position:absolute; top:2px; left:10px; font-family:Georgia,serif; font-size:38px; line-height:1; color:#3730a3; }}
    .orig-sub {{ margin-top:10px; font-size:13.5px; line-height:1.58; color:#1e293b; background:#ffffff; border-left:4px solid #6366f1; padding:8px 11px; border-radius:0 6px 6px 0; white-space:pre-line; }}
    .right-top {{ display:flex; gap:14px; align-items:flex-start; }}
    .right-copy {{ flex:1; min-width:0; }}
    .les-art {{ width:190px; flex-shrink:0; border-radius:10px; overflow:hidden; border:1.5px solid rgba(245,200,91,.48); box-shadow:0 6px 18px rgba(0,0,0,.35); background:#110b1d; }}
    .les-art img {{ width:100%; height:152px; object-fit:cover; display:block; }}
    @media (max-width:640px) {{ .right-top {{ flex-direction:column; }} .les-art {{ width:100%; }} .les-art img {{ height:180px; }} }}
    .translit {{ margin-top:12px; font-size:13.5px; line-height:1.6; color:#334155; font-style:italic; white-space:pre-line; border-top:1px dashed #cbd5e1; padding-top:10px; }}
    .src {{ margin-top:8px; font-size:12px; color:#475569; font-weight:600; }}
    .m-block {{ margin-bottom:14px; padding-bottom:12px; border-bottom:1px solid rgba(245,200,91,.16); }}
    .m-block:last-child {{ border-bottom:none; margin-bottom:0; padding-bottom:0; }}
    .m-title {{ font-size:11.5px; font-weight:800; color:#99f6e4; text-transform:uppercase; margin-bottom:4px; }}
    .m-text {{ font-size:14.5px; line-height:1.7; color:#f1f5f9; white-space:pre-line; }}
    .padavurai {{ font-size:13px; color:#fde68a; line-height:1.6; }}
  </style>
</head>
<body>
  <div class="wrap">
    <section class="hero">
      <div class="kicker">Guru Kula Desam · 5-Level NRI Chanting &amp; Hymns Companion</div>
      <h1>Slokas, Mantras &amp; Pathigams — Original Script &amp; Meaning</h1>
      <p class="sub">Designed for <strong>Non-Resident Indian (NRI) learners &amp; families</strong> across <strong>5 progressive levels</strong> — from everyday morning &amp; mealtime slokas (Level 1) to Vedic Suktas, Sri Rudram &amp; Master Tamil Pathigams (Level 5). <strong>Left side:</strong> Original Sanskrit (Devanagari) or Tamil script as-is. <strong>Right side:</strong> Complete meaning in English and your chosen local language.</p>
      <div class="top-bar">
        <div class="lang-switch" id="langSwitch">
          <button class="lang-btn active" data-lang="ta">தமிழ் + English</button>
          <button class="lang-btn" data-lang="hi">हिन्दी + English</button>
          <button class="lang-btn" data-lang="te">తెలుగు + English</button>
          <button class="lang-btn" data-lang="en">English Only</button>
        </div>
        <a class="chip-link" href="/">← Back to gurukuladesam.org</a>
      </div>
    </section>

    <div class="levels" id="levelsGrid"></div>
    <div id="activeBookMeta" style="margin-bottom:8px;"></div>
    <div class="ch-tabs" id="chTabs"></div>
    <div id="localGemsSection"></div>
    <div id="spreadsContainer"></div>
  </div>

  <script>
    const BOOKS = {data_json};
    const LOCAL_GEMS = {gems_json};
    let activeLang = "ta";
    let activeBookIdx = 0;
    let activeChIdx = 0;

    const LANG_LABELS = {{ ta: "Tamil Meaning (தமிழ் பொருள்)", hi: "Hindi Meaning (हिन्दी अर्थ)", te: "Telugu Meaning (తెలుగు అర్థం)", en: "English Meaning" }};

    function esc(s) {{
      return String(s || "").replace(/[&<>"]/g, c => ({{"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}}[c]));
    }}

    function renderLevels() {{
      const g = document.getElementById("levelsGrid");
      g.innerHTML = BOOKS.map((b, i) => {{
        const title = activeLang === "ta" ? b.title_ta : activeLang === "hi" ? b.title_hi : activeLang === "te" ? b.title_te : b.short_en;
        const pdfLinks = Object.entries(b.pdfs || {{}}).map(([k, u]) => u ? `<a class="chip-link" href="${{esc(u)}}" target="_blank" rel="noopener">${{esc(k.toUpperCase())}} PDF</a>` : "").join("");
        return `<div class="lvl-card ${{i===activeBookIdx?'active':''}}" onclick="selectBook(${{i}})">
          <div class="lvl-top">
            <img src="${{esc(b.cover)}}" alt="${{esc(b.short_en)}}" />
            <div>
              <div class="lvl-badge">Level ${{b.level}} · Book ${{b.key}}</div>
              <div class="lvl-title">${{esc(title.split("—")[0])}}</div>
              <div class="lvl-tier">${{esc(b.course_tier)}}</div>
            </div>
          </div>
          <div class="lvl-actions" onclick="event.stopPropagation()">
            <a class="chip-link pri" href="/reader/?book=${{b.key}}&ch=1&view=book">3D Book Reader</a>
            ${{pdfLinks}}
          </div>
        </div>`;
      }}).join("");
    }}

    function renderChapters() {{
      const b = BOOKS[activeBookIdx];
      document.getElementById("activeBookMeta").innerHTML =
        `<div style="font-size:19px;font-weight:800;color:#fde68a;">Level ${{b.level}}: ${{esc(b.short_en)}}</div>
         <div style="font-size:13.5px;color:#cbd5e1;">${{esc(b.subtitle_en)}}</div>`;
      const tabs = document.getElementById("chTabs");
      tabs.innerHTML = b.chapters.map((c, i) => {{
        const ct = activeLang === "ta" ? c.title_ta : activeLang === "hi" ? c.title_hi : activeLang === "te" ? c.title_te : c.title_en;
        return `<button class="ch-tab ${{i===activeChIdx?'active':''}}" onclick="selectChapter(${{i}})">Ch ${{c.num}}: ${{esc(ct)}}</button>`;
      }}).join("");
    }}

    function renderSpreads() {{
      const b = BOOKS[activeBookIdx];
      const ch = b.chapters[activeChIdx];
      const box = document.getElementById("spreadsContainer");
      const PRIMARY_LABELS = {{
        ta: "Tamil Script — Chant First (தமிழ் வாசிப்பு)",
        hi: "Devanagari Script — Chant First (देवनागरी पाठ)",
        te: "Telugu Script — Chant First (తెలుగు పఠనం)",
        en: "English / IAST Chanting Guide — Read First",
      }};
      box.innerHTML = ch.lessons.map(ls => {{
        const primaryTxt = activeLang === "ta" ? ls.s_ta : activeLang === "hi" ? ls.s_hi : activeLang === "te" ? ls.s_te : ls.s_en;
        const origLabel = ls.orig_lang === "ta" ? "Tamil" : ls.orig_lang === "hi" ? "Awadhi / Devanagari" : "Sanskrit Devanagari";
        const showOrigSub = primaryTxt.trim() !== ls.orig.trim();
        const origSubBlock = showOrigSub
          ? `<div class="orig-sub"><strong style="font-size:10.5px;text-transform:uppercase;color:#8b1e2d;">${{origLabel}} Original:</strong><br/>${{esc(ls.orig)}}</div>`
          : "";
        const trBlock = (activeLang !== "en" && ls.translit)
          ? `<div class="translit">${{esc(ls.translit)}}</div>`
          : "";
        const artBlock = ls.img
          ? `<div class="les-art"><img src="${{esc(ls.img)}}" alt="${{esc(ls.title_en)}}" loading="lazy" /></div>`
          : "";
        const localVal = activeLang === "ta" ? ls.m_ta : activeLang === "hi" ? ls.m_hi : activeLang === "te" ? ls.m_te : "";
        const meaningBlocks = (activeLang !== "en" && localVal)
          ? `<div class="m-block"><div class="m-title">${{LANG_LABELS[activeLang]}}</div><div class="m-text">${{esc(localVal)}}</div></div>
             <div class="m-block"><div class="m-title">English Meaning</div><div class="m-text">${{esc(ls.m_en)}}</div></div>`
          : `<div class="m-block"><div class="m-title">English Meaning</div><div class="m-text">${{esc(ls.m_en)}}</div></div>`;
        return `<article class="spread">
          <div class="col-left">
            <div class="col-label">${{PRIMARY_LABELS[activeLang]}}</div>
            <div class="les-head">${{esc(ls.code)}} · ${{esc(ls.title_en)}}</div>
            <div class="orig-text">${{esc(primaryTxt)}}</div>
            ${{origSubBlock}}
            ${{trBlock}}
            <div class="src">— ${{esc(ls.source)}}</div>
          </div>
          <div class="col-right">
            <div class="right-top">
              <div class="right-copy">
                <div class="col-label">Complete Meaning &amp; Study</div>
                ${{meaningBlocks}}
              </div>
              ${{artBlock}}
            </div>
            <div class="m-block" style="margin-top:10px;padding-top:10px;border-top:1px dashed rgba(245,200,91,.2);">
              <div class="m-title">Word-by-Word (Padavurai)</div>
              <div class="padavurai">${{esc(ls.padavurai)}}</div>
            </div>
          </div>
        </article>`;
      }}).join("");
    }}

    function renderLocalGems() {{
      const gbox = document.getElementById("localGemsSection");
      const b = BOOKS[activeBookIdx];
      if (!b || b.level !== 1 || activeChIdx !== 0 || !LOCAL_GEMS[activeLang]) {{
        gbox.innerHTML = "";
        return;
      }}
      const fg = LOCAL_GEMS[activeLang];
      const cards = fg.items.map(it => `<article class="spread">
        <div class="col-left">
          <div class="col-label">★ ${{esc(it.code)}} · Local Foundation Favorite</div>
          <div class="les-head">${{esc(it.title)}}</div>
          <div class="orig-text">${{esc(it.script)}}</div>
          <div class="translit">${{esc(it.translit)}}</div>
          <div class="src">— ${{esc(it.source)}}</div>
        </div>
        <div class="col-right">
          <div class="right-top">
            <div class="right-copy">
              <div class="col-label">Complete Meaning</div>
              <div class="m-block"><div class="m-title">${{LANG_LABELS[activeLang]}}</div><div class="m-text">${{esc(it.meaning_local)}}</div></div>
              <div class="m-block"><div class="m-title">English Meaning</div><div class="m-text">${{esc(it.meaning_en)}}</div></div>
            </div>
            ${{it.image ? `<div class="les-art"><img src="/assets/chapters/${{esc(it.image)}}" alt="${{esc(it.title)}}" loading="lazy" /></div>` : ""}}
          </div>
        </div>
      </article>`).join("");
      gbox.innerHTML = `<div style="margin:14px 0 6px;padding:12px 16px;border-radius:12px;background:rgba(20,184,166,.18);border:1px solid rgba(45,212,191,.45);">
        <div style="font-size:15px;font-weight:800;color:#99f6e4;">★ ${{esc(fg.heading_en)}}</div>
        <div style="font-size:13.5px;color:#e2e8f0;">${{esc(fg.heading_local)}}</div>
      </div>${{cards}}`;
    }}

    function selectBook(i) {{ activeBookIdx = i; activeChIdx = 0; renderLevels(); renderChapters(); renderLocalGems(); renderSpreads(); }}
    function selectChapter(i) {{ activeChIdx = i; renderChapters(); renderLocalGems(); renderSpreads(); }}

    document.querySelectorAll(".lang-btn").forEach(btn => {{
      btn.addEventListener("click", () => {{
        document.querySelectorAll(".lang-btn").forEach(b => b.classList.remove("active"));
        btn.classList.add("active");
        activeLang = btn.dataset.lang;
        renderLevels(); renderChapters(); renderLocalGems(); renderSpreads();
      }});
    }});

    renderLevels(); renderChapters(); renderLocalGems(); renderSpreads();
  </script>
</body>
</html>
"""
    (out_dir / "index.html").write_text(html_doc, encoding="utf-8")


def main():
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    books_data = {}
    for b in manifest["books"]:
        bk = b["key"]
        bp = REPO / "data" / "books" / f"book{bk}.json"
        if not bp.exists():
            print(f"[MISSING] {bp}")
            sys.exit(1)
        r = subprocess.run([PY, str(REPO / "scripts" / "validate_vwi_book.py"), str(bp)], capture_output=True, text=True)
        print(r.stdout.strip())
        if r.returncode != 0:
            print(r.stderr)
            sys.exit(1)
        books_data[bk] = json.loads(bp.read_text(encoding="utf-8"))

    # 1. Build 4-language hash-keyed .json.gz overlays
    for b in manifest["books"]:
        cnt = build_i18n_overlays(b, books_data[b["key"]])
        print(f"[i18n] book{b['key']}: {cnt}")

    # 2. Covers
    ensure_cover_source_and_render(manifest)

    # 3. Scroll Atlases + Infographics
    sa_path = REPO / "data" / "scroll_atlases.json"
    sa_idx = json.loads(sa_path.read_text(encoding="utf-8")) if sa_path.exists() else {}
    for b in manifest["books"]:
        bk = b["key"]
        spec = make_scroll_atlas(b, books_data[bk])
        (REPO / "data" / "diagrams" / f"book_{bk}.json").write_text(json.dumps(spec, ensure_ascii=False, indent=2), encoding="utf-8")
        if isinstance(sa_idx, dict):
            sa_idx[bk] = {
                "book_key": bk,
                "slug": b["slug"],
                "title": spec["title"],
                "diagram_json": f"data/diagrams/book_{bk}.json",
            }
        info = make_chapter_infographics(b, books_data[bk])
        (REPO / "data" / "chapter_infographics" / f"book_{bk}.json").write_text(json.dumps(info, ensure_ascii=False, indent=2), encoding="utf-8")
    sa_path.write_text(json.dumps(sa_idx, ensure_ascii=False, indent=2), encoding="utf-8")

    # 4. Upsert catalog.json & library_index.json
    cat_path = REPO / "data" / "catalog.json"
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    li_path = REPO / "data" / "library_index.json"
    li = json.loads(li_path.read_text(encoding="utf-8"))
    now_iso = datetime.now(timezone.utc).isoformat()

    new_cat, new_li = [], []
    pdf_map = {}
    existing_cat = {str(x.get("key")): x for x in (cat if isinstance(cat, list) else cat.get("books", []))}
    for b in manifest["books"]:
        bk = b["key"]
        ex = existing_cat.get(bk, {})
        pdfs = ex.get("nri_pdfs", {})
        pdf_map[bk] = pdfs
        entry_li = {
            "key": bk,
            "book_num": int(bk),
            "slug": b["slug"],
            "tier": "Research",
            "series_id": b["series_id"],
            "series_en": b["series_en"],
            "series_ta": b["series_ta"],
            "title_en": b["short_en"],
            "title_ta": b["title_ta"],
            "title_hi": b["title_hi"],
            "title_te": b["title_te"],
            "subtitle_en": b["subtitle_en"],
            "cover_image": b["cover_image"],
            "has_4lang": True,
            "chapters": 7,
            "lessons": 49,
            "reader_url": f"/reader/?book={bk}&ch=1&view=book",
            "portal_url": "/chanting/",
        }
        entry_cat = {**ex, **entry_li, "updated_at": now_iso, "nri_pdfs": pdfs}
        new_li.append(entry_li)
        new_cat.append(entry_cat)

    if isinstance(cat, list):
        cat = upsert_by_key(cat, new_cat, "key")
    else:
        cat["books"] = upsert_by_key(cat.get("books", []), new_cat, "key")
    cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=2), encoding="utf-8")

    li = upsert_by_key(li, new_li, "key")
    li_path.write_text(json.dumps(li, ensure_ascii=False, indent=2), encoding="utf-8")

    # 5. Landing pages + /chanting/ portal
    for b in manifest["books"]:
        write_book_landing_html(b, pdf_map.get(b["key"], {}))
    write_chanting_portal(manifest, books_data, pdf_map)
    print("[DONE] Registered book821–book825, 4-lang i18n overlays, covers, atlases, infographics, and /chanting/ portal!")


if __name__ == "__main__":
    main()
