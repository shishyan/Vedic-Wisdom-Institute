#!/usr/bin/env python3
"""Render 100% SILENT (-an, zero audio track) 1080p Teacher Lotus Thirukkural Chapter Videos on Colab Cloud.

Designed specifically for live voiceover recording (wife reads naturally over the video)
AND future ElevenLabs Lotus voiceover alignment:
  - 100% SILENT MP4 (`--muted` + `audioFile: ""` + `-an` guaranteed)
  - 6-Slide Chapter Structure:
      1. Intro (Paal · Iyal · Adhikaram · 10-Kural Overview)
      2. Kural Essence (Featured Kural + Conscience/Illara Dharma Essence)
      3. Story 1 (Perspective A — 3 paragraphs + curated artwork)
      4. Story 2 (Perspective B — contrasting vantage point + curated artwork)
      5. 4D & 6 Acts (Duty -> Dignity -> Discipline -> Divinity + Veeduperu)
      6. Reflection (Family conscience question + daily practice + Teacher Lotus medallion)
  - Comfortable human-reading teleprompter pacing (~10.5 Tamil chars/sec + [PAUSE:x.xx] cues)
  - Multi-account 7-Colab-pool shard support (`--chapters 1-10`, `--account gurukuladesam`, etc.)
  - Uploads silent 1080p MP4s to Google Drive (`rclone copy`) + merges clickable embed links.
"""
from __future__ import annotations

import argparse
import fcntl
import json
import math
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

SITE_ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MASTER_JSON = SITE_ROOT / "data/thirukkural_133_master.json"
CHAPTERS_ART_DIR = SITE_ROOT / "assets/chapters"
GFLOW_1330_IMG_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/Assets/thirukkural-1330-categorized/images")
VIDEO_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Videos/Thirukkural_133_Silent_Classes")
PROJECT_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/Vedic_777_Books/online_classes/gkd_classroom_v4")
COLAB_BIN = "/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab"
ACCOUNTS_DIR = Path.home() / ".config/colab-cli/accounts"
RCLONE_CONF = Path.home() / ".config/rclone/rclone.conf"
GDRIVE_MOUNT_PREFIX = "/home/shishyan/GoogleDrive_GuruKulaDesam/"
SHARED_DRIVE_ASSETS = {
    "public/bg_mountain_waterfalls.mp4": "gdrive:Vedic_777_Books/online_classes/gkd_classroom_v4/public/bg_mountain_waterfalls.mp4",
    "public/logo_intro.mp4": "gdrive:Vedic_777_Books/online_classes/gkd_classroom_v4/public/logo_intro.mp4",
}

FPS = 30
INTRO_LEAD = 3.0
OUTRO_HOLD = 2.5
READING_CPS = 10.5  # comfortable natural human voiceover reading speed in Tamil

PAID_ACCOUNTS = {"shishyan", "sashanaga", "nagaraj957", "gurukuladesam"}
ACCOUNT_PRIORITY = [
    ("gurukuladesam", ["high-mem"]),
    ("nagaraj957", ["high-mem"]),
    ("sashanaga", ["high-mem"]),
    ("shishyan", ["high-mem"]),
    ("lotusnaga", ["cpu"]),
    ("influenzian", ["cpu"]),
    ("karmicgenie", ["cpu"]),
]

# Curated high-resolution Tamil heritage & dharma illustrations rotated deterministically across chapters
CURATED_ART = {
    "arathuppal": [
        "thirukkural_valluvar.jpg",
        "dharma_01_morning_parent_reverence.jpg",
        "dharma_04_feeding_hungry_guest.jpg",
        "dharma_07_family_evening_thevaram.jpg",
        "dharma_02_kolam_courtyard_sanctity.jpg",
        "dharma_05_annadhanam_guest_feeding.jpg",
        "dharma_06_cow_calf_gopuja.jpg",
        "dharma_11_ahimsa_protecting_creatures.jpg",
        "dharma_15_planting_shade_trees.jpg",
        "dharma_16_water_charity_thanneer_panthal.jpg",
        "dharma_18_forgiveness_resolving_dispute.jpg",
        "dharma_19_frugal_noble_living.jpg",
    ],
    "porutpal": [
        "dharma_17_learning_scriptures_olai_chuvadi.jpg",
        "gentle_justice_governance.jpg",
        "chola_anicut_engineers.jpg",
        "disciples_under_sacred_tree.jpg",
        "dharma_09_guru_dakshina_reverence.jpg",
        "dharma_10_truthful_merchant_dharma.jpg",
        "dharma_08_satvik_food_preparation.jpg",
        "agrarian_abundance.jpg",
        "grade3_avvaiyar_athiyaman_amla.jpg",
        "grade10_temple_chariot_festival.jpg",
        "dharma_13_temple_service_uzhavaram.jpg",
        "dharma_20_peaceful_fulfillment_old_age.jpg",
    ],
    "kamathuppal": [
        "dharma_12_mutual_respect_spouses.jpg",
        "dharma_07_joint_family_evening_thevaram.jpg",
        "dharma_04_garland_making_puja.jpg",
        "dharma_02_kolam_courtyard_sanctity.jpg",
        "dharma_08_elder_care_veneration.jpg",
        "dharma_18_forgiveness_resolving_dispute.jpg",
        "grade12_grihastha_nirvana.jpg",
        "gurukulam_sacred_refuge.jpg",
    ],
}


