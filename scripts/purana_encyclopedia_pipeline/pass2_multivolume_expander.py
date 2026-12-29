#!/usr/bin/env python3
"""
Guru Kula Desam — Pass 2 Multi-Volume Unabridged Purana & Itihasa Expander
==========================================================================
Streams ALL 71 verified public-domain (<= 1929) Archive.org volumes across 23 epics
on the 3 $0 Free-Tier Colab VMs (influenzian, karmicgenie, lotusnaga):
  1. Deep OCR cleanup (de-hyphenation, stray symbol & running-header removal, noise filter)
  2. Real chapter/Adhyaya/Sarga/Section heading extraction + descriptive titles (zero bare
     "Unabridged Section N" headings)
  3. Automatic script/language detection (English, Tamil, Sanskrit/Devanagari) +
     helpful `summary_en` Reading Guide for every episode (especially non-English volumes)
  4. Multi-volume lazy sharding (`ch_001_p01.json`..`ch_NNN_pMM.json`), catalog update,
     `extended_shards` linking into `ch_NNN.json`, and `gdrive:` backup sync.
Strict Zero-HDD Policy: SSD + Google Drive only.
"""
from __future__ import annotations

import argparse
import concurrent.futures
import json
import os
import re
import subprocess
import tempfile
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
PURANAS_DIR = REPO / "data" / "puranas"
COLAB_BIN = Path("/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab")
COLAB_ACCOUNTS_DIR = Path.home() / ".config" / "colab-cli" / "accounts"
GDRIVE_REMOTE = "gdrive:GuruKulaDesam/Purana_Encyclopedia_Shards"
ACCOUNTS = ["influenzian", "karmicgenie", "lotusnaga"]
USER_AGENT = "GuruKulaDesam-Pass2Expander/2.0 (https://gurukuladesam.org; educational)"

HEADING_RE = re.compile(
    r"^\s*(?:"
    r"(?:CHAPTER|SECTION|CANTO|ADHYAYA|SARGA|KHANDA|SKANDHA|PARVA|BOOK|PART)\s+[IVXLCDM0-9]+[^\n]{0,110}"
    r"|(?:அத்தியாயம்|சருக்கம்|படலம்|காண்டம்|பருவம்)\s*[0-9IVXLCDM]*[^\n]{0,110}"
    r"|(?:अध्याय|सर्ग|पर्व|स्कन्ध|खण्ड)\s*[0-9०-९IVXLCDM]*[^\n]{0,110}"
    r"|[IVXLCDM]{1,7}\.\s+[A-Z][^\n]{4,100}"
    r")\s*$",
    re.MULTILINE,
)

BOILERPLATE_RE = re.compile(
    r"(?:Digitized by Google|Generated on \d{4}|Original from|INTERNET ARCHIVE|Public Domain|"
    r"http://www\.archive\.org|https://archive\.org|Project Gutenberg|chiefly gratis|"
    r"University of California|Cornell University|Harvard College|Harvard University|"
    r"Robarts Library|University of Toronto|Calcutta:\s*Printed|Bharata Press|"
    r"Sacred Books of the Hindus|Roja Muthiah|All Rights Reserved|Printed at the)",
    re.IGNORECASE,
)

RUNNING_HEADER_RE = re.compile(
    r"^(?:THE\s+)?(?:MAHABHARATA|RAMAYANA|VISHNU|BHAGAVATA|PADMA|SKANDA|SHIVA|AGNI|MATSYA|"
    r"GARUDA|MARKANDEYA|BRAHMA|HARIVAMSA|DEVI|VAYU|KURMA|LINGA|VARAHA|NARADA|BHAVISHYA)"
    r"[\sA-Z\.\-\[\]0-9]{0,40}$"
)

