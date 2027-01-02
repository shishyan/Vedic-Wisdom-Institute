#!/usr/bin/env python3
"""Generate Museum-Grade Professional Book-Layered, 1-Mantra-Per-Page Side-by-Side
4-Language Print PDFs (TA | EN | HI | TE) for the 5-Level NRI Slokas, Mantras & Pathigams Series.

Professional Book Layering (NO plain rectangular CSS box borders — pure vector edge designs!):
  1. Pure white zero-brown paper with delicate double hairline golden edge-frame lines
  2. Ornate Chola-lotus corner filigree medallions in all 4 corners
  3. Hanging notched silk Bookmark Ribbon (top-right edge) showing Level & Lesson Code
  4. Official Guru Kula Desam Golden Emblem watermark centered softly + crisp crest seal
  5. Navaratna (9-gem) Sacred Leaf Divider in the center spine between Left & Right columns
  6. Metallic Scroll-Quote frame with finials & oversized typographic quotes for EVERY mantra
  7. One consistent sacred color per Deity / Navagraha / Theme (STARTING WITH SACRED GOLD!)
  8. Strictly ONE mantra per 11" x 8.5" landscape page for large, calm chanting focus
  9. Primary language script FIRST on the left, original Sanskrit/Tamil tucked below,
     large sacred illustration + local language meaning FIRST + English meaning + padavurai on right.
"""
from __future__ import annotations

import argparse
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
from local_foundation_gems import LOCAL_FOUNDATION_GEMS

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MANIFEST_PATH = REPO / "data" / "nri_chanting_5_manifest.json"
STAGE = Path("/tmp/nri_chanting_pdfs")
RCLONE_DEST = "gdrive:GuruKulaDesam/Vedic_777_Books/NRI_Chanting_5_Levels"
NOTO_DIR = Path("/usr/share/fonts/truetype/noto")
EMBLEM_PATH = REPO / "assets" / "img" / "logo-golden-2027-transparent-512.png"

PALETTES = {
    "gold": {
        "name": "Sacred Gold",
        "accent": "#b45309", "ribbon": "#b45309", "ribbon_fg": "#fef3c7",
        "rod": "linear-gradient(90deg,#fcd34d 0%,#d97706 20%,#fbbf24 50%,#d97706 80%,#fcd34d 100%)",
        "finial": "#fbbf24", "scroll_bg": "#fffdf2", "scroll_tint": "#f59e0b",
        "quote_col": "#d97706", "m_lbl": "#1e3a8a", "edge": "#d4a017",
    },
    "indigo": {
        "name": "Royal Indigo",
        "accent": "#1e3a8a", "ribbon": "#1e3a8a", "ribbon_fg": "#dbeafe",
        "rod": "linear-gradient(90deg,#94a3b8 0%,#1e3a8a 18%,#3b82f6 50%,#1e3a8a 82%,#94a3b8 100%)",
        "finial": "#e2e8f0", "scroll_bg": "#f5f8ff", "scroll_tint": "#1e3a8a",
        "quote_col": "#1e3a8a", "m_lbl": "#0f766e", "edge": "#c9a227",
    },
    "teal": {
        "name": "Peacock Teal",
        "accent": "#0f766e", "ribbon": "#0f766e", "ribbon_fg": "#ccfbf1",
        "rod": "linear-gradient(90deg,#5eead4 0%,#0f766e 20%,#14b8a6 50%,#0f766e 80%,#5eead4 100%)",
        "finial": "#99f6e4", "scroll_bg": "#f0fdfa", "scroll_tint": "#0f766e",
        "quote_col": "#0f766e", "m_lbl": "#0e7490", "edge": "#c9a227",
    },
    "crimson": {
        "name": "Lotus Crimson",
        "accent": "#9f1239", "ribbon": "#9f1239", "ribbon_fg": "#ffe4e6",
        "rod": "linear-gradient(90deg,#fda4af 0%,#9f1239 20%,#e11d48 50%,#9f1239 80%,#fda4af 100%)",
        "finial": "#fecdd3", "scroll_bg": "#fff5f6", "scroll_tint": "#9f1239",
        "quote_col": "#9f1239", "m_lbl": "#1e3a8a", "edge": "#c9a227",
    },
    "emerald": {
        "name": "Sacred Emerald",
        "accent": "#047857", "ribbon": "#065f46", "ribbon_fg": "#d1fae5",
        "rod": "linear-gradient(90deg,#6ee7b7 0%,#065f46 20%,#10b981 50%,#065f46 80%,#6ee7b7 100%)",
        "finial": "#a7f3d0", "scroll_bg": "#f0fdf7", "scroll_tint": "#059669",
        "quote_col": "#047857", "m_lbl": "#0f766e", "edge": "#c9a227",
    },
    "amethyst": {
        "name": "Royal Amethyst",
        "accent": "#5b21b6", "ribbon": "#5b21b6", "ribbon_fg": "#ede9fe",
        "rod": "linear-gradient(90deg,#c4b5fd 0%,#5b21b6 20%,#8b5cf6 50%,#5b21b6 80%,#c4b5fd 100%)",
        "finial": "#ddd6fe", "scroll_bg": "#f7f5ff", "scroll_tint": "#6d28d9",
        "quote_col": "#6d28d9", "m_lbl": "#0f766e", "edge": "#c9a227",
    },
    "slate": {
        "name": "Pearl Slate-Blue",
        "accent": "#334155", "ribbon": "#334155", "ribbon_fg": "#e2e8f0",
        "rod": "linear-gradient(90deg,#cbd5e1 0%,#334155 20%,#64748b 50%,#334155 80%,#cbd5e1 100%)",
        "finial": "#e2e8f0", "scroll_bg": "#f8fafc", "scroll_tint": "#475569",
        "quote_col": "#334155", "m_lbl": "#0f766e", "edge": "#c9a227",
    },
}


