#!/usr/bin/env python3
"""Generate a 7-page Sample PDF showcasing 7 distinct ZERO-BROWN Scroll-Quote designs
for the 1-mantra-per-page NRI Slokas, Mantras & Pathigams books.

Every page uses the exact same Level 1 Ch 1.1 (Vakratunda Mahakaya — Tamil + English)
so the user can compare all 7 designs cleanly before we apply their favorite to all 20 books.
"""
from __future__ import annotations

import base64
import html
import json
import subprocess
import sys
from pathlib import Path

from playwright.sync_api import sync_playwright
from pypdf import PdfReader

sys.path.insert(0, str(Path(__file__).resolve().parent))
from script_utils import translit_script

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
STAGE = Path("/tmp/nri_chanting_pdfs")
SAMPLES_DIR = STAGE / "samples"
NOTO_DIR = Path("/usr/share/fonts/truetype/noto")
RCLONE_DEST = "gdrive:GuruKulaDesam/Vedic_777_Books/NRI_Chanting_5_Levels"


def esc(s) -> str:
    return html.escape(str(s or ""))


def font_face_css() -> str:
    rules = []
    for fam, wt, fn in [
        ("NotoSansTamil", 400, "NotoSansTamil-Regular.ttf"),
        ("NotoSansTamil", 700, "NotoSansTamil-Bold.ttf"),
        ("NotoSansDevanagari", 400, "NotoSansDevanagari-Regular.ttf"),
        ("NotoSansDevanagari", 700, "NotoSansDevanagari-Bold.ttf"),
    ]:
        p = NOTO_DIR / fn
        if p.exists():
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
            rules.append(f"@font-face {{ font-family:'{fam}'; font-weight:{wt}; src:url(data:font/ttf;base64,{b64}) format('truetype'); }}")
    return "\n".join(rules)