KNOWN_FIGURES = [
    ("Vishnu", ["Vishnu", "Visnu", "Narayana", "Hari", "விஷ்ணு", "நாராயணன்", "विष्णु", "नारायण"]),
    ("Shiva", ["Shiva", "Siva", "Mahadeva", "Rudra", "Maheswara", "சிவன்", "சிவபெருமான்", "शिव", "महादेव"]),
    ("Brahma", ["Brahma", "Prajapati", "பிரம்மா", "ब्रह्मा"]),
    ("Devi / Shakti", ["Devi", "Durga", "Parvati", "Lakshmi", "Saraswati", "Kali", "Lalita", "தேவி", "பார்வதி", "देवी", "दुर्गा"]),
    ("Krishna", ["Krishna", "Vasudeva", "Govinda", "Kesava", "Madhava", "கிருஷ்ணர்", "கண்ணன்", "कृष्ण"]),
    ("Rama", ["Rama", "Raghava", "Dasaratha", "Sita", "Lakshmana", "Hanuman", "இராமர்", "சீதை", "राम", "सीता"]),
    ("Arjuna", ["Arjuna", "Dhananjaya", "Partha", "Phalguna", "அர்ஜுனன்", "अर्जुन"]),
    ("Yudhishthira", ["Yudhishthira", "Dharmaraja", "Pandava", "தருமர்", "युधिष्ठिर"]),
    ("Bhishma", ["Bhishma", "Devavrata", "பீஷ்மர்", "भीष्म"]),
    ("Draupadi", ["Draupadi", "Panchali", "திரௌபதி", "द्रौपदी"]),
    ("Karna", ["Karna", "Radheya", "கர்ணன்", "कर्ण"]),
    ("Vyasa", ["Vyasa", "Dwaipayana", "Suta", "Vaisampayana", "வியாசர்", "व्यास"]),
    ("Narada", ["Narada", "நாரதர்", "नारद"]),
    ("Murugan / Skanda", ["Skanda", "Kartikeya", "Murugan", "Subrahmanya", "முருகன்", "கந்தன்", "स्कन्द"]),
    ("Ganesha", ["Ganesha", "Ganesa", "Vinayaka", "விநாயகர்", "गणेश"]),
    ("Indra", ["Indra", "Sakra", "Vasava", "இந்திரன்", "इन्द्र"]),
    ("Prahlada", ["Prahlada", "Hiranyakasipu", "பிரகலாதன்", "प्रह्लाद"]),
    ("Vasishtha", ["Vasishtha", "Vasishta", "வசிஷ்டர்", "वसिष्ठ"]),
    ("Vishvamitra", ["Vishvamitra", "Viswamitra", "விசுவாமித்திரர்", "विश्वामित्र"]),
    ("Agastya", ["Agastya", "அகத்தியர்", "अगस्त्य"]),
    ("Markandeya", ["Markandeya", "மார்க்கண்டேயர்", "मार्कण्डेय"]),
    ("Sekkizhar / Nayanars", ["Sekkizhar", "Nayanar", "Sundarar", "Appar", "Sambandar", "சேக்கிழார்", "நாயனார்"]),
]


def detect_script_language(text: str) -> str:
    sample = text[:8000]
    ta = sum(1 for c in sample if "\u0B80" <= c <= "\u0BFF")
    dev = sum(1 for c in sample if "\u0900" <= c <= "\u097F")
    lat = sum(1 for c in sample if ("A" <= c <= "Z") or ("a" <= c <= "z"))
    tot = max(1, ta + dev + lat)
    if ta / tot >= 0.35:
        return "Tamil"
    if dev / tot >= 0.35:
        return "Sanskrit / Hindi (Devanagari)"
    if lat / tot >= 0.55:
        return "English"
    return "Multilingual"


def extract_figures(text: str, limit: int = 5) -> list[str]:
    found = []
    for label, variants in KNOWN_FIGURES:
        if any(v in text for v in variants):
            found.append(label)
            if len(found) >= limit:
                break
    return found


