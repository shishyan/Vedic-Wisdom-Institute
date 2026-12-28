#!/usr/bin/env python3
"""
Pass 2 Multi-Volume Public-Domain (<= 1929) Harvester for All 24 Purana & Itihasa Epics
=======================================================================================
Finds verified public-domain (<= 1929) Archive.org volumes with real *_djvu.txt files,
explicitly prioritizing complete multi-volume English translations (Ganguli Mahabharata,
Griffith/Dutt Ramayana, M.N. Dutt Bhagavatam / Agni / Garuda / Harivamsa / Vishnu,
Pargiter Markandeya, Taluqdar Matsya, Vijnanananda Devi Bhagavatam) alongside canonical
pre-1929 Tamil & Sanskrit editions (Kanda Puranam 1883, Periya Puranam 1880,
Thiruvilaiyadal 1898, Shiva Rahasyam 1910, etc.).
Writes `data/puranas/pd_multivolume.json`.
"""
from __future__ import annotations

import concurrent.futures
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
OUT_PATH = REPO / "data" / "puranas" / "pd_multivolume.json"
EXISTING_PD = REPO / "data" / "puranas" / "pd_editions.json"

BOOK_TO_REG = {
    "valmiki-kamba-ramayana": "ramayana-unabridged",
    "vyasa-mahabharata-18-parvas": "mahabharata-unabridged",
    "srimad-devi-bhagavata-mahapurana": "devi-bhagavata-mahapurana",
    "periya-puranam-thiruvilaiyadal": "periya-puranam",
}

# Targeted English-first + multi-volume queries for major epics (strictly <= 1929)
ENGLISH_MULTI_QUERIES: dict[str, tuple[list[str], list[str], int]] = {
    # slug: (queries, must_match_keywords, max_volumes)
    "vyasa-mahabharata-18-parvas": (
        ['"Mahabharata of Krishna-Dwaipayana Vyasa" AND (Roy OR Ganguli)', 'mahabharataofkri'],
        ["mahabharata", "vyasa"],
        12,
    ),
    "valmiki-kamba-ramayana": (
        ['"Ramayana of Valmiki" AND (Griffith OR Dutt)', '"The Ramayana" AND Valmiki AND English'],
        ["ramayan"],
        6,
    ),
    "srimad-bhagavata-mahapurana": (
        ['"Srimad Bhagavatam" AND (Dutt OR "Prose English" OR translation)', '"Bhagavata Purana" AND English'],
        ["bhagavat"],
        5,
    ),
    "vishnu-mahapurana": (
        ['"Vishnu Purana" AND (Wilson OR Dutt)'],
        ["vishnu", "visnu"],
        4,
    ),
    "agni-mahapurana": (
        ['"Agni Purana" AND (Dutt OR "Prose English")'],
        ["agni"],
        3,
    ),
    "matsya-mahapurana": (
        ['"Matsya Purana" AND (Taluqdar OR "Sacred Books of the Hindus" OR Basu)'],
        ["matsya"],
        3,
    ),
    "garuda-mahapurana": (
        ['"Garuda Purana" AND (Dutt OR Wood OR Subrahmanyam)'],
        ["garuda"],
        3,
    ),
    "markandeya-mahapurana": (
        ['"Markandeya Purana" AND (Pargiter OR Dutt)'],
        ["markandeya"],
        3,
    ),
    "harivamsa-purana": (
        ['"Harivamsha" AND Dutt', '"Harivansa"'],
        ["harivam", "harivan"],
        3,
    ),
    "srimad-devi-bhagavata-mahapurana": (
        ['"Devi Bhagavatam" AND (Vijnanananda OR "Sacred Books of the Hindus")'],
        ["devi"],
        3,
    ),
    "padma-mahapurana": (
        ['"Padma Purana" AND (Anandasrama OR English OR translation)'],
        ["padma"],
        3,
    ),
    "skanda-mahapurana": (
        ['"Skanda Purana"', '"Kanda Puranam"'],
        ["skanda", "kanda", "கந்த"],
        3,
    ),
    "periya-puranam-thiruvilaiyadal": (
        ['"Periya Puranam" OR "Periyapuranam"', '"Thiruvilaiyadal" OR "Tiruvilaiyatal"'],
        ["periya", "thiruvilai", "tiruvilai", "சேக்கிழார்"],
        3,
    ),
}


def search_archive(q: str, rows: int = 25) -> list[dict]:
    qq = f"({q}) AND mediatype:texts AND date:[1750-01-01 TO 1929-12-31]"
    url = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode(
        {"q": qq, "fl[]": ["identifier", "title", "date", "language"], "rows": rows, "output": "json", "sort[]": "downloads desc"},
        doseq=True,
    )
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "GKD-MultiVol/2.0"}), timeout=30) as r:
            return json.load(r)["response"]["docs"]
    except Exception:
        return []


