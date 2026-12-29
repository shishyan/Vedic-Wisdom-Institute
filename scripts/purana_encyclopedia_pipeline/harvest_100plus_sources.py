#!/usr/bin/env python3
"""
Pass 3 — 100+ Verified Public-Domain Source Harvester Across All 24 Purana & Itihasa Epics
==========================================================================================
Expands our multi-source public-domain corpus from 69 volumes -> 120-160+ verified
Archive.org (<= 1929) editions across ALL 24 epics (including Vamana Purana, all 18
Mahabharata Parvas, all 7 Ramayana Kandas, all 12 Bhagavatam Skandhas, and Tamil/Sanskrit
recensions). Deduplicates near-identical scans and ranks English + clean multi-source
editions first. Writes `data/puranas/pd_multivolume_v3.json`.
"""
from __future__ import annotations

import concurrent.futures
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
PREV_PATH = REPO / "data" / "puranas" / "pd_multivolume.json"
OUT_PATH = REPO / "data" / "puranas" / "pd_multivolume_v3.json"

# Comprehensive multi-source search matrix for all 24 epics (strictly <= 1929 PD gate)
EPIC_QUERIES: dict[str, tuple[list[str], list[str], int]] = {
    "vishnu-mahapurana": (
        ['"Vishnu Purana" AND (Wilson OR Dutt OR Sanskrit)', 'vishnupurana'],
        ["vishnu", "visnu"], 8,
    ),
    "narada-mahapurana": (
        ['"Narada Purana" OR "Naradiya Purana" OR "Brihannaradiya"', 'naradiyapurana'],
        ["narad", "naradiya"], 6,
    ),
    "srimad-bhagavata-mahapurana": (
        ['"Srimad Bhagavatam" OR "Bhagavata Purana"', '"Bhagavata" AND (Dutt OR Burnouf OR Subba OR Tamil)'],
        ["bhagavat", "பாகவத"], 10,
    ),
    "garuda-mahapurana": (
        ['"Garuda Purana" AND (Dutt OR Wood OR Subrahmanyam OR Sanskrit)', 'garudapurana'],
        ["garuda"], 6,
    ),
    "padma-mahapurana": (
        ['"Padma Purana"', 'padmapurana'],
        ["padma"], 8,
    ),
    "varaha-mahapurana": (
        ['"Varaha Purana"', 'varahapurana'],
        ["varah"], 6,
    ),
    "brahma-mahapurana": (
        ['"Brahma Purana" OR "Brahmapurana"', '"Adi Purana" AND Brahma'],
        ["brahma"], 6,
    ),
    "brahmanda-mahapurana": (
        ['"Brahmanda Purana" OR "Lalitopakhyana" OR "Adhyatma Ramayana"'],
        ["brahmanda", "lalit", "adhyatma", "pli.kerala"], 6,
    ),
    "brahmavaivarta-mahapurana": (
        ['"Brahmavaivarta" OR "Brahma Vaivarta"'],
        ["brahmavaivart", "vaivarta"], 6,
    ),
    "markandeya-mahapurana": (
        ['"Markandeya Purana" OR "Devi Mahatmya" OR "Chandi Path"'],
        ["markandey", "devi mahatmya", "dli.bengal.10689"], 7,
    ),
    "bhavishya-mahapurana": (
        ['"Bhavishya Purana" OR "Bhavisya Purana"'],
        ["bhavishya", "bhavisya"], 6,
    ),
    "vamana-mahapurana": (
        ['"Vamana Purana" OR "Vamanapurana" OR "Vamana Puranam"', 'vamana AND purana'],
        ["vaman"], 5,
    ),
    "matsya-mahapurana": (
        ['"Matsya Purana" OR "Matsyapurana"'],
        ["matsya"], 6,
    ),
    "kurma-mahapurana": (
        ['"Kurma Purana" OR "Kurmapurana" OR "Ishvara Gita"'],
        ["kurma", "ishvara gita", "in.ernet.dli.2015.292688", "in.ernet.dli.2015.273883"], 6,
    ),
    "linga-mahapurana": (
        ['"Linga Purana" OR "Lingapurana"'],
        ["linga", "liṅga", "लिङ्ग"], 6,
    ),
    "shiva-mahapurana": (
        ['"Shiva Purana" OR "Siva Purana" OR "Sivapuranam" OR "Shiva Rahasya"'],
        ["shiva", "siva", "civa", "சிவ"], 7,
    ),
    "skanda-mahapurana": (
        ['"Skanda Purana" OR "Skandapurana"', '"Kanda Puranam" OR "Kandapuranam" OR "Kashi Khanda"'],
        ["skanda", "kanda", "கந்த", "kashi", "sahyadri", "sahadri"], 8,
    ),
    "agni-mahapurana": (
        ['"Agni Purana" OR "Agnipurana"'],
        ["agni"], 6,
    ),
    "valmiki-kamba-ramayana": (
        ['"Ramayana of Valmiki" AND (Griffith OR Dutt OR Shastri)', '"Kamba Ramayanam" OR "Kambaramayanam"'],
        ["ramayan", "கம்ப"], 10,
    ),
    "vyasa-mahabharata-18-parvas": (
        ['"Mahabharata of Krishna-Dwaipayana Vyasa"', 'mahabharataofkri OR mahabharatakris', '"Mahabharata" AND Dutt'],
        ["mahabharat", "vyasa"], 18,
    ),
    "harivamsa-purana": (
        ['"Harivamsha" OR "Harivamsa" OR "Harivansa"'],
        ["harivam", "harivan"], 6,
    ),
    "srimad-devi-bhagavata-mahapurana": (
        ['"Devi Bhagavatam" OR "Devi Bhagavata" OR "Srimad Devi Bhagavatam"'],
        ["devi"], 6,
    ),
    "vayu-and-great-upapuranas": (
        ['"Vayu Purana" OR "Vayupurana"', '"Kalika Purana" OR "Kalki Purana" OR "Narasimha Purana" OR "Ganesha Purana" OR "Samba Purana"'],
        ["vayu", "kalika", "kalki", "narasimha", "ganesha", "samba"], 8,
    ),
    "periya-puranam-thiruvilaiyadal": (
        ['"Periya Puranam" OR "Periyapuranam" OR "Sekkizhar"', '"Thiruvilaiyadal" OR "Tiruvilaiyatal" OR "Halasya Mahatmya"'],
        ["periya", "sekkizh", "thiruvilai", "tiruvilai", "halasya", "சேக்கிழார்"], 7,
    ),
}


