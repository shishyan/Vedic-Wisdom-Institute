#!/usr/bin/env python3
"""
Guru Kula Desam (https://gurukuladesam.org)
Merge Compiled NotebookLM Knowledge Brains -> 18-Guru Council Shards + Unique Collection Pages

Actions:
  Action A — Feed into Our 18 Gurus:
    - Reads compiled notebook_<sha12>.json files (local folder or synced from
      gdrive:GuruKulaDesam/AI_Gurus_Vault/notebooks/).
    - Builds compact searchable Notebook Index shards at:
        data/gurus/notebooks/<guru_id>_notebooks.json
      with HARD < 300 KB per-file enforcement (auto-compacts & splits into _p2.json if needed)
      so GitHub Pages stays ultra-fast.
    - Registers all shards & collections in data/gurus/registry.json under `notebookCollections`
      (and per-Guru `notebookShards`) so kulaguru-orchestrator.js and /gurus/ can immediately
      query and cite them.

  Action B — Build Dedicated Pages ONLY for Unique Content:
    - Compares every Notebook collection against existing site directories:
        books/, courses/, boards/, levels/, videos/, audio/
      (plus data/ catalogs).
    - Overlapping / already-covered collections are STILL indexed for the 18 Gurus (Action A),
      but NEVER generate duplicate web pages.
    - Unique collections NOT present on gurukuladesam.org get:
        * notebooks/index.html                     (Master Unique Notebooks Library — v22.0 shell)
        * notebooks/<collection-slug>/index.html   (Interactive Notebook Study Page with Summaries,
                                                    Page-Cited Passages, Formulas, Study Q&A,
                                                    Audio Briefing Script, and live
                                                    "Ask <Assigned Rishi/Matha> About This Notebook ->"
                                                    wired to GKD_BOARDS_GURU.openDirectGuru!)

Supports --dry-run and --sample-test for zero-risk verification.
"""

from __future__ import annotations

import argparse
import hashlib
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

FORBIDDEN_HDD_PREFIXES = ("/media/shishyan/Shishyan", "/dev/sda3")
DEFAULT_SITE_ROOT = "/home/shishyan/GitHub/GuruKulaDesam-University"
DEFAULT_REMOTE_NOTEBOOKS = "gdrive:GuruKulaDesam/AI_Gurus_Vault/notebooks"
EXISTING_SITE_DIRS = ("books", "courses", "boards", "levels", "videos", "audio")

STOPWORDS = {
    "the", "and", "for", "with", "from", "book", "books", "course", "courses", "class",
    "grade", "volume", "vol", "part", "edition", "pdf", "series", "guide", "study",
    "guru", "kula", "desam", "vedic", "wisdom", "institute", "collection", "archive",
}

# Known board/textbook patterns already live under /boards/
BOARD_OVERLAP_RE = re.compile(
    r"\b(?:ncert|cbse|samacheer|tnscert|icse|isc|cisce|nios)\b.*\b(?:class|grade|std)\s*[0-9]{1,2}\b|"
    r"\b(?:class|grade|std)\s*[0-9]{1,2}\b.*\b(?:ncert|cbse|samacheer|tnscert|icse|isc|nios)\b",
    re.IGNORECASE,
)


def assert_no_hdd_path(path_str: str, label: str = "path") -> None:
    if not path_str:
        return
    norm = os.path.abspath(os.path.expanduser(path_str))
    for bad in FORBIDDEN_HDD_PREFIXES:
        if norm.startswith(bad) or bad in path_str:
            raise ValueError(f"FORBIDDEN HDD path detected for {label}: {path_str}")


def slugify(text: str, max_len: int = 64) -> str:
    norm = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii")
    slug = re.sub(r"[^a-zA-Z0-9]+", "-", norm.lower()).strip("-")
    if not slug:
        slug = "collection-" + hashlib.sha1((text or "x").encode("utf-8")).hexdigest()[:8]
    return slug[:max_len].strip("-")


def token_set(text: str) -> Set[str]:
    norm = unicodedata.normalize("NFKD", text or "").encode("ascii", "ignore").decode("ascii").lower()
    toks = re.findall(r"[a-z0-9]{3,}", norm)
    return {t for t in toks if t not in STOPWORDS}


def esc(text: Any) -> str:
    return html.escape(str(text or ""), quote=True)


# =============================================================================
# Load Registry & Notebook JSONs
# =============================================================================
def load_registry(site_root: Path) -> Dict[str, Any]:
    reg_path = site_root / "data" / "gurus" / "registry.json"
    if not reg_path.exists():
        raise FileNotFoundError(f"Missing Guru registry: {reg_path}")
    return json.loads(reg_path.read_text(encoding="utf-8"))


def pull_notebooks_from_gdrive(remote_src: str, local_dir: Path) -> None:
    assert_no_hdd_path(str(local_dir), "notebooks-dir")
    local_dir.mkdir(parents=True, exist_ok=True)
    cmd = [
        "rclone", "copy",
        remote_src, str(local_dir),
        "--include", "notebook_*.json",
        "--transfers", "12",
        "--checkers", "16",
    ]
    print(f"[SYNC] Pulling compiled notebooks: {' '.join(cmd)}", flush=True)
    res = subprocess.run(cmd, capture_output=True, text=True, check=False)
    if res.returncode != 0:
        raise RuntimeError(f"rclone copy failed ({res.returncode}): {res.stderr[-300:]}")


def load_compiled_notebooks(notebooks_dir: Path) -> List[Dict[str, Any]]:
    assert_no_hdd_path(str(notebooks_dir), "notebooks-dir")
    if not notebooks_dir.exists():
        raise FileNotFoundError(f"Notebooks directory does not exist: {notebooks_dir}")
    notebooks: List[Dict[str, Any]] = []
    seen_ids: Set[str] = set()
    for p in sorted(notebooks_dir.rglob("notebook_*.json")):
        try:
            obj = json.loads(p.read_text(encoding="utf-8"))
            if not isinstance(obj, dict):
                continue
            nid = str(obj.get("notebookId") or p.stem)
            if nid in seen_ids:
                continue
            seen_ids.add(nid)
            notebooks.append(obj)
        except Exception as exc:
            print(f"[WARN] Skipping invalid notebook JSON {p}: {exc}", flush=True)
    return notebooks


# =============================================================================
# Existing Site Coverage Scanner (Uniqueness Deduplication)
# =============================================================================
def scan_existing_site_coverage(site_root: Path) -> Dict[str, Any]:
    """
    Scan books/, courses/, boards/, levels/, videos/, audio/ and data/*.json
    to build an index of existing slugs and normalized title token sets.
    """
    existing_slugs: Dict[str, str] = {}
    existing_title_tokens: List[Tuple[str, str, Set[str]]] = []

    for section in EXISTING_SITE_DIRS:
        sec_dir = site_root / section
        if not sec_dir.exists():
            continue
        for child in sec_dir.iterdir():
            if child.is_dir():
                sl = slugify(child.name)
                existing_slugs[sl] = f"{section}/{child.name}/"
                toks = token_set(child.name.replace("-", " ").replace("_", " "))
                if toks:
                    existing_title_tokens.append((f"{section}/{child.name}/", child.name, toks))
                idx_html = child / "index.html"
                if idx_html.exists():
                    try:
                        head_chunk = idx_html.read_text(encoding="utf-8", errors="ignore")[:3000]
                        m = re.search(r"<title>(.*?)</title>", head_chunk, re.IGNORECASE | re.DOTALL)
                        if m:
                            title_txt = re.sub(r"\s*\|.*$", "", m.group(1)).strip()
                            tt = token_set(title_txt)
                            if len(tt) >= 2:
                                existing_title_tokens.append((f"{section}/{child.name}/", title_txt, tt))
                    except Exception:
                        pass

    # Also scan lightweight JSON catalogs in data/ (if present) for titles/slugs
    data_dir = site_root / "data"
    if data_dir.exists():
        for jf in data_dir.glob("*.json"):
            if jf.stat().st_size > 8 * 1024 * 1024:
                continue
            try:
                raw = json.loads(jf.read_text(encoding="utf-8"))
                _harvest_catalog_titles(raw, jf.name, existing_slugs, existing_title_tokens)
            except Exception:
                pass

    return {
        "slugs": existing_slugs,
        "titleTokens": existing_title_tokens,
    }


