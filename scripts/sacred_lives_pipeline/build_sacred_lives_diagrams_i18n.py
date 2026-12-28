#!/usr/bin/env python3
"""Generate 4-language interactive Vector Scroll Atlas specs (data/diagrams_i18n/book_{99..206}.json)
for all 108 Sacred Lives books using data/diagrams/book_<k>.json, data/sacred_lives_108_manifest.json,
data/books/book<k>.json, and data/books/i18n/{en,hi,te}/book<k>.json.gz.
"""
import gzip
import json
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
DATA = REPO / "data"
DIAG_IN = DATA / "diagrams"
DIAG_OUT = DATA / "diagrams_i18n"
DIAG_OUT.mkdir(parents=True, exist_ok=True)


def hash_prose_key(s: str) -> str:
    """Exact UTF-16 dual-FNV hash matching assets/js/univ-portal.js."""
    s = (s or "").strip()
    if not s:
        return ""
    u16 = s.encode("utf-16-le")
    code_units = [int.from_bytes(u16[i : i + 2], "little") for i in range(0, len(u16), 2)]
    h1 = 0x811C9DC5
    h2 = 0x9E3779B1
    for ch in code_units:
        h1 = ((h1 ^ ch) * 16777619) & 0xFFFFFFFF
        h2 = ((h2 ^ ((ch + 131) & 0xFFFF)) * 2246822519) & 0xFFFFFFFF

    def to_b36(n: int) -> str:
        chars = "0123456789abcdefghijklmnopqrstuvwxyz"
        if n == 0:
            return "0"
        out = []
        while n:
            n, r = divmod(n, 36)
            out.append(chars[r])
        return "".join(reversed(out))

    return f"{to_b36(h1)}_{to_b36(h2)}_{len(code_units)}"


def load_i18n_map(lang: str, key: int) -> dict:
    p = DATA / "books" / "i18n" / lang / f"book{key}.json.gz"
    if not p.exists():
        return {}
    try:
        with gzip.open(p, "rt", encoding="utf-8") as fh:
            d = json.load(fh)
        return d.get("strings", d) if isinstance(d, dict) else {}
    except Exception:
        return {}


def lookup(imap: dict, src: str, fallback: str) -> str:
    if not src:
        return fallback
    val = imap.get(hash_prose_key(src))
    if isinstance(val, str) and val.strip():
        return val.strip()
    return fallback


def ml(en: str, ta: str = "", hi: str = "", te: str = "") -> dict:
    return {
        "en": en,
        "ta": ta or en,
        "hi": hi or en,
        "te": te or en,
    }


def ml_lines(en_list, ta_list=None, hi_list=None, te_list=None) -> dict:
    return {
        "en": en_list,
        "ta": ta_list or en_list,
        "hi": hi_list or en_list,
        "te": te_list or en_list,
    }


PILLAR_META = [
    (
        ml("PILLAR I · LIFE & AWAKENING", "தூண் I · வாழ்வியல் & அருள்", "स्तम्भ I · जीवन एवं जागरण", "స్తంభం I · జీవితం & జాగరణ"),
        ml("Sacred Autobiography & Spiritual Quest", "தன்வரலாறு & ஆன்மீகப் பயணம்", "पावन आत्मकथा एवं साधना पथ", "పవిత్ర ఆత్మకథ & ఆధ్యాత్మిక యాత్ర"),
        ml("Life Journey", "வாழ்க்கைப் பயணம்", "जीवन यात्रा", "జీవన యాత్ర"),
        ml("LEVEL 3 · CH 1–2", "நிலை 3 · இயல் 1–2", "स्तर 3 · अ. 1–2", "స్థాయి 3 · అ. 1–2"),
    ),
    (
        ml("PILLAR II · COMPLETE WORKS & ESSENCE", "தூண் II · முழு நூல்சாரம்", "स्तम्भ II · सम्पूर्ण ग्रंथसार", "స్తంభం II · సంపూర్ణ గ్రంథసారం"),
        ml("Canonical Works, Philosophy & Teachings", "மூல நூல்கள், தத்துவம் & உபதேசங்கள்", "मूल ग्रंथ, दर्शन एवं उपदेश", "మూల గ్రంథాలు, తత్వం & ఉపదేశాలు"),
        ml("Complete Works", "முழு நூல்சாரம்", "सम्पूर्ण ग्रंथ", "సంపూర్ణ గ్రంథాలు"),
        ml("LEVEL 3 · CH 3–5", "நிலை 3 · இயல் 3–5", "स्तर 3 · अ. 3–5", "స్థాయి 3 · అ. 3–5"),
    ),
    (
        ml("PILLAR III · LIVING DHARMA & LEGACY", "தூண் III · வாழ்வியல் அறம்", "स्तम्भ III · जीवंत धर्म एवं विरासत", "స్తంభం III · జీవన ధర్మం & వారసత్వం"),
        ml("Daily Sadhana, Seva & Eternal Legacy", "தினசரி சாதனை, தொண்டு & மரபு", "दैनिक साधना, सेवा एवं शाश्वत संदेश", "నిత్య సాధన, సేవ & శాశ్వత సందేశం"),
        ml("Living Dharma", "வாழ்வியல் அறம்", "जीवंत धर्म", "జీవన ధర్మం"),
        ml("LEVEL 3 · CH 6–7", "நிலை 3 · இயல் 6–7", "स्तर 3 · अ. 6–7", "స్థాయి 3 · అ. 6–7"),
    ),
]


