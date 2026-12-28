#!/usr/bin/env python3
"""
Render Crown Quarto (7.5in x 9.25in) Deluxe Color POD & Crisp B&W Home-Print PDFs
for any wave/keys of the 108-Book Sacred Lives & Complete Essence Encyclopedia,
inject each book's Illuminated Scroll Atlas PDF page cleanly right after the Front Matter,
upload both Color & B&W PDFs to Google Drive via rclone copy, and stamp clickable
Drive links into data/catalog.json.
"""
from __future__ import annotations

import argparse
import base64
import html
import io
import json
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageOps
from playwright.sync_api import sync_playwright
from pypdf import PdfReader, PdfWriter

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MANIFEST_PATH = REPO / "data" / "sacred_lives_108_manifest.json"
OUT_ROOT = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/Vedic_777_Books/Sacred_Lives_108_Series")
RCLONE_DEST = "gdrive:GuruKulaDesam/Vedic_777_Books/Sacred_Lives_108_Series"

SERIF_DIR = Path("/usr/share/fonts/truetype/noto")
SANS_DIR = Path("/home/shishyan/GitHub/GuruKulaDesam/data/fonts")


def esc(s) -> str:
    return html.escape(str(s or ""))


def font_face_css() -> str:
    rules = []
    candidates = [
        ("NotoSerifTamil", 400, SERIF_DIR / "NotoSerifTamil-Regular.ttf"),
        ("NotoSerifTamil", 700, SERIF_DIR / "NotoSerifTamil-Bold.ttf"),
        ("NotoSansTamil", 400, SANS_DIR / "NotoSansTamil-Regular.ttf"),
        ("NotoSansTamil", 700, SANS_DIR / "NotoSansTamil-Bold.ttf"),
    ]
    for fam, wt, p in candidates:
        if p.exists():
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
            rules.append(
                f"@font-face {{ font-family:'{fam}'; font-weight:{wt}; src:url(data:font/ttf;base64,{b64}) format('truetype'); }}"
            )
    return "\n".join(rules)


