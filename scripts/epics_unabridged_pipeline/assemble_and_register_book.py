#!/usr/bin/env python3
"""Assemble, validate (0 errors!), register, generate Scroll Atlas + AntV Infographics,
4-language covers, /books/<slug>/index.html (-> /reader/?book=<KEY>&ch=1&view=book),
and Crown Quarto Color & B&W PDFs for REAL Approved Guru Kula Desam Multi-Volume Epic Books.
"""
from __future__ import annotations

import argparse
import base64
import html
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
CHAPTER_IMG_DIR = REPO / "assets" / "chapters"
SERIF_DIR = Path("/usr/share/fonts/truetype/noto")
SANS_DIR = Path("/home/shishyan/GitHub/GuruKulaDesam/data/fonts")
CHROME_BIN = "/home/shishyan/.local/bin/google-chrome"
ALLOWED_ANTV = [
    "sequence-snake-steps-compact-card",
    "list-grid-badge-card",
    "hierarchy-mindmap-branch-gradient-capsule-item",
    "sequence-roadmap-vertical-simple",
]


def esc(s) -> str:
    return html.escape(str(s or ""))


def upsert(lst: list[dict], entry: dict, kfield: str = "key") -> list[dict]:
    out = list(lst)
    k = str(entry[kfield])
    for i, x in enumerate(out):
        if str(x.get(kfield)) == k:
            out[i] = entry
            return out
    out.append(entry)
    return out


def make_scroll_atlas(spec: dict, book: dict) -> dict:
    bk = spec["key"]
    chs = book["chapters"]

    def node(ch, acc, edge):
        return {
            "title": f"Ch {ch['num']}: {ch['title_en'][:50]}",
            "badge": f"CHAPTER {ch['num']}",
            "lines": [ch["lessons"][0]["title_en"][:46], ch["lessons"][3]["title_en"][:46]],
            "accent": acc, "level": 4, "dashed": False, "edge_label": edge,
        }

    return {
        "book_key": bk, "slug": spec["slug"],
        "title": f"{spec['title_en']} — Scroll Atlas",
        "subtitle_footer": f"BOOK {bk} · {spec['series'].upper()}",
        "sources": spec["sources_line"][:125],
        "root": {
            "badge": f"LEVEL 1 · BOOK {bk} ({spec['series'].upper()})",
            "title": spec["short_en"],
            "lines": [spec["subtitle_en"][:90], "7 Chapters · 49 Literary Lessons · Primary PD Sources + Recension Notes"],
            "accent": "indigo",
        },
        "pillars": [
            {"kicker": "PILLAR I · OPENING", "title": "Invocation & Setting", "accent": "teal", "edge_label": "Opening",
             "lead": {"badge": "LEVEL 3", "title": "Frame & Cosmology", "lines": [chs[0]["title_en"][:55], chs[1]["title_en"][:55]]},
             "nodes": [node(chs[0], "teal", "Ch 1"), node(chs[1], "emerald", "Ch 2")]},
            {"kicker": "PILLAR II · ARCHITECTURE", "title": "Allegory & Parva-Sangraha", "accent": "amber", "edge_label": "Structure",
             "lead": {"badge": "LEVEL 3", "title": "Two Trees & 18 Parvas", "lines": [chs[2]["title_en"][:55], chs[3]["title_en"][:55]]},
             "nodes": [node(chs[2], "amber", "Ch 3"), node(chs[3], "orange", "Ch 4"), node(chs[4], "rose", "Ch 5")]},
            {"kicker": "PILLAR III · DEVOTION & LINEAGE", "title": "Paushya & Pauloma", "accent": "violet", "edge_label": "Lineage",
             "lead": {"badge": "LEVEL 3", "title": "Guru-Bhakti & Heritage", "lines": [chs[5]["title_en"][:55], chs[6]["title_en"][:55]]},
             "nodes": [node(chs[5], "violet", "Ch 6"), node(chs[6], "indigo", "Ch 7")]},
        ],
    }


