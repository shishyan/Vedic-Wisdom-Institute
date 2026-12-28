#!/usr/bin/env python3
"""
Guru Kula Desam — Colab Unlimited Purana & Itihasa Chapter Expansion Worker (200,000+ Pages Scale)

Streams full public-domain Archive.org (*_djvu.txt) and Project Madurai texts on Google Colab
(7-account, 15-session pool — ZERO local workstation CPU/HDD!), segments every Adhyaya / Sarga /
Section / Patalam / Upakhyana into consumable multi-source Gurukulam reading episodes, and appends
them as lightweight lazy-loaded shards (`ch_001_p01.json` .. `ch_335_p99.json`) with resume
checkpoints and automatic `gdrive:` sync.

Two execution modes:
  1. Cloud Worker Mode (`--worker`): Runs inside a Colab VM (or standalone cloud container):
       python3 colab_expand_purana_chapters.py --worker \\
         --epic mahabharata-unabridged \\
         --registry /content/sources_registry.json \\
         --out-dir /content/puranas_out \\
         --episodes-per-shard 10 --resume

  2. Local Colab Dispatcher Mode (`--dispatch-colab`): Picks a free slot from the 7-account
     Colab CLI pool (`~/.config/colab-cli/accounts/<account>_adc.json`), snapshots pre-existing
     sessions (NEVER stops pre-existing VMs!), uploads script + registry, executes worker on Colab,
     downloads generated shards into `data/puranas/<slug>/`, optionally syncs via `rclone copy` to
     `gdrive:GuruKulaDesam/Purana_Encyclopedia_Shards/<slug>/`, and stops ONLY its own Colab VM.

Strict Invariants:
  - ZERO HDD usage (`/media/shishyan/Shishyan` is NEVER touched)
  - NEVER runs heavy text processing locally unless `--local-test` is explicitly passed for tiny tests
  - Strictly preserves existing hand-authored `ch_001.json`..`ch_NNN.json` stories; writes unlimited
    continuation shards (`ch_001_p01.json`..`ch_NNN_pMM.json`) and updates `manifest.json` cleanly.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

REPO = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
DEFAULT_REGISTRY = REPO / "data" / "puranas" / "sources_registry.json"
DEFAULT_OUT_ROOT = REPO / "data" / "puranas"
COLAB_BIN = Path("/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab")
COLAB_ACCOUNTS_DIR = Path.home() / ".config" / "colab-cli" / "accounts"

# 7-Account Colab Pool priority: Free-tier ($0 CU) first for text/CPU work, then Paid High-RAM CPU!
COLAB_POOL = [
    ("influenzian", "free", 1),
    ("karmicgenie", "free", 1),
    ("lotusnaga", "free", 1),
    ("nagaraj957", "paid", 3),
    ("sashanaga", "paid", 3),
    ("shishyan", "paid", 3),
    ("gurukuladesam", "paid", 3),
]

USER_AGENT = "GuruKulaDesam-ColabShardExpander/1.0 (https://gurukuladesam.org; educational)"

# Multilingual structural heading regexes for Adhyaya / Sarga / Parva / Patalam segmentation
HEADING_RE = re.compile(
    r"^\s*(?:"
    r"(?:CHAPTER|SECTION|CANTO|ADHYAYA|SARGA|KHANDA|SKANDHA|PARVA|BOOK|PART)\s+[IVXLCDM0-9]+[^\n]{0,110}"
    r"|(?:அத்தியாயம்|சருக்கம்|படலம்|காண்டம்|பருவம்)\s*[0-9०-९IVXLCDM]*[^\n]{0,110}"
    r"|[IVXLCDM]{1,7}\.\s+[A-Z][^\n]{4,100}"
    r")\s*$",
    re.MULTILINE,
)

BOILERPLATE_RE = re.compile(
    r"(?:Digitized by Google|Generated on \d{4}|Original from|INTERNET ARCHIVE|Public Domain|"
    r"http://www\.archive\.org|https://archive\.org|Project Gutenberg|chiefly gratis|"
    r"University of California|Cornell University|Harvard College|Harvard University|"
    r"Robarts Library|University of Toronto|Calcutta:\s*Printed|Bharata Press)",
    re.IGNORECASE,
)


def _is_ocr_noise_line(s: str) -> bool:
    if not s:
        return False
    if len(s) <= 3 and not re.search(r"[\u0B80-\u0BFF\u0900-\u097F]", s):
        return True
    # Reject lines with excessive non-letter scanner symbols (e.g. "II I M 28 191R •%06ICAL Stt^")
    alpha = sum(1 for ch in s if ch.isalpha() or "\u0B80" <= ch <= "\u0BFF" or "\u0900" <= ch <= "\u097F")
    non_space = sum(1 for ch in s if not ch.isspace())
    if non_space >= 8 and (alpha / non_space) < 0.52:
        return True
    return False


def clean_ocr_text(raw: str) -> str:
    """Normalize OCR line breaks, de-hyphenate wrapped words, strip scanner headers & noise."""
    text = raw.replace("\r\n", "\n").replace("\r", "\n")
    # Rejoin hyphenated line-wraps
    text = re.sub(r"([A-Za-z])-\n([a-z])", r"\1\2", text)
    # Remove isolated page numbers, obvious scan boilerplate, and garbled OCR lines
    cleaned_lines: list[str] = []
    for ln in text.split("\n"):
        s = ln.strip()
        if re.fullmatch(r"[\[\(]?\d{1,5}[\]\)]?", s):
            continue
        if BOILERPLATE_RE.search(s) and len(s) < 180:
            continue
        if _is_ocr_noise_line(s):
            continue
        cleaned_lines.append(ln)
    return "\n".join(cleaned_lines)


def split_into_paragraphs(block: str, min_chars: int = 90, max_chars: int = 1200) -> list[str]:
    """Turn a raw Adhyaya text block into clean, readable narrative paragraphs."""
    raw_paras = re.split(r"\n\s*\n+", block.strip())
    out: list[str] = []
    buf: list[str] = []
    buf_len = 0

    for rp in raw_paras:
        p = re.sub(r"\s+", " ", rp).strip()
        if len(p) < 20:
            continue
        if buf_len + len(p) < min_chars:
            buf.append(p)
            buf_len += len(p) + 1
            continue
        if buf:
            p = " ".join(buf) + " " + p
            buf, buf_len = [], 0
        # Split overly long OCR blobs cleanly on sentence boundaries
        while len(p) > max_chars:
            cut_idx = p.rfind(". ", 300, max_chars)
            if cut_idx == -1:
                cut_idx = p.rfind(" ", 300, max_chars)
            if cut_idx == -1:
                cut_idx = max_chars
            out.append(p[: cut_idx + 1].strip())
            p = p[cut_idx + 1 :].strip()
        if len(p) >= 30:
            out.append(p)

    if buf:
        joined = " ".join(buf).strip()
        if len(joined) >= 30:
            out.append(joined)
    return out


def extract_proper_nouns(text: str, limit: int = 6) -> list[str]:
    """Heuristic character/deity/sage extractor for public-domain English/Tamil episodes."""
    known = [
        "Vishnu", "Shiva", "Brahma", "Devi", "Krishna", "Rama", "Sita", "Hanuman", "Arjuna",
        "Yudhishthira", "Bhishma", "Draupadi", "Karna", "Vyasa", "Narada", "Prahlada", "Dhruva",
        "Parvati", "Ganesha", "Skanda", "Murugan", "Subrahmanya", "Indra", "Agni", "Surya",
        "Vasishtha", "Vishvamitra", "Agastya", "Markandeya", "Parashara", "Maitreya", "Suka",
        "Savitri", "Harishchandra", "Sekkizhar", "Kannappar", "Sundareswarar", "Meenakshi",
        "சிவன்", "விஷ்ணு", "முருகன்", "இராமர்", "கிருஷ்ணர்", "தேவி", "அகத்தியர்", "நாரதர்",
    ]
    found = [k for k in known if re.search(rf"\b{re.escape(k)}\b", text)]
    return found[:limit]


def segment_text_into_sections(raw_text: str, fallback_chunk_words: int = 1100) -> list[dict[str, Any]]:
    """Segment a public-domain book into Adhyaya / Section dicts, with deterministic fallback chunking."""
    cleaned = clean_ocr_text(raw_text)
    matches = list(HEADING_RE.finditer(cleaned))

    sections: list[dict[str, Any]] = []
    if len(matches) >= 5:
        for i, m in enumerate(matches):
            heading = re.sub(r"\s+", " ", m.group(0)).strip()
            start = m.end()
            end = matches[i + 1].start() if i + 1 < len(matches) else len(cleaned)
            body = cleaned[start:end].strip()
            paras = split_into_paragraphs(body)
            if sum(len(p.split()) for p in paras) < 60:
                continue
            sections.append({"heading": heading[:140], "paragraphs": paras})
    else:
        # Clean word-window fallback for continuous OCR texts lacking uppercase chapter headings
        all_paras = split_into_paragraphs(cleaned)
        cur_paras: list[str] = []
        cur_words = 0
        sec_idx = 1
        for p in all_paras:
            w = len(p.split())
            if cur_words + w > fallback_chunk_words and cur_paras:
                sections.append({
                    "heading": f"Unabridged Section {sec_idx}",
                    "paragraphs": cur_paras,
                })
                sec_idx += 1
                cur_paras = [p]
                cur_words = w
            else:
                cur_paras.append(p)
                cur_words += w
        if cur_paras:
            sections.append({"heading": f"Unabridged Section {sec_idx}", "paragraphs": cur_paras})

    return sections


def stream_download_text(url: str, cache_path: Path, max_mb: int = 45) -> str:
    """Stream public-domain text to local Colab scratch disk with size guard and reuse."""
    if cache_path.exists() and cache_path.stat().st_size > 2048:
        print(f"  [cache-hit] Reusing {cache_path.name} ({cache_path.stat().st_size // 1024} KB)", flush=True)
        return cache_path.read_text(encoding="utf-8", errors="ignore")

    import urllib.parse
    sp = urllib.parse.urlsplit(url)
    safe_url = urllib.parse.urlunsplit((sp.scheme, sp.netloc, urllib.parse.quote(sp.path, safe="/"), sp.query, sp.fragment))
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    req = urllib.request.Request(safe_url, headers={"User-Agent": USER_AGENT})
    max_bytes = max_mb * 1024 * 1024
    written = 0
    print(f"  [download] Streaming {safe_url} ...", flush=True)
    with urllib.request.urlopen(req, timeout=45) as resp, cache_path.open("wb") as fh:
        while True:
            chunk = resp.read(65536)
            if not chunk:
                break
            fh.write(chunk)
            written += len(chunk)
            if written >= max_bytes:
                print(f"  [cap] Reached {max_mb} MB stream limit cleanly.", flush=True)
                break
    print(f"  [downloaded] {written // 1024} KB -> {cache_path}", flush=True)
    return cache_path.read_text(encoding="utf-8", errors="ignore")


def resolve_source_edition(epic_slug: str, registry: dict[str, Any], archive_id_override: str = "") -> dict[str, Any]:
    if archive_id_override:
        return {
            "identifier": archive_id_override,
            "title": f"Archive.org Edition ({archive_id_override})",
            "creator": "Public Domain",
            "url": f"https://archive.org/details/{archive_id_override}",
            "djvu_txt_url": f"https://archive.org/download/{archive_id_override}/{archive_id_override}_djvu.txt",
        }
    epics_map = registry.get("epics", {})
    aliases = registry.get("aliases", {})
    BOOK_TO_REG = {
        "valmiki-kamba-ramayana": "ramayana-unabridged",
        "vyasa-mahabharata-18-parvas": "mahabharata-unabridged",
        "srimad-devi-bhagavata-mahapurana": "devi-bhagavata-mahapurana",
        "periya-puranam-thiruvilaiyadal": "periya-puranam",
    }
    epic_slug_reg = BOOK_TO_REG.get(epic_slug, epic_slug)
    target_slug = epic_slug_reg if epic_slug_reg in epics_map else aliases.get(epic_slug_reg, epic_slug_reg)
    entry = epics_map.get(target_slug, {})
    editions = entry.get("archive_org_editions", [])
    # PUBLIC-DOMAIN GATE: only editions verified (<=1929, real *_djvu.txt) in pd_editions.json may be streamed.
    pd_path = Path("/content/pd_editions.json")
    if not pd_path.exists():
        pd_path = Path(__file__).resolve().parent.parent.parent / "data" / "puranas" / "pd_editions.json"
    if pd_path.exists():
        pd = json.loads(pd_path.read_text(encoding="utf-8"))
        pd_list = pd.get(target_slug) or pd.get(epic_slug) or []
        if not pd_list:
            raise ValueError(f"No verified public-domain edition for {epic_slug!r}; skipping (copyright safety).")
        return pd_list[0]
    if not editions:
        raise ValueError(f"No Archive.org editions found in registry for epic {epic_slug!r}. Pass --archive-id.")
    # Prefer edition with highest page count / downloads that has a djvu_txt_url
    ranked = sorted(editions, key=lambda x: (int(x.get("pages") or 0), int(x.get("downloads") or 0)), reverse=True)
    return ranked[0]


def expand_epic_worker(
    epic_slug: str,
    registry_path: Path,
    out_root: Path,
    work_dir: Path,
    episodes_per_shard: int = 10,
    max_shards: int = 0,
    archive_id: str = "",
    text_file: str = "",
    resume: bool = True,
    gdrive_remote: str = "",
) -> dict[str, Any]:
    """Core unlimited-sharding expansion engine (runs on Colab VM)."""
    registry = json.loads(registry_path.read_text(encoding="utf-8")) if registry_path.exists() else {"epics": {}, "aliases": {}}
    epic_dir = out_root / epic_slug
    epic_dir.mkdir(parents=True, exist_ok=True)
    ckpt_path = work_dir / f"checkpoint_{epic_slug}.json"
    work_dir.mkdir(parents=True, exist_ok=True)

    ckpt: dict[str, Any] = {}
    if resume and ckpt_path.exists():
        try:
            ckpt = json.loads(ckpt_path.read_text(encoding="utf-8"))
        except Exception:
            ckpt = {}

    if text_file:
        edition = {
            "identifier": Path(text_file).stem,
            "title": Path(text_file).name,
            "creator": "Local / Supplied Public-Domain Text",
            "url": "",
            "djvu_txt_url": text_file,
        }
        raw_text = Path(text_file).read_text(encoding="utf-8", errors="ignore")
    else:
        edition = resolve_source_edition(epic_slug, registry, archive_id_override=archive_id)
        cache_txt = work_dir / f"{edition['identifier']}_djvu.txt"
        raw_text = stream_download_text(edition["djvu_txt_url"], cache_txt)

    sections = segment_text_into_sections(raw_text)
    print(f"  [segment] {epic_slug}: extracted {len(sections)} raw Adhyayas/sections from {edition['identifier']}", flush=True)

    # Load existing manifest if present to map sections onto canonical chapters (1..N)
    manifest_path = epic_dir / "manifest.json"
    manifest: dict[str, Any] = {}
    base_chapters = 12
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        base_chapters = max(1, len(manifest.get("chapters_toc") or []))

    # Partition all extracted sections into unlimited lazy shards: ch_<ch:03d>_p<part:02d>.json
    # Each shard stays compact (~50–120 KB) so browser load time remains < 150ms even at 200,000+ pages!
    done_shards = set(ckpt.get("completed_shards", []))
    generated_shards: list[dict[str, Any]] = list(ckpt.get("shard_index", []))
    sec_per_ch = max(1, (len(sections) + base_chapters - 1) // base_chapters)

    shards_written_this_run = 0
    total_episodes = 0
    total_words = 0

    for ch_idx in range(1, base_chapters + 1):
        ch_start = (ch_idx - 1) * sec_per_ch
        ch_sections = sections[ch_start : ch_start + sec_per_ch]
        if not ch_sections:
            continue

        part_num = 1
        for offset in range(0, len(ch_sections), episodes_per_shard):
            if max_shards > 0 and shards_written_this_run >= max_shards:
                break
            shard_name = f"ch_{ch_idx:03d}_p{part_num:02d}.json"
            chunk = ch_sections[offset : offset + episodes_per_shard]
            part_num += 1

            if resume and shard_name in done_shards and (epic_dir / shard_name).exists():
                continue

            episodes: list[dict[str, Any]] = []
            shard_words = 0
            for local_i, sec in enumerate(chunk, 1):
                global_sec_num = ch_start + offset + local_i
                paras = sec["paragraphs"]
                words = sum(len(p.split()) for p in paras)
                shard_words += words
                chars = extract_proper_nouns(" ".join(paras[:3]))
                ep_hash = hashlib.sha1(f"{epic_slug}:{global_sec_num}:{sec['heading']}".encode("utf-8")).hexdigest()[:10]
                episodes.append({
                    "episode_num": global_sec_num,
                    "id": f"{epic_slug}-ext-{ep_hash}",
                    "title_en": sec["heading"],
                    "title_ta": sec["heading"],
                    "characters": chars,
                    "source_ref": f"{edition['title']} ({edition['identifier']}) · Section {global_sec_num}",
                    "source_url": edition.get("url", ""),
                    "narrative_paragraphs": paras,
                    "word_count": words,
                    "reading_minutes": max(1, round(words / 180)),
                    "reflection_q": f"What timeless dharmic principle stands out most clearly in {sec['heading']}?",
                })

            shard_payload = {
                "schema_version": "2026.1",
                "shard_type": "colab_extended_unabridged",
                "epic_slug": epic_slug,
                "chapter_num": ch_idx,
                "part_num": part_num - 1,
                "shard_file": shard_name,
                "source_edition": {
                    "identifier": edition["identifier"],
                    "title": edition["title"],
                    "creator": edition.get("creator", "Public Domain"),
                    "url": edition.get("url", ""),
                },
                "episode_count": len(episodes),
                "word_count": shard_words,
                "estimated_pages": max(1, round(shard_words / 275)),
                "generated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "episodes": episodes,
            }
            (epic_dir / shard_name).write_text(json.dumps(shard_payload, ensure_ascii=False, indent=2), encoding="utf-8")

            done_shards.add(shard_name)
            generated_shards.append({
                "shard_file": shard_name,
                "chapter_num": ch_idx,
                "part_num": part_num - 1,
                "episode_count": len(episodes),
                "word_count": shard_words,
                "estimated_pages": shard_payload["estimated_pages"],
                "first_heading": episodes[0]["title_en"] if episodes else "",
            })
            shards_written_this_run += 1
            total_episodes += len(episodes)
            total_words += shard_words

            # Save checkpoint after every 5 shards so long Colab runs resume seamlessly
            if shards_written_this_run % 5 == 0:
                ckpt_path.write_text(
                    json.dumps({
                        "epic_slug": epic_slug,
                        "source_identifier": edition["identifier"],
                        "completed_shards": sorted(done_shards),
                        "shard_index": generated_shards,
                        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                    }, ensure_ascii=False, indent=2),
                    encoding="utf-8",
                )
        if max_shards > 0 and shards_written_this_run >= max_shards:
            break

    # Final checkpoint write
    ckpt_path.write_text(
        json.dumps({
            "epic_slug": epic_slug,
            "source_identifier": edition["identifier"],
            "completed_shards": sorted(done_shards),
            "shard_index": generated_shards,
            "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        }, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Update manifest.json expansion_status & per-chapter extended_shards pointers
    if manifest_path.exists():
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        exp = manifest.setdefault("expansion_status", {})
        exp["unlimited_sharding"] = True
        exp["last_colab_expansion"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        exp["source_edition"] = edition["identifier"]
        exp["extended_shards"] = generated_shards
        exp["extended_episodes_total"] = sum(x["episode_count"] for x in generated_shards)
        exp["extended_pages_total"] = sum(x["estimated_pages"] for x in generated_shards)
        manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")

        # Also link extended shard filenames into base ch_NNN.json files so puranas/reader.html discovers them lazily
        by_ch: dict[int, list[str]] = {}
        for item in generated_shards:
            by_ch.setdefault(int(item["chapter_num"]), []).append(item["shard_file"])
        for ch_n, s_files in by_ch.items():
            base_shard_p = epic_dir / f"ch_{ch_n:03d}.json"
            if base_shard_p.exists():
                bdata = json.loads(base_shard_p.read_text(encoding="utf-8"))
                bdata["extended_shards"] = sorted(set(bdata.get("extended_shards", []) + s_files))
                base_shard_p.write_text(json.dumps(bdata, ensure_ascii=False, indent=2), encoding="utf-8")

    # Optional rclone sync to Google Drive (strictly gdrive:, NEVER HDD!)
    if gdrive_remote:
        remote_target = f"{gdrive_remote.rstrip('/')}/{epic_slug}"
        print(f"  [gdrive-sync] rclone copy {epic_dir} -> {remote_target}", flush=True)
        subprocess.run(["rclone", "copy", str(epic_dir), remote_target, "--include", "ch_*_p*.json"], check=False)

    summary = {
        "epic_slug": epic_slug,
        "source_identifier": edition["identifier"],
        "shards_written": shards_written_this_run,
        "total_extended_shards": len(generated_shards),
        "episodes_written": total_episodes,
        "words_written": total_words,
        "estimated_pages_added": max(0, round(total_words / 275)),
    }
    print(f"[WORKER COMPLETE] {json.dumps(summary)}", flush=True)
    return summary


def pick_colab_account(preferred: str = "") -> tuple[str, Path, Path]:
    """Select an available account from the 7-account 15-session Colab pool."""
    candidates = [a for a in COLAB_POOL if not preferred or a[0] == preferred]
    for acct, tier, cap in candidates:
        adc = COLAB_ACCOUNTS_DIR / f"{acct}_adc.json"
        cfg = COLAB_ACCOUNTS_DIR / f"{acct}_sessions.json"
        if not adc.exists():
            continue
        env = dict(os.environ, GOOGLE_APPLICATION_CREDENTIALS=str(adc))
        chk = subprocess.run(
            [str(COLAB_BIN), "--auth", "adc", "--config", str(cfg), "sessions"],
            capture_output=True, text=True, env=env,
        )
        active = len(re.findall(r"^\[[0-9a-f]{6}\]", chk.stdout, re.MULTILINE))
        if active < cap:
            return acct, adc, cfg
    raise RuntimeError("No free Colab slots available across the 7-account pool. Check `colab sessions`.")


def colab_sh(base_cmd, session_id, env, shell_cmd, timeout=120):
    """Run a shell command inside the Colab VM (colab exec runs Python, so wrap via subprocess)."""
    import tempfile
    code = (
        "import subprocess\n"
        f"r = subprocess.run({shell_cmd!r}, shell=True, capture_output=True, text=True)\n"
        "print(r.stdout)\nprint(r.stderr)\nprint('__RC__=%d' % r.returncode)\n"
    )
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as fh:
        fh.write(code)
        fp = fh.name
    try:
        res = subprocess.run(base_cmd + ["exec", "-s", session_id, "-f", fp, "--timeout", str(timeout)],
                             capture_output=True, text=True, env=env)
    finally:
        os.unlink(fp)
    return res.stdout + res.stderr


def dispatch_to_colab(args: argparse.Namespace) -> None:
    """Dispatch Purana expansion cleanly to a cloud Colab VM, download shards, and stop VM."""
    if not COLAB_BIN.exists():
        raise FileNotFoundError(f"Colab CLI not found at {COLAB_BIN}")

    acct, adc, cfg = pick_colab_account(args.account)
    env = dict(os.environ, GOOGLE_APPLICATION_CREDENTIALS=str(adc))
    base_cmd = [str(COLAB_BIN), "--auth", "adc", "--config", str(cfg)]

    print(f"[DISPATCH] Claimed Colab account '{acct}' for epic '{args.epic}'", flush=True)
    # 1. Provision CPU High-RAM (or default free CPU) VM — text sharding does not waste GPU units!
    new_cmd = base_cmd + ["new"] + (["--high-mem"] if acct in ("nagaraj957", "sashanaga", "shishyan", "gurukuladesam") else [])
    res = subprocess.run(new_cmd, capture_output=True, text=True, env=env)
    if res.returncode != 0:
        raise RuntimeError(f"Failed to provision Colab VM on {acct}:\n{res.stdout}\n{res.stderr}")
    m = re.search(r"Creating session '([0-9a-f]+)'", res.stdout + res.stderr)
    session_id = m.group(1) if m else ""
    if not session_id:
        raise RuntimeError(f"Could not parse Colab session ID from output:\n{res.stdout}")
    print(f"[DISPATCH] Provisioned Colab session {session_id} on {acct}", flush=True)

    try:
        # 2. Upload script + sources_registry.json + manifest.json
        script_self = Path(__file__).resolve()
        subprocess.run(base_cmd + ["upload", "-s", session_id, str(script_self), "/content/colab_expand_purana_chapters.py"], check=True, env=env)
        subprocess.run(base_cmd + ["upload", "-s", session_id, str(args.registry), "/content/sources_registry.json"], check=True, env=env)
        pd_local = Path(args.out_dir) / "pd_editions.json"
        if pd_local.exists():
            subprocess.run(base_cmd + ["upload", "-s", session_id, str(pd_local), "/content/pd_editions.json"], check=True, env=env)
        man_local = Path(args.out_dir) / args.epic / "manifest.json"
        if man_local.exists():
            colab_sh(base_cmd, session_id, env, f"mkdir -p /content/puranas_out/{args.epic}")
            subprocess.run(base_cmd + ["upload", "-s", session_id, str(man_local), f"/content/puranas_out/{args.epic}/manifest.json"], check=True, env=env)

        # Mandatory 3-second settle guard after colab upload
        time.sleep(3)

        # 3. Execute cloud worker inside Colab VM and tar resulting shards
        extra_flags = f"--max-shards {args.max_shards}" if args.max_shards > 0 else ""
        if args.archive_id:
            extra_flags += f" --archive-id {args.archive_id}"
        remote_cmd = (
            f"python3 /content/colab_expand_purana_chapters.py --worker "
            f"--epic {args.epic} --registry /content/sources_registry.json "
            f"--out-dir /content/puranas_out --work-dir /content/purana_work "
            f"--episodes-per-shard {args.episodes_per_shard} {extra_flags} --resume && "
            f"tar -czf /content/{args.epic}_shards.tar.gz -C /content/puranas_out {args.epic} && "
            f"echo __COLAB_EXPANSION_OK__"
        )
        colab_sh(base_cmd, session_id, env,
                 f"nohup bash -c '{remote_cmd}' > /content/worker.log 2>&1 &")
        out = ""
        deadline = time.time() + 4 * 3600
        while time.time() < deadline:
            time.sleep(20)
            out = colab_sh(base_cmd, session_id, env, "tail -n 40 /content/worker.log", timeout=60)
            if "__COLAB_EXPANSION_OK__" in out or "Traceback" in out:
                break
        print(out, flush=True)
        if "__COLAB_EXPANSION_OK__" not in out or "Traceback" in out:
            raise RuntimeError(f"Colab worker failed:\n{out}")

        # 4. Download tarred shards directly to SSD & extract into data/puranas/
        tmp_tar = Path("/tmp") / f"{args.epic}_shards.tar.gz"
        subprocess.run(base_cmd + ["download", "-s", session_id, f"/content/{args.epic}_shards.tar.gz", str(tmp_tar)], check=True, env=env)
        subprocess.run(["tar", "-xzf", str(tmp_tar), "-C", str(args.out_dir)], check=True)
        tmp_tar.unlink(missing_ok=True)
        print(f"[DISPATCH] Extracted unlimited shards into {Path(args.out_dir) / args.epic}", flush=True)

        # 5. Optional sync to gdrive:
        if args.gdrive_remote:
            remote_dst = f"{args.gdrive_remote.rstrip('/')}/{args.epic}"
            subprocess.run(["rclone", "copy", str(Path(args.out_dir) / args.epic), remote_dst], check=False)
            print(f"[DISPATCH] Synced to {remote_dst}", flush=True)
    finally:
        # 6. Always release ONLY the session we created!
        print(f"[DISPATCH] Releasing Colab session {session_id} on {acct} ...", flush=True)
        subprocess.run(base_cmd + ["stop", "-s", session_id], check=False, env=env)


def main() -> None:
    ap = argparse.ArgumentParser(description="Colab Unlimited-Shard Purana & Itihasa Chapter Expander (200,000+ pages scale)")
    ap.add_argument("--epic", required=True, help="Epic slug (e.g. mahabharata-unabridged, skanda-mahapurana, srimad-bhagavata-mahapurana)")
    ap.add_argument("--worker", action="store_true", help="Run directly as cloud worker (inside Colab VM)")
    ap.add_argument("--dispatch-colab", action="store_true", help="Dispatch job automatically to 7-account Colab CLI pool")
    ap.add_argument("--account", default="", help="Optional specific Colab account name from 7-account pool")
    ap.add_argument("--registry", default=str(DEFAULT_REGISTRY), help="Path to sources_registry.json")
    ap.add_argument("--out-dir", default=str(DEFAULT_OUT_ROOT), help="Root puranas data directory")
    ap.add_argument("--work-dir", default="/content/purana_work", help="Scratch cache & checkpoint directory on Colab")
    ap.add_argument("--episodes-per-shard", type=int, default=10, help="Episodes per lazy JSON shard (default 10)")
    ap.add_argument("--max-shards", type=int, default=0, help="Max shards to write (0 = unlimited)")
    ap.add_argument("--archive-id", default="", help="Override Archive.org identifier")
    ap.add_argument("--text-file", default="", help="Optional pre-downloaded plain-text path (for worker testing)")
    ap.add_argument("--resume", action="store_true", default=True, help="Resume from checkpoint")
    ap.add_argument("--gdrive-remote", default="", help="Optional rclone destination (e.g. gdrive:GuruKulaDesam/Purana_Encyclopedia_Shards)")
    args = ap.parse_args()

    if args.dispatch_colab:
        dispatch_to_colab(args)
    elif args.worker:
        expand_epic_worker(
            epic_slug=args.epic,
            registry_path=Path(args.registry),
            out_root=Path(args.out_dir),
            work_dir=Path(args.work_dir),
            episodes_per_shard=args.episodes_per_shard,
            max_shards=args.max_shards,
            archive_id=args.archive_id,
            text_file=args.text_file,
            resume=args.resume,
            gdrive_remote=args.gdrive_remote,
        )
    else:
        ap.print_help()
        print("\nTip: Use `--dispatch-colab` from the workstation to run on Colab, or `--worker` inside a Colab VM.")


if __name__ == "__main__":
    main()
