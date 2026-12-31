#!/usr/bin/env python3
"""
Vedic Wisdom Institute by Guru Kula Desam — v6.0 Student-First AI Online School Generator
Generates 58 full-width, mildly colorful bilingual (EN | தமிழ்) pages from SSOT JSONs:
  16 Common Online School & Workspace Pages:
     /, /student/, /parent/, /teacher/, /admin/, /courses/,
     /assessment/, /levels/, /books/, /study-plan/, /classroom/, /enroll/, /about/,
     /reader/, /pdf/, /my-learning/
   7 Dedicated Level Pages:
     /levels/level-1-seeker/ ... /levels/level-7-fellow/
  31 Dedicated Book Syllabus Pages:
     /books/<slug>/ (all 82 books A, B, C, 1..28)
   4 Certification Hubs (Backwards-Compatible):
     /school/, /college/, /university/, /academy/
"""
import html
import json
import sys
from pathlib import Path

ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
DATA = ROOT / "data"

BOOK_SLUGS = {
    "A": "anbiyal", "B": "ezhuthiyal", "C": "enniyal",
    "1": "panbiyal", "2": "gunaviyal", "3": "kanmaviyal", "4": "thanmaviyal",
    "5": "andaviyal", "6": "bhakthiyiyal", "7": "vazhviyal", "8": "poruliyal",
    "9": "inbaviyal", "10": "meiyiyal", "11": "gnanaviyal", "12": "yogaviyal",
    "13": "sutraviyal", "14": "vedangaviyal", "15": "ramayanaviyal", "16": "bharataviyal",
    "17": "ilakkanaviyal", "18": "shastraviyal", "19": "veda-mantraviyal", "20": "agamaviyal",
    "21": "bhashyaviyal", "22": "upavedaviyal", "23": "purana-vasishthaviyal", "24": "madalaya-marabiyal",
    "25": "vada-shastra", "26": "olai-chuvadiyiyal", "27": "samarasa-sampradaya", "28": "kovil-agama-dharma",
    "29": "agamaviyal-28", "30": "sastraviyal-encyclopedia", "31": "sutraviyal-encyclopedia", "32": "mantraviyal",
    "33": "tantraviyal", "34": "kalaiyiyal", "35": "kaviyaviyal", "36": "oviyaviyal",
    "37": "sirpaviyal", "38": "unaviyal", "39": "atmaviyal", "40": "brahmaviyal",
    "41": "sakthiyiyal", "42": "mukthiyiyal", "43": "isaiyiyal", "44": "nadakaviyal",
    "45": "narthanaviyal", "46": "itihasaviyal", "47": "puranaviyal", "48": "upadesaviyal",
    "49": "maruthuvayiyal", "50": "chintamaniyiyal", "51": "ilakkiyaviyal", "52": "ilakkanaviyal",
    "53": "thalapuranaviyal", "54": "moorthiyiyal", "55": "sanmargaviyal", "56": "poorvikaviyal",
    "57": "siddhanthaviyal", "58": "sengunthaviyal", "59": "keerthanaviyal", "60": "adheenaviyal",
    "61": "oliyiyal-nada", "62": "oliyiyal-jyoti",
    "63": "saivaviyal", "64": "vaishnavaviyal", "65": "kaumaraviyal", "66": "ganapathiyaviyal",
    "67": "sauraviyal", "68": "gurugnanaviyal", "69": "yagaviyal", "70": "sathakaviyal",
    "71": "vinniyal", "72": "kanithaviyal", "73": "agathiyiyal", "74": "manaiyiyal",
    "75": "theerthamiyal", "76": "virathamiyal", "77": "panpattiyal", "78": "boothaviyal",
    "79": "atchiyiyal",
}

COVER_FILES = {
    "A": "assets/covers/cover_gradeA.jpg", "B": "assets/covers/cover_gradeB.jpg", "C": "assets/covers/cover_gradeC.jpg",
    "1": "assets/covers/cover_grade1.jpg", "2": "assets/covers/cover_grade2.jpg", "3": "assets/covers/cover_grade3.jpg",
    "4": "assets/covers/cover_grade4.jpg", "5": "assets/covers/cover_grade5.jpg", "6": "assets/covers/cover_grade6.jpg",
    "7": "assets/covers/cover_grade7.jpg", "8": "assets/covers/cover_grade8_poruliyal.jpg",
    "9": "assets/covers/cover_grade9_inbaviyal.jpg", "10": "assets/covers/cover_grade10.jpg",
    "11": "assets/covers/cover_grade11.jpg", "12": "assets/covers/cover_grade12.jpg",
}
COVER_FILES.update({str(k): f"assets/covers/cover_book{k}.jpg" for k in range(13, 80)})

LEVEL_SLUGS = {
    1: "level-1-seeker", 2: "level-2-disciple", 3: "level-3-apprentice", 4: "level-4-practitioner",
    5: "level-5-master", 6: "level-6-scholar", 7: "level-7-fellow",
}

LEVEL_PALETTE = {
    1: {"ribbon": "#7C4A21", "tint": "#FBF6F1", "border": "#E3CEB9", "dot_border": "#7C4A21"},
    2: {"ribbon": "#1D4ED8", "tint": "#F4F8FF", "border": "#C7DCFE", "dot_border": "#1D4ED8"},
    3: {"ribbon": "#047857", "tint": "#F2FBF7", "border": "#B8EBD6", "dot_border": "#047857"},
    4: {"ribbon": "#0F766E", "tint": "#F0FDFA", "border": "#99D5CE", "dot_border": "#0F766E"},
    5: {"ribbon": "#3730A3", "tint": "#F5F6FF", "border": "#CFD4FE", "dot_border": "#3730A3"},
    6: {"ribbon": "#6D28D9", "tint": "#F8F5FF", "border": "#DFD4FE", "dot_border": "#6D28D9"},
    7: {"ribbon": "#FFFFFF", "tint": "#FFFFFF", "border": "#CBD5E1", "dot_border": "#94A3B8"},
}

MONOGRAPH_BG = {
    "UG": "linear-gradient(155deg, #0F172A 0%, #1E293B 100%)",
    "PG": "linear-gradient(155deg, #1E1B4B 0%, #312E81 100%)",
    "PhD": "linear-gradient(155deg, #4C0519 0%, #881337 100%)",
    "Research": "linear-gradient(155deg, #064E3B 0%, #0F766E 55%, #134E4A 100%)",
}


def e(s):
    return html.escape("" if s is None else str(s), quote=True)


_I18N_HI = {}
_I18N_TE = {}
for _fn in ("hi_core.json", "hi_books.json"):
    _p = DATA / "i18n" / _fn
    if _p.exists():
        _I18N_HI.update(json.loads(_p.read_text(encoding="utf-8")))
for _fn in ("te_core.json", "te_books.json"):
    _p = DATA / "i18n" / _fn
    if _p.exists():
        _I18N_TE.update(json.loads(_p.read_text(encoding="utf-8")))


def _lookup_i18n(table: dict, en_html: str) -> str:
    if en_html in table:
        return table[en_html]
    unesc = html.unescape(en_html)
    if unesc in table:
        return table[unesc]
    esc_amp = en_html.replace("&", "&amp;")
    if esc_amp in table:
        return table[esc_amp]
    return en_html


def bi(en_html: str, ta_html: str, hi_html: str = None, te_html: str = None) -> str:
    hi = hi_html if hi_html is not None else _lookup_i18n(_I18N_HI, en_html)
    te = te_html if te_html is not None else _lookup_i18n(_I18N_TE, en_html)
    return (
        f'<span class="t-en">{en_html}</span>'
        f'<span class="t-ta">{ta_html}</span>'
        f'<span class="t-hi">{hi}</span>'
        f'<span class="t-te">{te}</span>'
    )


def opt4(val: str, en_lbl: str, ta_lbl: str, hi_lbl: str, te_lbl: str, selected: bool = False) -> str:
    sel = " selected" if selected else ""
    return (
        f'<option value="{e(val)}"{sel} '
        f'data-label-en="{e(en_lbl)}" data-label-ta="{e(ta_lbl)}" '
        f'data-label-hi="{e(hi_lbl)}" data-label-te="{e(te_lbl)}">{e(en_lbl)}</option>'
    )


def write_page(rel_path: str, content: str):
    out = ROOT / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


def rel_root(rel_path: str) -> str:
    depth = len(Path(rel_path).parent.parts)
    return "." if depth == 0 else "/".join([".."] * depth)


def render_cover_visual(book: dict, r: str, large: bool = False) -> str:
    key = str(book["key"])
    short_en = (book.get("title_en") or "").split("—")[0].strip() or book["title_ta"]
    title_ta = book["title_ta"]
    en_img = ROOT / "assets" / "covers" / "en" / f"book_{key}_en.jpg"
    ta_img = ROOT / "assets" / "covers" / "ta" / f"book_{key}_ta.jpg"
    hi_img = ROOT / "assets" / "covers" / "hi" / f"book_{key}_hi.jpg"
    te_img = ROOT / "assets" / "covers" / "te" / f"book_{key}_te.jpg"
    if en_img.exists() and ta_img.exists():
        hi_tag = f'\n      <img class="t-hi" src="{r}/assets/covers/hi/book_{e(key)}_hi.jpg?v=12.0" alt="{e(short_en)}" loading="lazy">' if hi_img.exists() else f'\n      <img class="t-hi" src="{r}/assets/covers/en/book_{e(key)}_en.jpg?v=12.0" alt="{e(short_en)}" loading="lazy">'
        te_tag = f'\n      <img class="t-te" src="{r}/assets/covers/te/book_{e(key)}_te.jpg?v=12.0" alt="{e(short_en)}" loading="lazy">' if te_img.exists() else f'\n      <img class="t-te" src="{r}/assets/covers/en/book_{e(key)}_en.jpg?v=12.0" alt="{e(short_en)}" loading="lazy">'
        return f'''<span class="gkd-cover-dual">
      <img class="t-en" src="{r}/assets/covers/en/book_{e(key)}_en.jpg?v=12.0" alt="{e(short_en)}" loading="lazy">
      <img class="t-ta" src="{r}/assets/covers/ta/book_{e(key)}_ta.jpg?v=12.0" alt="{e(title_ta)}" loading="lazy">{hi_tag}{te_tag}
    </span>'''
    cov = COVER_FILES.get(key)
    if cov and (ROOT / cov).exists():
        return f'<span class="gkd-cover-dual"><img src="{r}/{cov}" alt="{e(short_en)}" loading="lazy"></span>'
    tier = book.get("tier", "UG")
    bg = MONOGRAPH_BG.get(tier, MONOGRAPH_BG["UG"])
    return f'''<div class="vwa-monograph-plate" style="background:{bg};">
      <div class="vwa-mono-tier">Book {e(key)}</div>
      <div class="vwa-mono-center">
        <div class="vwa-mono-ta">{bi(e(short_en), e(title_ta))}</div>
      </div>
      <div class="vwa-mono-foot">{bi("Duty. Dignity. Discipline. Divinity.", "கடமை. கண்ணியம். கட்டுப்பாடு. தெய்வீகம்.")}</div>
    </div>'''


def render_book_card(book: dict, level_by_book: dict, levels_map: dict, r: str) -> str:
    key = str(book["key"])
    slug = BOOK_SLUGS[key]
    lvl_num = level_by_book.get(key, 1)
    lvl = levels_map[lvl_num]
    pal = LEVEL_PALETTE[lvl_num]
    tags = [book.get("tier", ""), lvl["cert_id"], f"level-{lvl_num}"]
    short_en = (book.get("title_en") or "").split("—")[0].strip()
    desc_en = (book.get("title_en") or "").split("—")[1].strip() if "—" in (book.get("title_en") or "") else book.get("title_en", "")
    search_blob = f"{book['title_ta']} {book.get('title_en','')} {book.get('tier','')} {lvl['rank_en']} {lvl['color_name']} book {key}"
    dot_style = f"background:{pal['ribbon']};border:1px solid {pal['dot_border']};"
    return f'''<a class="vwa-book-card" href="{r}/books/{slug}/" aria-label="{e(short_en)} — {e(book['title_ta'])}" data-filter-tags="{e(','.join(tags))}" data-search-text="{e(search_blob)}">
      <div class="vwa-book-cover-wrap">{render_cover_visual(book, r, large=False)}</div>
      <div class="vwa-book-body">
        <div class="vwa-book-kicker">
          <span>{bi(f"Book {e(key)}", f"நூல் {e(key)}")}</span>
          <span style="display:inline-flex;align-items:center;gap:5px;"><span class="vwa-dot" style="{dot_style}"></span>{bi(f"L{lvl_num} {e(lvl['color_name'])}", f"நிலை {lvl_num}")}</span>
        </div>
        <div class="vwa-book-sub">{bi(e(desc_en), e(lvl['rank_ta'].split('(')[0].strip() + " · " + f"{book.get('chapters',7)} இயல்கள்"))}</div>
        <div class="vwa-book-foot">
          <span>{bi(f"{book.get('chapters',7)} Ch · {book.get('lessons',49)} Lessons", f"{book.get('chapters',7)} இயல் · {book.get('lessons',49)} பாடம்")}</span>
          <span class="vwa-open-arrow">{bi("Open →", "திற →")}</span>
        </div>
      </div>
    </a>'''


def render_shell(
    rel_path: str,
    title: str,
    description: str,
    active_nav: str,
    body_html: str,
    academy: dict,
    extra_head: str = "",
    extra_scripts: str = "",
    body_class: str = "vwa-site",
    hide_footer: bool = False,
) -> str:
    r = rel_root(rel_path)

    def nav_cls(k):
        return ' class="active"' if active_nav == k else ""

    levels_footer_items = []
    for l in academy["levels"]:
        ln_f = l["level"]
        en_lbl = f"Level {ln_f}: {e(l['rank_en'].replace('Vedic Wisdom ', ''))} ({e(l['color_name'])} · {e(l['duration_en'])})"
        ta_lbl = f"நிலை {ln_f}: {e(l['rank_ta'].split('(')[0].strip())} ({e(l['duration_ta'])})"
        levels_footer_items.append(f'<li><a href="{r}/levels/{LEVEL_SLUGS[ln_f]}/">{bi(en_lbl, ta_lbl)}</a></li>')
    levels_footer = "\n".join(levels_footer_items)

    footer_html = "" if hide_footer else f'''
  <footer class="vwa-footer no-print">
    <div class="vwa-container">
      <div class="vwa-footer-grid">
        <div>
          <div style="display:flex;align-items:center;gap:11px;margin-bottom:14px;">
            <img src="{r}/assets/logo.png" alt="Guru Kula Desam" style="width:32px;height:32px;border-radius:50%;border:1px solid rgba(255,255,255,0.2);">
            <div>
              <div style="font-family:var(--font-display);font-size:1.08rem;color:#FFF;font-weight:700;">{bi("Guru Kula Desam", "குரு குல தேசம்")}</div>
              <div style="font-size:0.74rem;color:#E8C266;font-weight:600;letter-spacing:0.04em;">{bi("Duty. Dignity. Discipline. Divinity.", "கடமை. கண்ணியம். கட்டுப்பாடு. தெய்வீகம்.")}</div>
            </div>
          </div>
          <p style="margin:0 0 14px;line-height:1.62;color:#B6C5DE;max-width:38ch;">
            {bi("Nurturing good habits, respect, discipline, and timeless Vedic clarity across every stage of life. Open for all to browse and learn; registration is optional for tracking progress.", "நல்லொழுக்கம், மரியாதை, கட்டுப்பாடு மற்றும் ஆழமான வேதத் தெளிவை வாழ்வின் அனைத்து நிலைகளிலும் வளர்க்கும் கழகம். அனைவரும் தடையின்றிப் படிக்கலாம்; முன்னேற்றத்தைப் பதிவு செய்ய விரும்பினால் மட்டும் கணக்கு தொடங்கலாம்.")}
          </p>
          <p style="margin:0;font-size:0.77rem;color:#E2E8F0;">
            {bi("Guru Kula Desam · Kovaipudur, Coimbatore, Tamil Nadu, India", "குரு குல தேசம் · கோவைப்புதூர், கோயம்புத்தூர், தமிழ்நாடு, இந்தியா")}
          </p>
        </div>
        <div>
          <h4>{bi("7-Level Path", "7-நிலை பயணம்")}</h4>
          <ul>{levels_footer}</ul>
        </div>
        <div>
          <h4>{bi("Online School", "இணையப் பள்ளி")}</h4>
          <ul>
            <li><a href="{r}/student/">{bi("Student Mode (Self-Study Hub)", "மாணவர் பிரிவு")}</a></li>
            <li><a href="{r}/courses/">{bi("Life, Healing & Family Counseling Courses", "வாழ்வியல், அக நலம் & குடும்ப ஆலோசனைப் பாடங்கள்")}</a></li>
            <li><a href="{r}/assessment/">{bi("Child & Learner Assessment", "மாணவர் திறன் மதிப்பீடு")}</a></li>
            <!-- GKD_FOOTER_NEW_LINKS_START -->
            <li><a href="{r}/thirukkural-classes/">{bi("Thirukkural Online Classes (Live &amp; Audio/Video)", "திருக்குறள் இணைய வகுப்புகள் (நேரலை &amp; ஒலி/காணொளி)", "तिरुक्कुरल ऑनलाइन कक्षाएं (लाइव व ऑडियो/वीडियो)", "తిరుక్కురళ్ ఆన్‌లైన్ తరగతులు (లైవ్ &amp; ఆడియో/వీడియో)")}</a></li>
            <li><a href="{r}/gurus/">{bi("18 Live AI Gurus (11 Rishis &amp; 7 Mathas)", "18 நேரலை AI குருக்கள் (11 ரிஷிகள் &amp; 7 மாதர்)", "18 लाइव AI गुरु (11 ऋषि एवं 7 मातर)", "18 లైవ్ AI గురువులు (11 ఋషులు &amp; 7 మాతలు)")}</a></li>
            <li><a href="{r}/sacred-lives/">{bi("108 Sacred Lives — Autobiographies &amp; Essence", "108 மகான்கள் தன்வரலாறு &amp; முழு நூல்சாரம்", "108 महापुरुष आत्मकथा एवं सम्पूर्ण सार", "108 మహనీయుల ఆత్మకథలు &amp; సంపూర్ణ సారం")}</a></li>
            <li><a href="{r}/puranas/">{bi("18 Mahapuranas &amp; Itihasas (965+ Stories)", "18 மகாபுராணங்கள் &amp; இதிகாசங்கள் (965+ கதைகள்)", "18 महापुराण एवं इतिहास (965+ कथाएँ)", "18 మహాపురాణాలు &amp; ఇతిహాసాలు (965+ కథలు)")}</a></li>
            <!-- GKD_FOOTER_NEW_LINKS_END -->
            <li><a href="{r}/books/">{bi("Sacred Textbook Library", "புனித பாடநூல் நூலகம்")}</a></li>
            <li><a href="{r}/boards/">{bi("Indian Boards School (Classes 1–12)", "இந்திய பள்ளி வாரியங்கள் (வகுப்பு 1–12)")}</a></li>
            <li><a href="{r}/videos/">{bi("Videos — Series & Playlists", "காணொளிகள் — தொடர்கள் & தொகுப்புகள்")}</a></li>
            <li><a href="{r}/audio/">{bi("Music — Devotional Albums & Audio", "இசை — பக்திப் பாடல்கள் & ஆடியோ")}</a></li>
            <li><a href="{r}/reader/?book=A&amp;ch=1&amp;view=book">{bi("Gurukulam Book & Web Reader", "குருகுல புத்தக & வலை வாசிப்பகம்")}</a></li>
          </ul>
        </div>
        <div>
          <h4>{bi("Account, Settings & Governance", "கணக்கு, அமைப்புகள் & நெறிமுறை")}</h4>
          <ul>
            <li><a href="{r}/settings/">{bi("Settings & Personalization", "அமைப்புகள் & தனிப்பயனாக்கம்")}</a></li>
            <li><a href="{r}/my-learning/">{bi("My Learning & Quizzes", "எனது கற்றல் & தேர்வுகள்")}</a></li>
            <li><a href="{r}/study-plan/">{bi("Custom Study Plan", "தனிப்பயன் பாடத்திட்டம்")}</a></li>
            <li><a href="{r}/enroll/">{bi("Optional Registration", "விருப்பப் பதிவு (சேர்க்கை)")}</a></li>
            <li><a href="{r}/about/">{bi("About Guru Kula Desam", "குரு குல தேசம் அறிக")}</a></li>
            <li><a href="{r}/contact/">{bi("Contact & Location", "தொடர்பு & முகவரி")}</a></li>
          </ul>
        </div>
      </div>
      <div class="vwa-footer-bottom">
        <span>{bi("☸ © Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "☸ © குரு குல தேசம் — கடமை. கண்ணியம். கட்டுப்பாடு. தெய்வீகம்.")}</span>
        <span>{bi("Languages: English · தமிழ் · हिन्दी · తెలుగు (All 4 Live)", "மொழிகள்: தமிழ் · ஆங்கிலம் · हिन्दी · తెలుగు (4 மொழிகளும்)", "भाषाएँ: हिन्दी · तमिल · अंग्रेज़ी · तेलुगु (सभी 4 लाइव)", "భాషలు: తెలుగు · తమిళం · ఇంగ్లీష్ · హిందీ (అన్నీ 4 అందుబాటులో)")}</span>
      </div>
    </div>
  </footer>'''

    return f'''<!DOCTYPE html>
<html lang="en" data-lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  <link rel="icon" type="image/png" href="{r}/assets/logo.png">
  <script>
    (function(){{
      try {{
        var p = new URLSearchParams(location.search).get("lang");
        var ok = (p === "ta" || p === "en" || p === "hi" || p === "te");
        var saved = localStorage.getItem("vwa_lang_v5");
        var l = ok ? p : ((saved === "ta" || saved === "en" || saved === "hi" || saved === "te") ? saved : "en");
        document.documentElement.dataset.lang = l;
        document.documentElement.lang = l;
        var sess = JSON.parse(localStorage.getItem("gkd_auth_session_v1") || "null");
        document.documentElement.dataset.role = (sess && sess.role) ? sess.role : "admin";
        var pr = JSON.parse(localStorage.getItem("gkd_user_prefs_v1") || "{{}}");
        if (pr.theme) document.documentElement.dataset.theme = pr.theme;
        if (pr.mandala) document.documentElement.dataset.mandala = pr.mandala;
        if (pr.tamilFont) document.documentElement.dataset.tamilFont = pr.tamilFont;
        if (pr.reducedMotion) document.documentElement.dataset.reducedMotion = "1";
        if (pr.fontScale) document.documentElement.style.fontSize = pr.fontScale + "%";
      }} catch(e) {{}}
    }})();
  </script>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;700;800;900&family=Inter:wght@400;500;600;700&family=Noto+Sans+Devanagari:wght@400;600;700&family=Noto+Serif+Devanagari:wght@700;800;900&family=Noto+Sans+Tamil:wght@400;500;600;700&family=Noto+Serif+Tamil:wght@600;700;800;900&family=Noto+Sans+Telugu:wght@400;600;700&family=Noto+Serif+Telugu:wght@700;800;900&family=Playfair+Display:wght@600;700&family=Tiro+Tamil:ital@0;1&display=swap" rel="stylesheet">
  {extra_head}
  <link rel="stylesheet" href="{r}/assets/css/editorial.css?v=27.0">
  <script type="application/ld+json">
  {{
    "@context": "https://schema.org",
    "@type": "Organization",
    "name": "Guru Kula Desam",
    "alternateName": "குரு குல தேசம்",
    "url": "https://gurukuladesam.org/",
    "logo": "https://gurukuladesam.org/assets/logo.png",
    "sameAs": [
      "https://www.youtube.com/channel/UCPqB1A_WzpLJec6q69BOO3Q",
      "https://www.youtube.com/@guru-kula-desam"
    ]
  }}
  </script>
</head>
<body class="{body_class}">
  <header class="vwa-header no-print">
    <div class="vwa-header-inner">
      <a class="vwa-brand" href="{r}/">
        <img src="{r}/assets/logo.png" alt="Guru Kula Desam — Duty. Dignity. Discipline. Divinity.">
        <div>
          <div class="vwa-brand-name">{bi("GURU KULA DESAM", "குரு குல தேசம்")}</div>
          <div class="vwa-brand-sub"><span class="vwa-motto-1">{bi("Duty.", "கடமை.")}</span> <span class="vwa-motto-2">{bi("Dignity.", "கண்ணியம்.")}</span> <span class="vwa-motto-3">{bi("Discipline.", "கட்டுப்பாடு.")}</span> <span class="vwa-motto-4">{bi("Divinity.", "தெய்வீகம்.", "दिव्यता.", "దివ్యత్వం.")}</span></div>
        </div>
      </a>
      <nav class="vwa-nav" aria-label="Primary Navigation">
        <!-- 1. ACADEMICS HOVER MEGA MENU (Deep Hierarchical Tree · Zero Promo Card) -->
        <div class="vwa-mega-item mega-align-left">
          <a href="{r}/levels/" class="vwa-mega-trigger{" active" if active_nav in ("levels", "classroom", "boards") else ""}">
            {bi("Academics", "கல்வி")}
          </a>
          <div class="vwa-mega-panel">
            <div class="vwa-mega-grid cols-3">
              <div class="vwa-mega-col">
                <h5>☸ {bi("Vedic Gurukulam Path", "வேத குருகுலப் பாதை")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/levels/">{bi("Foundation Stages", "அடிப்படை நிலைகள்")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/levels/level-1-seeker/">{bi("Level 1 — Seeker (Pre-KG to Gr 2)", "நிலை 1 — ஆர்வலர் (அடித்தளம்)")}</a>
                    <a href="{r}/levels/level-2-disciple/">{bi("Level 2 — Disciple (Karma & Bhakti)", "நிலை 2 — மாணவர் (கன்மம் & பக்தி)")}</a>
                  </div>
                </div>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/levels/level-3-apprentice/">{bi("Intermediate & Higher Mastery", "இடைநிலை & உயர் தேர்ச்சி")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/levels/level-3-apprentice/">{bi("Level 3 — Apprentice (Yoga & Calm)", "நிலை 3 — பயிற்சியாளர் (யோகம்)")}</a>
                    <a href="{r}/levels/level-4-practitioner/">{bi("Level 4 — Practitioner (Scripture)", "நிலை 4 — சாதகர் (சாத்திரம்)")}</a>
                    <a href="{r}/levels/level-5-master/">{bi("Level 5 — Master (Vedanta)", "நிலை 5 — அறிஞர் (வேதாந்தம்)")}</a>
                    <a href="{r}/levels/level-6-scholar/">{bi("Level 6 & 7 — Scholar & Fellow", "நிலை 6 & 7 — புலவர் & பேரறிஞர்")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>🏫 {bi("Indian School Boards", "இந்தியப் பள்ளி வாரியங்கள்")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/boards/">{bi("National Boards (Classes 1–12)", "தேசிய வாரியங்கள் (வகுப்பு 1–12)")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/boards/?board=cbse&amp;class=10">{bi("CBSE / NCERT Textbooks", "சி.பி.எஸ்.இ / NCERT பாடநூல்கள்")}</a>
                    <a href="{r}/boards/?board=icse&amp;class=10">{bi("ICSE / ISC (CISCE)", "ஐ.சி.எஸ்.இ / ஐ.எஸ்.சி (CISCE)")}</a>
                    <a href="{r}/boards/?board=nios&amp;class=10">{bi("NIOS & International Bridge", "NIOS & திறந்தநிலை கல்வி")}</a>
                  </div>
                </div>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/boards/?board=tn_samacheer&amp;class=10">{bi("State Boards", "மாநில வாரியங்கள்")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/boards/?board=tn_samacheer&amp;class=10">{bi("Tamil Nadu Samacheer Kalvi", "தமிழ்நாடு சமச்சீர் கல்வி")}</a>
                    <a href="{r}/boards/?board=south_states&amp;class=10">{bi("South Indian State Boards", "தென்னிந்திய மாநில வாரியங்கள்")}</a>
                    <a href="{r}/boards/?board=pan_india&amp;class=10">{bi("Pan-India State Boards", "பிற இந்திய மாநில வாரியங்கள்")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>✦ {bi("Learning Portals & Live Classes", "வகுப்புகள் & கற்றல் பகுதிகள்")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/classroom/">{bi("Guided Sessions", "வழிகாட்டப்பட்ட வகுப்புகள்")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/classroom/">{bi("Classes & Live Q&A Circles", "வகுப்புகள் & நேரலை கேள்வி–பதில்")}</a>
                    <a href="{r}/thirukkural-classes/">{bi("Thirukkural Online Classes (Live + Audio/Video)", "திருக்குறள் இணைய வகுப்புகள் (நேரலை + ஒலி/காணொளி)")}</a>
                    <a href="{r}/assessment/">{bi("Learner Placement Guide", "மாணவர் திறன் வழிகாட்டி")}</a>
                    <a href="{r}/study-plan/">{bi("Personal Study Plan", "தனிப்பயன் பாடத்திட்டம்")}</a>
                  </div>
                </div>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/school/">{bi("Academic Divisions", "கல்விப் பிரிவுகள்")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/school/">{bi("School Division", "பள்ளிப் பிரிவு")}</a>
                    <a href="{r}/college/">{bi("College Division", "கல்லூரிப் பிரிவு")}</a>
                    <a href="{r}/university/">{bi("University & Research", "பல்கலை & ஆராய்ச்சிப் பிரிவு")}</a>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- GKD_AI_GURUS_MEGA_START -->
        <!-- AI GURUS & RESEARCH HOVER MEGA MENU -->
        <div class="vwa-mega-item">
          <a href="{r}/gurus/" class="vwa-mega-trigger{" active" if active_nav in ("gurus", "notebooks", "comparative") else ""}">
            {bi("AI Gurus", "AI குருக்கள்", "AI गुरु", "AI గురువులు")}
          </a>
          <div class="vwa-mega-panel">
            <div class="vwa-mega-grid cols-3">
              <div class="vwa-mega-col">
                <h5>🧘 {bi("18 Live AI Subject Gurus", "18 நேரலை AI குருக்கள்", "18 लाइव AI विषय गुरु", "18 లైవ్ AI సబ్జెక్ట్ గురువులు")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/gurus/">{bi("Chat Live With All 18 Gurus (Free)", "18 குருக்களுடன் நேரடி உரையாடல்", "सभी 18 गुरुओं से निःशुल्क संवाद", "18 గురువులతో ఉచిత లైవ్ చాట్")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/gurus/?mind=intelligent">{bi("11 Rishis — Math, Physics, Chem, CS, Tamil", "11 ரிஷிகள் — கணிதம், அறிவியல், தமிழ்", "11 ऋषि — गणित, विज्ञान, तर्क, व्याकरण", "11 ఋషులు — గణితం, విజ్ఞానం, వ్యాకరణం")}</a>
                    <a href="{r}/gurus/?mind=emotional">{bi("7 Mathas — Languages, Biology, Calm &amp; Vedanta", "7 மாதர் — மொழிகள், உயிரியல், மன அமைதி", "7 मातर — भाषा, जीवविज्ञान, मनोशांति, वेदांत", "7 మాతలు — భాషలు, జీవశాస్త్రం, వేదాంతం")}</a>
                    <a href="{r}/gurus/?guru=matha-samundi">{bi("Exam Calm &amp; Confidence (Annai Samundi)", "தேர்வு அமைதி (அன்னை சாமுண்டி)", "परीक्षा शांति (अन्नै चामुंडी)", "పరీక్షా ప్రశాంతత (అన్నై చాముండి)")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>🏫 {bi("Indian Boards · Classes 1–12", "இந்தியப் பள்ளி வாரியங்கள் · 1–12", "भारतीय विद्यालय बोर्ड · कक्षा 1–12", "భారతీయ బోర్డులు · 1–12 తరగతులు")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/boards/">{bi("Chapter-by-Chapter Board Gurus", "இயல் வாரியான பள்ளி குருக்கள்", "अध्याय-वार बोर्ड विषय गुरु", "అధ్యాయాల వారీ బోర్డ్ గురువులు")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/boards/?board=cbse&amp;class=10">{bi("CBSE / NCERT (Classes 1–12)", "CBSE / NCERT (வகுப்பு 1–12)", "CBSE / NCERT (कक्षा 1–12)", "CBSE / NCERT (1–12 తరగతులు)")}</a>
                    <a href="{r}/boards/?board=tn_samacheer&amp;class=10">{bi("Tamil Nadu Samacheer Kalvi", "தமிழ்நாடு சமச்சீர் கல்வி", "तमिलनाडु समचीर कल्वी", "తమిళనాడు సమచీర్ కల్వి")}</a>
                    <a href="{r}/boards/?board=icse&amp;class=10">{bi("ICSE / ISC, NIOS &amp; State Boards", "ICSE / ISC, NIOS &amp; மாநில வாரியங்கள்", "ICSE / ISC, NIOS एवं राज्य बोर्ड", "ICSE / ISC, NIOS &amp; రాష్ట్ర బోర్డులు")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>📜 {bi("Sacred Epics &amp; Archives", "புனித இதிகாசங்கள் &amp; தொகுப்புகள்", "पावन ग्रंथ एवं अभिलेखागार", "పవిత్ర గ్రంథాలు &amp; ఆర్కైవ్స్")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/sacred-lives/">{bi("108 Sacred Lives &amp; Biographies (Rishis, Siddhars, Mathas, Manus)", "108 மகான்கள், ரிஷிகள், சித்தர்கள், மடங்கள் &amp; மனுக்கள்", "108 महापुरुष, ऋषि, सिद्धर, मठ व मनु आत्मकथाएँ", "108 మహనీయులు, ఋషులు, సిద్ధులు, మఠాలు &amp; మనువులు")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/puranas/">{bi("18 Mahapuranas &amp; Itihasas (24 Epics)", "18 மகாபுராணங்கள் &amp; இதிகாசங்கள் (24 நூல்கள்)", "18 महापुराण एवं इतिहास (24 ग्रंथ)", "18 మహాపురాణాలు &amp; ఇతిహాసాలు (24 గ్రంథాలు)")}</a>
                    <a href="{r}/books/vedic-wisdom-series-1/">{bi("Vedic Wisdom Series 1–12 (New Books)", "வேத ஞானத் தொடர் 1–12 (புதிய நூல்கள்)", "वैदिक ज्ञान शृंखला 1–12 (नई पुस्तकें)", "వేద జ్ఞాన శ్రేణి 1–12 (కొత్త పుస్తకాలు)")}</a>
                    <a href="{r}/books/dhammapada-way-of-buddha/">{bi("The Dhammapada — Way of Buddha", "தம்மபதம் — புத்தரின் அறவழி", "धम्मपद — बुद्ध का मार्ग", "ధమ్మపదం — బుద్ధుని మార్గం")}</a>
                    <a href="{r}/comparative/">{bi("Comparative Metaphysics &amp; Star-Lineage", "ஒப்பீட்டு நுண்பொருளியல் &amp; விண்மீன் ஆய்வு", "तुलनात्मक पराभौतिकी एवं नक्षत्र-चेतना", "తులనాత్మక పరాభౌతిక &amp; నక్షత్ర చైతన్యం")}</a>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <!-- GKD_AI_GURUS_MEGA_END -->

        <!-- 2. LIBRARY HOVER MEGA MENU (Deep 4-Column Hierarchical Tree) -->
        <div class="vwa-mega-item">
          <a href="{r}/books/" class="vwa-mega-trigger{" active" if active_nav == "books" else ""}">
            {bi("Library", "நூலகம்")}
          </a>
          <div class="vwa-mega-panel">
            <div class="vwa-mega-grid cols-4">
              <div class="vwa-mega-col">
                <h5>📚 {bi("Browse by Class & Level", "வகுப்பு & நிலை வாரியாக")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/books/?filter=foundation">{bi("School & Foundation", "அடிப்படை & பள்ளி நிலை")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/books/?level=1">{bi("Level 1 · Pre-School & Primary", "நிலை 1 · மழலையர் & தொடக்கம்")}</a>
                    <a href="{r}/books/?level=2">{bi("Level 2 · Primary Character", "நிலை 2 · நற்பண்பு & பக்தி")}</a>
                    <a href="{r}/books/?level=3">{bi("Level 3 · Middle School Yoga", "நிலை 3 · இடைநிலை யோகம்")}</a>
                    <a href="{r}/books/?level=4">{bi("Level 4 · High School Dharma", "நிலை 4 · மேல்நிலை அறநெறி")}</a>
                  </div>
                </div>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/books/?filter=mastery">{bi("Higher & Research", "உயர்நிலை & ஆராய்ச்சி")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/books/?level=5">{bi("Level 5 · Undergraduate", "நிலை 5 · இளங்கலை")}</a>
                    <a href="{r}/books/?level=6">{bi("Level 6 · Postgraduate", "நிலை 6 · முதுகலை")}</a>
                    <a href="{r}/books/?level=7">{bi("Level 7 · Fellowship", "நிலை 7 · ஆய்வியல் நிறைஞர்")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>📖 {bi("Study Modes & Formats", "வாசிப்பு & கற்றல் முறைகள்")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/reader/?book=A&amp;ch=1&amp;view=book">{bi("Interactive Readers", "நேரடி வாசிப்பு முறைகள்")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/reader/?book=A&amp;ch=1&amp;view=book">{bi("Book Reader (Flipbook)", "புத்தக வாசிப்பு (பக்கத் திருப்பு)")}</a>
                    <a href="{r}/reader/?book=A&amp;ch=1&amp;view=web">{bi("Web Reader", "வலை வாசிப்பு")}</a>
                  </div>
                </div>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/reader/?book=A&amp;ch=1&amp;view=video">{bi("Audio & Video Tutorials", "ஒலி & காணொளி வகுப்புகள்", "ऑडियो एवं वीडियो कक्षाएँ", "ఆడియో & వీడియో పాఠాలు")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/reader/?book=A&amp;ch=1&amp;view=video">{bi("Video Tutorials", "காணொளி வகுப்புகள்")}</a>
                    <a href="{r}/reader/?book=A&amp;ch=1&amp;view=audio">{bi("Audio Tutorials", "ஒலி வகுப்புகள்")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>✦ {bi("Core Root Texts", "அடிப்படை மூல நூல்கள்")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/books/anbiyal/">{bi("Character & Devotion", "அன்பு, பண்பு & பக்தி")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/books/anbiyal/">{bi("Vedic Alphabets (Anbiyal)", "வேத எழுத்துகள்")}</a>
                    <a href="{r}/books/panbiyal/">{bi("Character & Virtue (Panbiyal)", "பண்பியல்")}</a>
                    <a href="{r}/books/bhakthiyiyal/">{bi("Science of Devotion (Bhakthiyiyal)", "பக்தியியல்")}</a>
                  </div>
                </div>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/books/thanmaviyal/">{bi("Dharma, Yoga & Wisdom", "அறம், யோகம் & ஞானம்")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/books/thanmaviyal/">{bi("Science of Dharma (Thanmaviyal)", "தன்மவியல்")}</a>
                    <a href="{r}/books/yogaviyal/">{bi("Science of Yoga (Yogaviyal)", "யோகவியல்")}</a>
                    <a href="{r}/books/gnanaviyal/">{bi("Science of Wisdom (Gnanaviyal)", "ஞானவியல்")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>☸ {bi("Classical & Research Volumes", "மரபியல் & ஆராய்ச்சி நூல்கள்")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/books/?filter=Research">{bi("Agamas, Arts & Sciences", "ஆகமம், கலை & அறிவியல்")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/books/agamaviyal-28/">{bi("Agamaviyal (28 Agamas)", "ஆகமவியல் (28 ஆகமங்கள்)")}</a>
                    <a href="{r}/books/isaiyiyal/">{bi("Isaiyiyal (Music & Yal)", "இசையியல் & யாழ் நூல்")}</a>
                    <a href="{r}/books/maruthuvayiyal/">{bi("Maruthuvayiyal (Ayurveda)", "மருத்துவயியல்")}</a>
                  </div>
                </div>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/books/siddhanthaviyal/">{bi("Rare Tamil & Vedic Heritage", "அரிய தமிழ் & வேத மரபு")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/books/siddhanthaviyal/">{bi("Siddhanthaviyal (Saiva Siddhanta)", "சித்தாந்தவியல்")}</a>
                    <a href="{r}/books/gurugnanaviyal/">{bi("Gurugnanaviyal & Upadesaviyal", "குருஞானவியல் & உபதேசவியல்")}</a>
                    <!-- GKD_LIB_NEW_ARCHIVES_START -->
                    <a href="{r}/sacred-lives/">{bi("108 Sacred Lives Encyclopedia (Books 99–206)", "108 மகான்கள் தன்வரலாறு &amp; நூல்சாரம் (99–206)", "108 महापुरुष आत्मकथा विश्वकोश (99–206)", "108 మహనీయుల ఆత్మకథా విశ్వకోశం (99–206)")}</a>
                    <a href="{r}/puranas/">{bi("18 Mahapuranas &amp; Itihasas (965+ Stories)", "18 மகாபுராணங்கள் &amp; இதிகாசங்கள் (965+ கதைகள்)", "18 महापुराण एवं इतिहास (965+ कथाएँ)", "18 మహాపురాణాలు &amp; ఇతిహాసాలు (965+ కథలు)")}</a>
                    <a href="{r}/books/vedic-wisdom-series-1/">{bi("Vedic Wisdom Series 1–12", "வேத ஞானத் தொடர் 1–12", "वैदिक ज्ञान शृंखला 1–12", "వేద జ్ఞాన శ్రేణి 1–12")}</a>
                    <a href="{r}/books/?collection=vedic-wisdom">{bi("🪷 Vedic Wisdom Books (Wooden Shelves)", "🪷 வேத ஞான நூல்கள் (மர அலமாரிகள்)", "🪷 वैदिक ज्ञान पुस्तकें", "🪷 వేద జ్ఞాన పుస్తకాలు")}</a>
                    <a href="{r}/books/?collection=indian-boards">{bi("🏫 Indian Board Academic Books", "🏫 இந்தியப் பள்ளி வாரியப் பாடநூல்கள்", "🏫 भारतीय बोर्ड पाठ्यपुस्तकें", "🏫 భారతీయ బోర్డ్ పాఠ్యపుస్తకాలు")}</a>
                    <a href="{r}/books/?collection=religious-sacred">{bi("🛕 Religious &amp; Sacred Books", "🛕 சமய &amp; புனிதப் பெருநூல்கள்", "🛕 धार्मिक एवं पावन ग्रंथ", "🛕 ధార్మిక &amp; పవిత్ర గ్రంథాలు")}</a>
                    <a href="{r}/roles/">{bi("☸ 7 Role Views &amp; Progress Hubs", "☸ 7 பங்கு முன்னேற்ற மையங்கள்", "☸ 7 भूमिका प्रगति हब", "☸ 7 పాత్రల పురోగతి కేంద్రాలు")}</a>
                    <!-- GKD_LIB_NEW_ARCHIVES_END -->
                    <a href="{r}/books/?filter=Research">{bi("Browse Research Volumes", "ஆராய்ச்சி நூல்களைக் காண்க")}</a>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 3. COUNSELING HOVER MEGA MENU (Deep 4-Column Hierarchical Tree · Zero Promo Card) -->
        <div class="vwa-mega-item">
          <a href="{r}/courses/" class="vwa-mega-trigger{" active" if active_nav == "courses" else ""}">
            {bi("Counseling", "வழித்துணை")}
          </a>
          <div class="vwa-mega-panel">
            <div class="vwa-mega-grid cols-4">
              <div class="vwa-mega-col">
                <h5>🎓 {bi("Student & Youth Guidance", "மாணவர் & இளைஞர் வழித்துணை")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/courses/?track=student">{bi("Study & Concentration", "படிப்பு & மன ஒருமைப்பாடு")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/courses/">{bi("Focus & Deep Memory", "ஆழ்ந்த கவனமும் நினைவாற்றலும்")}</a>
                    <a href="{r}/courses/">{bi("Exam Calm & Confidence", "தேர்வு அமைதி & தன்னம்பிக்கை")}</a>
                    <a href="{r}/courses/">{bi("Daily Student Routine", "மாணவர் அன்றாட ஒழுக்கம்")}</a>
                  </div>
                </div>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/courses/?track=youth">{bi("Youth Strength", "இளைஞர் மன உறுதி")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/courses/">{bi("Screen & Digital Balance", "திரை & இணையச் சமநிலை")}</a>
                    <a href="{r}/courses/">{bi("Inner Clarity & Peer Strength", "அகத் தெளிவு & நன்னடத்தை")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>🏠 {bi("Family & Householder Harmony", "குடும்பம் & இல்லற அமைதி")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/courses/?track=family">{bi("Marriage & Loving Home", "இல்லறம் & குடும்ப ஒற்றுமை")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/courses/">{bi("Respect & Mutual Understanding", "மரியாதையும் புரிதலும்")}</a>
                    <a href="{r}/courses/">{bi("Calm Home Communication", "அமைதியான குடும்ப உரையாடல்")}</a>
                    <a href="{r}/courses/">{bi("Caring for Elders & Family", "பெரியோரைப் போற்றும் வாழ்வு")}</a>
                  </div>
                </div>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/parent/">{bi("Parenting", "பெற்றோர் வழித்துணை")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/parent/">{bi("Gentle Guidance for Children", "குழந்தைகளுக்கான அன்பு வழிகாட்டல்")}</a>
                    <a href="{r}/courses/">{bi("Supporting Teens With Patience", "இளையோருடன் பொறுமையான அணுகுமுறை")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>🪷 {bi("Inner Resilience & Habits", "அக உறுதி & நற்பழக்க மீட்பு")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/courses/?track=resilience">{bi("Emotional Steadiness", "உணர்ச்சி சமநிலை")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/courses/">{bi("Overcoming Anger & Reactivity", "கோபம் & உணர்ச்சிவசம் வெல்லல்")}</a>
                    <a href="{r}/courses/">{bi("Healing Fear, Anxiety & Grief", "பயம், கவலை & துயர அமைதி")}</a>
                    <a href="{r}/courses/">{bi("Loneliness & Quiet Peace", "தனிமையிலிருந்து அக அமைதி")}</a>
                  </div>
                </div>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/courses/?track=recovery">{bi("Habit Healing & Renewal", "நற்பழக்க மீளாக்கம்")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/courses/">{bi("Stepping Away From Distractions", "தீய பழக்கங்களிலிருந்து விடுபடுதல்")}</a>
                    <a href="{r}/courses/">{bi("Steady Daily Renewal", "நிலையான அன்றாட மீட்பு")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>☸ {bi("Dharmic Work & Clarity", "அறவழிப் பணி & தெளிவு")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/courses/?track=work">{bi("Work & Leadership", "பணி & தலைமைப்பண்பு")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/courses/">{bi("Honest Career & Livelihood", "நேர்மையான தொழில் & வாழ்வாதாரம்")}</a>
                    <a href="{r}/courses/">{bi("Calm Leadership & Duty", "அமைதியான தலைமை & கடமை")}</a>
                    <a href="{r}/courses/">{bi("Overcoming Burnout", "பணிச்சோர்வு நீக்கும் நெறி")}</a>
                  </div>
                </div>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/sanctuary/">{bi("Inner Sanctuary (Daily Soul Tools)", "அக அமைதி (தினசரி ஆன்மப் பயிற்சி)")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/sanctuary/?tab=calm">{bi("60-Second Calm Reset", "60-விநாடி அமைதி மீட்பு")}</a>
                    <a href="{r}/sanctuary/?tab=mirror">{bi("Evening Conscience Mirror", "அந்திக் கண்ணாடி (தனிப்பட்ட பதிவு)")}</a>
                    <a href="{r}/sanctuary/?tab=dilemma">{bi("Dharma Dilemma Companion", "தர்ம சங்கட வழிகாட்டி")}</a>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 4. MEDIA HOVER MEGA MENU (Deep 3-Column Hierarchical Tree) -->
        <div class="vwa-mega-item">
          <a href="{r}/videos/" class="vwa-mega-trigger{" active" if active_nav in ("videos", "audio") else ""}">
            {bi("Media", "காணொளி")}
          </a>
          <div class="vwa-mega-panel">
            <div class="vwa-mega-grid cols-3">
              <div class="vwa-mega-col">
                <h5>🎬 {bi("Video Theater", "காணொளி அரங்கம்")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/videos/">{bi("Sacred & Heritage Series", "பக்தி & மரபுத் தொடர்கள்")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/videos/">{bi("Thala Varalaru (Temple Histories)", "தல வரலாறு (ஆலயப் பெருமைகள்)")}</a>
                    <a href="{r}/videos/">{bi("Thirukkural & Purana Stories", "திருக்குறள் & புராணக் கதைகள்")}</a>
                    <a href="{r}/reader/?book=A&amp;ch=1&amp;view=video">{bi("Animated Classroom Lessons", "அனிமேஷன் வகுப்பறைப் பாடங்கள்")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>♪ {bi("Sacred Music Sanctuary", "பக்தி இசை ஆலயம்")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/audio/">{bi("Devotional & Study Audio", "பக்தி & கற்றல் ஒலி")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/audio/">{bi("Devotional Music Albums", "பக்தி இசை ஆல்பங்கள்")}</a>
                    <a href="{r}/audio/">{bi("Continuous Listening Sanctuary", "தடையற்ற இசை ஆலயம்")}</a>
                    <a href="{r}/reader/?book=A&amp;ch=1&amp;view=audio">{bi("Audio Textbook Narration", "பாடநூல் ஒலி வகுப்புகள்")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>✦ {bi("Visual & Print Study", "காட்சி & அச்சு வாசிப்பு")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/books/">{bi("Visual Editions", "காட்சிப் பதிப்புகள்")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/books/panbiyal/">{bi("Illuminated Scroll Atlases", "காட்சி ஓலைச்சுவடி வரைபடங்கள்")}</a>
                    <a href="{r}/reader/?book=A&amp;ch=1&amp;view=book">{bi("Full-Screen Flipbook Reader", "முழுத்திரை புத்தக வாசிப்பு")}</a>
                    <a href="{r}/pdf/">{bi("Color & Clean Print PDFs", "வண்ணம் & தூய அச்சு PDF")}</a>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 5. ADMISSIONS & 7 ROLE PORTALS HOVER MEGA MENU (Deep 3-Column Hierarchical Tree · Zero Promo Card) -->
        <div class="vwa-mega-item mega-align-right">
          <a href="{r}/enroll/" class="vwa-mega-trigger{" active" if active_nav in ("enroll", "assessment", "study-plan", "student", "parent", "teacher", "reader-hub", "researcher", "seeker", "counselor", "roles") else ""}">
            {bi("Admissions", "சேர்க்கை")}
          </a>
          <div class="vwa-mega-panel">
            <div class="vwa-mega-grid cols-3">
              <div class="vwa-mega-col">
                <h5>✦ {bi("Begin Your Study Path", "கல்விப் பயணத் தொடக்கம்")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/enroll/">{bi("Start & Placement", "சேர்க்கை & திறன் அறிதல்")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/enroll/">{bi("Join Guru Kula Desam", "குரு குல தேசத்தில் இணைக")}</a>
                    <a href="{r}/assessment/">{bi("Learner Placement Guide", "மாணவர் திறன் வழிகாட்டி")}</a>
                    <a href="{r}/study-plan/">{bi("Personal Study Plan", "தனிப்பயன் பாடத்திட்டம்")}</a>
                    <a href="{r}/roles/">{bi("All 7 Role Progress Hubs", "7 பங்கு முன்னேற்ற மையங்கள்")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>☸ {bi("7 Role Progress Hubs", "7 பங்கு முன்னேற்றப் பகுதிகள்")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/roles/">{bi("Choose Your Role & Track Progress", "உங்கள் பங்கைத் தேர்ந்து முன்னேற்றம் காண்க")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/student/">{bi("1. Student Hub (K-12 & Boards)", "1. மாணவர் மையம்")}</a>
                    <a href="{r}/reader-hub/">{bi("2. Book Reader Hub (Library & Shelves)", "2. நூல் வாசகர் மையம்")}</a>
                    <a href="{r}/researcher/">{bi("3. Researcher Hub (Primary Texts & Citations)", "3. ஆராய்ச்சியாளர் மையம்")}</a>
                    <a href="{r}/seeker/">{bi("4. Spiritual Seeker (Sadhaka & Parayana)", "4. ஆன்ம சாதகர் மையம்")}</a>
                    <a href="{r}/teacher/">{bi("5. Teacher / Acharya Studio", "5. ஆசிரியர் / ஆசாரியர் மையம்")}</a>
                    <a href="{r}/parent/">{bi("6. Parent / Guardian Console", "6. பெற்றோர் குடும்ப மையம்")}</a>
                    <a href="{r}/counselor/">{bi("7. Counselor / Life Guide Hub", "7. வாழ்வியல் ஆலோசகர் மையம்")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>★ {bi("Progress & Continuity", "முன்னேற்றம் & தொடர்ச்சி")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/my-learning/">{bi("Your Learning Record", "உங்கள் கற்றல் பதிவு")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/my-learning/">{bi("My Learning & Reading Progress", "எனது கற்றல் & வாசிப்பு முன்னேற்றம்")}</a>
                    <a href="{r}/classroom/">{bi("Live Q&A Schedule", "நேரலை கேள்வி–பதில் அட்டவணை")}</a>
                    <a href="{r}/settings/">{bi("Display & Language Settings", "மொழி & தோற்ற அமைப்புகள்")}</a>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- GKD_ABOUT_CONTACT_MEGA_START -->
        <!-- 6. UNIFIED ABOUT & CONTACT HOVER MEGA MENU (Merged · 3-Column Tree) -->
        <div class="vwa-mega-item mega-align-right">
          <a href="{r}/about/" class="vwa-mega-trigger{" active" if active_nav in ("about", "contact", "settings") else ""}">
            {bi("About & Contact", "அறிக & தொடர்பு")}
          </a>
          <div class="vwa-mega-panel">
            <div class="vwa-mega-grid cols-3">
              <div class="vwa-mega-col">
                <h5>🏛 {bi("Who We Are & The People", "நாம் யார் & வழிகாட்டிகள்")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/about/#our-story">{bi("Origin & Dedication", "தோற்றமும் அர்ப்பணிப்பும்")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/about/#our-story">{bi("Our Dedication & Story", "எமது பணி & நோக்கம்")}</a>
                    <a href="{r}/about/#our-story">{bi("Duty · Dignity · Discipline · Divinity", "கடமை · கண்ணியம் · கட்டுப்பாடு · தெய்வீகம்")}</a>
                    <a href="{r}/about/#our-people">{bi("Nagarajan Balasubramanian & Family", "நாகராஜன் பாலசுப்பிரமணியன் & குடும்பம்")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>📍 {bi("Location & Direct Phone", "இடம் & நேரடித் தொடர்பு")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/contact/#location">{bi("Guru Kula Desam · Coimbatore", "குரு குல தேசம் · கோயம்புத்தூர்")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/contact/#location">{bi("32, SSS Jaya Enclave, Kovaipudur", "32, SSS Jaya Enclave, கோவைப்புதூர்")}</a>
                    <a href="{r}/contact/#location">{bi("Interactive Google Map", "Google வரைபடம்")}</a>
                    <a href="tel:+918675807688">{bi("Phone: +91 86758 07688", "தொலைபேசி: +91 86758 07688")}</a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>✉ {bi("Inquiry Form & Official Desks", "விசாரணைப் படிவம் & மின்னஞ்சல்கள்")}</h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{r}/contact/#inquiry-form">{bi("Write Directly To Us", "எங்களுக்கு நேரடியாக எழுதுங்கள்")}</a>
                  <div class="vwa-mega-branch">
                    <a href="{r}/contact/?topic=inquiry#inquiry-form">{bi("General Inquiry & Admissions", "பொது விசாரணை & சேர்க்கை")}</a>
                    <a href="{r}/contact/?topic=support#inquiry-form">{bi("Learner & Technical Support", "மாணவர் & தொழில்நுட்ப உதவி")}</a>
                    <a href="mailto:inquiry@gurukuladesam.org">inquiry@gurukuladesam.org</a>
                    <a href="mailto:support@gurukuladesam.org">support@gurukuladesam.org</a>
                    <a href="mailto:help@gurukuladesam.org">help@gurukuladesam.org</a>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        <!-- GKD_ABOUT_CONTACT_MEGA_END -->
      </nav>
      <div class="vwa-header-actions">
        <div id="gkdAuthHeaderSlot"></div>
      </div>
      <button id="vwaMenuBtn" class="vwa-menu-btn" aria-label="Menu" aria-expanded="false">☰</button>
    </div>
    <div id="vwaMobileDrawer" class="vwa-mobile-drawer">
      <!-- GKD_MOBILE_NEW_LINKS_START -->
      <a href="{r}/roles/">{bi("7 Roles — Progress Hubs &amp; Library Views", "7 பங்குகள் — முன்னேற்ற மையங்கள்", "7 भूमिकाएँ — प्रगति हब एवं पुस्तकालय", "7 పాత్రలు — పురోగతి కేంద్రాలు")}</a>
      <a href="{r}/gurus/">{bi("AI Gurus — 18 Live Subject Teachers (Free)", "AI குருக்கள் — 18 நேரலை பாட ஆசிரியர்கள்", "AI गुरु — 18 लाइव विषय गुरु (निःशुल्क)", "AI గురువులు — 18 లైవ్ సబ్జెక్ట్ గురువులు")}</a>
      <a href="{r}/puranas/">{bi("18 Mahapuranas &amp; Itihasas — 965+ Full Stories", "18 மகாபுராணங்கள் &amp; இதிகாசங்கள் — 965+ கதைகள்", "18 महापुराण एवं इतिहास — 965+ पूर्ण कथाएँ", "18 మహాపురాణాలు &amp; ఇతిహాసాలు — 965+ కథలు")}</a>
      <!-- GKD_MOBILE_NEW_LINKS_END -->
      <a href="{r}/levels/">{bi("Academics — Vedic Gurukulam Path", "கல்வி — வேத குருகுலப் பாதை")}</a>
      <a href="{r}/boards/">{bi("Academics — Indian School Boards", "கல்வி — இந்தியப் பள்ளி வாரியங்கள்")}</a>
      <a href="{r}/books/">{bi("Library — Horizontal Shelves (Vedic · Boards · Religious)", "நூலகம் — மர அலமாரிகள் (வேதம் · பள்ளி · சமயம்)", "पुस्तकालय — अलमारियाँ (वैदिक · बोर्ड · धार्मिक)", "గ్రంథాలయం — అరలు (వేద · బోర్డ్ · ధార్మిక)")}</a>
      <a href="{r}/courses/">{bi("Counseling — Life & Healing Courses", "வழித்துணை — வாழ்வியல் & அக நலப் பாடங்கள்")}</a>
      <a href="{r}/videos/">{bi("Media — Video Theater", "காணொளி — காணொளி அரங்கம்")}</a>
      <a href="{r}/audio/">{bi("Media — Sacred Music Sanctuary", "காணொளி — பக்தி இசை ஆலயம்")}</a>
      <a href="{r}/enroll/">{bi("Admissions — Optional Registration", "சேர்க்கை — விருப்பப் பதிவு")}</a>
      <a href="{r}/about/">{bi("About & Contact — Story, Location & Inquiry", "அறிக & தொடர்பு — முகவரி & விசாரணைப் படிவம்", "परिचय एवं संपर्क — स्थान एवं पूछताछ", "పరిచయం & సంప్రదింపు — చిరునామా & విచారణ")}</a>
      <div id="gkdMobileAuthSlot"></div>
    </div>
  </header>

  <main style="flex:1;">
    {body_html}
  </main>
  {footer_html}

  <script>window.VWA_ROOT = "{r}";</script>
  <script src="{r}/assets/js/editorial.js?v=27.0"></script>
  <script src="{r}/assets/js/scroll-atlas-viewer.js?v=12.1" defer></script>
  <script src="{r}/assets/js/chapter-infographic-engine.js?v=2.0" defer></script>
  {extra_scripts}
</body>
</html>
'''