def make_infographics(spec: dict, book: dict) -> dict:
    bk = spec["key"]
    chapters_out = {}
    for idx, ch in enumerate(book["chapters"]):
        tpl = ALLOWED_ANTV[idx % len(ALLOWED_ANTV)]
        items = [{"label": f"{l['code']} {l['title_en'][:30]}", "desc": l.get("key_takeaway", "")[:72], "icon": "book open"} for l in ch["lessons"]]
        chapters_out[ch["num"]] = {
            "title": ch["title_en"],
            "title_ta": ch["title_ta"],
            "template": tpl,
            "items": items,
        }
    return {"book_key": bk, "slug": spec["slug"], "title_en": spec["title_en"], "chapters": chapters_out}


def img_data_uri(p: Path) -> str:
    if not p.exists():
        return ""
    mime = "image/png" if p.suffix.lower() == ".png" else "image/jpeg"
    return f"data:{mime};base64,{base64.b64encode(p.read_bytes()).decode('ascii')}"


def render_covers(spec: dict):
    """Render clean minimalist 4-language hardcover covers (en/ta/hi/te, 800x1200) — Title + Guru Kula Desam only."""
    from playwright.sync_api import sync_playwright
    bk = spec["key"]
    art_p = CHAPTER_IMG_DIR / spec["cover_image"]
    art_uri = img_data_uri(art_p)
    langs = {
        "en": (spec["title_en"], "GURU KULA DESAM"),
        "ta": (spec["title_ta"], "குரு குல தேசம்"),
        "hi": (spec.get("title_hi", spec["title_en"]), "गुरु कुल देशम"),
        "te": (spec.get("title_te", spec["title_en"]), "గురు కుల దేశం"),
    }
    font_css = ""
    for fam, fp in [("NotoSerifTamil", SERIF_DIR / "NotoSerifTamil-Bold.ttf"), ("NotoSansTamil", SANS_DIR / "NotoSansTamil-Bold.ttf")]:
        if fp.exists():
            b64 = base64.b64encode(fp.read_bytes()).decode("ascii")
            font_css += f"@font-face{{font-family:'{fam}';font-weight:700;src:url(data:font/ttf;base64,{b64}) format('truetype');}}"

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME_BIN, args=["--no-sandbox"])
        page = browser.new_page(viewport={"width": 800, "height": 1200})
        for lg, (ttl, org) in langs.items():
            out_p = REPO / "assets" / "covers" / lg / f"book_{bk}_{lg}.jpg"
            out_p.parent.mkdir(parents=True, exist_ok=True)
            fs = 40 if len(ttl) < 42 else (34 if len(ttl) < 64 else 29)
            ff = "'Cinzel','NotoSerifTamil','NotoSansTamil','Noto Sans Devanagari','Noto Sans Telugu',Georgia,serif" if lg == "en" else "'NotoSerifTamil','NotoSansTamil','Noto Sans Devanagari','Noto Sans Telugu',Georgia,serif"
            html_s = f"""<!doctype html><html><head><meta charset='utf-8'><style>
            {font_css}
            *{{box-sizing:border-box;margin:0;padding:0}}
            body{{width:800px;height:1200px;position:relative;background:#120d10;overflow:hidden;color:#faf5ea}}
            .bg{{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;filter:saturate(1.06) contrast(1.04) brightness(0.98)}}
            .top-scrim{{position:absolute;top:0;left:0;right:0;height:31%;background:linear-gradient(180deg,rgba(14,10,12,0.82) 0%,rgba(14,10,12,0.46) 55%,rgba(14,10,12,0) 100%)}}
            .bot-scrim{{position:absolute;bottom:0;left:0;right:0;height:20%;background:linear-gradient(0deg,rgba(12,9,11,0.84) 0%,rgba(12,9,11,0.34) 55%,rgba(12,9,11,0) 100%)}}
            .top{{position:absolute;top:64px;left:54px;right:54px;text-align:center}}
            h1{{font-family:{ff};font-size:{fs}px;line-height:1.28;font-weight:700;letter-spacing:{'0.04em' if lg=='en' else '0.01em'};color:#F8E1A0;text-shadow:0 3px 16px rgba(0,0,0,0.92),0 1px 2px rgba(0,0,0,0.95)}}
            .bot{{position:absolute;bottom:54px;left:48px;right:48px;text-align:center}}
            .org{{font-family:{ff};font-size:21px;font-weight:700;letter-spacing:{'0.24em' if lg=='en' else '0.06em'};color:#F5DC9B;text-shadow:0 2px 10px rgba(0,0,0,0.95)}}
            </style></head><body>
            <img class='bg' src='{art_uri}'/>
            <div class='top-scrim'></div><div class='bot-scrim'></div>
            <div class='top'><h1>{esc(ttl)}</h1></div>
            <div class='bot'><div class='org'>{esc(org)}</div></div></body></html>"""
            page.set_content(html_s, wait_until="load")
            page.screenshot(path=str(out_p), type="jpeg", quality=92)
            print(f"  [cover] {out_p.relative_to(REPO)} ({out_p.stat().st_size//1024} KB)")
        browser.close()


