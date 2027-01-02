#!/usr/bin/env python3
"""Publish the 5-Level NRI Slokas, Mantras & Pathigams Series (book821–book825)
and the complete 9-Volume 1,008-Step Chanting Mastery PDF Library across:
  1. /courses/index.html  (Courses section)
  2. /books/index.html    (General Books / Grand Library section + hero CTA button)
  3. /chanting/index.html (Complete 36-PDF 9-Volume download shelf appended cleanly)
Idempotent: safely re-runnable via comment markers.
"""
from __future__ import annotations

import re
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")

DRIVE_VOLS = [
    (1, "Ages 4–8 · Foundations", "108", "111p", "1zCmzRmiTwhM1JQCvWLrmB4qwbYuqMftp", "1w2e4ps06jcxR_EQDu32E4DdRZZbZuIhf", "1TEyUvI0y3HQpcufhM3i55Ef6jEL_K4ph", "1Ht0BP3RgtD3z8wqS0uop21HOY-TIcrF7"),
    (2, "Ages 8–10 · Elementary I", "108", "111p", "1j8tnAcXhwXP1JwqeJHGlf6OlJ-HttWFi", "14WpvzINWCtznhnQcR-pVK7R2Q_-itjSj", "1eV9Jw7c_MAitfjfii0IoSAKMyBV-w_Ec", "1I37a04JC2ak0HjmwOqjjzLEOdWf3bJQA"),
    (3, "Ages 10–12 · Elementary II", "108", "112p", "1Sdq8FGSkEVtvlAKqkkanoywlPisu1anw", "1M-V1j5ov90gjZ406dai0KGk6lnkcPQ4X", "1AE2Vn_hxV0NT5CGwIJGPPyMBljt0BpgC", "1T_Px4ixKmu7-y5vSkpqipqGcNJ3zL9c6"),
    (4, "Ages 12–14 · Middle I", "108", "117p", "1cjQqQoZ6mi0qtEXSJvL9Ia4ve3liN2Jy", "18e6gBU6d-cIh-1HyG0lmA08WNNqCfkQw", "1YLn6qt6dFu7HtyZ63qzeW0TUucIRDqhj", "1QW8mVVXFJ7SUT5SzYfwkaPWWtQu6f3Rl"),
    (5, "Ages 14–15 · Middle II", "108", "158p", "1Iv0KsYOWit7i5TAl-KNXG4OBjAmJI1ml", "1hP-xOW-cshH7TIL7fnl1Y-hYTnBV2dp2", "1Ob2_CXhbJvtnJDjKaol8cHGE_66blyo6", "1q5OKgt2NGwOoQ9z_wlZWCdIvtX7EzD7y"),
    (6, "Ages 15–16 · High School I", "108", "130p", "17HIxAz16szJmuzkIYCEiqVog0VsZEDff", "16ZZKEla5OKug9HK2iIBAkIm7Z6prgJxH", "1wwcdaeTbX8q81iPatgeDcuINYFvp1Xha", "11zVowG3lcNuz8qqx6888YKgHsmTgwaFP"),
    (7, "Ages 16–18 · High School II", "108", "126p", "1OYmEJVAkZGNls3drY9Ki2q15PnUglzAv", "1wjb04WwkD6-HPvd0OJuutob5QjE31X62", "1-3Pa8AcYrEvUq8PpbbqMZEhaOzYXi551", "1IXFeYcBFLX7eQCpbXUI3_IruvidEtFzh"),
    (8, "Ages 18+ · Collegiate", "108", "126p", "1rF3O1eFkCfBxYfLHIp1UPvTrtit2dE4S", "1IrQ17tjLoQg0jNB3lsKd9m2KoWtQtdeh", "11IK4a7nJkokvR7zlJr758W78iL3XzEpW", "1J05zs5UIFi-NzhDLIeGjRYbs9cZSEfrP"),
    (9, "University & Capstone", "144", "174p", "1rBHeSsE7oS5By7HxZqukCMng5nx99WqD", "1fcf3uT9_V9t_5UcEEEA4YfPWhC2ouGbd", "1g-gO9hSQINZGeJD7V4UKAONX04P1JskR", "1b1BD4sZveMQmEC2GXXh14P7SfZe4oQkL"),
]

