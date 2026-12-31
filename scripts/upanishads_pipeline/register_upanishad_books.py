#!/usr/bin/env python3
"""Register & integrate completed Upanishad standalone books (book301–book500) into gurukuladesam.org.

Steps:
  1. Validates every completed book JSON with scripts/validate_vwi_book.py (strictly 0 errors).
  2. Updates data/book_covers_meta.json and renders 4-language hardcover covers (en/ta/hi/te).
  3. Generates Illuminated Scroll Atlas specs (data/diagrams/book_<KEY>.json) + .drawio/.jpg/.pdf (optional).
  4. Upserts into data/catalog.json, data/library_index.json, data/scroll_atlases.json.
  5. Generates dedicated `/upanishads/index.html` interactive 200-Upanishad portal (7 Wings + 5 Vedas + Voice Routing).
"""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MANIFEST_PATH = REPO / "data" / "upanishads_200_manifest.json"
VENV_PY = Path("/home/shishyan/GuruKulaDesam_Local/.venv/bin/python")
PY = str(VENV_PY) if VENV_PY.exists() else sys.executable


def upsert_by_key(items: list[dict], new_entries: list[dict], key_field: str = "key") -> list[dict]:
    by_k = {str(x.get(key_field)): idx for idx, x in enumerate(items)}
    out = list(items)
    for ent in new_entries:
        k = str(ent[key_field])
        if k in by_k:
            out[by_k[k]] = ent
        else:
            by_k[k] = len(out)
            out.append(ent)
    return out


def run_cmd(cmd: list[str], label: str, check: bool = True) -> bool:
    print(f"\n>>> [{label}] {' '.join(cmd)}", flush=True)
    res = subprocess.run(cmd, cwd=str(REPO))
    if res.returncode != 0 and check:
        raise RuntimeError(f"[{label}] exited with code {res.returncode}")
    return res.returncode == 0