def _harvest_catalog_titles(
    obj: Any,
    source_label: str,
    existing_slugs: Dict[str, str],
    existing_title_tokens: List[Tuple[str, str, Set[str]]],
    depth: int = 0,
) -> None:
    if depth > 4:
        return
    if isinstance(obj, dict):
        slug = obj.get("slug") or obj.get("id")
        title = obj.get("title") or obj.get("titleEn") or obj.get("nameEn") or obj.get("name")
        if isinstance(slug, str) and len(slug) >= 4:
            existing_slugs.setdefault(slugify(slug), f"data/{source_label}")
        if isinstance(title, str) and len(title) >= 6:
            tt = token_set(title)
            if len(tt) >= 2:
                existing_title_tokens.append((f"data/{source_label}", title, tt))
        for k, v in obj.items():
            if k in ("books", "courses", "items", "series", "albums", "levels", "boards", "subjects", "chapters"):
                _harvest_catalog_titles(v, source_label, existing_slugs, existing_title_tokens, depth + 1)
    elif isinstance(obj, list):
        for item in obj[:500]:
            _harvest_catalog_titles(item, source_label, existing_slugs, existing_title_tokens, depth + 1)


def check_collection_uniqueness(
    col_slug: str,
    col_title: str,
    col_notebooks: List[Dict[str, Any]],
    site_coverage: Dict[str, Any],
) -> Tuple[bool, str]:
    """
    Returns (is_unique, reason).
    Checks:
      1. Explicit `isUniqueCollection == False` across all notebooks in collection.
      2. Board-book textbook overlap pattern (already live in /boards/).
      3. Direct slug collision with books/, courses/, boards/, levels/, videos/, audio/.
      4. High token Jaccard overlap (>= 0.72 with >= 2 shared tokens) against existing titles.
    """
    if all(nb.get("isUniqueCollection") is False for nb in col_notebooks):
        return False, "manifest marked isUniqueCollection=false"

    combined_probe = col_title + " " + " ".join(nb.get("title", "") for nb in col_notebooks[:3])
    if BOARD_OVERLAP_RE.search(combined_probe):
        return False, "already covered in /boards/ (Indian school board textbook)"

    slugs_map: Dict[str, str] = site_coverage["slugs"]
    if col_slug in slugs_map:
        return False, f"slug collision with existing site route ({slugs_map[col_slug]})"

    col_toks = token_set(col_title)
    if len(col_toks) >= 2:
        for route, existing_title, ex_toks in site_coverage["titleTokens"]:
            if len(ex_toks) < 2:
                continue
            inter = col_toks & ex_toks
            if len(inter) < 2:
                continue
            union = col_toks | ex_toks
            jaccard = len(inter) / max(1, len(union))
            containment = len(inter) / min(len(col_toks), len(ex_toks))
            if jaccard >= 0.72 or (containment >= 0.90 and len(inter) >= 3):
                return False, f"overlaps existing content '{existing_title}' ({route})"

    return True, "unique collection not present on gurukuladesam.org"


# =============================================================================
# Action A: Build Compact < 300 KB Guru Notebook Index Shards
# =============================================================================
def compact_notebook_for_guru_shard(
    nb: Dict[str, Any],
    page_url: Optional[str],
    tightness: int = 0,
) -> Dict[str, Any]:
    """
    Convert a full NotebookLM JSON into a fast searchable Guru index entry.
    `tightness` 0 = standard, 1 = tighter, 2 = ultra-compact (used automatically if near 300 KB).
    """
    sum_lim = [420, 260, 160][min(2, tightness)]
    pass_cnt = [5, 3, 2][min(2, tightness)]
    pass_lim = [240, 150, 100][min(2, tightness)]
    qa_cnt = [4, 2, 1][min(2, tightness)]
    form_cnt = [5, 3, 2][min(2, tightness)]
    out_cnt = [8, 5, 3][min(2, tightness)]

    return {
        "notebookId": nb.get("notebookId"),
        "title": str(nb.get("title") or "")[:140],
        "collectionSlug": nb.get("collectionSlug"),
        "collectionTitle": str(nb.get("collectionTitle") or "")[:100],
        "domain": nb.get("domain"),
        "language": nb.get("language", "en"),
        "pageCount": int(nb.get("pageCount") or 0),
        "pageUrl": page_url,
        "keywords": (nb.get("keywords") or [])[:10],
        "executiveSummary": str(nb.get("executiveSummary") or "")[:sum_lim],
        "outline": [
            {
                "h": str(c.get("heading") or "")[:80],
                "p": f"{c.get('startPage', 1)}-{c.get('endPage', 1)}",
            }
            for c in (nb.get("chapterOutline") or [])[:out_cnt]
        ],
        "citedPassages": [
            {
                "id": p.get("citationId", ""),
                "p": int(p.get("page") or 1),
                "s": str(p.get("section") or "")[:60],
                "t": str(p.get("excerpt") or "")[:pass_lim],
            }
            for p in (nb.get("citedPassages") or [])[:pass_cnt]
        ],
        "formulas": [
            {"term": str(f.get("term") or "")[:40], "expr": str(f.get("expression") or "")[:110], "p": int(f.get("page") or 1)}
            for f in (nb.get("keyFormulasAndDefinitions") or [])[:form_cnt]
        ],
        "qa": [
            {"q": str(q.get("question") or "")[:140], "a": str(q.get("answer") or "")[:220], "p": int(q.get("page") or 1)}
            for q in (nb.get("studyGuideQA") or [])[:qa_cnt]
        ],
        "misconceptions": [
            {"c": str(m.get("clarification") or "")[:160], "p": int(m.get("page") or 1)}
            for m in (nb.get("misconceptions") or [])[:2]
        ],
    }