CORE_5 = [
    ("821", "Level 1", "Foundations", "All Deities, 9 Navagrahas & Everyday Slokas (≤ 12 lines)"),
    ("822", "Level 2", "Elementary", "Stotras, Hanuman Chalisa & Short Pathigams (≤ 24 lines)"),
    ("823", "Level 3", "Intermediate", "Temple Pathigams, Ashtakams & Devotional Gems (≤ 48 lines)"),
    ("824", "Level 4", "Advanced", "Bhagavad Gita, Aditya Hridaya & Sahasranamas (≤ 96 lines)"),
    ("825", "Level 5", "Master", "Vedic Suktas, Sri Rudram & Upanishad Chandas (≤ 192 lines)"),
]


def build_shelf_html(rel_prefix: str = "../") -> str:
    core_cards = "".join(
        f"""<a href="{rel_prefix}reader/?book={bk}&amp;ch=1&amp;view=book" style="display:flex;gap:12px;align-items:center;padding:12px;border-radius:14px;background:rgba(255,255,255,0.06);border:1px solid rgba(245,200,91,0.34);text-decoration:none;color:#f8fafc;">
          <img src="{rel_prefix}assets/covers/en/book_{bk}_en.jpg" alt="Book {bk}" style="width:48px;height:72px;object-fit:cover;border-radius:6px;border:1px solid #f5c85b;flex-shrink:0;" />
          <div style="min-width:0;">
            <div style="font-size:11px;font-weight:800;color:#fde68a;text-transform:uppercase;letter-spacing:0.6px;">{lv} · Book {bk}</div>
            <div style="font-size:15px;font-weight:800;color:#ffffff;margin:2px 0;">{name}</div>
            <div style="font-size:12px;color:#cbd5e1;line-height:1.35;">{desc}</div>
          </div>
        </a>"""
        for bk, lv, name, desc in CORE_5
    )

    vol_rows = "".join(
        f"""<tr>
          <td style="padding:8px 10px;font-weight:800;color:#fde68a;">Vol {v}</td>
          <td style="padding:8px 10px;color:#e2e8f0;">{age} ({cnt} items · {pg})</td>
          <td style="padding:8px 6px;"><a href="https://drive.google.com/open?id={ta}" target="_blank" rel="noopener" style="color:#93c5fd;font-weight:700;text-decoration:none;">TA</a></td>
          <td style="padding:8px 6px;"><a href="https://drive.google.com/open?id={en}" target="_blank" rel="noopener" style="color:#93c5fd;font-weight:700;text-decoration:none;">EN</a></td>
          <td style="padding:8px 6px;"><a href="https://drive.google.com/open?id={hi}" target="_blank" rel="noopener" style="color:#93c5fd;font-weight:700;text-decoration:none;">HI</a></td>
          <td style="padding:8px 6px;"><a href="https://drive.google.com/open?id={te}" target="_blank" rel="noopener" style="color:#93c5fd;font-weight:700;text-decoration:none;">TE</a></td>
        </tr>"""
        for v, age, cnt, pg, ta, en, hi, te in DRIVE_VOLS
    )

    return f"""<!-- GKD-CHANTING-1008-START -->
<section class="vwa-section-sm" style="margin:24px 0;">
  <div class="vwa-container">
    <div style="background:linear-gradient(135deg,#181228 0%,#26183d 100%);border:1.5px solid rgba(245,200,91,0.45);border-radius:20px;padding:24px;color:#f8fafc;">
      <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:16px;">
        <div>
          <div style="font-size:11.5px;font-weight:800;letter-spacing:1.1px;text-transform:uppercase;color:#fde68a;">4 Languages (TA · EN · HI · TE) · 6 Mathams (Shanmatha) + 9 Navagrahas</div>
          <h2 style="margin:6px 0 4px;font-size:clamp(20px,2.4vw,27px);color:#ffffff;">Slokas, Mantras &amp; Pathigams — 5 Courses &amp; 9-Volume 1,008-Step Library</h2>
          <p style="margin:0;font-size:13.5px;color:#cbd5e1;max-width:780px;line-height:1.5;">Progressive NRI chanting curriculum scaling from parent-recognizable everyday slokas (≤ 12 lines) to Vedic Suktas &amp; Sri Rudram — every volume available in the 3D gold-scroll Book Reader and as printable 2-page-fold Scroll PDFs.</p>
        </div>
        <a href="{rel_prefix}chanting/" style="display:inline-block;padding:10px 18px;border-radius:10px;background:linear-gradient(135deg,#d97706,#e11d48);color:#fff;font-weight:800;font-size:13px;text-decoration:none;white-space:nowrap;">Open Interactive Portal →</a>
      </div>

      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(230px,1fr));gap:12px;margin-bottom:18px;">
        {core_cards}
      </div>

      <details style="background:rgba(15,23,42,0.55);border:1px solid rgba(245,200,91,0.28);border-radius:12px;padding:12px 16px;">
        <summary style="cursor:pointer;font-weight:800;font-size:13.5px;color:#fde68a;">📚 9-Volume 1,008-Step Printable Scroll PDFs (36 Files · TA / EN / HI / TE)</summary>
        <div style="overflow-x:auto;margin-top:10px;">
          <table style="width:100%;border-collapse:collapse;font-size:13px;text-align:left;">
            <thead>
              <tr style="border-bottom:1px solid rgba(245,200,91,0.3);color:#fde68a;">
                <th style="padding:6px 10px;">Vol</th>
                <th style="padding:6px 10px;">Tier &amp; Size</th>
                <th style="padding:6px 6px;">Tamil</th>
                <th style="padding:6px 6px;">English</th>
                <th style="padding:6px 6px;">Hindi</th>
                <th style="padding:6px 6px;">Telugu</th>
              </tr>
            </thead>
            <tbody>{vol_rows}</tbody>
          </table>
        </div>
      </details>
    </div>
  </div>
</section>
<!-- GKD-CHANTING-1008-END -->"""


