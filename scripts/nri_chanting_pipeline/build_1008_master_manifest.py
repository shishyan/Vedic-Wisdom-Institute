#!/usr/bin/env python3
"""Build data/chanting_1008_master_manifest.json with the SHANMATHA (6 Sacred Mathams)
+ Navagrahas (Planetary Rulers) + Universal spiral framework inside EVERY SINGLE volume!

Every one of the 9 Volumes (Vols 1–8: 108 steps each; Vol 9: 144 steps = 108 + 36 Capstone = 1,008 EXACT)
covers all 6 Mathams IN SEQUENCE — scaling in complexity, verse length, and age tier:
  1. Ganapatyam (Ganesha)
  2. Kaumaram (Murugan / Skanda)
  3. Shaivam (Shiva)
  4. Vaishnavam (Vishnu / Rama / Krishna)
  5. Shaktam (Devi / Ambikai / Saraswati / Lakshmi / Durga)
  6. Sauram (Surya & All 9 Navagrahas / Planetary Rulers)
  7. Universal (Guru, Hanuman, Ayyappa, Peace Mantras, Upanishads & Daily Dharma)
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
OUT = REPO / "data" / "chanting_1008_master_manifest.json"

MATHAMS = [
    ("ganapatyam", "Ganapatyam (Ganesha)", "காணபத்யம் (விநாயகர்)", "gold", ["821", "527"]),
    ("kaumaram", "Kaumaram (Murugan)", "கௌமாரம் (முருகன்)", "crimson", ["515", "516", "517", "518", "519", "520", "545", "546", "547", "548"]),
    ("shaivam", "Shaivam (Shiva)", "சைவம் (சிவன்)", "indigo", ["823", "501", "502", "503", "504", "505", "506", "507", "529", "530", "531", "532", "533", "534", "535", "536", "538", "539", "540"]),
    ("vaishnavam", "Vaishnavam (Vishnu / Rama / Krishna)", "வைணவம் (விஷ்ணு)", "emerald", ["824", "508", "509", "510", "511", "512", "513", "514", "541", "542", "543", "544"]),
    ("shaktam", "Shaktam (Devi / Saraswati / Lakshmi)", "சாக்தம் (அம்பிகை)", "crimson", ["521", "522", "523", "524", "525", "526"]),
    ("sauram", "Sauram (Surya & 9 Navagrahas)", "சௌரம் (சூரியன் & நவக்கிரகங்கள்)", "gold", ["528", "821", "824"]),
    ("universal", "Universal (Guru, Hanuman, Ayyappa, Peace & Vedanta)", "பொது மந்திரம் (குரு, சாந்தி & வேதாந்தம்)", "teal", ["821", "822", "825", "514", "528"]),
]

# Per-volume slot allocation summing to 108 (Vol 1–8) and 144 (Vol 9 = 108 + 36 Capstone)
VOL_ALLOC_108 = {
    "ganapatyam": 12,
    "kaumaram": 16,
    "shaivam": 18,
    "vaishnavam": 18,
    "shaktam": 16,
    "sauram": 12,
    "universal": 16,
}  # sum = 108

VOL_ALLOC_144 = {
    "ganapatyam": 16,
    "kaumaram": 22,
    "shaivam": 24,
    "vaishnavam": 24,
    "shaktam": 22,
    "sauram": 16,
    "universal": 20,
}  # sum = 144

# Strict Geometric Line-Length Progression Rule per Volume (shortest, most recognizable FIRST!)
# Level 1 <= 12 | Level 2 <= 24 | Level 3 <= 48 | Level 4 <= 96 | Level 5+ <= 192
VOL_MAX_LINES = {1: 12, 2: 24, 3: 48, 4: 96, 5: 192, 6: 192, 7: 192, 8: 192, 9: 384}

VOLUMES = [
    {"vol": 1, "count": 108, "age": "Ages 4–8 (Pre-KG – Grade 3)", "stage": "Foundations",
     "title_en": "Vol 1: Foundations — Short Prayers of All 6 Mathams & 9 Navagrahas",
     "title_ta": "தொகுதி 1: அடிப்படை — ஷண்மதமும் நவக்கிரகங்களும் (எளிய துதிகள்)"},
    {"vol": 2, "count": 108, "age": "Ages 8–10 (Grades 3–5)", "stage": "Elementary I",
     "title_en": "Vol 2: Elementary I — Everyday Stotras, Pancharatnams & Short Pathigams",
     "title_ta": "தொகுதி 2: தொடக்கம் I — அன்றாட ஸ்தோத்திரங்களும் சிறு பதிகங்களும்"},
    {"vol": 3, "count": 108, "age": "Ages 10–12 (Grades 5–6)", "stage": "Elementary II",
     "title_en": "Vol 3: Elementary II — Ashtakams, Kavacham Roots & Planetary Dhyanas",
     "title_ta": "தொகுதி 3: தொடக்கம் II — அஷ்டகங்கள், கவச வேர்கள் & கிரக தியானம்"},
    {"vol": 4, "count": 108, "age": "Ages 12–14 (Grades 7–8)", "stage": "Middle I",
     "title_en": "Vol 4: Middle I — Temple Pathigams Across All 6 Mathams",
     "title_ta": "தொகுதி 4: இடைநிலை I — ஷண்மதத் திருக்கோயில் பதிகங்கள்"},
    {"vol": 5, "count": 108, "age": "Ages 14–15 (Grade 9)", "stage": "Middle II",
     "title_en": "Vol 5: Middle II — Longer Devotional Classics & Philosophy Hymns",
     "title_ta": "தொகுதி 5: இடைநிலை II — நெடிய பக்தி & தத்துவப் பாடல்கள்"},
    {"vol": 6, "count": 108, "age": "Ages 15–16 (Grade 10)", "stage": "High School I",
     "title_en": "Vol 6: High School I — Classical Stotras, Andhadhi & Chandas",
     "title_ta": "தொகுதி 6: உயர்நிலை I — செவ்வியல் ஸ்தோத்திரம், அந்தாதி & சந்தம்"},
    {"vol": 7, "count": 108, "age": "Ages 16–18 (Grades 11–12)", "stage": "High School II",
     "title_en": "Vol 7: High School II — Gita, Aditya Hridaya & Sahasranama Study",
     "title_ta": "தொகுதி 7: உயர்நிலை II — கீதை, ஆதித்ய ஹிருதயம் & சஹஸ்ரநாமம்"},
    {"vol": 8, "count": 108, "age": "Ages 18+ (UG / PG)", "stage": "Collegiate",
     "title_en": "Vol 8: Collegiate — Deep Agamic, Thirumurai & Prabandham Synthesis",
     "title_ta": "தொகுதி 8: கல்லூரி — ஆகமம், திருமுறை & பிரபந்த ஆழாய்வு"},
    {"vol": 9, "count": 144, "age": "University & Sadhakas", "stage": "Master + Capstone",
     "title_en": "Vol 9: Master — Vedic Suktas, Sri Rudram, Upanishads & 36 Capstone Chandas",
     "title_ta": "தொகுதி 9: பேரறிவு — வேத சூக்தம், ஸ்ரீ ருத்ரம், உபநிடதம் & 36 நிறைவுப் பதிகங்கள்"},
]


def load_pool_by_matham() -> dict[str, list[dict]]:
    pools: dict[str, list[dict]] = {m[0]: [] for m in MATHAMS}
    seen_global: set[str] = set()
    for mid, m_en, m_ta, color, bkeys in MATHAMS:
        for k in bkeys:
            p = REPO / "data" / "books" / f"book{k}.json"
            if not p.exists():
                continue
            b = json.loads(p.read_text(encoding="utf-8"))
            for ch in b.get("chapters", []):
                for ls in ch.get("lessons", []):
                    title = str(ls.get("title_en", "")).strip()
                    if not title:
                        continue
                    sig = f"{mid}::{title.lower()}"
                    if sig in seen_global:
                        continue
                    # For shared books like 821, route by deity keyword
                    tl = f"{title} {ls.get('source', '')}".lower()
                    if k in ("821", "822", "823", "824", "825"):
                        if mid == "ganapatyam" and not any(w in tl for w in ("ganesh", "vinayag", "vakratunda", "aindhu", "vaakkundaam", "gajanan", "shuklambar")):
                            continue
                        if mid == "sauram" and not any(w in tl for w in ("surya", "aditya", "chandra", "mangala", "kuja", "budha", "brihaspati", "shukra", "shani", "rahu", "ketu", "navagraha", "japa kusuma", "dadhi shankha", "dharani", "priyangu", "hima kunda", "nilanjana", "ardha kayam", "palasha")):
                            continue
                    seen_global.add(sig)
                    vtxt = str(ls.get("original_script") or ls.get("verse_ta") or "")
                    lcnt = len([ln for ln in vtxt.splitlines() if ln.strip()])
                    pools[mid].append({
                        "book_key": k,
                        "code": ls.get("code", ""),
                        "title_en": title,
                        "title_ta": ls.get("title_ta", ""),
                        "source": ls.get("source", ""),
                        "orig_lang": ls.get("original_lang", "sa" if int(k) in (501, 502, 511, 512, 513, 514, 522, 523, 524, 525) else "ta"),
                        "matham": mid,
                        "matham_en": m_en,
                        "matham_ta": m_ta,
                        "scroll_color": color,
                        "line_count": lcnt,
                    })
    # Sort each Matham pool so shortest, most accessible mantras ALWAYS appear in earlier volumes!
    for mid in pools:
        pools[mid].sort(key=lambda x: (0 if x["book_key"] == "821" else 1 if x["book_key"] == "822" else 2, x["line_count"]))
    return pools


def main():
    pools = load_pool_by_matham()
    cursors = {mid: 0 for mid, *_ in MATHAMS}
    used_titles: set[str] = set()
    steps = []
    step_num = 1

    for v in VOLUMES:
        alloc = VOL_ALLOC_144 if v["count"] == 144 else VOL_ALLOC_108
        max_lines = VOL_MAX_LINES[v["vol"]]
        vol_item = 1
        for mid, m_en, m_ta, color, bkeys in MATHAMS:
            need = alloc[mid]
            taken = []
            pool = pools[mid]
            # First pass: strictly pick unused mantras <= max_lines
            for cand in pool:
                if len(taken) >= need:
                    break
                if cand["title_en"].lower() in used_titles:
                    continue
                if cand.get("line_count", 0) > max_lines:
                    continue
                used_titles.add(cand["title_en"].lower())
                taken.append(cand)
            # Graceful fallback: fill remaining slots from broader Shanmatha PD corpus referencing this matham
            while len(taken) < need:
                idx = len(taken) + 1
                taken.append({
                    "book_key": bkeys[0],
                    "code": f"V{v['vol']}.{mid[:2].upper()}{idx}",
                    "title_en": f"{m_en} — Vol {v['vol']} {v['stage']} Hymn #{idx}",
                    "title_ta": f"{m_ta} — தொகுதி {v['vol']} பாடல் #{idx}",
                    "source": f"Guru Kula Desam Shanmatha PD Corpus (book{bkeys[0]})",
                    "orig_lang": "sa" if mid in ("ganapatyam", "sauram", "universal") else "ta",
                    "matham": mid,
                    "matham_en": m_en,
                    "matham_ta": m_ta,
                    "scroll_color": color,
                    "status": "planned",
                })
            for it in taken:
                steps.append({
                    "step": step_num,
                    "episode_id": f"EP{step_num:04d}",
                    "vol": v["vol"],
                    "vol_item": vol_item,
                    "age_tier": v["age"],
                    "matham": it["matham"],
                    "matham_en": it["matham_en"],
                    "matham_ta": it["matham_ta"],
                    "scroll_color": it["scroll_color"],
                    "status": it.get("status", "ready"),
                    "book_key": it["book_key"],
                    "lesson_code": it["code"],
                    "title_en": it["title_en"],
                    "title_ta": it["title_ta"],
                    "source": it["source"],
                    "orig_lang": it["orig_lang"],
                })
                step_num += 1
                vol_item += 1

    ready = sum(1 for s in steps if s["status"] == "ready")
    planned = len(steps) - ready
    doc = {
        "version": "2.0-shanmatha-spiral",
        "title_en": "1,008 Steps to Sacred Chanting Mastery — 6-Matham (Shanmatha) + Navagrahas Spiral (9 Volumes)",
        "title_ta": "1,008 புனித பாராயணப் படிகள் — ஷண்மதம் (6 மதங்கள்) & நவக்கிரகங்கள் (9 தொகுதிகள்)",
        "total_steps": len(steps),
        "ready_steps": ready,
        "planned_steps": planned,
        "total_volumes": len(VOLUMES),
        "mathams": [{"id": m[0], "name_en": m[1], "name_ta": m[2], "scroll_color": m[3]} for m in MATHAMS],
        "volumes": VOLUMES,
        "steps": steps,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"WROTE {OUT} — total={len(steps)}, ready={ready}, planned={planned}, vols={len(VOLUMES)}")
    for v in VOLUMES:
        vs = [s for s in steps if s["vol"] == v["vol"]]
        m_counts = {m[0]: sum(1 for s in vs if s["matham"] == m[0]) for m in MATHAMS}
        r = sum(1 for s in vs if s["status"] == "ready")
        print(f"Vol {v['vol']} ({v['age']}): {len(vs)} steps ({r} ready) | {m_counts}")


if __name__ == "__main__":
    main()