def ts():
    return time.strftime("%H:%M:%S")


def parse_chapter_spec(spec: str) -> list[int]:
    out = set()
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        if "-" in part:
            a, b = part.split("-", 1)
            for x in range(int(a), int(b) + 1):
                if 1 <= x <= 133:
                    out.add(x)
        else:
            x = int(part)
            if 1 <= x <= 133:
                out.add(x)
    return sorted(out)


def parse_script_units(script_ta: str) -> list[tuple[str, float]]:
    parts = re.split(r"\[PAUSE:([0-9.]+)\]", script_ta.strip())
    units = []
    i = 0
    while i < len(parts):
        txt = parts[i].strip()
        p = float(parts[i + 1]) if (i + 1) < len(parts) else 0.75
        if txt:
            units.append((txt, p))
        i += 2
    return units


def estimate_teleprompter_timeline(units: list[tuple[str, float]], intro_lead: float):
    """Build smooth human-reading spans & bottom teleprompter cues (no audio needed)."""
    spans = []
    cues = []
    t = 0.0
    for txt, pause_s in units:
        dur = max(2.8, len(txt) / READING_CPS)
        s, e = t, t + dur
        spans.append((s, e))

        # Split into readable teleprompter lines (<= 74 chars each)
        raw_sents = [x.strip() for x in re.split(r"(?<=[.?!;])\s+", txt) if x.strip()]
        chunks = []
        for sent in raw_sents:
            if len(sent) > 78:
                words = sent.split()
                cur = []
                for w in words:
                    cur.append(w)
                    if len(" ".join(cur)) >= 60:
                        chunks.append(" ".join(cur))
                        cur = []
                if cur:
                    chunks.append(" ".join(cur))
            else:
                chunks.append(sent)
        tot_ch = sum(max(1, len(c)) for c in chunks)
        ct = s
        for c in chunks:
            cd = dur * (max(1, len(c)) / tot_ch)
            cues.append({
                "start": round(intro_lead + ct, 2),
                "end": round(intro_lead + min(e, ct + cd), 2),
                "text": c,
            })
            ct += cd
        t = e + pause_s

    audio_dur = max(30.0, t)
    return spans, cues, audio_dur


def synth_gentle_rms(total_dur: float, intro_lead: float, cues: list[dict]) -> list[float]:
    """Gentle synthetic pulse during cue spans so Teacher Lotus's medallion breathes warmly even in silent mode."""
    n = int(math.ceil(total_dur * FPS))
    rms = [0.0] * n
    for c in cues:
        f0 = max(int(intro_lead * FPS), int(c["start"] * FPS))
        f1 = min(n, int(c["end"] * FPS))
        for fi in range(f0, f1):
            t_sec = fi / FPS
            rms[fi] = round(0.32 + 0.22 * (0.5 + 0.5 * math.sin(t_sec * 4.2)), 3)
    return rms


def pick_chapter_images(ch: int, paal_ta: str) -> tuple[str, str, str, str]:
    key = "arathuppal" if "அற" in paal_ta else ("porutpal" if "பொருட்" in paal_ta else "kamathuppal")
    pool = CURATED_ART[key]
    gflow = GFLOW_1330_IMG_DIR / f"ch_{ch:03d}/gflow_01.jpg"
    verse_img = str(gflow) if gflow.exists() else str(CHAPTERS_ART_DIR / pool[(ch * 3) % len(pool)])
    story1_img = str(CHAPTERS_ART_DIR / pool[(ch * 3 + 1) % len(pool)])
    story2_img = str(CHAPTERS_ART_DIR / pool[(ch * 3 + 2) % len(pool)])
    moral_img = str(CHAPTERS_ART_DIR / pool[(ch * 3 + 4) % len(pool)])
    return verse_img, story1_img, story2_img, moral_img