def pick_deity_theme(title: str, source: str = "", force_gold: bool = False) -> dict:
    if force_gold:
        return PALETTES["gold"]
    t = f"{title} {source}".lower()
    if any(w in t for w in ("ganesh", "vinayag", "vakratunda", "aindhu", "vaakkundaam", "gajanan", "shuklambar", "surya", "aditya", "japa kusuma", "lakshmi", "kanakadhara", "mahalakshmi", "brihaspati", "guru brahma", "devanam cha", "annapurn", "deepa", "shubham")):
        return PALETTES["gold"]
    if any(w in t for w in ("murug", "subrahman", "kanda", "thiruppugazh", "devi", "durga", "abirami", "lalita", "soundarya", "mahisha", "aigiri", "mangala", "kuja", "dharani garbha", "amba", "sarva mangala", "ya devi")):
        return PALETTES["crimson"]
    if any(w in t for w in ("shiva", "siva", "rudr", "linga", "bilva", "bhairav", "nataraj", "panchakshara", "thevaram", "thodudaiya", "pithaa", "sambandar", "appar", "sundarar", "kolaru", "shani", "nilanjana", "mrityunjaya", "tryambakam", "dakshinamurthy", "nirvana shatakam")):
        return PALETTES["indigo"]
    if any(w in t for w in ("vishnu", "narayan", "rama", "krishna", "govind", "madhur", "gita", "thiruppavai", "pallandu", "suprabhatam", "thiruvaymozhi", "divya prabandham", "purusha", "budha", "priyangu", "shantakaram", "rameti", "hare rama")):
        return PALETTES["emerald"]
    if any(w in t for w in ("saraswati", "chandra", "dadhi shankha", "shukra", "hima kunda", "kundendu", "medha", "karka kasadara", "thirukkural")):
        return PALETTES["slate"]
    if any(w in t for w in ("hanuman", "ayyapp", "sastha", "rahu", "ketu", "ardha kayam", "palasha", "thiruvasagam", "sivapuranam", "thirumandhiram", "upanishad", "mahavakya", "ishavasya", "katha", "mundaka", "taittiriya")):
        return PALETTES["amethyst"]
    return PALETTES["teal"]


def esc(s) -> str:
    return html.escape(str(s or ""))


def font_face_css() -> str:
    rules = []
    for fam, wt, fn in [
        ("NotoSansTamil", 400, "NotoSansTamil-Regular.ttf"),
        ("NotoSansTamil", 700, "NotoSansTamil-Bold.ttf"),
        ("NotoSansDevanagari", 400, "NotoSansDevanagari-Regular.ttf"),
        ("NotoSansDevanagari", 700, "NotoSansDevanagari-Bold.ttf"),
        ("NotoSansTelugu", 400, "NotoSansTelugu-Regular.ttf"),
        ("NotoSansTelugu", 700, "NotoSansTelugu-Bold.ttf"),
    ]:
        p = NOTO_DIR / fn
        if p.exists():
            b64 = base64.b64encode(p.read_bytes()).decode("ascii")
            rules.append(f"@font-face {{ font-family:'{fam}'; font-weight:{wt}; src:url(data:font/ttf;base64,{b64}) format('truetype'); }}")
    return "\n".join(rules)


def emblem_data_uri() -> str:
    if EMBLEM_PATH.exists():
        return "data:image/png;base64," + base64.b64encode(EMBLEM_PATH.read_bytes()).decode("ascii")
    return ""


