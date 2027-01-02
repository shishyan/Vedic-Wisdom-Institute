#!/usr/bin/env python3
"""Build Dynamic-Pagination 2-Page-Fold Scroll-Quote PDFs for any Volume (1–9) of the
1,008-Step Shanmatha (6-Matham) + Navagrahas Chanting Mastery Series in all 4 languages (TA/EN/HI/TE).

Key principle:
- The 1,008 ITEMS are fixed, NOT the page count.
- Short slokas render cleanly on 1 generous 2-page-fold spread; longer stotras/pathigams
  automatically split into calm continuation spreads so font sizes ALWAYS stay large and readable!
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
from foundation_all_mathams import ALL_VOL1_OVERRIDES as FK_BY_EP

CURATED_109_PATH = Path("/home/shishyan/GitHub/GuruKulaDesam-University/data/chanting_109_curated_fills.json")
CURATED_109 = json.loads(CURATED_109_PATH.read_text(encoding="utf-8")) if CURATED_109_PATH.exists() else {}
from build_side_by_side_pdfs import (
    PALETTES,
    LANG_META,
    font_face_css,
    emblem_data_uri,
    corner_filigree_svg,
    navaratna_leaf_divider_svg,
    leaf_horizontal_ornament_svg,
    esc,
)

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MANIFEST_1008 = REPO / "data" / "chanting_1008_master_manifest.json"
STAGE = Path("/tmp/chanting_1008_pdfs")
RCLONE_DEST = "gdrive:GuruKulaDesam/Vedic_777_Books/Chanting_1008_9_Volumes"
VOL_MAX_LINES = {1: 12, 2: 24, 3: 48, 4: 96, 5: 192, 6: 192, 7: 192, 8: 192, 9: 384}


def cap_lines(text: str, max_lines: int) -> tuple[str, bool]:
    lines = [ln for ln in str(text or "").splitlines() if ln.strip()]
    if len(lines) <= max_lines:
        return "\n".join(lines), False
    return "\n".join(lines[:max_lines]), True


def load_book_lesson_map(book_keys: set[str]) -> dict[tuple[str, str], dict]:
    idx: dict[tuple[str, str], dict] = {}
    for k in book_keys:
        p = REPO / "data" / "books" / f"book{k}.json"
        if not p.exists():
            continue
        b = json.loads(p.read_text(encoding="utf-8"))
        for ch in b.get("chapters", []):
            for ls in ch.get("lessons", []):
                key = (k, str(ls.get("title_en", "")).strip().lower())
                idx[key] = ls
    return idx


def chunk_lines(text: str, max_lines: int = 4) -> list[str]:
    """Split long hymns/pathigams cleanly into calm 4-line scroll spreads so text NEVER overflows."""
    lines = [ln for ln in str(text or "").splitlines() if ln.strip()]
    if not lines:
        return [""]
    if len(lines) <= max_lines:
        return ["\n".join(lines)]
    chunks = []
    for i in range(0, len(lines), max_lines):
        chunks.append("\n".join(lines[i : i + max_lines]))
    return chunks


def clip_text(text: str, max_chars: int) -> str:
    s = " ".join(str(text or "").split())
    if len(s) <= max_chars:
        return s
    cut = s[:max_chars].rsplit(" ", 1)[0]
    return cut.rstrip(" ,;—-") + "…"


def render_spread(
    step: dict,
    ls: dict,
    lang: str,
    t: dict,
    emblem_uri: str,
    page_num: int,
    part_idx: int,
    part_total: int,
) -> str:
    lm = LANG_META[lang]
    gold = t["edge"]
    cf = corner_filigree_svg(gold)
    spine_svg = navaratna_leaf_divider_svg(gold, t["accent"])
    leaf_div = leaf_horizontal_ornament_svg(gold)
    wm_img = f'<img class="wm-emblem" src="{emblem_uri}" alt="" />' if emblem_uri else ""
    seal_img = f'<img class="crest-seal" src="{emblem_uri}" alt="" />' if emblem_uri else ""

    max_v_lines = VOL_MAX_LINES.get(step.get("vol", 1), 192)
    orig_full = ls.get("original_script") or ls.get("verse_ta") or ""
    if not orig_full.strip():
        orig_full = f"{step['title_en']}\n{step.get('title_ta', '')}\n(Scheduled corpus expansion from book{step['book_key']})"
    orig_full, was_capped = cap_lines(orig_full, max_v_lines)
    orig_lang = ls.get("original_lang") or step.get("orig_lang") or "sa"
    iast_full = ls.get("translit") or ""
    if was_capped and iast_full.strip():
        iast_full, _ = cap_lines(iast_full, max_v_lines)

    orig_chunks = chunk_lines(orig_full, max_lines=4)
    orig_part = orig_chunks[min(part_idx, len(orig_chunks) - 1)]
    tr_chunks = chunk_lines(iast_full, max_lines=4)
    tr_part = tr_chunks[min(part_idx, len(tr_chunks) - 1)] if iast_full.strip() else ""
    primary_script = translit_script(orig_part, orig_lang, lang, existing_iast=tr_part if lang == "en" else "")

    primary_labels = {
        "ta": "தமிழ் வாசிப்பு (Tamil Script — Chant First)",
        "hi": "हिन्दी / देवनागरी पाठ (Devanagari — Chant First)",
        "te": "తెలుగు పఠనం (Telugu Script — Chant First)",
        "en": "English / IAST Chanting Guide (Read First)",
    }
    orig_badge = "Tamil Original" if orig_lang == "ta" else "Awadhi / Devanagari" if orig_lang == "hi" else "Sanskrit Devanagari"
    # Keep page airy: show concise original-script sub-box only when different and compact (<= 4 lines)
    show_orig_sub = (orig_part.strip() != primary_script.strip()) and (lang != "en") and (len(orig_part) <= 220)
    orig_sub_html = (
        f"<div class='orig-sub' style='border-left-color:{t['accent']};'>"
        f"<div class='sub-tag' style='color:{t['accent']};'>{orig_badge} Original</div>"
        f"{esc(orig_part).replace(chr(10),'<br/>')}</div>"
        if show_orig_sub else ""
    )
    tr_html = (
        f"<div class='tr'>{esc(clip_text(tr_part, 240)).replace(chr(10),'<br/>')}</div>"
        if (lang != "en" and tr_part.strip()) else ""
    )

    img_name = ls.get("image", "")
    img_p = REPO / "assets" / "chapters" / img_name if img_name else None
    img_html = (
        f"<div class='les-art'><img src='{img_p.resolve().as_uri()}' alt='{esc(step['title_en'])}' /></div>"
        if (img_p and img_p.exists() and part_idx == 0) else ""
    )

    m_en = clip_text(ls.get("meaning_en") or ls.get("meaning", ""), 420)
    m_loc = clip_text(ls.get(f"meaning_{lang}", ""), 420) if lang != "en" else ""
    if part_idx == 0:
        if lang != "en" and m_loc:
            m_blocks = (
                f"<div class='m-block primary-m'><div class='m-lbl' style='color:{t['m_lbl']};'>{esc(lm['local_label'])}</div><div class='m-txt'>{esc(m_loc)}</div></div>"
                f"<div class='m-block'><div class='m-lbl' style='color:{t['m_lbl']};'>English Meaning</div><div class='m-txt'>{esc(m_en)}</div></div>"
            )
        else:
            m_blocks = f"<div class='m-block primary-m'><div class='m-lbl' style='color:{t['m_lbl']};'>English Meaning</div><div class='m-txt'>{esc(m_en)}</div></div>"
        pad_txt = clip_text(ls.get("padavurai", ""), 380)
        pad_html = f"<div class='pad-wrap'><div class='m-lbl' style='color:{t['m_lbl']};'>Word-by-Word (Padavurai)</div><div class='pad'>{esc(pad_txt)}</div></div>" if pad_txt else ""
    else:
        exps = ls.get("exposition_paragraphs", [])
        takeaway = clip_text(ls.get("key_takeaway", ""), 260)
        exp_html = "".join(f"<p style='font-size:11px;line-height:1.45;margin:0 0 7px;color:#1e293b;'>{esc(clip_text(p, 420))}</p>" for p in exps[:2])
        m_blocks = (
            f"<div class='m-block'><div class='m-lbl' style='color:{t['m_lbl']};'>Continuation · Reflection &amp; Practice</div>{exp_html}</div>"
            + (f"<div class='m-block'><div class='m-lbl' style='color:{t['m_lbl']};'>Key Takeaway</div><div class='m-txt'>{esc(takeaway)}</div></div>" if takeaway else "")
        )
        pad_html = ""

    part_tag = f" ({part_idx+1}/{part_total})" if part_total > 1 else ""
    bm_num = f"{step['vol_item']:02d}"

    return f"""
    <section class="mpage">
      <div class="fold-gutter"></div>
      <div class="edge-page left-edge" style="border-color:{gold};"></div>
      <div class="edge-page left-edge-in" style="border-color:{gold};"></div>
      <div class="edge-page right-edge" style="border-color:{gold};"></div>
      <div class="edge-page right-edge-in" style="border-color:{gold};"></div>
      <div class="cf tl">{cf}</div><div class="cf tr">{cf}</div><div class="cf bl">{cf}</div><div class="cf br">{cf}</div>

      <div class="bookmark" style="background:{t['ribbon']}; color:{t['ribbon_fg']};">
        <span class="bm-code">{bm_num}</span>
      </div>

      {wm_img}

      <div class="top-crest">
        <div class="crest-left" style="color:{t['accent']};">VOL {step['vol']} · {esc(step['matham_en'])}{part_tag}</div>
        <div class="crest-mid">{seal_img}</div>
        <div class="crest-right" style="color:{t['accent']};">{esc(lm['name'])}</div>
      </div>

      <div class="spread-body">
        <div class="left">
          <div class="lbl" style="color:{t['accent']};">{esc(primary_labels[lang])}</div>
          <div class="lt">{esc(step['title_en'])}{part_tag}</div>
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
          <div class="src">— {esc(ls.get('source') or step.get('source',''))}{' · (First ' + str(max_v_lines) + ' lines · Level Selection)' if was_capped else ''}</div>
        </div>

        <div class="center-spine">{spine_svg}</div>

        <div class="right">
          {img_html}
          <div class="right-copy">
            <div class="lbl" style="color:{t['accent']};">Complete Meaning ({esc(lm['name'])})</div>
            {m_blocks}
          </div>
          {pad_html}
        </div>
      </div>

      <div class="page-foot" style="color:#475569;">
        <span>{esc(step['episode_id'])} · {esc(step['matham_en'])} · <strong style="color:{t['accent']};">{esc(t['name'])}</strong></span>
        <span style="color:{gold}; font-weight:800;">✦ {page_num} ✦</span>
        <span>Guru Kula Desam · {esc(step['age_tier'])}</span>
      </div>
    </section>
    """


def build_volume_html(manifest: dict, vol_num: int, lang: str, fcss: str, emblem_uri: str) -> tuple[str, int]:
    vol = next(v for v in manifest["volumes"] if v["vol"] == vol_num)
    steps = [s for s in manifest["steps"] if s["vol"] == vol_num]
    lesson_map = load_book_lesson_map({s["book_key"] for s in steps})
    lm = LANG_META[lang]
    cf_gold = corner_filigree_svg("#d4a017")
    leaf_gold = leaf_horizontal_ornament_svg("#d4a017")
    seal_img = f'<img src="{emblem_uri}" style="width:62px;height:62px;object-fit:contain;margin-bottom:8px;" alt="" />' if emblem_uri else ""

    cov_p = REPO / "assets" / "covers" / lang / f"book_821_{lang}.jpg"
    if not cov_p.exists():
        cov_p = REPO / "assets" / "chapters" / "temple_bell_morning.jpg"
    cov_uri = cov_p.resolve().as_uri() if cov_p.exists() else ""

    # TOC grouped by the 6 Mathams + Universal
    toc_rows = []
    seen_m = []
    for s in steps:
        m = s["matham"]
        if m not in seen_m:
            seen_m.append(m)
            cnt = sum(1 for x in steps if x["matham"] == m)
            toc_rows.append(f"<li><b>{esc(s['matham_en'])}</b> — <span>{esc(s['matham_ta'])} ({cnt} items)</span></li>")

    pages = []
    pno = 3
    for i, s in enumerate(steps):
        if vol_num == 1 and s["episode_id"] in FK_BY_EP:
            fk = FK_BY_EP[s["episode_id"]]
            s = {**s, "title_en": fk["title_en"], "source": fk["source"], "orig_lang": fk["original_lang"]}
            ls = {
                "title_en": fk["title_en"],
                "original_lang": fk["original_lang"],
                "original_script": fk["original_script"],
                "translit": fk["translit"],
                "source": fk["source"],
                "image": fk["image"],
                "meaning_ta": fk["meaning_ta"],
                "meaning_en": fk["meaning_en"],
                "meaning_hi": fk["meaning_hi"],
                "meaning_te": fk["meaning_te"],
                "padavurai": fk["padavurai"],
            }
        elif s["episode_id"] in CURATED_109:
            c1 = CURATED_109[s["episode_id"]]
            s = {**s, "title_en": c1["title_en"], "source": c1["source"], "orig_lang": c1["original_lang"]}
            ls = c1
        else:
            ls = lesson_map.get((s["book_key"], s["title_en"].lower()), {})
        col_key = "gold" if i == 0 else s.get("scroll_color", "gold")
        t = PALETTES.get(col_key, PALETTES["gold"])
        orig_full = ls.get("original_script") or ls.get("verse_ta") or ""
        orig_full, _ = cap_lines(orig_full, VOL_MAX_LINES.get(vol_num, 192))
        chunks = chunk_lines(orig_full, max_lines=4)
        part_total = max(1, len(chunks))
        for pi in range(part_total):
            pages.append(render_spread(s, ls, lang, t, emblem_uri, pno, pi, part_total))
            pno += 1

    html_doc = f"""<!DOCTYPE html>