def build_guru_notebook_shards(
    notebooks: List[Dict[str, Any]],
    guru_map: Dict[str, Dict[str, Any]],
    unique_collection_urls: Dict[str, str],
    max_shard_bytes: int,
) -> Tuple[Dict[str, Dict[str, Any]], Dict[str, List[str]]]:
    """
    Pack notebooks per Guru into JSON shards strictly < max_shard_bytes (default 290 KB < 300 KB).
    Returns:
      - shard_files_payload: { "data/gurus/notebooks/<filename>.json": payload_dict }
      - guru_to_shards:      { guru_id: ["data/gurus/notebooks/<filename>.json", ...] }
    """
    by_guru: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for nb in notebooks:
        gid = nb.get("guruId") if nb.get("guruId") in guru_map else "rishi-vasishtar"
        by_guru[gid].append(nb)

    shard_files_payload: Dict[str, Dict[str, Any]] = {}
    guru_to_shards: Dict[str, List[str]] = {}
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    for gid in sorted(by_guru.keys()):
        guru = guru_map[gid]
        items = sorted(by_guru[gid], key=lambda x: (x.get("collectionSlug", ""), x.get("title", "")))
        name_obj = guru.get("name") or {}
        guru_name_en = name_obj.get("en") if isinstance(name_obj, dict) else str(name_obj or gid)

        # Choose tightness dynamically based on notebook count for this Guru
        tightness = 0 if len(items) <= 45 else (1 if len(items) <= 120 else 2)

        parts: List[List[Dict[str, Any]]] = []
        current_part: List[Dict[str, Any]] = []
        header_overhead = 512

        def serialized_size(entries: List[Dict[str, Any]]) -> int:
            payload = {
                "version": "1.0.0",
                "generatedAt": generated_at,
                "guruId": gid,
                "guruNameEn": guru_name_en,
                "mindType": guru.get("mindType", "intelligent"),
                "part": 1,
                "totalParts": 1,
                "notebookCount": len(entries),
                "notebooks": entries,
            }
            return len(json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))

        for nb in items:
            cslug = nb.get("collectionSlug", "")
            page_url = unique_collection_urls.get(cslug)
            entry = compact_notebook_for_guru_shard(nb, page_url, tightness=tightness)
            candidate = current_part + [entry]
            if serialized_size(candidate) + header_overhead > max_shard_bytes and current_part:
                parts.append(current_part)
                current_part = [entry]
            else:
                # Even a single oversized entry gets ultra-compacted
                if serialized_size(candidate) + header_overhead > max_shard_bytes:
                    entry = compact_notebook_for_guru_shard(nb, page_url, tightness=2)
                current_part.append(entry)
        if current_part:
            parts.append(current_part)

        guru_shards: List[str] = []
        total_parts = len(parts)
        for p_idx, part_entries in enumerate(parts, 1):
            fname = f"{gid}_notebooks.json" if p_idx == 1 else f"{gid}_notebooks_p{p_idx}.json"
            rel_path = f"data/gurus/notebooks/{fname}"
            payload = {
                "version": "1.0.0",
                "generatedAt": generated_at,
                "guruId": gid,
                "guruNameEn": guru_name_en,
                "mindType": guru.get("mindType", "intelligent"),
                "part": p_idx,
                "totalParts": total_parts,
                "notebookCount": len(part_entries),
                "notebooks": part_entries,
            }
            byte_len = len(json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
            if byte_len > 300 * 1024:
                raise RuntimeError(f"Shard {rel_path} exceeded 300 KB hard limit ({byte_len} bytes)!")
            shard_files_payload[rel_path] = payload
            guru_shards.append(rel_path)

        guru_to_shards[gid] = guru_shards

    return shard_files_payload, guru_to_shards


# =============================================================================
# Action B: Extract Live v22.0 Header/Footer & Render Unique Notebook Pages
# =============================================================================
def extract_v22_chrome(site_root: Path) -> Tuple[str, str, str]:
    """
    Extract exact v22.0 <head> font/prefs block, <header class="vwa-header no-print">...</header>,
    and <footer class="vwa-footer no-print">...</footer> from boards/index.html so generated
    /notebooks/ pages match gurukuladesam.org pixel-for-pixel!
    """
    ref_page = site_root / "boards" / "index.html"
    if not ref_page.exists():
        ref_page = site_root / "books" / "index.html"
    if ref_page.exists():
        raw = ref_page.read_text(encoding="utf-8", errors="ignore")
        h_m = re.search(r"(<header class=\"vwa-header no-print\">.*?</header>)", raw, re.DOTALL)
        f_m = re.search(r"(<footer class=\"vwa-footer no-print\">.*?</footer>)", raw, re.DOTALL)
        if h_m and f_m:
            # Clear any existing 'active' class on nav triggers
            header_html = re.sub(r'class="vwa-mega-trigger active"', 'class="vwa-mega-trigger"', h_m.group(1))
            footer_html = f_m.group(1)
            return "v22.0", header_html, footer_html

    # Minimal fallback if reference HTML not found
    fallback_header = (
        '<header class="vwa-header no-print"><div class="vwa-header-inner">'
        '<a class="vwa-brand" href="../"><img src="../assets/logo.png" alt="Guru Kula Desam">'
        '<div><div class="vwa-brand-name">GURU KULA DESAM</div>'
        '<div class="vwa-brand-sub">Duty. Dignity. Discipline. Divinity.</div></div></a>'
        '<nav class="vwa-nav"><a href="../boards/">School</a><a href="../books/">Library</a>'
        '<a href="../notebooks/" class="active">Notebooks</a></nav></div></header>'
    )
    fallback_footer = (
        '<footer class="vwa-footer no-print"><div class="vwa-container">'
        '<div class="vwa-footer-bottom"><span>☸ © Guru Kula Desam — Duty. Dignity. Discipline. Divinity.</span></div>'
        '</div></footer>'
    )
    return "v22.0-fallback", fallback_header, fallback_footer


def rewrite_relative_paths(html_snippet: str, depth: int) -> str:
    """Reference boards/index.html is at depth=1 (uses '../'). Rewrite cleanly for depth=2 ('../../')."""
    if depth == 1:
        return html_snippet
    prefix = "../" * depth
    out = re.sub(r'(href|src)="\.\./', rf'\1="{prefix}', html_snippet)
    return out


def wrap_v22_page(
    *,
    title: str,
    description: str,
    depth: int,
    header_depth1: str,
    footer_depth1: str,
    main_html: str,
    extra_css: str = "",
    extra_scripts: str = "",
) -> str:
    root_rel = "../" * depth
    vwa_root_js = root_rel.rstrip("/") or "."
    header_html = rewrite_relative_paths(header_depth1, depth)
    footer_html = rewrite_relative_paths(footer_depth1, depth)

    return f"""<!DOCTYPE html>
<html lang="en" data-lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(title)} | Guru Kula Desam — Duty. Dignity. Discipline. Divinity.</title>
  <meta name="description" content="{esc(description)}">
  <link rel="icon" type="image/png" href="{root_rel}assets/logo.png">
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
  <link rel="stylesheet" href="{root_rel}assets/css/editorial.css?v=22.0">
  <style>
    .gkd-nb-grid {{ display:grid; grid-template-columns:repeat(auto-fill, minmax(310px, 1fr)); gap:20px; margin-top:22px; }}
    .gkd-nb-card {{ background:var(--surface,#fff); border:1px solid var(--border,#e2e8f0); border-radius:16px; padding:22px; display:flex; flex-direction:column; gap:12px; transition:transform .16s ease, box-shadow .16s ease; }}
    .gkd-nb-card:hover {{ transform:translateY(-2px); box-shadow:0 12px 28px rgba(15,23,42,.08); }}
    .gkd-nb-pill {{ display:inline-flex; align-items:center; gap:6px; padding:4px 10px; border-radius:999px; font-size:.74rem; font-weight:700; }}
    .gkd-nb-pill.intelligent {{ background:#EEF2FF; color:#3730A3; border:1px solid #C7D2FE; }}
    .gkd-nb-pill.emotional {{ background:#FDF2F8; color:#9D174D; border:1px solid #FBCFE8; }}
    .gkd-nb-pill.neutral {{ background:#F1F5F9; color:#334155; border:1px solid #CBD5E1; }}
    .gkd-nb-citation {{ background:#F8FAFC; border-left:3px solid #0F766E; border-radius:0 12px 12px 0; padding:14px 16px; margin-bottom:12px; }}
    .gkd-nb-cite-badge {{ display:inline-block; background:#0F766E; color:#fff; font-size:.72rem; font-weight:800; padding:2px 8px; border-radius:999px; margin-right:8px; }}
    .gkd-nb-qa details {{ background:#fff; border:1px solid var(--border,#e2e8f0); border-radius:12px; padding:14px 16px; margin-bottom:10px; }}
    .gkd-nb-qa summary {{ cursor:pointer; font-weight:700; color:#0F172A; list-style:none; }}
    .gkd-nb-qa summary::before {{ content:"▸ "; color:#0F766E; }}
    .gkd-nb-qa details[open] summary::before {{ content:"▾ "; }}
    .gkd-nb-audio-box {{ background:linear-gradient(135deg,#0F172A 0%,#1E293B 100%); color:#F8FAFC; border-radius:16px; padding:20px 22px; }}
    .gkd-nb-filter-bar {{ display:flex; gap:10px; flex-wrap:wrap; align-items:center; margin-top:18px; }}
    .gkd-nb-search {{ flex:1; min-width:240px; padding:11px 15px; border-radius:12px; border:1px solid var(--border,#cbd5e1); font-size:.95rem; background:#fff; }}
    .gkd-nb-chip {{ padding:8px 14px; border-radius:999px; border:1px solid var(--border,#cbd5e1); background:#fff; cursor:pointer; font-weight:700; font-size:.82rem; color:#334155; }}
    .gkd-nb-chip.active {{ background:#0F766E; color:#fff; border-color:#0F766E; }}
    .gkd-nb-source-block {{ border:1px solid var(--border,#e2e8f0); border-radius:18px; padding:24px; background:#fff; margin-bottom:24px; }}
    {extra_css}
  </style>
</head>
<body class="vwa-site">
  {header_html}
  <main style="flex:1;">
    {main_html}
  </main>
  {footer_html}
  <script>window.VWA_ROOT = "{vwa_root_js}";</script>
  <script src="{root_rel}assets/js/editorial.js?v=22.0"></script>
  <script src="{root_rel}assets/js/guru-tools.js?v=1.0"></script>
  <script src="{root_rel}assets/js/kulaguru-orchestrator.js?v=1.0"></script>
  <script src="{root_rel}assets/js/boards-guru-classroom.js?v=1.0"></script>
  {extra_scripts}
</body>
</html>
"""


def render_collection_page(
    col: Dict[str, Any],
    notebooks: List[Dict[str, Any]],
    guru_map: Dict[str, Dict[str, Any]],
    header_depth1: str,
    footer_depth1: str,
) -> str:
    gid = col["primaryGuruId"]
    guru = guru_map.get(gid) or {}
    gname_obj = guru.get("name") or {}
    guru_name_en = gname_obj.get("en") if isinstance(gname_obj, dict) else (col.get("primaryGuruNameEn") or gid)
    guru_name_ta = gname_obj.get("ta") if isinstance(gname_obj, dict) else ""
    mind_type = col.get("mindType") or guru.get("mindType") or "intelligent"
    mind_badge = "🪷 Emotional Mind · Annai Matha" if mind_type == "emotional" else "🧠 Intelligent Mind · Maharishi"
    total_pages = sum(int(n.get("pageCount") or 0) for n in notebooks)
    total_passages = sum(len(n.get("citedPassages") or []) for n in notebooks)
    langs = sorted({n.get("language", "en").upper() for n in notebooks})

    # Render each source notebook card (cap HTML display to top 25 notebooks per page to keep pages crisp)
    source_blocks: List[str] = []
    for idx, nb in enumerate(notebooks[:25], 1):
        nb_id = nb.get("notebookId", f"nb_{idx}")
        nb_title = nb.get("title", "Study Document")
        nb_summary = nb.get("executiveSummary", "")
        nb_pages = int(nb.get("pageCount") or 0)
        nb_lang = str(nb.get("language") or "en").upper()

        outline_li = "".join(
            f'<li style="margin-bottom:6px;"><strong>{esc(ch.get("heading"))}</strong> '
            f'<span class="gkd-nb-pill neutral" style="margin-left:6px;">pp. {esc(ch.get("startPage"))}–{esc(ch.get("endPage"))}</span>'
            + (
                f'<div style="color:#475569;font-size:.88rem;margin-top:3px;">{esc(" ".join((ch.get("keyPoints") or [])[:2]))}</div>'
                if ch.get("keyPoints") else ""
            )
            + "</li>"
            for ch in (nb.get("chapterOutline") or [])[:10]
        )

        passages_html = "".join(
            f'<div class="gkd-nb-citation">'
            f'<div style="margin-bottom:6px;">'
            f'<span class="gkd-nb-cite-badge">{esc(p.get("citationId", "P"))} · p. {esc(p.get("page", 1))}</span>'
            f'<strong style="font-size:.86rem;color:#0F172A;">{esc(p.get("section", "Source Passage"))}</strong>'
            f'</div>'
            f'<p style="margin:0;color:#334155;line-height:1.62;font-size:.93rem;">{esc(p.get("excerpt"))}</p>'
            f'</div>'
            for p in (nb.get("citedPassages") or [])[:8]
        )

        formulas_html = ""
        if nb.get("keyFormulasAndDefinitions"):
            rows = "".join(
                f'<tr><td style="padding:8px 10px;border-bottom:1px solid #e2e8f0;font-weight:700;">{esc(f.get("term"))}</td>'
                f'<td style="padding:8px 10px;border-bottom:1px solid #e2e8f0;font-family:monospace;">{esc(f.get("expression"))}</td>'
                f'<td style="padding:8px 10px;border-bottom:1px solid #e2e8f0;white-space:nowrap;">p. {esc(f.get("page", 1))}</td></tr>'
                for f in nb["keyFormulasAndDefinitions"][:8]
            )
            formulas_html = (
                '<div style="margin-top:18px;"><h3 style="margin:0 0 10px;font-size:1.02rem;">Key Formulas &amp; Principles</h3>'
                '<div style="overflow-x:auto;"><table style="width:100%;border-collapse:collapse;font-size:.9rem;">'
                '<thead><tr style="background:#F8FAFC;text-align:left;"><th style="padding:8px 10px;">Term</th>'
                '<th style="padding:8px 10px;">Expression / Statement</th><th style="padding:8px 10px;">Page</th></tr></thead>'
                f'<tbody>{rows}</tbody></table></div></div>'
            )

        glossary_html = ""
        if nb.get("glossary"):
            g_items = "".join(
                f'<div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:10px;padding:10px 12px;">'
                f'<div style="font-weight:700;color:#0F172A;font-size:.9rem;">{esc(g.get("term"))} '
                f'<span style="color:#0F766E;font-size:.76rem;">[p. {esc(g.get("page", 1))}]</span></div>'
                f'<div style="color:#475569;font-size:.86rem;margin-top:4px;line-height:1.5;">{esc(g.get("definition"))}</div>'
                f'</div>'
                for g in nb["glossary"][:8]
            )
            glossary_html = (
                '<div style="margin-top:18px;"><h3 style="margin:0 0 10px;font-size:1.02rem;">Core Glossary</h3>'
                f'<div style="display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:10px;">{g_items}</div></div>'
            )

        qa_html = "".join(
            f'<details><summary>{esc(q.get("question"))} '
            f'<span style="color:#0F766E;font-size:.78rem;margin-left:6px;">[p. {esc(q.get("page", 1))}]</span></summary>'
            f'<p style="margin:10px 0 0;color:#334155;line-height:1.6;">{esc(q.get("answer"))}</p></details>'
            for q in (nb.get("studyGuideQA") or [])[:8]
        )

        misc_html = ""
        if nb.get("misconceptions"):
            m_items = "".join(
                f'<li style="margin-bottom:6px;"><strong>p. {esc(m.get("page", 1))}:</strong> {esc(m.get("clarification"))}</li>'
                for m in nb["misconceptions"][:4]
            )
            misc_html = (
                '<div style="margin-top:16px;background:#FFFBEB;border:1px solid #FDE68A;border-radius:12px;padding:14px 16px;">'
                '<div style="font-weight:800;color:#92400E;font-size:.88rem;margin-bottom:6px;">⚠ Clarifications &amp; Common Traps</div>'
                f'<ul style="margin:0;padding-left:18px;color:#78350F;font-size:.9rem;line-height:1.55;">{m_items}</ul></div>'
            )

        audio_obj = nb.get("audioOverviewScript") or {}
        audio_text = audio_obj.get("script") if isinstance(audio_obj, dict) else str(audio_obj or "")
        audio_sec = int(audio_obj.get("durationEstimateSec") or 120) if isinstance(audio_obj, dict) else 120

        source_blocks.append(f"""
        <article class="gkd-nb-source-block" id="nb-{esc(nb_id)}">
          <div style="display:flex;justify-content:space-between;align-items:flex-start;gap:14px;flex-wrap:wrap;margin-bottom:14px;">
            <div>
              <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:8px;">
                <span class="gkd-nb-pill neutral">Source {idx}</span>
                <span class="gkd-nb-pill neutral">{nb_pages} Pages</span>
                <span class="gkd-nb-pill neutral">{esc(nb_lang)}</span>
                <span class="gkd-nb-pill {esc(mind_type)}">{esc(guru_name_en)}</span>
              </div>
              <h2 style="margin:0;font-family:var(--font-display);font-size:1.35rem;color:#0F172A;">{esc(nb_title)}</h2>
            </div>
            <button type="button" class="vwa-btn vwa-btn-crimson vwa-btn-sm gkd-ask-notebook-guru"
              data-guru-id="{esc(gid)}"
              data-notebook-id="{esc(nb_id)}"
              data-notebook-title="{esc(nb_title)}"
              data-collection-title="{esc(col['collectionTitle'])}">
              Ask {esc(guru_name_en)} About This Source →
            </button>
          </div>

          <p style="margin:0 0 18px;color:#334155;line-height:1.68;font-size:.97rem;">{esc(nb_summary)}</p>

          {f'<div style="margin-bottom:18px;"><h3 style="margin:0 0 10px;font-size:1.02rem;">Chapter Outline</h3><ul style="margin:0;padding-left:20px;line-height:1.55;">{outline_li}</ul></div>' if outline_li else ''}

          {f'<div style="margin-bottom:18px;"><h3 style="margin:0 0 10px;font-size:1.02rem;">Page-Cited Key Passages</h3>{passages_html}</div>' if passages_html else ''}

          {formulas_html}
          {glossary_html}

          {f'<div class="gkd-nb-qa" style="margin-top:18px;"><h3 style="margin:0 0 10px;font-size:1.02rem;">Interactive Study Guide Q&amp;A</h3>{qa_html}</div>' if qa_html else ''}

          {misc_html}

          {f'''<div class="gkd-nb-audio-box" style="margin-top:18px;">
            <div style="display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;margin-bottom:8px;">
              <div>
                <div style="font-size:.74rem;letter-spacing:.06em;text-transform:uppercase;color:#E8C266;font-weight:800;">
                  🎧 ~{max(1, audio_sec // 60)}-Minute Guru Audio Overview Script
                </div>
                <div style="font-weight:700;font-size:.98rem;">Briefing by {esc(guru_name_en)}</div>
              </div>
              <button type="button" class="vwa-btn vwa-btn-outline vwa-btn-sm gkd-speak-brief"
                style="color:#fff;border-color:rgba(255,255,255,.35);"
                data-script-id="script-{esc(nb_id)}">
                ▶ Listen (Browser Preview)
              </button>
            </div>
            <p id="script-{esc(nb_id)}" style="margin:0;color:#CBD5E1;line-height:1.65;font-size:.9rem;">{esc(audio_text)}</p>
          </div>''' if audio_text else ''}
        </article>
        """)

    extra_note = ""
    if len(notebooks) > 25:
        extra_note = (
            f'<div class="vwa-card" style="padding:18px;text-align:center;color:#475569;">'
            f'Showing top 25 source notebooks on this page. All <strong>{len(notebooks)}</strong> notebooks in this '
            f'collection are fully indexed in <strong>{esc(guru_name_en)}</strong>&rsquo;s live Notebook Brain.'
            f'</div>'
        )

    main_html = f"""
    <section class="vwa-section-sm vwa-page-hero" style="border-bottom:1px solid var(--border);">
      <div class="vwa-container">
        <nav class="vwa-breadcrumb">
          <a href="../../">Home</a> <span>/</span>
          <a href="../">Unique Notebooks</a> <span>/</span>
          <span>{esc(col['collectionTitle'])}</span>
        </nav>
        <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:24px;flex-wrap:wrap;">
          <div style="max-width:780px;">
            <div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:10px;">
              <span class="gkd-nb-pill {esc(mind_type)}">{mind_badge} · {esc(guru_name_en)}{f' ({esc(guru_name_ta)})' if guru_name_ta else ''}</span>
              <span class="gkd-nb-pill neutral">Domain: {esc(col['domain'])}</span>
            </div>
            <h1 class="vwa-h1">{esc(col['collectionTitle'])}</h1>
            <p class="vwa-lead">
              Dedicated NotebookLM-style study room compiled from {len(notebooks)} unique archival PDF source(s)
              with page-cited key passages, structured outlines, formulas, interactive study Q&amp;A, and live
              Socratic guidance from {esc(guru_name_en)}.
            </p>
          </div>
          <button type="button" class="vwa-btn vwa-btn-crimson gkd-ask-notebook-guru"
            data-guru-id="{esc(gid)}"
            data-notebook-id="{esc(notebooks[0].get('notebookId', '') if notebooks else '')}"
            data-notebook-title="{esc(col['collectionTitle'])}"
            data-collection-title="{esc(col['collectionTitle'])}">
            Ask {esc(guru_name_en)} About This Notebook →
          </button>
        </div>
        <div class="vwa-hero-meta" style="margin-top:26px;">
          <div><strong>{len(notebooks)} Source PDFs</strong><span>Compiled into Structured Notebooks</span></div>
          <div><strong>{total_pages:,} Pages</strong><span>Indexed with Exact Page Citations</span></div>
          <div><strong>{total_passages:,} Passages</strong><span>Grounded NotebookLM Excerpts</span></div>
          <div><strong>{' · '.join(langs)}</strong><span>Detected Source Languages</span></div>
        </div>
      </div>
    </section>

    <section class="vwa-section-sm">
      <div class="vwa-container">
        {''.join(source_blocks)}
        {extra_note}
      </div>
    </section>
    """

    extra_scripts = """
  <script>
    (function () {
      document.addEventListener("click", function (ev) {
        var btn = ev.target.closest(".gkd-ask-notebook-guru");
        if (btn) {
          var guruId = btn.dataset.guruId || "rishi-vasishtar";
          var nbTitle = btn.dataset.notebookTitle || document.title;
          var colTitle = btn.dataset.collectionTitle || nbTitle;
          var nbId = btn.dataset.notebookId || "";
          var initQ = "Guide me through the key insights and page-cited passages of \\"" + nbTitle + "\\".";
          if (window.GKD_BOARDS_GURU) {
            window.GKD_BOARDS_GURU.init().then(function () {
              if (typeof window.GKD_BOARDS_GURU.openDirectGuru === "function") {
                window.GKD_BOARDS_GURU.openDirectGuru({
                  guruId: guruId,
                  topic: nbTitle,
                  contextTitle: colTitle,
                  notebookId: nbId,
                  initialQuestion: initQ
                });
              } else if (typeof window.GKD_BOARDS_GURU.openChair === "function") {
                window.GKD_BOARDS_GURU.openChair({
                  boardId: "cbse",
                  grade: 10,
                  subjectSlug: "science",
                  initialQuestion: initQ
                });
              }
            });
          }
          return;
        }
        var sp = ev.target.closest(".gkd-speak-brief");
        if (sp && "speechSynthesis" in window) {
          var el = document.getElementById(sp.dataset.scriptId);
          if (!el) return;
          if (window.speechSynthesis.speaking) {
            window.speechSynthesis.cancel();
            sp.textContent = "▶ Listen (Browser Preview)";
            return;
          }
          var utter = new SpeechSynthesisUtterance(el.textContent || "");
          utter.rate = 0.96;
          utter.onend = function () { sp.textContent = "▶ Listen (Browser Preview)"; };
          sp.textContent = "■ Stop Preview";
          window.speechSynthesis.speak(utter);
        }
      });
    })();
  </script>
    """

    return wrap_v22_page(
        title=f"{col['collectionTitle']} — Unique Study Notebook",
        description=f"NotebookLM-style structured study guide for {col['collectionTitle']} guided by {guru_name_en}.",
        depth=2,
        header_depth1=header_depth1,
        footer_depth1=footer_depth1,
        main_html=main_html,
        extra_scripts=extra_scripts,
    )


def render_master_notebooks_index(
    unique_collections: List[Dict[str, Any]],
    total_indexed_notebooks: int,
    total_cited_passages: int,
    guru_count_active: int,
    header_depth1: str,
    footer_depth1: str,
) -> str:
    domains = sorted({c["domain"] for c in unique_collections})
    domain_chips = "".join(
        f'<button type="button" class="gkd-nb-chip" data-domain="{esc(d)}">{esc(d.replace("-", " ").title())}</button>'
        for d in domains
    )

    cards_html = []
    for c in unique_collections:
        mind = c.get("mindType", "intelligent")
        mind_icon = "🪷" if mind == "emotional" else "🧠"
        search_blob = f"{c['collectionTitle']} {c['domain']} {c['primaryGuruNameEn']} {' '.join(c.get('languages', []))}".lower()
        cards_html.append(f"""
        <article class="gkd-nb-card" data-domain="{esc(c['domain'])}" data-search="{esc(search_blob)}">
          <div style="display:flex;justify-content:space-between;gap:8px;flex-wrap:wrap;">
            <span class="gkd-nb-pill {esc(mind)}">{mind_icon} {esc(c['primaryGuruNameEn'])}</span>
            <span class="gkd-nb-pill neutral">{c['notebookCount']} PDFs · {c['totalPages']:,} pp</span>
          </div>
          <h2 style="margin:0;font-family:var(--font-display);font-size:1.18rem;color:#0F172A;">
            <a href="./{esc(c['collectionSlug'])}/" style="color:inherit;text-decoration:none;">{esc(c['collectionTitle'])}</a>
          </h2>
          <p style="margin:0;color:#475569;font-size:.9rem;line-height:1.58;flex:1;">{esc(c['sampleSummary'][:220])}</p>
          <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;padding-top:10px;border-top:1px solid #F1F5F9;">
            <span style="font-size:.78rem;font-weight:700;color:#64748B;">{' · '.join(l.upper() for l in c.get('languages', ['en']))}</span>
            <a class="vwa-btn vwa-btn-crimson vwa-btn-sm" href="./{esc(c['collectionSlug'])}/">Open Study Notebook →</a>
          </div>
        </article>
        """)

    main_html = f"""
    <section class="vwa-section-sm vwa-page-hero" style="border-bottom:1px solid var(--border);">
      <div class="vwa-container">
        <nav class="vwa-breadcrumb"><a href="../">Home</a> <span>/</span> <span>Unique Notebooks Library</span></nav>
        <div style="display:flex;justify-content:space-between;align-items:flex-end;gap:24px;flex-wrap:wrap;">
          <div style="max-width:780px;">
            <div class="vwa-eyebrow">Guru Kula Desam · NotebookLM Knowledge Brain · 18-Guru Council</div>
            <h1 class="vwa-h1">Unique Study Notebooks Library</h1>
            <p class="vwa-lead">
              Explore structured, page-cited study notebooks compiled exclusively for unique archival PDF collections
              not covered elsewhere on gurukuladesam.org — each paired with its assigned Rishi or Annai Matha Guru
              for live Socratic Q&amp;A.
            </p>
          </div>
          <a class="vwa-btn vwa-btn-crimson" href="../boards/">All Indian Boards →</a>
        </div>
        <div class="vwa-hero-meta" style="margin-top:26px;">
          <div><strong>{len(unique_collections):,} Unique Collections</strong><span>Dedicated Study Rooms</span></div>
          <div><strong>{total_indexed_notebooks:,} PDF Notebooks</strong><span>Indexed into 18-Guru Brains</span></div>
          <div><strong>{total_cited_passages:,} Citations</strong><span>Page-Numbered Source Passages</span></div>
          <div><strong>{guru_count_active} / 18 Gurus</strong><span>Active Notebook Faculty</span></div>
        </div>
      </div>
    </section>

    <section class="vwa-section-sm">
      <div class="vwa-container">
        <div class="gkd-nb-filter-bar">
          <input id="gkdNbSearch" class="gkd-nb-search" type="search" placeholder="Search unique collections, domains, or Rishis/Mathas…">
          <button type="button" class="gkd-nb-chip active" data-domain="all">All Domains ({len(unique_collections)})</button>
          {domain_chips}
        </div>
        <div id="gkdNbGrid" class="gkd-nb-grid">
          {''.join(cards_html) if cards_html else '<div class="vwa-card" style="padding:28px;">No unique collections compiled yet.</div>'}
        </div>
      </div>
    </section>
    """

    extra_scripts = """
  <script>
    (function () {
      var activeDomain = "all";
      var searchEl = document.getElementById("gkdNbSearch");
      var cards = Array.prototype.slice.call(document.querySelectorAll("#gkdNbGrid .gkd-nb-card"));
      var chips = Array.prototype.slice.call(document.querySelectorAll(".gkd-nb-chip"));

      function applyFilters() {
        var q = (searchEl && searchEl.value || "").trim().toLowerCase();
        cards.forEach(function (card) {
          var domOk = (activeDomain === "all") || (card.dataset.domain === activeDomain);
          var qOk = !q || (card.dataset.search || "").indexOf(q) !== -1;
          card.style.display = (domOk && qOk) ? "" : "none";
        });
      }
      chips.forEach(function (chip) {
        chip.addEventListener("click", function () {
          activeDomain = chip.dataset.domain || "all";
          chips.forEach(function (c) { c.classList.toggle("active", c === chip); });
          applyFilters();
        });
      });
      if (searchEl) searchEl.addEventListener("input", applyFilters);
    })();
  </script>
    """

    return wrap_v22_page(
        title="Unique Notebooks Library — NotebookLM Study Rooms",
        description="Structured page-cited NotebookLM knowledge rooms for unique archival PDF collections paired with the 18-Guru Council.",
        depth=1,
        header_depth1=header_depth1,
        footer_depth1=footer_depth1,
        main_html=main_html,
        extra_scripts=extra_scripts,
    )


# =============================================================================
# Synthetic Sample Test Generator (--sample-test)
# =============================================================================
def create_sample_test_notebooks(sample_dir: Path) -> None:
    sample_dir.mkdir(parents=True, exist_ok=True)
    samples = [
        {
            "schemaVersion": "1.0.0",
            "notebookId": "nb_aa11bb22cc33",
            "sha12": "aa11bb22cc33",
            "sourcePath": "Rare_Manuscripts/Chola_Temple_Epigraphy_Vol1.pdf",
            "collectionSlug": "chola-temple-epigraphy-archive",
            "collectionTitle": "Chola Temple Epigraphy & Stone Inscriptions Archive",
            "title": "Imperial Chola Copper-Plate & Sanctum Inscriptions (Vol. I)",
            "language": "ta",
            "languagesDetected": ["ta", "en"],
            "pageCount": 184,
            "domain": "social-science",
            "guruId": "matha-vaishnavi",
            "guruNameEn": "Annai Vaishnavi",
            "guruNameTa": "அன்னை வைஷ்ணவி",
            "mindType": "emotional",
            "isUniqueCollection": True,
            "keywords": ["chola", "epigraphy", "inscriptions", "thanjavur", "kudavolai"],
            "executiveSummary": "A curated epigraphic study of 10th-11th century Chola stone inscriptions documenting village sabha self-governance (Kudavolai), temple irrigation trusts, and bronze endowment standards.",
            "chapterOutline": [
                {"heading": "Chapter 1: Uttaramerur Kudavolai Charter", "startPage": 1, "endPage": 42, "keyPoints": ["Qualification rules for sabha members", "Palm-leaf ballot pot procedure"]},
                {"heading": "Chapter 2: Brihadeeswarar Endowment Measures", "startPage": 43, "endPage": 110, "keyPoints": ["Standardized grain and gold weight measures", "Temple artisan guild records"]},
            ],
            "citedPassages": [
                {"citationId": "P1", "page": 14, "section": "Chapter 1: Uttaramerur Kudavolai Charter", "excerpt": "The Uttaramerur inscription specifies ethical integrity, debt-free stewardship, and rotational accountability for every ward representative selected by Kudavolai.", "tags": ["kudavolai", "sabha"]},
                {"citationId": "P2", "page": 58, "section": "Chapter 2: Brihadeeswarar Endowment Measures", "excerpt": "Every endowment of land or lamp-oil was audited annually in public assembly and carved permanently onto the granite plinth.", "tags": ["thanjavur", "inscriptions"]},
            ],
            "keyFormulasAndDefinitions": [
                {"term": "Kudavolai", "expression": "Kudavolai = Pot-ballot civic election system recorded at Uttaramerur (919–921 CE)", "page": 14}
            ],
            "glossary": [
                {"term": "Sabha", "definition": "Self-governing village assembly responsible for tank maintenance, taxation, and justice.", "page": 16}
            ],
            "studyGuideQA": [
                {"question": "What civic safeguards did the Uttaramerur Kudavolai system enforce?", "answer": "It mandated transparent eligibility criteria, rotational tenure, and public financial accountability [p. 14].", "page": 14, "difficulty": "core"},
                {"question": "Why were Chola temple endowments carved on granite walls?", "answer": "Granite inscriptions functioned as tamper-proof public ledgers verifiable by every citizen [p. 58].", "page": 58, "difficulty": "synthesis"},
            ],
            "misconceptions": [
                {"misconception": "Temple inscriptions only record prayers.", "clarification": "Chola temple inscriptions are primary civic, agricultural, and financial charters as well as devotional records.", "page": 18}
            ],
            "audioOverviewScript": {
                "durationEstimateSec": 115,
                "speakerGuruId": "matha-vaishnavi",
                "speakerName": "Annai Vaishnavi",
                "script": "Namaskaram, dear learner. I am Annai Vaishnavi, welcoming you to our briefing on Chola Temple Epigraphy. On page 14, notice how the Uttaramerur Kudavolai charter united ethics with public governance.",
            },
        },
        {
            "schemaVersion": "1.0.0",
            "notebookId": "nb_dd44ee55ff66",
            "sha12": "dd44ee55ff66",
            "sourcePath": "Applied_AI/Edge_Quantization_SLM_Playbook.pdf",
            "collectionSlug": "edge-slm-quantization-engineering",
            "collectionTitle": "Edge SLM Quantization & On-Device Inference Engineering",
            "title": "4-Bit Weight Quantization & WebGPU KV-Cache Optimization",
            "language": "en",
            "languagesDetected": ["en"],
            "pageCount": 96,
            "domain": "computer-science",
            "guruId": "rishi-visuvamiththirar",
            "guruNameEn": "Maharishi Visuvamiththirar",
            "guruNameTa": "மகரிஷி விசுவாமித்திரர்",
            "mindType": "intelligent",
            "isUniqueCollection": True,
            "keywords": ["quantization", "webgpu", "slm", "kv-cache", "int4"],
            "executiveSummary": "Practical engineering notebook detailing group-wise INT4/FP16 quantization, WebGPU shader memory coalescing, and KV-cache eviction for sub-4B open-weight models.",
            "chapterOutline": [
                {"heading": "Section 1: Group-wise Affine Quantization", "startPage": 1, "endPage": 35, "keyPoints": ["Zero-point vs symmetric scaling", "Activation outlier smoothing"]},
                {"heading": "Section 2: Browser WebGPU Dispatch", "startPage": 36, "endPage": 96, "keyPoints": ["Workgroup tile sizing", "Streaming token decode latency"]},
            ],
            "citedPassages": [
                {"citationId": "P1", "page": 19, "section": "Section 1: Group-wise Affine Quantization", "excerpt": "Using group size g=128 with FP16 scales reduces a 3B model footprint to ~1.8 GB VRAM while preserving >98.5% reasoning accuracy.", "tags": ["quantization", "int4"]}
            ],
            "keyFormulasAndDefinitions": [
                {"term": "Quantized Weight", "expression": "w_hat = scale * (q - zero_point)", "page": 19}
            ],
            "glossary": [
                {"term": "KV-Cache", "definition": "Cached key and value attention tensors reused across autoregressive decode steps.", "page": 44}
            ],
            "studyGuideQA": [
                {"question": "Why does group size g=128 balance accuracy and memory?", "answer": "It isolates weight outliers locally while adding minimal scale-factor metadata overhead [p. 19].", "page": 19, "difficulty": "application"}
            ],
            "misconceptions": [
                {"misconception": "4-bit quantization halves inference speed.", "clarification": "Decode is memory-bandwidth bound, so 4-bit weights actually accelerate token generation on consumer GPUs.", "page": 22}
            ],
            "audioOverviewScript": {
                "durationEstimateSec": 105,
                "speakerGuruId": "rishi-visuvamiththirar",
                "speakerName": "Maharishi Visuvamiththirar",
                "script": "Namaskaram. I am Maharishi Visuvamiththirar. In this playbook on Edge SLM Quantization, page 19 demonstrates how group-wise INT4 scaling brings 3B models smoothly into browser WebGPU.",
            },
        },
        {
            "schemaVersion": "1.0.0",
            "notebookId": "nb_112233445566",
            "sha12": "112233445566",
            "sourcePath": "School_Boards/NCERT_Class_10_Science.pdf",
            "collectionSlug": "ncert-class-10-science",
            "collectionTitle": "NCERT Class 10 Science Textbook",
            "title": "NCERT Class 10 Science",
            "language": "en",
            "languagesDetected": ["en"],
            "pageCount": 270,
            "domain": "science",
            "guruId": "rishi-paraththuvasar",
            "guruNameEn": "Maharishi Paraththuvasar",
            "mindType": "intelligent",
            "isUniqueCollection": True,  # Deliberately True to test auto-dedup vs /boards/!
            "keywords": ["ncert", "science", "chemical", "optics"],
            "executiveSummary": "Official NCERT Class 10 Science textbook already live in /boards/ — should be indexed for Maharishi Paraththuvasar WITHOUT creating a duplicate web page.",
            "chapterOutline": [{"heading": "Chapter 1: Chemical Reactions", "startPage": 1, "endPage": 16, "keyPoints": ["Balanced equations"]}],
            "citedPassages": [{"citationId": "P1", "page": 6, "section": "Chapter 1", "excerpt": "Mass can neither be created nor destroyed in a chemical reaction.", "tags": ["chemical"]}],
            "keyFormulasAndDefinitions": [],
            "glossary": [],
            "studyGuideQA": [],
            "misconceptions": [],
            "audioOverviewScript": {"durationEstimateSec": 90, "speakerGuruId": "rishi-paraththuvasar", "speakerName": "Maharishi Paraththuvasar", "script": "Briefing on Class 10 Science."},
        },
    ]
    for nb in samples:
        dom_dir = sample_dir / nb["domain"]
        dom_dir.mkdir(parents=True, exist_ok=True)
        (dom_dir / f"notebook_{nb['sha12']}.json").write_text(
            json.dumps(nb, ensure_ascii=False, indent=2), encoding="utf-8"
        )


# =============================================================================
# Main Orchestration
# =============================================================================
def parse_args() -> argparse.Namespace:
    p = argparse.ArgumentParser(
        description="Merge compiled NotebookLM JSONs into 18-Guru Shards (<300KB) + Generate Unique Collection Pages"
    )
    p.add_argument("--notebooks-dir", default="/tmp/gkd_notebooks_synced", help="Local directory containing notebook_*.json")
    p.add_argument("--pull-from-gdrive", action="store_true", help="Pull latest notebooks via rclone before merging")
    p.add_argument("--remote-src", default=DEFAULT_REMOTE_NOTEBOOKS, help="rclone source for --pull-from-gdrive")
    p.add_argument("--site-root", default=DEFAULT_SITE_ROOT, help="GuruKulaDesam-University repository root")
    p.add_argument("--max-shard-kb", type=int, default=290, help="Hard per-shard size cap in KB (must be < 300)")
    p.add_argument("--dry-run", action="store_true", help="Compute full merge & uniqueness report without writing files")
    p.add_argument("--sample-test", action="store_true", help="Run full end-to-end verification on synthetic sample notebooks in a temp sandbox")
    return p.parse_args()


def run_pipeline(
    notebooks: List[Dict[str, Any]],
    site_root: Path,
    write_root: Path,
    max_shard_kb: int,
    dry_run: bool,
) -> Dict[str, Any]:
    max_shard_bytes = min(295, max(50, max_shard_kb)) * 1024
    registry = load_registry(site_root)
    guru_map: Dict[str, Dict[str, Any]] = {
        g["id"]: g for g in (registry.get("gurus") or []) if isinstance(g, dict) and g.get("id")
    }
    site_coverage = scan_existing_site_coverage(site_root)

    # Group notebooks by collectionSlug
    collections_map: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
    for nb in notebooks:
        cslug = slugify(nb.get("collectionSlug") or nb.get("collectionTitle") or nb.get("domain") or "archive")
        nb["collectionSlug"] = cslug
        if not nb.get("collectionTitle"):
            nb["collectionTitle"] = cslug.replace("-", " ").title()
        collections_map[cslug].append(nb)

    unique_collections: List[Dict[str, Any]] = []
    skipped_collections: List[Dict[str, Any]] = []
    unique_collection_urls: Dict[str, str] = {}

    for cslug, col_nbs in sorted(collections_map.items()):
        col_title = col_nbs[0].get("collectionTitle") or cslug.replace("-", " ").title()
        is_unique, reason = check_collection_uniqueness(cslug, col_title, col_nbs, site_coverage)

        guru_counts = Counter(n.get("guruId") if n.get("guruId") in guru_map else "rishi-vasishtar" for n in col_nbs)
        primary_gid = guru_counts.most_common(1)[0][0]
        primary_guru = guru_map.get(primary_gid, {})
        gname = primary_guru.get("name") or {}
        primary_guru_en = gname.get("en") if isinstance(gname, dict) else primary_gid
        dom_counts = Counter(n.get("domain") or "interdisciplinary" for n in col_nbs)
        primary_dom = dom_counts.most_common(1)[0][0]

        col_meta = {
            "collectionSlug": cslug,
            "collectionTitle": col_title,
            "domain": primary_dom,
            "primaryGuruId": primary_gid,
            "primaryGuruNameEn": primary_guru_en,
            "mindType": primary_guru.get("mindType", "intelligent"),
            "notebookCount": len(col_nbs),
            "totalPages": sum(int(n.get("pageCount") or 0) for n in col_nbs),
            "languages": sorted({str(n.get("language") or "en") for n in col_nbs}),
            "isUniqueCollection": is_unique,
            "uniquenessReason": reason,
            "pageUrl": f"notebooks/{cslug}/" if is_unique else None,
            "sampleSummary": str(col_nbs[0].get("executiveSummary") or "")[:260],
        }
        if is_unique:
            unique_collections.append(col_meta)
            unique_collection_urls[cslug] = f"notebooks/{cslug}/"
        else:
            skipped_collections.append(col_meta)

    # Action A: Build < 300 KB Guru Notebook Index Shards
    shard_payloads, guru_to_shards = build_guru_notebook_shards(
        notebooks=notebooks,
        guru_map=guru_map,
        unique_collection_urls=unique_collection_urls,
        max_shard_bytes=max_shard_bytes,
    )

    total_passages = sum(len(n.get("citedPassages") or []) for n in notebooks)
    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Prepare updated registry.json (non-destructive!)
    updated_registry = json.loads(json.dumps(registry))
    updated_registry["notebookCollections"] = {
        "version": "1.0.0",
        "generatedAt": generated_at,
        "totalNotebooks": len(notebooks),
        "totalCitedPassages": total_passages,
        "uniqueCollectionCount": len(unique_collections),
        "deduplicatedCollectionCount": len(skipped_collections),
        "guruShards": guru_to_shards,
        "collections": [
            {
                "slug": c["collectionSlug"],
                "title": c["collectionTitle"],
                "domain": c["domain"],
                "guruId": c["primaryGuruId"],
                "mindType": c["mindType"],
                "notebookCount": c["notebookCount"],
                "totalPages": c["totalPages"],
                "languages": c["languages"],
                "isUniqueCollection": c["isUniqueCollection"],
                "pageUrl": c["pageUrl"],
            }
            for c in (unique_collections + skipped_collections)
        ],
    }
    for g in updated_registry.get("gurus") or []:
        if isinstance(g, dict) and g.get("id") in guru_to_shards:
            g["notebookShards"] = guru_to_shards[g["id"]]

    # Action B: Prepare HTML for Unique Collections ONLY
    chrome_ver, header_d1, footer_d1 = extract_v22_chrome(site_root)
    html_outputs: Dict[str, str] = {}
    if unique_collections:
        html_outputs["notebooks/index.html"] = render_master_notebooks_index(
            unique_collections=unique_collections,
            total_indexed_notebooks=len(notebooks),
            total_cited_passages=total_passages,
            guru_count_active=len(guru_to_shards),
            header_depth1=header_d1,
            footer_depth1=footer_d1,
        )
        for col in unique_collections:
            cslug = col["collectionSlug"]
            html_outputs[f"notebooks/{cslug}/index.html"] = render_collection_page(
                col=col,
                notebooks=collections_map[cslug],
                guru_map=guru_map,
                header_depth1=header_d1,
                footer_depth1=footer_d1,
            )

    # Print clear summary report
    print("\n=========== NOTEBOOK MERGE & UNIQUE PAGE REPORT ===========")
    print(f"Total Compiled Notebooks : {len(notebooks):,}")
    print(f"Gurus Enriched           : {len(guru_to_shards)} / {len(guru_map)}")
    print(f"Guru Shard Files (<300KB): {len(shard_payloads)}")
    for rel_p, payload in sorted(shard_payloads.items()):
        kb = len(json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) / 1024.0
        print(f"  [SHARD] {rel_p:<54} {payload['notebookCount']:>4} nbs | {kb:>6.1f} KB")
    print(f"Unique Collections (NEW Pages): {len(unique_collections)}")
    for c in unique_collections:
        print(f"  [UNIQUE PAGE] /{c['pageUrl']:<44} -> {c['primaryGuruNameEn']} ({c['notebookCount']} PDFs)")
    print(f"Deduplicated (Guru-Only, NO Duplicate Page): {len(skipped_collections)}")
    for c in skipped_collections:
        print(f"  [GURU-ONLY]   {c['collectionSlug']:<45} ({c['uniquenessReason']})")
    print(f"Chrome Template Extracted: {chrome_ver}")
    print("===========================================================\n", flush=True)

    if dry_run:
        print("[DRY-RUN] Zero files written to disk.")
        return {
            "shards": len(shard_payloads),
            "uniquePages": len(html_outputs),
            "deduplicated": len(skipped_collections),
        }

    # Write Action A shards + registry.json
    nb_shards_dir = write_root / "data" / "gurus" / "notebooks"
    nb_shards_dir.mkdir(parents=True, exist_ok=True)
    for rel_p, payload in shard_payloads.items():
        dst = write_root / rel_p
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(json.dumps(payload, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")

    reg_dst = write_root / "data" / "gurus" / "registry.json"
    reg_dst.parent.mkdir(parents=True, exist_ok=True)
    reg_dst.write_text(json.dumps(updated_registry, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    # Write Action B unique HTML pages
    for rel_html, content in html_outputs.items():
        dst = write_root / rel_html
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_text(content, encoding="utf-8")

    print(f"[WRITTEN] {len(shard_payloads)} Guru shards, registry.json, and {len(html_outputs)} HTML pages into {write_root}")
    return {
        "shards": len(shard_payloads),
        "uniquePages": len(html_outputs),
        "deduplicated": len(skipped_collections),
    }


def main() -> int:
    args = parse_args()
    assert_no_hdd_path(args.notebooks_dir, "notebooks-dir")
    assert_no_hdd_path(args.site_root, "site-root")

    site_root = Path(args.site_root)

    if args.sample_test:
        sandbox = Path(tempfile.mkdtemp(prefix="gkd_nb_sample_test_"))
        try:
            sample_nbs_dir = sandbox / "sample_notebooks"
            sample_out_dir = sandbox / "site_out"
            create_sample_test_notebooks(sample_nbs_dir)
            notebooks = load_compiled_notebooks(sample_nbs_dir)
            print(f"[SAMPLE-TEST] Running full merge + dedup + HTML render in sandbox {sandbox}...", flush=True)
            stats = run_pipeline(
                notebooks=notebooks,
                site_root=site_root,
                write_root=sample_out_dir,
                max_shard_kb=args.max_shard_kb,
                dry_run=args.dry_run,
            )
            # Verify generated artifacts inside sandbox if not dry-run
            if not args.dry_run:
                assert (sample_out_dir / "data/gurus/registry.json").exists()
                assert (sample_out_dir / "notebooks/index.html").exists()
                assert (sample_out_dir / "notebooks/chola-temple-epigraphy-archive/index.html").exists()
                assert (sample_out_dir / "notebooks/edge-slm-quantization-engineering/index.html").exists()
                assert not (sample_out_dir / "notebooks/ncert-class-10-science/index.html").exists(), (
                    "FAIL: NCERT Class 10 Science should have been deduplicated against /boards/!"
                )
                page_txt = (sample_out_dir / "notebooks/chola-temple-epigraphy-archive/index.html").read_text(encoding="utf-8")
                assert "openDirectGuru" in page_txt
                assert "editorial.css?v=22.0" in page_txt
                print(
                    f"[SAMPLE-TEST PASS] Shards={stats['shards']} UniquePages={stats['uniquePages']} "
                    f"Deduplicated={stats['deduplicated']} (all assertions verified!)"
                )
        finally:
            shutil.rmtree(sandbox, ignore_errors=True)
        return 0

    notebooks_dir = Path(args.notebooks_dir)
    if args.pull_from_gdrive:
        pull_notebooks_from_gdrive(args.remote_src, notebooks_dir)

    notebooks = load_compiled_notebooks(notebooks_dir)
    if not notebooks:
        print(f"[WARN] No notebook_*.json files found in {notebooks_dir}")
        return 0

    run_pipeline(
        notebooks=notebooks,
        site_root=site_root,
        write_root=site_root,
        max_shard_kb=args.max_shard_kb,
        dry_run=args.dry_run,
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