def corner_filigree_svg(color: str) -> str:
    """Delicate Chola-lotus golden corner edge ornament (replaces plain borders)."""
    return f"""<svg viewBox="0 0 80 80" width="52" height="52" xmlns="http://www.w3.org/2000/svg">
      <path d="M4,4 L76,4 M4,4 L4,76" stroke="{color}" stroke-width="2" fill="none"/>
      <path d="M11,11 L66,11 M11,11 L11,66" stroke="{color}" stroke-width="0.9" fill="none" opacity="0.75"/>
      <path d="M11,11 Q26,14 34,26 Q18,22 11,11 Z" fill="{color}" opacity="0.35"/>
      <path d="M11,11 Q14,26 26,34 Q22,18 11,11 Z" fill="{color}" opacity="0.35"/>
      <circle cx="11" cy="11" r="4" fill="{color}"/>
      <circle cx="26" cy="11" r="1.8" fill="{color}" opacity="0.8"/>
      <circle cx="11" cy="26" r="1.8" fill="{color}" opacity="0.8"/>
      <circle cx="38" cy="11" r="1.3" fill="{color}" opacity="0.65"/>
      <circle cx="11" cy="38" r="1.3" fill="{color}" opacity="0.65"/>
    </svg>"""


def navaratna_leaf_divider_svg(gold: str, accent: str) -> str:
    """Full-height vertical Navaratna (9-gem) sacred leaf divider along the center 2-page fold."""
    gems = [
        ("#e11d48", 90),   # Ruby (Surya)
        ("#e2e8f0", 145),  # Pearl (Chandra)
        ("#dc2626", 200),  # Coral (Mangala)
        ("#10b981", 255),  # Emerald (Budha)
        ("#f59e0b", 310),  # Yellow Sapphire (Guru)
        ("#38bdf8", 365),  # Diamond (Shukra)
        ("#1d4ed8", 420),  # Blue Sapphire (Shani)
        ("#92400e", 475),  # Hessonite (Rahu)
        ("#64748b", 530),  # Cat's Eye (Ketu)
    ]
    gem_svg = "".join(
        f"""<path d="M20,{y-18} Q7,{y-3} 20,{y+18} Q33,{y-3} 20,{y-18} Z" fill="{gold}" opacity="0.24" stroke="{gold}" stroke-width="0.9"/>
            <path d="M20,{y-11} Q12,{y-1} 20,{y+11} Q28,{y-1} 20,{y-11} Z" fill="{accent}" opacity="0.18"/>
            <circle cx="20" cy="{y}" r="4.0" fill="{col}" stroke="{gold}" stroke-width="1.1"/>"""
        for col, y in gems
    )
    return f"""<svg viewBox="0 0 40 620" width="32" height="590" xmlns="http://www.w3.org/2000/svg">
      <line x1="20" y1="4" x2="20" y2="616" stroke="{gold}" stroke-width="1.2" opacity="0.78"/>
      <line x1="15" y1="18" x2="15" y2="602" stroke="{gold}" stroke-width="0.45" opacity="0.4"/>
      <line x1="25" y1="18" x2="25" y2="602" stroke="{gold}" stroke-width="0.45" opacity="0.4"/>
      <path d="M20,10 Q6,34 20,58 Q34,34 20,10 Z" fill="{accent}" opacity="0.42" stroke="{gold}" stroke-width="1.1"/>
      {gem_svg}
      <path d="M20,562 Q6,586 20,610 Q34,586 20,562 Z" fill="{accent}" opacity="0.42" stroke="{gold}" stroke-width="1.1"/>
    </svg>"""


def leaf_horizontal_ornament_svg(gold: str) -> str:
    """Centered sacred leaf ornament under titles and headings."""
    return f"""<svg viewBox="0 0 220 20" width="160" height="14" xmlns="http://www.w3.org/2000/svg">
      <line x1="8" y1="10" x2="88" y2="10" stroke="{gold}" stroke-width="1.1"/>
      <path d="M90,10 Q100,2 110,10 Q100,18 90,10 Z" fill="{gold}" opacity="0.45"/>
      <circle cx="110" cy="10" r="3.6" fill="{gold}"/>
      <path d="M130,10 Q120,2 110,10 Q120,18 130,10 Z" fill="{gold}" opacity="0.45"/>
      <line x1="132" y1="10" x2="212" y2="10" stroke="{gold}" stroke-width="1.1"/>
    </svg>"""


LANG_META = {
    "ta": {"name": "Tamil + English", "local_label": "தமிழ் முழுப்பொருள் (Tamil Meaning)"},
    "hi": {"name": "Hindi + English", "local_label": "हिन्दी पूर्ण अर्थ (Hindi Meaning)"},
    "te": {"name": "Telugu + English", "local_label": "తెలుగు సంపూర్ణ అర్థం (Telugu Meaning)"},
    "en": {"name": "English Edition", "local_label": ""},
}