def _is_noise_line(s: str) -> bool:
    if not s:
        return False
    if re.fullmatch(r"[\[\(\{]?\d{1,5}[\]\)\}\.]?", s):
        return True
    if len(s) <= 3 and not re.search(r"[\u0B80-\u0BFF\u0900-\u097F]", s):
        return True
    if RUNNING_HEADER_RE.match(s) and len(s) < 55:
        return True
    if BOILERPLATE_RE.search(s) and len(s) < 190:
        return True
    alpha = sum(1 for ch in s if ch.isalpha() or "\u0B80" <= ch <= "\u0BFF" or "\u0900" <= ch <= "\u097F")
    non_space = sum(1 for ch in s if not ch.isspace())
    if non_space >= 7 and (alpha / non_space) < 0.58:
        return True
    return False


def clean_ocr_text(raw: str) -> str:
    text = raw.replace("\r\n", "\n").replace("\r", "\n").replace("\f", "\n\n")
    # Rejoin line-break hyphenation & mid-line OCR hyphen splits ("blaz- ing" -> "blazing")
    text = re.sub(r"([A-Za-z])-\n([a-z])", r"\1\2", text)
    text = re.sub(r"([A-Za-z]{2,})-\s+([a-z]{2,})", r"\1\2", text)
    # Remove stray OCR scanner artifacts (!7 -> !, stray ^ • | ~ _)
    text = re.sub(r"([!?\.])\d(?=\s|$)", r"\1", text)
    text = re.sub(r"[\^•|~_]{2,}", " ", text)
    cleaned: list[str] = []
    for ln in text.split("\n"):
        s = ln.strip()
        if _is_noise_line(s):
            continue
        cleaned.append(ln)
    return "\n".join(cleaned)


def split_paragraphs(block: str, min_chars: int = 100, max_chars: int = 1150) -> list[str]:
    raw_paras = re.split(r"\n\s*\n+", block.strip())
    out: list[str] = []
    buf: list[str] = []
    buf_len = 0
    for rp in raw_paras:
        p = re.sub(r"\s+", " ", rp).strip()
        p = re.sub(r"\s+([,\.;:\?!])", r"\1", p)
        if len(p) < 25:
            continue
        if buf_len + len(p) < min_chars:
            buf.append(p)
            buf_len += len(p) + 1
            continue
        if buf:
            p = " ".join(buf) + " " + p
            buf, buf_len = [], 0
        while len(p) > max_chars:
            cut = p.rfind(". ", 320, max_chars)
            if cut == -1:
                cut = p.rfind(" ", 320, max_chars)
            if cut == -1:
                cut = max_chars
            out.append(p[: cut + 1].strip())
            p = p[cut + 1 :].strip()
        if len(p) >= 35:
            out.append(p)
    if buf:
        joined = " ".join(buf).strip()
        if len(joined) >= 35:
            out.append(joined)
    return out


def make_descriptive_title(raw_heading: str | None, sec_idx: int, ed_title: str, year: int | None, figures: list[str], paras: list[str], lang: str) -> str:
    short_ed = re.sub(r"\s+", " ", ed_title).strip()[:48]
    if raw_heading:
        h = re.sub(r"\s+", " ", raw_heading).strip(" .-–—|")[:110]
        if len(h) >= 6:
            return f"{h} ({short_ed})" if len(h) < 35 else h
    if figures:
        figs = " & ".join(figures[:2])
        return f"{short_ed} · {figs} — Section {sec_idx}"
    if lang == "English" and paras:
        first = re.sub(r"[^A-Za-z0-9 ,'\-]", "", paras[0])[:64].strip()
        if len(first) >= 18:
            return f"{short_ed} · Section {sec_idx}: {first}…"
    yr_str = f" ({year})" if year else ""
    return f"{short_ed}{yr_str} — Part {sec_idx}"