def fetch_meta(ident: str) -> tuple[str, dict | None]:
    try:
        with urllib.request.urlopen(urllib.request.Request(f"https://archive.org/metadata/{ident}", headers={"User-Agent": "GKD-MultiVol/2.0"}), timeout=25) as r:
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
    if size < 120_000:
        return ident, None
    lang = md.get("language", "")
    if isinstance(lang, list):
        lang = ", ".join(str(x) for x in lang)
    return ident, {
        "identifier": ident,
        "year": year,
        "title": str(md.get("title", ""))[:100],
        "language": str(lang)[:40],
        "size_kb": size // 1000,
        "djvu_txt_url": f"https://archive.org/download/{ident}/{txts[0]['name']}",
    }


def main() -> None:
    existing = json.loads(EXISTING_PD.read_text(encoding="utf-8")) if EXISTING_PD.exists() else {}
    cat = json.loads((REPO / "data" / "puranas" / "catalog.json").read_text(encoding="utf-8"))

    # Collect all candidate IDs across targeted multi-volume searches
    slug_cands: dict[str, set[str]] = {}
    all_ids: set[str] = set()
    for slug, (qs, _, _) in ENGLISH_MULTI_QUERIES.items():
        cset: set[str] = set()
        for q in qs:
            for doc in search_archive(q, rows=25):
                ident = doc.get("identifier", "")
                if ident:
                    cset.add(ident)
                    all_ids.add(ident)
        slug_cands[slug] = cset

    print(f"Fetched {len(all_ids)} unique Archive.org candidates; verifying metadata & <=1929 PD gate ...", flush=True)
    with concurrent.futures.ThreadPoolExecutor(10) as ex:
        meta_map = dict(ex.map(fetch_meta, sorted(all_ids)))

    out: dict[str, list[dict]] = {}
    total_vols = 0
    total_mb = 0.0

    for ep in cat["epics"]:
        slug = ep["slug"]
        reg_slug = BOOK_TO_REG.get(slug, slug)
        seen_ids: set[str] = set()
        vols: list[dict] = []

        # 1. Add targeted English-first multi-volume hits
        if slug in ENGLISH_MULTI_QUERIES:
            _, kws, max_v = ENGLISH_MULTI_QUERIES[slug]
            found = []
            for ident in slug_cands.get(slug, set()):
                m = meta_map.get(ident)
                if not m:
                    continue
                blob = (m["title"] + " " + ident).lower()
                if not any(k in blob for k in kws):
                    continue
                # Score English editions higher so global readers get clean English first
                is_en = 1 if ("eng" in m["language"].lower() or re.search(r"\b(english|translation|prose|vol)\b", blob)) else 0
                found.append((is_en, m["size_kb"], m))
            # Deduplicate near-identical sizes (same scan uploaded twice under different IDs)
            found.sort(key=lambda x: (-x[0], -x[1]))
            seen_sizes: list[int] = []
            for _, sz, m in found:
                if any(abs(sz - prev) <= 15 for prev in seen_sizes):
                    continue
                vols.append(m)
                seen_ids.add(m["identifier"])
                seen_sizes.append(sz)
                if len(vols) >= max_v:
                    break

        # 2. Merge existing verified <=1929 PD editions (keeping up to 2 fallback/Tamil volumes)
        for ex_ed in (existing.get(slug) or existing.get(reg_slug) or []):
            ident = ex_ed["identifier"]
            if ident in seen_ids:
                continue
            if len(vols) >= (ENGLISH_MULTI_QUERIES[slug][2] if slug in ENGLISH_MULTI_QUERIES else 2):
                break
            vols.append(ex_ed)
            seen_ids.add(ident)

        # Also add Thiruvilaiyadal 1898 into periya-puranam-thiruvilaiyadal
        if slug == "periya-puranam-thiruvilaiyadal":
            for tv in existing.get("thiruvilaiyadal-puranam", []):
                if tv["identifier"] not in seen_ids:
                    vols.append(tv)
                    seen_ids.add(tv["identifier"])
        # Also add Tamil Kanda Puranam 1883 into skanda-mahapurana
        if slug == "skanda-mahapurana":
            for kp in existing.get("kanda-puranam", [])[:1]:
                if kp["identifier"] not in seen_ids:
                    vols.append(kp)
                    seen_ids.add(kp["identifier"])

        out[slug] = vols
        mb = sum(v.get("size_kb", 0) for v in vols) / 1024.0
        total_vols += len(vols)
        total_mb += mb
        print(f"  {slug:36s} | {len(vols):2d} vols | {mb:5.1f} MB | {[v['identifier'] for v in vols[:3]]}", flush=True)

    OUT_PATH.write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"DONE: {sum(1 for v in out.values() if v)}/24 epics | {total_vols} verified <=1929 volumes | {total_mb:.1f} MB raw PD text -> {OUT_PATH}", flush=True)


if __name__ == "__main__":
    main()