<html lang="{lang}">
<head>
<meta charset="utf-8" />
<style>
  {fcss}
  @page {{ size: 11in 8.5in; margin: 0; }}
  * {{ box-sizing: border-box; }}
  body {{ margin:0; font-family:'NotoSansDevanagari','NotoSansTamil','NotoSansTelugu','Liberation Sans',sans-serif; color:#0f172a; background:#ffffff; }}
  .mpage, .cover, .toc {{ position:relative; width:11in; height:8.5in; background:#ffffff; overflow:hidden; page-break-after: always; padding:0.42in 0.56in 0.36in; }}
  .mpage:last-child {{ page-break-after: auto; }}
  .fold-gutter {{ position:absolute; top:0; bottom:0; left:50%; width:0.78in; transform:translateX(-50%); background:linear-gradient(90deg, rgba(15,23,42,0) 0%, rgba(15,23,42,0.055) 36%, rgba(15,23,42,0.14) 50%, rgba(15,23,42,0.055) 64%, rgba(15,23,42,0) 100%); pointer-events:none; z-index:1; }}
  .edge-page {{ position:absolute; top:0.20in; bottom:0.20in; border:1.4px solid #d4a017; pointer-events:none; z-index:1; }}
  .edge-page.left-edge {{ left:0.20in; right:calc(50% + 0.08in); border-right:none; }}
  .edge-page.left-edge-in {{ top:0.26in; bottom:0.26in; left:0.26in; right:calc(50% + 0.14in); border:0.6px solid #d4a017; border-right:none; opacity:0.65; }}
  .edge-page.right-edge {{ right:0.20in; left:calc(50% + 0.08in); border-left:none; }}
  .edge-page.right-edge-in {{ top:0.26in; bottom:0.26in; right:0.26in; left:calc(50% + 0.14in); border:0.6px solid #d4a017; border-left:none; opacity:0.65; }}
  .edge-outer {{ position:absolute; inset:0.20in; border:1.5px solid #d4a017; pointer-events:none; }}
  .edge-inner {{ position:absolute; inset:0.27in; border:0.65px solid #d4a017; opacity:0.65; pointer-events:none; }}
  .cf {{ position:absolute; width:52px; height:52px; pointer-events:none; z-index:2; }}
  .cf.tl {{ top:0.17in; left:0.17in; }} .cf.tr {{ top:0.17in; right:0.17in; transform:scaleX(-1); }}
  .cf.bl {{ bottom:0.17in; left:0.17in; transform:scaleY(-1); }} .cf.br {{ bottom:0.17in; right:0.17in; transform:scale(-1,-1); }}
  .bookmark {{ position:absolute; top:0; right:0.68in; width:0.38in; padding:10px 2px 14px; text-align:center; clip-path:polygon(0 0,100% 0,100% 100%,50% 82%,0 100%); box-shadow:0 4px 10px rgba(15,23,42,.22); z-index:4; }}
  .bm-code {{ display:block; font-size:9.5px; font-weight:800; letter-spacing:0.2px; }}
  .wm-emblem {{ position:absolute; top:50%; left:50%; transform:translate(-50%,-50%); width:4.4in; height:4.4in; object-fit:contain; opacity:0.05; pointer-events:none; z-index:0; }}
  .top-crest {{ position:absolute; top:0.34in; left:0.56in; right:0.56in; height:36px; z-index:3; display:flex; align-items:center; justify-content:space-between; padding:0 0.68in 4px 0.04in; border-bottom:0.8px solid rgba(212,160,23,.45); overflow:hidden; white-space:nowrap; }}
  .crest-left, .crest-right {{ font-size:8.6px; font-weight:700; letter-spacing:0.75px; text-transform:uppercase; white-space:nowrap; overflow:hidden; text-overflow:ellipsis; max-width:44%; }}
  .crest-seal {{ width:28px; height:28px; object-fit:contain; flex-shrink:0; }}
  .cover-inner {{ position:relative; z-index:2; display:flex; align-items:center; justify-content:space-between; gap:40px; height:100%; padding:14px 20px; }}
  .cover-img {{ height:6.1in; width:auto; border-radius:10px; box-shadow:0 14px 36px rgba(15,23,42,.22); }}
  .cover-txt {{ flex:1; }}
  .kicker {{ font-size:11.5px; font-weight:700; letter-spacing:1.4px; color:#b45309; text-transform:uppercase; }}
  .cover-txt h1 {{ font-size:27px; line-height:1.25; margin:10px 0 8px; color:#0f172a; }}
  .sub-l {{ font-size:15.5px; color:#1e3a8a; font-weight:700; margin-bottom:10px; }}
  .layout-note {{ margin-top:16px; padding:12px 15px; border-left:3.5px solid #d4a017; background:#f8fafc; font-size:12px; color:#1e293b; border-radius:0 6px 6px 0; line-height:1.55; }}
  .toc-inner {{ position:relative; z-index:2; padding:24px 42px; }}
  .toc-inner h2 {{ color:#1e3a8a; text-align:center; margin:0 0 4px; font-size:21px; }}
  .toc-inner ul {{ list-style:none; padding:14px 0 0; margin:0; }}
  .toc-inner li {{ font-size:14.5px; padding:11px 0; border-bottom:0.8px dashed #cbd5e1; color:#0f172a; }}
  .toc-inner span {{ color:#475569; }}
  .spread-body {{ position:absolute; top:0.86in; bottom:0.64in; left:0.56in; right:0.56in; z-index:2; display:flex; align-items:stretch; overflow:hidden; }}
  .left {{ width:47%; padding:6px 18px 6px 6px; display:flex; flex-direction:column; justify-content:flex-start; overflow:hidden; }}
  .center-spine {{ width:6%; display:flex; align-items:center; justify-content:center; flex-shrink:0; }}
  .right {{ width:47%; padding:6px 6px 6px 18px; display:flex; flex-direction:column; justify-content:flex-start; overflow:hidden; }}
  .lbl {{ font-size:8.6px; font-weight:700; text-transform:uppercase; letter-spacing:0.7px; margin-bottom:3px; }}
  .lt {{ font-size:14.2px; font-weight:700; color:#0f172a; margin-bottom:2px; line-height:1.25; }}
  .leaf-c {{ margin:2px 0 8px; }}
  .scroll-wrap {{ margin: 2px 0 10px; }}
  .scroll-rod {{ position:relative; height:10px; border-radius:999px; margin:0 -4px; box-shadow:0 2px 5px rgba(15,23,42,.18); z-index:2; }}
  .finial {{ position:absolute; top:-3.5px; width:17px; height:17px; border-radius:50%; border:2px solid; box-shadow:0 1px 4px rgba(15,23,42,.22); }}
  .finial.l {{ left:-7px; }} .finial.r {{ right:-7px; }}
  .scroll-body {{ position:relative; padding:14px 20px; margin:0 5px; }}
  .mantra-txt {{ font-size:17px; line-height:1.58; font-weight:700; text-align:center; padding:2px 6px; color:#0f172a; }}
  .qmark {{ position:absolute; font-family:Georgia,serif; font-size:36px; line-height:1; opacity:0.55; }}
  .qmark.open {{ top:0; left:6px; }} .qmark.close {{ bottom:-8px; right:8px; }}
  .orig-sub {{ font-size:10.8px; line-height:1.42; padding:6px 10px; border-left:3.5px solid; background:#f8fafc; color:#0f172a; border-radius:0 5px 5px 0; }}
  .sub-tag {{ font-size:8px; font-weight:700; text-transform:uppercase; letter-spacing:0.5px; margin-bottom:2px; }}
  .tr {{ margin-top:6px; font-size:10.2px; line-height:1.38; font-style:italic; border-top:0.8px dashed #cbd5e1; padding-top:5px; color:#334155; }}
  .src {{ margin-top:5px; font-size:9px; font-weight:600; color:#475569; }}
  .les-art {{ width:100%; height:1.88in; border-radius:8px; overflow:hidden; box-shadow:0 6px 18px rgba(15,23,42,.15); margin-bottom:9px; flex-shrink:0; }}
  .les-art img {{ width:100%; height:100%; object-fit:cover; display:block; }}
  .right-copy {{ flex:0 0 auto; }}
  .m-block {{ margin-bottom:6px; }}
  .m-lbl {{ font-size:8.4px; font-weight:700; text-transform:uppercase; letter-spacing:0.45px; margin-bottom:2px; }}
  .primary-m .m-txt {{ font-size:11px; line-height:1.4; font-weight:600; color:#0f172a; }}
  .m-txt {{ font-size:10.3px; line-height:1.36; color:#1e293b; }}
  .pad-wrap {{ margin-top:auto; border-top:0.8px dashed #cbd5e1; padding-top:5px; flex-shrink:0; }}
  .pad {{ font-size:8.9px; line-height:1.32; color:#475569; }}
  .page-foot {{ position:absolute; bottom:0.30in; left:0.56in; right:0.56in; height:18px; z-index:3; padding-top:3px; border-top:0.75px solid rgba(212,160,23,.4); display:flex; justify-content:space-between; align-items:center; font-size:8.2px; font-weight:600; letter-spacing:0.35px; white-space:nowrap; }}
</style>
</head>
<body>
  <section class="cover">
    <div class="edge-outer"></div><div class="edge-inner"></div>
    <div class="cf tl">{cf_gold}</div><div class="cf tr">{cf_gold}</div><div class="cf bl">{cf_gold}</div><div class="cf br">{cf_gold}</div>
    <div class="bookmark" style="background:#b45309;color:#fef3c7;"><span class="bm-code">V{vol_num}</span></div>
    <div class="cover-inner">
      <img class="cover-img" src="{cov_uri}" alt="{esc(vol['title_en'])}" />
      <div class="cover-txt">
        {seal_img}
        <div class="kicker">Guru Kula Desam · 1,008 Steps · {esc(vol['age'])}</div>
        <h1>{esc(vol['title_en'])}</h1>
        <div class="sub-l">{esc(vol['title_ta'])}</div>
        <div class="leaf-c">{leaf_gold}</div>
        <div class="layout-note">
          <b>Dynamic-Pagination 2-Page-Fold Scroll Edition ({esc(lm['name'])}):</b><br/>
          • Contains <b>all {len(steps)} fixed items</b> covering <b>all 6 Sacred Mathams (Shanmatha) + Navagrahas + Universal</b> in sequence.<br/>
          • <b>Dynamic page count ({len(pages) + 2} total pages):</b> short slokas fit on 1 calm spread; longer hymns automatically continue cleanly without shrinking font sizes.<br/>
          • Starting with <b>Sacred Gold</b>, color-coded per Matham/Deity, with thin number-only silk bookmarks &amp; full-height Navaratna leaf spine.
        </div>
      </div>
    </div>
  </section>

  <section class="toc">
    <div class="edge-outer"></div><div class="edge-inner"></div>
    <div class="cf tl">{cf_gold}</div><div class="cf tr">{cf_gold}</div><div class="cf bl">{cf_gold}</div><div class="cf br">{cf_gold}</div>
    <div class="toc-inner">
      <div style="text-align:center;">{seal_img}</div>
      <h2>6-Matham Sequence · Volume {vol_num} ({esc(lm['name'])})</h2>
      <div style="text-align:center;margin-bottom:8px;">{leaf_gold}</div>
      <ul>{''.join(toc_rows)}</ul>
    </div>
  </section>

  {''.join(pages)}
</body>
</html>
"""
    return html_doc, len(pages) + 2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--vol", type=int, default=1)
    ap.add_argument("--langs", default="ta,en,hi,te")
    ap.add_argument("--upload", action="store_true")
    args = ap.parse_args()

    manifest = json.loads(MANIFEST_1008.read_text(encoding="utf-8"))
    langs = [l.strip() for l in args.langs.split(",") if l.strip()]
    STAGE.mkdir(parents=True, exist_ok=True)
    fcss = font_face_css()
    emblem = emblem_data_uri()
    exe = Path("/home/shishyan/.local/bin/google-chrome")

    with sync_playwright() as p:
        browser = p.chromium.launch(executable_path=str(exe)) if exe.exists() else p.chromium.launch()
        page = browser.new_page()
        for lg in langs:
            out_pdf = STAGE / f"Chanting_1008_Vol{args.vol}_{lg}_Dynamic_Scroll.pdf"
            doc_html, est_pages = build_volume_html(manifest, args.vol, lg, fcss, emblem)
            tmp_html = STAGE / f"vol{args.vol}_{lg}.html"
            tmp_html.write_text(doc_html, encoding="utf-8")
            page.goto(tmp_html.resolve().as_uri(), wait_until="load")
            page.pdf(path=str(out_pdf), print_background=True, prefer_css_page_size=True)
            pages = len(PdfReader(str(out_pdf)).pages)
            print(f"[PDF] {out_pdf.name}: {pages} pages (est {est_pages}), {out_pdf.stat().st_size // 1024} KB", flush=True)
            tmp_html.unlink(missing_ok=True)
            if args.upload:
                dest = f"{RCLONE_DEST}/{out_pdf.name}"
                subprocess.run(["rclone", "copy", str(out_pdf), f"{RCLONE_DEST}/", "--drive-use-trash=false"], check=True)
                lr = subprocess.run(["rclone", "link", dest], capture_output=True, text=True)
                print(f"[DRIVE] {out_pdf.name} -> {lr.stdout.strip()}", flush=True)
                out_pdf.unlink(missing_ok=True)
        browser.close()


if __name__ == "__main__":
    main()