def render_pdfs(spec: dict, book: dict) -> tuple[str, str, int]:
    """Render Crown Quarto (7.5in x 9.25in) Color & B&W PDFs, upload to Google Drive, return clickable URLs."""
    from playwright.sync_api import sync_playwright
    from pypdf import PdfReader
    stage = Path("/tmp/mbh_book_pdfs")
    stage.mkdir(parents=True, exist_ok=True)
    bk = spec["key"]
    drive_subdir = spec.get("drive_subdir", "Mahabharata_108_Volumes")
    rclone_dest = f"gdrive:GuruKulaDesam/Vedic_777_Books/{drive_subdir}"

    font_css = ""
    for fam, wt, p in [
        ("NotoSerifTamil", 400, SERIF_DIR / "NotoSerifTamil-Regular.ttf"),
        ("NotoSerifTamil", 700, SERIF_DIR / "NotoSerifTamil-Bold.ttf"),
        ("NotoSansTamil", 400, SANS_DIR / "NotoSansTamil-Regular.ttf"),
        ("NotoSansTamil", 700, SANS_DIR / "NotoSansTamil-Bold.ttf"),
    ]:
        if p.exists():
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
            font_css += f"@font-face{{font-family:'{fam}';font-weight:{wt};src:url(data:font/ttf;base64,{b64}) format('truetype');}}"

    def make_pdf_html(mode: str) -> str:
        is_bw = mode == "bw"
        bg = "#ffffff" if is_bw else "#fffdf7"
        acc = "#111111" if is_bw else "#6b1d2a"
        gold = "#444444" if is_bw else "#b45309"
        soft = "#f5f5f5" if is_bw else "#fdf6e7"
        cov_p = REPO / "assets" / "covers" / "ta" / f"book_{bk}_ta.jpg"
        cov_uri = img_data_uri(cov_p)

        toc_html = "".join(
            f"<li><b>இயல் {esc(c['num'])}:</b> {esc(c['title_ta'])} <span class='en-sub'>({esc(c['title_en'])})</span></li>"
            for c in book["chapters"]
        )
        img_cache: dict[str, str] = {}
        def cached_uri(fn: str) -> str:
            if fn not in img_cache:
                img_cache[fn] = img_data_uri(CHAPTER_IMG_DIR / fn)
            return img_cache[fn]
        ch_html = []
        for c in book["chapters"]:
            hu = cached_uri(c["hero_image"])
            hero_tag = f"<img class='hero-img' src='{hu}'/>" if hu else ""
            les_blocks = []
            for l in c["lessons"]:
                iu = cached_uri(l["image"])
                itag = f"<img class='les-img' src='{iu}'/>" if iu else ""
                exps = "".join(f"<p>{esc(p)}</p>" for p in l["exposition_paragraphs"])
                stories = "".join(f"<p>{esc(p)}</p>" for p in l["story_paragraphs"])
                sts = l["sacred_text_study"]
                wbw_raw = sts["word_by_word"]
                wbw_items = [wbw_raw] if isinstance(wbw_raw, str) else wbw_raw
                wbw = "".join(f"<li>{esc(w)}</li>" for w in wbw_items)
                dcomm_raw = sts["deep_commentary"]
                dcomm_items = [dcomm_raw] if isinstance(dcomm_raw, str) else dcomm_raw
                dcomm = "".join(f"<p>{esc(p)}</p>" for p in dcomm_items)
                sch = "".join(
                    f"<div class='sch-box'><h5>{esc(s['heading_ta'])}</h5>{''.join(f'<p>{esc(p)}</p>' for p in s['paragraphs'])}<p class='callout'>★ {esc(s.get('callout_ta',''))}</p></div>"
                    for s in l["scholarly_reading"]
                )
                d3 = l["duty_3ds"]
                q_li = "".join(
                    f"<li><b>{k.upper()}:</b> {esc(l['questions'][k])}<br/><i>விடை:</i> {esc(l['question_answers'][k])}</li>"
                    for k in ["what", "how", "who", "when", "where", "why", "while"]
                )
                les_blocks.append(f"""<article class='lesson'>
                <h3>{esc(l['code'])} · {esc(l['title_ta'])}</h3>
                <div class='en-t'>{esc(l['title_en'])}</div>
                <div class='verse'><div class='vta'>{esc(l['verse_ta']).replace(chr(10),'<br/>')}</div>
                <div class='tr'>{esc(l['translit'])}</div><div class='src'>— {esc(l['source'])}</div></div>
                <p><b>பதவுரை:</b> {esc(l['padavurai'])}</p>
                <p><b>முழுப்பொருள்:</b> {esc(l['meaning'])}</p>
                {itag}
                <div class='expo'>{exps}</div>
                <div class='take'><b>மையக் கருத்து:</b> {esc(l['key_takeaway'])}</div>
                <div class='story'><h4>வரலாற்றுக் கதை: {esc(l['story_title'])}</h4>{stories}<p><b>நீதி:</b> {esc(l['story_moral'])}</p></div>
                <div class='sts'><h4>மூலப் பாடல் ஆய்வு ({esc(sts['text_type_ta'])})</h4><p><b>மரபு:</b> {esc(sts['tradition_ta'])}</p>
                <p>{esc(sts['stanzas_en'])}</p><ul>{wbw}</ul>{dcomm}<p><i>பாடபேத / பாராயணக் குறிப்பு:</i> {esc(sts['recitation_note'])}</p></div>
                {sch}
                <div class='d3'><b>கடமை:</b> {esc(d3['kadamai'])} | <b>கட்டுப்பாடு:</b> {esc(d3['kattuppadu'])} | <b>கண்ணியம்:</b> {esc(d3['kanniyam'])}</div>
                <div class='qa'><h4>ஏழு வினா–விடை (7W)</h4><ul>{q_li}</ul></div>
                <p class='act'><b>செயல்பாடு:</b> {esc(l['activity'])}</p>
                <p class='par'><b>பெற்றோர் குறிப்பு:</b> {esc(l['parent_note'])}</p>
                </article>""")
            ch_html.append(f"""<section class='chapter'>
            <div class='ch-open'><div class='kicker'>இயல் {esc(c['num'])} · CHAPTER {esc(c['num'])}</div>
            <h2>{esc(c['title_ta'])}</h2><div class='ch-en'>{esc(c['title_en'])}</div>
            <p class='ch-intro'>{esc(c['intro'])}</p>{hero_tag}</div>
            {''.join(les_blocks)}</section>""")

        return f"""<!doctype html><html><head><meta charset='utf-8'><style>
        {font_css}
        @page{{size:7.5in 9.25in;margin:0.55in 0.55in 0.6in 0.55in}}
        *{{box-sizing:border-box}}
        body{{margin:0;background:{bg};color:#1e1b18;font-family:'NotoSerifTamil',Georgia,serif;font-size:9.3pt;line-height:1.58}}
        .cov-page{{page-break-after:always;text-align:center;margin:-0.55in;padding:0}}
        .cov-page img{{width:7.5in;height:9.25in;object-fit:cover;display:block}}
        .toc-page{{page-break-after:always;padding:24px 8px}}
        .toc-page h1{{color:{acc};border-bottom:2px solid {gold};padding-bottom:8px;font-size:18pt}}
        .toc-page ul{{list-style:none;padding:0;line-height:2.1;font-size:10.5pt}}
        .en-sub{{color:#555;font-size:9.2pt}}
        .chapter{{page-break-before:always}}
        .ch-open{{text-align:center;border-bottom:2px double {acc};padding-bottom:14px;margin-bottom:16px}}
        .kicker{{font-size:9pt;letter-spacing:0.15em;color:{gold};font-weight:700}}
        .ch-open h2{{color:{acc};font-size:16pt;margin:6px 0 3px}}
        .ch-en{{color:#444;font-size:10.5pt;font-style:italic;margin-bottom:8px}}
        .ch-intro{{text-align:justify;font-size:9.5pt;color:#333}}
        .hero-img{{width:100%;max-height:2.5in;object-fit:cover;border-radius:4px;border:1px solid {gold};margin-top:8px}}
        .lesson{{page-break-before:always}}
        .lesson h3{{color:{acc};font-size:12.5pt;margin:0 0 2px;border-left:4px solid {gold};padding-left:8px}}
        .en-t{{color:#555;font-size:9.4pt;font-style:italic;margin:0 0 10px 12px}}
        .verse{{background:{soft};border-left:3px solid {acc};padding:9px 12px;margin:8px 0;border-radius:3px}}
        .vta{{font-weight:700;color:{acc};font-size:10pt;line-height:1.65}}
        .tr{{font-style:italic;color:#444;font-size:8.6pt;margin-top:4px}}
        .src{{font-size:8pt;color:#666;margin-top:3px}}
        .les-img{{width:100%;max-height:2.0in;object-fit:cover;border-radius:4px;margin:8px 0;border:1px solid #ddd}}
        p{{text-align:justify;margin:6px 0}}
        .take,.d3{{background:{soft};border:1px solid {gold};padding:7px 10px;border-radius:3px;margin:8px 0;font-size:8.9pt}}
        .story,.sts,.sch-box,.qa{{border-top:1px solid #ccc;margin-top:9px;padding-top:6px}}
        h4,h5{{color:{acc};margin:4px 0;font-size:9.8pt}}
        .callout{{color:{acc};font-style:italic;border-left:2px solid {gold};padding-left:8px}}
        ul{{padding-left:18px;margin:4px 0;font-size:8.7pt}}
        .act,.par{{font-size:8.6pt;color:#333;background:#f8f8f6;padding:6px 9px;border-radius:3px}}
        </style></head><body>
        <div class='cov-page'><img src='{cov_uri}'/></div>
        <div class='toc-page'><h1>பொருளடக்கம் · Contents</h1>
        <p><b>{esc(book['title_ta'])}</b><br/>{esc(book['title_en'])}<br/><i>{esc(book['sources_line'])}</i></p>
        <ul>{toc_html}</ul></div>
        {''.join(ch_html)}</body></html>"""

    out_urls = {}
    pages_n = 0
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=CHROME_BIN, args=["--no-sandbox"])
        for mode, label in [("color", "Color"), ("bw", "BW")]:
            pdf_p = stage / f"Book{bk}_{spec['slug']}_{label}.pdf"
            page = browser.new_page()
            page.set_content(make_pdf_html(mode), wait_until="load")
            page.pdf(path=str(pdf_p), format=None, width="7.5in", height="9.25in", print_background=True,
                     margin={"top": "0.5in", "right": "0.5in", "bottom": "0.55in", "left": "0.5in"})
            page.close()
            n_pg = len(PdfReader(str(pdf_p)).pages)
            if mode == "color":
                pages_n = n_pg
            subprocess.check_call(["rclone", "copy", str(pdf_p), rclone_dest + "/", "--drive-use-trash=false"])
            link = subprocess.check_output(["rclone", "link", f"{rclone_dest}/{pdf_p.name}"], text=True).strip()
            out_urls[mode] = link
            print(f"  [pdf] {pdf_p.name}: {n_pg} pages | {pdf_p.stat().st_size/1024/1024:.2f} MB -> {link}")
            pdf_p.unlink(missing_ok=True)
        browser.close()
    return out_urls["color"], out_urls["bw"], pages_n