def main():
    academy = json.loads((DATA / "academy_levels.json").read_text(encoding="utf-8"))
    catalog = json.loads((DATA / "catalog.json").read_text(encoding="utf-8"))
    atlas_manifest_path = DATA / "scroll_atlases.json"
    scroll_atlases = (json.loads(atlas_manifest_path.read_text(encoding="utf-8")).get("books", {}) if atlas_manifest_path.exists() else {})
    books = catalog["books"]
    book_map = {str(b["key"]): b for b in books}
    levels = academy["levels"]
    levels_map = {l["level"]: l for l in levels}

    level_by_book = {}
    for l in levels:
        for k in l["mandatory_books"]:
            level_by_book.setdefault(str(k), l["level"])
    for l in levels:
        for k in l["elective_books"]:
            level_by_book.setdefault(str(k), l["level"])
    for b in books:
        k = str(b["key"])
        if k not in BOOK_SLUGS and b.get("slug"):
            BOOK_SLUGS[k] = b["slug"]
        b["slug"] = BOOK_SLUGS[k]
        b["primary_level"] = level_by_book.get(k, int(b.get("level", 6) or 6))
        if k not in COVER_FILES:
            cand_cov = ROOT / f"assets/covers/en/book_{k}_en.jpg"
            if cand_cov.exists():
                COVER_FILES[k] = f"assets/covers/en/book_{k}_en.jpg"
            elif b.get("cover_thumb"):
                COVER_FILES[k] = b["cover_thumb"] if "/" in b["cover_thumb"] else f"assets/chapters/{b['cover_thumb']}"
        if k in COVER_FILES:
            b["cover"] = COVER_FILES[k]
    for l in levels:
        l["slug"] = LEVEL_SLUGS[l["level"]]

    only_home = "--only-home" in sys.argv
    if not only_home:
        (DATA / "catalog.json").write_text(json.dumps(catalog, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        (DATA / "academy_levels.json").write_text(json.dumps(academy, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    book_details = {}
    for b in books:
        k = str(b["key"])
        bf = DATA / "books" / f"book{k}.json"
        if bf.exists():
            book_details[k] = json.loads(bf.read_text(encoding="utf-8"))

    sample = academy.get("sample_classroom", {})
    generated = []

    # =====================================================================
    # 1A. CLASSIC ACADEMY OVERVIEW (/academy/index.html) — Preserved Intact
    # =====================================================================
    def build_academy_overview_html(rel_path: str):
        r = rel_root(rel_path)
        cert_links = {"foundation": f"{r}/levels/{LEVEL_SLUGS[1]}/", "advanced": f"{r}/levels/{LEVEL_SLUGS[3]}/", "mastery": f"{r}/levels/{LEVEL_SLUGS[5]}/"}
        cert_cards = []
        for c in academy["certifications"]:
            pills_list = []
            for ln in c["levels"]:
                l_en = f"L{ln} {e(levels_map[ln]['color_name'])}"
                l_ta = f"நிலை {ln}"
                pills_list.append(
                    f'<a class="vwa-crest-pill" href="{r}/levels/{LEVEL_SLUGS[ln]}/">'
                    f'<span class="vwa-dot" style="background:{LEVEL_PALETTE[ln]["ribbon"]};border:1px solid {LEVEL_PALETTE[ln]["dot_border"]};"></span>'
                    f'{bi(l_en, l_ta)}</a>'
                )
            pills = "".join(pills_list)
            cert_cards.append(f'''<article class="vwa-cert-card">
              <div>
                <div class="vwa-cert-tag">{bi(e(c["duration_label"]), e(c.get("duration_label_ta", c["duration_label"])), e(c.get("duration_label_hi", "") or _lookup_i18n(_I18N_HI, c["duration_label"])), e(c.get("duration_label_te", "") or _lookup_i18n(_I18N_TE, c["duration_label"])))}</div>
                <h3 class="vwa-h3">{bi(e(c["name_en"]), e(c["name_ta"]))}</h3>
                <p>{bi(e(c["summary_en"]), e(c.get("summary_ta", c["summary_en"])), e(c.get("summary_hi", "") or _lookup_i18n(_I18N_HI, c["summary_en"])), e(c.get("summary_te", "") or _lookup_i18n(_I18N_TE, c["summary_en"])))}</p>
                <div class="vwa-cert-dots">{pills}</div>
              </div>
              <div>
                <a class="vwa-section-link" href="{cert_links[c["id"]]}">{bi(f"Explore {e(c['name_en'].replace('Vedic Wisdom ', ''))} →", "பிரிவைக் காண்க →")}</a>
              </div>
            </article>''')

        level_tiles = []
        for l in levels:
            pal = LEVEL_PALETTE[l["level"]]
            rib_b = "border:1px solid #CBD5E1;" if l["level"] == 7 else ""
            level_tiles.append(f'''<a class="vwa-level-card" href="{r}/levels/{l["slug"]}/" style="background:{pal["tint"]};border-color:{pal["border"]};">
              <div>
                <div class="vwa-level-ribbon" style="background:{pal["ribbon"]};{rib_b}"></div>
                <div class="vwa-level-kicker"><span>{bi(f"Level {l['level']}", f"நிலை {l['level']}")}</span><span>{bi(e(l["color_name"]), e(l["color_ta"].split("(")[0].strip()))}</span></div>
                <div class="vwa-level-title">{bi(e(l["rank_en"].replace("Vedic Wisdom ", "")), e(l["rank_ta"].split("(")[0].replace("வேத ஞான ", "").strip()))}</div>
              </div>
              <div class="vwa-level-dur">{bi(e(l["duration_en"]), e(l["duration_ta"]))}</div>
            </a>''')

        featured_cards = "\n".join(render_book_card(book_map[k], level_by_book, levels_map, r) for k in ["1", "6", "11", "15"] if k in book_map)

        body = f'''
        <section class="vwa-hero-split" style="background:linear-gradient(180deg, #F8FAFC 0%, #FFFFFF 100%);">
          <div class="vwa-container">
            <div class="vwa-hero-grid">
              <div>
                <div class="vwa-invocation"><strong>{bi("Om Saha Navavatu", "ஓம் சஹ நாவவது")}</strong> <span>{bi("AI-Guided Self-Study Gurukulam · Duty. Dignity. Discipline. Divinity.", "AI ஆசிரியர் வழிகாட்டும் குருகுலப் பள்ளி · கடமை. கண்ணியம். கட்டுப்பாடு. தெய்வீகம்.")}</span></div>
                <div class="vwa-eyebrow">{bi("Guru Kula Desam · Duty. Dignity. Discipline. Divinity.", "குரு குல தேசம் · கடமை. கண்ணியம். கட்டுப்பாடு. தெய்வீகம்.")}</div>
                <h1 class="vwa-h1">{bi("A calm online sanctuary for character, focus & Vedic clarity.", "நல்லொழுக்கம், கவனம் & வேதத் தெளிவு வளர்க்கும் அமைதியான இணையப் பள்ளி.")}</h1>
                <p class="vwa-lead">
                  {bi("A humble learning sanctuary for students, young adults, families, parents, and working professionals — uniting guided Vedic counseling courses, illustrated textbooks, Indian school board study guides, and thoughtful AI dialogue.", "மாணவர்கள், இளைஞர்கள், குடும்பங்கள், பெற்றோர்கள் மற்றும் பணியாளர்கள் அனைவரும் அமைதியாகக் கற்கும் வேத ஆலோசனைப் பாடங்கள், படக்கதைப் பாடநூல்கள் மற்றும் இந்தியப் பள்ளிப் பாட வழிகாட்டிகள்.")}
                </p>
                <div class="vwa-hero-cta">
                  <a id="gkdRolePrimaryCta" class="vwa-btn vwa-btn-crimson" href="{r}/books/">{bi("Explore Library →", "நூலகம் காண்க →")}</a>
                  <a class="vwa-btn vwa-btn-primary" href="{r}/courses/">{bi("Counseling Courses", "ஆலோசனைப் பாடங்கள்")}</a>
                  <a class="vwa-btn vwa-btn-outline" href="{r}/assessment/">{bi("Placement Guide", "திறன் வழிகாட்டி")}</a>
                </div>
                <div class="vwa-hero-meta">
                  <div><strong>{bi("AI Teacher", "AI ஆசிரியர்")}</strong>{bi("Text · Voice · Visual", "உரை · குரல் · காட்சி")}</div>
                  <div><strong>{bi("Courses", "பாடங்கள்")}</strong>{bi("Youth · Habits · Family · Work", "மாணவர் · மீட்பு · குடும்பம் · பணி")}</div>
                  <div><strong>{bi("Sacred Library", "புனித நூலகம்")}</strong>{bi("Book · Web · Audio · Video · PDF", "புத்தகம் · வலை · ஒலி · காணொளி · PDF")}</div>
                  <div><strong>{bi("School Boards", "பள்ளி வாரியங்கள்")}</strong>{bi("Classes 1–12 Study Guides", "வகுப்பு 1–12 பாட வழிகாட்டிகள்")}</div>
                </div>
              </div>
              <div class="vwa-cover-trio" aria-label="Featured Books">
                <a href="{r}/reader/?book=1&ch=1">{render_cover_visual(book_map["1"], r, large=False)}</a>
                <a href="{r}/reader/?book=6&ch=1">{render_cover_visual(book_map["6"], r, large=False)}</a>
                <a href="{r}/reader/?book=12&ch=1">{render_cover_visual(book_map["12"], r, large=False)}</a>
              </div>
            </div>
          </div>
        </section>

        <section class="vwa-section-sm" style="border-bottom:1px solid var(--border);background:#FFFFFF;">
          <div class="vwa-container">
            <div id="gkdRoleWelcomeStrip" class="gkd-role-strip"></div>
            <div class="vwa-section-head" style="margin-bottom:24px;">
              <div>
                <div class="vwa-eyebrow">{bi("Role-Personalized Workspace", "பங்கு அடிப்படையிலான பகுதி")}</div>
                <h2 class="vwa-h2">{bi("Your Active Sanctuary", "உங்கள் தற்போதைய செயல்பாட்டுப் பகுதி")}</h2>
              </div>
              <a class="vwa-section-link" href="{r}/settings/">{bi("Settings & Personalization →", "அமைப்புகள் & தனிப்பயனாக்கம் →")}</a>
            </div>
            <div class="vwa-role-cards-grid">
              <a class="vwa-role-card" href="{r}/student/" style="background:#EEF2FF;border-color:#C7D2FE;">
                <div>
                  <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:#4338CA;margin-bottom:6px;">{bi("01 · Student Mode", "01 · மாணவர் பிரிவு")}</div>
                  <h3 class="vwa-h3">{bi("Learn, Earn XP & Badges", "படி, XP & பதக்கங்கள் பெறு")}</h3>
                  <p style="margin:6px 0 0;font-size:0.88rem;color:var(--ink-2);">{bi("Streaks, active books, Today's 3-Step Self-Study Quest, interactive quizzes, and 24/7 AI Teacher.", "தொடர் பழக்கம், பாடநூல்கள், இன்றைய 3-படி இலக்கு மற்றும் 24/7 AI ஆசிரியர் வழிகாட்டல்.")}</p>
                </div>
                <span style="font-weight:700;font-size:0.84rem;color:#4338CA;">{bi("Open Student Hub →", "மாணவர் மையம் →")}</span>
              </a>
              <a class="vwa-role-card" href="{r}/parent/" style="background:#FFF1F2;border-color:#FECDD3;">
                <div>
                  <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:#BE123C;margin-bottom:6px;">{bi("02 · Parent Mode", "02 · பெற்றோர் பிரிவு")}</div>
                  <h3 class="vwa-h3">{bi("Guide & Track Family", "குடும்ப முன்னேற்றம்")}</h3>
                  <p style="margin:6px 0 0;font-size:0.88rem;color:var(--ink-2);">{bi("Multi-child switcher, Child Diagnostic Assessment, Acharya Q&A transparency log & printable reports.", "பல குழந்தைகள் கண்காணிப்பு, திறன் மதிப்பீடு, AI கேள்விப் பதிவு & அச்சு அறிக்கை.")}</p>
                </div>
                <span style="font-weight:700;font-size:0.84rem;color:#BE123C;">{bi("Open Parent Console →", "பெற்றோர் பகுதி →")}</span>
              </a>
              <a class="vwa-role-card" href="{r}/teacher/" style="background:#ECFDF5;border-color:#A7F3D0;">
                <div>
                  <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:#047857;margin-bottom:6px;">{bi("03 · Teacher Mode", "03 · ஆசிரியர் பிரிவு")}</div>
                  <h3 class="vwa-h3">{bi("Cohort & Assignments", "வகுப்பு & பணிகள்")}</h3>
                  <p style="margin:6px 0 0;font-size:0.88rem;color:var(--ink-2);">{bi("Assign weekly chapters and habit badges directly into students' Today Quest and review mastery.", "வாராந்திர இயல்கள் & நற்பண்புப் பணிகளை மாணவர்களுக்கு நேரடியாக வழங்குங்கள்.")}</p>
                </div>
                <span style="font-weight:700;font-size:0.84rem;color:#047857;">{bi("Open Teacher Studio →", "ஆசிரியர் பகுதி →")}</span>
              </a>
              <a class="vwa-role-card" href="{r}/admin/" style="background:#FFFBEB;border-color:#FDE68A;">
                <div>
                  <div style="font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:#0F766E;margin-bottom:6px;">{bi("04 · Admin Mode", "04 · நிர்வாகப் பிரிவு")}</div>
                  <h3 class="vwa-h3">{bi("AI Engine & LMS Control", "AI & தளக் கட்டுப்பாடு")}</h3>
                  <p style="margin:6px 0 0;font-size:0.88rem;color:var(--ink-2);">{bi("Configure AI Teacher & voice settings, inspect books/PDFs, and export/import personal backup JSON.", "AI ஆசிரியர் அமைப்பு, நூல் & PDF நிலை மற்றும் முழுத் தரவு காப்பு.")}</p>
                </div>
                <span style="font-weight:700;font-size:0.84rem;color:#0F766E;">{bi("Open Admin Console →", "நிர்வாகப் பகுதி →")}</span>
              </a>
            </div>
          </div>
        </section>

        <section class="vwa-section-sm vwa-section-tint">
          <div class="vwa-container">
            <div class="vwa-section-head" style="margin-bottom:24px;">
              <div>
                <div class="vwa-eyebrow">{bi("Vedic Life-Coaching for Students, Youth, Families & Work", "மாணவர், இளைஞர், குடும்பம் & பணியாளருக்கான வேத ஆலோசனை")}</div>
                <h2 class="vwa-h2">{bi("Guided Healing & Life Counseling Courses", "வாழ்வியல் & அக நல ஆலோசனைப் பாடங்கள்")}</h2>
              </div>
              <a class="vwa-section-link" href="{r}/courses/">{bi("Explore All Counseling Courses →", "அனைத்து ஆலோசனைப் பாடங்களும் →")}</a>
            </div>
            <div class="vwa-role-cards-grid">
              <a class="vwa-role-card" href="{r}/courses/reduce-gaming-addiction/" style="background:#FFFFFF;border-top:4px solid #4F46E5;">
                <div>
                  <div style="display:flex;align-items:center;gap:14px;margin-bottom:10px;">
                    <img class="vwa-badge-medallion" style="width:74px;height:74px;" src="{r}/assets/badges/reduce-gaming-addiction.png?v=7.0" alt="Deep Focus Crest">
                    <span class="vwa-badge-chip" style="background:#EEF2FF;color:#4F46E5;border-color:#4F46E5;">{bi("2-Month Course", "2-மாதப் பாடம்")}</span>
                  </div>
                  <h3 class="vwa-h3">{bi("Gaming & Short-Video Addictions", "விளையாட்டு & திரை அடிமைத்தனம்")}</h3>
                  <p style="margin:6px 0 0;font-size:0.86rem;color:var(--ink-2);">{bi("6 honest counseling sessions to leave screen & social-media detours and return to the Highway of Life.", "திரைத் திசைமாற்றத்தைக் கடந்து வாழ்வியல் நெடுஞ்சாலைக்குத் திரும்ப 6 ஆலோசனை அமர்வுகள்.")}</p>
                </div>
              </a>
              <a class="vwa-role-card" href="{r}/courses/vaping-smoking-substance-recovery/" style="background:#FFFFFF;border-top:4px solid #BE123C;">
                <div>
                  <div style="display:flex;align-items:center;gap:14px;margin-bottom:10px;">
                    <img class="vwa-badge-medallion" style="width:74px;height:74px;" src="{r}/assets/badges/vaping-smoking-substance-recovery.png?v=7.0" alt="Pure Prana Warrior Crest">
                    <span class="vwa-badge-chip" style="background:#FFF1F2;color:#BE123C;border-color:#BE123C;">{bi("3-Month Healing", "3-மாத நலவாழ்வு")}</span>
                  </div>
                  <h3 class="vwa-h3">{bi("Youth Habits & Pure Prana", "இளைஞர் நற்பழக்கம் & தூய பிராணன்")}</h3>
                  <p style="margin:6px 0 0;font-size:0.86rem;color:var(--ink-2);">{bi("Dignified Vedic healing and renewal from vaping, distractions, betting, junk food & loneliness—guided by Grace & Guru.", "புகை, சூதாட்டம், தனிமை ஆகியவற்றிலிருந்து இறையருள் துணையுடன் கண்ணியமான அக நலப் பயணம்.")}</p>
                </div>
              </a>
              <a class="vwa-role-card" href="{r}/courses/marital-harmony-ego-dissolution/" style="background:#FFFFFF;border-top:4px solid #DB2777;">
                <div>
                  <div style="display:flex;align-items:center;gap:14px;margin-bottom:10px;">
                    <img class="vwa-badge-medallion" style="width:74px;height:74px;" src="{r}/assets/badges/marital-harmony-ego-dissolution.png?v=7.0" alt="Illara Harmony Crest">
                    <span class="vwa-badge-chip" style="background:#FDF2F8;color:#DB2777;border-color:#DB2777;">{bi("Family Counseling", "குடும்ப ஆலோசனை")}</span>
                  </div>
                  <h3 class="vwa-h3">{bi("Marriage, Parenting & Family Peace", "இல்லறம், பெற்றோரியல் & குடும்பம்")}</h3>
                  <p style="margin:6px 0 0;font-size:0.86rem;color:var(--ink-2);">{bi("Counseling for marital ego clashes, in-laws, parent–teen bridges, elderly parent care & family grief.", "தம்பதியர், கூட்டுக் குடும்பம், பெற்றோர்–இளைஞர் பாலம் & முதுமைப் பெற்றோர் சேவை.")}</p>
                </div>
              </a>
              <a class="vwa-role-card" href="{r}/courses/entrepreneur-stress-ethical-wealth/" style="background:#FFFFFF;border-top:4px solid #15803D;">
                <div>
                  <div style="display:flex;align-items:center;gap:14px;margin-bottom:10px;">
                    <img class="vwa-badge-medallion" style="width:74px;height:74px;" src="{r}/assets/badges/entrepreneur-stress-ethical-wealth.png?v=7.0" alt="Dharmic Founder Crest">
                    <span class="vwa-badge-chip" style="background:#F0FDF4;color:#15803D;border-color:#15803D;">{bi("Business & Leaders", "தொழில் & தலைமை")}</span>
                  </div>
                  <h3 class="vwa-h3">{bi("Business Stress, Debt & Source Purpose", "தொழில் அழுத்தம், கடன் & மூல அறிவு")}</h3>
                  <p style="margin:6px 0 0;font-size:0.86rem;color:var(--ink-2);">{bi("Economics, Dharma & Gita coaching for founders, executives, workaholics & adults seeking higher purpose.", "தொழிலதிபர் மன அழுத்தம், கடன் பயம் & வெறுமை நீக்கி மூல அறிவு பெறும் வழிகாட்டி.")}</p>
                </div>
              </a>
            </div>
          </div>
        </section>

        <section class="vwa-section">
          <div class="vwa-container">
            <div class="vwa-section-head">
              <div>
                <div class="vwa-eyebrow">{bi("Structured Progression", "படிப்படியான வளர்ச்சி")}</div>
                <h2 class="vwa-h2">{bi("Three Core Certifications", "மூன்று முதன்மைச் சான்றிதழ்கள்")}</h2>
                <p class="vwa-lead" style="font-size:0.98rem;">{bi("Mandatory Core books build unshakeable character, paired with Parent-Chosen Electives tailored to your child's goals.", "கட்டாய அடிப்படை நூல்களுடன், உங்கள் குழந்தையின் ஆர்வத்திற்கேற்ப பெற்றோர் தேர்ந்தெடுக்கும் விருப்ப நூல்கள் இணைந்துள்ளன.")}</p>
              </div>
              <a class="vwa-section-link" href="{r}/assessment/">{bi("Get Personalized Course Recommendation →", "குழந்தைக்கான பாடப் பரிந்துரை பெறுக →")}</a>
            </div>
            <div class="vwa-cert-grid">{''.join(cert_cards)}</div>
          </div>
        </section>

        <section class="vwa-section vwa-section-tint">
          <div class="vwa-container">
            <div class="vwa-section-head">
              <div>
                <div class="vwa-eyebrow">{bi("24.5-Year Lifelong Maturation", "24.5 ஆண்டு வாழ்வியல் முதிர்ச்சி")}</div>
                <h2 class="vwa-h2">{bi("Seven Levels · Brown to Pure White", "ஏழு நிலைகள் · பழுப்பு முதல் தூய வெண்மை வரை")}</h2>
                <p class="vwa-lead" style="font-size:0.98rem;">{bi("Select any level to inspect its dedicated curriculum, age fit, weekly hours, and core textbooks.", "ஒவ்வொரு நிலைக்கும் தனித்தனி பாடத்திட்டம், வயதுப் பொருத்தம் மற்றும் நூல்களைப் பார்க்க நிலையைத் தேர்ந்தெடுக்கவும்.")}</p>
              </div>
              <a class="vwa-section-link" href="{r}/levels/">{bi("Compare All 7 Levels →", "7 நிலைகளையும் ஒப்பிடுக →")}</a>
            </div>
            <div class="vwa-levels-strip">{''.join(level_tiles)}</div>
          </div>
        </section>

        <section class="vwa-section vwa-section-dark">
          <div class="vwa-container">
            <div class="vwa-class-grid">
              <div>
                <div class="vwa-video-frame">
                  <button type="button" class="vwa-video-poster" data-vwa-embed="{e(sample.get('drive_embed_url',''))}" aria-label="Watch Sample Class">
                    <img src="{r}/assets/img/sample-classroom-v4-poster.jpg" alt="Teacher Lotus Animated Class">
                    <span class="vwa-video-badge">{bi("Teacher Lotus · Levels 1–4", "ஆசிரியை தாமரை · நிலைகள் 1–4")}</span>
                    <span class="vwa-play-pill">{bi("▶ Watch Sample Class (6:35)", "▶ மாதிரி வகுப்பைக் காண்க (6:35)")}</span>
                  </button>
                </div>
              </div>
              <div>
                <div class="vwa-eyebrow vwa-eyebrow-dark">{bi("Sravana · Manana · Nididhyasana", "கேட்டல் · சிந்தித்தல் · வாழ்தல்")}</div>
                <h2 class="vwa-h2" style="color:#FFFFFF;">{bi("How Students Learn", "மாணவர்கள் கற்கும் முறை")}</h2>
                <div class="vwa-mode-stack" style="margin-top:22px;">
                  <div class="vwa-mode-item">
                    <h3>{bi("1. Sravana — Pre-Recorded Animated Classes", "1. கேட்டல் — அனிமேஷன் வகுப்புகள்")}</h3>
                    <p>{bi("Calm, broadcast-quality lessons guided by Teacher Lotus (Levels 1–4) and Guru (Levels 5–7) with zero social-media noise.", "ஆசிரியை தாமரை (நிலைகள் 1–4) மற்றும் குரு (நிலைகள் 5–7) வழங்கும் அமைதியான, கவனச் சிதறலற்ற அனிமேஷன் வகுப்புகள்.")}</p>
                  </div>
                  <div class="vwa-mode-item">
                    <h3>{bi("2. Manana — Weekly Live Interactive Q&A", "2. சிந்தித்தல் — வாராந்திர நேரலை Q&A")}</h3>
                    <p>{bi("Parent-visible live inquiry circles across Americas, Europe/UK, India/Gulf, and Asia-Pacific timezones.", "அமெரிக்கா, ஐரோப்பா, இந்தியா/வளைகுடா மற்றும் ஆசிய-பசிபிக் நேர மண்டலங்களில் பெற்றோர் முன்னிலையில் நேரலைக் கேள்வி–பதில்.")}</p>
                  </div>
                  <div class="vwa-mode-item">
                    <h3>{bi("3. Nididhyasana — 1-on-1 Mentoring & Daily Acara", "3. வாழ்தல் — 1-க்கு-1 வழிகாட்டல் & அன்றாட ஒழுக்கம்")}</h3>
                    <p>{bi("Personal mentoring paired with practical Duty, Discipline, and Dignity habits woven into family life.", "கடமை, கட்டுப்பாடு, கண்ணியம் ஆகிய அன்றாடப் பயிற்சிகளுடன் தேவைக்கேற்ப 1-க்கு-1 வழிகாட்டல்.")}</p>
                  </div>
                </div>
                <div style="margin-top:26px;display:flex;gap:12px;flex-wrap:wrap;">
                  <a class="vwa-btn vwa-btn-light" href="{r}/classroom/">{bi("Class Schedule & 1-on-1 Mentoring", "வகுப்பு அட்டவணை & வழிகாட்டல்")}</a>
                  <a class="vwa-btn vwa-btn-ghost-dark" href="{r}/books/bhakthiyiyal/">{bi("Open Matching Book", "தொடர்புடைய நூல்")}</a>
                </div>
              </div>
            </div>
          </div>
        </section>

        <section class="vwa-section">
          <div class="vwa-container">
            <div class="vwa-section-head">
              <div>
                <div class="vwa-eyebrow">{bi("Open Digital & Print Library", "திறந்த வலை & அச்சு நூலகம்")}</div>
                <h2 class="vwa-h2">{bi("Selected from the Sacred Library", "புனித நூலகத்திலிருந்து தேர்ந்தெடுக்கப்பட்டவை")}</h2>
              </div>
              <a class="vwa-section-link" href="{r}/books/">{bi("Browse Sacred Library →", "முழு நூலகத்தையும் காண்க →")}</a>
            </div>
            <div class="vwa-book-grid">{featured_cards}</div>
          </div>
        </section>

        <section class="vwa-section vwa-section-tint">
          <div class="vwa-container" style="display:flex;justify-content:space-between;align-items:center;gap:32px;flex-wrap:wrap;">
            <div style="max-width:640px;">
              <div class="vwa-eyebrow">{bi("90-Second Personalized Diagnostic", "90 விநாடி மாணவர் மதிப்பீடு")}</div>
              <h2 class="vwa-h2">{bi("Not sure which level or books fit your child?", "உங்கள் குழந்தைக்கு எந்த நிலை, எந்த நூல்கள் பொருந்தும்?")}</h2>
              <p class="vwa-lead" style="font-size:0.98rem;">{bi("Answer 6 quick questions about age, understanding, interest, motivation, and short-term/long-term goals to receive an instant custom curriculum plan.", "வயது, புரிதல், ஆர்வம், ஊக்கம் மற்றும் குறுகிய–நீண்ட கால இலக்குகள் குறித்த 6 எளிய கேள்விகளுக்கு விடையளித்துத் தனிப்பயன் பரிந்துரையை உடனே பெறுங்கள்.")}</p>
            </div>
            <div style="display:flex;gap:12px;flex-wrap:wrap;">
              <a class="vwa-btn vwa-btn-crimson" href="{r}/assessment/">{bi("Start Child Assessment →", "மதிப்பீட்டைத் தொடங்குக →")}</a>
              <a class="vwa-btn vwa-btn-outline" href="{r}/study-plan/">{bi("Manual Study Plan", "நேரடி பாடத்திட்டம்")}</a>
            </div>
          </div>
        </section>
        '''
        return render_shell(
            rel_path,
            "Guru Kula Desam — Academy Overview | குரு குல தேசம்",
            "Guru Kula Desam — Duty. Dignity. Discipline. Divinity.: 111 open Vedic-Tamil wisdom books across a 7-level progression. Bilingual English, Tamil, Hindi & Telugu, child assessment, and guided study.",
            "home",
            body,
            academy,
        )

    # =====================================================================
    # 1B. DUAL-MODE GRAND LIBRARY & NETFLIX INFINITE FRONT FACE (/ & /browse/)
    # =====================================================================
    def build_grand_library_home_html(rel_path: str, default_mode: str = "library"):
        r = rel_root(rel_path)
        total_books_num = len(book_map)
        nf_active = " active" if default_mode == "netflix" else ""
        lib_active = " active" if default_mode == "library" else ""
        nf_hidden = "" if default_mode == "netflix" else " hidden"
        lib_hidden = "" if default_mode == "library" else " hidden"
        body = f'''
        <div id="gklFrontRoot" data-default-mode="{default_mode}">
          <!-- STICKY 2-MODE FRONT-PAGE VIEW SWITCHER -->
          <div class="gkl-mode-bar">
            <div class="vwa-container gkl-mode-bar-inner">
              <div class="gkl-mode-switcher" role="tablist" aria-label="Choose Front Page View">
                <button type="button" class="gkl-mode-btn{lib_active}" data-gkl-front-mode="library">
                  <span>🏛️</span>
                  <span>{bi("Grand Wooden Library", "பெருநூலக அலமாரி", "महा-पुस्तकालय दृश्य", "మహా గ్రంథాలయ వీక్షణ")}</span>
                </button>
                <button type="button" class="gkl-mode-btn{nf_active}" data-gkl-front-mode="netflix">
                  <span>🎬</span>
                  <span>{bi("Netflix Infinite Browse", "நெட்பிளிக்ஸ் தொடர் பார்வை", "नेटफ्लिक्स अनंत ब्राउज़", "నెట్‌ఫ్లిక్స్ అనంత వీక్షణ")}</span>
                </button>
              </div>
              <div class="gkl-mode-hint">
                <span>✨ {bi("<strong>Browse the whole site on one page:</strong> Books open in 86% Reader · Videos &amp; Music open in YouTube Theater", "<strong>முழு தளமும் ஒரே பக்கத்தில்:</strong> நூல்கள் 86% வாசிப்பகத்திலும் · காணொளிகள் YouTube திரையிலும் திறக்கும்", "<strong>पूरा मंच एक ही पृष्ठ पर:</strong> पुस्तकें 86% रीडर में · वीडियो YouTube थियेटर में खुलते हैं", "<strong>మొత్తం సైట్ ఒకే పేజీలో:</strong> పుస్తకాలు 86% రీడర్‌లో · వీడియోలు YouTube థియేటర్‌లో తెరుచుకుంటాయి")}</span>
              </div>
            </div>
          </div>

          <!-- =============================================================
               VIEW A: NETFLIX-STYLE INFINITE SCROLLING CATALOG
               ============================================================= -->
          <div id="gklNetflixPane" class="gkl-view-pane gkl-nf-wrap"{nf_hidden}>
            <section class="gkl-nf-billboard">
              <div id="gklNfBillboardBg" class="gkl-nf-billboard-bg"></div>
              <div class="gkl-nf-billboard-scrim"></div>
              <div class="vwa-container gkl-nf-billboard-content">
                <div id="gklNfBillboardInfo"></div>
                <div id="gklNfSpotlights" class="gkl-nf-spotlights" aria-label="Featured Spotlights"></div>
              </div>
            </section>

            <div class="vwa-container">
              <div class="gkl-nf-toolbar">
                <div class="gkl-nf-toolbar-row">
                  <div class="gkl-nf-search-box">
                    <span class="gkl-search-icon">🔍</span>
                    <input id="gklNfSearch" class="gkl-search-input" type="search" placeholder="Search everything: {total_books_num} books, 108 courses, school boards, songs, temples... (e.g. Ramayana, Murugan, Exam, CBSE, Chidambaram)" aria-label="Search entire catalog">
                    <button id="gklNfSearchClear" class="gkl-search-clear" type="button" aria-label="Clear search">✕</button>
                  </div>
                  <a class="gkl-btn gkl-btn-crimson gkl-btn-sm" href="{r}/enroll/">{bi("✨ Join Free / Enroll Child →", "✨ இலவசப் பதிவு →", "✨ निःशुल्क प्रवेश →", "✨ ఉచిత నమోదు →")}</a>
                  <button type="button" class="gkl-btn gkl-btn-glass gkl-btn-sm" data-gkl-switch-to="library">🏛️ {bi("Switch to Wooden Bookshelves", "மர அலமாரி பார்வை", "पुस्तकालय दृश्य", "గ్రంథాలయ వీక్షణ")}</button>
                </div>
                <div class="gkl-nf-cats" role="tablist" aria-label="Catalog Categories">
                  <button type="button" class="gkl-nf-cat active" data-gkl-nf-cat="all">✦ {bi("Everything (Infinite)", "அனைத்தும் (தொடர் பார்வை)", "सब कुछ (अनंत)", "అన్నీ (అనంతం)")}</button>
                  <button type="button" class="gkl-nf-cat" data-gkl-nf-cat="books">📚 {bi(f"All {total_books_num} Books", f"அனைத்து {total_books_num} நூல்கள்", f"सभी {total_books_num} पुस्तकें", f"మొత్తం {total_books_num} పుస్తకాలు")}</button>
                  <button type="button" class="gkl-nf-cat" data-gkl-nf-cat="music">🎵 {bi("Devotional Music", "பக்திப் பாடல்கள்", "भक्ति संगीत", "భక్తి సంగీతం")}</button>
                  <button type="button" class="gkl-nf-cat" data-gkl-nf-cat="thala">🛕 {bi("Thala Varalaru (36)", "தல வரலாறு (36)", "मंदिर इतिहास (36)", "స్థల పురాణాలు (36)")}</button>
                  <button type="button" class="gkl-nf-cat" data-gkl-nf-cat="thirukkural">📜 {bi("Thirukkural", "திருக்குறள்", "तिरुक्कुरल", "తిరుక్కురళ్")}</button>
                  <button type="button" class="gkl-nf-cat" data-gkl-nf-cat="series">📖 {bi("Puranas &amp; Stories", "புராணத் தொடர்கள்", "पुराण कथाएँ", "పురాణ కథలు")}</button>
                  <button type="button" class="gkl-nf-cat" data-gkl-nf-cat="courses">🪷 {bi("108 Life &amp; Family Courses", "108 குடும்பப் பாடங்கள்", "108 पारिवारिक पाठ", "108 కుటుంబ కోర్సులు")}</button>
                  <button type="button" class="gkl-nf-cat" data-gkl-nf-cat="boards">🏫 {bi("School Boards (1–12)", "பள்ளி வாரியங்கள் (1–12)", "स्कूल बोर्ड (1–12)", "స్కూల్ బోర్డులు (1–12)")}</button>
                  <button type="button" class="gkl-nf-cat" data-gkl-nf-cat="more">✨ {bi("More Wisdom Channels", "பிற சேனல்கள்", "अन्य चैनल", "ఇతర ఛానెల్లు")}</button>
                </div>
              </div>

              <div id="gklNfRowsMount" class="gkl-nf-rows"></div>
              <div id="gklNfSentinel" class="gkl-nf-sentinel">Loading infinite catalog…</div>
            </div>
          </div>

          <!-- =============================================================
               VIEW B: GRAND WOODEN LIBRARY & FAMILY SANCTUARY
               ============================================================= -->
          <div id="gklLibraryPane" class="gkl-view-pane"{lib_hidden}>
        <!-- 1. WARM GRAND LIBRARY & FAMILY WELCOME HERO -->
        <section class="gkl-hero">
          <div class="vwa-container gkl-hero-inner">
            <div class="gkl-hero-top">
              <div>
                <div class="gkl-welcome-pill">
                  <span>🏛️</span>
                  <span>{bi(
                    "100% Free Grand Library, Online School & Devotional Pavilion · EN · தமிழ் · हिन्दी · తెలుగు",
                    "100% இலவசப் பெருநூலகம், இணையப் பள்ளி & பக்தி அரங்கம் · தமிழ் · EN · हिन्दी · తెలుగు",
                    "100% निःशुल्क महा-पुस्तकालय, ऑनलाइन विद्यालय एवं भक्ति मंच · हिन्दी · EN · தமிழ் · తెలుగు",
                    "100% ఉచిత మహా గ్రంథాలయం, ఆన్‌లైన్ పాఠశాల & భక్తి వేదిక · తెలుగు · EN · தமிழ் · हिन्दी"
                  )}</span>
                </div>
                <h1 class="gkl-hero-h1">
                  {bi(
                    "A Free <em>Grand Library</em> &amp; Everyday School for Your Whole Family.",
                    "உங்கள் முழுக் குடும்பத்திற்குமான இலவச <em>பெருநூலகம்</em> &amp; வாழ்வியல் பள்ளி.",
                    "आपके पूरे परिवार के लिए एक निःशुल्क <em>महा-पुस्तकालय</em> और दैनिक विद्यालय।",
                    "మీ పూర్తి కుటుంబం కోసం ఉచిత <em>మహా గ్రంథాలయం</em> &amp; దైనందిన పాఠశాల."
                  )}
                </h1>
                <p class="gkl-hero-lead">
                  {bi(
                    f"Far more than our YouTube channel — walk open wooden shelves of <strong>{total_books_num} illustrated books</strong> (Pre-KG to University), help your child with <strong>Classes 1–12 Indian school guides</strong>, explore <strong>108 student &amp; family courses</strong>, ask our <strong>24/7 AI Teacher</strong>, and enjoy all <strong>@guru-kula-desam devotional songs, temple histories (Thala Varalaru) &amp; sacred series</strong> right here.",
                    f"எமது YouTube காணொளிகளைத் தாண்டி — <strong>{total_books_num} படக்கதைப் பாடநூல்கள்</strong> கொண்ட திறந்த நூலகம், <strong>வகுப்பு 1–12 இந்தியப் பள்ளிப் பாட வழிகாட்டிகள்</strong>, <strong>108 மாணவர் &amp; குடும்ப ஆலோசனைப் பாடங்கள்</strong>, <strong>24/7 AI ஆசிரியர்</strong> மற்றும் <strong>@guru-kula-desam பக்திப் பாடல்கள், கோயில் தல வரலாறு &amp; புராணத் தொடர்கள்</strong> அனைத்தும் இலவசமாக ஒரே இடத்தில்.",
                    f"हमारे YouTube चैनल से कहीं आगे — <strong>{total_books_num} सचित्र पुस्तकों</strong> का खुला पुस्तकालय, <strong>कक्षा 1–12 भारतीय स्कूल गाइड</strong>, <strong>108 विद्यार्थी एवं पारिवारिक पाठ्यक्रम</strong>, <strong>24/7 AI शिक्षक</strong> और <strong>@guru-kula-desam भक्ति गीत, मंदिर इतिहास (स्थल पुराण) व पावन शृंखलाएँ</strong> सब कुछ निःशुल्क।",
                    f"మా YouTube ఛానెల్‌కు మించి — <strong>{total_books_num} సచిత్ర పుస్తకాల</strong> గ్రంథాలయం, <strong>1–12 తరగతుల పాఠశాల గైడ్లు</strong>, <strong>108 విద్యార్థి &amp; కుటుంబ కోర్సులు</strong>, <strong>24/7 AI ఉపాధ్యాయుడు</strong> మరియు <strong>@guru-kula-desam భక్తి పాటలు, ఆలయ స్థల పురాణాలు &amp; ధారావాహికలు</strong> అన్నీ ఉచితంగా ఇక్కడే."
                  )}
                </p>
                <div class="gkl-hero-actions">
                  <a class="gkl-btn gkl-btn-crimson" href="{r}/gurus/">{bi("🧘 Ask 18 Live AI Gurus →", "🧘 18 AI குருக்களிடம் கேளுங்கள் →", "🧘 18 लाइव AI गुरुओं से पूछें →", "🧘 18 లైవ్ AI గురువులను అడగండి →")}</a>
                  <a class="gkl-btn gkl-btn-gold" href="{r}/puranas/">{bi("📜 18 Mahapuranas &amp; Itihasas", "📜 18 மகாபுராணங்கள் &amp; இதிகாசங்கள்", "📜 18 महापुराण एवं इतिहास", "📜 18 మహాపురాణాలు &amp; ఇతిహాసాలు")}</a>
                  <a class="gkl-btn gkl-btn-glass" href="#grand-library">{bi(f"📚 Walk the {total_books_num}-Book Shelves", f"📚 {total_books_num} நூல் அலமாரிகளைக் காண்க", f"📚 {total_books_num} पुस्तकों की अलमारी देखें", f"📚 {total_books_num} పుస్తకాల అరలు చూడండి")}</a>
                  <a class="gkl-btn gkl-btn-glass" href="{r}/sacred-lives/">{bi("🪷 108 Sacred Lives", "🪷 108 மகான்கள் வரலாறு", "🪷 108 महापुरुष जीवनियाँ", "🪷 108 మహనీయుల చరిత్ర")}</a>
                </div>
              </div>

              <!-- 4-Door Plain-Language Welcome Panel -->
              <aside class="gkl-doors-panel" aria-label="Quick Start Doors">
                <div class="gkl-doors-title">
                  <span>{bi("New here? Pick what you need today", "புதிதாக வந்தீர்களா? இன்று என்ன பார்க்க விரும்புகிறீர்கள்?", "पहली बार आए हैं? चुनें कि आज क्या चाहिए", "కొత్తగా వచ్చారా? ఈరోజు మీకు ఏమి కావాలో ఎంచుకోండి")}</span>
                  <span>↓</span>
                </div>
                <div class="gkl-doors-grid">
                  <a class="gkl-door-card" href="#family-starter">
                    <div class="gkl-door-icon">🎒</div>
                    <div>
                      <strong>{bi("For My Son / Child (Ages 4–18)", "என் மகன் / குழந்தைக்கு (வயது 4–18)", "मेरे बच्चे / बेटे के लिए (आयु 4–18)", "నా కొడుకు / పిల్లల కోసం (వయస్సు 4–18)")}</strong>
                      <span>{bi("Daily 15-min storybooks, less screen time, focus &amp; school help", "தினமும் 15 நிமிடப் படக்கதை, கவனம், நற்பழக்கம் &amp; பள்ளிப் பாட உதவி", "रोज़ 15 मिनट कहानियाँ, कम स्क्रीन समय, एकाग्रता व स्कूल सहायता", "రోజుకు 15 నిమిషాల కథలు, ఏకాగ్రత, మంచి అలవాట్లు &amp; స్కూల్ సహాయం")}</span>
                    </div>
                    <span class="gkl-door-arrow">→</span>
                  </a>
                  <a class="gkl-door-card" href="#grand-library">
                    <div class="gkl-door-icon">📚</div>
                    <div>
                      <strong>{bi(f"Open the Grand Bookshelf ({total_books_num} Books)", f"பெருநூலக அலமாரி ({total_books_num} புத்தகங்கள்)", f"महा-पुस्तकालय खोलें ({total_books_num} पुस्तकें)", f"మహా గ్రంథాలయం తెరవండి ({total_books_num} పుస్తకాలు)")}</strong>
                      <span>{bi("Flipbooks, audio narration, Ramayana, saints &amp; printable PDFs", "பக்கத் திருப்பு வாசிப்பு, ஒலி, இராமாயணம், மகான்கள் &amp; PDF", "फ्लिपबुक, ऑडियो, रामायण, संत जीवनियाँ एवं प्रिंट PDF", "ఫ్లిప్‌బుక్స్, ఆడియో, రామాయణం, మహానుభావులు &amp; ప్రింట్ PDFలు")}</span>
                    </div>
                    <span class="gkl-door-arrow">→</span>
                  </a>
                  <a class="gkl-door-card" href="{r}/courses/">
                    <div class="gkl-door-icon">🏡</div>
                    <div>
                      <strong>{bi("For Parents &amp; Peaceful Family Life", "பெற்றோர் &amp; அமைதியான குடும்ப வாழ்வுக்கு", "अभिभावकों व शांत पारिवारिक जीवन के लिए", "తల్లిదండ్రులు &amp; ప్రశాంత కుటుంబం కోసం")}</strong>
                      <span>{bi("108 gentle courses on parenting, exam calm, habits &amp; home harmony", "பெற்றோரியல், தேர்வு அமைதி, நல்ல பழக்கம் &amp; இல்லற அமைதிக்கு 108 பாடங்கள்", "अभिभावकत्व, परीक्षा शांति, अच्छी आदतें व गृह सद्भाव के 108 पाठ", "పెంపకం, పరీక్ష ప్రశాంతత, అలవాట్లు &amp; కుటుంబ శాంతికి 108 కోర్సులు")}</span>
                    </div>
                    <span class="gkl-door-arrow">→</span>
                  </a>
                  <a class="gkl-door-card" href="#media-pavilion">
                    <div class="gkl-door-icon">🛕</div>
                    <div>
                      <strong>{bi("Music Videos, Thala Varalaru &amp; Series", "பக்திப் பாடல்கள், தல வரலாறு &amp; தொடர்கள்", "भक्ति गीत, मंदिर इतिहास व पावन शृंखलाएँ", "భక్తి పాటలు, స్థల పురాణాలు &amp; ధారావాహికలు")}</strong>
                      <span>{bi("Watch @guru-kula-desam songs, 36 temples, Thirukkural &amp; Puranas", "@guru-kula-desam பாடல்கள், 36 கோயில்கள், திருக்குறள் &amp; புராணங்கள்", "@guru-kula-desam भक्ति गीत, 36 मंदिर, तिरुक्कुरल व पुराण देखें", "@guru-kula-desam పాటలు, 36 ఆలయాలు, తిరుక్కురళ్ &amp; పురాణాలు")}</span>
                    </div>
                    <span class="gkl-door-arrow">→</span>
                  </a>
                  <a class="gkl-door-card" href="{r}/gurus/">
                    <div class="gkl-door-icon">🧘</div>
                    <div>
                      <strong>{bi("Ask 18 Live AI Gurus (Free · 14 Languages)", "18 நேரலை AI குருக்களிடம் கேளுங்கள் (இலவசம்)", "18 लाइव AI गुरुओं से पूछें (निःशुल्क · 14 भाषाएँ)", "18 లైవ్ AI గురువులను అడగండి (ఉచితం · 14 భాషలు)")}</strong>
                      <span>{bi("11 Rishis (Math, Science, CS, Tamil) + 7 Mathas (Languages, Biology, Exam Calm)", "11 ரிஷிகள் (கணிதம், அறிவியல், தமிழ்) + 7 மாதர் (மொழிகள், உயிரியல், மன அமைதி)", "11 ऋषि (गणित, विज्ञान, तर्क) + 7 मातर (भाषा, जीवविज्ञान, परीक्षा शांति)", "11 ఋషులు (గణితం, సైన్స్) + 7 మాతలు (భాషలు, జీవశాస్త్రం, పరీక్ష ప్రశాంతత)")}</span>
                    </div>
                    <span class="gkl-door-arrow">→</span>
                  </a>
                  <a class="gkl-door-card" href="{r}/puranas/">
                    <div class="gkl-door-icon">📜</div>
                    <div>
                      <strong>{bi("All 18 Mahapuranas &amp; Itihasas (965+ Full Stories)", "அனைத்து 18 மகாபுராணங்கள் &amp; இதிகாசங்கள் (965+ கதைகள்)", "सभी 18 महापुराण एवं इतिहास (965+ पूर्ण कथाएँ)", "అన్ని 18 మహాపురాణాలు &amp; ఇతిహాసాలు (965+ కథలు)")}</strong>
                      <span>{bi("Unabridged multi-source Shiva, Skanda, Bhagavata, Vishnu, Devi, Ramayana &amp; 18-Parva Mahabharata", "சிவ, கந்த, பாகவத, விஷ்ணு, தேவி, இராமாயணம் &amp; 18 பருவ மகாபாரதம் — பல மூலங்களின் முழுத் தொகுப்பு", "शिव, स्कंद, भागवत, विष्णु, देवी, रामायण एवं 18-पर्व महाभारत — बहु-स्रोत संपूर्ण कथा कोष", "శివ, స్కంద, భాగవత, విష్ణు, దేవీ, రామాయణం &amp; 18 పర్వాల మహాభారతం — సంపూర్ణ కథా భాండాగారం")}</span>
                    </div>
                    <span class="gkl-door-arrow">→</span>
                  </a>
                </div>
              </aside>
            </div>

            <!-- 5 Clear At-a-Glance Proof Stats -->
            <div class="gkl-hero-stats">
              <a class="gkl-stat-box" href="{r}/gurus/" style="text-decoration:none;color:inherit;">
                <div class="gkl-stat-num">{bi("18 AI Gurus", "18 AI குருக்கள்", "18 AI गुरु", "18 AI గురువులు")}</div>
                <div class="gkl-stat-lbl">{bi("11 Rishis &amp; 7 Mathas · Live Chat in 14 Languages", "11 ரிஷிகள் &amp; 7 மாதர் · 14 மொழிகளில் நேரலை", "11 ऋषि एवं 7 मातर · 14 भाषाओं में लाइव संवाद", "11 ఋషులు &amp; 7 మాతలు · 14 భాషల్లో లైవ్ చాట్")}</div>
              </a>
              <a class="gkl-stat-box" href="#grand-library" style="text-decoration:none;color:inherit;">
                <div class="gkl-stat-num">{total_books_num}</div>
                <div class="gkl-stat-lbl">{bi("Illustrated Books (Flipbook, Audio &amp; PDF)", "படக்கதை நூல்கள் (வலை, ஒலி &amp; PDF)", "सचित्र पुस्तकें (फ्लिपबुक, ऑडियो, PDF)", "సచిత్ర పుస్తకాలు (ఫ్లిప్‌బుక్, ఆడియో, PDF)")}</div>
              </a>
              <a class="gkl-stat-box" href="{r}/puranas/" style="text-decoration:none;color:inherit;">
                <div class="gkl-stat-num">{bi("24 Epics", "24 புராணங்கள்", "24 महाग्रंथ", "24 మహాగ్రంథాలు")}</div>
                <div class="gkl-stat-lbl">{bi("18 Mahapuranas &amp; 6 Itihasas (965+ Full Stories)", "18 மகாபுராணங்கள் &amp; 6 இதிகாசங்கள் (965+ கதைகள்)", "18 महापुराण एवं 6 इतिहास (965+ कथाएँ)", "18 మహాపురాణాలు &amp; 6 ఇతిహాసాలు (965+ కథలు)")}</div>
              </a>
              <a class="gkl-stat-box" href="{r}/boards/" style="text-decoration:none;color:inherit;">
                <div class="gkl-stat-num">{bi("Classes 1–12", "வகுப்பு 1–12", "कक्षा 1–12", "1–12 తరగతులు")}</div>
                <div class="gkl-stat-lbl">{bi("CBSE, TN Samacheer, ICSE &amp; State Boards", "CBSE, சமச்சீர் கல்வி, ICSE &amp; மாநிலப் பாடங்கள்", "CBSE, समचीर, ICSE व राज्य बोर्ड गाइड", "CBSE, సమచీర్, ICSE &amp; రాష్ట్ర బోర్డులు")}</div>
              </a>
              <a class="gkl-stat-box" href="{r}/courses/" style="text-decoration:none;color:inherit;">
                <div class="gkl-stat-num">108</div>
                <div class="gkl-stat-lbl">{bi("Student Focus, Parenting &amp; Family Courses", "மாணவர் கவனம், பெற்றோர் &amp; குடும்பப் பாடங்கள்", "विद्यार्थी एकाग्रता, अभिभावकत्व व पारिवारिक पाठ", "విద్యార్థి ఏకాగ్రత, పెంపకం &amp; కుటుంబ కోర్సులు")}</div>
              </a>
            </div>
          </div>
        </section>

        <!-- 2. THE GRAND VIRTUAL BOOKSHELF HALL (ALL 111 BOOKS) -->
        <section id="grand-library" class="gkl-library-section">
          <div class="vwa-container">
            <div class="gkl-library-header">
              <div>
                <div class="gkl-eyebrow-gold">🏛️ {bi("The Grand Virtual Library · Open Wooden Shelves", "பெருநூலகம் · திறந்த மர அலமாரிகள்", "महा-पुस्तकालय · खुली लकड़ी की अलमारियाँ", "మహా గ్రంథాలయం · తెరిచిన చెక్క అరలు")}</div>
                <h2 class="gkl-h2-light">{bi(f"Explore All {total_books_num} Books on Our Library Shelves", f"எமது நூலக அலமாரிகளில் உள்ள அனைத்து {total_books_num} புத்தகங்கள்", f"हमारे पुस्तकालय की सभी {total_books_num} पुस्तकें देखें", f"మా గ్రంథాలయ అరలలోని మొత్తం {total_books_num} పుస్తకాలు")}</h2>
                <p class="gkl-sub-light">{bi("Click any book on any shelf to pull it out, read a plain summary, open the interactive flipbook, listen to audio narration, or print PDFs in English, Tamil, Hindi &amp; Telugu.", "எந்தப் புத்தகத்தையும் தொட்டு வெளியே எடுத்து, சுருக்கம் படித்து, Flipbook வாசிக்கலாம், ஒலி கேட்கலாம் அல்லது PDF பதிவிறக்கலாம் (4 மொழிகளில்).")}</p>
              </div>
              <div style="display:flex;align-items:center;gap:10px;flex-wrap:wrap;">
                <span id="gklLibraryCount" style="font-size:0.84rem;font-weight:700;color:#F6DF9C;background:rgba(255,255,255,0.08);padding:7px 13px;border-radius:999px;border:1px solid rgba(224,174,56,0.3);">{total_books_num} Books</span>
                <a class="gkl-btn gkl-btn-glass gkl-btn-sm" href="{r}/books/">{bi("Full Catalog Directory →", "முழு நூல் அட்டவணை →", "संपूर्ण पुस्तक सूची →", "పూర్తి పుస్తకాల జాబితా →")}</a>
              </div>
            </div>

            <!-- Search & Shelf View Controls -->
            <div class="gkl-library-controls">
              <div class="gkl-search-wrap">
                <span class="gkl-search-icon">🔍</span>
                <input id="gklLibrarySearch" class="gkl-search-input" type="search" placeholder="Search all {total_books_num} books by topic, saint, or grade... (e.g. Ramayana, Yoga, Pre-KG, Vallalar, Music, Ayurveda)" aria-label="Search all books in the library">
                <button id="gklSearchClear" class="gkl-search-clear" type="button" aria-label="Clear search">✕</button>
              </div>
              <div class="gkl-view-switch" role="group" aria-label="Bookshelf Display Mode">
                <button type="button" class="gkl-view-btn active" data-gkl-view="shelf">📚 {bi("Wooden Shelves", "மர அலமாரி", "लकड़ी की अलमारी", "చెక్క అరలు")}</button>
                <button type="button" class="gkl-view-btn" data-gkl-view="spine">🏛️ {bi(f"{total_books_num}-Book Spine Wall", f"{total_books_num} நூல் சுவர்", f"{total_books_num} पुस्तकों की दीवार", f"{total_books_num} పుస్తకాల గోడ")}</button>
              </div>
            </div>

            <!-- Wing Filter Pills -->
            <div id="gklWingTabs" class="gkl-wing-tabs" role="tablist" aria-label="Library Wings"></div>

            <!-- Dynamic Wooden Bookcases Mount -->
            <div id="gklBookcaseMount" class="gkl-bookcase">
              <div class="gkl-shelf-unit"><div class="gkl-empty-state">{bi(f"Arranging all {total_books_num} illustrated books onto the wooden shelves…", f"அனைத்து {total_books_num} புத்தகங்களும் மர அலமாரிகளில் அடுக்கப்படுகின்றன…", f"सभी {total_books_num} सचित्र पुस्तकें अलमारियों पर सजाई जा रही हैं…", f"మొత్తం {total_books_num} సచిత్ర పుస్తకాలను అరలలో అమరుస్తున్నాము…")}</div></div>
            </div>

            <!-- Quick Links Under Bookshelf -->
            <div class="gkl-library-footer-bar">
              <div style="font-size:0.9rem;color:rgba(253,248,238,0.88);">
                <strong>{bi("Prefer reading offline or printing at home?", "வீட்டில் அச்செடுத்துப் படிக்க விரும்புகிறீர்களா?", "घर पर प्रिंट करके पढ़ना चाहते हैं?", "ఇంట్లో ప్రింట్ చేసి చదవాలనుకుంటున్నారా?")}</strong>
                <span> {bi("Every book comes in interactive Web Flipbook, Audio Narration, Illuminated Scroll Atlas, and Color &amp; B&amp;W Print PDF.", "ஒவ்வொரு நூலும் வலைப் புத்தகம், ஒலி வகுப்பு, ஓலைச்சுவடி வரைபடம் &amp; அச்சு PDF-ஆகக் கிடைக்கும்.")}</span>
              </div>
              <div style="display:flex;gap:10px;flex-wrap:wrap;">
                <a class="gkl-btn gkl-btn-gold gkl-btn-sm" href="{r}/reader/?book=1&amp;ch=1&amp;view=book">{bi("📚 Open Book Reader", "📚 புத்தக வாசிப்பகம்", "📚 पुस्तक रीडर खोलें", "📚 పుస్తక రీడర్ తెరవండి")}</a>
                <a class="gkl-btn gkl-btn-glass gkl-btn-sm" href="{r}/reader/?book=1&amp;ch=1&amp;view=web">{bi("📖 Open Web Reader", "📖 வலை வாசிப்பகம்", "📖 वेब रीडर खोलें", "📖 వెబ్ రీడర్ తెరవండి")}</a>
              </div>
            </div>
          </div>
        </section>

        <!-- 2B. 18 LIVE AI GURUS & COMPARATIVE ARCHIVE SHOWCASE -->
        <section id="ai-gurus-showcase" class="vwa-section-sm vwa-section-dark" style="border-top:1px solid rgba(224,174,56,0.22);border-bottom:1px solid rgba(148,163,184,0.2);">
          <div class="vwa-container">
            <div class="vwa-section-head" style="margin-bottom:22px;">
              <div>
                <div class="vwa-eyebrow vwa-eyebrow-dark" style="color:#FDE047 !important;">{bi("100% Free · Intelligent Mind (11 Rishis) &amp; Emotional Mind (7 Annai Saptha Mathar)", "100% இலவசம் · அறிவு மனம் (11 ரிஷிகள்) &amp; உணர்வு மனம் (7 அன்னை சப்த மாதர்)", "100% निःशुल्क · बुद्धि मन (11 ऋषि) एवं भावनात्मक मन (7 अन्नै सप्त मातर)", "100% ఉచితం · బుద్ధి మనస్సు (11 ఋషులు) &amp; భావోద్వేగ మనస్సు (7 మాతలు)")}</div>
                <h2 class="vwa-h2" style="color:#FFFFFF !important;">{bi("Meet Your 18 Live AI Gurus", "உங்கள் 18 நேரலை AI குருக்களைச் சந்தியுங்கள்", "अपने 18 लाइव AI गुरुओं से मिलें", "మీ 18 లైవ్ AI గురువులను కలవండి")}</h2>
                <p class="vwa-lead" style="font-size:0.96rem;color:#CBD5E1 !important;">{bi(f"Click any Rishi or Matha below to start a free live conversation in Tamil, English, Hindi, Telugu, or 10 more Indian languages — grounded in 205 Indian Board textbooks and our {total_books_num}-book Gurukulam Library.", "கீழே உள்ள எந்த ரிஷி அல்லது அன்னையையும் தொட்டு தமிழ், ஆங்கிலம், இந்தி, தெலுங்கு உள்ளிட்ட 14 இந்திய மொழிகளில் உடனே இலவசமாக உரையாடுங்கள்.", "तमिल, अंग्रेज़ी, हिन्दी, तेलुगु सहित 14 भारतीय भाषाओं में निःशुल्क संवाद प्रारंभ करने के लिए किसी भी ऋषि या माता पर क्लिक करें।", "తమిళం, ఇంగ్లీష్, హిందీ, తెలుగు సహా 14 భారతీయ భాషల్లో ఉచిత సంభాషణ ప్రారంభించడానికి ఏ ఋషి లేదా మాతపైనా క్లిక్ చేయండి.")}</p>
              </div>
              <div style="display:flex;gap:10px;flex-wrap:wrap;">
                <a class="gkl-btn gkl-btn-crimson gkl-btn-sm" href="{r}/gurus/">{bi("Open All 18 AI Gurus →", "18 குருக்களையும் திறக்க →", "सभी 18 AI गुरु खोलें →", "18 AI గురువులను తెరవండి →")}</a>
                <a class="gkl-btn gkl-btn-gold gkl-btn-sm" href="{r}/boards/">{bi("Indian Boards (1–12) →", "பள்ளி வாரியங்கள் (1–12) →", "स्कूल बोर्ड (1–12) →", "స్కూల్ బోర్డులు (1–12) →")}</a>
              </div>
            </div>
            <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(225px,1fr));gap:14px;">
              <a href="{r}/gurus/?guru=rishi-gauthamar" style="display:flex;align-items:center;gap:12px;padding:14px;border-radius:14px;border:1px solid #BFDBFE;background:#FFFFFF;text-decoration:none;color:#0F172A;">
                <img src="{r}/assets/avatars/sapta_rishi.jpg" alt="Maharishi Gauthamar" style="width:50px;height:50px;border-radius:50%;object-fit:cover;border:2px solid #2563EB;flex-shrink:0;">
                <div><div style="font-size:0.7rem;font-weight:800;color:#1D4ED8;text-transform:uppercase;">Rishi · Mathematics</div><div style="font-weight:700;font-size:0.95rem;color:#0F172A;">Maharishi Gauthamar</div><div style="font-size:0.78rem;color:#475569;">Step-by-step Solver →</div></div>
              </a>
              <a href="{r}/gurus/?guru=rishi-aththiri" style="display:flex;align-items:center;gap:12px;padding:14px;border-radius:14px;border:1px solid #BFDBFE;background:#FFFFFF;text-decoration:none;color:#0F172A;">
                <img src="{r}/assets/avatars/sapta_rishi.jpg" alt="Maharishi Aththiri" style="width:50px;height:50px;border-radius:50%;object-fit:cover;border:2px solid #2563EB;flex-shrink:0;">
                <div><div style="font-size:0.7rem;font-weight:800;color:#1D4ED8;text-transform:uppercase;">Rishi · Physics</div><div style="font-weight:700;font-size:0.95rem;color:#0F172A;">Maharishi Aththiri</div><div style="font-size:0.78rem;color:#475569;">SI Units &amp; Mechanics →</div></div>
              </a>
              <a href="{r}/gurus/?guru=rishi-kanadhar" style="display:flex;align-items:center;gap:12px;padding:14px;border-radius:14px;border:1px solid #BFDBFE;background:#FFFFFF;text-decoration:none;color:#0F172A;">
                <img src="{r}/assets/avatars/sapta_rishi.jpg" alt="Maharishi Kanadhar" style="width:50px;height:50px;border-radius:50%;object-fit:cover;border:2px solid #2563EB;flex-shrink:0;">
                <div><div style="font-size:0.7rem;font-weight:800;color:#1D4ED8;text-transform:uppercase;">Rishi · Chemistry</div><div style="font-weight:700;font-size:0.95rem;color:#0F172A;">Maharishi Kanadhar</div><div style="font-size:0.78rem;color:#475569;">Exact Equation Balancer →</div></div>
              </a>
              <a href="{r}/gurus/?guru=rishi-agaththiyar" style="display:flex;align-items:center;gap:12px;padding:14px;border-radius:14px;border:1px solid #BFDBFE;background:#FFFFFF;text-decoration:none;color:#0F172A;">
                <img src="{r}/assets/avatars/sapta_rishi.jpg" alt="Maharishi Agaththiyar" style="width:50px;height:50px;border-radius:50%;object-fit:cover;border:2px solid #2563EB;flex-shrink:0;">
                <div><div style="font-size:0.7rem;font-weight:800;color:#1D4ED8;text-transform:uppercase;">Rishi · Tamil &amp; Siddha</div><div style="font-weight:700;font-size:0.95rem;color:#0F172A;">Maharishi Agaththiyar</div><div style="font-size:0.78rem;color:#475569;">Ilakkanam &amp; Thirumurai →</div></div>
              </a>
              <a href="{r}/gurus/?guru=matha-pirami" style="display:flex;align-items:center;gap:12px;padding:14px;border-radius:14px;border:1px solid #FBCFE8;background:#FFFFFF;text-decoration:none;color:#0F172A;">
                <img src="{r}/assets/avatars/deity_saraswati.jpg" alt="Annai Pirami" style="width:50px;height:50px;border-radius:50%;object-fit:cover;border:2px solid #BE185D;flex-shrink:0;">
                <div><div style="font-size:0.7rem;font-weight:800;color:#BE185D;text-transform:uppercase;">Matha · Languages</div><div style="font-weight:700;font-size:0.95rem;color:#0F172A;">Annai Pirami</div><div style="font-size:0.78rem;color:#475569;">English, Tamil, Hindi &amp; Arts →</div></div>
              </a>
              <a href="{r}/gurus/?guru=matha-varahi" style="display:flex;align-items:center;gap:12px;padding:14px;border-radius:14px;border:1px solid #FBCFE8;background:#FFFFFF;text-decoration:none;color:#0F172A;">
                <img src="{r}/assets/avatars/deity_saraswati.jpg" alt="Annai Varahi" style="width:50px;height:50px;border-radius:50%;object-fit:cover;border:2px solid #BE185D;flex-shrink:0;">
                <div><div style="font-size:0.7rem;font-weight:800;color:#BE185D;text-transform:uppercase;">Matha · Biology &amp; Health</div><div style="font-weight:700;font-size:0.95rem;color:#0F172A;">Annai Varahi</div><div style="font-size:0.78rem;color:#475569;">Life Sciences &amp; Ayurveda →</div></div>
              </a>
              <a href="{r}/gurus/?guru=matha-samundi" style="display:flex;align-items:center;gap:12px;padding:14px;border-radius:14px;border:1px solid #FBCFE8;background:#FFFFFF;text-decoration:none;color:#0F172A;">
                <img src="{r}/assets/avatars/deity_saraswati.jpg" alt="Annai Samundi" style="width:50px;height:50px;border-radius:50%;object-fit:cover;border:2px solid #BE185D;flex-shrink:0;">
                <div><div style="font-size:0.7rem;font-weight:800;color:#BE185D;text-transform:uppercase;">Matha · Exam Calm</div><div style="font-weight:700;font-size:0.95rem;color:#0F172A;">Annai Samundi</div><div style="font-size:0.78rem;color:#475569;">Psychology &amp; Resilience →</div></div>
              </a>
              <a href="{r}/gurus/?guru=matha-mahesuwari" style="display:flex;align-items:center;gap:12px;padding:14px;border-radius:14px;border:1px solid #FBCFE8;background:#FFFFFF;text-decoration:none;color:#0F172A;">
                <img src="{r}/assets/avatars/deity_saraswati.jpg" alt="Annai Mahesuwari" style="width:50px;height:50px;border-radius:50%;object-fit:cover;border:2px solid #BE185D;flex-shrink:0;">
                <div><div style="font-size:0.7rem;font-weight:800;color:#BE185D;text-transform:uppercase;">Matha · Vedanta &amp; Saivam</div><div style="font-weight:700;font-size:0.95rem;color:#0F172A;">Annai Mahesuwari</div><div style="font-size:0.78rem;color:#475569;">Philosophy, Vedanta &amp; Saivam →</div></div>
              </a>
            </div>
          </div>
        </section>

        <!-- 3. BEYOND YOUTUBE: CLEAR FAMILY & CHILD STARTER GUIDE -->
        <section id="family-starter" class="gkl-family-section">
          <div class="vwa-container">
            <div class="gkl-eyebrow-crimson">✨ {bi("Much More Than YouTube · Built for Parents &amp; Kids", "YouTube காணொளிகளைத் தாண்டி · பெற்றோர் &amp; குழந்தைகளுக்காக", "केवल YouTube नहीं · माता-पिता और बच्चों के लिए संपूर्ण मंच", "YouTube మాత్రమే కాదు · తల్లిదండ్రులు &amp; పిల్లల కోసం పూర్తి వేదిక")}</div>
            <h2 class="gkl-h2-dark">{bi("Not sure where to start for your son or yourself? Pick an age below.", "உங்கள் மகனுக்கோ உங்களுக்கோ எங்கிருந்து தொடங்குவது? வயதைத் தேர்ந்தெடுங்கள்.")}</h2>
            <p class="gkl-sub-dark">{bi("In 10 seconds, see a simple, practical 15-minute daily plan — exact starter books, a helpful focus or parenting course, and school study support — with zero pressure.", "10 விநாடிகளில் எளிய 15 நிமிட அன்றாடத் திட்டத்தைப் பாருங்கள் — சரியான தொடக்க நூல்கள், கவனம்/பெற்றோர் பாடம் மற்றும் பள்ளிப் பாட உதவி.")}</p>

            <div class="gkl-starter-card">
              <div class="gkl-age-pills" role="tablist" aria-label="Choose Age or Family Member">
                <button type="button" class="gkl-age-pill" data-gkl-age="kids_4_7">🧸 {bi("Ages 4–7 (Little Learner)", "வயது 4–7 (மழலையர்)", "आयु 4–7 (नन्हा विद्यार्थी)", "వయస్సు 4–7 (చిన్నారి)")}</button>
                <button type="button" class="gkl-age-pill active" data-gkl-age="kids_8_11">🎒 {bi("Ages 8–11 (Primary School)", "வயது 8–11 (தொடக்கப் பள்ளி)", "आयु 8–11 (प्राथमिक)", "వయస్సు 8–11 (ప్రాథమికం)")}</button>
                <button type="button" class="gkl-age-pill" data-gkl-age="teens_12_15">📘 {bi("Ages 12–15 (Middle &amp; Teen)", "வயது 12–15 (நடுநிலை &amp; இளையோர்)", "आयु 12–15 (माध्यमिक)", "వయస్సు 12–15 (మాధ్యమికం)")}</button>
                <button type="button" class="gkl-age-pill" data-gkl-age="youth_16_22">🎓 {bi("Ages 16–22 (High School &amp; College)", "வயது 16–22 (மேல்நிலை &amp; கல்லூரி)", "आयु 16–22 (कॉलेज व युवा)", "వయస్సు 16–22 (ఇంటర్ &amp; కాలేజ్)")}</button>
                <button type="button" class="gkl-age-pill" data-gkl-age="parents_family">🏡 {bi("Parents &amp; Adults", "பெற்றோர் &amp; குடும்பம்", "अभिभावक एवं परिवार", "తల్లిదండ్రులు &amp; కుటుంబం")}</button>
              </div>
              <div id="gklStarterMount"></div>
            </div>

            <!-- 5 Clear Pillars Beyond YouTube -->
            <div style="margin-top:40px;">
              <div class="gkl-eyebrow-crimson">{bi("Everything Included Free Inside gurukuladesam.org", "gurukuladesam.org தளத்தில் இலவசமாகக் கிடைக்கும் 5 பகுதிகள்", "gurukuladesam.org के अंदर निःशुल्क उपलब्ध 5 स्तंभ", "gurukuladesam.org లో ఉచితంగా లభించే 5 ప్రధాన విభాగాలు")}</div>
              <h3 style="margin:0;font-family:var(--font-serif),'Noto Serif Tamil',Georgia,serif;font-size:1.55rem;color:var(--gkl-ink);">{bi("Five Ways This Site Helps Your Family Every Week", "வாரந்தோறும் உங்கள் குடும்பத்திற்கு உதவும் 5 வழிகள்")}</h3>
            </div>
            <div class="gkl-pillars-grid">
              <a class="gkl-pillar-card" href="{r}/books/" style="--pillar-accent:#B83814;">
                <div>
                  <div class="gkl-pillar-emoji">📚</div>
                  <h3>{bi(f"{total_books_num} Illustrated Books", f"{total_books_num} படக்கதைப் பாடநூல்கள்", f"{total_books_num} सचित्र पुस्तकें", f"{total_books_num} సచిత్ర పుస్తకాలు")}</h3>
                  <p>{bi("Stories, virtues, epics, saints, yoga &amp; heritage with Flipbook reader, audio read-aloud &amp; printable PDFs.", "கதைகள், நற்பண்பு, இதிகாசம், மகான்கள் &amp; யோகம் — Flipbook, ஒலி &amp; அச்சு PDF உடன்.")}</p>
                </div>
                <span class="gkl-pillar-link">{bi("Browse Books →", "நூல்களைக் காண்க →")}</span>
              </a>
              <a class="gkl-pillar-card" href="{r}/boards/" style="--pillar-accent:#1D4ED8;">
                <div>
                  <div class="gkl-pillar-emoji">🏫</div>
                  <h3>{bi("Classes 1–12 School Boards", "வகுப்பு 1–12 பள்ளிப் பாடங்கள்", "कक्षा 1–12 स्कूल बोर्ड", "1–12 తరగతుల స్కూల్ బోర్డులు")}</h3>
                  <p>{bi("Free local study guides for CBSE/NCERT, Tamil Nadu Samacheer Kalvi, ICSE &amp; Indian State Boards.", "CBSE, தமிழ்நாடு சமச்சீர் கல்வி, ICSE &amp; மாநில வாரியங்களுக்கான இலவசப் பாட வழிகாட்டிகள்.")}</p>
                </div>
                <span class="gkl-pillar-link">{bi("Open School Boards →", "பள்ளிப் பாடங்கள் →")}</span>
              </a>
              <a class="gkl-pillar-card" href="{r}/courses/" style="--pillar-accent:#0F6E52;">
                <div>
                  <div class="gkl-pillar-emoji">🪷</div>
                  <h3>{bi("108 Real-Life &amp; Family Courses", "108 வாழ்வியல் &amp; குடும்பப் பாடங்கள்", "108 जीवन एवं पारिवारिक पाठ", "108 జీవన &amp; కుటుంబ కోర్సులు")}</h3>
                  <p>{bi("Practical help for gaming/screen balance, exam calm, respect, mindful parenting, marriage &amp; stress relief.", "திரைப் பழக்கம், தேர்வு பயம், பெற்றோரியல், இல்லற ஒற்றுமை &amp; மன அழுத்தத்திற்கான நடைமுறைப் பாடங்கள்.")}</p>
                </div>
                <span class="gkl-pillar-link">{bi("Explore Courses →", "பாடங்களைக் காண்க →")}</span>
              </a>
              <a class="gkl-pillar-card" href="{r}/classroom/" style="--pillar-accent:#6D28D9;">
                <div>
                  <div class="gkl-pillar-emoji">👩‍🏫</div>
                  <h3>{bi("Animated Classes &amp; AI Teacher", "அனிமேஷன் வகுப்பு &amp; AI ஆசிரியர்", "एनिमेटेड कक्षाएँ व AI शिक्षक", "యానిమేటెడ్ తరగతులు &amp; AI గురువు")}</h3>
                  <p>{bi("Calm lessons by Teacher Lotus &amp; Guru, weekly parent-visible live Q&amp;A, and a safe 24/7 AI Teacher.", "ஆசிரியை தாமரை &amp; குரு வகுப்புகள், வாராந்திர நேரலை கேள்வி–பதில் &amp; பாதுகாப்பான AI ஆசிரியர்.")}</p>
                </div>
                <span class="gkl-pillar-link">{bi("Visit Classroom →", "வகுப்பறைக்குச் செல்க →")}</span>
              </a>
              <a class="gkl-pillar-card" href="{r}/parent/" style="--pillar-accent:#9A5B13;">
                <div>
                  <div class="gkl-pillar-emoji">👨‍👩‍👦</div>
                  <h3>{bi("Parent Hub &amp; Calm Sanctuary", "பெற்றோர் பகுதி &amp; அக அமைதி", "अभिभावक कक्ष एवं शांति गृह", "పేరెంట్ హబ్ &amp; శాంతి నిలయం")}</h3>
                  <p>{bi("Track your child's reading stars, view Q&amp;A logs, and use the 60-Second Calm Reset whenever home feels busy.", "குழந்தையின் வாசிப்பு நட்சத்திரங்கள், கேள்விப் பதிவு &amp; 60-விநாடி அமைதிப் பயிற்சி.")}</p>
                </div>
                <span class="gkl-pillar-link">{bi("Open Parent Hub →", "பெற்றோர் பகுதி →")}</span>
              </a>
            </div>
          </div>
        </section>

        <!-- 4. @GURU-KULA-DESAM SACRED MEDIA & MUSIC PAVILION -->
        <section id="media-pavilion" class="gkl-media-section">
          <div class="vwa-container">
            <div class="gkl-media-head">
              <div>
                <div class="gkl-eyebrow-gold">🎬 {bi("@guru-kula-desam YouTube Theater &amp; Music Pavilion", "@guru-kula-desam காணொளி அரங்கம் &amp; பக்தி இசை மண்டபம்", "@guru-kula-desam वीडियो थियेटर एवं भक्ति संगीत मंच", "@guru-kula-desam వీడియో థియేటర్ &amp; భక్తి సంగీత వేదిక")}</div>
                <h2 class="gkl-h2-light">{bi("Devotional Music, Thala Varalaru &amp; Sacred Series", "பக்திப் பாடல்கள், கோயில் தல வரலாறு &amp; புராணத் தொடர்கள்", "भक्ति गीत, मंदिर इतिहास (स्थल पुराण) एवं पावन शृंखलाएँ", "భక్తి పాటలు, ఆలయ స్థల పురాణాలు &amp; ధారావాహికలు")}</h2>
                <p class="gkl-sub-light">{bi("Watch and listen right here without YouTube distractions — devotional songs by deity, 36 Tamil temple histories, Thirukkural explanations, Devi Bhagavatam &amp; 63 Nayanmargal.", "கவனச் சிதறலின்றி இங்கேயே காணலாம் &amp; கேட்கலாம் — இறைவன் வாரியான பக்திப் பாடல்கள், 36 கோயில் தல வரலாறு, திருக்குறள், தேவி பாகவதம் &amp; 63 நாயன்மார்கள்.")}</p>
              </div>
              <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;">
                <span id="gklMediaStatus" style="font-size:0.82rem;color:#F6DF9C;font-weight:700;"></span>
                <a class="gkl-btn gkl-btn-glass gkl-btn-sm" href="{r}/videos/">{bi("All Videos →", "அனைத்துக் காணொளிகள் →")}</a>
                <a class="gkl-btn gkl-btn-gold gkl-btn-sm" href="{r}/audio/">{bi("♪ Continuous Music →", "♪ தடையற்ற இசை →")}</a>
              </div>
            </div>

            <!-- 5 Media Category Tabs -->
            <div class="gkl-media-tabs" role="tablist" aria-label="YouTube Series Categories">
              <button type="button" class="gkl-media-tab active" data-gkl-media-tab="music">🎵 {bi("Devotional Music Videos", "பக்திப் பாடல்கள்", "भक्ति संगीत वीडियो", "భక్తి సంగీత వీడియోలు")}</button>
              <button type="button" class="gkl-media-tab" data-gkl-media-tab="thala">🛕 {bi("Thala Varalaru (36 Temples)", "கோயில் தல வரலாறு (36)", "मंदिर इतिहास (36 स्थल)", "ఆలయ స్థల పురాణాలు (36)")}</button>
              <button type="button" class="gkl-media-tab" data-gkl-media-tab="thirukkural">📜 {bi("Thirukkural Series", "திருக்குறள் தொடர்", "तिरुक्कुरल शृंखला", "తిరుక్కురళ్ ధారావాహిక")}</button>
              <button type="button" class="gkl-media-tab" data-gkl-media-tab="series">📖 {bi("Puranas &amp; Sacred Stories", "புராணங்கள் &amp; நாயன்மார்கள்", "पुराण एवं पावन कथाएँ", "పురాణాలు &amp; పవిత్ర కథలు")}</button>
              <button type="button" class="gkl-media-tab" data-gkl-media-tab="more">✨ {bi("More Wisdom Channels", "பிற ஞானத் தொடர்கள்", "अन्य ज्ञान चैनल", "ఇతర జ్ఞాన ఛానెల్లు")}</button>
            </div>

            <!-- Sub-Playlist Filter Chips -->
            <div id="gklSubPlaylistBar" class="gkl-subplaylist-bar"></div>

            <!-- Live Video Cards Grid -->
            <div id="gklVideoGrid" class="gkl-video-grid">
              <div class="gkl-empty-state" style="grid-column:1/-1;">{bi("Loading @guru-kula-desam music videos, temple histories &amp; series…", "@guru-kula-desam பக்திப் பாடல்கள், தல வரலாறு &amp; தொடர்கள் ஏற்றப்படுகின்றன…")}</div>
            </div>

            <div class="gkl-media-foot">
              <button type="button" id="gklMediaMoreBtn" class="gkl-btn gkl-btn-glass gkl-btn-sm" style="display:none;">{bi("Load More Videos", "மேலும் காணொளிகள் காண்க")}</button>
              <div style="display:flex;gap:10px;flex-wrap:wrap;margin-left:auto;">
                <a class="gkl-btn gkl-btn-glass gkl-btn-sm" href="https://www.youtube.com/@guru-kula-desam" target="_blank" rel="noopener">{bi("Visit @guru-kula-desam on YouTube ↗", "@guru-kula-desam YouTube சேனல் ↗")}</a>
                <a class="gkl-btn gkl-btn-gold gkl-btn-sm" href="{r}/videos/">{bi("Open Full Video Theater →", "முழு காணொளி அரங்கம் →")}</a>
              </div>
            </div>
          </div>
        </section>

        <!-- 5. SIMPLE 3-STEP JOIN INVITATION FOR PARENTS & CHILDREN -->
        <section class="gkl-join-section">
          <div class="vwa-container">
            <div class="gkl-join-box">
              <div class="gkl-eyebrow-gold">🙏 {bi("Simple, Calm &amp; 100% Free to Join", "எளிமையானது, அமைதியானது &amp; 100% இலவசம்", "सरल, शांत एवं 100% निःशुल्क प्रवेश", "సులభం, ప్రశాంతం &amp; 100% ఉచితం")}</div>
              <h2 class="gkl-h2-light">{bi("How to Start Today for Yourself or Your Child", "உங்களுக்கோ உங்கள் குழந்தைக்கோ இன்று எவ்வாறு தொடங்குவது?")}</h2>
              <p class="gkl-sub-light">{bi("No fees, no ads, and no complicated setup. Just three simple steps to make Guru Kula Desam a helpful part of your family's daily routine.", "கட்டணம் இல்லை, விளம்பரம் இல்லை, சிக்கல் இல்லை. உங்கள் குடும்பத்தின் அன்றாட வாழ்வில் இணைத்துக்கொள்ள 3 எளிய படிகள்.")}</p>

              <div class="gkl-steps-grid">
                <div class="gkl-step-card">
                  <div class="gkl-step-num">1</div>
                  <h3>{bi("Browse Anything Freely", "எதையும் தடையின்றிப் படியுங்கள்")}</h3>
                  <p>{bi(f"Open any of the {total_books_num} books, school guides, counseling courses, or devotional videos immediately — no sign-up required just to explore.", f"{total_books_num} நூல்கள், பள்ளி வழிகாட்டிகள், ஆலோசனைப் பாடங்கள் அல்லது காணொளிகள் எதையும் உடனே திறந்து பார்க்கலாம்.")}</p>
                </div>
                <div class="gkl-step-card">
                  <div class="gkl-step-num">2</div>
                  <h3>{bi("Enroll Free in 30 Seconds", "30 விநாடிகளில் இலவசப் பதிவு")}</h3>
                  <p>{bi("Create a free Student or Parent Learner ID (or sign in with Google) so your child earns reading stars, badges, and saved progress across devices.", "மாணவர் அல்லது பெற்றோர் இலவசப் பதிவு (அல்லது Google உள்நுழைவு) செய்தால் உங்கள் குழந்தையின் நட்சத்திரங்கள் &amp; முன்னேற்றம் சேமிக்கப்படும்.")}</p>
                </div>
                <div class="gkl-step-card">
                  <div class="gkl-step-num">3</div>
                  <h3>{bi("Enjoy 15 Peaceful Minutes a Day", "தினமும் 15 அமைதியான நிமிடங்கள்")}</h3>
                  <p>{bi("Read a story chapter together, ask the AI Teacher school doubts, listen to morning songs, and watch your child's focus and calm grow week by week.", "தினமும் 15 நிமிடம் கதை படித்தல், AI ஆசிரியரிடம் கேள்வி கேட்டல் &amp; காலைப் பாடல்கள் — கவனம் &amp; அமைதி வளர்வதைக் காணுங்கள்.")}</p>
                </div>
              </div>

              <div style="display:flex;flex-wrap:wrap;gap:12px;align-items:center;">
                <a class="gkl-btn gkl-btn-gold" href="{r}/enroll/">{bi("✨ Enroll Yourself or Your Child (Free) →", "✨ உங்களை அல்லது உங்கள் குழந்தையை இலவசமாகச் சேர்க்க →")}</a>
                <a class="gkl-btn gkl-btn-glass" href="{r}/assessment/">{bi("🎯 Take 90-Sec Child Placement Guide", "🎯 90-விநாடி குழந்தை திறன் வழிகாட்டி")}</a>
                <a class="gkl-btn gkl-btn-glass" href="{r}/academy/">{bi("🏛️ View Full 7-Level Academy Overview", "🏛️ 7-நிலை கழக விவரப் பக்கம்")}</a>
              </div>
            </div>
          </div>
        </section>

          </div><!-- /#gklLibraryPane -->

          <!-- UNIVERSAL 86% NEAR-FULLSCREEN POPUP STAGE (BOOK READER + YOUTUBE THEATER + EMBEDDED PAGES) -->
          <div id="gklStageBackdrop" class="gkl-stage-backdrop" role="dialog" aria-modal="true" aria-label="Guru Kula Desam Theater and Book Reader">
            <div class="gkl-stage-shell">
              <div class="gkl-stage-bar">
                <div class="gkl-stage-left">
                  <span id="gklStageKind" class="gkl-stage-kind">📚 Reader</span>
                  <div id="gklStageTitle" class="gkl-stage-title">Guru Kula Desam</div>
                </div>
                <div id="gklStageTabs" class="gkl-stage-tabs" style="display:none;"></div>
                <div class="gkl-stage-right">
                  <a id="gklStageDrill" class="gkl-stage-drill" href="#">Open Original Page ↗</a>
                  <button id="gklStageClose" class="gkl-stage-close" type="button" aria-label="Close popup">✕</button>
                </div>
              </div>
              <div id="gklStageBody" class="gkl-stage-body"></div>
            </div>
          </div>
        </div><!-- /#gklFrontRoot -->
        '''
        return render_shell(
            rel_path,
            "Guru Kula Desam — Grand Virtual Library, Netflix Browse & Free Family School | குரு குல தேசம்",
            f"Walk open wooden shelves or Netflix-browse {total_books_num} free illustrated books (with 86% live Book Reader), Classes 1–12 Indian school guides, 108 student & family courses, 24/7 AI Teacher, and @guru-kula-desam devotional music, Thala Varalaru temple histories & sacred series.",
            "home",
            body,
            academy,
            extra_head=f'<link rel="stylesheet" href="{r}/assets/css/grand-library-home.css?v=2.2">',
            extra_scripts=f'<script src="{r}/assets/js/grand-library-home.js?v=3.0" defer></script>',
        )

    write_page("index.html", build_grand_library_home_html("index.html", default_mode="library"))
    write_page("browse/index.html", build_grand_library_home_html("browse/index.html", default_mode="netflix"))
    write_page("academy/index.html", build_academy_overview_html("academy/index.html"))
    generated.extend(["index.html", "browse/index.html", "academy/index.html"])
    if only_home:
        print("SUCCESS: Regenerated Grand Library + Netflix Infinite front face (index.html & browse/index.html) and preserved Academy Overview (academy/index.html)!")
        return

    # =====================================================================
    # 2. NEW DEDICATED PAGE: CHILD & LEARNER ASSESSMENT (/assessment/)
    # =====================================================================
    as_path = "assessment/index.html"
    as_r = rel_root(as_path)
    as_body = f'''
    <section class="vwa-section-sm" style="border-bottom:1px solid var(--border);background:var(--bg-soft);">
      <div class="vwa-container">
        <nav class="vwa-breadcrumb"><a href="{as_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <span>{bi("Child & Learner Assessment", "மாணவர் திறன் மதிப்பீடு")}</span></nav>
        <div class="vwa-eyebrow">{bi("Personalized Curriculum Diagnostic", "தனிப்பயன் பாடத்திட்ட மதிப்பீடு")}</div>
        <h1 class="vwa-h1">{bi("Find the Right Starting Level & Courses", "குழந்தைக்கான சரியான நிலை & நூல்களைக் கண்டறியுங்கள்")}</h1>
        <p class="vwa-lead">{bi("Evaluate age, current understanding, interest level, motivation style, and short-term/long-term goals to generate a tailored Mandatory Core + Elective roadmap in 90 seconds.", "மாணவரின் வயது, தற்போதைய புரிதல், ஆர்வம், ஊக்கம் மற்றும் குறுகிய–நீண்ட கால இலக்குகளின் அடிப்படையில் பொருத்தமான நிலை, கட்டாய நூல்கள் மற்றும் விருப்ப நூல்களை 90 விநாடிகளில் பரிந்துரைக்கிறது.")}</p>
      </div>
    </section>

    <section class="vwa-section-sm">
      <div class="vwa-container">
        <form id="vwaAssessForm" class="vwa-card" style="margin-bottom:32px;">
          <div style="display:grid;grid-template-columns:repeat(3, 1fr);gap:20px;" class="vwa-pillars">
            <div class="vwa-field">
              <label for="vaName">{bi("1. Learner Name", "1. மாணவர் பெயர்")}</label>
              <input id="vaName" type="text" placeholder="e.g., Ananya / Aarav" data-placeholder-en="e.g., Ananya / Aarav" data-placeholder-ta="எ.கா. அனன்யா / ஆரவ்">
            </div>
            <div class="vwa-field">
              <label for="vaAge">{bi("2. Learner Age Band", "2. மாணவர் வயது")}</label>
              <select id="vaAge">
                {opt4("5-7", "Ages 5–7 (Early Childhood)", "வயது 5–7 (மழலையர்)", "आयु 5–7 वर्ष (बाल्यकाल)", "వయస్సు 5–7 (బాల్యం)")}
                {opt4("8-10", "Ages 8–10 (Primary)", "வயது 8–10 (தொடக்கநிலை)", "आयु 8–10 वर्ष (प्राथमिक)", "వయస్సు 8–10 (ప్రాథమికం)", True)}
                {opt4("11-13", "Ages 11–13 (Pre-Teen)", "வயது 11–13 (நடுநிலை)", "आयु 11–13 वर्ष (पूर्व-किशोर)", "వయస్సు 11–13 (మాధ్యమికం)")}
                {opt4("14-17", "Ages 14–17 (High School)", "வயது 14–17 (உயர்நிலை)", "आयु 14–17 वर्ष (उच्च विद्यालय)", "వయస్సు 14–17 (ఉన్నత పాఠశాల)")}
                {opt4("18+", "Ages 18+ (Young Adult / Parent)", "வயது 18+ (இளைஞர் / பெற்றோர்)", "आयु 18+ (युवा / अभिभावक)", "వయస్సు 18+ (యువత / తల్లిదండ్రులు)")}
              </select>
            </div>
            <div class="vwa-field">
              <label for="vaUnderstanding">{bi("3. Current Understanding & Background", "3. தற்போதைய புரிதல் நிலை")}</label>
              <select id="vaUnderstanding">
                {opt4("1", "Beginner — New to Vedic/Tamil stories & concepts", "தொடக்கநிலை — வேத/தமிழ் கதைகளுக்குப் புதியவர்", "आरंभिक — वैदिक/तमिल कथाओं में नए", "ప్రారంభకులు — వేద/తమిళ కథలకు కొత్త")}
                {opt4("2", "Familiar — Knows festivals, basic stories & family values", "பழக்கமானவர் — திருவிழாக்கள் & குடும்ப மதிப்புகள் அறிவர்", "परिचित — पर्व, मूल कथाएँ एवं पारिवारिक मूल्य जानते हैं", "పరిచయం ఉంది — పండుగలు, కథలు & కుటుంబ విలువలు తెలుసు", True)}
                {opt4("3", "Active — Reads stories/slokas & asks deeper 'why' questions", "சுறுசுறுப்பானவர் — கதைகள்/ஸ்லோகங்கள் படித்து ஆழமாகக் கேட்பார்", "सक्रिय — कथाएँ/श्लोक पढ़ते हैं और गहरे प्रश्न पूछते हैं", "చురుకైనవారు — కథలు/శ్లోకాలు చదివి లోతైన ప్రశ్నలు అడుగుతారు")}
                {opt4("4", "Advanced — Ready for Upanishads, Yoga Sutras & Shastras", "மேம்பட்டவர் — உபநிடதம், யோக சூத்திரம் & சாத்திரங்களுக்குத் தயார்", "उन्नत — उपनिषद, योग सूत्र एवं शास्त्रों के लिए तैयार", "ఉన్నత స్థాయి — ఉపనిషత్తులు, యోగ సూత్రాలు & శాస్త్రాలకు సిద్ధం")}
              </select>
            </div>
          </div>

          <div style="display:grid;grid-template-columns:repeat(3, 1fr);gap:20px;margin-top:8px;" class="vwa-pillars">
            <div class="vwa-field">
              <label for="vaMotivation">{bi("4. Current Interest & Motivation", "4. ஆர்வமும் ஊக்கமும்")}</label>
              <select id="vaMotivation">
                {opt4("gentle", "Needs gentle engagement (currently distracted by screens)", "மென்மையான ஊக்கம் தேவை (திரை கவனச்சிதறல் உள்ளது)", "सौम्य जुड़ाव की आवश्यकता (स्क्रीन भटकाव से जूझ रहे हैं)", "సున్నితమైన ప్రోత్సాహం అవసరం (స్క్రీన్ వ్యాకులత ఉంది)")}
                {opt4("curious", "Curious — Enjoys stories & discussions with parents", "ஆர்வமுள்ளவர் — கதைகள் & பெற்றோர் உரையாடலை விரும்புவார்", "जिज्ञासु — कथाओं और अभिभावक संवाद का आनंद लेते हैं", "జిజ్ఞాస గలవారు — కథలు & తల్లిదండ్రులతో చర్చలను ఇష్టపడతారు", True)}
                {opt4("driven", "Self-motivated — Eager for deeper dharma & study", "சுய ஊக்கம் — ஆழமான தர்மம் & படிப்பில் ஆர்வம்", "स्व-प्रेरित — गहन धर्म एवं अध्ययन के इच्छुक", "స్వయం ప్రేరితులు — లోతైన ధర్మం & అధ్యయనంపై ఆసక్తి")}
              </select>
            </div>
            <div class="vwa-field">
              <label for="vaLongTerm">{bi("5. Long-Term Goal (3–10+ Years)", "5. நீண்ட கால இலக்கு (3–10+ ஆண்டுகள்)")}</label>
              <select id="vaLongTerm">
                {opt4("character", "Grounded character & ethical family life (Illara Dharma)", "நற்பண்பு & அறவழி இல்லற வாழ்வு", "सुदृढ़ चरित्र एवं नैतिक गृहस्थ जीवन", "సత్ప్రవర్తన & ధర్మబద్ధ కుటుంబ జీవనం", True)}
                {opt4("bhakti", "Deep Bhakti, stotras & living cultural roots", "ஆழ்ந்த பக்தி, தோத்திரங்கள் & பண்பாட்டு வேர்கள்", "गहन भक्ति, स्तोत्र एवं सांस्कृतिक जड़ें", "లోతైన భక్తి, స్తోత్రాలు & సాంస్కృతిక మూలాలు")}
                {opt4("yoga", "Discipline, Yoga (Iyamam–Niyamam) & inner steadiness", "கட்டுப்பாடு, யோகம் (யமம்–நியமம்) & மன உறுதி", "अनुशासन, योग (यम-नियम) एवं आंतरिक स्थिरता", "క్రమశిక్షణ, యోగం (యమ-నియమాలు) & మనోధైర్యం")}
                {opt4("vedanta", "Upanishads, Darshanas & philosophical clarity (Gnana)", "உபநிடதங்கள், தரிசனங்கள் & தத்துவத் தெளிவு (ஞானம்)", "उपनिषद, दर्शन एवं दार्शनिक स्पष्टता (ज्ञान)", "ఉపనిషత్తులు, దర్శనాలు & తాత్విక స్పష్టత (జ్ఞానం)")}
                {opt4("fellowship", "Complete lifelong Mastery & Scholar Fellowship", "முழு வாழ்நாள் தேர்ச்சி & பேரறிஞர் ஆய்வு", "संपूर्ण आजीवन निपुणता एवं विद्वान अध्येतावृत्ति", "సంపూర్ణ ఆజీవన ప్రావీణ్యం & పరిశోధన ఫెలోషిప్")}
              </select>
            </div>
            <div class="vwa-field">
              <label for="vaTime">{bi("6. Realistic Weekly Time Available", "6. வாரத்திற்கு ஒதுக்கக்கூடிய நேரம்")}</label>
              <select id="vaTime">
                {opt4("light", "1–1.5 hours / week (Gentle pace)", "1–1.5 மணி / வாரம் (மெதுவான வேகம்)", "1–1.5 घंटे / सप्ताह (सहज गति)", "1–1.5 గంటలు / వారం (సులభ వేగం)")}
                {opt4("steady", "2–3 hours / week (Steady rhythm)", "2–3 மணி / வாரம் (சீரான ஒழுக்கம்)", "2–3 घंटे / सप्ताह (स्थिर लय)", "2–3 గంటలు / వారం (స్థిరమైన వేగం)", True)}
                {opt4("deep", "4+ hours / week (Deep immersion)", "4+ மணி / வாரம் (ஆழமான ஆய்வு)", "4+ घंटे / सप्ताह (गहन अध्ययन)", "4+ గంటలు / వారం (లోతైన అధ్యయనం)")}
              </select>
            </div>
          </div>

          <div style="margin-top:16px;padding-top:18px;border-top:1px solid var(--border);">
            <div style="font-size:0.84rem;font-weight:700;color:var(--ink);margin-bottom:10px;">{bi("Short-Term Priorities (Next 6–12 Months — Select all that matter most):", "குறுகிய கால இலக்குகள் (அடுத்த 6–12 மாதங்கள் — முக்கியமானவற்றைத் தேர்ந்தெடுக்கவும்):")}</div>
            <div class="vwa-plan-grid" style="margin-top:0;">
              <label class="vwa-plan-item"><input type="checkbox" name="vaShort" value="focus" checked><div><strong>{bi("Focus & Freedom from Screen Distraction", "கவன ஒருமைப்பாடு & திரைச் சிதறல் குறைப்பு")}</strong></div></label>
              <label class="vwa-plan-item"><input type="checkbox" name="vaShort" value="respect" checked><div><strong>{bi("Respect for Parents, Gratitude & Daily Habits", "பெற்றோர் மரியாதை, நன்றி & அன்றாட நற்பழக்கம்")}</strong></div></label>
              <label class="vwa-plan-item"><input type="checkbox" name="vaShort" value="heroes"><div><strong>{bi("Cultural Roots, Puranas & Ramayana / Mahabharata", "பண்பாட்டு வேர்கள், புராணங்கள் & இதிகாசங்கள்")}</strong></div></label>
              <label class="vwa-plan-item"><input type="checkbox" name="vaShort" value="bhakti"><div><strong>{bi("Devotion, Sacred Stotras & Guru/Pathi Bhakti", "பக்தி நெறி, ஸ்தோத்திரங்கள் & குரு–பதி பக்தி")}</strong></div></label>
              <label class="vwa-plan-item"><input type="checkbox" name="vaShort" value="leadership"><div><strong>{bi("Civic Wisdom, Ethical Wealth & Leadership", "அறவழி வாழ்வியல், பொருளியல் & தலைமைத்துவம்")}</strong></div></label>
              <label class="vwa-plan-item"><input type="checkbox" name="vaShort" value="emotional"><div><strong>{bi("Emotional Calmness & Clear Discernment", "மன அமைதி, உணர்வு சமநிலை & மெய்யறிவு")}</strong></div></label>
            </div>
          </div>

          <div style="margin-top:24px;display:flex;gap:12px;align-items:center;flex-wrap:wrap;">
            <button type="submit" class="vwa-btn vwa-btn-crimson">{bi("Generate Personalized Course Recommendation →", "தனிப்பயன் பாடப் பரிந்துரையை உருவாக்கு →")}</button>
            <span style="font-size:0.82rem;color:var(--ink-muted);">{bi("100% private · Runs instantly in your browser · Automatically saves to Study Plan", "100% தனிப்பட்டது · உடனடிப் பரிந்துரை · பாடத்திட்டத்தில் தானாகச் சேமிக்கப்படும்")}</span>
          </div>
        </form>

        <div id="vwaAssessReport" style="display:none;" aria-live="polite"></div>
      </div>
    </section>
    '''
    write_page(
        as_path,
        render_shell(
            as_path,
            "Child & Learner Assessment | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.",
            "Evaluate your child's age, understanding, interest, motivation, and short-term/long-term goals for tailored Vedic Wisdom Institute course recommendations.",
            "assessment",
            as_body,
            academy,
        ),
    )
    generated.append(as_path)

    # =====================================================================
    # 3. ALL 7 LEVELS OVERVIEW (/levels/)
    # =====================================================================
    def build_levels_index():
        rel_path = "levels/index.html"
        r = rel_root(rel_path)
        sections = []
        for cert in academy["certifications"]:
            rows = []
            for ln in cert["levels"]:
                l = levels_map[ln]
                pal = LEVEL_PALETTE[ln]
                core_en = ", ".join(book_map[str(k)]["title_en"].split("—")[0].strip() for k in l["mandatory_books"] if str(k) in book_map)
                core_ta = ", ".join(book_map[str(k)]["title_ta"] for k in l["mandatory_books"] if str(k) in book_map)
                rows.append(f'''<a class="vwa-level-row" href="{r}/levels/{l["slug"]}/" style="border-left:5px solid {pal["ribbon"] if ln != 7 else "#94A3B8"};">
                  <div class="vwa-level-badge-block">
                    <span style="display:inline-flex;align-items:center;gap:8px;font-size:0.74rem;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:var(--ink-muted);">
                      <span class="vwa-dot" style="background:{pal["ribbon"]};border:1px solid {pal["dot_border"]};"></span>
                      {bi(f"Level {ln} · {e(l['color_name'])}", f"நிலை {ln} · {e(l['color_ta'].split('(')[0].strip())}")}
                    </span>
                    <strong style="font-family:var(--font-display);font-size:1.25rem;">{bi(e(l["duration_en"]), e(l["duration_ta"]))}</strong>
                    <span style="font-size:0.8rem;color:var(--crimson);font-weight:600;">{bi(e(l.get("age_band","")), e(l.get("age_band_ta", l.get("age_band",""))))}</span>
                    <span style="font-size:0.78rem;color:var(--ink-muted);">{bi(e(l.get("weekly_hours","")), e(l.get("weekly_hours_ta", l.get("weekly_hours",""))))}</span>
                  </div>
                  <div>
                    <h3 class="vwa-h3" style="margin-bottom:6px;">{bi(e(l["rank_en"]), e(l["rank_ta"].split("(")[0].strip()))}</h3>
                    <p style="margin:0 0 10px;color:var(--ink-2);font-size:0.92rem;">{bi(e(l["meaning_en"]), e(l.get("meaning_ta", l["meaning_en"])))}</p>
                    <div style="font-size:0.81rem;color:var(--ink-muted);">
                      <strong style="color:var(--ink);">{bi(f"Mandatory Core ({len(l['mandatory_books'])}):", f"கட்டாய நூல்கள் ({len(l['mandatory_books'])}):")}</strong> {bi(e(core_en), e(core_ta))}
                    </div>
                  </div>
                  <span class="vwa-btn vwa-btn-outline vwa-btn-sm">{bi(f"Open Level {ln} →", f"நிலை {ln} →")}</span>
                </a>''')
            sections.append(f'''<div style="margin-bottom:48px;">
              <div style="margin-bottom:18px;">
                <div class="vwa-eyebrow" style="margin-bottom:6px;">{bi(e(cert["duration_label"]), e(cert.get("duration_label_ta", cert["duration_label"])))}</div>
                <h2 class="vwa-h2" style="margin-bottom:4px;">{bi(e(cert["name_en"]), e(cert["name_ta"]))}</h2>
                <p style="margin:0;color:var(--ink-2);max-width:72ch;">{bi(e(cert["summary_en"]), e(cert.get("summary_ta", cert["summary_en"])))}</p>
              </div>
              <div class="vwa-level-row-list">{''.join(rows)}</div>
            </div>''')

        body = f'''
        <section class="vwa-section-sm" style="border-bottom:1px solid var(--border);background:var(--bg-soft);">
          <div class="vwa-container" style="display:flex;justify-content:space-between;align-items:flex-end;gap:24px;flex-wrap:wrap;">
            <div>
              <nav class="vwa-breadcrumb"><a href="{r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <span>{bi("7-Level Progression", "7-நிலை பயணம்")}</span></nav>
              <div class="vwa-eyebrow">{bi("24.5-Year Lifelong Maturation", "24.5 ஆண்டு வளர்ச்சிப் பாதை")}</div>
              <h1 class="vwa-h1">{bi("The Seven Levels of Vedic Wisdom", "வேத ஞானத்தின் ஏழு நிலைகள்")}</h1>
              <p class="vwa-lead">{bi("From grounded Brown roots to Pure White fellowship—each level carries its own crest, duration, Mandatory Core texts, and Parent-Chosen Electives.", "பழுப்பு நிற அடித்தளம் முதல் தூய வெண்மை நிறைவு வரை—ஒவ்வொரு நிலைக்கும் தனித்தனி கட்டாய மற்றும் விருப்ப நூல்கள்.")}</p>
            </div>
            <a class="vwa-btn vwa-btn-crimson" href="{r}/assessment/">{bi("Take Child Assessment →", "மாணவர் திறன் மதிப்பீடு →")}</a>
          </div>
        </section>

        <section class="vwa-section-sm">
          <div class="vwa-container">
            <div class="gkd-ch-infographic-mount" data-ig-pack="site_hubs" data-ig-index="0" style="margin-bottom:26px;"></div>
            <div class="vwa-finder-box" id="vwaLevelFinder">
              <div id="placement-finder" style="display:flex;justify-content:space-between;align-items:center;gap:14px;flex-wrap:wrap;margin-bottom:14px;">
                <div>
                  <div class="vwa-eyebrow" style="margin-bottom:4px;">{bi("Quick Placement", "விரைவு நிலைத் தேர்வு")}</div>
                  <h2 class="vwa-h3" style="margin:0;">{bi("Which Level Fits Your Child?", "உங்கள் குழந்தைக்கு எந்த நிலை பொருந்தும்?")}</h2>
                </div>
                <div class="vwa-pills">
                  <button type="button" class="vwa-pill active" data-age-pick="5-8">{bi("Ages 5–8", "வயது 5–8")}</button>
                  <button type="button" class="vwa-pill" data-age-pick="9-12">{bi("Ages 9–12", "வயது 9–12")}</button>
                  <button type="button" class="vwa-pill" data-age-pick="13-17">{bi("Ages 13–17", "வயது 13–17")}</button>
                  <button type="button" class="vwa-pill" data-age-pick="adult">{bi("Adults", "பெரியவர்கள்")}</button>
                </div>
              </div>
              <div id="vwaFinderOut" class="vwa-finder-result" aria-live="polite"></div>
            </div>
            {''.join(sections)}
          </div>
        </section>
        '''
        write_page(rel_path, render_shell(rel_path, "7-Level Progression | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "Explore all 7 levels of Vedic Wisdom Institute.", "levels", body, academy))
        generated.append(rel_path)

    build_levels_index()

    # =====================================================================
    # 4. 7 DEDICATED LEVEL PAGES (/levels/level-1-seeker/ ... level-7-fellow/)
    # =====================================================================
    for idx, l in enumerate(levels):
        ln = l["level"]
        rel_path = f"levels/{l['slug']}/index.html"
        r = rel_root(rel_path)
        pal = LEVEL_PALETTE[ln]
        mentor = bi("Teacher Lotus", "ஆசிரியை தாமரை") if ln <= 4 else bi("Guru (Guru Kula Desam)", "குரு (குரு குல தேசம்)")
        core_cards = "\n".join(render_book_card(book_map[str(k)], level_by_book, levels_map, r) for k in l["mandatory_books"] if str(k) in book_map)
        elec_cards = "\n".join(render_book_card(book_map[str(k)], level_by_book, levels_map, r) for k in l["elective_books"] if str(k) in book_map)
        prev_link = f'<a class="vwa-btn vwa-btn-outline" href="{r}/levels/{levels[idx-1]["slug"]}/">← {bi(f"Level {ln-1}", f"நிலை {ln-1}")}</a>' if idx > 0 else f'<a class="vwa-btn vwa-btn-outline" href="{r}/levels/">← {bi("All 7 Levels", "அனைத்து 7 நிலைகள்")}</a>'
        next_link = f'<a class="vwa-btn vwa-btn-primary" href="{r}/levels/{levels[idx+1]["slug"]}/">{bi(f"Level {ln+1}", f"நிலை {ln+1}")} →</a>' if idx < len(levels) - 1 else f'<a class="vwa-btn vwa-btn-primary" href="{r}/enroll/?level=7">{bi("Enroll in Fellowship →", "பதிவு செய்க →")}</a>'

        body = f'''
        <section class="vwa-section-sm" style="background:{pal["tint"]};border-bottom:1px solid {pal["border"]};">
          <div class="vwa-container">
            <nav class="vwa-breadcrumb"><a href="{r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <a href="{r}/levels/">{bi("Levels", "நிலைகள்")}</a> <span>/</span> <span>{bi(f"Level {ln}", f"நிலை {ln}")}</span></nav>
            <div style="display:inline-flex;align-items:center;gap:8px;padding:5px 13px;border-radius:999px;background:#FFFFFF;border:1px solid {pal["border"]};margin-bottom:16px;font-size:0.78rem;font-weight:700;">
              <span class="vwa-dot" style="background:{pal["ribbon"]};border:1px solid {pal["dot_border"]};"></span>
              {bi(f"Level {ln} of 7 · {e(l['color_name'])} Crest · {e(l['duration_en'])}", f"நிலை {ln} / 7 · {e(l['color_ta'])} · {e(l['duration_ta'])}")}
            </div>
            <h1 class="vwa-h1">{bi(e(l["rank_en"]), e(l["rank_ta"].split("(")[0].strip()))}</h1>
            <p class="vwa-lead">{bi(e(l["meaning_en"]), e(l.get("meaning_ta", l["meaning_en"])))}</p>
            <div class="vwa-hero-cta">
              <a class="vwa-btn vwa-btn-crimson" href="{r}/study-plan/?level={ln}">{bi(f"Customize Level {ln} Study Plan", f"நிலை {ln} பாடத்திட்டம் அமை")}</a>
              <a class="vwa-btn vwa-btn-outline" href="{r}/assessment/">{bi("Run Child Assessment", "மாணவர் மதிப்பீடு")}</a>
            </div>
          </div>
        </section>

        <section class="vwa-section-sm" style="border-bottom:1px solid var(--border);">
          <div class="vwa-container">
            <div class="vwa-pillars">
              <div class="vwa-pillar"><div class="vwa-pillar-num">{bi("Duration & Age Fit", "காலம் & வயது")}</div><h3>{bi(e(l["duration_en"]), e(l["duration_ta"]))} · {bi(e(l.get("age_band","")), e(l.get("age_band_ta", l.get("age_band",""))))}</h3><p>{bi(f"Weekly pace: <strong>{e(l.get('weekly_hours','2 hrs/wk'))}</strong> within {e(l['cert_name'])}.", f"வாராந்திர நேரம்: <strong>{e(l.get('weekly_hours_ta', l.get('weekly_hours','2 hrs/wk')))}</strong>.")}</p></div>
              <div class="vwa-pillar"><div class="vwa-pillar-num">{bi("4-Path Focus", "நெறிமுறை")}</div><h3>{bi(e(l.get("kali_path","")), e(l.get("kali_path_ta", l.get("kali_path",""))))}</h3><p>{bi("Grounded in Sravana (classes), Manana (Live Q&A), and Nididhyasana (daily habit).", "கேட்டல், சிந்தித்தல், வாழ்தல் ஆகிய முப்பெரும் குருகுலப் பயிற்சி.")}</p></div>
              <div class="vwa-pillar"><div class="vwa-pillar-num">{bi("Primary Guide", "முதன்மை வழிகாட்டி")}</div><h3>{mentor}</h3><p>{bi("Animated classes, Weekly Live Q&A circles, and on-demand 1-on-1 mentoring.", "அனிமேஷன் வகுப்புகள், வாராந்திர நேரலை Q&A மற்றும் 1-க்கு-1 வழிகாட்டல்.")}</p></div>
            </div>
          </div>
        </section>

        <section class="vwa-section">
          <div class="vwa-container">
            <div class="gkd-ch-infographic-mount" data-ig-pack="levels" data-ig-index="{idx}" style="margin-bottom:26px;"></div>
            <div class="vwa-section-head"><div><div class="vwa-eyebrow">{bi("Mandatory Core", "கட்டாய அடிப்படை")}</div><h2 class="vwa-h2">{bi(f"Core Books for Level {ln} ({len(l['mandatory_books'])})", f"நிலை {ln} கட்டாய நூல்கள் ({len(l['mandatory_books'])})")}</h2></div></div>
            <div class="vwa-book-grid">{core_cards}</div>
          </div>
        </section>

        <section class="vwa-section vwa-section-tint">
          <div class="vwa-container">
            <div class="vwa-section-head">
              <div><div class="vwa-eyebrow">{bi("Parent-Chosen Electives", "விருப்ப நூல்கள்")}</div><h2 class="vwa-h2">{bi(f"Recommended Electives ({len(l['elective_books'])})", f"பரிந்துரைக்கப்படும் விருப்ப நூல்கள் ({len(l['elective_books'])})")}</h2></div>
              <a class="vwa-section-link" href="{r}/study-plan/?level={ln}">{bi("Choose Electives in Study Plan →", "பாடத்திட்டத்தில் தேர்ந்தெடுக்க →")}</a>
            </div>
            <div class="vwa-book-grid">{elec_cards}</div>
            <div class="vwa-pager-bar">{prev_link}<a class="vwa-section-link" href="{r}/levels/">{bi("All 7 Levels", "அனைத்து 7 நிலைகள்")}</a>{next_link}</div>
          </div>
        </section>
        '''
        write_page(rel_path, render_shell(rel_path, f"Level {ln}: {l['rank_en']} | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", l["meaning_en"], "levels", body, academy))
        generated.append(rel_path)

    # =====================================================================
    # 5. OPTIMIZED ON-DEMAND SACRED LIBRARY DIRECTORY (/books/)
    # Generates lightweight data/library_index.json so /books/ loads ONLY the
    # active Category/Class/Level on demand (zero 82-card DOM bloat / zero hang)
    # =====================================================================
    bk_path = "books/index.html"
    bk_r = rel_root(bk_path)
    lib_index = []
    for b in books:
        k = str(b["key"])
        slug = BOOK_SLUGS[k]
        lvl_num = level_by_book.get(k, int(b.get("level", 6) or 6) if (k.isdigit() and int(k) >= 80) else 1)
        lvl = levels_map[lvl_num]
        pal = LEVEL_PALETTE[lvl_num]
        short_en = (b.get("title_en") or "").split("—")[0].strip() or b["title_ta"]
        desc_en = (b.get("title_en") or "").split("—")[1].strip() if "—" in (b.get("title_en") or "") else ""
        en_cov = (ROOT / "assets" / "covers" / "en" / f"book_{k}_en.jpg").exists()
        ta_cov = (ROOT / "assets" / "covers" / "ta" / f"book_{k}_ta.jpg").exists()
        hi_cov = (ROOT / "assets" / "covers" / "hi" / f"book_{k}_hi.jpg").exists()
        te_cov = (ROOT / "assets" / "covers" / "te" / f"book_{k}_te.jpg").exists()
        fallback_cov = COVER_FILES.get(k, "")
        if fallback_cov and not (ROOT / fallback_cov).exists():
            fallback_cov = ""
        det = book_details.get(k, {})
        ch_count = len(det.get("chapters", [])) or b.get("chapters", 0)
        lib_index.append({
            "key": k,
            "slug": slug,
            "series": b.get("series", ""),
            "series_id": b.get("series_id", ""),
            "title_en": short_en,
            "desc_en": desc_en,
            "title_ta": b.get("title_ta", short_en),
            "title_hi": _I18N_HI.get(short_en, b.get("title_hi") or short_en),
            "title_te": _I18N_TE.get(short_en, b.get("title_te") or short_en),
            "tier": b.get("tier", "School"),
            "cert": lvl.get("cert_id", "foundation"),
            "level": lvl_num,
            "rank_en": lvl.get("rank_en", f"Level {lvl_num}"),
            "rank_ta": lvl.get("rank_ta", f"நிலை {lvl_num}"),
            "ribbon": pal["ribbon"],
            "chapters": ch_count,
            "cov": {
                "en": f"assets/covers/en/book_{k}_en.jpg?v=15.0" if en_cov else fallback_cov,
                "ta": f"assets/covers/ta/book_{k}_ta.jpg?v=15.0" if ta_cov else (f"assets/covers/en/book_{k}_en.jpg?v=15.0" if en_cov else fallback_cov),
                "hi": f"assets/covers/hi/book_{k}_hi.jpg?v=15.0" if hi_cov else (f"assets/covers/en/book_{k}_en.jpg?v=15.0" if en_cov else fallback_cov),
                "te": f"assets/covers/te/book_{k}_te.jpg?v=15.0" if te_cov else (f"assets/covers/en/book_{k}_en.jpg?v=15.0" if en_cov else fallback_cov),
            },
        })
    (DATA / "library_index.json").write_text(json.dumps(lib_index, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    write_page(
        bk_path,
        render_shell(
            bk_path,
            "Grand Virtual Library — Horizontal Bookshelves | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.",
            "Explore strictly separated collections — Vedic Wisdom Books, Indian Board Academic Books, and Religious & Sacred Books — across horizontal wooden shelves with 7 role-tailored views and live reading progress tracking.",
            "books",
            f'''
            <section class="vwa-section-sm" style="border-bottom:1px solid var(--border);background:var(--bg-soft);">
              <div class="vwa-container" style="display:flex;justify-content:space-between;align-items:flex-end;gap:24px;flex-wrap:wrap;">
                <div>
                  <nav class="vwa-breadcrumb"><a href="{bk_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <span>{bi("Library", "நூலகம்")}</span></nav>
                  <div class="vwa-eyebrow">{bi("Open Virtual Library · Horizontal Wooden Shelves · Live Progress", "திறந்த நூலகம் · கிடைமட்ட அலமாரிகள் · வாசிப்பு முன்னேற்றம்", "मुक्त वर्चुअल पुस्तकालय · क्षैतिज लकड़ी की अलमारियाँ · पठन प्रगति", "ఉచిత వర్చువల్ గ్రంథాలయం · క్షితిజ సమాంతర అరలు · పఠన పురోగతి")}</div>
                  <h1 class="vwa-h1">{bi("The Grand Library", "குருகுலப் பெருநூலகம்", "भव्य पुस्तकालय", "మహా గ్రంథాలయం")}</h1>
                  <p class="vwa-lead">{bi("Browse Vedic Wisdom Books, Indian Board Academic Books, and Religious & Sacred Books on separate wooden shelves — tailored to 7 distinct reader roles with built-in reading progress tracking.", "வேத ஞான நூல்கள், இந்தியப் பள்ளி வாரியப் பாடநூல்கள் மற்றும் சமயப் பெருநூல்கள் தனித்தனி மர அலமாரிகளில் — 7 பங்குகளுக்கான தனிப்பயன் பார்வையும் வாசிப்பு முன்னேற்றப் பதிவும்.", "वैदिक ज्ञान पुस्तकें, भारतीय बोर्ड पाठ्यपुस्तकें एवं धार्मिक ग्रंथ अलग-अलग अलमारियों में — 7 भूमिका दृश्यों और पठन प्रगति ट्रैकिंग के साथ।", "వేద జ్ఞాన పుస్తకాలు, భారతీయ బోర్డ్ పాఠ్యపుస్తకాలు మరియు ధార్మిక గ్రంథాలు వేర్వేరు అరలలో — 7 పాత్రల వీక్షణలు మరియు పఠన పురోగతి ట్రాకింగ్‌తో.")}</p>
                </div>
                <div style="display:flex;gap:10px;flex-wrap:wrap;align-items:center;">
                  <a class="vwa-btn vwa-btn-primary" href="{bk_r}/roles/">{bi("☸ 7 Role Progress Hubs →", "☸ 7 பங்கு முன்னேற்ற மையங்கள் →", "☸ 7 भूमिका प्रगति हब →", "☸ 7 పాత్రల పురోగతి కేంద్రాలు →")}</a>
                  <a class="vwa-btn vwa-btn-outline" href="{bk_r}/sacred-lives/">{bi("✨ 108 Sacred Lives →", "✨ 108 மகான்கள் →", "✨ 108 महापुरुष →", "✨ 108 మహనీయులు →")}</a>
                  <a class="vwa-btn vwa-btn-crimson" href="{bk_r}/puranas/">{bi("🛕 18 Mahapuranas & Epics →", "🛕 18 மகாபுராணங்கள் & இதிகாசங்கள் →", "🛕 18 महापुराण एवं इतिहास →", "🛕 18 మహాపురాణాలు & ఇతిహాసాలు →")}</a>
                </div>
              </div>
            </section>
            <section class="vwa-section-sm">
              <div class="vwa-container">
                <div id="gkdLibraryShelfMount">
                  <div class="vwa-card" style="padding:28px;text-align:center;">{bi("Loading Horizontal Library Shelves…", "நூலக அலமாரிகள் ஏற்றப்படுகின்றன…", "पुस्तकालय अलमारियाँ लोड हो रही हैं…", "గ్రంథాలయ అరలు లోడ్ అవుతున్నాయి…")}</div>
                </div>
              </div>
            </section>
            ''',
            academy,
            extra_head=f'<link rel="stylesheet" href="{bk_r}/assets/css/library-shelf.css?v=27.0">',
            extra_scripts=f'<script src="{bk_r}/assets/js/gkd-library-shelf.js?v=27.0"></script>',
        ),
    )
    generated.append(bk_path)

    # =====================================================================
    # 6. 31 DEDICATED BOOK SYLLABUS PAGES (/books/<slug>/)
    # =====================================================================
    for idx, b in enumerate(books):
        key = str(b["key"])
        slug = BOOK_SLUGS[key]
        rel_path = f"books/{slug}/index.html"
        r = rel_root(rel_path)
        lvl_num = level_by_book.get(key, 1)
        lvl = levels_map[lvl_num]
        pal = LEVEL_PALETTE[lvl_num]
        detail = book_details.get(key, {})
        chapters = detail.get("chapters", [])
        sources_line = detail.get("sources_line", "")
        short_en = (b.get("title_en") or "").split("—")[0].strip()

        is_academic_book = str(key) in {"A", "B", "C", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"} or b.get("portal") == "school"
        syllabus_blocks = []
        for ci, ch in enumerate(chapters):
            ch_lessons = ch.get("lessons", [])
            les_items = []
            for li, les in enumerate(ch_lessons):
                code = les.get("code", f"{ci+1}.{li+1}")
                les_ta = les.get("title_ta", f"Section {li+1}")
                les_en = les.get("title_en", "")
                les_hi = les.get("title_hi", "") or les_en or les_ta
                les_te = les.get("title_te", "") or les_en or les_ta
                les_items.append(
                    f'<li><a class="vwa-lesson-link" href="{r}/reader/?book={e(key)}&ch={ci+1}&lesson={li+1}">'
                    f'<span style="display:flex;align-items:baseline;gap:10px;"><span class="vwa-lesson-code">{e(code)}</span><span><strong>{bi(e(les_en or les_ta), e(les_ta), e(les_hi), e(les_te))}</strong></span></span>'
                    f'<span style="font-size:0.78rem;color:var(--crimson);font-weight:600;white-space:nowrap;">{bi("Read →", "படி →", "पढ़ें →", "చదవండి →")}</span></a></li>'
                )
            ch_en = ch.get("title_en") or ""
            ch_ta = ch.get("title_ta") or ch_en
            ch_hi = ch.get("title_hi") or ch_en or ch_ta
            ch_te = ch.get("title_te") or ch_en or ch_ta
            ch_intro = f'<p class="vwa-ch-intro">{e(ch.get("intro",""))}</p>' if ch.get("intro") else ""
            unit_lbl = bi(f"Chapter {ci+1} · {len(ch_lessons)} Lessons", f"இயல் {ci+1} · {len(ch_lessons)} பாடங்கள்", f"अध्याय {ci+1} · {len(ch_lessons)} पाठ", f"అధ్యాయం {ci+1} · {len(ch_lessons)} పాఠాలు") if is_academic_book else bi(f"Chapter {ci+1} · {len(ch_lessons)} Sections", f"இயல் {ci+1} · {len(ch_lessons)} பகுதிகள்", f"अध्याय {ci+1} · {len(ch_lessons)} खंड", f"అధ్యాయం {ci+1} · {len(ch_lessons)} విభాగాలు")
            second_btn = (
                f'<a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="{r}/my-learning/?quiz={e(key)}&ch={ci+1}">{bi(f"Chapter {ci+1} Quiz", f"இயல் {ci+1} தேர்வு", f"अध्याय {ci+1} प्रश्नोत्तरी", f"అధ్యాయం {ci+1} క్విజ్")}</a>'
                if is_academic_book else
                f'<a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="{r}/gurus/?q={e(ch_en or ch_ta)}">🧘 {bi("Ask AI Guru for Clarity", "AI குருவிடம் விளக்கம் கேள்", "AI गुरु से पूछें", "AI గురువును అడగండి")}</a>'
            )
            syllabus_blocks.append(f'''<details class="vwa-ch-acc" {"open" if ci == 0 else ""}>
              <summary>
                <div>
                  <span class="vwa-ch-num">{unit_lbl}</span>
                  <div class="vwa-ch-title">{bi(e(ch_en or ch_ta), e(ch_ta), e(ch_hi), e(ch_te))}</div>
                </div>
                <span style="font-size:0.8rem;color:var(--ink-muted);">▾</span>
              </summary>
              <div class="vwa-ch-body">
                {ch_intro}
                <div class="gkd-ch-infographic-mount" data-book-key="{e(key)}" data-ch-index="{ci}"></div>
                <ul class="vwa-lesson-list">{''.join(les_items)}</ul>
                <div style="margin-top:14px;display:flex;gap:10px;flex-wrap:wrap;">
                  <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="{r}/reader/?book={e(key)}&ch={ci+1}">{bi(f"Read Full Chapter {ci+1}", f"இயல் {ci+1} முழுதும் படி", f"पूरा अध्याय {ci+1} पढ़ें", f"పూర్తి అధ్యాయం {ci+1} చదవండి")}</a>
                  {second_btn}
                </div>
              </div>
            </details>''')

        prev_b = books[idx - 1] if idx > 0 else None
        next_b = books[idx + 1] if idx < len(books) - 1 else None
        prev_html = f'<a class="vwa-btn vwa-btn-outline" href="{r}/books/{BOOK_SLUGS[str(prev_b["key"])]}/">← {bi(e(prev_b["title_en"].split("—")[0].strip()), e(prev_b["title_ta"]))}</a>' if prev_b else f'<a class="vwa-btn vwa-btn-outline" href="{r}/books/">← {bi("Sacred Library", "புனித நூலகம்")}</a>'
        next_html = f'<a class="vwa-btn vwa-btn-primary" href="{r}/books/{BOOK_SLUGS[str(next_b["key"])]}/">{bi(e(next_b["title_en"].split("—")[0].strip()), e(next_b["title_ta"]))} →</a>' if next_b else f'<a class="vwa-btn vwa-btn-primary" href="{r}/levels/">{bi("Explore 7 Levels →", "7 நிலைகள் →")}</a>'
        color_btn = f'<a class="vwa-btn vwa-btn-outline" href="{r}/pdf/?pdf={e(key)}&edition=color">{bi("Full Color PDF", "வண்ண PDF நூல்")}</a>' if b.get("pdf_color") else ""
        bw_btn = f'<a class="vwa-btn vwa-btn-outline" href="{r}/pdf/?pdf={e(key)}&edition=bw">{bi("Clean B&W Print PDF", "அச்சு B&W PDF")}</a>' if b.get("pdf_bw") else ""
        stage_focus = (detail.get("curriculum_profile") or {}).get("stage_focus") or lvl["meaning_en"]

        # Build Illuminated Scroll Atlas showcase section (book's own atlas + any featured bonus atlases)
        atlas_entry = scroll_atlases.get(key)
        atlas_cards = []
        if atlas_entry:
            i18n_spec_p = DATA / "diagrams_i18n" / f"book_{key}.json"
            i18n_titles = {}
            if i18n_spec_p.exists():
                try:
                    i18n_titles = json.loads(i18n_spec_p.read_text(encoding="utf-8")).get("title", {}) or {}
                except Exception:
                    i18n_titles = {}
            atlas_cards.append({
                "spec_id": f"book_{key}",
                "title_en": i18n_titles.get("en") or atlas_entry.get("title_en") or f"{short_en} — Illuminated Scroll Atlas",
                "title_ta": i18n_titles.get("ta") or atlas_entry.get("title_ta") or b.get("title_ta", ""),
                "title_hi": i18n_titles.get("hi") or b.get("title_hi") or short_en,
                "title_te": i18n_titles.get("te") or b.get("title_te") or short_en,
                "jpg": atlas_entry["jpg"],
                "pdf": atlas_entry["pdf"],
                "drawio": atlas_entry.get("drawio", ""),
                "kicker_en": "Illuminated Visual Scroll Atlas · Book Map",
                "kicker_ta": "காட்சி ஓலைச்சுவடி வரைபடம் · நூல் அமைப்பு",
            })
            for bonus in atlas_entry.get("bonus", []):
                b_spec_id = "satya_yuga" if "satya_yuga" in bonus["id"] else bonus["id"]
                b_i18n_p = DATA / "diagrams_i18n" / f"{b_spec_id}.json"
                b_i18n_t = {}
                if b_i18n_p.exists():
                    try:
                        b_i18n_t = json.loads(b_i18n_p.read_text(encoding="utf-8")).get("title", {}) or {}
                    except Exception:
                        b_i18n_t = {}
                atlas_cards.append({
                    "spec_id": b_spec_id,
                    "title_en": b_i18n_t.get("en") or bonus["title_en"],
                    "title_ta": b_i18n_t.get("ta") or bonus.get("title_ta", bonus["title_en"]),
                    "title_hi": b_i18n_t.get("hi") or bonus["title_en"],
                    "title_te": b_i18n_t.get("te") or bonus["title_en"],
                    "jpg": bonus["jpg"],
                    "pdf": bonus["pdf"],
                    "drawio": bonus.get("drawio", ""),
                    "kicker_en": "Featured Cosmic Atlas · Deep Reference",
                    "kicker_ta": "சிறப்பு பிரபஞ்ச வரைபடம் · ஆழமான குறிப்பு",
                })
        atlas_html = ""
        if atlas_cards:
            items_html = []
            for ac in atlas_cards:
                drawio_btn = f'<a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="{r}/{e(ac["drawio"])}" download>{bi("Editable .drawio", ".drawio கோப்பு")}</a>' if ac.get("drawio") else ""
                items_html.append(f'''
                <figure class="vwa-card" style="padding:18px 20px;margin:0 0 18px;background:#ffffff;border:1px solid #cbd5e1;break-inside:avoid;">
                  <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:12px;">
                    <div>
                      <div class="vwa-eyebrow" style="margin-bottom:3px;color:#1e40af;">{bi(e(ac["kicker_en"]), e(ac["kicker_ta"]))}</div>
                      <figcaption style="font-size:1.02rem;font-weight:800;color:#0f172a;margin:0;">{bi(e(ac["title_en"]), e(ac["title_ta"]), e(ac.get("title_hi", ac["title_en"])), e(ac.get("title_te", ac["title_en"])))}</figcaption>
                    </div>
                    <div style="display:flex;gap:8px;flex-wrap:wrap;">
                      <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm" data-open-atlas-modal="{e(ac["spec_id"])}">{bi("Zoom & Explore (70%)", "பெரிதாக்கிப் பார் (70%)")}</button>
                      <a class="vwa-btn vwa-btn-primary vwa-btn-sm" href="{r}/{e(ac["pdf"])}" target="_blank" rel="noopener">{bi("Atlas PDF", "வரைபட PDF")}</a>
                      {drawio_btn}
                    </div>
                  </div>
                  <div class="gkd-scroll-atlas-mount" data-atlas-spec="{e(ac["spec_id"])}">
                    <img src="{r}/{e(ac["jpg"])}?v=2026.2" alt="{e(ac["title_en"])}" loading="lazy" style="width:100%;height:auto;display:block;">
                  </div>
                </figure>''')
            atlas_html = f'''
                <div id="visual-scroll-atlas" style="margin:22px 0 26px;">
                  {''.join(items_html)}
                </div>'''

        body = f'''
        <section class="vwa-section-sm">
          <div class="vwa-container">
            <nav class="vwa-breadcrumb"><a href="{r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <a href="{r}/books/">{bi("Books", "நூல்கள்")}</a> <span>/</span> <span>{bi(e(short_en), e(b["title_ta"]))}</span></nav>
            <div class="vwa-book-detail-grid">
              <aside class="vwa-book-sticky">
                <div class="vwa-book-hero-cover">{render_cover_visual(b, r, large=True)}</div>
                <div class="vwa-action-card">
                  <a class="vwa-btn vwa-btn-crimson" href="{r}/reader/?book={e(key)}&ch=1">{bi("Start Reading Chapter 1", "இயல் 1 படிக்கத் தொடங்கு")}</a>
                  <button type="button" id="vwaBookPlanBtn" class="vwa-btn vwa-btn-outline" data-plan-book="{e(key)}" data-plan-level="{lvl_num}">{bi("Add to Study Plan", "பாடத்திட்டத்தில் சேர்")}</button>
                  {color_btn}
                  {bw_btn}
                  <a class="vwa-btn vwa-btn-outline" href="{r}/my-learning/?quiz={e(key)}&ch=1">{bi("Take Chapter Quiz", "இயல் தேர்வு எழுதுக")}</a>
                  <div class="vwa-meta-list">
                    <div class="vwa-meta-row"><span>{bi("Access", "அணுகல்")}</span><strong style="color:var(--emerald);">{bi("Open Access", "அனைவருக்கும் திறந்த கல்வி")}</strong></div>
                    <div class="vwa-meta-row"><span>{bi("Age Fit", "வயது")}</span><strong>{e(lvl.get("age_band","Open"))}</strong></div>
                    <div class="vwa-meta-row"><span>{bi("Chapters", "இயல்கள்")}</span><strong>{len(chapters) or b.get("chapters", 7)}</strong></div>
                    <div class="vwa-meta-row"><span>{bi("Lessons", "பாடங்கள்")}</span><strong>{b.get("lessons", 49)}</strong></div>
                    <div class="vwa-meta-row"><span>{bi("Level", "நிலை")}</span><strong><a href="{r}/levels/{lvl["slug"]}/" style="color:var(--crimson);text-decoration:none;">{bi(f"Level {lvl_num} ({e(lvl['color_name'])})", f"நிலை {lvl_num}")}</a></strong></div>
                  </div>
                </div>
              </aside>
              <div>
                <a class="vwa-crest-pill" href="{r}/levels/{lvl["slug"]}/" style="margin-bottom:14px;background:{pal["tint"]};border-color:{pal["border"]};">
                  <span class="vwa-dot" style="background:{pal["ribbon"]};border:1px solid {pal["dot_border"]};"></span>
                  {bi(f"Level {lvl_num}: {e(lvl['rank_en'])} · {e(lvl['color_name'])}", f"நிலை {lvl_num}: {e(lvl['rank_ta'].split('(')[0].strip())}")}
                </a>
                <h1 class="vwa-h1" style="margin-bottom:8px;">{bi(e(short_en), e(b["title_ta"]), e(b.get("short_hi", short_en)), e(b.get("short_te", short_en)))}</h1>
                <p style="font-size:1.12rem;color:var(--ink-2);margin:0 0 20px;">{bi(e(b.get("title_en","")), e(b["title_ta"] + " — " + (b.get("title_en","").split("—",1)[1].strip() if "—" in b.get("title_en","") else b.get("title_en",""))), e(b.get("title_hi", b.get("title_en",""))), e(b.get("title_te", b.get("title_en",""))))}</p>

                <div class="vwa-card" style="padding:20px 22px;margin-bottom:18px;background:var(--bg-soft);">
                  <div class="vwa-eyebrow" style="margin-bottom:6px;">{bi("Overview & Readiness", "பாட நோக்கம் & தகுதி")}</div>
                  <p style="margin:0;font-size:0.92rem;color:var(--ink-2);">{e(stage_focus)}</p>
                </div>
                {f'<p style="font-size:0.86rem;color:var(--ink-muted);margin:0 0 22px;border-left:2px solid var(--ink);padding-left:12px;"><strong style="color:var(--ink);">{bi("Sources:", "மூல நூல்கள்:")}</strong> {e(sources_line)}</p>' if sources_line else ''}
                {atlas_html}

                <div style="display:flex;justify-content:space-between;align-items:flex-end;flex-wrap:wrap;gap:12px;margin-top:24px;">
                  <div><div class="vwa-eyebrow" style="margin-bottom:4px;">{bi("Syllabus", "பாடத்திட்டம்")}</div><h2 class="vwa-h2" style="margin:0;">{bi(f"Table of Contents ({len(chapters)} Chapters)", f"பொருளடக்கம் ({len(chapters)} இயல்கள்)")}</h2></div>
                  <div style="display:flex;gap:10px;align-items:center;">
                    <button type="button" id="vwaToggleSyllabusBtn" class="vwa-btn vwa-btn-outline vwa-btn-sm">{bi("Expand All Chapters", "அனைத்தையும் விரி")}</button>
                    <a class="vwa-section-link" href="{r}/study-plan/?level={lvl_num}&addBook={e(key)}">{bi("Study Plan →", "பாடத்திட்டம் →")}</a>
                  </div>
                </div>
                <div class="vwa-syllabus">{''.join(syllabus_blocks)}</div>
                <div class="vwa-pager-bar">{prev_html}<a class="vwa-section-link" href="{r}/levels/{lvl["slug"]}/">{bi(f"Back to Level {lvl_num}", f"நிலை {lvl_num} திரும்பு")}</a>{next_html}</div>
              </div>
            </div>
          </div>
        </section>
        '''
        write_page(rel_path, render_shell(rel_path, f"{short_en} ({b['title_ta']}) | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", b.get("title_en",""), "books", body, academy))
        generated.append(rel_path)

    # =====================================================================
    # 7. COMMON PAGES: /study-plan/, /classroom/, /enroll/, /about/
    # =====================================================================
    sp_path = "study-plan/index.html"
    sp_r = rel_root(sp_path)
    write_page(sp_path, render_shell(sp_path, "Custom Study Plan | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "Build a tailored study plan combining Mandatory Core and Parent-Chosen Electives.", "study-plan", f'''
    <section class="vwa-section-sm" style="border-bottom:1px solid var(--border);background:var(--bg-soft);">
      <div class="vwa-container" style="display:flex;justify-content:space-between;align-items:flex-end;gap:24px;flex-wrap:wrap;">
        <div>
          <nav class="vwa-breadcrumb"><a href="{sp_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <span>{bi("Study Plan", "பாடத்திட்டம்")}</span></nav>
          <div class="vwa-eyebrow">{bi("Mandatory Core + Parent-Chosen Electives", "கட்டாய நூல்கள் + விருப்ப நூல்கள்")}</div>
          <h1 class="vwa-h1">{bi("Custom Study Plan Builder", "தனிப்பயன் பாடத்திட்ட உருவாக்கி")}</h1>
          <p class="vwa-lead">{bi("Select your learner and level, then pair Mandatory Core books with Electives matching your family's goals.", "மாணவர் மற்றும் நிலையைத் தேர்ந்தெடுத்து, கட்டாய நூல்களுடன் விருப்ப நூல்களை இணைத்துச் சேமித்து அச்சிடலாம்.")}</p>
        </div>
        <a class="vwa-btn vwa-btn-crimson" href="{sp_r}/assessment/">{bi("Auto-Generate via Assessment →", "மதிப்பீடு மூலம் தானாக அமை →")}</a>
      </div>
    </section>
    <section class="vwa-section-sm"><div class="vwa-container"><div id="vwaStudyPlanApp"><div class="vwa-card">Loading…</div></div></div></section>
    ''', academy))
    generated.append(sp_path)

    cl_path = "classroom/index.html"
    cl_r = rel_root(cl_path)
    write_page(cl_path, render_shell(cl_path, "Classes, Live Q&A & 1-on-1 Mentoring | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "Animated classes, Weekly Live Q&A circles, and 1-on-1 mentoring.", "classroom", f'''
    <section class="vwa-section-sm" style="border-bottom:1px solid var(--border);background:var(--bg-soft);">
      <div class="vwa-container">
        <nav class="vwa-breadcrumb"><a href="{cl_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <span>{bi("Classes", "வகுப்புகள்")}</span></nav>
        <div class="vwa-invocation"><strong>{bi("Sravana → Manana → Nididhyasana", "கேட்டல் → சிந்தித்தல் → வாழ்தல்")}</strong></div>
        <h1 class="vwa-h1">{bi("Animated Classes, Live Q&A & 1-on-1 Guidance", "அனிமேஷன் வகுப்புகள், நேரலை Q&A & 1-க்கு-1 வழிகாட்டல்")}</h1>
        <p class="vwa-lead">{bi("Watch focused, serene animated lessons at home, join parent-visible Weekly Live Q&A circles in your timezone, and request 1-on-1 mentoring anytime.", "கவனச் சிதறலற்ற அனிமேஷன் பாடங்கள், வாராந்திர நேரலை கேள்வி–பதில் மற்றும் தேவைக்கேற்ப 1-க்கு-1 வழிகாட்டல்.")}</p>
      </div>
    </section>
    <section class="vwa-section vwa-section-dark">
      <div class="vwa-container">
        <div class="vwa-class-grid">
          <div class="vwa-video-frame"><button type="button" class="vwa-video-poster" data-vwa-embed="{e(sample.get('drive_embed_url',''))}"><img src="{cl_r}/assets/img/sample-classroom-v4-poster.jpg" alt="Sample Class"><span class="vwa-video-badge">{bi("Teacher Lotus · Levels 1–4", "ஆசிரியை தாமரை · நிலைகள் 1–4")}</span><span class="vwa-play-pill">{bi("▶ Watch Sample Class (6:35)", "▶ மாதிரி வகுப்பு (6:35)")}</span></button></div>
          <div>
            <div class="vwa-eyebrow vwa-eyebrow-dark">{bi("Featured Sample · Level 3", "மாதிரி வகுப்பு · நிலை 3")}</div>
            <h2 class="vwa-h2" style="color:#FFF;">{bi("Science of Devotion 2.1 — Glory of the Guru", "பக்தியியல் 2.1 — குருவின் மேன்மை", "भक्ति शास्त्र 2.1 — गुरु महिमा", "భక్తి శాస్త్రం 2.1 — గురు మహిమ")}</h2>
            <p style="color:#CBD5E1;margin:0 0 24px;">{bi("Guided by Teacher Lotus (Levels 1–4) and Guru (Levels 5–7). Clean, calm pacing designed for international families.", "ஆசிரியை தாமரை (நிலைகள் 1–4) மற்றும் குரு (நிலைகள் 5–7) வழங்கும் அமைதியான, ஆழமான கற்றல் அனுபவம்.")}</p>
            <div style="display:flex;gap:12px;flex-wrap:wrap;"><a class="vwa-btn vwa-btn-light" href="{cl_r}/books/bhakthiyiyal/">{bi("Open Matching Book", "நூலைத் திற")}</a><a class="vwa-btn vwa-btn-crimson" href="{cl_r}/thirukkural-classes/">{bi("📜 Thirukkural Online Classes →", "📜 திருக்குறள் இணைய வகுப்புகள் →")}</a><a class="vwa-btn vwa-btn-ghost-dark" href="{cl_r}/assessment/">{bi("Take Child Assessment", "மாணவர் மதிப்பீடு")}</a></div>
          </div>
        </div>
      </div>
    </section>
    <section class="vwa-section-sm" style="background:linear-gradient(135deg,#FFFBEB,#FEF3C7 55%,#FDF2F8);border-bottom:1px solid var(--border);">
      <div class="vwa-container" style="display:flex;align-items:center;justify-content:space-between;gap:24px;flex-wrap:wrap;">
        <div style="display:flex;align-items:center;gap:18px;max-width:720px;">
          <img src="{cl_r}/assets/img/teacher_lotus_medallion.jpg" alt="Teacher Lotus" style="width:76px;height:76px;border-radius:50%;object-fit:cover;border:3px solid var(--crimson);flex-shrink:0;">
          <div>
            <div class="vwa-eyebrow" style="margin-bottom:4px;">{bi("New Dedicated Track · Live + Pre-Recorded · Teacher Lotus", "புதிய தனி வகுப்புப் பாதை · நேரலை + முன்பதிவு · ஆசிரியை தாமரை")}</div>
            <h2 class="vwa-h3" style="margin:0 0 4px;">{bi("Thirukkural Online Classes — Audio, 1080p Video & Living Stories", "திருக்குறள் இணைய வகுப்புகள் — ஒலி, காணொளி & வாழ்வியல் கதைகள்")}</h2>
            <p style="margin:0;font-size:0.9rem;color:var(--ink-2);">{bi("Study all 133 Adhikarams & 1,330 Kurals through pre-recorded audio/video lessons, illustrated family stories, weekly global live circles, and 4 companion books.", "133 அதிகாரங்கள் & 1,330 குறள்களை முன்பதிவு ஒலி–காணொளிப் பாடங்கள், வாழ்வியல் கதைகள், வாராந்திர நேரலை வட்டங்கள் மற்றும் 4 பாடநூல்கள் மூலம் கற்கலாம்.")}</p>
          </div>
        </div>
        <a class="vwa-btn vwa-btn-crimson" href="{cl_r}/thirukkural-classes/">{bi("Enter Thirukkural Classes →", "திருக்குறள் வகுப்பில் நுழை →")}</a>
      </div>
    </section>
    <section class="vwa-section">
      <div class="vwa-container">
        <div class="vwa-section-head"><div><div class="vwa-eyebrow">{bi("Global Weekly Schedule", "உலகளாவிய வாராந்திர அட்டவணை")}</div><h2 class="vwa-h2">{bi("Weekly Live Interactive Q&A Circles", "வாராந்திர நேரலை கேள்வி–பதில் வட்டங்கள்")}</h2></div></div>
        <div class="vwa-book-grid">
          <div class="vwa-card"><div class="vwa-eyebrow" style="margin-bottom:6px;">{bi("Americas", "அமெரிக்கா")}</div><h3 class="vwa-h3">{bi("USA & Canada", "அமெரிக்கா & கனடா")}</h3><p style="font-weight:700;color:var(--crimson);margin:0 0 6px;font-size:0.88rem;">{bi("Sat · 9:30 AM EST / 6:30 AM PST", "சனி · காலை 9:30 EST / 6:30 PST")}</p><p style="margin:0;font-size:0.88rem;color:var(--ink-2);">{bi("45-minute parent-visible bilingual Q&A circle.", "பெற்றோர் முன்னிலையில் 45 நிமிட கேள்வி–பதில் வட்டம்.")}</p></div>
          <div class="vwa-card"><div class="vwa-eyebrow" style="margin-bottom:6px;">{bi("Europe", "ஐரோப்பா")}</div><h3 class="vwa-h3">{bi("UK & Europe", "யுகே & ஐரோப்பா")}</h3><p style="font-weight:700;color:var(--crimson);margin:0 0 6px;font-size:0.88rem;">{bi("Sun · 10:00 AM GMT / 11:00 AM CET", "ஞாயிறு · காலை 10:00 GMT / 11:00 CET")}</p><p style="margin:0;font-size:0.88rem;color:var(--ink-2);">{bi("Sunday family reflection & chapter discussion.", "ஞாயிறு குடும்பச் சிந்தனை & இயல் கலந்துரையாடல்.")}</p></div>
          <div class="vwa-card"><div class="vwa-eyebrow" style="margin-bottom:6px;">{bi("Bharat & Gulf", "பாரதம் & வளைகுடா")}</div><h3 class="vwa-h3">{bi("India, SL & Gulf", "இந்தியா, இலங்கை & வளைகுடா")}</h3><p style="font-weight:700;color:var(--crimson);margin:0 0 6px;font-size:0.88rem;">{bi("Sat · 6:30 PM IST / 5:00 PM GST", "சனி · மாலை 6:30 IST / 5:00 GST")}</p><p style="margin:0;font-size:0.88rem;color:var(--ink-2);">{bi("Evening sandhya reflection circle with guides.", "வழிகாட்டிகளுடன் மாலை சந்தியா சிந்தனை வட்டம்.")}</p></div>
          <div class="vwa-card"><div class="vwa-eyebrow" style="margin-bottom:6px;">{bi("Asia-Pacific", "ஆசிய-பசிபிக்")}</div><h3 class="vwa-h3">{bi("SG, MY & ANZ", "சிங்கப்பூர், மலேசியா & ஆஸ்திரேலியா")}</h3><p style="font-weight:700;color:var(--crimson);margin:0 0 6px;font-size:0.88rem;">{bi("Sun · 10:00 AM SGT / 1:00 PM AEST", "ஞாயிறு · காலை 10:00 SGT / மதியம் 1:00 AEST")}</p><p style="margin:0;font-size:0.88rem;color:var(--ink-2);">{bi("Weekend APAC circle with bilingual support.", "வார இறுதி ஆசிய-பசிபிக் கேள்வி–பதில் வட்டம்.")}</p></div>
        </div>
      </div>
    </section>
    <section class="vwa-section vwa-section-tint">
      <div class="vwa-container">
        <div class="vwa-two-col">
          <div class="vwa-card">
            <div class="vwa-eyebrow" style="margin-bottom:6px;">{bi("On-Demand Support", "தனிப்பட்ட வழிகாட்டல்")}</div>
            <h2 class="vwa-h3" style="margin-bottom:14px;">{bi("Request 1-on-1 Mentor Guidance", "1-க்கு-1 வழிகாட்டல் கோரிக்கை")}</h2>
            <form id="vwaMentorReqForm">
              <div class="vwa-field"><label for="vwaMName">{bi("Student / Parent Name", "மாணவர் / பெற்றோர் பெயர்")}</label><input id="vwaMName" type="text" required></div>
              <div class="vwa-field"><label for="vwaMGuide">{bi("Guide", "வழிகாட்டி")}</label><select id="vwaMGuide">{opt4("Teacher Lotus", "Teacher Lotus (Levels 1–4)", "ஆசிரியை தாமரை (நிலை 1–4)", "शिक्षिका लोटस (स्तर 1–4)", "ఉపాధ్యాయురాలు లోటస్ (స్థాయి 1–4)")}{opt4("Guru", "Guru (Levels 5–7)", "குரு (நிலை 5–7)", "गुरु (स्तर 5–7)", "గురువు (స్థాయి 5–7)")}</select></div>
              <div class="vwa-field"><label for="vwaMTz">{bi("Timezone", "நேர மண்டலம்")}</label><select id="vwaMTz">{opt4("Americas", "Americas", "அமெரிக்கா", "अमेरिका", "అమెరికా")}{opt4("Europe-UK", "UK & Europe", "யுகே & ஐரோப்பா", "यूके एवं यूरोप", "యూకే & యూరప్")}{opt4("India-Gulf", "India & Gulf", "இந்தியா & வளைகுடா", "भारत एवं खाड़ी", "భారత్ & గల్ఫ్")}{opt4("Asia-Pacific", "Asia-Pacific", "ஆசிய-பசிபிக்", "एशिया-प्रशांत", "ఆసియా-పసిఫిక్")}</select></div>
              <div class="vwa-field"><label for="vwaMTopic">{bi("Topic / Question", "தலைப்பு / கேள்வி")}</label><textarea id="vwaMTopic" rows="3"></textarea></div>
              <button type="submit" class="vwa-btn vwa-btn-primary" style="width:100%;">{bi("Prepare Request", "கோரிக்கை உருவாக்கு")}</button>
            </form>
            <div id="vwaMentorResult" aria-live="polite"></div>
          </div>
          <div class="vwa-card">
            <div class="vwa-eyebrow" style="margin-bottom:6px;">{bi("Closing Shanti Mantra", "நிறைவு சாந்தி மந்திரம்")}</div>
            <h3 class="vwa-h3">{bi("Closing Every Session in Stillness", "அமைதியுடன் வகுப்பு நிறைவு")}</h3>
            <p style="font-size:1.05rem;font-weight:600;color:var(--crimson);margin:14px 0;">ஓம் பூர்ணமத: பூர்ணமிதம் பூர்ணாத் பூர்ணமுதச்யதே |<br>ஓம் சாந்தி: சாந்தி: சாந்தி: ||</p>
            <p style="color:var(--ink-2);font-size:0.9rem;margin:0;">{bi("That Supreme is Whole; this creation is Whole. May peace abide in body, mind, and world.", "அந்தப் பரம்பொருள் முழுமையானது; இப்பிரபஞ்சமும் முழுமையானது. உடலிலும் மனதிலும் உலகிலும் அமைதி நிலவட்டும்.")}</p>
          </div>
        </div>
      </div>
    </section>
    ''', academy))
    generated.append(cl_path)

    en_path = "enroll/index.html"
    en_r = rel_root(en_path)
    lvl_opts = "\n".join(
        opt4(
            str(l["level"]),
            f'Level {l["level"]}: {l["rank_en"]} ({l["color_name"]} · {l["duration_en"]})',
            f'நிலை {l["level"]}: {l["rank_ta"].split("(")[0].strip()} ({l["duration_ta"]})',
            f'स्तर {l["level"]}: {_lookup_i18n(_I18N_HI, l["rank_en"])} ({_lookup_i18n(_I18N_HI, l["duration_en"])})',
            f'స్థాయి {l["level"]}: {_lookup_i18n(_I18N_TE, l["rank_en"])} ({_lookup_i18n(_I18N_TE, l["duration_en"])})',
        )
        for l in levels
    )
    write_page(en_path, render_shell(en_path, "Admissions & Optional Registration | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "Browse and learn across Guru Kula Desam without restriction. Create an optional Learner ID only if you wish to save your progress.", "enroll", f'''
    <section class="vwa-section-sm" style="border-bottom:1px solid var(--border);background:var(--bg-soft);">
      <div class="vwa-container">
        <nav class="vwa-breadcrumb"><a href="{en_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <span>{bi("Admissions", "சேர்க்கை")}</span></nav>
        <div class="vwa-eyebrow">{bi("Open Learning · Registration Is Optional", "திறந்த கல்வி · பதிவு முழுமையாக விருப்பத்திற்குரியது")}</div>
        <h1 class="vwa-h1">{bi("Admissions & Optional Learner ID", "சேர்க்கை & விருப்ப மாணவர் பதிவு")}</h1>
        <p class="vwa-lead">{bi("You can browse and study the entire site freely without registering. Create a Learner ID below only if you would like to track your chapters, assessments, and progress.", "எவ்விதப் பதிவும் இன்றி இத்தளத்தின் அனைத்து நூல்கள், வகுப்புகள் மற்றும் இசையையும் தடையின்றிப் பயன்படுத்தலாம். உங்கள் கற்றல் முன்னேற்றத்தைச் சேமிக்க விரும்பினால் மட்டும் கீழே மாணவர் பதிவு உருவாக்கலாம்.")}</p>
      </div>
    </section>
    <section class="vwa-section-sm">
      <div class="vwa-container">
        <div class="vwa-two-col">
          <div class="vwa-card">
            <div class="vwa-eyebrow" style="margin-bottom:6px;">{bi("Optional Progress Tracking · Add Multiple Siblings", "விருப்ப முன்னேற்றப் பதிவு · குடும்ப உறுப்பினர்களைச் சேர்க்கலாம்")}</div>
            <h2 class="vwa-h3" style="margin-bottom:14px;">{bi("Create a Learner ID (Optional)", "மாணவர் கணக்கு உருவாக்குக (விருப்பம்)")}</h2>
            <form id="vwaFreeEnrollForm">
              <div class="vwa-field"><label for="vwaEnrName">{bi("Learner Name", "மாணவர் பெயர்")}</label><input id="vwaEnrName" type="text" required></div>
              <div class="vwa-field"><label for="vwaEnrEmail">{bi("Parent or Learner Email (optional)", "மின்னஞ்சல் (விருப்பம்)")}</label><input id="vwaEnrEmail" type="email"></div>
              <div class="vwa-field"><label for="vwaEnrLevel">{bi("Starting Level", "தொடக்க நிலை")}</label><select id="vwaEnrLevel">{lvl_opts}</select></div>
              <div class="vwa-field"><label for="vwaEnrLang">{bi("Language Track", "மொழிப் பாதை")}</label><select id="vwaEnrLang">{opt4("Tamil", "Tamil (தமிழ்)", "தமிழ்", "तमिल (தமிழ்)", "తమిళం (தமிழ்)")}{opt4("English", "English", "ஆங்கிலம்", "अंग्रेज़ी", "ఇంగ్లీష్")}{opt4("Telugu", "Telugu (తెలుగు)", "தெலுங்கு (తెలుగు)", "तेलुगु (తెలుగు)", "తెలుగు")}{opt4("Hindi", "Hindi (हिन्दी)", "இந்தி (हिन्दी)", "हिन्दी", "హిందీ (हिन्दी)")}</select></div>
              <div class="vwa-field"><label for="vwaEnrTz">{bi("Live Q&A Timezone", "நேரலை Q&A நேர மண்டலம்")}</label><select id="vwaEnrTz">{opt4("Americas", "Americas (EST/PST)", "அமெரிக்கா (EST/PST)", "अमेरिका (EST/PST)", "అమెరికా (EST/PST)")}{opt4("Europe-UK", "UK & Europe (GMT/CET)", "யுகே & ஐரோப்பா (GMT/CET)", "यूके एवं यूरोप (GMT/CET)", "యూకే & యూరప్ (GMT/CET)")}{opt4("India-Gulf", "India & Gulf (IST/GST)", "இந்தியா & வளைகுடா (IST/GST)", "भारत एवं खाड़ी (IST/GST)", "భారత్ & గల్ఫ్ (IST/GST)")}{opt4("Asia-Pacific", "Asia-Pacific (SGT/AEST)", "ஆசிய-பசிபிக் (SGT/AEST)", "एशिया-प्रशांत (SGT/AEST)", "ఆసియా-పసిఫిక్ (SGT/AEST)")}</select></div>
              <button type="submit" class="vwa-btn vwa-btn-crimson" style="width:100%;">{bi("Create Learner ID", "மாணவர் பதிவை உருவாக்குக")}</button>
            </form>
            <div id="vwaEnrollResult" aria-live="polite"></div>
          </div>
          <div style="display:flex;flex-direction:column;gap:20px;">
            <div class="vwa-card">
              <div class="vwa-eyebrow" style="margin-bottom:6px;">{bi("No Restriction · Start Immediately", "தடையில்லாக் கல்வி · உடனே தொடங்குங்கள்")}</div>
              <h2 class="vwa-h3">{bi("Why Registration Is Optional", "பதிவு ஏன் விருப்பத்திற்குரியது?")}</h2>
              <p style="color:var(--ink-2);font-size:0.92rem;line-height:1.72;margin:0 0 14px;">
                {bi("Every textbook, Indian school board chapter, counseling course, audio lesson, video class, and music album on Guru Kula Desam can be accessed directly without signing in.", "குரு குல தேசத்தின் அனைத்துப் பாடநூல்கள், இந்தியப் பள்ளி வாரிய இயல்கள், வழித்துணைப் பாடங்கள், ஒலி–காணொளி வகுப்புகள் மற்றும் பக்தி இசை அனைத்தையும் உள்நுழையாமலேயே படிக்கலாம்.")}
              </p>
              <p style="color:var(--ink-2);font-size:0.92rem;line-height:1.72;margin:0 0 18px;">
                {bi("Create a Learner ID only if you want your chapter completions, quiz reflections, and personal study plan saved for your return.", "நீங்கள் முடித்த இயல்கள், மதிப்பீடுகள் மற்றும் தனிப்பயன் பாடத்திட்டத்தைச் சேமித்துத் தொடர விரும்பினால் மட்டும் ஒரு மாணவர் அடையாளத்தை உருவாக்கிக் கொள்ளலாம்.")}
              </p>
              <div style="display:flex;gap:10px;flex-wrap:wrap;">
                <a class="vwa-btn vwa-btn-primary vwa-btn-sm" href="{en_r}/books/">{bi("Open Library →", "நூலகம் →")}</a>
                <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="{en_r}/boards/">{bi("School Boards", "பள்ளி வாரியங்கள்")}</a>
                <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="{en_r}/courses/">{bi("Counseling", "வழித்துணை")}</a>
                <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="{en_r}/contact/">{bi("Contact Us", "தொடர்பு")}</a>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
    ''', academy))
    generated.append(en_path)

    ab_path = "about/index.html"
    ab_r = rel_root(ab_path)
    write_page(ab_path, render_shell(ab_path, "About | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "Guru Kula Desam — remembering the Gurukulam heritage of Bharata Varsha and the people walking together in character and light.", "about", f'''
    <section class="vwa-section-sm vwa-page-hero" style="border-bottom:1px solid var(--border);">
      <div class="vwa-container">
        <nav class="vwa-breadcrumb"><a href="{ab_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <span>{bi("About", "அறிக")}</span></nav>
        <div class="vwa-eyebrow">{bi("Om Saha Navavatu · Duty. Dignity. Discipline. Divinity.", "ஓம் சஹ நாவவது · கடமை. கண்ணியம். கட்டுப்பாடு. தெய்வீகம்.")}</div>
        <h1 class="vwa-h1">{bi("Guru Kula Desam", "குரு குல தேசம்")}</h1>
        <p class="vwa-lead">{bi("First gratitude to the Divine. Once, this sacred land of Bharata Varsha shone as a Guru Kula Desam. Simply to remind us of that heritage, in humble obedience to the Divine will, this effort was begun.", "இறைவனுக்கு முதல் நன்றி. இந்த பாரத வர்ஷம் ஒரு காலத்தில் குரு குல தேசமாகத் திகழ்ந்திருந்தது. அதை நினைவுபடுத்தவே, இறைவனின் ஆணைப்படி இந்த முயற்சி.")}</p>
      </div>
    </section>

    <section class="vwa-section" id="our-story">
      <div class="vwa-container" style="display:flex;flex-direction:column;gap:40px;">

        <!-- 1. Simple, Sincere Origin Story -->
        <div class="vwa-card" style="padding:30px 32px;border-left:4px solid #1D4ED8;background:#F8FAFC;">
          <blockquote style="margin:0 0 18px;padding:0;font-family:'Noto Serif Tamil','Tiro Tamil',Georgia,serif;font-size:1.08rem;line-height:1.9;color:#1E1B4B;">
            இறைவனுக்கு முதல் நன்றி.<br>
            இந்த பாரத வர்ஷம் ஒரு காலத்தில் குரு குல தேசமாக திகழ்ந்திருந்தது. அதை நினைவுபடுத்தவே, இறைவனின் ஆணைப்படி இந்த முயற்சி.<br>
            <strong>வாழ்க, பரத குல தேசம்! வளர்க, பாரத குரு தேசம்!</strong>
          </blockquote>
          <p style="margin:0 0 14px;color:var(--ink-2);line-height:1.8;font-size:0.97rem;">
            {bi("Long ago across Bharata Varsha, learning was not separated from character. Children and elders alike grew within the quiet warmth of a Gurukulam — where duty, dignity, discipline, and reverence for life were learned simply by living them together each day.", "பண்டைய பாரத வர்ஷத்தில் கல்வி என்பது நற்பண்பிலிருந்து பிரிந்து நிற்கவில்லை. கடமை, கண்ணியம், கட்டுப்பாடு மற்றும் உயிர்களிடத்து அன்பு ஆகியவை அன்றாட வாழ்க்கையின் வழியே குருகுல மரபில் இயல்பாக வளர்ந்தன.")}
          </p>
          <p style="margin:0;color:var(--ink-2);line-height:1.8;font-size:0.97rem;">
            {bi("This quiet effort exists simply to remember that spirit and pass it forward honestly — doing our duty while helping one another grow our soul's experience toward clarity and inner light, so each of us can become the shining star we are meant to be.", "அந்தப் புனித மரபை நினைவுபடுத்தி, அமைதியாக நம் கடமையைச் செய்துகொண்டே, ஒவ்வொருவரும் தம் ஆன்ம அனுபவத்தை வளர்த்து அக ஒளியாக உயர ஒருவருக்கொருவர் உதவும் எளிய முயற்சியே இது.")}
          </p>
        </div>

        <!-- 2. The People Behind Guru Kula Desam -->
        <div id="our-people">
          <div class="vwa-eyebrow" style="margin-bottom:6px;">{bi("Fellow Travelers", "இணைந்து நடக்கும் மனிதர்கள்")}</div>
          <h2 class="vwa-h2" style="margin-top:0;">{bi("The People Behind Guru Kula Desam", "குரு குல தேசத்தின் மனிதர்கள்")}</h2>
          <p style="color:var(--ink-2);max-width:800px;line-height:1.72;margin-bottom:20px;">
            {bi("We are simply human beings who believe character is what matters most — doing our duty quietly and helping one another grow toward inner light.", "நற்பண்பு மட்டுமே வாழ்வில் முதன்மையானது என நம்பி, அமைதியாக நம் கடமையைச் செய்து ஒருவருக்கொருவர் அக ஒளியை நோக்கி உதவும் சக மனிதர்கள் நாம்.")}
          </p>
          <div class="vwa-role-cards-grid">
            <div class="vwa-card" style="border-top:3.5px solid #1D4ED8;">
              <div style="font-size:0.74rem;font-weight:800;text-transform:uppercase;letter-spacing:0.08em;color:#1D4ED8;margin-bottom:4px;">{bi("Servant of the World", "உலகத் தொண்டன்")}</div>
              <h3 class="vwa-h3" style="margin:0 0 4px;">{bi("Nagarajan Balasubramanian", "நாகராஜன் பாலசுப்பிரமணியன்")}</h3>
              <div style="font-size:0.84rem;color:#475569;font-weight:600;margin-bottom:10px;">{bi("IT Professional · 25+ Years", "தகவல் தொழில்நுட்பத் துறை · 25+ ஆண்டுகள்")}</div>
              <a href="https://www.linkedin.com/in/nagarajan-balasubramanian-7a39022/" target="_blank" rel="noopener" style="font-size:0.84rem;font-weight:700;color:#1D4ED8;text-decoration:none;">LinkedIn ↗</a>
            </div>
            <div class="vwa-card" style="border-top:3.5px solid #4A1D96;">
              <div style="font-size:0.74rem;font-weight:800;text-transform:uppercase;letter-spacing:0.08em;color:#4A1D96;margin-bottom:4px;">{bi("Servant of the Universe", "பிரபஞ்சத் தொண்டர்")}</div>
              <h3 class="vwa-h3" style="margin:0 0 4px;">{bi("Thamarai Elangovan", "தாமரை இளங்கோவன்")}</h3>
              <div style="font-size:0.84rem;color:#475569;font-weight:600;">MCA, M.Phil</div>
            </div>
            <div class="vwa-card" style="border-top:3.5px solid #0D9488;">
              <div style="font-size:0.74rem;font-weight:800;text-transform:uppercase;letter-spacing:0.08em;color:#0F766E;margin-bottom:4px;">{bi("Servant of the MetaVerse", "மெட்டாவெர்ஸ் தொண்டர்")}</div>
              <h3 class="vwa-h3" style="margin:0 0 4px;">{bi("Sasha Nagarajan", "சாஷா நாகராஜன்", "साशा नागराजन", "సాషా నాగరాజన్")}</h3>
            </div>
            <div class="vwa-card" style="border-top:3.5px solid #4A1D96;">
              <div style="font-size:0.74rem;font-weight:800;text-transform:uppercase;letter-spacing:0.08em;color:#4A1D96;margin-bottom:4px;">{bi("Servant of the Omniverse", "பேரண்டத் தொண்டர்")}</div>
              <h3 class="vwa-h3" style="margin:0 0 4px;">{bi("Ishaan Nagarajan", "இஷான் நாகராஜன்", "ईशान नागराजन", "ఇషాన్ నాగరాజన్")}</h3>
            </div>
          </div>
        </div>

        <div class="vwa-card" style="padding:24px 28px;display:flex;align-items:center;justify-content:space-between;flex-wrap:wrap;gap:16px;">
          <div>
            <h3 class="vwa-h3" style="margin:0 0 4px;">{bi("Location & Contact Details", "இடம் & தொடர்பு விவரங்கள்")}</h3>
            <p style="margin:0;color:var(--ink-2);font-size:0.92rem;">{bi("Guru Kula Desam · Kovaipudur, Coimbatore — view our map, official contact addresses, and inquiry form.", "குரு குல தேசம் · கோவைப்புதூர், கோயம்புத்தூர் — முகவரி, வரைபடம் மற்றும் தொடர்புப் படிவம்.")}</p>
          </div>
          <a class="vwa-btn vwa-btn-primary" href="{ab_r}/contact/">{bi("Go to Contact Page →", "தொடர்புப் பக்கத்திற்குச் செல்க →")}</a>
        </div>

      </div>
    </section>
    ''', academy))
    generated.append(ab_path)

    # =====================================================================
    # 7B. DEDICATED CONTACT PAGE (/contact/) — Location, Map, Official Emails & Inquiry Form
    # =====================================================================
    ct_path = "contact/index.html"
    ct_r = rel_root(ct_path)
    write_page(ct_path, render_shell(ct_path, "Contact | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "Contact Guru Kula Desam in Kovaipudur, Coimbatore. View our location, official support/help/inquiry addresses, and send a message directly.", "contact", f'''
    <section class="vwa-section-sm vwa-page-hero" style="border-bottom:1px solid var(--border);">
      <div class="vwa-container">
        <nav class="vwa-breadcrumb"><a href="{ct_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <span>{bi("Contact", "தொடர்பு")}</span></nav>
        <div class="vwa-eyebrow">{bi("Location · Requests · Inquiries", "முகவரி · வேண்டுகோள் · விசாரணை")}</div>
        <h1 class="vwa-h1">{bi("Contact Guru Kula Desam", "குரு குல தேசம் தொடர்பு")}</h1>
        <p class="vwa-lead">{bi("Reach us directly for study guidance, technical support, course inquiries, or to visit us in Kovaipudur, Coimbatore.", "கற்றல் உதவி, தொழில்நுட்ப ஆதரவு, பாட விசாரணைகள் அல்லது கோவைப்புதூர் நேர்முக வருகைக்கு எங்களை நேரடியாகத் தொடர்பு கொள்ளலாம்.")}</p>
      </div>
    </section>

    <section class="vwa-section">
      <div class="vwa-container">
        <div id="location" class="vwa-two-col" style="gap:28px;align-items:start;">

          <!-- Left: Location, Phone, Official Role Emails & Map -->
          <div class="vwa-card" style="padding:28px;">
            <div class="vwa-eyebrow" style="margin-bottom:6px;">{bi("Location & Official Desks", "முகவரி & நேரடித் தொடர்பு")}</div>
            <h2 class="vwa-h3" style="margin:0 0 14px;">{bi("Guru Kula Desam · Coimbatore", "குரு குல தேசம் · கோயம்புத்தூர்")}</h2>
            <p style="margin:0 0 14px;color:var(--ink-2);line-height:1.68;font-size:0.93rem;">
              <strong>{bi("Address:", "முகவரி:")}</strong><br>
              {bi("Guru Kula Desam, 32, SSS Jaya Enclave, Kovaipudur, Coimbatore – 641042, Tamil Nadu, India", "குரு குல தேசம், 32, SSS Jaya Enclave, கோவைப்புதூர், கோயம்புத்தூர் – 641042, தமிழ்நாடு, இந்தியா")}
            </p>
            <p style="margin:0 0 16px;color:var(--ink-2);font-size:0.93rem;line-height:1.7;">
              <strong>{bi("Phone (Thamarai Elangovan):", "தொலைபேசி (தாமரை இளங்கோவன்):")}</strong> <a href="tel:+918675807688" style="color:#1D4ED8;font-weight:700;text-decoration:none;">+91 86758 07688</a>
            </p>
            <div style="display:flex;flex-direction:column;gap:8px;padding:14px 16px;border-radius:12px;background:#F8FAFC;border:1px solid #E2E8F0;margin-bottom:18px;font-size:0.89rem;">
              <div style="font-size:0.74rem;font-weight:800;text-transform:uppercase;letter-spacing:0.08em;color:#475569;margin-bottom:2px;">{bi("Official Email Addresses", "அதிகாரப்பூர்வ மின்னஞ்சல் முகவரிகள்")}</div>
              <div><strong>{bi("Inquiry:", "விசாரணை:")}</strong> <a href="mailto:inquiry@gurukuladesam.org" style="color:#1D4ED8;font-weight:700;text-decoration:none;">inquiry@gurukuladesam.org</a></div>
              <div><strong>{bi("Support:", "ஆதரவு:")}</strong> <a href="mailto:support@gurukuladesam.org" style="color:#1D4ED8;font-weight:700;text-decoration:none;">support@gurukuladesam.org</a></div>
              <div><strong>{bi("Help:", "உதவி:")}</strong> <a href="mailto:help@gurukuladesam.org" style="color:#1D4ED8;font-weight:700;text-decoration:none;">help@gurukuladesam.org</a></div>
            </div>
            <div style="border-radius:12px;overflow:hidden;border:1px solid #CBD5E1;margin-bottom:14px;">
              <iframe title="Guru Kula Desam — Kovaipudur, Coimbatore Map" src="https://www.google.com/maps?q=32+SSS+Jaya+Enclave+Kovaipudur+Coimbatore+641042+Tamil+Nadu+India&amp;output=embed" width="100%" height="240" style="border:0;display:block;" loading="lazy" referrerpolicy="no-referrer-when-downgrade"></iframe>
            </div>
            <a class="vwa-btn vwa-btn-outline vwa-btn-sm" href="https://www.google.com/maps/search/?api=1&amp;query=32+SSS+Jaya+Enclave+Kovaipudur+Coimbatore+641042" target="_blank" rel="noopener">📍 {bi("Open in Google Maps ↗", "Google Maps-இல் காண்க ↗")}</a>
          </div>

          <!-- Right: Request & Inquiry Form (ONLY place with optional donate dropdown item) -->
          <div id="inquiry-form" class="vwa-card" style="padding:28px;">
            <div class="vwa-eyebrow" style="margin-bottom:6px;">{bi("Direct Message", "நேரடிச் செய்தி")}</div>
            <h2 class="vwa-h3" style="margin:0 0 12px;">{bi("Request & Inquiry Form", "விசாரணை & தொடர்புப் படிவம்")}</h2>
            <form id="gkdContactForm" style="display:flex;flex-direction:column;gap:13px;">
              <div class="vwa-field">
                <label for="gkdCName">{bi("Your Name", "உங்கள் பெயர்")}</label>
                <input id="gkdCName" type="text" required placeholder="Full name" data-placeholder-en="Full name" data-placeholder-ta="முழுப் பெயர்">
              </div>
              <div class="vwa-field">
                <label for="gkdCEmail">{bi("Email or Phone", "மின்னஞ்சல் அல்லது தொலைபேசி")}</label>
                <input id="gkdCEmail" type="text" required placeholder="name@example.com / +91...">
              </div>
              <div class="vwa-field">
                <label for="gkdCTopic">{bi("Select Request Type", "தொடர்பு நோக்கத்தைத் தேர்ந்தெடுக்கவும்")}</label>
                <select id="gkdCTopic">
                  {opt4("inquiry", "General Inquiry & Admissions (inquiry@gurukuladesam.org)", "பொது விசாரணை & சேர்க்கை (inquiry@gurukuladesam.org)", "सामान्य पूछताछ एवं प्रवेश (inquiry@gurukuladesam.org)", "సాధారణ విచారణ & ప్రవేశాలు (inquiry@gurukuladesam.org)")}
                  {opt4("support", "Technical or Learner Support (support@gurukuladesam.org)", "மாணவர் & தொழில்நுட்ப ஆதரவு (support@gurukuladesam.org)", "तकनीकी या शिक्षार्थी सहायता (support@gurukuladesam.org)", "సాంకేతిక లేదా విద్యార్థి సహాయం (support@gurukuladesam.org)")}
                  {opt4("help", "General Help, Feedback or Teaching (help@gurukuladesam.org)", "பொது உதவி & கருத்துகள் (help@gurukuladesam.org)", "सामान्य मदद, सुझाव या अध्यापन (help@gurukuladesam.org)", "సాధారణ సహాయం & సూచనలు (help@gurukuladesam.org)")}
                  {opt4("donation", "I would like to donate (donation@gurukuladesam.org)", "நன்கொடை வழங்க விரும்புகிறேன் (donation@gurukuladesam.org)", "मैं दान करना चाहता/चाहती हूँ (donation@gurukuladesam.org)", "నేను విరాళం ఇవ్వాలనుకుంటున్నాను (donation@gurukuladesam.org)")}
                </select>
              </div>
              <div id="gkdDonateQuietBox" style="display:none;padding:14px 16px;border-radius:10px;background:#F8FAFC;border:1px solid #CBD5E1;font-size:0.88rem;color:#0F172A;line-height:1.65;">
                {bi("With gratitude. You may write to ", "மனமார்ந்த நன்றி. ")}<a href="mailto:donation@gurukuladesam.org" style="color:#1D4ED8;font-weight:700;text-decoration:none;">donation@gurukuladesam.org</a>{bi(" or send directly via PayPal handle ", " முகவரிக்கு எழுதலாம் அல்லது PayPal வழியாக ")}<strong>influenzian</strong>:<br>
                <a href="https://paypal.me/influenzian" target="_blank" rel="noopener" style="display:inline-block;margin-top:6px;font-weight:700;color:#1D4ED8;">https://paypal.me/influenzian ↗</a>
              </div>
              <div class="vwa-field">
                <label for="gkdCMsg">{bi("Message", "செய்தி")}</label>
                <textarea id="gkdCMsg" rows="4" required placeholder="Share your request or question…" data-placeholder-en="Share your request or question…" data-placeholder-ta="உங்கள் வேண்டுகோள் அல்லது கேள்வியை எழுதுங்கள்…"></textarea>
              </div>
              <button type="submit" id="gkdContactSubmit" class="vwa-btn vwa-btn-crimson" style="align-self:flex-start;">{bi("Send Request", "செய்தி அனுப்புக")}</button>
              <div id="gkdContactStatus" style="display:none;font-size:0.87rem;color:#1D4ED8;font-weight:700;line-height:1.55;"></div>
            </form>
          </div>

        </div>
      </div>
    </section>
    <script>
      (function(){{
        var topic = document.getElementById("gkdCTopic");
        var dbox = document.getElementById("gkdDonateQuietBox");
        var form = document.getElementById("gkdContactForm");
        var btn = document.getElementById("gkdContactSubmit");
        var st = document.getElementById("gkdContactStatus");
        var aliasMap = {{
          inquiry: "inquiry@gurukuladesam.org",
          support: "support@gurukuladesam.org",
          help: "help@gurukuladesam.org",
          donation: "donation@gurukuladesam.org"
        }};
        var syncTopic = function(){{
          if (topic && dbox) dbox.style.display = topic.value === "donation" ? "block" : "none";
        }};
        var qp = new URLSearchParams(window.location.search).get("topic");
        if (qp && topic && aliasMap[qp]) {{
          topic.value = qp;
        }}
        syncTopic();
        if (topic) topic.addEventListener("change", syncTopic);
        if (form) {{
          form.addEventListener("submit", async function(ev){{
            ev.preventDefault();
            var name = (document.getElementById("gkdCName").value || "").trim();
            var contact = (document.getElementById("gkdCEmail").value || "").trim();
            var topicKey = topic ? topic.value : "inquiry";
            var topicLabel = topic ? topic.options[topic.selectedIndex].text : "Inquiry";
            var msg = (document.getElementById("gkdCMsg").value || "").trim();
            var toAlias = aliasMap[topicKey] || "inquiry@gurukuladesam.org";
            if (btn) btn.disabled = true;
            if (st) {{
              st.style.display = "block";
              st.style.color = "#334155";
              st.textContent = "Sending your message to " + toAlias + "...";
            }}
            try {{
              var resp = await fetch("https://gkd-email-router.nagaraj957.workers.dev/api/contact", {{
                method: "POST",
                headers: {{ "Content-Type": "application/json" }},
                body: JSON.stringify({{ name: name, contact: contact, topicKey: topicKey, topicLabel: topicLabel, message: msg }})
              }});
              var out = await resp.json();
              if (resp.ok && out && out.ok) {{
                st.style.color = "#0F766E";
                st.textContent = "Thank you, " + name + ". Your message has been sent via " + toAlias + ".";
                form.reset();
                syncTopic();
                if (btn) btn.disabled = false;
                return;
              }}
            }} catch (e) {{}}
            var mailto = "mailto:" + toAlias + "?subject=" + encodeURIComponent("[Guru Kula Desam] " + topicLabel + " — " + name) + "&body=" + encodeURIComponent("From: " + name + " (" + contact + ")\\nTopic: " + topicLabel + "\\n\\n" + msg);
            if (st) {{
              st.style.color = "#1D4ED8";
              st.textContent = "Opening your email app addressed to " + toAlias + " — or call/WhatsApp +91 86758 07688.";
            }}
            if (btn) btn.disabled = false;
            window.location.href = mailto;
          }});
        }}
      }})();
    </script>
    ''', academy))
    generated.append(ct_path)

    # =====================================================================
    # 7C. INNER SANCTUARY (/sanctuary/) — 60s Calm Reset · Evening Mirror · Dharma Dilemma
    # =====================================================================
    sn_path = "sanctuary/index.html"
    sn_r = rel_root(sn_path)
    write_page(sn_path, render_shell(sn_path, "Inner Sanctuary | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "Quiet soul-centered daily tools: 60-Second Calm Reset, Private Evening Conscience Mirror (stored locally on your device), and Dharma Dilemma Companion.", "courses", f'''
    <section class="vwa-section-sm vwa-page-hero" style="border-bottom:1px solid var(--border);">
      <div class="vwa-container">
        <nav class="vwa-breadcrumb"><a href="{sn_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <a href="{sn_r}/courses/">{bi("Counseling", "வழித்துணை")}</a> <span>/</span> <span>{bi("Inner Sanctuary", "அக அமைதி")}</span></nav>
        <div class="vwa-eyebrow">{bi("Quiet Daily Soul Practice · 100% Private", "அமைதியான அன்றாட ஆன்மப் பயிற்சி · முழுமையாகத் தனிப்பட்டது")}</div>
        <h1 class="vwa-h1">{bi("Inner Sanctuary", "அக அமைதி")}</h1>
        <p class="vwa-lead">{bi("Three gentle practices for real moments of life — steady your breath in 60 seconds, reflect privately with your conscience each evening, or weigh a difficult duty calmly through Dharma.", "வாழ்வின் அன்றாட நெருக்கடிகளில் துணை நிற்கும் மூன்று எளிய பயிற்சிகள் — 60 விநாடி மூச்சு அமைதி, மாலை மனசாட்சிப் பதிவு மற்றும் தர்ம சங்கடத் தெளிவு.")}</p>
      </div>
    </section>
    <section class="vwa-section-sm">
      <div class="vwa-container">
        <div id="gkdSanctuaryApp"></div>
      </div>
    </section>
    <script src="{sn_r}/assets/js/inner-sanctuary.js?v=24.0" defer></script>
    ''', academy))
    generated.append(sn_path)

    # =====================================================================
    # 8. ULTRA-CLEAN FULL-WIDTH WORKSPACES (/reader/, /pdf/, /my-learning/)
    # =====================================================================
    # 8A. /reader/ — 3-Pane AI-Guided Interactive Study Studio (Chapters | Book | AI Teacher)
    rd_path = "reader/index.html"
    rd_r = rel_root(rd_path)
    rd_body = f'''
    <div class="vwa-slim-bar no-print">
      <div class="vwa-slim-group">
        <select id="selBook" aria-label="Select Book"></select>
        <select id="selChapter" aria-label="Select Chapter"></select>
        <select id="selLesson" aria-label="Select Lesson" style="display:none;"></select>
      </div>
      <div class="vwa-mode-pills" role="tablist" aria-label="Study View Modes">
        <button type="button" class="vwa-mode-pill active" data-reader-view="book">📚 {bi("Book Reader", "புத்தகம்")}</button>
        <button type="button" class="vwa-mode-pill" data-reader-view="web">📖 {bi("Web Reader", "வலை")}</button>
        <button type="button" class="vwa-mode-pill" data-reader-view="audio">🎧 {bi("Audio Tutorial", "ஒலி")}</button>
        <button type="button" class="vwa-mode-pill" data-reader-view="video">▶ {bi("Video Tutorial", "காணொளி")}</button>
      </div>
      <div class="vwa-slim-group">
        <button type="button" id="vwaFontDec" class="vwa-slim-btn" title="Smaller text">A−</button>
        <button type="button" id="vwaFontInc" class="vwa-slim-btn" title="Larger text">A+</button>
        <button type="button" id="vwaAiToggle" class="vwa-slim-btn vwa-slim-btn-gold">{bi("Ask Acharya", "குருவிடம் கேள்")}</button>
      </div>
    </div>

    <div id="vwaStudioShell" class="vwa-studio-shell ai-collapsed">
      <div class="gkd-u-wrap">
        <div id="activeStudentStrip" style="display:none;"></div>
        <section class="gkd-u-pane" id="paneShelf" style="display:none;"><div id="booksShelfGrid"></div><div id="booksShelfPager"></div></section>
        <section class="gkd-u-pane active" id="paneReader">
          <div id="readerContent"><div style="padding:48px;text-align:center;color:var(--ink-muted);">{bi("Loading book…", "நூல் ஏற்றப்படுகிறது…")}</div></div>
        </section>
        <section class="gkd-u-pane" id="panePdfViewer" style="display:none;"><div id="pdfViewerBody"></div></section>
        <section class="gkd-u-pane" id="paneAssess" style="display:none;"><div id="assessContent"></div></section>
        <section class="gkd-u-pane" id="paneProgress" style="display:none;"><div id="progressPaneBody"></div></section>
      </div>
      <aside id="vwaAiTeacherPanel" class="vwa-ai-panel no-print" aria-label="Gurukulam Acharya Panel"></aside>
    </div>
    '''
    rd_scripts = f'''
    <script>
      window.GKD_PORTAL_MODE = "all";
      window.GKD_PORTAL_BASE = "{rd_r}";
      window.GKD_DATA_BASE = "{rd_r}/data";
    </script>
    <script src="{rd_r}/assets/js/univ-portal.js?v=25.0"></script>
    <script src="{rd_r}/assets/js/reader-modes.js?v=24.0"></script>
    <script src="{rd_r}/assets/js/ai-teacher.js?v=24.0"></script>
    <script>
      window.addEventListener("gkd:portal-ready", function () {{
        var api = window.GKD_PORTAL_API;
        if (!api) return;
        var p = new URLSearchParams(window.location.search);
        var bk = p.get("book") || "1";
        var ch = p.get("ch") ? Math.max(0, Number(p.get("ch")) - 1) : 0;
        if (!p.get("book")) api.openBookInReader("1", 0, 0, "chapter");
        var syncLinks = function () {{
          var selB = document.getElementById("selBook");
          var selC = document.getElementById("selChapter");
          var curB = (selB && selB.value) || bk;
          var curC = selC ? (Number(selC.value || 0) + 1) : (ch + 1);
          var cat = api.getCatalog && api.getCatalog();
          var meta = cat && cat.books ? cat.books.find(function(x){{ return String(x.key) === String(curB); }}) : null;
          var pdfA = document.getElementById("vwaSlimPdfLink");
          var quizA = document.getElementById("vwaSlimQuizLink");
          var sylA = document.getElementById("vwaSlimSylLink");
          if (pdfA) pdfA.href = "{rd_r}/pdf/?pdf=" + encodeURIComponent(curB) + "&edition=color";
          if (quizA) quizA.href = "{rd_r}/my-learning/?quiz=" + encodeURIComponent(curB) + "&ch=" + curC;
          if (sylA && meta && meta.slug) sylA.href = "{rd_r}/books/" + meta.slug + "/";
        }};
        setTimeout(syncLinks, 350);
        document.addEventListener("change", function(ev){{
          if (ev.target && (ev.target.id === "selBook" || ev.target.id === "selChapter")) setTimeout(syncLinks, 250);
        }});
      }});
    </script>
    '''
    write_page(rd_path, render_shell(rd_path, "Gurukulam Web Book Reader | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "3-Pane Interactive Study Studio with Illustrated Books and Text/Voice/Visual AI Teacher.", "books", rd_body, academy, extra_head=f'<link rel="stylesheet" href="{rd_r}/assets/css/univ.css?v=14.0">', extra_scripts=rd_scripts, body_class="vwa-site vwa-workspace vwa-reader-page", hide_footer=True))
    generated.append(rd_path)

    # 8B. /pdf/ — Full-Viewport Chapter-Split In-Page PDF Study Room
    pf_path = "pdf/index.html"
    pf_r = rel_root(pf_path)
    pf_body = f'''
    <div class="vwa-slim-bar no-print">
      <div class="vwa-slim-group">
        <a class="vwa-slim-btn" href="{pf_r}/books/">← {bi("Library", "நூலகம்")}</a>
        <span class="vwa-slim-title">{bi("Chapter-Split PDF Study Room", "இயல் வாரியான PDF வாசிப்பகம்")}</span>
      </div>
      <div class="vwa-mode-pills" role="navigation" aria-label="Study View Modes">
        <a class="vwa-mode-pill" href="{pf_r}/reader/?book=A&amp;ch=1&amp;view=video">▶ {bi("Video Tutorial", "காணொளி")}</a>
        <a class="vwa-mode-pill" href="{pf_r}/reader/?book=A&amp;ch=1&amp;view=audio">🎧 {bi("Audio Tutorial", "ஒலி")}</a>
        <a class="vwa-mode-pill" href="{pf_r}/reader/?book=A&amp;ch=1&amp;view=web">📖 {bi("Web Reader", "வலை")}</a>
        <a class="vwa-mode-pill" href="{pf_r}/reader/?book=A&amp;ch=1&amp;view=book">📚 {bi("Book Reader", "புத்தகம்")}</a>
        <span class="vwa-mode-pill active">📄 {bi("PDF Reader", "PDF")}</span>
        <a class="vwa-mode-pill" href="{pf_r}/reader/?book=A&amp;ch=1&amp;view=doc">📝 {bi("Document Reader", "ஆவணம்")}</a>
      </div>
    </div>
    <div class="gkd-u-wrap" style="padding:14px var(--gutter) 24px !important;">
      <div id="activeStudentStrip" style="display:none;"></div>
      <section class="gkd-u-pane" id="paneShelf" style="display:none;"><div id="booksShelfGrid"></div><div id="booksShelfPager"></div></section>
      <section class="gkd-u-pane" id="paneReader" style="display:none;"><select id="selBook"></select><select id="selChapter"></select><select id="selLesson"></select><div id="readerContent"></div></section>
      <section class="gkd-u-pane active" id="panePdfViewer"><div id="pdfViewerBody"><div style="padding:48px;text-align:center;color:var(--ink-muted);">{bi("Loading Chapter-Split PDF Study Room…", "PDF வாசிப்பகம் ஏற்றப்படுகிறது…")}</div></div></section>
      <section class="gkd-u-pane" id="paneAssess" style="display:none;"><div id="assessContent"></div></section>
      <section class="gkd-u-pane" id="paneProgress" style="display:none;"><div id="progressPaneBody"></div></section>
    </div>
    '''
    pf_scripts = f'''
    <script>window.GKD_PORTAL_MODE="all";window.GKD_PORTAL_BASE="{pf_r}";window.GKD_DATA_BASE="{pf_r}/data";</script>
    <script src="{pf_r}/assets/js/univ-portal.js?v=25.0"></script>
    <script>
      window.addEventListener("gkd:portal-ready", function(){{
        var api = window.GKD_PORTAL_API;
        if (!api) return;
        var p = new URLSearchParams(window.location.search);
        if (!p.get("pdf")) api.openPdfViewer("1", "color");
      }});
    </script>
    '''
    write_page(pf_path, render_shell(pf_path, "Chapter-Split PDF Study Room | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "Read fast chapter-split Color PDFs and Clean B&W Print PDFs inside the Academy.", "books", pf_body, academy, extra_head=f'<link rel="stylesheet" href="{pf_r}/assets/css/univ.css?v=14.0">', extra_scripts=pf_scripts, body_class="vwa-site vwa-workspace", hide_footer=True))
    generated.append(pf_path)

    # 8C. /my-learning/ — Clean 2-Tab Progress & Quizzes Dashboard
    ml_path = "my-learning/index.html"
    ml_r = rel_root(ml_path)
    ml_body = f'''
    <div class="vwa-slim-bar no-print">
      <div class="vwa-slim-group">
        <strong style="font-family:var(--font-display);font-size:0.94rem;margin-right:8px;">{bi("My Learning & Quizzes", "எனது கற்றல் & தேர்வுகள்")}</strong>
        <button class="gkd-u-tab active vwa-slim-btn" data-tab="paneProgress">{bi("Progress & Study Plan", "முன்னேற்றம் & பாடத்திட்டம்")}</button>
        <button class="gkd-u-tab vwa-slim-btn" data-tab="paneAssess">{bi("Chapter Quizzes", "இயல் தேர்வுகள்")}</button>
      </div>
      <div class="vwa-slim-group">
        <a class="vwa-slim-btn" href="{ml_r}/student/">{bi("Student Hub", "மாணவர் மையம்")}</a>
        <a class="vwa-slim-btn" href="{ml_r}/courses/">{bi("20 Courses", "20 பாடங்கள்")}</a>
        <a class="vwa-slim-btn" href="{ml_r}/reader/">{bi("Book Reader", "நூல் வாசிப்பகம்")}</a>
        <a class="vwa-slim-btn" href="{ml_r}/pdf/">{bi("Chapter PDF", "PDF நூல்")}</a>
      </div>
    </div>
    <div class="gkd-u-wrap">
      <div id="activeStudentStrip" style="display:none;"></div>
      <section class="gkd-u-pane" id="paneShelf" style="display:none;"><div id="booksShelfGrid"></div><div id="booksShelfPager"></div></section>
      <section class="gkd-u-pane" id="paneReader" style="display:none;"><select id="selBook"></select><select id="selChapter"></select><select id="selLesson"></select><div id="readerContent"></div></section>
      <section class="gkd-u-pane" id="panePdfViewer" style="display:none;"><div id="pdfViewerBody"></div></section>
      <section class="gkd-u-pane active" id="paneProgress"><div id="progressPaneBody"></div></section>
      <section class="gkd-u-pane" id="paneAssess">
        <div class="gkd-reader-bar" style="margin-bottom:16px;">
          <select id="quizBookSelect" class="gkd-select"></select>
          <select id="quizChapterSelect" class="gkd-select"></select>
          <button class="gkd-btn gkd-btn-indigo" id="btnRebuildQuiz">{bi("New Quiz Paper", "புதிய வினாத்தாள்")}</button>
        </div>
        <div id="assessContent"></div>
      </section>
    </div>
    '''
    ml_scripts = f'''
    <script>window.GKD_PORTAL_MODE="all";window.GKD_PORTAL_BASE="{ml_r}";window.GKD_DATA_BASE="{ml_r}/data";</script>
    <script src="{ml_r}/assets/js/univ-portal.js?v=25.0"></script>
    <script>
      window.addEventListener("gkd:portal-ready", function(){{
        var api = window.GKD_PORTAL_API;
        if (!api) return;
        var p = new URLSearchParams(window.location.search);
        if (!p.get("quiz")) {{ api.switchMainTab("paneProgress"); if (api.renderProgressPane) api.renderProgressPane(); }}
      }});
    </script>
    '''
    write_page(ml_path, render_shell(ml_path, "My Learning & Quizzes | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "Track learner progress, saved study plans, and interactive chapter quizzes.", "student", ml_body, academy, extra_head=f'<link rel="stylesheet" href="{ml_r}/assets/css/univ.css?v=14.0">', extra_scripts=ml_scripts, body_class="vwa-site vwa-workspace vwa-workspace-padded"))
    generated.append(ml_path)

    # =====================================================================
    # 8D. v6.0 ONLINE SCHOOL OS PAGES: /courses/, /student/, /parent/, /teacher/, /admin/
    # =====================================================================
    co_path = "courses/index.html"
    co_r = rel_root(co_path)
    write_page(co_path, render_shell(co_path, "Life & Healing Counseling Courses | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "Guided Vedic counseling courses for students, young adults, families, parents, and working professionals.", "courses", f'''
    <section class="vwa-section-sm vwa-page-hero" style="border-bottom:1px solid var(--border);">
      <div class="vwa-container" style="display:flex;justify-content:space-between;align-items:flex-end;gap:24px;flex-wrap:wrap;">
        <div>
          <nav class="vwa-breadcrumb"><a href="{co_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <span>{bi("Counseling Courses", "ஆலோசனைப் பாடங்கள்")}</span></nav>
          <div class="vwa-eyebrow">{bi("Vedic Life & Healing Guidance · Guided Courses", "வேத வாழ்வியல் & அக நல வழிகாட்டல் · பாடத்தொகுப்பு")}</div>
          <h1 class="vwa-h1">{bi("Healing & Life Counseling Courses", "அக நலம் & வாழ்வியல் ஆலோசனைப் பாடங்கள்")}</h1>
          <p class="vwa-lead">{bi("Sincere, patient Vedic courses for students, young adults, couples, parents, and working professionals — offering steady clarity and inner balance rooted in classical Indian wisdom.", "மாணவர்கள், இளைஞர்கள், குடும்பங்கள், பெற்றோர்கள் மற்றும் பணியாளர்கள் அனைவருக்கும் அமைதியும் தெளிவும் தரும் வேத வாழ்வியல் ஆலோசனைப் பாடங்கள்.")}</p>
        </div>
        <a class="vwa-btn vwa-btn-crimson" href="{co_r}/assessment/">{bi("Find a Course via Placement Guide →", "வழிகாட்டி மூலம் பாடத் தேர்வு →")}</a>
      </div>
    </section>
    <section class="vwa-section-sm"><div class="vwa-container"><div class="gkd-ch-infographic-mount" data-ig-pack="site_hubs" data-ig-index="1" style="margin-bottom:22px;"></div><div id="vwaCoursesApp"><div class="vwa-card">{bi("Loading Counseling Courses…", "ஆலோசனைப் பாடங்கள் ஏற்றப்படுகின்றன…")}</div></div></div></section>
    ''', academy, extra_scripts=f'<script src="{co_r}/assets/js/school-os.js?v=24.0"></script>'))
    generated.append(co_path)

    # Dedicated Counseling Course Pages (/courses/<id>/index.html)
    courses_catalog = json.loads((DATA / "character_courses.json").read_text(encoding="utf-8")).get("courses", [])
    for c_item in courses_catalog:
        cid = c_item["id"]
        cm_path = f"courses/{cid}/index.html"
        cm_r = rel_root(cm_path)
        write_page(
            cm_path,
            render_shell(
                cm_path,
                f"{c_item['title_en']} — Counseling Course | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.",
                f"{c_item['duration']} guided Vedic counseling course: {c_item['wish_en']}",
                "courses",
                f'''
                <section class="vwa-section-sm" style="padding-top:20px;padding-bottom:56px;">
                  <div class="vwa-container">
                    <nav class="vwa-breadcrumb" style="margin-bottom:16px;">
                      <a href="{cm_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span>
                      <a href="{cm_r}/courses/">{bi("Counseling Courses", "ஆலோசனைப் பாடங்கள்")}</a> <span>/</span>
                      <span>{bi(e(c_item["title_en"]), e(c_item["title_ta"]))}</span>
                    </nav>
                    <div class="gkd-ch-infographic-mount" data-ig-pack="course_{e(cid)}" data-ig-index="0" style="margin-bottom:20px;"></div>
                    <div class="vwa-counsel-studio ai-collapsed">
                      <div id="vwaCounselingBook" data-course-id="{e(cid)}">
                        <div class="vwa-card">{bi("Loading Counseling Course…", "ஆலோசனைப் பாடம் ஏற்றப்படுகிறது…")}</div>
                      </div>
                      <aside id="vwaAiCounselorPanel" class="vwa-ai-panel no-print" aria-label="Gurukulam Counselor"></aside>
                    </div>
                  </div>
                </section>
                ''',
                academy,
                extra_scripts=f'<script src="{cm_r}/assets/js/counseling-reader.js?v=24.0"></script>',
            ),
        )
        generated.append(cm_path)

    for role_slug, role_nav, role_id, role_title, role_desc, mount_id in [
        ("student/index.html", "student", "student", "Student Progress Hub — K-12 & Indian Boards | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "Student progress dashboard with Indian School Boards, Vedic foundation books, study streaks, and AI Teacher launch.", "vwaStudentDashboard"),
        ("parent/index.html", "parent", "parent", "Parent Progress Console — Family & Children | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "Monitor siblings, log family story nights, track children's reading & school milestones, and access parenting guides.", "vwaParentDashboard"),
        ("teacher/index.html", "teacher", "teacher", "Teacher & Acharya Studio — Cohorts & Lessons | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "Manage student cohorts, assign Board & Gurukulam chapters, and track lessons delivered.", "vwaTeacherDashboard"),
        ("admin/index.html", "admin", "", "Admin Mode — AI & Academy Control | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", "Configure live AI Teacher and voice settings, inspect book health, and backup LMS data.", "vwaAdminDashboard"),
    ]:
        rr = rel_root(role_slug)
        tracker_block = f'<div id="gkdRoleProgressHubMount" data-role-id="{role_id}" style="margin-bottom:28px;"></div>' if role_id else ""
        extra_js = f'<script src="{rr}/assets/js/school-os.js?v=27.0"></script>' + (f'\n  <script src="{rr}/assets/js/gkd-roles-hub.js?v=27.0"></script>' if role_id else "")
        write_page(role_slug, render_shell(role_slug, role_title, role_desc, role_nav, f'''
        <section class="vwa-section-sm">
          <div class="vwa-container">
            {tracker_block}
            <div id="{mount_id}"><div class="vwa-card">{bi("Loading workspace…", "பகுதி ஏற்றப்படுகிறது…")}</div></div>
          </div>
        </section>
        ''', academy, extra_scripts=extra_js))
        generated.append(role_slug)

    # =====================================================================
    # 8E. DEDICATED PROGRESS HUBS FOR ALL 7 ROLES (/reader-hub/, /researcher/, /seeker/, /counselor/, /roles/)
    # =====================================================================
    new_role_pages = [
        ("reader-hub/index.html", "reader-hub", "reader", "📖", "Book Reader Progress Hub", "நூல் வாசகர் முன்னேற்ற மையம்", "पुस्तक पाठक प्रगति हब", "పుస్తక పాఠకుల పురోగతి కేంద్రం",
         "Track your books in progress, yearly reading goals, saved wooden shelves, and favorite insights across Guru Kula Desam.",
         "நூலக அலமாரிகளில் நீங்கள் படிக்கும் நூல்கள், ஆண்டு வாசிப்பு இலக்கு, விருப்பப் பட்டியல் & முக்கியக் குறிப்புகளைப் பதிவு செய்க.",
         "अपने पठन लक्ष्य, सक्रिय पुस्तकें, सहेजी गई बुकशेल्फ़ और प्रिय अंशों को ट्रैक करें।",
         "మీ పఠన లక్ష్యాలు, చదువుతున్న పుస్తకాలు, సేవ్ చేసిన జాబితా & ఇష్టమైన నోట్స్ ట్రాక్ చేయండి."),
        ("researcher/index.html", "researcher", "researcher", "🔬", "Researcher Progress Hub", "ஆராய்ச்சியாளர் முன்னேற்ற மையம்", "शोधकर्ता प्रगति हब", "పరిశోధకుల పురోగతి కేంద్రం",
         "Organize primary-text research across Agamas, Bhashyas, Puranas, manuscripts & comparative traditions with exportable citation notes.",
         "ஆகமம், பாஷ்யம், புராணம், சுவடியியல் & ஒப்பீட்டு ஆய்வுக் குறிப்புகள் மற்றும் மேற்கோள்களைத் தொகுத்துப் பதிவு செய்க.",
         "आगम, भाष्य, पुराण, पांडुलिपि और तुलनात्मक ग्रंथों के शोध नोट्स एवं उद्धरण व्यवस्थित करें।",
         "ఆగమాలు, భాష్యాలు, పురాణాలు, తాళపత్రాలు & తులనాత్మక పరిశోధన నోట్స్ మరియు రిఫరెన్సులను నమోదు చేయండి."),
        ("seeker/index.html", "seeker", "seeker", "🪔", "Spiritual Seeker (Sadhaka) Hub", "ஆன்ம சாதகர் முன்னேற்ற மையம்", "आध्यात्मिक साधक प्रगति हब", "ఆధ్యాత్మిక సాధకుల పురోగతి కేంద్రం",
         "Track your daily Parayana across Ramayana, Mahabharata, 18 Mahapuranas, Agamas, saint biographies & quiet contemplation streaks.",
         "இராமாயணம், மகாபாரதம், 18 மகாபுராணங்கள், ஆகம பாராயணம் மற்றும் தினசரி ஆன்ம சாதனையைப் பதிவு செய்க.",
         "रामायण, महाभारत, 18 महापुराण, आगम पारायण एवं दैनिक साधना प्रगति को ट्रैक करें।",
         "రామాయణం, మహాభారతం, 18 మహాపురాణాలు, ఆగమాల పారాయణం మరియు నిత్య సాధన పురోగతిని ట్రాక్ చేయండి."),
        ("counselor/index.html", "counselor", "counselor", "🌿", "Counselor & Life Guide Hub", "வாழ்வியல் ஆலோசகர் முன்னேற்ற மையம்", "जीवन परामर्शदाता प्रगति हब", "జీవన సలహాదారుల పురోగతి కేంద్రం",
         "Track mastery of 108 Dharmic counseling & healing mini-books, curate seeker reading playlists, and maintain structured L1–L4 care notes.",
         "108 வாழ்வியல் & அக நல சிறுநூல் தேர்ச்சி, பரிந்துரை வாசிப்புப் பட்டியல்கள் & L1–L4 வழிகாட்டல் குறிப்புகளைப் பதிவு செய்க.",
         "108 जीवन-परामर्श एवं उपचार लघु-पुस्तकों की प्रगति, पठन अनुशंसाएँ एवं L1–L4 मार्गदर्शन नोट्स सहेजें।",
         "108 జీవన కౌన్సెలింగ్ మినీ-పుస్తకాల పురోగతి, పఠన సూచనలు & L1–L4 మార్గదర్శక నోట్స్ నమోదు చేయండి."),
    ]
    for r_path, r_nav, r_id, r_ico, t_en, t_ta, t_hi, t_te, d_en, d_ta, d_hi, d_te in new_role_pages:
        rr = rel_root(r_path)
        write_page(r_path, render_shell(
            r_path,
            f"{t_en} | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.",
            d_en,
            r_nav,
            f'''
            <section class="vwa-section-sm" style="border-bottom:1px solid var(--border);background:var(--bg-soft);">
              <div class="vwa-container">
                <nav class="vwa-breadcrumb"><a href="{rr}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <a href="{rr}/roles/">{bi("7 Roles", "7 பங்குகள்", "7 भूमिकाएँ", "7 పాత్రలు")}</a> <span>/</span> <span>{bi(t_en, t_ta, t_hi, t_te)}</span></nav>
                <div class="vwa-eyebrow">{r_ico} {bi("Dedicated Role Progress Hub", "தனிப்பட்ட பங்கு முன்னேற்ற மையம்", "समर्पित भूमिका प्रगति हब", "ప్రత్యేక పాత్ర పురోగతి కేంద్రం")}</div>
                <h1 class="vwa-h1">{bi(t_en, t_ta, t_hi, t_te)}</h1>
                <p class="vwa-lead">{bi(d_en, d_ta, d_hi, d_te)}</p>
              </div>
            </section>
            <section class="vwa-section-sm">
              <div class="vwa-container">
                <div id="gkdRoleProgressHubMount" data-role-id="{r_id}">
                  <div class="vwa-card">{bi("Loading your progress hub…", "உங்கள் முன்னேற்ற மையம் ஏற்றப்படுகிறது…", "आपका प्रगति हब लोड हो रहा है…", "మీ పురోగతి కేంద్రం లోడ్ అవుతోంది…")}</div>
                </div>
              </div>
            </section>
            ''',
            academy,
            extra_scripts=f'<script src="{rr}/assets/js/gkd-roles-hub.js?v=27.0"></script>',
        ))
        generated.append(r_path)

    roles_path = "roles/index.html"
    roles_r = rel_root(roles_path)
    write_page(roles_path, render_shell(
        roles_path,
        "7 Roles & Progress Hubs | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.",
        "Choose from 7 distinct roles — Student, Book Reader, Researcher, Spiritual Seeker, Teacher, Parent, and Counselor — each with its own progress hub and tailored library view.",
        "roles",
        f'''
        <section class="vwa-section-sm" style="border-bottom:1px solid var(--border);background:var(--bg-soft);">
          <div class="vwa-container">
            <nav class="vwa-breadcrumb"><a href="{roles_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <span>{bi("7 Roles & Progress Hubs", "7 பங்குகள் & முன்னேற்ற மையங்கள்", "7 भूमिकाएँ एवं प्रगति हब", "7 పాత్రలు & పురోగతి కేంద్రాలు")}</span></nav>
            <div class="vwa-eyebrow">☸ {bi("Personalized Library & Progress Architecture", "தனிப்பயன் நூலகம் & முன்னேற்ற அமைப்பு", "व्यक्तिगत पुस्तकालय एवं प्रगति संरचना", "వ్యక్తిగత గ్రంథాలయం & పురోగతి విధానం")}</div>
            <h1 class="vwa-h1">{bi("7 Roles · 7 Library Views · 7 Progress Hubs", "7 பங்குகள் · 7 நூலகப் பார்வைகள் · 7 முன்னேற்ற மையங்கள்", "7 भूमिकाएँ · 7 पुस्तकालय दृश्य · 7 प्रगति हब", "7 పాత్రలు · 7 గ్రంథాలయ వీక్షణలు · 7 పురోగతి కేంద్రాలు")}</h1>
            <p class="vwa-lead">{bi("Whether you are a K-12 student, an avid book reader, a manuscript researcher, a spiritual seeker, a teacher, a parent, or a counselor — choose your role to open a tailored view of the books library and track your personal progress.", "நீங்கள் பள்ளி மாணவர், நூல் வாசகர், ஆராய்ச்சியாளர், ஆன்ம சாதகர், ஆசிரியர், பெற்றோர் அல்லது வாழ்வியல் ஆலோசகர் — உங்கள் பங்கைத் தேர்ந்தெடுத்து தனிப்பயன் நூலகப் பார்வையையும் முன்னேற்றப் பதிவையும் பெறுங்கள்.", "चाहे आप विद्यार्थी हों, पुस्तक पाठक, शोधकर्ता, आध्यात्मिक साधक, शिक्षक, अभिभावक या परामर्शदाता — अपनी भूमिका चुनें और अपना व्यक्तिगत पुस्तकालय व प्रगति हब खोलें।", "మీరు విద్యార్థి, పుస్తక పాఠకుడు, పరిశోధకుడు, ఆధ్యాత్మిక సాధకుడు, ఉపాధ్యాయుడు, తల్లిదండ్రులు లేదా సలహాదారు — మీ పాత్రను ఎంచుకుని ప్రత్యేక గ్రంథాలయ వీక్షణ & పురోగతి కేంద్రాన్ని తెరవండి.")}</p>
          </div>
        </section>
        <section class="vwa-section-sm">
          <div class="vwa-container">
            <div id="gkdRolesDirectoryMount">
              <div class="vwa-card">{bi("Loading 7 Role Hubs…", "7 பங்கு மையங்கள் ஏற்றப்படுகின்றன…", "7 भूमिका हब लोड हो रहे हैं…", "7 పాత్రల కేంద్రాలు లోడ్ అవుతున్నాయి…")}</div>
            </div>
          </div>
        </section>
        ''',
        academy,
        extra_scripts=f'<script src="{roles_r}/assets/js/gkd-roles-hub.js?v=27.0"></script>',
    ))
    generated.append(roles_path)

    # =====================================================================
    # 9. BACKWARDS-COMPATIBLE CERTIFICATION HUBS (/school/, /college/, /university/)
    # =====================================================================
    for hub_i, (rel_path, cert) in enumerate([("school/index.html", academy["certifications"][0]), ("college/index.html", academy["certifications"][1]), ("university/index.html", academy["certifications"][2])]):
        r = rel_root(rel_path)
        lvl_rows = []
        hub_keys = []
        for ln in cert["levels"]:
            l = levels_map[ln]
            pal = LEVEL_PALETTE[ln]
            for bk in l["mandatory_books"]:
                if str(bk) not in hub_keys:
                    hub_keys.append(str(bk))
            lvl_tag_en = f"Level {ln} · {e(l['color_name'])}"
            lvl_rows.append(f'<a class="vwa-level-row" href="{r}/levels/{l["slug"]}/" style="border-left:5px solid {pal["ribbon"] if ln != 7 else "#94A3B8"};"><div class="vwa-level-badge-block"><span style="font-size:0.75rem;font-weight:700;color:var(--ink-muted);">{bi(lvl_tag_en, f"நிலை {ln}")}</span><strong style="font-family:var(--font-display);font-size:1.25rem;">{bi(e(l["duration_en"]), e(l["duration_ta"]))}</strong></div><div><h3 class="vwa-h3">{bi(e(l["rank_en"]), e(l["rank_ta"].split("(")[0].strip()))}</h3><p style="margin:0;color:var(--ink-2);font-size:0.9rem;">{bi(e(l["meaning_en"]), e(l.get("meaning_ta", l["meaning_en"])))}</p></div><span class="vwa-btn vwa-btn-outline vwa-btn-sm">{bi("Open →", "திற →")}</span></a>')
        hub_books = "\n".join(render_book_card(book_map[k], level_by_book, levels_map, r) for k in hub_keys if k in book_map)
        write_page(rel_path, render_shell(rel_path, f"{cert['name_en']} | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.", cert["summary_en"], "levels", f'''
        <section class="vwa-section-sm" style="border-bottom:1px solid var(--border);background:var(--bg-soft);"><div class="vwa-container"><nav class="vwa-breadcrumb"><a href="{r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <span>{bi(e(cert["name_en"]), e(cert["name_ta"]))}</span></nav><div class="vwa-eyebrow">{bi(e(cert["duration_label"]), e(cert.get("duration_label_ta", cert["duration_label"])))}</div><h1 class="vwa-h1">{bi(e(cert["name_en"]), e(cert["name_ta"]))}</h1><p class="vwa-lead">{bi(e(cert["summary_en"]), e(cert.get("summary_ta", cert["summary_en"])))}</p></div></section>
        <section class="vwa-section-sm"><div class="vwa-container"><div class="gkd-ch-infographic-mount" data-ig-pack="site_hubs" data-ig-index="{hub_i + 2}" style="margin-bottom:22px;"></div><div class="vwa-level-row-list">{''.join(lvl_rows)}</div></div></section>
        <section class="vwa-section vwa-section-tint"><div class="vwa-container"><h2 class="vwa-h2" style="margin-bottom:24px;">{bi("Mandatory Core Books", "கட்டாய அடிப்படை நூல்கள்")}</h2><div class="vwa-book-grid">{hub_books}</div></div></section>
        ''', academy))
        generated.append(rel_path)

    # =====================================================================
    # 9B. MEDIA (/videos/), MUSIC (/audio/) & INDIAN BOARDS SCHOOL (/boards/)
    # =====================================================================
    vid_path = "videos/index.html"
    vid_r = rel_root(vid_path)
    write_page(
        vid_path,
        render_shell(
            vid_path,
            "Videos — Tamil Series, Devotional Films & Playlists | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.",
            "Watch all official Tamil devotional series, temple histories, Thirukkural, and Karmic Genie wisdom playlists hosted via Google Drive & fast stream.",
            "videos",
            f'''
            <section class="vwa-section-sm vwa-page-hero" style="border-bottom:1px solid var(--border);">
              <div class="vwa-container">
                <nav class="vwa-breadcrumb"><a href="{vid_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <span>{bi("Videos", "காணொளிகள்")}</span></nav>
                <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:24px;flex-wrap:wrap;">
                  <div style="max-width:780px;">
                    <div class="vwa-eyebrow">{bi("Guru Kula Desam · Karmic Genie · Google Drive Vault", "குரு குல தேசம் · கார்மிக் ஜீனி · Google Drive காப்பகம்")}</div>
                    <h1 class="vwa-h1">{bi("Videos — Episode Series & Full Playlists", "காணொளிகள் — தமிழ் தொடர்கள் & முழுத் தொகுப்புகள்")}</h1>
                    <p class="vwa-lead">{bi("Browse every official episode series, temple history (Thala Varalaru), Purana story, Thirukkural chapter, and devotional film—with complete episode lists and Google Drive + fast-stream playback.", "கோயில் தல வரலாறு, தேவி பாகவதம், 63 நாயன்மார்கள், சுத்த பக்தித் தமிழ் கதைகள், திருக்குறள், பக்திப் பாடல்கள் மற்றும் வாழ்வியல் தொடர்கள் அனைத்தையும் முழு அத்தியாயப் பட்டியலுடன் இங்கேயே காணலாம்.")}</p>
                  </div>
                  <a class="vwa-btn vwa-btn-crimson" href="{vid_r}/audio/">{bi("Switch to Music →", "இசைப் பகுதிக்குச் செல்க →")}</a>
                </div>
                <div id="vwaMediaHeroStats" class="vwa-hero-meta" style="margin-top:28px;"></div>
              </div>
            </section>
            <section class="vwa-section-sm">
              <div class="vwa-container">
                <div id="vwaVideosApp"><div class="vwa-card">{bi("Loading Episode Series & Playlists…", "தொடர்கள் & காணொளித் தொகுப்புகள் ஏற்றப்படுகின்றன…")}</div></div>
              </div>
            </section>
            ''',
            academy,
            extra_scripts=f'<script src="{vid_r}/assets/js/media-vault.js?v=24.0"></script>',
        ),
    )
    generated.append(vid_path)

    aud_path = "audio/index.html"
    aud_r = rel_root(aud_path)
    write_page(
        aud_path,
        render_shell(
            aud_path,
            "Music — Tamil Devotional Albums, Hymns & Persistent Audio | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.",
            "Listen continuously to Tamil devotional albums, Thiruppugazh, Thevaram, Thiruppavai, Thiruvarutpa, Thirukkural music, and Google Drive audio masters even while browsing the site.",
            "audio",
            f'''
            <section class="vwa-section-sm vwa-page-hero" style="border-bottom:1px solid var(--border);">
              <div class="vwa-container">
                <nav class="vwa-breadcrumb"><a href="{aud_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <span>{bi("Music", "இசை")}</span></nav>
                <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:24px;flex-wrap:wrap;">
                  <div style="max-width:780px;">
                    <div class="vwa-eyebrow">{bi("YouTube Music Official Releases · Google Drive Audio Masters · Plays Across Pages", "YouTube Music அதிகாரப்பூர்வ ஆல்பங்கள் · Google Drive ஆடியோ · தொடர் இசை")}</div>
                    <h1 class="vwa-h1">{bi("Music — Sacred Tamil Albums & Continuous Audio", "இசை — பக்திப் பாடல் ஆல்பங்கள் & தொடர் ஒலி")}</h1>
                    <p class="vwa-lead">{bi("Official Guru Kula Desam — Topic square album-art releases and Google Drive master audio tracks. Start any song and keep browsing Books, Counseling, or School while your music plays uninterrupted.", "அதிகாரப்பூர்வ குரு குல தேசம் ஆல்பம் வெளியீடுகள் & Google Drive ஆடியோ மாஸ்டர் பாடல்கள். எந்தப் பாடலையும் தொடங்கிவிட்டு தளத்தின் பிற பக்கங்களைப் பார்வையிட்டாலும் இசை தடையின்றித் தொடரும்.")}</p>
                  </div>
                  <a class="vwa-btn vwa-btn-crimson" href="{aud_r}/videos/">{bi("Switch to Videos →", "காணொளிப் பகுதிக்குச் செல்க →")}</a>
                </div>
                <div id="vwaAudioHeroStats" class="vwa-hero-meta" style="margin-top:28px;"></div>
              </div>
            </section>
            <section class="vwa-section-sm">
              <div class="vwa-container">
                <div id="vwaAudioApp"><div class="vwa-card">{bi("Loading Sacred Music Albums…", "பக்தி இசை ஆல்பங்கள் ஏற்றப்படுகின்றன…")}</div></div>
              </div>
            </section>
            ''',
            academy,
            extra_scripts=f'<script src="{aud_r}/assets/js/media-vault.js?v=24.0"></script>',
        ),
    )
    generated.append(aud_path)

    # Indian Education Boards 100% Local Web Books Hub (/boards/index.html)
    bd_path = "boards/index.html"
    bd_r = rel_root(bd_path)
    write_page(
        bd_path,
        render_shell(
            bd_path,
            "School — All Indian Education Boards (Classes 1–12) | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.",
            "100% local web-mode textbooks and chapter study guides across CBSE/NCERT, Tamil Nadu Samacheer Kalvi, ICSE/ISC, South & Pan-India State Boards, and NIOS for Classes 1 to 12.",
            "boards",
            f'''
            <section class="vwa-section-sm vwa-page-hero" style="border-bottom:1px solid var(--border);">
              <div class="vwa-container">
                <nav class="vwa-breadcrumb"><a href="{bd_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <span>{bi("School (Indian Boards)", "பள்ளி (இந்திய வாரியங்கள்)")}</span></nav>
                <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:24px;flex-wrap:wrap;">
                  <div style="max-width:780px;">
                    <div class="vwa-eyebrow">{bi("Guru Kula Desam School · 100% Local Web Textbooks · Classes 1–12", "குரு குல தேசம் பள்ளி · 100% உள்ளூர் வலைப் பாடநூல்கள் · வகுப்பு 1–12")}</div>
                    <h1 class="vwa-h1">{bi("All Indian Education Board Books — Live Web Mode", "அனைத்து இந்தியக் கல்வி வாரியப் பாடநூல்கள் — நேரடி வலைப் பதிப்பு")}</h1>
                    <p class="vwa-lead">{bi("Read complete Classes 1–12 board books 100% locally on this site — including official NCERT & Tamil Nadu Samacheer Kalvi textbook passages, formulas, worked examples, and interactive self-check practice Q&As across all 6 Indian board groups.", "சி.பி.எஸ்.இ (NCERT), தமிழ்நாடு சமச்சீர் கல்வி, ஐ.சி.எஸ்.இ மற்றும் அனைத்து இந்திய மாநில வாரியங்களின் 1 முதல் 12-ஆம் வகுப்பு வரையிலான பாடநூல்களை 100% உள்ளூர் வலைப் பதிப்பாக இங்கேயே படிக்கலாம்.")}</p>
                  </div>
                  <a class="vwa-btn vwa-btn-crimson" href="{bd_r}/books/">{bi("Explore Sacred Library →", "புனித நூலகம் காண்க →")}</a>
                </div>
                <div class="vwa-hero-meta" style="margin-top:28px;">
                  <div><strong>{bi("6 Board Groups", "6 வாரியக் குழுக்கள்")}</strong>{bi("CBSE · TN Samacheer · ICSE · States · NIOS", "CBSE · சமச்சீர் · ICSE · மாநிலங்கள் · NIOS")}</div>
                  <div><strong>{bi("Classes 1–12", "வகுப்பு 1–12")}</strong>{bi("Every Class Clickable & Local", "அனைத்து வகுப்புகளும் உள்ளூரில் தயார்")}</div>
                  <div><strong id="gkdBoardsTotalChapters">{bi("1,300+ Chapters", "1,300+ இயல்கள்")}</strong>{bi("100% Local Web Reading Mode", "100% உள்ளூர் வலை வாசிப்பு")}</div>
                  <div><strong id="gkdBoardsRichCount">{bi("205 Deep Editions", "205 முழுப் பதிப்புகள்")}</strong>{bi("Official NCERT & TNSCERT Excerpts", "அதிகாரப்பூர்வ NCERT & சமச்சீர் பகுதிகள்")}</div>
                </div>
              </div>
            </section>
            <section class="vwa-section-sm">
              <div class="vwa-container">
                <div id="gkdBoardsApp">
                  <div class="vwa-card" style="padding:28px;text-align:center;color:#0F766E;font-weight:700;">
                    {bi("Loading 100% Local Indian Education Boards Web Library…", "100% உள்ளூர் இந்தியக் கல்வி வாரிய நூலகம் ஏற்றப்படுகிறது…")}
                  </div>
                </div>
              </div>
            </section>
            ''',
            academy,
            extra_scripts=f'<script src="{bd_r}/assets/js/boards-reader.js?v=24.0"></script>',
        ),
    )
    generated.append(bd_path)

    # Settings & Personalization Dedicated Page (/settings/index.html)
    st_path = "settings/index.html"
    st_r = rel_root(st_path)
    write_page(
        st_path,
        render_shell(
            st_path,
            "Settings & Personalization | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.",
            "Manage your Google Sign-In, active role (Student, Parent, Teacher, Admin), sacred theme, mandala intensity, historic Tamil typography, saved bookmarks, and personal data backup.",
            "settings",
            f'''
            <section class="vwa-section-sm vwa-page-hero" style="border-bottom:1px solid var(--border);">
              <div class="vwa-container">
                <nav class="vwa-breadcrumb"><a href="{st_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <span>{bi("Settings & Personalization", "அமைப்புகள் & தனிப்பயனாக்கம்")}</span></nav>
                <div class="vwa-eyebrow">{bi("Account · Role · Sacred Visuals · Reading Preferences", "கணக்கு · பங்கு · புனித வடிவமைப்பு · வாசிப்பு விருப்பங்கள்")}</div>
                <h1 class="vwa-h1">{bi("Settings & Personalization", "அமைப்புகள் & தனிப்பயனாக்கம்")}</h1>
                <p class="vwa-lead">{bi("Sign in with Google to tailor Guru Kula Desam to your role, choose your sacred surface theme and chakra mandala intensity, adjust historic Tamil typography, manage bookmarks, and export your personal study backup.", "Google மூலம் உள்நுழைந்து உங்கள் பங்கிற்கு ஏற்ப தளத்தை வடிவமைக்கவும். வண்ணத் தீம், மண்டலப் பின்னணி, தமிழ் எழுத்துரு அளவு, சேமித்த பக்கங்கள் மற்றும் காப்புப் பதிவிறக்கத்தை இங்கே நிர்வகிக்கலாம்.")}</p>
              </div>
            </section>
            <section class="vwa-section-sm">
              <div class="vwa-container">
                <div id="gkdSettingsPageMount"><div class="vwa-card">{bi("Loading Settings & Personalization…", "அமைப்புகள் ஏற்றப்படுகின்றன…")}</div></div>
              </div>
            </section>
            ''',
            academy,
        ),
    )
    generated.append(st_path)

    # 108-Book Sacred Lives & Biographies Pavilion (/sacred-lives/index.html)
    sl_path = "sacred-lives/index.html"
    sl_r = rel_root(sl_path)
    sl_css = """
    <style>
      .sl-controls { margin-bottom: 24px; }
      .sl-search-row { display:flex; gap:10px; align-items:center; margin-bottom:14px; }
      .sl-search-input { flex:1; padding:13px 16px; border:1.5px solid var(--border); border-radius:12px; font-size:0.98rem; background:var(--surface, #fff); color:var(--ink, #111); box-shadow:0 2px 8px rgba(15,23,42,0.04); }
      .sl-search-input:focus { outline:none; border-color:#b45309; box-shadow:0 0 0 3px rgba(180,83,9,0.14); }
      .sl-wave-pills { display:flex; flex-wrap:wrap; gap:8px; margin-bottom:12px; }
      .sl-wave-desc { margin:6px 0 8px; color:var(--ink-muted, #475569); font-size:0.94rem; line-height:1.6; }
      .sl-count { font-size:0.84rem; color:var(--ink-muted, #64748b); font-weight:600; }
      .sl-grid { display:grid; grid-template-columns:repeat(auto-fill, minmax(260px, 1fr)); gap:22px; }
      .sl-card { background:var(--surface, #fff); border:1px solid var(--border, #e2e8f0); border-radius:14px; overflow:hidden; display:flex; flex-direction:column; box-shadow:0 4px 16px rgba(15,23,42,0.05); transition:transform .18s ease, box-shadow .18s ease; }
      .sl-card:hover { transform:translateY(-3px); box-shadow:0 12px 28px rgba(15,23,42,0.11); }
      .sl-cover-link { position:relative; display:block; aspect-ratio:2/3; background:#1e1b18; overflow:hidden; }
      .sl-cover-link img { width:100%; height:100%; object-fit:cover; display:block; }
      .sl-badge { position:absolute; top:10px; left:10px; color:#fff; font-size:0.72rem; font-weight:700; padding:4px 9px; border-radius:999px; letter-spacing:0.02em; box-shadow:0 2px 8px rgba(0,0,0,0.28); }
      .sl-body { padding:14px 15px 15px; display:flex; flex-direction:column; flex:1; gap:8px; }
      .sl-title { margin:0; font-size:0.98rem; line-height:1.4; }
      .sl-title a { color:var(--ink, #111); text-decoration:none; }
      .sl-title a:hover { color:#991b1b; }
      .sl-sub { margin:0; font-size:0.83rem; line-height:1.52; color:var(--ink-muted, #475569); display:-webkit-box; -webkit-line-clamp:3; -webkit-box-orient:vertical; overflow:hidden; flex:1; }
      .sl-actions { display:grid; grid-template-columns:1fr 1fr; gap:8px; margin-top:6px; }
      .sl-btn { text-align:center; padding:8px 10px; border-radius:9px; font-size:0.8rem; font-weight:700; text-decoration:none; transition:opacity .15s ease; }
      .sl-btn-primary { background:#7c1d26; color:#fff; }
      .sl-btn-primary:hover { opacity:0.92; }
      .sl-btn-outline { border:1px solid var(--border, #cbd5e1); color:var(--ink, #1e293b); background:var(--bg-soft, #f8fafc); }
      .sl-btn-outline:hover { border-color:#b45309; color:#7c1d26; }
      .sl-pdfs { display:flex; justify-content:space-between; gap:8px; padding-top:8px; border-top:1px dashed var(--border, #e2e8f0); font-size:0.78rem; }
      .sl-pdf-link { color:#0f766e; font-weight:700; text-decoration:none; }
      .sl-pdf-link:hover { text-decoration:underline; }
    </style>
    """
    write_page(
        sl_path,
        render_shell(
            sl_path,
            "108 Sacred Lives — Autobiographies & Complete Essence | Guru Kula Desam",
            "Explore all 108 standalone books (Books 99–206) of Adi Shankara, Maha Periyava, Vallalar, Agaththiyar, Bhrigu, Bharathiyar, Avvaiyar, Thiruvalluvar, Sekkizhar, Nakkeerar, all Rishis & 27 Rishikas, all 18 Siddhars, all Indian Mathas & Tamil Adheenams, all 14 Manus, and 24 Great Luminaries — readable in 4 languages with Scroll Atlases & Print PDFs.",
            "books",
            f'''
            <section class="vwa-section-sm vwa-page-hero" style="border-bottom:1px solid var(--border);background:var(--bg-soft);">
              <div class="vwa-container">
                <nav class="vwa-breadcrumb"><a href="{sl_r}/">{bi("Home", "முகப்பு")}</a> <span>/</span> <a href="{sl_r}/books/">{bi("Library", "நூலகம்")}</a> <span>/</span> <span>{bi("108 Sacred Lives", "108 மகான்கள் தன்வரலாறு")}</span></nav>
                <div class="vwa-eyebrow">{bi("108 Standalone Volumes · 756 Chapters · 5,292 Lessons · 4 Languages (TA · EN · HI · TE)", "108 தனித்தனி நூல்கள் · 756 இயல்கள் · 5,292 பாடங்கள் · 4 மொழிகள் (தமிழ் · EN · HI · TE)")}</div>
                <h1 class="vwa-h1">{bi("108 Sacred Lives — Autobiographies &amp; Complete Essence", "108 மகான்கள் தன்வரலாறு &amp; முழு நூல்சாரப் பேரகராதி", "108 पावन जीवनियाँ — आत्मकथा एवं सम्पूर्ण ग्रंथसार", "108 పవిత్ర జీవితాలు — ఆత్మకథలు &amp; సంపూర్ణ గ్రంథసారం")}</h1>
                <p class="vwa-lead">{bi("Every named Master, every Sapta Rishi &amp; 27 Vedic Rishikas, every one of the 18 Tamil Siddhars, every major Indian Matha &amp; Tamil Adheenam, every one of the 14 Manus, and 24 Great Luminaries — each in its own 49-lesson Sacred Autobiography &amp; Complete Works book with Illuminated Scroll Atlas, AntV Infographics, 4-language reading, and Color &amp; B&amp;W Print PDFs.", "ஆதி சங்கரர், மகா பெரியவா, வள்ளலார், அகத்தியர், பிருகு, பாரதியார், ஔவையார், திருவள்ளுவர், சேக்கிழார், நக்கீரர், அனைத்து ரிஷிகள் &amp; 27 ரிஷிகைகள், பதினெண் சித்தர்கள், பாரத மடங்கள் &amp; தமிழ் ஆதீனங்கள், 14 மனுக்கள் மற்றும் 24 ஞானியர் — ஒவ்வொருவருக்கும் தனித்தனி 49-பாட நூல், ஞான வரைபடம் &amp; 4 மொழி வாசிப்பு.")}</p>
                <div class="vwa-hero-meta" style="margin-top:20px;">
                  <div><strong>108</strong>{bi("Standalone Books (99–206)", "தனித்தனி நூல்கள் (99–206)")}</div>
                  <div><strong>5,292</strong>{bi("Illustrated Lessons", "பாடங்கள் &amp; அருள் கதைகள்")}</div>
                  <div><strong>4 Languages</strong>{bi("Tamil · English · Hindi · Telugu", "தமிழ் · ஆங்கிலம் · இந்தி · தெலுங்கு")}</div>
                  <div><strong>216 PDFs</strong>{bi("Color POD &amp; Vector B&amp;W Print", "வண்ண &amp; அச்சு B&amp;W PDF")}</div>
                </div>
              </div>
            </section>
            <section class="vwa-section-sm">
              <div class="vwa-container">
                <div id="gkdSacredLivesMount"><div class="vwa-card" style="padding:28px;text-align:center;">{bi("Loading all 108 Sacred Lives volumes…", "அனைத்து 108 மகான்கள் நூல்களும் ஏற்றப்படுகின்றன…")}</div></div>
              </div>
            </section>
            ''',
            academy,
            extra_head=sl_css,
            extra_scripts=f'<script src="{sl_r}/assets/js/sacred-lives-pavilion.js?v=1.1"></script>',
        ),
    )
    generated.append(sl_path)

    print(f"SUCCESS: Generated {len(generated)} v9.1 Role-Based Divine Sanctuary pages (incl. /sacred-lives/, /settings/, /boards/, /videos/, /audio/)!")


if __name__ == "__main__":
    main()