def build_html(book: dict, book_spec: dict, mode: str) -> str:
    is_bw = mode == "bw"
    bg = "#ffffff" if is_bw else "#fffdf7"
    accent = "#111111" if is_bw else "#7c1d26"
    gold = "#444444" if is_bw else "#b45309"
    soft = "#f5f5f5" if is_bw else "#fdf6e7"
    cov_path = REPO / "assets" / "covers" / "ta" / f"book_{book['key']}_ta.jpg"
    if not cov_path.exists():
        cov_path = REPO / "assets" / "chapters" / book.get("cover_image", "sage_sacred_scripture.jpg")
    cov_uri = cov_path.resolve().as_uri() if cov_path.exists() else ""

    toc_rows = []
    ch_blocks = []
    for ch in book["chapters"]:
        toc_rows.append(
            f"<li><b>இயல் {esc(ch['num'])}:</b> {esc(ch['title_ta'])} <span class='en-sub'>({esc(ch['title_en'])})</span></li>"
        )
        les_html = []
        for ls in ch["lessons"]:
            img_p = REPO / "assets" / "chapters" / ls.get("image", "")
            img_tag = f"<img class='les-img' src='{img_p.resolve().as_uri()}'/>" if img_p.exists() else ""
            exps = "".join(f"<p>{esc(p)}</p>" for p in ls.get("exposition_paragraphs", []))
            stories = "".join(f"<p>{esc(p)}</p>" for p in ls.get("story_paragraphs", []))
            q_items = "".join(
                f"<li><b>{k.upper()}:</b> {esc(ls['questions'].get(k,''))}<br/><i>விடை:</i> {esc(ls['question_answers'].get(k,''))}</li>"
                for k in ["what", "how", "who", "when", "where", "why", "while"]
            )
            sts = ls.get("sacred_text_study", {})
            wbw = "".join(f"<li>{esc(w)}</li>" for w in sts.get("word_by_word", []))
            d3 = ls.get("duty_3ds", {})
            les_html.append(f"""
            <article class="lesson">
              <h3>{esc(ls['code'])} · {esc(ls['title_ta'])}</h3>
              <div class="en-title">{esc(ls['title_en'])}</div>
              <div class="verse-box">
                <div class="verse-ta">{esc(ls['verse_ta']).replace(chr(10),'<br/>')}</div>
                <div class="translit">{esc(ls['translit'])}</div>
                <div class="src">— {esc(ls['source'])}</div>
              </div>
              <p class="padavurai"><b>பதவுரை:</b> {esc(ls['padavurai'])}</p>
              <p class="meaning"><b>பொருள்:</b> {esc(ls['meaning'])}</p>
              {img_tag}
              <div class="expo">{exps}</div>
              <div class="takeaway"><b>மையக் கருத்து:</b> {esc(ls['key_takeaway'])}</div>
              <div class="story-box">
                <h4>அருள் வரலாறு: {esc(ls['story_title'])}</h4>
                {stories}
                <p class="moral"><b>நீதி:</b> {esc(ls['story_moral'])}</p>
              </div>
              <div class="sts-box">
                <h4>மூல நூல் ஆய்வு ({esc(sts.get('text_type_ta',''))})</h4>
                <p><b>மரபு:</b> {esc(sts.get('tradition_ta',''))}</p>
                <p>{esc(sts.get('stanzas_en',''))}</p>
                <ul>{wbw}</ul>
              </div>
              <div class="d3-box">
                <b>கடமை:</b> {esc(d3.get('kadamai',''))} &nbsp;|&nbsp;
                <b>கட்டுப்பாடு:</b> {esc(d3.get('kattuppadu',''))} &nbsp;|&nbsp;
                <b>கண்ணியம்:</b> {esc(d3.get('kanniyam',''))}
              </div>
              <div class="qa-box"><h4>ஏழு வினா–விடை (7W)</h4><ul>{q_items}</ul></div>
              <p class="activity"><b>செயல்பாடு:</b> {esc(ls['activity'])}</p>
            </article>
            """)
        ch_blocks.append(f"""
        <section class="chapter">
          <div class="ch-head">
            <div class="ch-kicker">இயல் {esc(ch['num'])} · CHAPTER {esc(ch['num'])}</div>
            <h2>{esc(ch['title_ta'])}</h2>
            <div class="ch-en">{esc(ch['title_en'])}</div>
            <p class="ch-intro">{esc(ch['intro'])}</p>
          </div>
          {''.join(les_html)}
        </section>
        """)

    return f"""<!DOCTYPE html><html lang="ta"><head><meta charset="utf-8"/>
    <style>
      {font_face_css()}
      @page {{ size: 7.5in 9.25in; margin: 0.6in 0.55in; }}
      body {{ font-family:'NotoSerifTamil','NotoSansTamil',serif; background:{bg}; color:#111; font-size:9.6pt; line-height:1.58; margin:0; }}
      {'img { filter:grayscale(100%) contrast(1.1); }' if is_bw else ''}
      .cover-page {{ page-break-after:always; text-align:center; padding-top:0.2in; }}
      .cover-page img {{ max-width:4.4in; max-height:6.4in; border:3px solid {gold}; border-radius:6px; }}
      .cover-page h1 {{ color:{accent}; font-size:17pt; margin:12pt 0 4pt; }}
      .cover-page .sub {{ font-size:10.5pt; color:#333; margin-bottom:6pt; }}
      .toc-page {{ page-break-after:always; }}
      .toc-page h2 {{ color:{accent}; border-bottom:2px solid {gold}; padding-bottom:4pt; }}
      .toc-page ol {{ padding-left:18pt; line-height:1.8; }}
      .chapter {{ page-break-before:always; }}
      .ch-head {{ background:{soft}; border-left:4px solid {accent}; padding:10pt 12pt; margin-bottom:10pt; }}
      .ch-kicker {{ font-family:'NotoSansTamil',sans-serif; font-size:8.5pt; color:{gold}; font-weight:700; letter-spacing:0.06em; }}
      .ch-head h2 {{ margin:3pt 0; color:{accent}; font-size:13.5pt; }}
      .ch-en {{ font-size:9.5pt; color:#444; margin-bottom:5pt; }}
      .lesson {{ margin-bottom:14pt; padding-bottom:10pt; border-bottom:1px dashed #ccc; }}
      .lesson h3 {{ color:{accent}; font-size:11.2pt; margin:6pt 0 2pt; }}
      .en-title {{ font-size:8.8pt; color:#555; margin-bottom:6pt; }}
      .verse-box {{ background:{soft}; border:1px solid {gold}; padding:7pt 10pt; border-radius:4px; margin:6pt 0; }}
      .verse-ta {{ font-weight:700; color:{accent}; }}
      .translit {{ font-style:italic; font-size:8.6pt; color:#333; margin-top:3pt; }}
      .src {{ font-size:8pt; color:#555; text-align:right; }}
      .les-img {{ float:right; width:2.1in; border-radius:5px; margin:2pt 0 6pt 10pt; border:1px solid {gold}; }}
      .takeaway {{ background:{soft}; border-left:3px solid {gold}; padding:5pt 8pt; margin:6pt 0; clear:both; }}
      .story-box, .sts-box, .qa-box {{ background:#fafafa; border:1px solid #ddd; padding:6pt 9pt; border-radius:4px; margin:6pt 0; }}
      .story-box h4, .sts-box h4, .qa-box h4 {{ margin:0 0 4pt; color:{accent}; font-size:9.6pt; }}
      .d3-box {{ font-size:8.8pt; padding:5pt 8pt; border:1px solid {accent}; border-radius:4px; margin:6pt 0; }}
      .qa-box ul, .sts-box ul {{ margin:3pt 0; padding-left:15pt; font-size:8.7pt; }}
      .activity {{ font-size:8.8pt; }}
      .en-sub {{ color:#555; font-size:8.8pt; }}
    </style></head><body>
      <div class="cover-page">
        {f"<img src='{cov_uri}'/>" if cov_uri else ""}
        <h1>{esc(book['title_ta'])}</h1>
        <div class="sub">{esc(book['title_en'])}</div>
        <div class="sub"><b>குரு குல தேசம் · வேத ஞானப் பல்கலைக்கழகம் (gurukuladesam.org)</b></div>
        <div class="sub" style="font-size:8.5pt;">{esc(book['sources_line'])}</div>
      </div>
      <div class="toc-page">
        <h2>பொருளடக்கம் · Table of Contents (7 இயல்கள் · 49 பாடங்கள்)</h2>
        <p>{esc(book_spec['subtitle_ta'])}</p>
        <p style="font-size:8.8pt;color:#444;">{esc(book_spec['subtitle_en'])}</p>
        <ol>{''.join(toc_rows)}</ol>
        <p style="margin-top:16pt;font-size:8.5pt;color:#555;">Published by Guru Kula Desam · Vedic Wisdom Institute (https://gurukuladesam.org) · Free Dharmic Education Edition.</p>
      </div>
      {''.join(ch_blocks)}
    </body></html>"""