def build_silent_props(chapters_list: list[int]) -> list[Path]:
    master = json.loads(MASTER_JSON.read_text(encoding="utf-8"))
    by_ch = {int(c["ch"]): c for c in master["chapters"]}
    props_dir = VIDEO_DIR / "props"
    props_dir.mkdir(parents=True, exist_ok=True)
    built = []

    for ch in chapters_list:
        c = by_ch.get(ch)
        if not c:
            raise KeyError(f"Chapter {ch} missing from {MASTER_JSON}")
        lid = f"tk_ch{ch:03d}_silent"
        units = parse_script_units(c["voiceover_script_ta"])
        spans, cues, speech_dur = estimate_teleprompter_timeline(units, INTRO_LEAD)
        total_dur = round(INTRO_LEAD + speech_dur + OUTRO_HOLD, 2)
        rms = synth_gentle_rms(total_dur, INTRO_LEAD, cues)

        # Map 6 slides proportionally onto speech timeline (aligned to unit boundaries when available)
        # 0: intro (~10%), 1: verse/essence (~16%), 2: story1 (~27%), 3: story2 (~27%), 4: 4D moral (~12%), 5: reflect (~8%)
        def snap_time(target_frac: float) -> float:
            target_t = speech_dur * target_frac
            best = target_t
            best_d = 1e9
            for _, ue in spans[:-1]:
                if abs(ue - target_t) < best_d:
                    best_d = abs(ue - target_t)
                    best = ue
            return INTRO_LEAD + best

        t1 = snap_time(0.11)
        t2 = max(t1 + 8.0, snap_time(0.26))
        t3 = max(t2 + 18.0, snap_time(0.54))
        t4 = max(t3 + 18.0, snap_time(0.81))
        t5 = max(t4 + 10.0, snap_time(0.92))
        t5 = min(total_dur - 5.0, t5)

        segments = [
            {"kind": "intro", "moduleIdx": 0, "start": round(INTRO_LEAD, 2), "end": round(t1, 2)},
            {"kind": "verse", "moduleIdx": 1, "start": round(t1, 2), "end": round(t2, 2)},
            {"kind": "story", "moduleIdx": 2, "start": round(t2, 2), "end": round(t3, 2)},
            {"kind": "story2", "moduleIdx": 3, "start": round(t3, 2), "end": round(t4, 2)},
            {"kind": "moral", "moduleIdx": 4, "start": round(t4, 2), "end": round(t5, 2)},
            {"kind": "reflect", "moduleIdx": 5, "start": round(t5, 2), "end": round(total_dur, 2)},
        ]

        s1 = c["story_1"]
        s2 = c["story_2"]
        fd = c["four_d"]
        verse_img, story1_img, story2_img, moral_img = pick_chapter_images(ch, c["paal_ta"])

        props = {
            "lessonId": lid,
            "classCode": f"GKD-CH{ch:03d}",
            "stageTa": f"{c['paal_ta']} • {c['iyal_ta']} • குறள் {c['kural_range']}",
            "bookTitleTa": "திருக்குறள் 133 அதிகார வகுப்புகள்",
            "chapterNum": ch,
            "chapterTitleTa": c["adhikaram_ta"],
            "lessonCode": f"CH-{ch:03d}",
            "lessonTitleTa": f"அதிகாரம் {ch}: {c['adhikaram_ta']}",
            "lessonTitleEn": f"Adhikaram {ch}: {c['adhikaram_en']} (Kurals {c['kural_range']})",
            "verseTa": c["featured_kural_ta"],
            "meaningTa": c["chapter_essence_ta"],
            "translitEn": c["featured_kural_translit"],
            "sourceTa": f"திருக்குறள் • அதிகாரம் {ch} ({c['adhikaram_ta']}) • குறள் {c['featured_kural_num']}",
            "storyTitleTa": s1["title_ta"],
            "storyPerspectiveTa": s1["perspective_ta"],
            "storyParagraphs": s1["paragraphs_ta"],
            "story2TitleTa": s2["title_ta"],
            "story2PerspectiveTa": s2["perspective_ta"],
            "story2Paragraphs": s2["paragraphs_ta"],
            "story2Image": f"media/{lid}_story2.jpg",
            "story2CaptionTa": f"பார்வை 2 • {s2['title_ta']}",
            "storyMoralTa": c["conscience_duty_lens_ta"],
            "dutyKadamai": fd.get("duty", ""),
            "dutyKanniyam": fd.get("dignity", ""),
            "dutyKattuppadu": fd.get("discipline", ""),
            "dutyDivinity": fd.get("divinity", ""),
            "dailyAction": c["daily_action_ta"],
            "reflectQuestionTa": c["reflect_question_ta"],
            "teacherNameTa": "ஆசிரியை தாமரை",
            "teacherRoleTa": "திருக்குறள் ஆசிரியை • குரு குல தேசம்",
            "teacherAvatar": "images/teacher_lotus_ref2.jpg",
            "audioFile": "",
            "silentVoiceoverMode": True,
            "verseImage": f"media/{lid}_verse.jpg",
            "verseCaptionTa": f"அதிகாரம் {ch} • {c['adhikaram_ta']}",
            "storyImage": f"media/{lid}_story1.jpg",
            "storyCaptionTa": f"பார்வை 1 • {s1['title_ta']}",
            "moralImage": f"media/{lid}_moral.jpg",
            "moralCaptionTa": "கடமை • கண்ணியம் • கட்டுப்பாடு • தெய்வீகம்",
            "introLeadSec": INTRO_LEAD,
            "outroHoldSec": OUTRO_HOLD,
            "audioDurationSec": round(speech_dur, 2),
            "totalDurationSec": total_dur,
            "segments": segments,
            "subCues": cues,
            "rms30fps": rms,
            "_localSources": {
                "verseImage": verse_img,
                "story1Image": story1_img,
                "story2Image": story2_img,
                "moralImage": moral_img,
            },
        }
        p_out = props_dir / f"{lid}.json"
        p_out.write_text(json.dumps(props, ensure_ascii=False, indent=2), encoding="utf-8")
        built.append(p_out)
        print(f"Built silent props -> {p_out.name} ({total_dur:.1f}s, {len(cues)} teleprompter cues)")
    return built


