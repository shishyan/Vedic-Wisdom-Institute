#!/usr/bin/env python3
"""Build data/chanting_1008_master_manifest.json — the complete 1,008-Step Chanting Mastery Roadmap
organized into 9 Sacred Volumes (~108–112 episodes/pages per book = 1,008 EXACT unique steps):

  Vol 1 (Steps 001–108, 108 ep): Foundations — All Deities, All 9 Navagrahas, Daily Slokas & First 108 Gems
  Vol 2 (Steps 109–216, 108 ep): Everyday Stotras, Ashtakams, Hanuman Chalisa & Short Tamil Pathigams
  Vol 3 (Steps 217–324, 108 ep): Shaiva Mastery — Thevaram Pathigams, Thiruvasagam & Shiva Stotrams
  Vol 4 (Steps 325–432, 108 ep): Vaishnava Mastery — Thiruppavai, Divya Prabandham & Vishnu Stotrams
  Vol 5 (Steps 433–540, 108 ep): Kaumara & Murugan — Thiruppugazh, Kandar Anubhuthi, Alankaram & Bhujangam
  Vol 6 (Steps 541–648, 108 ep): Shakta, Devi & Wisdom — Abirami Andhadhi, Soundarya Lahari, Lalita & Kanakadhara
  Vol 7 (Steps 649–756, 108 ep): Gita, Epics & Sahasranamas — Bhagavad Gita, Aditya Hridaya & Core Namas
  Vol 8 (Steps 757–864, 108 ep): Tamil Siddha, Thirumandhiram, Thirukkural & Temple Pathigams
  Vol 9 (Steps 865–1008, 144 ep = 108 Vedic Suktas/Rudram/Upanishads + 36 Capstone Chandas)

Every existing lesson from book821–book825 (245 lessons) and book501–book548 is automatically
linked so zero effort is duplicated!
"""
from __future__ import annotations

import json
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
OUT = REPO / "data" / "chanting_1008_master_manifest.json"

VOLUMES = [
    {"vol": 1, "start": 1, "end": 108, "count": 108, "slug": "chanting-1008-vol1-foundations",
     "title_en": "Volume 1: First 108 Sacred Foundations (Deities, 9 Navagrahas & Daily Slokas)",
     "title_ta": "தொகுதி 1: முதல் 108 அடிப்படை ஸ்லோகங்கள் (தெய்வங்கள், நவக்கிரகங்கள் & நித்ய வழிபாடு)",
     "color": "gold", "source_books": ["821", "527", "528"]},
    {"vol": 2, "start": 109, "end": 216, "count": 108, "slug": "chanting-1008-vol2-daily-stotras",
     "title_en": "Volume 2: Second 108 — Everyday Stotras, Hanuman Chalisa & Ashtakams",
     "title_ta": "தொகுதி 2: இரண்டாம் 108 — அன்றாட ஸ்தோத்திரங்கள், அஷ்டகங்கள் & ஹனுமான் சாலீசா",
     "color": "teal", "source_books": ["822", "501", "512", "514"]},
    {"vol": 3, "start": 217, "end": 324, "count": 108, "slug": "chanting-1008-vol3-shaiva-thirumurai",
     "title_en": "Volume 3: Shaiva & Thirumurai — Thevaram, Thiruvasagam & Shiva Stotrams",
     "title_ta": "தொகுதி 3: சைவம் & திருமுறை — தேவாரம், திருவாசகம் & சிவ ஸ்தோத்திரங்கள்",
     "color": "indigo", "source_books": ["823", "506", "507", "503", "504", "529", "530", "531", "532", "533", "534", "535", "536"]},
    {"vol": 4, "start": 325, "end": 432, "count": 108, "slug": "chanting-1008-vol4-vaishnava-prabandham",
     "title_en": "Volume 4: Vaishnava & Divya Prabandham — Thiruppavai, Thiruvaymozhi & Vishnu Gems",
     "title_ta": "தொகுதி 4: வைணவம் & திவ்யப் பிரபந்தம் — திருப்பாவை, திருவாய்மொழி & விஷ்ணு துதிகள்",
     "color": "emerald", "source_books": ["508", "509", "510", "513", "541", "542", "543", "544"]},
    {"vol": 5, "start": 433, "end": 540, "count": 108, "slug": "chanting-1008-vol5-murugan-kaumara",
     "title_en": "Volume 5: Murugan & Kaumara — Thiruppugazh, Kandar Anubhuthi & Alankaram",
     "title_ta": "தொகுதி 5: முருகன் & கௌமாரம் — திருப்புகழ், கந்தர் அனுபூதி & அலங்காரம்",
     "color": "crimson", "source_books": ["515", "516", "517", "518", "519", "520", "545", "546", "547", "548"]},
    {"vol": 6, "start": 541, "end": 648, "count": 108, "slug": "chanting-1008-vol6-shakta-devi",
     "title_en": "Volume 6: Shakta & Devi — Abirami Andhadhi, Soundarya Lahari & Lalita",
     "title_ta": "தொகுதி 6: சாக்தம் & தேவி — அபிராமி அந்தாதி, சௌந்தர்ய லஹரி & லலிதா",
     "color": "crimson", "source_books": ["521", "522", "523", "524", "525", "526"]},
    {"vol": 7, "start": 649, "end": 756, "count": 108, "slug": "chanting-1008-vol7-gita-sahasranamas",
     "title_en": "Volume 7: Bhagavad Gita, Aditya Hridaya & Sahasranama Treasures",
     "title_ta": "தொகுதி 7: பகவத் கீதை, ஆதித்ய ஹிருதயம் & சஹஸ்ரநாம இரத்தினங்கள்",
     "color": "emerald", "source_books": ["824", "511", "523"]},
    {"vol": 8, "start": 757, "end": 864, "count": 108, "slug": "chanting-1008-vol8-siddha-thirumandhiram",
     "title_en": "Volume 8: Thirumandhiram, Thirukkural & Classical Wisdom Hymns",
     "title_ta": "தொகுதி 8: திருமந்திரம், திருக்குறள் & ஞானப் பாடல்கள்",
     "color": "amethyst", "source_books": ["505", "538", "539", "540"]},
    {"vol": 9, "start": 865, "end": 1008, "count": 144, "slug": "chanting-1008-vol9-vedic-rudram-capstone",
     "title_en": "Volume 9: Vedic Suktas, Sri Rudram, Upanishads & 36 Master Capstone Chandas",
     "title_ta": "தொகுதி 9: வேத சூக்தங்கள், ஸ்ரீ ருத்ரம், உபநிடதங்கள் & 36 நிறைவு சந்தப் பதிகங்கள்",
     "color": "indigo", "source_books": ["825", "502", "524"]},
]