def inject_block(path: Path, block: str, before_tag: str):
    txt = path.read_text(encoding="utf-8")
    if "<!-- GKD-CHANTING-1008-START -->" in txt:
        txt = re.sub(r"<!-- GKD-CHANTING-1008-START -->.*?<!-- GKD-CHANTING-1008-END -->", block, txt, flags=re.S)
    else:
        assert before_tag in txt, f"{before_tag} not found in {path}"
        txt = txt.replace(before_tag, block + "\n  " + before_tag, 1)
    path.write_text(txt, encoding="utf-8")
    print(f"[OK] Updated {path}")


def main():
    # 1. Courses page
    inject_block(REPO / "courses" / "index.html", build_shelf_html("../"), "</main>")

    # 2. General Books page + hero button
    books_p = REPO / "books" / "index.html"
    inject_block(books_p, build_shelf_html("../"), "</main>")
    bt = books_p.read_text(encoding="utf-8")
    if '../chanting/' not in bt:
        anchor = '<a class="vwa-btn vwa-btn-crimson" href="../puranas/">'
        btn = '<a class="vwa-btn vwa-btn-outline" href="../chanting/"><span class="t-en">🪔 1,008 Slokas &amp; Mantras →</span><span class="t-ta">🪔 1,008 ஸ்லோகங்கள் →</span><span class="t-hi">🪔 1,008 श्लोक एवं मंत्र →</span><span class="t-te">🪔 1,008 శ్లోకాలు →</span></a>\n                  '
        if anchor in bt:
            bt = bt.replace(anchor, btn + anchor, 1)
            books_p.write_text(bt, encoding="utf-8")
            print("[OK] Added hero button to books/index.html")

    # 3. Interactive /chanting/ portal (append 36-PDF 9-volume shelf inside wrap)
    chant_p = REPO / "chanting" / "index.html"
    inject_block(chant_p, build_shelf_html("../"), "</body>")


if __name__ == "__main__":
    main()