def render_mantra_page(
    bar_left: str,
    code_badge: str,
    left_label: str,
    title: str,
    primary_script: str,
    orig_sub_html: str,
    tr_html: str,
    source: str,
    img_html: str,
    meaning_blocks: str,
    pad_html: str,
    lm_name: str,
    t: dict,
    emblem_uri: str,
    page_num: int,
) -> str:
    gold = t["edge"]
    cf = corner_filigree_svg(gold)
    spine_svg = navaratna_leaf_divider_svg(gold, t["accent"])
    leaf_div = leaf_horizontal_ornament_svg(gold)
    wm_img = f'<img class="wm-emblem" src="{emblem_uri}" alt="" />' if emblem_uri else ""
    seal_img = f'<img class="crest-seal" src="{emblem_uri}" alt="" />' if emblem_uri else ""

    return f"""
    <section class="mpage">
      <!-- True 2-Page Open Book Fold: Separate Left & Right Edge Frames + Center Gutter Crease -->
      <div class="fold-gutter"></div>
      <div class="edge-page left-edge" style="border-color:{gold};"></div>
      <div class="edge-page left-edge-in" style="border-color:{gold};"></div>
      <div class="edge-page right-edge" style="border-color:{gold};"></div>
      <div class="edge-page right-edge-in" style="border-color:{gold};"></div>
      <div class="cf tl">{cf}</div>
      <div class="cf tr">{cf}</div>
      <div class="cf bl">{cf}</div>
      <div class="cf br">{cf}</div>

      <!-- Thin Number-Only Hanging Silk Bookmark Ribbon (zero text labels!) -->
      <div class="bookmark" style="background:{t['ribbon']}; color:{t['ribbon_fg']};">
        <span class="bm-code">{esc(code_badge)}</span>
      </div>

      <!-- Subtle Golden Center Emblem Watermark -->
      {wm_img}

      <!-- Delicate Top Header Strip with Centered Golden Crest Seal -->
      <div class="top-crest">
        <div class="crest-left" style="color:{t['accent']};">{esc(bar_left)}</div>
        <div class="crest-mid">{seal_img}</div>
        <div class="crest-right" style="color:{t['accent']};">{esc(lm_name)}</div>
      </div>

      <div class="spread-body">
        <div class="left">
          <div class="lbl" style="color:{t['accent']};">{esc(left_label)}</div>
          <div class="lt">{esc(title)}</div>
          <div class="leaf-c">{leaf_div}</div>
          <div class="scroll-wrap">
            <div class="scroll-rod" style="background:{t['rod']};">
              <span class="finial l" style="background:{t['finial']}; border-color:{gold};"></span>
              <span class="finial r" style="background:{t['finial']}; border-color:{gold};"></span>
            </div>
            <div class="scroll-body" style="background:{t['scroll_bg']}; box-shadow:inset 3px 0 0 {t['scroll_tint']}33, inset -3px 0 0 {t['scroll_tint']}33;">
              <span class="qmark open" style="color:{t['quote_col']};">“</span>
              <div class="mantra-txt">{esc(primary_script).replace(chr(10),'<br/>')}</div>
              <span class="qmark close" style="color:{t['quote_col']};">”</span>
            </div>
            <div class="scroll-rod" style="background:{t['rod']};">
              <span class="finial l" style="background:{t['finial']}; border-color:{gold};"></span>
              <span class="finial r" style="background:{t['finial']}; border-color:{gold};"></span>
            </div>
          </div>
          {orig_sub_html}
          {tr_html}
          <div class="src">— {esc(source)}</div>
        </div>

        <!-- Full-Height Center Navaratna 9-Gem Sacred Leaf Spine -->
        <div class="center-spine">{spine_svg}</div>

        <div class="right">
          {img_html}
          <div class="right-copy">
            <div class="lbl" style="color:{t['accent']};">Complete Meaning ({esc(lm_name)})</div>
            {meaning_blocks}
          </div>
          {pad_html}
        </div>
      </div>

      <div class="page-foot" style="color:#475569;">
        <span>{esc(bar_left)} · <strong style="color:{t['accent']};">{esc(t['name'])}</strong></span>
        <span style="color:{gold}; font-weight:800;">✦ {page_num} ✦</span>
        <span>Guru Kula Desam · Code {esc(code_badge)} · {esc(lm_name)}</span>
      </div>
    </section>
    """