THEMES = [
    {
        "id": "1",
        "name": "Design 1 · Royal Indigo Silver Scroll",
        "desc": "Pure white + soft ice tint, deep royal indigo bars & silver scroll finials",
        "page_bg": "#ffffff",
        "left_bg": "#f8fafc",
        "right_bg": "#ffffff",
        "bar_bg": "#1e3a8a",
        "bar_fg": "#ffffff",
        "bar_sub": "#bfdbfe",
        "border": "#1e3a8a",
        "rod": "linear-gradient(90deg,#94a3b8 0%,#1e3a8a 18%,#3b82f6 50%,#1e3a8a 82%,#94a3b8 100%)",
        "finial": "#cbd5e1",
        "scroll_bg": "#eef2ff",
        "scroll_border": "#c7d2fe",
        "quote_col": "#1e3a8a",
        "ink": "#0f172a",
        "muted": "#475569",
        "accent": "#1e40af",
        "m_lbl": "#0f766e",
        "sub_bg": "#ffffff",
    },
    {
        "id": "2",
        "name": "Design 2 · Peacock Teal Lotus Scroll",
        "desc": "Pure white + cool mist tint, peacock teal scroll rollers & serene sanctuary contrast",
        "page_bg": "#ffffff",
        "left_bg": "#f0fdfa",
        "right_bg": "#ffffff",
        "bar_bg": "#0f766e",
        "bar_fg": "#ffffff",
        "bar_sub": "#99f6e4",
        "border": "#0f766e",
        "rod": "linear-gradient(90deg,#5eead4 0%,#0f766e 20%,#14b8a6 50%,#0f766e 80%,#5eead4 100%)",
        "finial": "#99f6e4",
        "scroll_bg": "#ccfbf1",
        "scroll_border": "#5eead4",
        "quote_col": "#0f766e",
        "ink": "#042f2e",
        "muted": "#334155",
        "accent": "#115e59",
        "m_lbl": "#0e7490",
        "sub_bg": "#ffffff",
    },
    {
        "id": "3",
        "name": "Design 3 · Sacred Gold-Trim White Scroll",
        "desc": "Crisp white paper with royal marigold-gold scroll rods (zero brown, ink-friendly print)",
        "page_bg": "#ffffff",
        "left_bg": "#ffffff",
        "right_bg": "#ffffff",
        "bar_bg": "#1e293b",
        "bar_fg": "#fde68a",
        "bar_sub": "#fef3c7",
        "border": "#d97706",
        "rod": "linear-gradient(90deg,#fcd34d 0%,#d97706 20%,#fbbf24 50%,#d97706 80%,#fcd34d 100%)",
        "finial": "#fbbf24",
        "scroll_bg": "#fffbeb",
        "scroll_border": "#fcd34d",
        "quote_col": "#d97706",
        "ink": "#0f172a",
        "muted": "#334155",
        "accent": "#b45309",
        "m_lbl": "#1e3a8a",
        "sub_bg": "#f8fafc",
    },
    {
        "id": "4",
        "name": "Design 4 · Lotus Crimson Marble Scroll",
        "desc": "Alabaster white + subtle rose-pearl with regal temple crimson scroll bars",
        "page_bg": "#ffffff",
        "left_bg": "#fff1f2",
        "right_bg": "#ffffff",
        "bar_bg": "#9f1239",
        "bar_fg": "#ffffff",
        "bar_sub": "#fecdd3",
        "border": "#9f1239",
        "rod": "linear-gradient(90deg,#fda4af 0%,#9f1239 20%,#e11d48 50%,#9f1239 80%,#fda4af 100%)",
        "finial": "#fecdd3",
        "scroll_bg": "#ffe4e6",
        "scroll_border": "#fda4af",
        "quote_col": "#9f1239",
        "ink": "#1f2937",
        "muted": "#4b5563",
        "accent": "#be123c",
        "m_lbl": "#1e3a8a",
        "sub_bg": "#ffffff",
    },
    {
        "id": "5",
        "name": "Design 5 · Emerald Sanctum Minimal Scroll",
        "desc": "Airy modern white + fresh mint scroll container with sharp clean borders",
        "page_bg": "#ffffff",
        "left_bg": "#f8fafc",
        "right_bg": "#ffffff",
        "bar_bg": "#065f46",
        "bar_fg": "#ffffff",
        "bar_sub": "#a7f3d0",
        "border": "#059669",
        "rod": "linear-gradient(90deg,#6ee7b7 0%,#065f46 20%,#10b981 50%,#065f46 80%,#6ee7b7 100%)",
        "finial": "#a7f3d0",
        "scroll_bg": "#ecfdf5",
        "scroll_border": "#6ee7b7",
        "quote_col": "#047857",
        "ink": "#0f172a",
        "muted": "#334155",
        "accent": "#047857",
        "m_lbl": "#0f766e",
        "sub_bg": "#ffffff",
    },
    {
        "id": "6",
        "name": "Design 6 · Midnight Starlight Scroll (Dark Mode)",
        "desc": "Deep cosmic indigo night sanctuary with luminous champagne-gold scroll rods (ideal for tablets)",
        "page_bg": "#0b1120",
        "left_bg": "#0f172a",
        "right_bg": "#111827",
        "bar_bg": "#1e293b",
        "bar_fg": "#fbbf24",
        "bar_sub": "#cbd5e1",
        "border": "#fbbf24",
        "rod": "linear-gradient(90deg,#92400e 0%,#fbbf24 22%,#fef08a 50%,#fbbf24 78%,#92400e 100%)",
        "finial": "#fde68a",
        "scroll_bg": "#1e293b",
        "scroll_border": "#fbbf24",
        "quote_col": "#fbbf24",
        "ink": "#f8fafc",
        "muted": "#cbd5e1",
        "accent": "#fde68a",
        "m_lbl": "#34d399",
        "sub_bg": "#0b1120",
    },
    {
        "id": "7",
        "name": "Design 7 · Royal Amethyst Pearl Scroll",
        "desc": "Pure white + soft lilac-pearl with royal violet scroll rods & refined serif quote marks",
        "page_bg": "#ffffff",
        "left_bg": "#f5f3ff",
        "right_bg": "#ffffff",
        "bar_bg": "#5b21b6",
        "bar_fg": "#ffffff",
        "bar_sub": "#ddd6fe",
        "border": "#6d28d9",
        "rod": "linear-gradient(90deg,#c4b5fd 0%,#5b21b6 20%,#8b5cf6 50%,#5b21b6 80%,#c4b5fd 100%)",
        "finial": "#ddd6fe",
        "scroll_bg": "#ede9fe",
        "scroll_border": "#c4b5fd",
        "quote_col": "#6d28d9",
        "ink": "#1e1b4b",
        "muted": "#475569",
        "accent": "#5b21b6",
        "m_lbl": "#0f766e",
        "sub_bg": "#ffffff",
    },
]


