#!/usr/bin/env python3
"""
Idempotent Site-Wide Navigation, Mobile Drawer & Footer Discoverability Sync
============================================================================
Ensures EVERY page across https://gurukuladesam.org prominently surfaces:
  1. Top-level `AI Gurus` pill + 3-column hover mega-menu (`/gurus/`, `/boards/`, `/sacred-lives/`, `/puranas/`, `/comparative/`)
  2. Enriched `Library` mega-menu (`108 Sacred Lives`, `18 Mahapuranas & Itihasas`, `Vedic Wisdom Series 1–12`, `Comparative Archive`)
  3. Mobile drawer (`#vwaMobileDrawer`) entries for `Thirukkural Online Classes`, `18 Live AI Gurus`, `108 Sacred Lives`, `18 Mahapuranas`, and `Comparative Archive`
  4. Footer (`Online School` column) entries for `Thirukkural Online Classes`, `18 Live AI Gurus`, `108 Sacred Lives`, `18 Mahapuranas`, and `Comparative Archive`

Safe & idempotent:
  - Auto-detects each HTML file's exact relative root prefix (`./`, `../`, `../../`) from `<a class="vwa-brand" href="...">`.
  - Uses explicit marker comments so repeated runs update cleanly with zero duplication.
  - Strictly skips any file without `<nav class="vwa-nav"`.
  - Zero HDD usage.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")

NAV_START = "<!-- GKD_AI_GURUS_MEGA_START -->"
NAV_END = "<!-- GKD_AI_GURUS_MEGA_END -->"
LIB_START = "<!-- GKD_LIB_NEW_ARCHIVES_START -->"
LIB_END = "<!-- GKD_LIB_NEW_ARCHIVES_END -->"
MOB_START = "<!-- GKD_MOBILE_NEW_LINKS_START -->"
MOB_END = "<!-- GKD_MOBILE_NEW_LINKS_END -->"
FTR_START = "<!-- GKD_FOOTER_NEW_LINKS_START -->"
FTR_END = "<!-- GKD_FOOTER_NEW_LINKS_END -->"


def build_ai_gurus_mega(prefix: str, is_active: bool) -> str:
    act = " active" if is_active else ""
    return f"""        {NAV_START}
        <!-- AI GURUS & RESEARCH HOVER MEGA MENU -->
        <div class="vwa-mega-item">
          <a href="{prefix}gurus/" class="vwa-mega-trigger{act}">
            <span class="t-en">AI Gurus</span><span class="t-ta">AI குருக்கள்</span><span class="t-hi">AI गुरु</span><span class="t-te">AI గురువులు</span>
          </a>
          <div class="vwa-mega-panel">
            <div class="vwa-mega-grid cols-3">
              <div class="vwa-mega-col">
                <h5>🧘 <span class="t-en">18 Live AI Subject Gurus</span><span class="t-ta">18 நேரலை AI குருக்கள்</span><span class="t-hi">18 लाइव AI विषय गुरु</span><span class="t-te">18 లైవ్ AI సబ్జెక్ట్ గురువులు</span></h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{prefix}gurus/"><span class="t-en">Chat Live With All 18 Gurus (Free)</span><span class="t-ta">18 குருக்களுடன் நேரடி உரையாடல்</span><span class="t-hi">सभी 18 गुरुओं से निःशुल्क संवाद</span><span class="t-te">18 గురువులతో ఉచిత లైవ్ చాట్</span></a>
                  <div class="vwa-mega-branch">
                    <a href="{prefix}gurus/?mind=intelligent"><span class="t-en">11 Rishis — Math, Physics, Chem, CS, Tamil</span><span class="t-ta">11 ரிஷிகள் — கணிதம், அறிவியல், தமிழ்</span><span class="t-hi">11 ऋषि — गणित, विज्ञान, तर्क, व्याकरण</span><span class="t-te">11 ఋషులు — గణితం, విజ్ఞానం, వ్యాకరణం</span></a>
                    <a href="{prefix}gurus/?mind=emotional"><span class="t-en">7 Mathas — Languages, Biology, Calm &amp; Vedanta</span><span class="t-ta">7 மாதர் — மொழிகள், உயிரியல், மன அமைதி</span><span class="t-hi">7 मातर — भाषा, जीवविज्ञान, मनोशांति, वेदांत</span><span class="t-te">7 మాతలు — భాషలు, జీవశాస్త్రం, వేదాంతం</span></a>
                    <a href="{prefix}gurus/?guru=matha-samundi"><span class="t-en">Exam Calm &amp; Confidence (Annai Samundi)</span><span class="t-ta">தேர்வு அமைதி (அன்னை சாமுண்டி)</span><span class="t-hi">परीक्षा शांति (अन्नै चामुंडी)</span><span class="t-te">పరీక్షా ప్రశాంతత (అన్నై చాముండి)</span></a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>🏫 <span class="t-en">Indian Boards · Classes 1–12</span><span class="t-ta">இந்தியப் பள்ளி வாரியங்கள் · 1–12</span><span class="t-hi">भारतीय विद्यालय बोर्ड · कक्षा 1–12</span><span class="t-te">భారతీయ బోర్డులు · 1–12 తరగతులు</span></h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{prefix}boards/"><span class="t-en">Chapter-by-Chapter Board Gurus</span><span class="t-ta">இயல் வாரியான பள்ளி குருக்கள்</span><span class="t-hi">अध्याय-वार बोर्ड विषय गुरु</span><span class="t-te">అధ్యాయాల వారీ బోర్డ్ గురువులు</span></a>
                  <div class="vwa-mega-branch">
                    <a href="{prefix}boards/?board=cbse&amp;class=10"><span class="t-en">CBSE / NCERT (Classes 1–12)</span><span class="t-ta">CBSE / NCERT (வகுப்பு 1–12)</span><span class="t-hi">CBSE / NCERT (कक्षा 1–12)</span><span class="t-te">CBSE / NCERT (1–12 తరగతులు)</span></a>
                    <a href="{prefix}boards/?board=tn_samacheer&amp;class=10"><span class="t-en">Tamil Nadu Samacheer Kalvi</span><span class="t-ta">தமிழ்நாடு சமச்சீர் கல்வி</span><span class="t-hi">तमिलनाडु समचीर कल्वी</span><span class="t-te">తమిళనాడు సమచీర్ కల్వి</span></a>
                    <a href="{prefix}boards/?board=icse&amp;class=10"><span class="t-en">ICSE / ISC, NIOS &amp; State Boards</span><span class="t-ta">ICSE / ISC, NIOS &amp; மாநில வாரியங்கள்</span><span class="t-hi">ICSE / ISC, NIOS एवं राज्य बोर्ड</span><span class="t-te">ICSE / ISC, NIOS &amp; రాష్ట్ర బోర్డులు</span></a>
                  </div>
                </div>
              </div>
              <div class="vwa-mega-col">
                <h5>📜 <span class="t-en">Sacred Epics &amp; Archives</span><span class="t-ta">புனித இதிகாசங்கள் &amp; தொகுப்புகள்</span><span class="t-hi">पावन ग्रंथ एवं अभिलेखागार</span><span class="t-te">పవిత్ర గ్రంథాలు &amp; ఆర్కైవ్స్</span></h5>
                <div class="vwa-mega-group">
                  <a class="vwa-mega-parent" href="{prefix}sacred-lives/"><span class="t-en">108 Sacred Lives &amp; Biographies (Rishis, Siddhars, Mathas, Manus)</span><span class="t-ta">108 மகான்கள், ரிஷிகள், சித்தர்கள், மடங்கள் &amp; மனுக்கள்</span><span class="t-hi">108 महापुरुष, ऋषि, सिद्धर, मठ व मनु आत्मकथाएँ</span><span class="t-te">108 మహనీయులు, ఋషులు, సిద్ధులు, మఠాలు &amp; మనువులు</span></a>
                  <div class="vwa-mega-branch">
                    <a href="{prefix}puranas/"><span class="t-en">18 Mahapuranas &amp; Itihasas (24 Epics)</span><span class="t-ta">18 மகாபுராணங்கள் &amp; இதிகாசங்கள் (24 நூல்கள்)</span><span class="t-hi">18 महापुराण एवं इतिहास (24 ग्रंथ)</span><span class="t-te">18 మహాపురాణాలు &amp; ఇతిహాసాలు (24 గ్రంథాలు)</span></a>
                    <a href="{prefix}books/vedic-wisdom-series-1/"><span class="t-en">Vedic Wisdom Series 1–12 (New Books)</span><span class="t-ta">வேத ஞானத் தொடர் 1–12 (புதிய நூல்கள்)</span><span class="t-hi">वैदिक ज्ञान शृंखला 1–12 (नई पुस्तकें)</span><span class="t-te">వేద జ్ఞాన శ్రేణి 1–12 (కొత్త పుస్తకాలు)</span></a>
                    <a href="{prefix}books/dhammapada-way-of-buddha/"><span class="t-en">The Dhammapada — Way of Buddha</span><span class="t-ta">தம்மபதம் — புத்தரின் அறவழி</span><span class="t-hi">धम्मपद — बुद्ध का मार्ग</span><span class="t-te">ధమ్మపదం — బుద్ధుని మార్గం</span></a>
                    <a href="{prefix}comparative/"><span class="t-en">Comparative Metaphysics &amp; Star-Lineage</span><span class="t-ta">ஒப்பீட்டு நுண்பொருளியல் &amp; விண்மீன் ஆய்வு</span><span class="t-hi">तुलनात्मक पराभौतिकी एवं नक्षत्र-चेतना</span><span class="t-te">తులనాత్మక పరాభౌతిక &amp; నక్షత్ర చైతన్యం</span></a>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
        {NAV_END}"""


def build_lib_links(prefix: str) -> str:
    return f"""{LIB_START}
                    <a href="{prefix}sacred-lives/"><span class="t-en">108 Sacred Lives Encyclopedia (Books 99–206)</span><span class="t-ta">108 மகான்கள் தன்வரலாறு &amp; நூல்சாரம் (99–206)</span><span class="t-hi">108 महापुरुष आत्मकथा विश्वकोश (99–206)</span><span class="t-te">108 మహనీయుల ఆత్మకథా విశ్వకోశం (99–206)</span></a>
                    <a href="{prefix}puranas/"><span class="t-en">18 Mahapuranas &amp; Itihasas (965+ Stories)</span><span class="t-ta">18 மகாபுராணங்கள் &amp; இதிகாசங்கள் (965+ கதைகள்)</span><span class="t-hi">18 महापुराण एवं इतिहास (965+ कथाएँ)</span><span class="t-te">18 మహాపురాణాలు &amp; ఇతిహాసాలు (965+ కథలు)</span></a>
                    <a href="{prefix}books/vedic-wisdom-series-1/"><span class="t-en">Vedic Wisdom Series 1–12</span><span class="t-ta">வேத ஞானத் தொடர் 1–12</span><span class="t-hi">वैदिक ज्ञान शृंखला 1–12</span><span class="t-te">వేద జ్ఞాన శ్రేణి 1–12</span></a>
                    <a href="{prefix}comparative/"><span class="t-en">Comparative &amp; Star-Lineage Archive</span><span class="t-ta">ஒப்பீட்டு &amp; விண்மீன் ஆய்வுப் பிரிவு</span><span class="t-hi">तुलनात्मक एवं नक्षत्र अभिलेखागार</span><span class="t-te">తులనాత్మక &amp; నక్షత్ర ఆర్కైవ్</span></a>
                    {LIB_END}"""


def build_mobile_links(prefix: str) -> str:
    return f"""      {MOB_START}
      <a href="{prefix}thirukkural-classes/"><span class="t-en">Thirukkural Online Classes (Live + Audio/Video)</span><span class="t-ta">திருக்குறள் இணைய வகுப்புகள் (நேரலை + ஒலி/காணொளி)</span><span class="t-hi">तिरुक्कुरल ऑनलाइन कक्षाएं (लाइव + ऑडियो/वीडियो)</span><span class="t-te">తిరుక్కురళ్ ఆన్‌లైన్ తరగతులు (లైవ్ + ఆడియో/వీడియో)</span></a>
      <a href="{prefix}gurus/"><span class="t-en">AI Gurus — 18 Live Subject Teachers (Free)</span><span class="t-ta">AI குருக்கள் — 18 நேரலை பாட ஆசிரியர்கள்</span><span class="t-hi">AI गुरु — 18 लाइव विषय गुरु (निःशुल्क)</span><span class="t-te">AI గురువులు — 18 లైవ్ సబ్జెక్ట్ గురువులు</span></a>
      <a href="{prefix}sacred-lives/"><span class="t-en">108 Sacred Lives — Autobiographies &amp; Essence</span><span class="t-ta">108 மகான்கள் தன்வரலாறு &amp; முழு நூல்சாரம்</span><span class="t-hi">108 महापुरुष आत्मकथा एवं सम्पूर्ण सार</span><span class="t-te">108 మహనీయుల ఆత్మకథలు &amp; సంపూర్ణ సారం</span></a>
      <a href="{prefix}puranas/"><span class="t-en">18 Mahapuranas &amp; Itihasas — 965+ Full Stories</span><span class="t-ta">18 மகாபுராணங்கள் &amp; இதிகாசங்கள் — 965+ கதைகள்</span><span class="t-hi">18 महापुराण एवं इतिहास — 965+ पूर्ण कथाएँ</span><span class="t-te">18 మహాపురాణాలు &amp; ఇతిహాసాలు — 965+ కథలు</span></a>
      <a href="{prefix}comparative/"><span class="t-en">Comparative Metaphysics &amp; Star-Lineage</span><span class="t-ta">ஒப்பீட்டு நுண்பொருளியல் &amp; விண்மீன் ஆய்வு</span><span class="t-hi">तुलनात्मक पराभौतिकी एवं नक्षत्र-चेतना</span><span class="t-te">తులనాత్మక పరాభౌతిక &amp; నక్షత్ర చైతన్యం</span></a>
      {MOB_END}"""


def build_footer_links(prefix: str) -> str:
    return f"""            {FTR_START}
            <li><a href="{prefix}thirukkural-classes/"><span class="t-en">Thirukkural Online Classes (Live &amp; Audio/Video)</span><span class="t-ta">திருக்குறள் இணைய வகுப்புகள் (நேரலை &amp; ஒலி/காணொளி)</span><span class="t-hi">तिरुक्कुरल ऑनलाइन कक्षाएं (लाइव व ऑडियो/वीडियो)</span><span class="t-te">తిరుక్కురళ్ ఆన్‌లైన్ తరగతులు (లైవ్ &amp; ఆడియో/వీడియో)</span></a></li>
            <li><a href="{prefix}gurus/"><span class="t-en">18 Live AI Gurus (11 Rishis &amp; 7 Mathas)</span><span class="t-ta">18 நேரலை AI குருக்கள் (11 ரிஷிகள் &amp; 7 மாதர்)</span><span class="t-hi">18 लाइव AI गुरु (11 ऋषि एवं 7 मातर)</span><span class="t-te">18 లైవ్ AI గురువులు (11 ఋషులు &amp; 7 మాతలు)</span></a></li>
            <li><a href="{prefix}sacred-lives/"><span class="t-en">108 Sacred Lives — Autobiographies &amp; Essence</span><span class="t-ta">108 மகான்கள் தன்வரலாறு &amp; முழு நூல்சாரம்</span><span class="t-hi">108 महापुरुष आत्मकथा एवं सम्पूर्ण सार</span><span class="t-te">108 మహనీయుల ఆత్మకథలు &amp; సంపూర్ణ సారం</span></a></li>
            <li><a href="{prefix}puranas/"><span class="t-en">18 Mahapuranas &amp; Itihasas (965+ Stories)</span><span class="t-ta">18 மகாபுராணங்கள் &amp; இதிகாசங்கள் (965+ கதைகள்)</span><span class="t-hi">18 महापुराण एवं इतिहास (965+ कथाएँ)</span><span class="t-te">18 మహాపురాణాలు &amp; ఇతిహాసాలు (965+ కథలు)</span></a></li>
            <li><a href="{prefix}comparative/"><span class="t-en">Comparative Metaphysics &amp; Star-Lineage</span><span class="t-ta">ஒப்பீட்டு நுண்பொருளியல் &amp; விண்மீன் ஆய்வு</span><span class="t-hi">तुलनात्मक पराभौतिकी एवं नक्षत्र-चेतना</span><span class="t-te">తులనాత్మక పరాభౌతిక &amp; నక్షత్ర చైతన్యం</span></a></li>
            {FTR_END}"""


def patch_html(path: Path) -> bool:
    txt = path.read_text(encoding="utf-8", errors="ignore")
    if '<nav class="vwa-nav"' not in txt:
        return False

    m = re.search(r'<a class="vwa-brand" href="([^"]+)"', txt)
    if not m:
        return False
    prefix = m.group(1)
    if not prefix.endswith("/"):
        prefix += "/"

    rel = path.relative_to(ROOT).as_posix()
    is_guru_active = rel.startswith(("gurus/", "comparative/"))

    orig = txt

    # 1. Insert or replace AI Gurus mega-menu item right before <!-- 2. LIBRARY HOVER MEGA MENU
    ai_block = build_ai_gurus_mega(prefix, is_guru_active)
    if NAV_START in txt and NAV_END in txt:
        txt = re.sub(rf"[ \t]*{re.escape(NAV_START)}.*?{re.escape(NAV_END)}", ai_block, txt, flags=re.S)
    elif "<!-- 2. LIBRARY HOVER MEGA MENU" in txt:
        txt = txt.replace(
            "        <!-- 2. LIBRARY HOVER MEGA MENU",
            ai_block + "\n\n        <!-- 2. LIBRARY HOVER MEGA MENU",
            1,
        )

    # 2. Enrich Library mega-menu 4th column (before Browse Research Volumes)
    lib_block = build_lib_links(prefix)
    if LIB_START in txt and LIB_END in txt:
        txt = re.sub(rf"{re.escape(LIB_START)}.*?{re.escape(LIB_END)}", lib_block, txt, flags=re.S)
    else:
        target = f'<a href="{prefix}books/?filter=Research"><span class="t-en">Browse Research Volumes</span>'
        if target in txt:
            txt = txt.replace(target, lib_block + "\n                    " + target, 1)

    # 3. Mobile drawer
    mob_block = build_mobile_links(prefix)
    if MOB_START in txt and MOB_END in txt:
        txt = re.sub(rf"[ \t]*{re.escape(MOB_START)}.*?{re.escape(MOB_END)}", mob_block, txt, flags=re.S)
    else:
        mob_anchor = '<div id="vwaMobileDrawer" class="vwa-mobile-drawer">'
        if mob_anchor in txt:
            txt = txt.replace(mob_anchor, mob_anchor + "\n" + mob_block, 1)

    # 4. Footer Online School list
    ftr_block = build_footer_links(prefix)
    if FTR_START in txt and FTR_END in txt:
        txt = re.sub(rf"[ \t]*{re.escape(FTR_START)}.*?{re.escape(FTR_END)}", ftr_block, txt, flags=re.S)
    else:
        ftr_anchor = f'<li><a href="{prefix}books/"><span class="t-en">Sacred Textbook Library</span>'
        if ftr_anchor in txt:
            txt = txt.replace(ftr_anchor, ftr_block + "\n            " + ftr_anchor, 1)

    if txt != orig:
        path.write_text(txt, encoding="utf-8")
        return True
    return False


def main() -> int:
    changed = 0
    total = 0
    broken = []
    # Skip sibling untracked books/adi-shankaracharya etc. ONLY? No, all committed HTML pages benefit cleanly!
    # Wait: preserve git cleanliness by skipping untracked WIP dirs if needed, or update all tracked HTML + comparative/index.html.
    for p in sorted(ROOT.rglob("*.html")):
        if ".git" in p.parts:
            continue
        total += 1
        if patch_html(p):
            changed += 1
        # Verify relative links on changed/key pages (strip <script> blocks so JS template strings aren't flagged)
        txt = re.sub(r"<script\b[^>]*>.*?</script>", "", p.read_text(encoding="utf-8", errors="ignore"), flags=re.S | re.I)
        if NAV_START in txt:
            for _, url in re.findall(r'(href|src)="([^"]+)"', txt):
                if url.startswith(("http://", "https://", "#", "mailto:", "tel:", "javascript:", "data:")):
                    continue
                clean = url.split("?")[0].split("#")[0]
                if not clean:
                    continue
                if not (p.parent / clean).resolve().exists():
                    broken.append((str(p.relative_to(ROOT)), url))

    print(f"Scanned {total} HTML files | Updated {changed} files | Broken links across nav-synced pages: {len(broken)}")
    if broken:
        for b in broken[:15]:
            print("  BROKEN:", b)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
