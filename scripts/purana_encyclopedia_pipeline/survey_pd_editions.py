#!/usr/bin/env python3
"""Survey Archive.org metadata for every harvested edition; keep only verified public-domain (<=1929) with a real *_djvu.txt.
Writes data/puranas/pd_editions.json  {slug: [{identifier, year, txt_url, size_kb, title}]}"""
import json, re, urllib.request, concurrent.futures
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
reg = json.load(open(REPO / "data/puranas/sources_registry.json"))
epics = reg["epics"] if isinstance(reg["epics"], list) else list(reg["epics"].values())


def meta(ident):
    try:
        req = urllib.request.Request(f"https://archive.org/metadata/{ident}", headers={"User-Agent": "GKD/1.0"})
        with urllib.request.urlopen(req, timeout=30) as r:
            m = json.load(r)
    except Exception:
        return ident, None
    md = m.get("metadata", {})
    txts = [f for f in m.get("files", []) if f["name"].endswith("_djvu.txt")]
    y = re.search(r"(1[0-9]{3}|20[0-9]{2})", str(md.get("date") or md.get("year") or ""))
    return ident, {
        "year": int(y.group(1)) if y else None,
        "txt": txts[0]["name"] if txts else None,
        "size": int(txts[0].get("size", 0)) if txts else 0,
        "title": str(md.get("title", ""))[:80],
    }


ids = sorted({e["identifier"] for ep in epics for e in ep["archive_org_editions"]})
with concurrent.futures.ThreadPoolExecutor(8) as ex:
    res = dict(ex.map(meta, ids))

out = {}
for ep in epics:
    good = []
    for e in ep["archive_org_editions"]:
        m = res.get(e["identifier"])
        if m and m["txt"] and m["year"] and m["year"] <= 1929 and m["size"] > 50_000:
            good.append({
                "identifier": e["identifier"], "year": m["year"], "title": m["title"],
                "size_kb": m["size"] // 1000,
                "djvu_txt_url": f"https://archive.org/download/{e['identifier']}/{m['txt']}",
            })
    good.sort(key=lambda x: -x["size_kb"])
    out[ep["slug"]] = good
    print(f"{ep['slug']:40s} PD editions: {len(good)}  {[(g['identifier'], g['year'], g['size_kb']) for g in good[:2]]}")

(REPO / "data/puranas/pd_editions.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print("epics with >=1 PD edition:", sum(1 for v in out.values() if v), "/", len(out))


# ---- Stage 2: targeted Archive.org search for epics still lacking a verified PD edition ----
import urllib.parse
SEARCH = {
    "srimad-bhagavata-mahapurana": ["bhagavata purana", "srimad bhagavatam translation", "bhagavata purana burnouf"],
    "narada-mahapurana": ["narada purana", "naradiya purana"],
    "padma-mahapurana": ["padma purana"],
    "varaha-mahapurana": ["varaha purana"],
    "brahma-mahapurana": ["brahma purana"],
    "bhavishya-mahapurana": ["bhavishya purana", "bhavisya purana"],
    "vamana-mahapurana": ["vamana purana"],
    "shiva-mahapurana": ["shiva purana translation", "siva purana"],
    "linga-mahapurana": ["linga purana"],
    "skanda-mahapurana": ["skanda purana"],
    "agni-mahapurana": ["agni purana dutt", "agni purana"],
    "matsya-mahapurana": ["matsya purana taluqdar", "matsya purana"],
    "ramayana-unabridged": ["ramayana valmiki griffith", "ramayana of valmiki dutt", "ramayana valmiki translation"],
    "mahabharata-unabridged": ["mahabharata ganguli", "mahabharata of krishna dwaipayana vyasa"],
    "periya-puranam": ["periya puranam", "periyapuranam"],
}
def search(q):
    qq = f'({q}) AND mediatype:texts AND date:[1700-01-01 TO 1929-12-31]'
    url = "https://archive.org/advancedsearch.php?" + urllib.parse.urlencode({"q": qq, "fl[]": ["identifier", "title", "date"], "rows": 25, "output": "json", "sort[]": "downloads desc"}, doseq=True)
    try:
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "GKD/1.0"}), timeout=40) as r:
            return json.load(r)["response"]["docs"]
    except Exception:
        return []
for slug, qs in SEARCH.items():
    if out.get(slug):
        continue
    cands = {}
    for qq in qs:
        for d in search(qq):
            cands[d["identifier"]] = d
    ids2 = [i for i in cands if i not in res]
    with concurrent.futures.ThreadPoolExecutor(8) as ex:
        res.update(dict(ex.map(meta, ids2)))
    good = []
    for i in cands:
        m = res.get(i)
        if m and m["txt"] and m["year"] and m["year"] <= 1929 and m["size"] > 200_000:
            good.append({"identifier": i, "year": m["year"], "title": m["title"], "size_kb": m["size"] // 1000,
                         "djvu_txt_url": f"https://archive.org/download/{i}/{m['txt']}"})
    good.sort(key=lambda x: -x["size_kb"])
    out[slug] = good[:6]
    print(f"[search] {slug:34s} PD editions: {len(good)}  {[(g['identifier'], g['year'], g['size_kb'], g['title'][:30]) for g in good[:3]]}")
(REPO / "data/puranas/pd_editions.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
print("FINAL epics with >=1 PD edition:", sum(1 for v in out.values() if v), "/", len(out))