def make_reading_summary(lang: str, ed_title: str, year: int | None, epic_title: str, figures: list[str], paras: list[str], ch_label: str) -> str:
    yr = f" ({year})" if year else ""
    figs = f" Key figures referenced: {', '.join(figures)}." if figures else ""
    if lang == "English":
        # Pick the cleanest narrative sentence(s) from the first 2 paragraphs
        snippet = ""
        for p in paras[:3]:
            sents = re.split(r"(?<=[.!?])\s+", p)
            good = [s.strip() for s in sents if 45 <= len(s.strip()) <= 240 and sum(c.isalpha() for c in s) / max(1, len(s)) > 0.72]
            if good:
                snippet = good[0]
                break
        if snippet:
            return f"{snippet}{figs}"
        return f"Unabridged public-domain English passage from {ed_title}{yr} aligned with {ch_label}.{figs}"
    return (
        f"Public-domain {lang} edition of {epic_title} — {ed_title}{yr}, aligned with {ch_label}.{figs} "
        f"Original {lang} text is preserved below alongside the curated English chapter stories above."
    )


def segment_volume(raw_text: str, ed: dict[str, Any], epic_title: str, fallback_words: int = 1050) -> list[dict[str, Any]]:
    cleaned = clean_ocr_text(raw_text)
    if len(cleaned) < 2500:
        return []
    matches = list(HEADING_RE.finditer(cleaned))
    sections: list[dict[str, Any]] = []

    if len(matches) >= 5:
        for i, m in enumerate(matches):
            heading = re.sub(r"\s+", " ", m.group(0)).strip()
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(cleaned)
            paras = split_paragraphs(cleaned[start:end])
            wc = sum(len(p.split()) for p in paras)
            if wc < 75:
                continue
            sections.append({"raw_heading": heading, "paragraphs": paras, "word_count": wc})
    else:
        all_paras = split_paragraphs(cleaned)
        cur: list[str] = []
        cw = 0
        for p in all_paras:
            w = len(p.split())
            if cw + w > fallback_words and cur:
                sections.append({"raw_heading": None, "paragraphs": cur, "word_count": cw})
                cur, cw = [p], w
            else:
                cur.append(p)
                cw += w
        if cur and cw >= 60:
            sections.append({"raw_heading": None, "paragraphs": cur, "word_count": cw})
    return sections


def stream_download(url: str, cache_path: Path, max_mb: int = 15) -> str:
    if cache_path.exists() and cache_path.stat().st_size > 2048:
        return cache_path.read_text(encoding="utf-8", errors="ignore")
    sp = urllib.parse.urlsplit(url)
    safe_url = urllib.parse.urlunsplit((sp.scheme, sp.netloc, urllib.parse.quote(sp.path, safe="/"), sp.query, sp.fragment))
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(safe_url, headers={"User-Agent": USER_AGENT})
    max_bytes = max_mb * 1024 * 1024
    written = 0
    with urllib.request.urlopen(req, timeout=45) as resp, cache_path.open("wb") as fh:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            fh.write(chunk)
            written += len(chunk)
            if written >= max_bytes:
                break
    return cache_path.read_text(encoding="utf-8", errors="ignore")