def build_html(fcss: str) -> str:
    book = json.loads((REPO / "data" / "books" / "book821.json").read_text(encoding="utf-8"))
    ls = book["chapters"][0]["lessons"][0]  # 1.1 Vakratunda Mahakaya
    orig = ls["original_script"]
    ta_primary = translit_script(orig, ls.get("original_lang", "sa"), "ta", existing_iast=ls.get("translit", ""))
    img_uri = (REPO / "assets" / "chapters" / ls["image"]).resolve().as_uri()

    pages = []
    for t in THEMES:
        pages.append(f"""
        <section class="page" style="background:{t['page_bg']};">
          <div class="spread" style="border:2px solid {t['border']}; background:{t['right_bg']};">
            <div class="bar" style="background:{t['bar_bg']}; color:{t['bar_fg']};">
              <span>{esc(t['name'])}</span>
              <span style="color:{t['bar_sub']};">SAMPLE · LEVEL 1 · 1.1</span>
            </div>
            <div class="body">
              <div class="left" style="background:{t['left_bg']}; border-right:2px solid {t['border']};">
                <div class="lbl" style="color:{t['accent']};">தமிழ் வாசிப்பு (Tamil Script — Chant First)</div>
                <div class="lt" style="color:{t['ink']};">{esc(ls['title_en'])}</div>

                <div class="scroll-wrap">
                  <div class="scroll-rod" style="background:{t['rod']};">
                    <span class="finial l" style="background:{t['finial']}; border-color:{t['border']};"></span>
                    <span class="finial r" style="background:{t['finial']}; border-color:{t['border']};"></span>
                  </div>
                  <div class="scroll-body" style="background:{t['scroll_bg']}; border-color:{t['scroll_border']}; color:{t['ink']};">
                    <span class="qmark open" style="color:{t['quote_col']};">“</span>
                    <div class="mantra-txt">{esc(ta_primary).replace(chr(10),'<br/>')}</div>
                    <span class="qmark close" style="color:{t['quote_col']};">”</span>
                  </div>
                  <div class="scroll-rod" style="background:{t['rod']};">
                    <span class="finial l" style="background:{t['finial']}; border-color:{t['border']};"></span>
                    <span class="finial r" style="background:{t['finial']}; border-color:{t['border']};"></span>
                  </div>
                </div>

                <div class="orig-sub" style="background:{t['sub_bg']}; border-left:4px solid {t['accent']}; color:{t['ink']}; border-color:{t['scroll_border']}; border-left-color:{t['accent']};">
                  <div class="sub-tag" style="color:{t['accent']};">Sanskrit Devanagari Original</div>
                  {esc(orig).replace(chr(10),'<br/>')}
                </div>
                <div class="tr" style="color:{t['muted']}; border-top-color:{t['scroll_border']};">{esc(ls['translit']).replace(chr(10),'<br/>')}</div>
                <div class="src" style="color:{t['muted']};">— {esc(ls['source'])}</div>
              </div>

              <div class="right" style="background:{t['right_bg']};">
                <div class="art" style="border-color:{t['scroll_border']};"><img src="{img_uri}" alt="Sample illustration" /></div>
                <div class="copy">
                  <div class="lbl" style="color:{t['accent']};">Complete Meaning (Tamil + English)</div>
                  <div class="m-lbl" style="color:{t['m_lbl']};">தமிழ் முழுப்பொருள் (Tamil Meaning)</div>
                  <div class="m-primary" style="color:{t['ink']};">{esc(ls['meaning_ta'])}</div>
                  <div class="m-lbl" style="color:{t['m_lbl']}; margin-top:11px;">English Meaning</div>
                  <div class="m-en" style="color:{t['ink']}; opacity:0.92;">{esc(ls['meaning_en'])}</div>
                </div>
                <div class="pad-wrap" style="border-top-color:{t['scroll_border']};">
                  <div class="m-lbl" style="color:{t['m_lbl']};">Word-by-Word (Padavurai)</div>
                  <div class="pad" style="color:{t['muted']};">{esc(ls['padavurai'])}</div>
                  <div class="design-note" style="color:{t['accent']};">★ {esc(t['desc'])}</div>
                </div>
              </div>
            </div>
          </div>
        </section>
        """)

    return f"""<!DOCTYPE html>
<html lang="ta">
<head>
<meta charset="utf-8" />
<style>
  {fcss}
  @page {{ size: 11in 8.5in; margin: 0.36in; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; font-family:'NotoSansTamil','NotoSansDevanagari','Liberation Sans',sans-serif; }}
  .page {{ page-break-after: always; }}
  .page:last-child {{ page-break-after: auto; }}
  .spread {{ display:flex; flex-direction:column; border-radius:14px; overflow:hidden; height:7.72in; }}
  .bar {{ padding:9px 20px; display:flex; justify-content:space-between; align-items:center; font-size:11px; font-weight:700; letter-spacing:0.8px; text-transform:uppercase; flex-shrink:0; }}
  .body {{ display:flex; flex:1; min-height:0; }}
  .left {{ width:48%; padding:20px 24px; display:flex; flex-direction:column; justify-content:center; }}
  .right {{ width:52%; padding:20px 24px; display:flex; flex-direction:column; justify-content:space-between; }}
  .lbl {{ font-size:9.8px; font-weight:700; text-transform:uppercase; letter-spacing:0.75px; margin-bottom:4px; }}
  .lt {{ font-size:16px; font-weight:700; margin-bottom:14px; line-height:1.3; }}

  /* Scroll-Quote Frame */
  .scroll-wrap {{ margin: 4px 0 14px; }}
  .scroll-rod {{ position:relative; height:11px; border-radius:999px; margin:0 -4px; box-shadow:0 2px 5px rgba(0,0,0,.18); z-index:2; }}
  .finial {{ position:absolute; top:-3px; width:17px; height:17px; border-radius:50%; border:2px solid; box-shadow:0 1px 4px rgba(0,0,0,.22); }}
  .finial.l {{ left:-7px; }}
  .finial.r {{ right:-7px; }}
  .scroll-body {{ position:relative; border-left:2px solid; border-right:2px solid; padding:20px 24px; margin:0 6px; box-shadow:inset 0 6px 12px -8px rgba(0,0,0,.18), inset 0 -6px 12px -8px rgba(0,0,0,.18); }}
  .mantra-txt {{ font-size:20.5px; line-height:1.68; font-weight:700; text-align:center; padding:4px 8px; }}
  .qmark {{ position:absolute; font-family:Georgia,serif; font-size:44px; line-height:1; opacity:0.55; }}
  .qmark.open {{ top:2px; left:8px; }}
  .qmark.close {{ bottom:-8px; right:10px; }}

  .orig-sub {{ font-size:13px; line-height:1.52; padding:8px 12px; border:1px solid; border-radius:0 6px 6px 0; }}
  .sub-tag {{ font-size:9px; font-weight:700; text-transform:uppercase; letter-spacing:0.5px; margin-bottom:2px; }}
  .tr {{ margin-top:10px; font-size:12px; line-height:1.48; font-style:italic; border-top:1px dashed; padding-top:8px; }}
  .src {{ margin-top:7px; font-size:10.5px; font-weight:600; }}

  .art {{ width:100%; height:2.35in; border-radius:10px; overflow:hidden; border:1.5px solid; box-shadow:0 4px 14px rgba(0,0,0,.14); margin-bottom:13px; flex-shrink:0; }}
  .art img {{ width:100%; height:100%; object-fit:cover; display:block; }}
  .copy {{ flex:1; }}
  .m-lbl {{ font-size:9.5px; font-weight:700; text-transform:uppercase; letter-spacing:0.5px; margin-bottom:3px; }}
  .m-primary {{ font-size:13.8px; line-height:1.55; font-weight:600; }}
  .m-en {{ font-size:12.6px; line-height:1.5; }}
  .pad-wrap {{ border-top:1.5px dashed; padding-top:8px; }}
  .pad {{ font-size:11px; line-height:1.44; }}
  .design-note {{ margin-top:6px; font-size:9.5px; font-weight:700; letter-spacing:0.2px; }}
</style>
</head>
<body>{''.join(pages)}</body>
</html>
"""