def build_html(book: dict, spec: dict, lang: str, fonts_css: str, emblem_uri: str) -> str:
    lm = LANG_META[lang]
    title_local = spec.get(f"title_{lang}", spec["title_en"])
    sub_local = spec.get(f"subtitle_{lang}", spec["subtitle_en"])
    cov_p = REPO / "assets" / "covers" / lang / f"book_{spec['key']}_{lang}.jpg"
    if not cov_p.exists():
        cov_p = REPO / "assets" / "chapters" / spec["cover_image"]
    cov_uri = cov_p.resolve().as_uri() if cov_p.exists() else ""
    cf_gold = corner_filigree_svg("#d4a017")
    leaf_gold = leaf_horizontal_ornament_svg("#d4a017")
    seal_img = f'<img src="{emblem_uri}" style="width:62px;height:62px;object-fit:contain;margin-bottom:8px;" alt="" />' if emblem_uri else ""

    primary_labels = {
        "ta": "தமிழ் வாசிப்பு (Tamil Script — Chant First)",
        "hi": "हिन्दी / देवनागरी पाठ (Devanagari — Chant First)",
        "te": "తెలుగు పఠనం (Telugu Script — Chant First)",
        "en": "English / IAST Chanting Guide (Read First)",
    }

    toc = []
    pages = []
    is_first = True
    pno = 3

    if str(spec.get("key")) == "821" and lang in LOCAL_FOUNDATION_GEMS:
        fg = LOCAL_FOUNDATION_GEMS[lang]
        toc.append(f"<li><b>★ Foundation:</b> {esc(fg['heading_en'])} — <span>{esc(fg['heading_local'])}</span></li>")
        for it in fg["items"]:
            t = pick_deity_theme(it["title"], it["source"], force_gold=is_first)
            is_first = False
            img_p = REPO / "assets" / "chapters" / it["image"]
            img_html = f"<div class='les-art'><img src='{img_p.resolve().as_uri()}' alt='{esc(it['title'])}' /></div>" if img_p.exists() else ""
            tr_html = f"<div class='tr'>{esc(it['translit']).replace(chr(10),'<br/>')}</div>"
            m_blocks = (
                f"<div class='m-block primary-m'><div class='m-lbl' style='color:{t['m_lbl']};'>{esc(lm['local_label'])}</div><div class='m-txt'>{esc(it['meaning_local'])}</div></div>"
                f"<div class='m-block'><div class='m-lbl' style='color:{t['m_lbl']};'>English Meaning</div><div class='m-txt'>{esc(it['meaning_en'])}</div></div>"
            )
            pages.append(render_mantra_page(
                "LEVEL 1 · ★ LOCAL FOUNDATION FAVORITE", it["code"], f"★ {fg['heading_local']}",
                it["title"], it["script"], "", tr_html, it["source"], img_html, m_blocks, "",
                lm["name"], t, emblem_uri, pno,
            ))
            pno += 1

    for ci, ch in enumerate(book["chapters"]):
        cspec = spec["chapters"][ci] if ci < len(spec["chapters"]) else {}
        ch_t_loc = cspec.get(f"title_{lang}", ch["title_en"])
        toc.append(f"<li><b>Ch {esc(ch['num'])}:</b> {esc(ch['title_en'])} — <span>{esc(ch_t_loc)}</span></li>")

        for ls in ch["lessons"]:
            t = pick_deity_theme(ls["title_en"], ls.get("source", ""), force_gold=is_first)
            is_first = False
            orig = ls.get("original_script") or ls.get("verse_ta", "")
            orig_lang = ls.get("original_lang", "sa")
            orig_badge = "Tamil Original" if orig_lang == "ta" else "Awadhi / Devanagari" if orig_lang == "hi" else "Sanskrit Devanagari"
            iast_tr = ls.get("translit", "")
            primary_script = translit_script(orig, orig_lang, lang, existing_iast=iast_tr)
            show_orig_sub = (orig.strip() != primary_script.strip())
            orig_sub_html = (
                f"<div class='orig-sub' style='border-left-color:{t['accent']};'>"
                f"<div class='sub-tag' style='color:{t['accent']};'>{orig_badge} Original</div>"
                f"{esc(orig).replace(chr(10),'<br/>')}</div>"
                if show_orig_sub else ""
            )
            tr_html = f"<div class='tr'>{esc(iast_tr).replace(chr(10),'<br/>')}</div>" if (lang != "en" and iast_tr.strip()) else ""
            img_name = ls.get("image", "")
            img_p = REPO / "assets" / "chapters" / img_name if img_name else None
            img_html = f"<div class='les-art'><img src='{img_p.resolve().as_uri()}' alt='{esc(ls['title_en'])}' /></div>" if (img_p and img_p.exists()) else ""
            m_en = ls.get("meaning_en") or ls.get("meaning", "")
            m_loc = ls.get(f"meaning_{lang}", "") if lang != "en" else ""
            if lang != "en" and m_loc:
                m_blocks = (
                    f"<div class='m-block primary-m'><div class='m-lbl' style='color:{t['m_lbl']};'>{esc(lm['local_label'])}</div><div class='m-txt'>{esc(m_loc)}</div></div>"
                    f"<div class='m-block'><div class='m-lbl' style='color:{t['m_lbl']};'>English Meaning</div><div class='m-txt'>{esc(m_en)}</div></div>"
                )
            else:
                m_blocks = f"<div class='m-block primary-m'><div class='m-lbl' style='color:{t['m_lbl']};'>English Meaning</div><div class='m-txt'>{esc(m_en)}</div></div>"
            pad_html = f"<div class='pad-wrap'><div class='m-lbl' style='color:{t['m_lbl']};'>Word-by-Word (Padavurai)</div><div class='pad'>{esc(ls.get('padavurai',''))}</div></div>"
            pages.append(render_mantra_page(
                f"LEVEL {spec['level']} · CH {ch['num']}: {ch['title_en']}",
                ls["code"], primary_labels[lang], ls["title_en"], primary_script,
                orig_sub_html, tr_html, ls.get("source", ""), img_html, m_blocks, pad_html,
                lm["name"], t, emblem_uri, pno,
            ))
            pno += 1

    return f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8" />