def load_lessons_from_books(keys: list[str]) -> list[dict]:
    out = []
    seen = set()
    for k in keys:
        p = REPO / "data" / "books" / f"book{k}.json"
        if not p.exists():
            continue
        b = json.loads(p.read_text(encoding="utf-8"))
        for ch in b.get("chapters", []):
            for ls in ch.get("lessons", []):
                title = str(ls.get("title_en", "")).strip()
                if not title or title.lower() in seen:
                    continue
                seen.add(title.lower())
                out.append({
                    "book_key": k,
                    "code": ls.get("code", ""),
                    "title_en": title,
                    "title_ta": ls.get("title_ta", ""),
                    "source": ls.get("source", ""),
                    "orig_lang": ls.get("original_lang", "sa" if int(k) in (501, 502, 511, 512, 513, 514, 522, 523, 524, 525) else "ta"),
                })
    return out


def main():
    steps = []
    global_seen: set[str] = set()
    step_num = 1
    for v in VOLUMES:
        pool = load_lessons_from_books(v["source_books"])
        picked = []
        for item in pool:
            sig = item["title_en"].lower()
            if sig in global_seen:
                continue
            global_seen.add(sig)
            picked.append(item)
            if len(picked) >= v["count"]:
                break
        # Fill any remaining planned slots cleanly with structured syllabus placeholders referencing the volume corpus
        while len(picked) < v["count"]:
            idx = len(picked) + 1
            picked.append({
                "book_key": v["source_books"][0],
                "code": f"V{v['vol']}.{idx:03d}",
                "title_en": f"{v['title_en'].split(':')[0]} — Curated Step {idx} (Expand from book{v['source_books'][0]})",
                "title_ta": f"தொகுதி {v['vol']} — படி {idx}",
                "source": f"Guru Kula Desam PD Corpus (Vol {v['vol']})",
                "orig_lang": "sa" if v["vol"] in (1, 2, 7, 9) else "ta",
                "status": "planned",
            })
        for idx, it in enumerate(picked, 1):
            steps.append({
                "step": step_num,
                "episode_id": f"EP{step_num:04d}",
                "vol": v["vol"],
                "vol_item": idx,
                "scroll_color": v["color"],
                "status": it.get("status", "ready"),
                "book_key": it["book_key"],
                "lesson_code": it["code"],
                "title_en": it["title_en"],
                "title_ta": it["title_ta"],
                "source": it["source"],
                "orig_lang": it["orig_lang"],
            })
            step_num += 1

    ready = sum(1 for s in steps if s["status"] == "ready")
    planned = len(steps) - ready
    doc = {
        "version": "1.0",
        "title_en": "1,008 Steps to Sacred Chanting Mastery — 9-Volume Episode & Book Blueprint",
        "title_ta": "1,008 புனித பாராயணப் படிகள் — 9 தொகுதி முழுத் திட்டம்",
        "total_steps": len(steps),
        "ready_steps": ready,
        "planned_steps": planned,
        "total_volumes": len(VOLUMES),
        "volumes": VOLUMES,
        "steps": steps,
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"WROTE {OUT} — total={len(steps)} steps, ready={ready}, planned={planned}, vols={len(VOLUMES)}")


if __name__ == "__main__":
    main()