def main():
    STAGE.mkdir(parents=True, exist_ok=True)
    SAMPLES_DIR.mkdir(parents=True, exist_ok=True)
    out_pdf = STAGE / "NRI_Chanting_7_Scroll_Design_Samples.pdf"
    tmp_html = STAGE / "samples_7.html"
    tmp_html.write_text(build_html(font_face_css()), encoding="utf-8")

    exe = Path("/home/shishyan/.local/bin/google-chrome")
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(exe)) if exe.exists() else p.chromium.launch()
        page = browser.new_page()
        page.goto(tmp_html.resolve().as_uri(), wait_until="load")
        page.pdf(path=str(out_pdf), print_background=True, prefer_css_page_size=True)
        browser.close()
    tmp_html.unlink(missing_ok=True)

    pages = len(PdfReader(str(out_pdf)).pages)
    print(f"[PDF] {out_pdf.name}: {pages} pages, {out_pdf.stat().st_size // 1024} KB")

    subprocess.run(["pdftoppm", "-png", "-r", "110", str(out_pdf), str(SAMPLES_DIR / "design")], check=True)
    subprocess.run(["rclone", "copy", str(out_pdf), f"{RCLONE_DEST}/", "--drive-use-trash=false"], check=True)
    lr = subprocess.run(["rclone", "link", f"{RCLONE_DEST}/{out_pdf.name}"], capture_output=True, text=True)
    print(f"[DRIVE] {out_pdf.name} -> {lr.stdout.strip()}")


if __name__ == "__main__":
    main()