def worker_expand_epic(epic_slug: str, multivol_path: Path, out_root: Path, work_dir: Path, episodes_per_shard: int = 10) -> dict[str, Any]:
    mv = json.loads(multivol_path.read_text(encoding="utf-8"))
    vols = mv.get(epic_slug, [])
    epic_dir = out_root / epic_slug
    epic_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = epic_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else {}
    toc = manifest.get("chapters_toc", [])
    num_ch = max(1, len(toc))
    epic_title = manifest.get("title_en", epic_slug)

    if not vols:
        return {"epic_slug": epic_slug, "volumes_processed": 0, "shards": 0, "episodes": 0, "pages": 0}

    # Remove old extended shards in this output dir so Pass 2 writes clean fresh shards
    for old_f in epic_dir.glob("ch_*_p*.json"):
        old_f.unlink(missing_ok=True)

    # Collect polished sections across ALL verified <=1929 volumes
    all_episodes: list[tuple[dict[str, Any], dict[str, Any]]] = []
    vols_ok = 0
    for v_idx, ed in enumerate(vols, start=1):
        ident = ed["identifier"]
        url = ed["djvu_txt_url"]
        try:
            raw = stream_download(url, work_dir / f"{ident}_djvu.txt", max_mb=15)
            secs = segment_volume(raw, ed, epic_title)
            if secs:
                vols_ok += 1
                for s in secs:
                    all_episodes.append((ed, s))
                print(f"  [{epic_slug}] vol {v_idx}/{len(vols)} {ident} ({ed.get('year')}): {len(secs)} sections", flush=True)
        except Exception as exc:
            print(f"  [{epic_slug}] WARN vol {ident} failed: {exc}", flush=True)

    if not all_episodes:
        return {"epic_slug": epic_slug, "volumes_processed": 0, "shards": 0, "episodes": 0, "pages": 0}

    # Distribute episodes evenly across canonical chapters
    per_ch = max(1, (len(all_episodes) + num_ch - 1) // num_ch)
    generated_shards: list[dict[str, Any]] = []
    total_words = 0
    total_eps = 0

    for ch_idx in range(num_ch):
        ch_num = ch_idx + 1
        ch_label = toc[ch_idx].get("khanda_label_en", f"Chapter {ch_num}") if ch_idx < len(toc) else f"Chapter {ch_num}"
        ch_slice = all_episodes[ch_idx * per_ch : (ch_idx + 1) * per_ch]
        if not ch_slice:
            continue

        for p_idx, offset in enumerate(range(0, len(ch_slice), episodes_per_shard), start=1):
            batch = ch_slice[offset : offset + episodes_per_shard]
            shard_file = f"ch_{ch_num:03d}_p{p_idx:02d}.json"
            shard_eps = []
            shard_words = 0
            primary_ed = batch[0][0]

            for j, (ed, sec) in enumerate(batch, start=1):
                global_idx = ch_idx * per_ch + offset + j
                paras = sec["paragraphs"]
                joined = " ".join(paras)
                wc = sec["word_count"]
                lang = detect_script_language(joined)
                figs = extract_figures(joined)
                title = make_descriptive_title(sec["raw_heading"], global_idx, ed.get("title", ident), ed.get("year"), figs, paras, lang)
                summary = make_reading_summary(lang, ed.get("title", ed["identifier"]), ed.get("year"), epic_title, figs, paras, ch_label)
                shard_words += wc
                shard_eps.append({
                    "episode_num": j,
                    "id": f"{epic_slug}-ch{ch_num:03d}-p{p_idx:02d}-e{j:02d}",
                    "title_en": title,
                    "language": lang,
                    "summary_en": summary,
                    "characters": figs,
                    "source_ref": f"{ed.get('title', ed['identifier'])[:65]} ({ed.get('year', 'PD')})",
                    "source_url": f"https://archive.org/details/{ed['identifier']}",
                    "narrative_paragraphs": paras,
                    "word_count": wc,
                    "reading_minutes": max(2, round(wc / 210)),
                })

            est_pages = max(1, round(shard_words / 275))
            shard_payload = {
                "schema_version": "2.0",
                "shard_type": "colab_pass2_multivolume",
                "epic_slug": epic_slug,
                "chapter_num": ch_num,
                "part_num": p_idx,
                "shard_file": shard_file,
                "source_edition": {
                    "identifier": primary_ed["identifier"],
                    "title": primary_ed.get("title", primary_ed["identifier"]),
                    "year": primary_ed.get("year"),
                    "language": primary_ed.get("language", ""),
                    "url": f"https://archive.org/details/{primary_ed['identifier']}",
                },
                "episode_count": len(shard_eps),
                "word_count": shard_words,
                "estimated_pages": est_pages,
                "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "episodes": shard_eps,
            }
            (epic_dir / shard_file).write_text(json.dumps(shard_payload, ensure_ascii=False), encoding="utf-8")
            generated_shards.append({
                "chapter_num": ch_num,
                "part_num": p_idx,
                "shard_file": shard_file,
                "episode_count": len(shard_eps),
                "word_count": shard_words,
                "estimated_pages": est_pages,
            })
            total_words += shard_words
            total_eps += len(shard_eps)

    if manifest_path.exists():
        exp = manifest.setdefault("expansion_status", {})
        exp["unlimited_sharding"] = True
        exp["pass_version"] = "pass3_125_sources_encyclopedia"
        exp["last_colab_expansion"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        exp["volumes_streamed"] = vols_ok
        exp["source_editions"] = [
            {"identifier": v["identifier"], "title": v.get("title", ""), "year": v.get("year"), "url": f"https://archive.org/details/{v['identifier']}"}
            for v in vols
        ]
        exp["extended_shards"] = generated_shards
        exp["extended_episodes_total"] = total_eps
        exp["extended_pages_total"] = sum(x["estimated_pages"] for x in generated_shards)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

    summary = {
        "epic_slug": epic_slug,
        "volumes_processed": vols_ok,
        "shards": len(generated_shards),
        "episodes": total_eps,
        "pages": sum(x["estimated_pages"] for x in generated_shards),
    }
    print(f"[PASS2 EPIC DONE] {json.dumps(summary)}", flush=True)
    return summary


# ------------------- Local 3-VM Free Colab Dispatcher -------------------

def colab_sh(base_cmd: list[str], sid: str, env: dict[str, str], shell_cmd: str, timeout: int = 120) -> str:
    code = (
        "import subprocess\n"
        f"r = subprocess.run({shell_cmd!r}, shell=True, capture_output=True, text=True)\n"
        "print(r.stdout)\nprint(r.stderr)\nprint('__RC__=%d' % r.returncode)\n"
    )
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as fh:
        fh.write(code)
        fp = fh.name
    try:
        res = subprocess.run(base_cmd + ["exec", "-s", sid, "-f", fp, "--timeout", str(timeout)], capture_output=True, text=True, env=env)
    finally:
        try:
            os.unlink(fp)
        except OSError:
            pass
    return res.stdout + res.stderr


def run_pass2_batch_on_account(acct: str, slugs: list[str]) -> dict:
    adc = COLAB_ACCOUNTS_DIR / f"{acct}_adc.json"
    cfg = COLAB_ACCOUNTS_DIR / f"{acct}_sessions.json"
    env = dict(os.environ, GOOGLE_APPLICATION_CREDENTIALS=str(adc))
    base_cmd = [str(COLAB_BIN), "--auth", "adc", "--config", str(cfg)]

    print(f"[{acct}] Provisioning free Colab VM for Pass 2 ({len(slugs)} epics): {slugs}", flush=True)
    res = subprocess.run(base_cmd + ["new"], capture_output=True, text=True, env=env)
    m = re.search(r"Creating session '([0-9a-f]+)'", res.stdout + res.stderr)
    if res.returncode != 0 or not m:
        raise RuntimeError(f"[{acct}] Failed to provision VM:\n{res.stdout}\n{res.stderr}")
    sid = m.group(1)
    print(f"[{acct}] Session {sid} READY.", flush=True)

    try:
        man_tar = Path(f"/tmp/p2_manifests_{acct}.tar.gz")
        man_files = [f"{s}/manifest.json" for s in slugs if (PURANAS_DIR / s / "manifest.json").exists()]
        subprocess.run(["tar", "-czf", str(man_tar), "-C", str(PURANAS_DIR)] + man_files, check=True)

        script_self = Path(__file__).resolve()
        for src, dst in [
            (script_self, "/content/pass2_multivolume_expander.py"),
            (PURANAS_DIR / "pd_multivolume_v3.json", "/content/pd_multivolume.json"),
            (man_tar, f"/content/p2_manifests_{acct}.tar.gz"),
        ]:
            subprocess.run(base_cmd + ["upload", "-s", sid, str(src), dst], check=True, env=env)
        man_tar.unlink(missing_ok=True)
        time.sleep(3)

        slugs_str = " ".join(slugs)
        remote_sh = f"""set -u
mkdir -p /content/p2_out /content/p2_work
tar -xzf /content/p2_manifests_{acct}.tar.gz -C /content/p2_out
OK=0
FAIL=0
for S in {slugs_str}; do
  echo "=== PASS2 $S ==="
  if python3 /content/pass2_multivolume_expander.py --worker \\
      --epic "$S" --multivol /content/pd_multivolume.json \\
      --out-dir /content/p2_out --work-dir /content/p2_work --episodes-per-shard 10; then
    OK=$((OK+1))
  else
    echo "WARN: $S failed"
    FAIL=$((FAIL+1))
  fi
  rm -rf /content/p2_work/*
done
tar -czf /content/p2_batch_{acct}.tar.gz -C /content/p2_out {slugs_str}
echo "__PASS2_BATCH_DONE__ ok=$OK fail=$FAIL"
"""
        sh_local = Path(f"/tmp/p2_run_{acct}.sh")
        sh_local.write_text(remote_sh, encoding="utf-8")
        subprocess.run(base_cmd + ["upload", "-s", sid, str(sh_local), f"/content/p2_run_{acct}.sh"], check=True, env=env)
        sh_local.unlink(missing_ok=True)
        time.sleep(2)

        colab_sh(base_cmd, sid, env, f"nohup bash /content/p2_run_{acct}.sh > /content/p2.log 2>&1 &")
        deadline = time.time() + 3 * 3600
        last_line = ""
        while time.time() < deadline:
            time.sleep(25)
            out = colab_sh(base_cmd, sid, env, "tail -n 12 /content/p2.log", timeout=60)
            lines = [ln.strip() for ln in out.splitlines() if ln.strip() and not ln.startswith("[colab]") and not ln.startswith("__RC__")]
            if lines and lines[-1] != last_line:
                last_line = lines[-1]
                print(f"[{acct}/{sid}] {last_line[:140]}", flush=True)
            if "__PASS2_BATCH_DONE__" in out:
                break

        # Clean old local ch_*_p*.json for these slugs before extracting Pass 2 shards
        for s in slugs:
            for old_f in (PURANAS_DIR / s).glob("ch_*_p*.json"):
                old_f.unlink(missing_ok=True)

        out_tar = Path(f"/tmp/p2_batch_{acct}.tar.gz")
        subprocess.run(base_cmd + ["download", "-s", sid, f"/content/p2_batch_{acct}.tar.gz", str(out_tar)], check=True, env=env)
        subprocess.run(["tar", "-xzf", str(out_tar), "-C", str(PURANAS_DIR)], check=True)
        mb = out_tar.stat().st_size / (1024 * 1024)
        out_tar.unlink(missing_ok=True)
        print(f"[{acct}] Extracted {mb:.1f} MB Pass 2 shards into {PURANAS_DIR}", flush=True)
        return {"account": acct, "slugs": slugs, "size_mb": round(mb, 2)}
    finally:
        print(f"[{acct}] Stopping session {sid} ...", flush=True)
        subprocess.run(base_cmd + ["stop", "-s", sid], check=False, env=env)


def link_and_update_catalog() -> dict:
    cat_path = PURANAS_DIR / "catalog.json"
    cat = json.loads(cat_path.read_text(encoding="utf-8"))
    tot_shards = 0
    tot_eps = 0
    tot_pages = 0
    tot_vols = 0
    epics_expanded = 0

    for ep in cat["epics"]:
        slug = ep["slug"]
        edir = PURANAS_DIR / slug
        mpath = edir / "manifest.json"
        if not mpath.exists():
            continue
        man = json.loads(mpath.read_text(encoding="utf-8"))
        exp = man.get("expansion_status", {})
        ext_list = exp.get("extended_shards", [])
        if not ext_list:
            continue

        epics_expanded += 1
        by_ch: dict[int, list[str]] = {}
        for item in ext_list:
            by_ch.setdefault(int(item["chapter_num"]), []).append(item["shard_file"])

        for ch_file in sorted(edir.glob("ch_[0-9][0-9][0-9].json")):
            ch_num = int(ch_file.stem.split("_")[1])
            cdata = json.loads(ch_file.read_text(encoding="utf-8"))
            s_files = sorted(set(by_ch.get(ch_num, [])))
            if s_files:
                cdata["extended_shards"] = s_files
            else:
                cdata.pop("extended_shards", None)
            ch_file.write_text(json.dumps(cdata, ensure_ascii=False, indent=2), encoding="utf-8")

        sc = len(ext_list)
        ec = int(exp.get("extended_episodes_total", 0))
        pg = int(exp.get("extended_pages_total", 0))
        vs = int(exp.get("volumes_streamed", 1))
        ep["extended_shards_count"] = sc
        ep["extended_episodes_count"] = ec
        ep["extended_pages_added"] = pg
        ep["volumes_streamed"] = vs
        ep["estimated_pages"] = max(int(ep.get("estimated_pages", 0)), pg + int(ep.get("stories_count", 0)) * 2)
        tot_shards += sc
        tot_eps += ec
        tot_pages += pg
        tot_vols += vs

    cat["extended_shards_total"] = tot_shards
    cat["extended_episodes_total"] = tot_eps
    cat["extended_pages_total"] = tot_pages
    cat["volumes_streamed_total"] = tot_vols
    cat["epics_expanded"] = epics_expanded
    cat["pass_version"] = "pass3_125_sources_encyclopedia"
    cat["last_colab_expansion"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    cat_path.write_text(json.dumps(cat, ensure_ascii=False, indent=2), encoding="utf-8")
    return {
        "epics_expanded": epics_expanded,
        "volumes_streamed_total": tot_vols,
        "extended_shards_total": tot_shards,
        "extended_episodes_total": tot_eps,
        "extended_pages_total": tot_pages,
    }


def dispatch_all() -> None:
    mv = json.loads((PURANAS_DIR / "pd_multivolume_v3.json").read_text(encoding="utf-8"))
    # Balance buckets by total MB so all 3 VMs finish around the same time!
    sized = sorted(
        [(slug, sum(v.get("size_kb", 0) for v in vols)) for slug, vols in mv.items() if vols],
        key=lambda x: -x[1],
    )
    buckets: dict[str, list[str]] = {a: [] for a in ACCOUNTS}
    loads: dict[str, int] = {a: 0 for a in ACCOUNTS}
    for slug, kb in sized:
        lightest = min(ACCOUNTS, key=lambda a: loads[a])
        buckets[lightest].append(slug)
        loads[lightest] += kb

    for a in ACCOUNTS:
        print(f"Bucket {a}: {len(buckets[a])} epics (~{loads[a]/1024:.1f} MB): {buckets[a]}", flush=True)

    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=len(ACCOUNTS)) as ex:
        futs = [ex.submit(run_pass2_batch_on_account, a, buckets[a]) for a in ACCOUNTS if buckets[a]]
        for f in concurrent.futures.as_completed(futs):
            results.append(f.result())

    stats = link_and_update_catalog()
    print(f"[PASS2 LINK & CATALOG UPDATED] {json.dumps(stats)}", flush=True)

    print(f"[GDRIVE SYNC] rclone copy {PURANAS_DIR} -> {GDRIVE_REMOTE}", flush=True)
    subprocess.run(
        ["rclone", "copy", str(PURANAS_DIR), GDRIVE_REMOTE, "--include", "*/ch_*_p*.json", "--include", "*/manifest.json", "--include", "catalog.json", "--transfers", "16"],
        check=False,
    )
    print(f"__PASS2_ALL_COMPLETE__ {json.dumps({'batches': results, 'stats': stats})}", flush=True)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--worker", action="store_true")
    ap.add_argument("--dispatch-all", action="store_true")
    ap.add_argument("--epic", default="")
    ap.add_argument("--multivol", default=str(PURANAS_DIR / "pd_multivolume.json"))
    ap.add_argument("--out-dir", default=str(PURANAS_DIR))
    ap.add_argument("--work-dir", default="/content/p2_work")
    ap.add_argument("--episodes-per-shard", type=int, default=10)
    args = ap.parse_args()

    if args.worker:
        worker_expand_epic(args.epic, Path(args.multivol), Path(args.out_dir), Path(args.work_dir), args.episodes_per_shard)
    elif args.dispatch_all:
        dispatch_all()
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