def main():
    manifest = json.loads((DATA / "sacred_lives_108_manifest.json").read_text(encoding="utf-8"))
    by_key = {int(b["key"]): b for b in manifest["books"]}
    built = 0

    for k in range(99, 207):
        src_diag = DIAG_IN / f"book_{k}.json"
        book_p = DATA / "books" / f"book{k}.json"
        if not src_diag.exists() or not book_p.exists():
            print(f"[SKIP] Book {k}: missing source")
            continue

        diag = json.loads(src_diag.read_text(encoding="utf-8"))
        book = json.loads(book_p.read_text(encoding="utf-8"))
        m = by_key[k]
        slug = m["slug"]
        en_map = load_i18n_map("en", k)
        hi_map = load_i18n_map("hi", k)
        te_map = load_i18n_map("te", k)

        chapters = book.get("chapters", [])
        ch_meta = []
        for idx, ch in enumerate(chapters, 1):
            t_ta = (ch.get("title_ta") or ch.get("title") or f"இயல் {idx}").strip()
            t_en = (ch.get("title_en") or lookup(en_map, t_ta, f"Chapter {idx}")).strip()
            t_hi = lookup(hi_map, t_ta, t_en)
            t_te = lookup(te_map, t_ta, t_en)
            lessons = ch.get("lessons", [])
            l_en = [(ls.get("title_en") or lookup(en_map, ls.get("title_ta", ""), ""))[:58] for ls in lessons[:2]]
            l_ta = [(ls.get("title_ta") or "")[:58] for ls in lessons[:2]]
            l_hi = [lookup(hi_map, ls.get("title_ta", ""), l_en[i])[:58] for i, ls in enumerate(lessons[:2])]
            l_te = [lookup(te_map, ls.get("title_ta", ""), l_en[i])[:58] for i, ls in enumerate(lessons[:2])]
            ch_meta.append({
                "idx": idx,
                "title": ml(f"Ch {idx} · {t_en}"[:76], f"இயல் {idx} · {t_ta}"[:76], f"अध्याय {idx} · {t_hi}"[:76], f"అధ్యాయం {idx} · {t_te}"[:76]),
                "badge": ml(f"CH {idx} · {len(lessons)} LESSONS", f"இயல் {idx} · {len(lessons)} பாடங்கள்", f"अ. {idx} · {len(lessons)} पाठ", f"అ. {idx} · {len(lessons)} పాఠాలు"),
                "lines": ml_lines(
                    [x for x in l_en if x] or [t_en[:58]],
                    [x for x in l_ta if x] or [t_ta[:58]],
                    [x for x in l_hi if x] or [t_hi[:58]],
                    [x for x in l_te if x] or [t_te[:58]],
                ),
                "short_en": t_en[:60],
                "short_ta": t_ta[:60],
                "short_hi": t_hi[:60],
                "short_te": t_te[:60],
            })

        # Map the 7 chapters across 3 pillars: (0,1), (2,3,4), (5,6)
        pillar_slices = [(0, 2), (2, 5), (5, 7)]
        src_pillars = diag.get("pillars", [])
        pillars_out = []
        accents = ["teal", "indigo", "gold"]
        for p_idx, (a, b_end) in enumerate(pillar_slices):
            sp = src_pillars[p_idx] if p_idx < len(src_pillars) else {}
            accent = sp.get("accent") or accents[p_idx]
            kicker, p_title, edge_label, lead_badge = PILLAR_META[p_idx]
            chunk = ch_meta[a:b_end]
            lead_title = chunk[0]["title"] if chunk else p_title
            lead_lines = ml_lines(
                [c["short_en"] for c in chunk] or [m["title_en"]],
                [c["short_ta"] for c in chunk] or [m["title_ta"]],
                [c["short_hi"] for c in chunk] or [m["title_hi"]],
                [c["short_te"] for c in chunk] or [m["title_te"]],
            )
            nodes_out = []
            for c in chunk:
                nodes_out.append({
                    "badge": c["badge"],
                    "title": c["title"],
                    "lines": c["lines"],
                    "accent": accent,
                    "level": 4,
                    "dashed": (p_idx == 2),
                })
            pillars_out.append({
                "kicker": kicker,
                "title": p_title,
                "accent": accent,
                "edge_label": edge_label,
                "lead": {
                    "badge": lead_badge,
                    "title": lead_title,
                    "lines": lead_lines,
                    "accent": accent,
                },
                "nodes": nodes_out,
            })

        spec_i18n = {
            "book_key": str(k),
            "slug": slug,
            "artwork_web": f"assets/covers/en/book_{k}_en.jpg",
            "title": ml(m["title_en"], m["title_ta"], m["title_hi"], m["title_te"]),
            "subtitle_footer": ml(
                f"BOOK {k} · {m['series_en']}",
                f"நூல் {k} · {m['series_ta']}",
                f"पुस्तक {k} · 108 पावन जीवनियाँ एवं ग्रंथसार",
                f"పుస్తకం {k} · 108 పవిత్ర జీవితాలు & గ్రంథసారం",
            ),
            "sources": ml(m.get("sources_line", ""), m.get("sources_line", ""), m.get("sources_line", ""), m.get("sources_line", "")),
            "root": {
                "badge": ml(
                    f"BOOK {k} · 7 CHAPTERS · 49 LESSONS · 4 LANGUAGES",
                    f"நூல் {k} · 7 இயல்கள் · 49 பாடங்கள் · 4 மொழிகள்",
                    f"पुस्तक {k} · 7 अध्याय · 49 पाठ · 4 भाषाएँ",
                    f"పుస్తకం {k} · 7 అధ్యాయాలు · 49 పాఠాలు · 4 భాషలు",
                ),
                "title": ml(m["title_en"], m["title_ta"], m["title_hi"], m["title_te"]),
                "lines": ml_lines(
                    [m.get("subtitle_en", "Sacred Autobiography & Complete Essence")[:88], "Hybrid First-Person Biography · Authentic Verses · 7W Q&A"],
                    [m.get("subtitle_ta", "தன்வரலாறு & முழு நூல்சாரம்")[:88], "தன்வரலாற்றுப் பார்வை · மூலப் பாடல்கள் · வாழ்வியல் வழிகாட்டி"],
                    [m["title_hi"][:88], "पावन आत्मकथा · प्रामाणिक श्लोक · दैनंदिन साधना"],
                    [m["title_te"][:88], "పవిత్ర ఆత్మకథ · ప్రామాణిక శ్లోకాలు · దైనందిన సాధన"],
                ),
                "accent": (diag.get("root") or {}).get("accent") or "gold",
            },
            "pillars": pillars_out,
            "synthesis": {
                "badge": ml(
                    "GURU KULA DESAM · DUTY · DIGNITY · DISCIPLINE",
                    "குரு குல தேசம் · கடமை · கண்ணியம் · கட்டுப்பாடு",
                    "गुरु कुल देशम · कर्तव्य · गरिमा · अनुशासन",
                    "గురు కుల దేశం · కర్తవ్యం · గౌరవం · క్రమశిక్షణ",
                ),
                "title": ml(
                    f"Living the Timeless Wisdom of {m['short_en']}",
                    f"{m['title_ta'].split('—')[0].strip()} — வாழ்வியல் நெறி & அருள்மரபு",
                    f"{m['title_hi'].split('—')[0].strip()} — शाश्वत जीवन-दर्शन एवं साधना",
                    f"{m['title_te'].split('—')[0].strip()} — శాశ్వత జీవన-దర్శనం & సాధన",
                ),
                "lines": ml_lines(
                    ["Read all 49 lessons in Tamil, English, Hindi & Telugu", "7 AntV Chapter Infographics · Color POD & Vector B&W Print PDFs"],
                    ["தமிழ், ஆங்கிலம், இந்தி & தெலுங்கு என 4 மொழிகளிலும் வாசிக்கலாம்", "7 அத்தியாயத் தகவல் வரைபடங்கள் · வண்ண & அச்சு B&W PDF"],
                    ["तमिल, अंग्रेज़ी, हिन्दी एवं तेलुगु — 4 भाषाओं में सम्पूर्ण पाठ", "7 अध्याय इन्फोग्राफिक्स · रंगीन एवं प्रिंट B&W PDF"],
                    ["తమిళం, ఆంగ్లం, హిందీ & తెలుగు — 4 భాషలలో సంపూర్ణ పాఠం", "7 అధ్యాయ ఇన్ఫోగ్రాఫిక్స్ · కలర్ & ప్రింట్ B&W PDF"],
                ),
                "accent": "gold",
            },
        }
        (DIAG_OUT / f"book_{k}.json").write_text(
            json.dumps(spec_i18n, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )
        built += 1

    print(f"[OK] Built {built}/108 4-language interactive Scroll Atlas specs in {DIAG_OUT}")


if __name__ == "__main__":
    main()