def inject_atlas(pdf_path: Path, atlas_pdf: Path, atlas_jpg: Path, is_bw: bool) -> int:
    reader = PdfReader(str(pdf_path))
    writer = PdfWriter()
    atlas_reader = None
    if is_bw and atlas_jpg.exists():
        im = ImageOps.autocontrast(Image.open(atlas_jpg).convert("L"), cutoff=0.5)
        buf = io.BytesIO()
        im.save(buf, format="PDF", resolution=180.0)
        buf.seek(0)
        atlas_reader = PdfReader(buf)
    elif atlas_pdf.exists():
        atlas_reader = PdfReader(str(atlas_pdf))

    insert_at = min(2, len(reader.pages))
    for i, page in enumerate(reader.pages):
        if i == insert_at and atlas_reader:
            for ap in atlas_reader.pages:
                writer.add_page(ap)
        writer.add_page(page)
    tmp = pdf_path.with_suffix(".tmp.pdf")
    with open(tmp, "wb") as f:
        writer.write(f)
    tmp.replace(pdf_path)
    return len(writer.pages)


def rclone_upload_and_link(local_pdf: Path, sub: str) -> str:
    remote_dir = f"{RCLONE_DEST}/{sub}"
    subprocess.run(["rclone", "copy", str(local_pdf), remote_dir], check=True)
    res = subprocess.run(["rclone", "link", f"{remote_dir}/{local_pdf.name}"], capture_output=True, text=True)
    return res.stdout.strip() if res.returncode == 0 else ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", default="")
    ap.add_argument("--wave", type=int, default=0)
    ap.add_argument("--skip-upload", action="store_true")
    args = ap.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    by_key = {b["key"]: b for b in manifest["books"]}
    if args.keys:
        keys = [k.strip() for k in args.keys.split(",") if k.strip()]
    elif args.wave:
        keys = manifest["waves"][str(args.wave)]["keys"]
    else:
        sys.exit("Pass --keys or --wave")

    color_dir = OUT_ROOT / "Color_POD_Editions"
    bw_dir = OUT_ROOT / "BW_Print_Editions"
    color_dir.mkdir(parents=True, exist_ok=True)
    bw_dir.mkdir(parents=True, exist_ok=True)

    cat_path = REPO / "data" / "catalog.json"
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    cat_by_k = {str(b.get("key")): b for b in cat["books"]}

    with sync_playwright() as p:
        chrome_bins = ["/usr/bin/google-chrome", "/usr/bin/google-chrome-stable", "/usr/bin/chromium", "/usr/bin/chromium-browser"]
        exe = next((b for b in chrome_bins if Path(b).exists()), None)
        browser = p.chromium.launch(executable_path=exe) if exe else p.chromium.launch()
        page = browser.new_page()
        for k in keys:
            sp = by_key[k]
            book_path = REPO / "data" / "books" / f"book{k}.json"
            if not book_path.exists():
                print(f"[SKIP] Missing {book_path}")
                continue
            book = json.loads(book_path.read_text(encoding="utf-8"))
            slug = sp["slug"]
            atlas_pdf = REPO / "assets" / "diagrams" / "scroll_atlas" / f"book_{k}_{slug}.pdf"
            atlas_jpg = REPO / "assets" / "diagrams" / "scroll_atlas" / f"book_{k}_{slug}.jpg"

            c_pdf = color_dir / f"Book{k}_{slug}_Color.pdf"
            b_pdf = bw_dir / f"Book{k}_{slug}_BW.pdf"

            for mode, out_pdf, is_bw in [("color", c_pdf, False), ("bw", b_pdf, True)]:
                if out_pdf.exists() and out_pdf.stat().st_size > 200_000:
                    pages = len(PdfReader(str(out_pdf)).pages)
                    print(f"  [PDF {mode.upper()} CACHED] {out_pdf.name}: {pages} pages ({out_pdf.stat().st_size//1024} KB)", flush=True)
                else:
                    html_str = build_html(book, sp, mode)
                    tmp_html = Path(f"/tmp/sacred_pdf_{k}_{mode}.html")
                    tmp_html.write_text(html_str, encoding="utf-8")
                    page.goto(tmp_html.resolve().as_uri(), wait_until="load")
                    page.pdf(path=str(out_pdf), width="7.5in", height="9.25in", print_background=True, prefer_css_page_size=True)
                    pages = inject_atlas(out_pdf, atlas_pdf, atlas_jpg, is_bw)
                    print(f"  [PDF {mode.upper()}] {out_pdf.name}: {pages} pages ({out_pdf.stat().st_size//1024} KB)", flush=True)
                if mode == "color" and k in cat_by_k:
                    cat_by_k[k]["pages_color"] = pages
                    cat_by_k[k]["pdf_color"] = c_pdf.name
                    cat_by_k[k]["pdf_bw"] = b_pdf.name

            if not args.skip_upload:
                c_url = cat_by_k.get(k, {}).get("color_pdf_url", "") or rclone_upload_and_link(c_pdf, "Color_POD_Editions")
                b_url = cat_by_k.get(k, {}).get("bw_pdf_url", "") or rclone_upload_and_link(b_pdf, "BW_Print_Editions")
                if k in cat_by_k:
                    if c_url:
                        cat_by_k[k]["color_pdf_url"] = c_url
                    if b_url:
                        cat_by_k[k]["bw_pdf_url"] = b_url
                print(f"  [DRIVE] Book {k}: Color={c_url} | BW={b_url}", flush=True)
        browser.close()

    cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=2), encoding="utf-8")
    print("[OK] PDFs generated, uploaded to Google Drive, and wired into data/catalog.json")


if __name__ == "__main__":
    main()