def write_book_page(spec: dict, pdf_c: str, pdf_b: str):
    bk = spec["key"]
    slug = spec["slug"]
    out_p = REPO / "books" / slug / "index.html"
    out_p.parent.mkdir(parents=True, exist_ok=True)
    html_s = f"""<!DOCTYPE html>
<html lang="en" data-lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(spec['title_en'])} | Guru Kula Desam</title>
  <meta name="description" content="{esc(spec['subtitle_en'])}" />
  <meta http-equiv="refresh" content="0; url=../../reader/?book={bk}&ch=1&view=book" />
  <link rel="icon" type="image/png" href="../../assets/logo.png" />
  <style>
    body{{margin:0;background:#0d0917;color:#f8fafc;font-family:Inter,'Noto Sans Tamil',sans-serif;min-height:100vh;display:flex;align-items:center;justify-content:center;padding:24px}}
    .card{{max-width:540px;width:100%;background:#181228;border:1px solid rgba(245,200,91,.42);border-radius:20px;padding:26px;text-align:center;box-shadow:0 24px 60px rgba(0,0,0,.55)}}
    .card img{{width:176px;height:264px;object-fit:cover;border-radius:10px;border:2px solid #f5c85b;margin-bottom:16px}}
    h1{{font-size:20px;margin:0 0 6px;color:#fde68a}}
    p{{font-size:14px;color:#cbd5e1;margin:0 0 18px;line-height:1.5}}
    .btn{{display:inline-block;padding:11px 20px;margin:5px;border-radius:10px;text-decoration:none;font-weight:700;font-size:14px}}
    .btn.pri{{background:linear-gradient(135deg,#8b1e34,#d97706);color:#fff}}
    .btn.sec{{background:rgba(255,255,255,.1);color:#fde68a;border:1px solid rgba(245,200,91,.4)}}
  </style>
  <script>location.replace("../../reader/?book={bk}&ch=1&view=book");</script>
</head>
<body>
  <div class="card">
    <img src="../../assets/covers/en/book_{bk}_en.jpg" alt="{esc(spec['title_en'])}" />
    <h1>{esc(spec['title_en'])}</h1>
    <p>{esc(spec['title_ta'])}<br/>Opening in <strong>3D Book Reader</strong> (Primary Mode)…</p>
    <div>
      <a class="btn pri" href="../../reader/?book={bk}&ch=1&view=book">Open Book Reader →</a>
      <a class="btn sec" href="../../reader/?book={bk}&ch=1&view=web">Web Reader (Secondary)</a>
    </div>
    <div style="margin-top:8px;">
      <a class="btn sec" href="{esc(pdf_c)}" target="_blank" rel="noopener">Color PDF</a>
      <a class="btn sec" href="{esc(pdf_b)}" target="_blank" rel="noopener">B&amp;W Print PDF</a>
    </div>
  </div>
</body></html>"""
    out_p.write_text(html_s, encoding="utf-8")
    print(f"  [page] {out_p.relative_to(REPO)}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--key", required=True)
    ap.add_argument("--build-dir", required=True)
    ap.add_argument("--spec-json", required=True)
    args = ap.parse_args()

    spec = json.loads(Path(args.spec_json).read_text(encoding="utf-8"))
    bdir = Path(args.build_dir)
    chapters = [json.loads((bdir / f"ch{i}.json").read_text(encoding="utf-8")) for i in range(1, 8)]

    book = {
        "key": spec["key"],
        "grade": spec["grade"],
        "book_num": spec["book_num"],
        "volume_no": spec["volume_no"],
        "total_volumes": spec["total_volumes"],
        "slug": spec["slug"],
        "series": spec["series"],
        "seriesId": spec["seriesId"],
        "seriesNum": spec["volume_no"],
        "series_ta": spec["series_ta"],
        "isVedic": True,
        "isItihasaVolume": True,
        "edition": "unabridged_scholarly",
        "edition_badge": f"Vol. {spec['volume_no']} / {spec['total_volumes']}",
        "tier": spec["tier"],
        "tier_ta": spec["tier_ta"],
        "title_ta": spec["title_ta"],
        "title_en": spec["title_en"],
        "title_hi": spec["title_hi"],
        "title_te": spec["title_te"],
        "stage_ta": spec["stage_ta"],
        "sources_line": spec["sources_line"],
        "cover_image": spec["cover_image"],
        "curriculum_profile": spec["curriculum_profile"],
        "chapters": chapters,
    }
    out_book = REPO / "data" / "books" / f"book{spec['key']}.json"
    out_book.write_text(json.dumps(book, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[1/6] Wrote {out_book.name} ({out_book.stat().st_size//1024} KB)")

    # STRICT VALIDATION (0 errors required!)
    vr = subprocess.run([sys.executable, str(REPO / "scripts/validate_vwi_book.py"), str(out_book)], capture_output=True, text=True)
    print("[2/6] Validator:", vr.stdout.strip(), vr.stderr.strip())
    if vr.returncode != 0:
        raise SystemExit(1)

    # Scroll Atlas + AntV Infographics
    atlas = make_scroll_atlas(spec, book)
    (REPO / "data/diagrams" / f"book_{spec['key']}.json").write_text(json.dumps(atlas, ensure_ascii=False, indent=2), encoding="utf-8")
    sa_path = REPO / "data/scroll_atlases.json"
    sa = json.loads(sa_path.read_text(encoding="utf-8"))
    if isinstance(sa, dict) and "atlases" in sa:
        sa["atlases"] = upsert(sa["atlases"], {"book_key": spec["key"], "slug": spec["slug"], "title": atlas["title"], "spec": f"data/diagrams/book_{spec['key']}.json"}, "book_key")
        sa_path.write_text(json.dumps(sa, ensure_ascii=False, indent=2), encoding="utf-8")
    inf = make_infographics(spec, book)
    (REPO / "data/chapter_infographics" / f"book_{spec['key']}.json").write_text(json.dumps(inf, ensure_ascii=False, indent=2), encoding="utf-8")
    print("[3/6] Wrote Scroll Atlas & AntV Chapter Infographics")

    # 4-Language Hardcover Covers
    render_covers(spec)
    print("[4/6] Rendered 4-language hardcover covers")

    # Crown Quarto Color & B&W PDFs -> Google Drive
    pdf_c, pdf_b, n_pages = render_pdfs(spec, book)
    print("[5/6] Rendered & uploaded Color + B&W PDFs")

    # Redirect page -> PRIMARY /reader/?book=<KEY>&ch=1&view=book
    write_book_page(spec, pdf_c, pdf_b)

    # Upsert catalog.json & library_index.json
    cat_p = REPO / "data/catalog.json"
    cat = json.loads(cat_p.read_text(encoding="utf-8"))
    cat_entry = {
        "key": spec["key"], "slug": spec["slug"], "grade": spec["grade"], "book_num": spec["book_num"],
        "tier": spec["tier"], "tier_ta": spec["tier_ta"], "series": spec["series"], "seriesId": spec["seriesId"],
        "series_ta": spec["series_ta"], "edition": "unabridged_scholarly",
        "edition_badge": f"Vol. {spec['volume_no']} / {spec['total_volumes']}",
        "title_en": spec["title_en"], "title_ta": spec["title_ta"],
        "title_hi": spec["title_hi"], "title_te": spec["title_te"],
        "subtitle_en": spec["subtitle_en"], "cover_image": spec["cover_image"],
        "chapters": 7, "lessons": 49, "pages": n_pages,
        "pdf_color_url": pdf_c, "pdf_bw_url": pdf_b,
        "sources_line": spec["sources_line"],
        "isItihasaVolume": True,
        "reader_url": f"/reader/?book={spec['key']}&ch=1&view=book",
    }
    cat["books"] = upsert(cat["books"], cat_entry, "key")
    cat["total_books"] = len(cat["books"])
    cat_p.write_text(json.dumps(cat, ensure_ascii=False, indent=2), encoding="utf-8")

    li_p = REPO / "data/library_index.json"
    if li_p.exists():
        li = json.loads(li_p.read_text(encoding="utf-8"))
        if isinstance(li, dict) and "books" in li:
            li["books"] = upsert(li["books"], cat_entry, "key")
            li_p.write_text(json.dumps(li, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"[6/6] Registered Book {spec['key']} in catalog.json (now {len(cat['books'])} books) & library_index.json")


if __name__ == "__main__":
    main()