<style>
  {fonts_css}
  @page {{ size: 11in 8.5in; margin: 0; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; font-family:'NotoSansDevanagari','NotoSansTamil','NotoSansTelugu','Liberation Sans',sans-serif; color:#0f172a; background:#ffffff; }}

  /* Shared Full-Bleed Page Edge Layering */
  .mpage, .cover, .toc {{ position:relative; width:11in; height:8.5in; background:#ffffff; overflow:hidden; page-break-after: always; padding:0.42in 0.56in 0.36in; }}
  .mpage:last-child {{ page-break-after: auto; }}

  /* True 2-Page Open Book Fold + Facing Golden Hairline Edge Frames */
  .fold-gutter {{ position:absolute; top:0; bottom:0; left:50%; width:0.78in; transform:translateX(-50%); background:linear-gradient(90deg, rgba(15,23,42,0) 0%, rgba(15,23,42,0.055) 36%, rgba(15,23,42,0.14) 50%, rgba(15,23,42,0.055) 64%, rgba(15,23,42,0) 100%); pointer-events:none; z-index:1; }}
  .edge-page {{ position:absolute; top:0.20in; bottom:0.20in; border:1.4px solid #d4a017; pointer-events:none; z-index:1; }}
  .edge-page.left-edge {{ left:0.20in; right:calc(50% + 0.08in); border-right:none; }}
  .edge-page.left-edge-in {{ top:0.26in; bottom:0.26in; left:0.26in; right:calc(50% + 0.14in); border:0.6px solid #d4a017; border-right:none; opacity:0.65; }}
  .edge-page.right-edge {{ right:0.20in; left:calc(50% + 0.08in); border-left:none; }}
  .edge-page.right-edge-in {{ top:0.26in; bottom:0.26in; right:0.26in; left:calc(50% + 0.14in); border:0.6px solid #d4a017; border-left:none; opacity:0.65; }}
  .edge-outer {{ position:absolute; inset:0.20in; border:1.5px solid #d4a017; pointer-events:none; }}
  .edge-inner {{ position:absolute; inset:0.27in; border:0.65px solid #d4a017; opacity:0.65; pointer-events:none; }}
  .cf {{ position:absolute; width:52px; height:52px; pointer-events:none; z-index:2; }}
  .cf.tl {{ top:0.17in; left:0.17in; }}
  .cf.tr {{ top:0.17in; right:0.17in; transform:scaleX(-1); }}
  .cf.bl {{ bottom:0.17in; left:0.17in; transform:scaleY(-1); }}
  .cf.br {{ bottom:0.17in; right:0.17in; transform:scale(-1,-1); }}

  /* Thin Number-Only Hanging Silk Bookmark Ribbon (top-right edge) */
  .bookmark {{ position:absolute; top:0; right:0.68in; width:0.40in; padding:11px 2px 16px; text-align:center; clip-path:polygon(0 0,100% 0,100% 100%,50% 82%,0 100%); box-shadow:0 4px 10px rgba(15,23,42,.22); z-index:4; }}
  .bm-code {{ display:block; font-size:10px; font-weight:800; letter-spacing:0.2px; }}

  /* Golden Center Emblem Watermark & Crest Seal */
  .wm-emblem {{ position:absolute; top:50%; left:50%; transform:translate(-50%,-50%); width:4.4in; height:4.4in; object-fit:contain; opacity:0.05; pointer-events:none; z-index:0; }}
  .top-crest {{ position:relative; z-index:2; display:flex; align-items:center; justify-content:space-between; padding:0 0.72in 6px 0.08in; border-bottom:0.8px solid rgba(212,160,23,.45); margin-bottom:10px; }}
  .crest-left, .crest-right {{ font-size:9.5px; font-weight:700; letter-spacing:0.85px; text-transform:uppercase; }}
  .crest-mid {{ display:flex; align-items:center; justify-content:center; }}
  .crest-seal {{ width:32px; height:32px; object-fit:contain; }}

  /* Cover */
  .cover-inner {{ position:relative; z-index:2; display:flex; align-items:center; justify-content:space-between; gap:40px; height:100%; padding:14px 20px; }}
  .cover-img {{ height:6.1in; width:auto; border-radius:10px; box-shadow:0 14px 36px rgba(15,23,42,.22); }}
  .cover-txt {{ flex:1; }}
  .kicker {{ font-size:11.5px; font-weight:700; letter-spacing:1.4px; color:#b45309; text-transform:uppercase; }}
  .cover-txt h1 {{ font-size:29px; line-height:1.25; margin:10px 0 8px; color:#0f172a; }}
  .sub-l {{ font-size:16px; color:#1e3a8a; font-weight:700; margin-bottom:10px; }}
  .sub-e {{ font-size:13px; color:#334155; line-height:1.6; }}
  .layout-note {{ margin-top:18px; padding:12px 15px; border-left:3.5px solid #d4a017; background:#f8fafc; font-size:12px; color:#1e293b; border-radius:0 6px 6px 0; }}

  /* TOC */
  .toc-inner {{ position:relative; z-index:2; padding:26px 40px; }}
  .toc-inner h2 {{ color:#1e3a8a; text-align:center; margin:0 0 4px; font-size:22px; }}
  .toc-inner ul {{ list-style:none; padding:12px 0 0; margin:0; }}
  .toc-inner li {{ font-size:14px; padding:10px 0; border-bottom:0.8px dashed #cbd5e1; color:#0f172a; }}
  .toc-inner span {{ color:#475569; }}

  /* Main Side-by-Side Body with Center Navaratna Leaf Spine */
  .spread-body {{ position:absolute; top:0.86in; bottom:0.64in; left:0.56in; right:0.56in; z-index:2; display:flex; align-items:stretch; overflow:hidden; }}
  .left {{ width:47%; padding:6px 18px 6px 6px; display:flex; flex-direction:column; justify-content:flex-start; overflow:hidden; }}
  .center-spine {{ width:6%; display:flex; align-items:center; justify-content:center; flex-shrink:0; }}
  .right {{ width:47%; padding:6px 6px 6px 18px; display:flex; flex-direction:column; justify-content:flex-start; overflow:hidden; }}

  .lbl {{ font-size:9.2px; font-weight:700; text-transform:uppercase; letter-spacing:0.75px; margin-bottom:4px; }}
  .lt {{ font-size:15.5px; font-weight:700; color:#0f172a; margin-bottom:2px; line-height:1.28; }}
  .leaf-c {{ margin:2px 0 10px; }}

  /* Scroll-Quote Mantra Frame */
  .scroll-wrap {{ margin: 2px 0 11px; }}
  .scroll-rod {{ position:relative; height:10px; border-radius:999px; margin:0 -4px; box-shadow:0 2px 5px rgba(15,23,42,.18); z-index:2; }}
  .finial {{ position:absolute; top:-3.5px; width:17px; height:17px; border-radius:50%; border:2px solid; box-shadow:0 1px 4px rgba(15,23,42,.22); }}
  .finial.l {{ left:-7px; }}
  .finial.r {{ right:-7px; }}
  .scroll-body {{ position:relative; padding:16px 22px; margin:0 5px; }}
  .mantra-txt {{ font-size:18px; line-height:1.62; font-weight:700; text-align:center; padding:2px 6px; color:#0f172a; }}
  .qmark {{ position:absolute; font-family:Georgia,serif; font-size:40px; line-height:1; opacity:0.55; }}
  .qmark.open {{ top:0px; left:6px; }}
  .qmark.close {{ bottom:-9px; right:8px; }}

  .orig-sub {{ font-size:11.6px; line-height:1.46; padding:7px 10px; border-left:3.5px solid; background:#f8fafc; color:#0f172a; border-radius:0 5px 5px 0; }}
  .sub-tag {{ font-size:8.5px; font-weight:700; text-transform:uppercase; letter-spacing:0.5px; margin-bottom:2px; }}
  .tr {{ margin-top:7px; font-size:11.2px; line-height:1.44; font-style:italic; border-top:0.8px dashed #cbd5e1; padding-top:6px; color:#334155; }}
  .src {{ margin-top:5px; font-size:9.8px; font-weight:600; color:#475569; }}

  .les-art {{ width:100%; height:2.05in; border-radius:8px; overflow:hidden; box-shadow:0 6px 18px rgba(15,23,42,.15); margin-bottom:10px; flex-shrink:0; }}
  .les-art img {{ width:100%; height:100%; object-fit:cover; display:block; }}
  .right-copy {{ flex:0 0 auto; }}
  .m-block {{ margin-bottom:7px; }}
  .m-lbl {{ font-size:8.8px; font-weight:700; text-transform:uppercase; letter-spacing:0.5px; margin-bottom:2px; }}
  .primary-m .m-txt {{ font-size:11.6px; line-height:1.44; font-weight:600; color:#0f172a; }}
  .m-txt {{ font-size:10.8px; line-height:1.4; color:#1e293b; }}
  .pad-wrap {{ margin-top:auto; border-top:0.8px dashed #cbd5e1; padding-top:7px; flex-shrink:0; }}
  .pad {{ font-size:9.4px; line-height:1.36; color:#475569; }}

  .page-foot {{ position:absolute; bottom:0.30in; left:0.56in; right:0.56in; height:18px; z-index:3; padding-top:3px; border-top:0.75px solid rgba(212,160,23,.4); display:flex; justify-content:space-between; align-items:center; font-size:8.2px; font-weight:600; letter-spacing:0.35px; white-space:nowrap; }}
</style>
</head>
<body>
  <section class="cover">
    <div class="edge-outer"></div><div class="edge-inner"></div>
    <div class="cf tl">{cf_gold}</div><div class="cf tr">{cf_gold}</div><div class="cf bl">{cf_gold}</div><div class="cf br">{cf_gold}</div>
    <div class="bookmark" style="background:#b45309;color:#fef3c7;"><span class="bm-code">L{spec['level']}</span></div>
    <div class="cover-inner">
      <img class="cover-img" src="{cov_uri}" alt="{esc(spec['short_en'])}" />
      <div class="cover-txt">
        {seal_img}
        <div class="kicker">Guru Kula Desam · {esc(spec['course_tier'])}</div>
        <h1>{esc(spec['short_en'])}</h1>
        <div class="sub-l">{esc(title_local)}</div>
        <div class="leaf-c">{leaf_gold}</div>
        <div class="sub-e">{esc(sub_local)}</div>
        <div class="layout-note">
          <b>Museum-Grade Scroll-Quote Edition ({esc(lm['name'])}):</b><br/>
          • <b>One mantra per page</b> with golden edge filigree, Navaratna 9-gem leaf spine, silk bookmark ribbon &amp; centered golden emblem.<br/>
          • <b>LEFT SIDE:</b> Primary {esc(lm['name'].split('+')[0].strip())} script FIRST (color-coded per Deity &amp; Graha, starting with Sacred Gold).<br/>
          • <b>RIGHT SIDE:</b> Sacred illustration + local language &amp; English full meaning + padavurai.
        </div>
      </div>
    </div>
  </section>

  <section class="toc">
    <div class="edge-outer"></div><div class="edge-inner"></div>
    <div class="cf tl">{cf_gold}</div><div class="cf tr">{cf_gold}</div><div class="cf bl">{cf_gold}</div><div class="cf br">{cf_gold}</div>
    <div class="toc-inner">
      <div style="text-align:center;">{seal_img}</div>
      <h2>Table of Contents · {esc(spec['short_en'])} ({esc(lm['name'])})</h2>
      <div style="text-align:center;margin-bottom:8px;">{leaf_gold}</div>
      <ul>{''.join(toc)}</ul>
    </div>
  </section>

  {''.join(pages)}
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", default="821,822,823,824,825")
    ap.add_argument("--langs", default="ta,en,hi,te")
    ap.add_argument("--upload", action="store_true")
    args = ap.parse_args()

    keys = [k.strip() for k in args.keys.split(",") if k.strip()]
    langs = [l.strip() for l in args.langs.split(",") if l.strip()]
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    by_key = {b["key"]: b for b in manifest["books"]}
    STAGE.mkdir(parents=True, exist_ok=True)
    fcss = font_face_css()
    emblem = emblem_data_uri()

    results: dict[str, dict[str, str]] = {k: {} for k in keys}
    exe = Path("/home/shishyan/.local/bin/google-chrome")
    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(exe)) if exe.exists() else p.chromium.launch()
        page = browser.new_page()
        for k in keys:
            spec = by_key[k]
            book = json.loads((REPO / "data" / "books" / f"book{k}.json").read_text(encoding="utf-8"))
            for lg in langs:
                out_pdf = STAGE / f"book{k}_NRI_Level{spec['level']}_{lg}_side_by_side.pdf"
                tmp_html = STAGE / f"book{k}_{lg}.html"
                tmp_html.write_text(build_html(book, spec, lg, fcss, emblem), encoding="utf-8")
                page.goto(tmp_html.resolve().as_uri(), wait_until="load")
                page.pdf(path=str(out_pdf), print_background=True, prefer_css_page_size=True)
                pages = len(PdfReader(str(out_pdf)).pages)
                print(f"[PDF] {out_pdf.name}: {pages} pages, {out_pdf.stat().st_size // 1024} KB", flush=True)
                tmp_html.unlink(missing_ok=True)
                if args.upload:
                    dest = f"{RCLONE_DEST}/{out_pdf.name}"
                    subprocess.run(["rclone", "copy", str(out_pdf), f"{RCLONE_DEST}/", "--drive-use-trash=false"], check=True)
                    lr = subprocess.run(["rclone", "link", dest], capture_output=True, text=True)
                    url = lr.stdout.strip()
                    results[k][lg] = url
                    print(f"[DRIVE] {out_pdf.name} -> {url}", flush=True)
                    out_pdf.unlink(missing_ok=True)
        browser.close()

    if args.upload:
        cat_path = REPO / "data" / "catalog.json"
        cat = json.loads(cat_path.read_text(encoding="utf-8"))
        items = cat if isinstance(cat, list) else cat.get("books", [])
        for it in items:
            k = str(it.get("key", ""))
            if k in results and results[k]:
                it["nri_pdfs"] = {**it.get("nri_pdfs", {}), **results[k]}
        cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=2), encoding="utf-8")
        print("[OK] Stamped Drive PDF URLs into data/catalog.json", flush=True)


if __name__ == "__main__":
    main()