def colab_cmd(account: str, args: list[str], timeout: int = 300, check: bool = True, stream: bool = False):
    env = os.environ.copy()
    env["GOOGLE_APPLICATION_CREDENTIALS"] = str(ACCOUNTS_DIR / f"{account}_adc.json")
    cfg = str(ACCOUNTS_DIR / f"{account}_sessions.json")
    cmd = [COLAB_BIN, "--auth", "adc", "--config", cfg] + args
    if stream:
        p = subprocess.Popen(cmd, env=env, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
        out_lines = []
        for line in p.stdout:
            sys.stdout.write(line)
            sys.stdout.flush()
            out_lines.append(line)
            if "RuntimeError: Connection was lost." in line:
                try:
                    p.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    p.kill()
                break
        rc = p.wait()
        out = "".join(out_lines)
        if check and rc != 0:
            raise RuntimeError(f"colab {' '.join(args)} failed (rc={rc})")
        return rc, out
    try:
        r = subprocess.run(cmd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=timeout)
    except subprocess.TimeoutExpired:
        if check:
            raise
        return 124, f"timeout after {timeout}s"
    if check and r.returncode != 0:
        raise RuntimeError(f"colab {' '.join(args)} failed (rc={r.returncode}): {r.stdout[-500:]}")
    return r.returncode, r.stdout


def parse_sids(sessions_out: str) -> set[str]:
    return set(re.findall(r"\[([a-f0-9]{6,10})\]", sessions_out))


def provision_colab(preferred: str = "auto") -> tuple[str, str]:
    order = ACCOUNT_PRIORITY if preferred == "auto" else [x for x in ACCOUNT_PRIORITY if x[0] == preferred]
    if not order:
        order = [(preferred, ["high-mem", "t4-hm", "l4"] if preferred in PAID_ACCOUNTS else ["t4", "cpu"])]
    for acct, gpus in order:
        if not (ACCOUNTS_DIR / f"{acct}_adc.json").exists():
            continue
        lock_path = f"/tmp/gkd_tk133_colab_{acct}.lock"
        with open(lock_path, "w") as lf:
            fcntl.flock(lf, fcntl.LOCK_EX)
            try:
                rc, pre_out = colab_cmd(acct, ["sessions"], timeout=30, check=False)
                if rc != 0:
                    continue
                pre_sids = parse_sids(pre_out)
                cap = 3 if acct in PAID_ACCOUNTS else 1
                if len(pre_sids) >= cap:
                    continue
                for gpu in gpus:
                    if gpu == "high-mem":
                        new_args = ["new", "--high-mem"]
                    elif gpu == "t4-hm":
                        new_args = ["new", "--gpu", "t4", "--high-mem"]
                    elif gpu == "cpu":
                        new_args = ["new"]
                    else:
                        new_args = ["new", "--gpu", gpu]
                    print(f"[{ts()}] Trying Colab {acct} ({' '.join(new_args[1:]) or 'cpu'})...", flush=True)
                    rc, out = colab_cmd(acct, new_args, timeout=75, check=False)
                    if rc == 0:
                        m = re.search(r"Creating session '([a-f0-9]+)'", out)
                        sid = m.group(1) if m else None
                        if not sid:
                            _, post_out = colab_cmd(acct, ["sessions"], timeout=30, check=False)
                            new_sids = parse_sids(post_out) - pre_sids
                            sid = sorted(new_sids)[0] if new_sids else None
                        if sid:
                            print(f"[{ts()}] PROVISIONED Colab: {acct} SID={sid}", flush=True)
                            return acct, sid
            finally:
                fcntl.flock(lf, fcntl.LOCK_UN)
    raise RuntimeError("No Colab slot available across 7-account pool!")


REMOTE_SILENT_RENDER = r'''#!/usr/bin/env python3
import glob, json, os, re, subprocess, sys, time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

def log(m): print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)
def sh(cmd, check=True):
    log("RUN: " + cmd)
    r = subprocess.run(cmd, shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        log("FAIL: " + r.stdout[-1500:])
        if check: raise RuntimeError(cmd)
    return r.stdout

direct_drive = os.environ.get("DIRECT_DRIVE", "0") == "1"
gdrive_dest = os.environ.get("GDRIVE_DEST", "").rstrip("/")
rclone_cfg = Path("/tmp/rclone.conf")

try:
    sh("apt-get update -qq")
    sh("DEBIAN_FRONTEND=noninteractive apt-get install -y -qq fonts-noto-core fonts-taml fonts-indic fonts-deva fonts-noto-cjk fonts-noto-hinted")
    sh("fc-cache -f -v && fc-list :lang=ta family | grep -i tamil")
    extra_pkgs = "rclone" if direct_drive else ""
    sh(f"DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxcomposite1 libxdamage1 libxrandr2 libgbm1 libpangocairo-1.0-0 libxshmfence1 libasound2t64 {extra_pkgs} || DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxcomposite1 libxdamage1 libxrandr2 libgbm1 libpangocairo-1.0-0 libxshmfence1 libasound2 {extra_pkgs}")

    node_v = sh("node -v || true", check=False).strip()
    if not node_v.startswith(("v20.", "v22.")):
        sh("curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && apt-get install -y -qq nodejs")

    sh("rm -rf /content/proj && mkdir -p /content/proj /content/out_mp4")
    sh("tar -xzf /content/tk_silent_bundle.tar.gz -C /content/proj")
    if direct_drive and Path("/content/proj/rclone.conf").exists():
        Path("/content/proj/rclone.conf").rename(rclone_cfg)
        os.chmod(rclone_cfg, 0o600)

    drive_pulls_p = Path("/content/proj/drive_pulls.json")
    if direct_drive and drive_pulls_p.exists():
        pulls = json.loads(drive_pulls_p.read_text(encoding="utf-8"))
        log(f"Pulling {len(pulls)} Drive assets directly inside Colab (0 home broadband)...")
        def _pull_one(item):
            Path(item["local"]).parent.mkdir(parents=True, exist_ok=True)
            r = subprocess.run(
                ["rclone", "--config", str(rclone_cfg), "copyto", item["remote"], item["local"], "--transfers", "4", "--retries", "3"],
                text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
            )
            if r.returncode != 0:
                raise RuntimeError(f"rclone copyto failed for {item['remote']}: {r.stdout[-400:]}")
        with ThreadPoolExecutor(max_workers=6) as ex:
            list(ex.map(_pull_one, pulls))

    os.chdir("/content/proj")
    sh("npm ci --prefer-offline || npm install")
    sh("npx remotion bundle src/index.tsx --out-dir=/content/remotion_bundle")

    props_files = sorted(glob.glob("/content/proj/batch_props/*.json"))
    log(f"Rendering {len(props_files)} SILENT (-an) 1080p Thirukkural Chapter videos (direct_drive={direct_drive})...")

    first_p = props_files[0]
    sh(f'npx remotion still /content/remotion_bundle GKD-Lesson-Classroom-v4 /content/out_mp4/proof_still_ch_silent.png --props="{first_p}" --frame=1800 --gl=angle')

    cpu_cnt = os.cpu_count() or 4
    conc = min(8, max(2, cpu_cnt))
    results = {}

    for pf in props_files:
        d = json.loads(Path(pf).read_text(encoding="utf-8"))
        lid = d["lessonId"]
        out_mp4 = f"/content/out_mp4/{lid}.mp4"
        t0 = time.time()
        log(f"=== Rendering SILENT {lid} ({d['totalDurationSec']}s) ===")
        p = subprocess.Popen(
            f'npx remotion render /content/remotion_bundle GKD-Lesson-Classroom-v4 "{out_mp4}" --props="{pf}" --muted --codec=h264 --crf=21 --pixel-format=yuv420p --concurrency={conc} --gl=angle',
            shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=1
        )
        last_beat = time.time()
        for line in p.stdout:
            if any(k in line for k in ("Rendered", "Encoded", "Stitch", "Error", "Failed")):
                if time.time() - last_beat >= 10 or "Error" in line or "Failed" in line:
                    print(f"[{time.strftime('%H:%M:%S')}] [{lid}] {line.strip()}", flush=True)
                    last_beat = time.time()
        rc = p.wait()
        if rc != 0 or not Path(out_mp4).exists():
            raise RuntimeError(f"Silent Remotion render failed for {lid} (rc={rc})")
        # Verify 0 audio streams
        astreams = subprocess.check_output(f'ffprobe -v error -select_streams a -show_entries stream=index -of csv=p=0 "{out_mp4}"', shell=True, text=True).strip()
        assert astreams == "", f"Expected silent MP4 (-an), found audio stream in {lid}: {astreams}"
        dur_s = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", out_mp4],
            text=True,
        ).strip())
        sz = Path(out_mp4).stat().st_size / (1024 * 1024)
        log(f"DONE SILENT {lid}.mp4 ({sz:.1f} MB, {dur_s:.1f}s, 0 audio streams, {time.time()-t0:.1f}s)")

        if direct_drive and gdrive_dest:
            subprocess.run(
                ["rclone", "--config", str(rclone_cfg), "copy", out_mp4, f"{gdrive_dest}/", "--drive-use-trash=false", "--retries", "3"],
                check=True,
            )
            lnk = subprocess.check_output(
                ["rclone", "--config", str(rclone_cfg), "link", f"{gdrive_dest}/{lid}.mp4"],
                text=True,
            ).strip()
            m_id = re.search(r"id=([A-Za-z0-9_-]+)|/d/([A-Za-z0-9_-]+)", lnk)
            fid = (m_id.group(1) or m_id.group(2)) if m_id else ""
            s_int = int(round(dur_s))
            results[f"{lid}.mp4"] = {
                "drive_url": lnk,
                "drive_id": fid,
                "drive_embed_url": f"https://drive.google.com/file/d/{fid}/preview" if fid else lnk,
                "duration_sec": round(dur_s, 1),
                "duration_label": f"{s_int // 60}:{s_int % 60:02d}" if dur_s > 0 else "",
                "size_mb": round(sz, 2),
            }
            log(f"GDRIVE_SILENT_VIDEO {lid}.mp4 => {lnk}")
            Path(out_mp4).unlink(missing_ok=True)

    if direct_drive and gdrive_dest:
        Path("/content/tk_silent_results.json").write_text(json.dumps(results, indent=2), encoding="utf-8")
        sh("cd /content && tar -czf /content/tk_silent_meta.tar.gz tk_silent_results.json out_mp4/proof_still_ch_silent.png && ls -lh /content/tk_silent_meta.tar.gz")
    else:
        sh("cd /content && tar -czf /content/tk_silent_out.tar.gz out_mp4/ && ls -lh /content/out_mp4/")
    log("TK_SILENT_RENDER_DONE_SENTINEL")
finally:
    for p in (rclone_cfg, Path("/content/proj/rclone.conf")):
        try:
            p.unlink(missing_ok=True)
        except Exception:
            pass
'''


def main():
    ap = argparse.ArgumentParser(description="Render 100% Silent (-an) 1080p Thirukkural Chapter Videos on Colab")
    ap.add_argument("--chapters", required=True, help="Chapter range/list e.g. '1-5' or '1,2,3'")
    ap.add_argument("--account", default="auto")
    ap.add_argument("--gdrive-dest", default="gdrive:GuruKulaDesam/VedicWisdomInstitute_Videos/Thirukkural_133_Silent_Classes/mp4")
    ap.add_argument("--props-only", action="store_true", help="Only build silent props JSONs locally without launching Colab")
    ap.add_argument("--no-direct-drive", action="store_true", help="Disable Colab-direct-to-Drive delivery")
    args = ap.parse_args()

    ch_list = parse_chapter_spec(args.chapters)
    props_paths = build_silent_props(ch_list)
    if args.props_only:
        print(f"Built {len(props_paths)} silent props JSONs locally (--props-only).")
        return

    mp4_dir = VIDEO_DIR / "mp4"
    mp4_dir.mkdir(parents=True, exist_ok=True)
    use_direct_drive = (not args.no_direct_drive) and bool(args.gdrive_dest) and RCLONE_CONF.exists()

    with tempfile.TemporaryDirectory(prefix="gkd_tk_silent_") as tmp:
        tmp_p = Path(tmp)
        bundle = tmp_p / "tk_silent_bundle.tar.gz"
        added_arcnames = set()
        drive_pulls = []
        seen_pull_locals = set()

        with tarfile.open(bundle, "w:gz") as tf:
            if use_direct_drive:
                tf.add(RCLONE_CONF, arcname="rclone.conf")
            for rel in ("package.json", "package-lock.json", "tsconfig.json", "remotion.config.ts", "src"):
                src = PROJECT_DIR / rel
                if src.exists():
                    tf.add(src, arcname=rel)
            for rel in (
                "public/bg_mountain_waterfalls.mp4",
                "public/logo_intro.mp4",
                "public/fonts",
                "public/images/brand_logo.png",
                "public/images/teacher_lotus_ref2.jpg",
            ):
                if use_direct_drive and rel in SHARED_DRIVE_ASSETS:
                    local_target = f"/content/proj/{rel}"
                    if local_target not in seen_pull_locals:
                        drive_pulls.append({"remote": SHARED_DRIVE_ASSETS[rel], "local": local_target})
                        seen_pull_locals.add(local_target)
                    continue
                src = PROJECT_DIR / rel
                if src.exists():
                    tf.add(src, arcname=rel)
            for pp in props_paths:
                d = json.loads(pp.read_text(encoding="utf-8"))
                srcs = d.pop("_localSources")
                clean_p = tmp_p / pp.name
                clean_p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
                tf.add(clean_p, arcname=f"batch_props/{pp.name}")
                for k_src, k_prop in [
                    ("verseImage", "verseImage"),
                    ("story1Image", "storyImage"),
                    ("story2Image", "story2Image"),
                    ("moralImage", "moralImage"),
                ]:
                    arc = f"public/{d[k_prop]}"
                    if arc not in added_arcnames:
                        src_str = str(srcs[k_src])
                        if use_direct_drive and src_str.startswith(GDRIVE_MOUNT_PREFIX):
                            local_target = f"/content/proj/{arc}"
                            if local_target not in seen_pull_locals:
                                rel_remote = src_str[len(GDRIVE_MOUNT_PREFIX):]
                                drive_pulls.append({"remote": f"gdrive:{rel_remote}", "local": local_target})
                                seen_pull_locals.add(local_target)
                        else:
                            tf.add(src_str, arcname=arc)
                        added_arcnames.add(arc)
            if drive_pulls:
                pulls_p = tmp_p / "drive_pulls.json"
                pulls_p.write_text(json.dumps(drive_pulls, indent=2), encoding="utf-8")
                tf.add(pulls_p, arcname="drive_pulls.json")

        print(f"[{ts()}] Packed silent bundle: {bundle.stat().st_size / (1024*1024):.2f} MB for chapters {ch_list} (direct_drive={use_direct_drive}, drive_pulls={len(drive_pulls)})", flush=True)
        runner = tmp_p / "remote_silent_render.py"
        env_prefix = (
            f"import os\n"
            f"os.environ['DIRECT_DRIVE']='{'1' if use_direct_drive else '0'}'\n"
            f"os.environ['GDRIVE_DEST']={json.dumps(args.gdrive_dest or '')}\n"
        )
        runner.write_text(env_prefix + REMOTE_SILENT_RENDER, encoding="utf-8")

        acct, sid = provision_colab(args.account)
        try:
            time.sleep(4)
            with open("/tmp/gkd_colab_upload.lock", "w") as ulf:
                fcntl.flock(ulf, fcntl.LOCK_EX)
                try:
                    for try_i in range(1, 5):
                        rc, _ = colab_cmd(acct, ["upload", "-s", sid, str(bundle), "/content/tk_silent_bundle.tar.gz"], timeout=300, check=False)
                        if rc == 0:
                            break
                        if try_i == 4:
                            raise RuntimeError("Upload failed")
                        time.sleep(6)
                finally:
                    fcntl.flock(ulf, fcntl.LOCK_UN)
            time.sleep(6)
            rc, out = 1, ""
            for exec_try in range(1, 4):
                rc, out = colab_cmd(acct, ["exec", "-s", sid, "--timeout", "0", "-f", str(runner)], check=False, stream=True)
                if "TK_SILENT_RENDER_DONE_SENTINEL" in out:
                    break
                if "RuntimeError: Connection was lost." in out and exec_try < 3:
                    print(f"[{ts()}] Transient Colab ZMQ drop (try {exec_try}/3); retrying in 8s...", flush=True)
                    time.sleep(8)
                    continue
                break
            if "TK_SILENT_RENDER_DONE_SENTINEL" not in out:
                raise RuntimeError("Remote silent render did not complete cleanly!")

            # Lock in /tmp (never inside rclone mount!) to merge gdrive_133_silent_video_links.json safely
            lock_f = Path("/tmp/gkd_tk133_links.lock")
            if use_direct_drive:
                meta_tar = tmp_p / f"tk_silent_meta_{ch_list[0]:03d}_{ch_list[-1]:03d}.tar.gz"
                colab_cmd(acct, ["download", "-s", sid, "/content/tk_silent_meta.tar.gz", str(meta_tar)], timeout=300)
                ext_dir = tmp_p / f"tmp_meta_{ch_list[0]:03d}_{ch_list[-1]:03d}"
                ext_dir.mkdir(parents=True, exist_ok=True)
                subprocess.run(["tar", "-xzf", str(meta_tar), "-C", str(ext_dir)], check=True)
                proof_png = ext_dir / "out_mp4" / "proof_still_ch_silent.png"
                if proof_png.exists() and not (mp4_dir / "proof_still_ch_silent.png").exists():
                    shutil.move(str(proof_png), str(mp4_dir / "proof_still_ch_silent.png"))
                new_links = json.loads((ext_dir / "tk_silent_results.json").read_text(encoding="utf-8"))
                with open(lock_f, "w") as lf:
                    fcntl.flock(lf, fcntl.LOCK_EX)
                    try:
                        vlinks_p = mp4_dir / "gdrive_133_silent_video_links.json"
                        links = json.loads(vlinks_p.read_text(encoding="utf-8")) if vlinks_p.exists() else {}
                        links.update(new_links)
                        vlinks_p.write_text(json.dumps(links, indent=2), encoding="utf-8")
                    finally:
                        fcntl.flock(lf, fcntl.LOCK_UN)
                for fname, info in new_links.items():
                    print(f"GDRIVE_SILENT_VIDEO {fname} => {info.get('drive_url')} (direct-drive, 0 home MP4 bytes)", flush=True)
                shutil.rmtree(ext_dir, ignore_errors=True)
                meta_tar.unlink(missing_ok=True)
            else:
                out_tar = tmp_p / f"tk_silent_out_{ch_list[0]:03d}_{ch_list[-1]:03d}.tar.gz"
                colab_cmd(acct, ["download", "-s", sid, "/content/tk_silent_out.tar.gz", str(out_tar)], timeout=600)
                ext_dir = tmp_p / f"tmp_ext_{ch_list[0]:03d}_{ch_list[-1]:03d}"
                ext_dir.mkdir(parents=True, exist_ok=True)
                subprocess.run(["tar", "-xzf", str(out_tar), "-C", str(ext_dir)], check=True)
                with open(lock_f, "w") as lf:
                    fcntl.flock(lf, fcntl.LOCK_EX)
                    try:
                        vlinks_p = mp4_dir / "gdrive_133_silent_video_links.json"
                        links = json.loads(vlinks_p.read_text(encoding="utf-8")) if vlinks_p.exists() else {}
                        for f in sorted((ext_dir / "out_mp4").iterdir()):
                            if f.name == "proof_still_ch_silent.png" and (mp4_dir / f.name).exists():
                                f.unlink(missing_ok=True)
                                continue
                            dur_s = 0.0
                            if f.suffix == ".mp4":
                                dur_s = float(subprocess.check_output(
                                    ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "default=noprint_wrappers=1:nokey=1", str(f)],
                                    text=True
                                ).strip())
                            if args.gdrive_dest and f.suffix in (".mp4", ".png"):
                                # Upload ONCE from temp dir — never move into rclone FUSE mount to avoid double-upload!
                                dest = args.gdrive_dest.rstrip("/") + "/"
                                subprocess.run(["rclone", "copy", str(f), dest, "--drive-use-trash=false"], check=True)
                                lnk = subprocess.check_output(["rclone", "link", dest + f.name], text=True).strip()
                                m_id = re.search(r"id=([A-Za-z0-9_-]+)|/d/([A-Za-z0-9_-]+)", lnk)
                                fid = (m_id.group(1) or m_id.group(2)) if m_id else ""
                                s_int = int(round(dur_s))
                                links[f.name] = {
                                    "drive_url": lnk,
                                    "drive_id": fid,
                                    "drive_embed_url": f"https://drive.google.com/file/d/{fid}/preview" if fid else lnk,
                                    "duration_sec": round(dur_s, 1),
                                    "duration_label": f"{s_int // 60}:{s_int % 60:02d}" if dur_s > 0 else "",
                                }
                                print(f"GDRIVE_SILENT_VIDEO {f.name} => {lnk}", flush=True)
                            else:
                                shutil.move(str(f), str(mp4_dir / f.name))
                        vlinks_p.write_text(json.dumps(links, indent=2), encoding="utf-8")
                    finally:
                        fcntl.flock(lf, fcntl.LOCK_UN)
                shutil.rmtree(ext_dir, ignore_errors=True)
                out_tar.unlink(missing_ok=True)
        finally:
            print(f"[{ts()}] Stopping Colab session {sid} ({acct})...", flush=True)
            colab_cmd(acct, ["stop", "-s", sid], timeout=60, check=False)


if __name__ == "__main__":
    main()