def build_upanishads_portal_html(manifest: dict, ready_keys: set[str], cat_by_k: dict | None = None, tut_by_k: dict | None = None) -> str:
    cat_by_k = cat_by_k or {}
    tut_by_k = tut_by_k or {}
    books_js = []
    total_audio_eps = 0
    for b in manifest["books"]:
        k = b["key"]
        va = b["voice_assignment"]
        cent = cat_by_k.get(k, {})
        has_4lang = (REPO / "data" / "books" / "i18n" / "en" / f"book{k}.json.gz").exists()
        audio_eps = tut_by_k.get(k, [])
        total_audio_eps += len(audio_eps)
        books_js.append({
            "key": k,
            "seq": b["upanishad_seq"],
            "wave": b["wave"],
            "slug": b["slug"],
            "short_en": b["short_en"],
            "title_ta": b["title_ta"].split("—")[0].strip(),
            "title_hi": b["title_hi"].split("—")[0].strip(),
            "title_te": b["title_te"].split("—")[0].strip(),
            "veda": b["veda"],
            "shanti": b["shanti_patha"],
            "wing": b["wing"],
            "wing_en": b["series_en"],
            "wing_ta": b["series_ta"],
            "focus": b["focus_en"],
            "presenter": va["presenter"],
            "voice": va["primary_ta"],
            "fnote": va.get("female_dialogue_note", ""),
            "ready": k in ready_keys,
            "has4l": has_4lang,
            "pdf_c": cent.get("color_pdf_url", ""),
            "pdf_b": cent.get("bw_pdf_url", ""),
            "pages": cent.get("pages_color", 0),
            "audio": [{"ch": e["ch"], "t": e.get("title_en") or e.get("title_ta") or f"Chapter {e['ch']}", "p": e.get("presenter", ""), "u": e["audio_mp3_url"]} for e in audio_eps],
            "cover": f"/assets/covers/en/book_{k}_en.jpg" if (REPO / f"assets/covers/en/book_{k}_en.jpg").exists() else f"/assets/chapters/{b['cover_image']}",
        })
    ready_cnt = len(ready_keys)
    data_blob = json.dumps(books_js, ensure_ascii=False)
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Complete 200-Book Upanishad Library | Guru Kula Desam</title>
  <meta name="description" content="All 200 surviving Upanishads in history — 108 Canonical Muktika Upanishads + 71 Adyar Unpublished (Aprakashita) + 21 Surviving Ancient Upanishads — each as a dedicated 4-language book with OmniVoice tutorials." />
  <link rel="preconnect" href="https://fonts.googleapis.com" />
  <link href="https://fonts.googleapis.com/css2?family=Cinzel:wght@600;800&family=Noto+Sans+Tamil:wght@400;600;700;800&family=Inter:wght@400;600;700&display=swap" rel="stylesheet" />
  <style>
    :root {{ --bg:#0c0916; --card:#171226; --gold:#f5c85b; --crimson:#e11d48; --violet:#8b5cf6; --text:#f8fafc; --muted:#cbd5e1; }}
    * {{ box-sizing:border-box; }}
    body {{ margin:0; background:radial-gradient(circle at top,#22143d,#0c0916 62%); color:var(--text); font-family:'Inter','Noto Sans Tamil',sans-serif; min-height:100vh; }}
    .wrap {{ max-width:1320px; margin:0 auto; padding:28px 20px 64px; }}
    .hero {{ background:linear-gradient(135deg,rgba(139,92,246,.22),rgba(225,29,72,.18)); border:1.5px solid rgba(245,200,91,.42); border-radius:24px; padding:32px; margin-bottom:24px; }}
    .kicker {{ color:var(--gold); font-size:13px; font-weight:800; letter-spacing:1.2px; text-transform:uppercase; }}
    h1 {{ font-family:'Cinzel','Noto Sans Tamil',serif; font-size:clamp(26px,3.6vw,42px); margin:10px 0 8px; line-height:1.2; }}
    .sub {{ color:var(--muted); font-size:16px; line-height:1.6; max-width:960px; }}
    .stats {{ display:flex; flex-wrap:wrap; gap:12px; margin-top:18px; }}
    .pill {{ padding:8px 16px; border-radius:999px; background:rgba(255,255,255,.08); border:1px solid rgba(245,200,91,.35); font-size:14px; font-weight:700; color:#fef3c7; }}
    .controls {{ display:flex; flex-wrap:wrap; gap:10px; margin-bottom:20px; align-items:center; }}
    input,select {{ background:#171226; color:#fff; border:1px solid rgba(167,139,250,.45); border-radius:12px; padding:11px 14px; font-size:15px; }}
    input {{ flex:1; min-width:240px; }}
    .grid {{ display:grid; grid-template-columns:repeat(auto-fill,minmax(300px,1fr)); gap:18px; }}
    .card {{ background:var(--card); border:1px solid rgba(167,139,250,.28); border-radius:18px; overflow:hidden; display:flex; flex-direction:column; transition:transform .18s,border-color .18s; }}
    .card:hover {{ transform:translateY(-3px); border-color:var(--gold); }}
    .thumb {{ width:100%; height:158px; object-fit:cover; background:#1e1633; }}
    .body {{ padding:16px; display:flex; flex-direction:column; gap:8px; flex:1; }}
    .meta {{ display:flex; justify-content:space-between; gap:8px; font-size:12px; font-weight:700; color:#fde68a; }}
    .title {{ font-size:18px; font-weight:800; line-height:1.3; }}
    .ta {{ font-size:15px; color:#e9d5ff; font-weight:700; }}
    .focus {{ font-size:13.5px; color:var(--muted); line-height:1.5; flex:1; }}
    .badges {{ display:flex; flex-wrap:wrap; gap:6px; margin-top:4px; }}
    .b {{ font-size:11.5px; padding:3px 9px; border-radius:999px; font-weight:700; background:rgba(255,255,255,.08); color:#e2e8f0; }}
    .b.fem {{ background:rgba(225,29,72,.28); color:#fecdd3; border:1px solid rgba(251,113,133,.5); }}
    .b.male {{ background:rgba(139,92,246,.28); color:#ddd6fe; border:1px solid rgba(167,139,250,.5); }}
    .b.ok {{ background:rgba(16,185,129,.22); color:#a7f3d0; border:1px solid rgba(52,211,153,.5); }}
    .btn {{ display:block; text-align:center; margin-top:10px; padding:10px 14px; border-radius:12px; text-decoration:none; font-weight:800; font-size:14px; background:linear-gradient(135deg,#e11d48,#f59e0b); color:#fff; }}
    .btn.pending {{ background:rgba(255,255,255,.09); color:#cbd5e1; pointer-events:none; }}
    .pdf-row {{ display:flex; gap:8px; margin-top:8px; }}
    .pdf-btn {{ flex:1; text-align:center; padding:7px 10px; border-radius:10px; text-decoration:none; font-weight:700; font-size:12.5px; background:rgba(245,200,91,.14); border:1px solid rgba(245,200,91,.42); color:#fef3c7; }}
    .pdf-btn.bw {{ background:rgba(255,255,255,.07); border-color:rgba(203,213,225,.35); color:#e2e8f0; }}
    .aud-box {{ margin-top:8px; background:rgba(16,185,129,.10); border:1px solid rgba(52,211,153,.35); border-radius:10px; padding:6px 10px; font-size:12.5px; }}
    .aud-box summary {{ cursor:pointer; font-weight:700; color:#a7f3d0; }}
    .aud-list {{ display:flex; flex-direction:column; gap:4px; margin-top:6px; }}
    .aud-list a {{ color:#d1fae5; text-decoration:none; font-size:12px; padding:3px 6px; border-radius:6px; background:rgba(255,255,255,.05); }}
    .aud-list a:hover {{ background:rgba(16,185,129,.22); }}
    .nav {{ display:flex; gap:12px; margin-bottom:18px; flex-wrap:wrap; }}
    .nav a {{ color:#fde68a; text-decoration:none; font-weight:700; font-size:14px; padding:6px 12px; border-radius:999px; background:rgba(255,255,255,.06); }}
  </style>
</head>
<body>
  <div class="wrap">
    <div class="nav">
      <a href="/">← Guru Kula Desam Home</a>
      <a href="/books/">All Books</a>
      <a href="/thirukkural-classes/">Thirukkural 133 Classes</a>
      <a href="/sacred-lives/">108 Sacred Lives</a>
    </div>
    <div class="hero">
      <div class="kicker">Guru Kula Desam · Vedic Wisdom Institute · Separate Book Per Upanishad</div>
      <h1>Complete 200-Book Upanishad Digital Library</h1>
      <div class="sub">
        Every surviving Upanishad in documented Vedic history authored as its own dedicated 7-chapter × 7-lesson (49-lesson) 4-language textbook (Tamil · English · Hindi · Telugu):
        <strong>Wave 1</strong> covers all <strong>108 Canonical Muktika Upanishads</strong> (Adyar / Upanishad Brahma Yogin 7 Wings) and <strong>Wave 2</strong> covers the <strong>71 Adyar Unpublished (Aprakashita) Upanishads</strong> + <strong>21 Surviving Ancient &amp; Minor Upanishads</strong>. Tutorials follow our OmniVoice-First standard: Male Guru (<code>guru_ta_38</code>) default &amp; Teacher Lotus (<code>lotus_trained_omnivoice_ta</code> #4) for all Shakta/Devi Upanishads and female-sage dialogues.
      </div>
      <div class="stats">
        <span class="pill">200 Standalone Upanishad Books (book301–book500)</span>
        <span class="pill">Ready in Web Reader: {ready_cnt} / 200</span>
        <span class="pill">Audio Tutorials Live: {total_audio_eps} Episodes</span>
        <span class="pill">Wave 1: 108 Muktika · Wave 2: 92 Aprakashita &amp; Minor</span>
        <span class="pill">167 Male (Guru) · 33 Female (Teacher Lotus)</span>
      </div>
    </div>

    <div class="controls">
      <input id="q" type="search" placeholder="Search any Upanishad (Isha, Katha, Mandukya, Devi, ஈசாவாஸ்ய, கடோபநிடதம்...)" />
      <select id="wing">
        <option value="">All 9 Wings (200 Books)</option>
        <option value="dashopanishads">1. Dashopanishads — Principal 10</option>
        <option value="samanya_vedanta">2. Samanya Vedanta (24)</option>
        <option value="yoga">3. Yoga Upanishads (20)</option>
        <option value="sannyasa">4. Sannyasa Upanishads (17)</option>
        <option value="vaishnava">5. Vaishnava Upanishads (14)</option>
        <option value="shaiva">6. Shaiva Upanishads (15)</option>
        <option value="shakta">7. Shakta / Devi Upanishads (8 · Lotus Voice)</option>
        <option value="adyar_unpublished">8. Adyar Unpublished Aprakashita (71)</option>
        <option value="ancient_minor">9. Surviving Ancient &amp; Minor (21)</option>
      </select>
      <select id="veda">
        <option value="">All 5 Vedic Recensions</option>
        <option value="Rigveda">Rigveda</option>
        <option value="Shukla Yajurveda">Shukla Yajurveda</option>
        <option value="Krishna Yajurveda">Krishna Yajurveda</option>
        <option value="Samaveda">Samaveda</option>
        <option value="Atharvaveda">Atharvaveda</option>
      </select>
      <select id="status">
        <option value="">All Status</option>
        <option value="ready">Published in Reader Only</option>
        <option value="audio">Audio Tutorials Ready Only</option>
        <option value="female">Wife Lotus Voice Only (33)</option>
      </select>
    </div>

    <div id="grid" class="grid"></div>
  </div>
  <script>
    const BOOKS = {data_blob};
    const grid = document.getElementById('grid');
    const q = document.getElementById('q'), wing = document.getElementById('wing'), veda = document.getElementById('veda'), st = document.getElementById('status');
    function render() {{
      const qv = (q.value || '').toLowerCase().trim(), wv = wing.value, vv = veda.value, sv = st.value;
      const list = BOOKS.filter(b => {{
        if (wv && b.wing !== wv) return false;
        if (vv && b.veda !== vv) return false;
        if (sv === 'ready' && !b.ready) return false;
        if (sv === 'audio' && !(b.audio && b.audio.length)) return false;
        if (sv === 'female' && b.presenter !== 'lotus') return false;
        if (qv && !(b.short_en + ' ' + b.title_ta + ' ' + b.title_hi + ' ' + b.title_te + ' ' + b.focus + ' ' + b.veda).toLowerCase().includes(qv)) return false;
        return true;
      }});
      grid.innerHTML = list.map(b => `
        <div class="card">
          <img class="thumb" src="${{b.cover}}" alt="${{b.short_en}}" loading="lazy" />
          <div class="body">
            <div class="meta"><span>#${{String(b.seq).padStart(3,'0')}} · Book ${{b.key}}</span><span>${{b.veda}}</span></div>
            <div class="title">${{b.short_en}}</div>
            <div class="ta">${{b.title_ta}}</div>
            <div class="focus">${{b.focus}}</div>
            <div class="badges">
              <span class="b">${{b.wing_en}}</span>
              <span class="b ${{b.presenter==='lotus'?'fem':'male'}}">${{b.presenter==='lotus'?'Lotus #4 Voice':'Guru Male38 Voice'}}</span>
              ${{b.ready ? '<span class="b ok">49 Lessons Live</span>' : '<span class="b">Queued</span>'}}
              ${{b.has4l ? '<span class="b ok">4-Lang TA/EN/HI/TE</span>' : ''}}
              ${{(b.audio && b.audio.length) ? `<span class="b ok">Audio ${{b.audio.length}}/7</span>` : ''}}
            </div>
            ${{b.ready
              ? `<a class="btn" href="/reader/?book=book${{b.key}}&ch=1&view=web">Open Book ${{b.key}} in Web Reader →</a>`
              : `<span class="btn pending">Authoring in Progress (Wave ${{b.wave}})</span>`}}
            ${{(b.pdf_c || b.pdf_b) ? `<div class="pdf-row">${{b.pdf_c ? `<a class="pdf-btn" href="${{b.pdf_c}}" target="_blank" rel="noopener">Color PDF${{b.pages ? ' ('+b.pages+'p)' : ''}}</a>` : ''}}${{b.pdf_b ? `<a class="pdf-btn bw" href="${{b.pdf_b}}" target="_blank" rel="noopener">B&amp;W Print PDF</a>` : ''}}</div>` : ''}}
            ${{(b.audio && b.audio.length) ? `<details class="aud-box"><summary>Listen: ${{b.audio.length}}/7 Audio Tutorials (OmniVoice)</summary><div class="aud-list">${{b.audio.map(a => `<a href="${{a.u}}" target="_blank" rel="noopener">▶ Ch ${{a.ch}}: ${{a.t}}${{a.p==='lotus'?' (Lotus #4)':' (Guru)'}}</a>`).join('')}}</div></details>` : ''}}
          </div>
        </div>
      `).join('');
    }}
    [q, wing, veda, st].forEach(el => el.addEventListener('input', render));
    render();
  </script>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", default="", help="Comma-separated book keys (e.g. 301,302,...)")
    ap.add_argument("--skip-covers", action="store_true")
    ap.add_argument("--skip-site", action="store_true")
    ap.add_argument("--portal-only", action="store_true", help="Rebuild only /upanishads/index.html without validating or modifying catalog.json")
    args = ap.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    by_key = {b["key"]: b for b in manifest["books"]}
    all_ready = [b["key"] for b in manifest["books"] if (REPO / "data" / "books" / f"book{b['key']}.json").exists()]
    keys = [] if args.portal_only else ([k.strip() for k in args.keys.split(",") if k.strip()] if args.keys else all_ready)

    if keys:
        book_paths = [REPO / "data" / "books" / f"book{k}.json" for k in keys]
        run_cmd([PY, "scripts/validate_vwi_book.py", *[str(p) for p in book_paths]], "Validate Upanishad Books")

        meta_path = REPO / "data" / "book_covers_meta.json"
        covers_meta = json.loads(meta_path.read_text(encoding="utf-8"))
        raw_dir = REPO / "assets" / "covers" / "raw_nano3"
        raw_dir.mkdir(parents=True, exist_ok=True)
        for k in keys:
            sp = by_key[k]
            covers_meta[k] = {
                "key": k,
                "slug": sp["slug"],
                "title_en": sp["short_en"],
                "title_ta": sp["title_ta"].split("—")[0].strip(),
                "title_hi": sp["title_hi"].split("—")[0].strip(),
                "title_te": sp["title_te"].split("—")[0].strip(),
                "style_id": sp["style_id"],
                "style_name": sp["style_name"],
                "surface_tone": sp["surface_tone"],
                "nano3_prompt": sp["nano3_prompt"],
            }
            raw_p = raw_dir / f"book_{k}.jpg"
            if not raw_p.exists() or raw_p.stat().st_size < 20000:
                fb = REPO / "assets" / "chapters" / sp["cover_image"]
                if fb.exists():
                    raw_p.write_bytes(fb.read_bytes())
        meta_path.write_text(json.dumps(covers_meta, ensure_ascii=False, indent=2), encoding="utf-8")

        if not args.skip_covers:
            run_cmd([PY, "scripts/render_4lang_covers.py", "--keys", ",".join(keys)], "Render 4-Lang Upanishad Covers", check=False)

        now_rev = datetime.now(timezone.utc).strftime("%Y.%m.%d.01")
        cat_path = REPO / "data" / "catalog.json"
        cat = json.loads(cat_path.read_text(encoding="utf-8"))
        existing_by_k = {str(b.get("key")): b for b in cat["books"]}

        new_cat, new_lib = [], []
        for k in keys:
            sp = by_key[k]
            prev = existing_by_k.get(k, {})
            new_cat.append({
                "key": k,
                "portal": "university",
                "tier": sp["tier"],
                "tier_ta": sp["tier_ta"],
                "series": sp["series_en"],
                "series_id": sp["series_id"],
                "series_num": sp["series_num"],
                "is_vedic": True,
                "is_upanishad": True,
                "veda": sp["veda"],
                "wing": sp["wing"],
                "title_ta": sp["title_ta"],
                "title_en": sp["title_en"],
                "title_hi": sp["title_hi"],
                "title_te": sp["title_te"],
                "chapters": 7,
                "lessons": 49,
                "has_json": True,
                "cover_thumb": f"assets/covers/en/book_{k}_en.jpg" if (REPO / f"assets/covers/en/book_{k}_en.jpg").exists() else sp["cover_image"],
                "pages_color": prev.get("pages_color", 0),
                "pdf_color": prev.get("pdf_color", ""),
                "pdf_bw": prev.get("pdf_bw", ""),
                "color_pdf_url": prev.get("color_pdf_url", ""),
                "bw_pdf_url": prev.get("bw_pdf_url", ""),
                "sources_line": sp["sources_line"],
                "chapters_count": 7,
                "lessons_count": 49,
                "web_json": f"books/book{k}.json",
                "revision": now_rev,
                "slug": sp["slug"],
            })
            new_lib.append({
                "key": k,
                "slug": sp["slug"],
                "series": sp["series_en"],
                "series_id": sp["series_id"],
                "series_num": sp["series_num"],
                "is_vedic": True,
                "title_en": sp["short_en"],
                "desc_en": sp["subtitle_en"],
                "title_ta": sp["title_ta"],
                "title_hi": sp["title_hi"],
                "title_te": sp["title_te"],
                "tier": sp["tier"],
                "cert": "mastery",
                "level": 7,
                "rank_en": "Upanishad Acharya",
                "rank_ta": "உபநிடத ஆச்சாரியார்",
                "ribbon": f"Upanishad #{sp['upanishad_seq']:03d}",
                "chapters": 7,
                "cov": {
                    "en": f"assets/covers/en/book_{k}_en.jpg?v=16.0",
                    "ta": f"assets/covers/ta/book_{k}_ta.jpg?v=16.0",
                    "hi": f"assets/covers/hi/book_{k}_hi.jpg?v=16.0",
                    "te": f"assets/covers/te/book_{k}_te.jpg?v=16.0",
                },
            })

        cat["books"] = upsert_by_key(cat["books"], new_cat, "key")
        cat["total_books"] = len(cat["books"])
        cat["total_chapters"] = sum(int(b.get("chapters", 7)) for b in cat["books"])
        cat["total_lessons"] = sum(int(b.get("lessons", 49)) for b in cat["books"])
        cat["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=2), encoding="utf-8")

        lib_path = REPO / "data" / "library_index.json"
        lib = upsert_by_key(json.loads(lib_path.read_text(encoding="utf-8")), new_lib, "key")
        lib_path.write_text(json.dumps(lib, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")
        print(f"[OK] Registered {len(keys)} Upanishad books -> catalog={cat['total_books']}, library_index={len(lib)}")

    # Always refresh /upanishads/index.html portal
    cat_latest = json.loads((REPO / "data" / "catalog.json").read_text(encoding="utf-8"))
    cat_by_k = {str(b.get("key")): b for b in cat_latest.get("books", [])}
    tut_path = REPO / "data" / "upanishads_tutorials_manifest.json"
    tut_by_k = json.loads(tut_path.read_text(encoding="utf-8")).get("by_book", {}) if tut_path.exists() else {}
    portal_dir = REPO / "upanishads"
    portal_dir.mkdir(parents=True, exist_ok=True)
    (portal_dir / "index.html").write_text(build_upanishads_portal_html(manifest, set(all_ready), cat_by_k, tut_by_k), encoding="utf-8")
    print(f"[OK] Built /upanishads/index.html ({len(all_ready)}/200 books live in Web Reader, {sum(len(v) for v in tut_by_k.values())} audio tutorials)")

    if keys and not args.skip_site:
        run_cmd([PY, "scripts/build_academy_site.py"], "Build Academy Site HTML", check=False)


if __name__ == "__main__":
    main()