def search_archive(q: str, rows: int = 30) -> list[dict]:
    qq = f"({q}) AND mediatype:texts AND date:[1750-01-01 TO 1929-12-31]"
    url = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(
        {"q": qq, "fl[]": ["identifier", "title", "date", "language"], "rows": rows, "output": "json", "sort[]": "downloads desc"},
        doseq=True,
    )
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "GKD-100Sources/3.0"}), timeout=30) as r:
            return json.load(r)["response"]["docs"]
    except Exception:
        return []


def fetch_meta(ident: str) -> tuple[str, dict | None]:
    try:
        with urllib.request.urlopen(urllib.request.Request(f"https://archive.org/metadata/{ident}", headers={"User-Agent": "GKD-100Sources/3.0"}), timeout=25) as r:
            m = json.load(r)
    except Exception:
        return ident, None
    md = m.get("metadata", {})
    txts = [f for f in m.get("files", []) if f["name"].endswith("_djvu.txt")]
    if not txts:
        return ident, None
    txts.sort(key=lambda f: int(f.get("size", 0)), reverse=True)
    y = re.search(r"(1[789]\d{2}|19[012]\d)", str(md.get("date") or md.get("year") or ""))
    year = int(y.group(1)) if y else None
    if not year or year > 1929:
        return ident, None
    size = int(txts[0].get("size", 0))
    if size < 90_000:
        return ident, None
    lang = md.get("language", "")
    if isinstance(lang, list):
        lang = ", ".join(str(x) for x in lang)
    return ident, {
        "identifier": ident,
        "year": year,
        "title": str(md.get("title", ""))[:110],
        "language": str(lang)[:40],
        "size_kb": size // 1000,
        "djvu_txt_url": f"https://archive.org/download/{ident}/{txts[0]['name']}",
    }


def main() -> None:
    prev = json.loads(PREV_PATH.read_text(encoding="utf-8")) if PREV_PATH.exists() else {}
    slug_cands: dict[str, set[str]] = {}
    all_ids: set[str] = set()

    for slug, (qs, _, _) in EPIC_QUERIES.items():
        cset: set[str] = set()
        for q in qs:
            for doc in search_archive(q, rows=30):
                ident = doc.get("identifier", "")
                if ident:
                    cset.add(ident)
                    all_ids.add(ident)
        slug_cands[slug] = cset

    # Don't re-fetch metadata for IDs we already verified in v2
    prev_by_id = {v["identifier"]: v for vols in prev.values() for v in vols}
    need_fetch = sorted(i for i in all_ids if i not in prev_by_id)
    print(f"Found {len(all_ids)} total candidates ({len(prev_by_id)} cached, fetching {len(need_fetch)} new) ...", flush=True)

    meta_map = dict(prev_by_id)
    with concurrent.futures.ThreadPoolExecutor(12) as ex:
        for ident, m in ex.map(fetch_meta, need_fetch):
            if m:
                meta_map[ident] = m

    out: dict[str, list[dict]] = {}
    total_vols = 0
    total_mb = 0.0

    for slug, (_, kws, max_v) in EPIC_QUERIES.items():
        pool_ids = set(slug_cands.get(slug, set())) | {v["identifier"] for v in prev.get(slug, [])}
        scored = []
        for ident in pool_ids:
            m = meta_map.get(ident)
            if not m:
                continue
            blob = (m["title"] + " " + ident).lower()
            if slug == "brahma-mahapurana" and "skanda" in blob:
                continue
            if not any(k in blob for k in kws):
                continue
            is_en = 1 if ("eng" in m.get("language", "").lower() or re.search(r"\b(english|translation|prose|vol)\b", blob)) else 0
            scored.append((is_en, m.get("size_kb", 0), m))

        scored.sort(key=lambda x: (-x[0], -x[1]))
        vols: list[dict] = []
        seen_sizes: list[int] = []
        for _, sz, m in scored:
            if any(abs(sz - p) <= 12 for p in seen_sizes):
                continue
            vols.append(m)
            seen_sizes.append(sz)
            if len(vols) >= max_v:
                break

        out[slug] = vols
        mb = sum(v.get("size_kb", 0) for v in vols) / 1024.0
        total_vols += len(vols)
        total_mb += mb
        print(f"  {slug:36s} | {len(vols):2d} vols | {mb:5.1f} MB | {[v['identifier'] for v in vols[:3]]}", flush=True)

    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"DONE: {sum(1 for v in out.values() if v)}/24 epics | {total_vols} verified <=1929 volumes | {total_mb:.1f} MB -> {OUT_PATH}", flush=True)


if __name__ == "__main__":
    main()
