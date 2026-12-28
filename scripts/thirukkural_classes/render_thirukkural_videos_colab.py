#!/usr/bin/env python3
"""Render 1080p Teacher Lotus Thirukkural Online Class Videos (Classroom v4) on Colab Cloud.

Follows GEMINI.md §1.4 invariants strictly:
  - Zero local master renders (100% Colab GPU/High-RAM cloud rendering via colab CLI)
  - 7-account Colab pool rotation, NEVER touches pre-existing sessions
  - Dedicated Tamil font apt install + fc-list :lang=ta verification
  - Dedicated Chromium libraries apt install
  - Renders proof still (PNG) for mandatory Tamil glyph visual QA via read_file
  - Uses Teacher Lotus (`ஆசிரியை தாமரை`, `images/teacher_lotus_ref2.jpg`) + Lotus x OmniVoice Remix audio
  - Uploads 1080p MP4s to Google Drive via rclone copy + collects clickable & embeddable URLs
  - Guaranteed colab stop on exit
"""
from __future__ import annotations

import argparse
import fcntl
import json
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

import numpy as np

SITE_ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
DATA_JSON = SITE_ROOT / "data/thirukkural_classes.json"
AUDIO_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Audio/Thirukkural_Online_Classes/mp3")
VIDEO_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Videos/Thirukkural_Online_Classes")
PROJECT_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/Vedic_777_Books/online_classes/gkd_classroom_v4")
COLAB_BIN = "/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab"
ACCOUNTS_DIR = Path.home() / ".config/colab-cli/accounts"

FPS = 30
INTRO_LEAD = 3.0
OUTRO_HOLD = 2.5

PAID_ACCOUNTS = {"shishyan", "sashanaga", "nagaraj957", "gurukuladesam"}
ACCOUNT_PRIORITY = [
    ("gurukuladesam", ["high-mem", "t4-hm", "l4"]),
    ("influenzian", ["t4", "cpu"]),
    ("nagaraj957", ["high-mem", "t4-hm", "l4"]),
    ("sashanaga", ["high-mem", "t4-hm", "l4"]),
    ("shishyan", ["high-mem", "t4-hm", "l4"]),
    ("lotusnaga", ["t4", "cpu"]),
    ("karmicgenie", ["t4", "cpu"]),
]


def ts():
    return time.strftime("%H:%M:%S")


def load_pcm_24k(mp3_path: Path) -> np.ndarray:
    cmd = ["ffmpeg", "-v", "error", "-i", str(mp3_path), "-ac", "1", "-ar", "24000", "-f", "f32le", "pipe:1"]
    raw = subprocess.check_output(cmd)
    return np.frombuffer(raw, dtype=np.float32)


def compute_rms_30fps(pcm: np.ndarray, intro_lead: float, outro_hold: float) -> tuple[list[float], float]:
    sr = 24000
    audio_dur = len(pcm) / sr
    total_dur = intro_lead + audio_dur + outro_hold
    n_frames = int(np.ceil(total_dur * FPS))
    hop = sr // FPS
    lead_frames = int(round(intro_lead * FPS))
    rms_list = [0.0] * n_frames
    vals = []
    n_audio_frames = int(np.ceil(audio_dur * FPS))
    for i in range(n_audio_frames):
        s = i * hop
        e = min(len(pcm), s + hop)
        vals.append(float(np.sqrt(np.mean(pcm[s:e] ** 2))) if e > s else 0.0)
    peak = max(1e-5, float(np.percentile(vals, 96))) if vals else 1.0
    for i, r in enumerate(vals):
        idx = lead_frames + i
        if idx < n_frames:
            rms_list[idx] = round(min(1.0, r / peak), 3)
    return rms_list, audio_dur


def parse_manifest_units(text: str) -> list[tuple[str, float]]:
    parts = re.split(r"\[PAUSE:([0-9.]+)\]", text.strip())
    units = []
    i = 0
    while i < len(parts):
        txt = parts[i].strip()
        p = float(parts[i + 1]) if (i + 1) < len(parts) else 0.0
        if txt:
            units.append((txt, p))
        i += 2
    return units


def detect_speech_spans(pcm: np.ndarray, expected_units: list[tuple[str, float]]) -> list[tuple[float, float]]:
    sr = 24000
    dur = len(pcm) / sr
    win = 480
    n = len(pcm) // win
    if n <= 0:
        return [(0.0, dur)] * len(expected_units)
    rms = np.sqrt(np.mean(pcm[: n * win].reshape(n, win) ** 2, axis=1))
    thresh = max(0.008, float(np.percentile(rms, 90)) * 0.06)
    is_sil = rms < thresh

    gaps = []
    i = 0
    while i < n:
        if is_sil[i]:
            j = i
            while j < n and is_sil[j]:
                j += 1
            t0, t1 = i * 0.02, j * 0.02
            if t0 > 0.3 and t1 < dur - 0.3 and (t1 - t0) >= 0.40:
                gaps.append((t0, t1, t1 - t0))
            i = j
        else:
            i += 1

    speech_idxs = np.where(~is_sil)[0]
    sp_start = float(speech_idxs[0] * 0.02) if len(speech_idxs) else 0.0
    sp_end = float(speech_idxs[-1] * 0.02 + 0.02) if len(speech_idxs) else dur

    k = len(expected_units)
    if k <= 1:
        return [(sp_start, sp_end)]

    char_lens = [max(1, len(u[0])) for u in expected_units]
    pause_durs = [u[1] for u in expected_units[:-1]]
    est_speech = max(1.0, (sp_end - sp_start) - sum(pause_durs))
    tot_chars = sum(char_lens)
    exp_centers = []
    cur = sp_start
    for idx in range(k - 1):
        cur += est_speech * (char_lens[idx] / tot_chars)
        exp_centers.append((cur + pause_durs[idx] * 0.5, pause_durs[idx]))
        cur += pause_durs[idx]

    chosen_gaps: list[tuple[float, float] | None] = [None] * (k - 1)
    used = set()
    for b_idx, (ec, pdur) in enumerate(exp_centers):
        best_g, best_score = None, 1e9
        for g_idx, (t0, t1, gd) in enumerate(gaps):
            if g_idx in used:
                continue
            mid = 0.5 * (t0 + t1)
            dist = abs(mid - ec)
            if dist <= 5.0:
                score = dist + abs(gd - pdur) * 1.4
                if score < best_score:
                    best_score = score
                    best_g = g_idx
        if best_g is not None:
            prev_t = chosen_gaps[b_idx - 1][1] if (b_idx > 0 and chosen_gaps[b_idx - 1]) else sp_start
            if gaps[best_g][0] > prev_t + 0.3:
                chosen_gaps[b_idx] = (gaps[best_g][0], gaps[best_g][1])
                used.add(best_g)

    anchors = [(-1, sp_start, sp_start)]
    for idx, cg in enumerate(chosen_gaps):
        if cg is not None:
            anchors.append((idx, cg[0], cg[1]))
    anchors.append((k - 1, sp_end, sp_end))

    spans: list[tuple[float, float]] = [(0.0, 0.0)] * k
    for a_i in range(len(anchors) - 1):
        i0, _, t_start = anchors[a_i]
        i1, t_end, _ = anchors[a_i + 1]
        u_start, u_end = i0 + 1, i1
        if u_start == u_end:
            spans[u_start] = (t_start, t_end)
        else:
            sub_chars = sum(char_lens[u_start : u_end + 1])
            sub_pauses = sum(pause_durs[u_start:u_end])
            avail = max(0.5, (t_end - t_start) - sub_pauses)
            c = t_start
            for u in range(u_start, u_end + 1):
                d_u = avail * (char_lens[u] / sub_chars)
                spans[u] = (c, min(t_end, c + d_u))
                c += d_u + (pause_durs[u] if u < u_end else 0.0)
    return spans


def split_sub_cues(units: list[tuple[str, float]], spans: list[tuple[float, float]], lead: float) -> list[dict]:
    cues = []
    for (txt, _), (s, e) in zip(units, spans):
        raw = [x.strip() for x in re.split(r"(?<=[.?!;])\s+", txt) if x.strip()]
        chunks = []
        for sent in raw:
            if len(sent) > 84:
                words = sent.split()
                cur = []
                for w in words:
                    cur.append(w)
                    if len(" ".join(cur)) >= 64:
                        chunks.append(" ".join(cur))
                        cur = []
                if cur:
                    chunks.append(" ".join(cur))
            else:
                chunks.append(sent)
        tot = sum(max(1, len(c)) for c in chunks)
        t = s
        dur = max(0.3, e - s)
        for c in chunks:
            cd = dur * (max(1, len(c)) / tot)
            cues.append({
                "start": round(lead + t, 2),
                "end": round(lead + min(e, t + cd), 2),
                "text": c,
            })
            t += cd
    return cues


def build_props_for_samples(lesson_ids: list[str] | None = None) -> list[Path]:
    data = json.loads(DATA_JSON.read_text(encoding="utf-8"))
    props_dir = VIDEO_DIR / "props"
    props_dir.mkdir(parents=True, exist_ok=True)
    out_paths: list[Path] = []

    for lesson in data["lessons"]:
        jid = lesson["id"]
        if lesson_ids and jid not in lesson_ids:
            continue
        if not lesson_ids and not lesson.get("is_sample"):
            continue
        mp3_path = AUDIO_DIR / f"{jid}.mp3"
        if not mp3_path.exists():
            raise FileNotFoundError(f"Recorded Lotus Remix MP3 missing: {mp3_path}")

        pcm = load_pcm_24k(mp3_path)
        rms30fps, audio_dur = compute_rms_30fps(pcm, INTRO_LEAD, OUTRO_HOLD)
        total_dur = round(INTRO_LEAD + audio_dur + OUTRO_HOLD, 3)

        units = parse_manifest_units(lesson["script_ta"])
        spans = detect_speech_spans(pcm, units)
        cues = split_sub_cues(units, spans, INTRO_LEAD)

        if len(spans) >= 7:
            t_intro_end = INTRO_LEAD + spans[1][1] + 0.50
            t_verse_end = INTRO_LEAD + spans[2][1] + 0.45
            t_story_end = INTRO_LEAD + spans[4][1] + 0.50
            u6_s, u6_e = spans[6]
            t_moral_end = INTRO_LEAD + u6_s + (u6_e - u6_s) * 0.48
        else:
            t_intro_end = INTRO_LEAD + audio_dur * 0.16
            t_verse_end = INTRO_LEAD + audio_dur * 0.30
            t_story_end = INTRO_LEAD + audio_dur * 0.72
            t_moral_end = INTRO_LEAD + audio_dur * 0.88

        segments = [
            {"kind": "intro", "moduleIdx": 0, "start": round(INTRO_LEAD, 2), "end": round(t_intro_end, 2)},
            {"kind": "verse", "moduleIdx": 1, "start": round(t_intro_end, 2), "end": round(t_verse_end, 2)},
            {"kind": "story", "moduleIdx": 2, "start": round(t_verse_end, 2), "end": round(t_story_end, 2)},
            {"kind": "moral", "moduleIdx": 3, "start": round(t_story_end, 2), "end": round(t_moral_end, 2)},
            {"kind": "reflect", "moduleIdx": 4, "start": round(t_moral_end, 2), "end": round(total_dur, 2)},
        ]

        duty = lesson.get("duty_3ds") or {}
        imgs = lesson.get("images") or {}
        verse_img = str(SITE_ROOT / imgs.get("verse", "assets/chapters/thirukkural_valluvar.jpg"))
        story_img = str(SITE_ROOT / imgs.get("story", "assets/chapters/dharma_01_morning_parent_reverence.jpg"))
        moral_img = str(SITE_ROOT / imgs.get("moral", "assets/chapters/dharma_07_family_evening_thevaram.jpg"))

        props = {
            "lessonId": jid,
            "classCode": f"GKD-{lesson['code']}",
            "stageTa": f"திருக்குறள் வகுப்பு • அதிகாரம் {lesson['adhikaram_num']}",
            "bookTitleTa": "திருக்குறள் இணைய வகுப்புகள்",
            "chapterNum": int(lesson["adhikaram_num"]),
            "chapterTitleTa": lesson["adhikaram_ta"],
            "lessonCode": lesson["code"],
            "lessonTitleTa": lesson["title_ta"],
            "lessonTitleEn": lesson["title_en"],
            "verseTa": lesson["verse_ta"],
            "meaningTa": lesson["meaning_ta"],
            "translitEn": lesson["translit"],
            "sourceTa": lesson["source_ta"],
            "storyTitleTa": lesson["story_title_ta"],
            "storyParagraphs": lesson["story_paragraphs_ta"],
            "storyMoralTa": lesson["story_moral_ta"],
            "dutyKadamai": duty.get("kadamai", ""),
            "dutyKattuppadu": duty.get("kattuppadu", ""),
            "dutyKanniyam": duty.get("kanniyam", ""),
            "dailyAction": lesson.get("daily_action_ta", ""),
            "reflectQuestionTa": lesson.get("reflect_q_ta", ""),
            "teacherNameTa": "ஆசிரியை தாமரை",
            "teacherRoleTa": "திருக்குறள் ஆசிரியை • குரு குல தேசம்",
            "teacherAvatar": "images/teacher_lotus_ref2.jpg",
            "audioFile": f"media/{jid}.mp3",
            "verseImage": f"media/{jid}_verse.jpg",
            "verseCaptionTa": f"அதிகாரம் {lesson['adhikaram_num']} • {lesson['adhikaram_ta']}",
            "storyImage": f"media/{jid}_story.jpg",
            "storyCaptionTa": lesson["story_title_ta"],
            "moralImage": f"media/{jid}_moral.jpg",
            "moralCaptionTa": "3D அறப் பயிற்சி • கடமை • கட்டுப்பாடு • கண்ணியம்",
            "introLeadSec": INTRO_LEAD,
            "outroHoldSec": OUTRO_HOLD,
            "audioDurationSec": round(audio_dur, 3),
            "totalDurationSec": total_dur,
            "segments": segments,
            "subCues": cues,
            "rms30fps": rms30fps,
            "_localSources": {
                "audio": str(mp3_path),
                "verseImage": verse_img,
                "storyImage": story_img,
                "moralImage": moral_img,
            },
        }
        p_out = props_dir / f"{jid}.json"
        p_out.write_text(json.dumps(props, ensure_ascii=False, indent=2), encoding="utf-8")
        out_paths.append(p_out)
        print(f"Built props -> {p_out.name} ({total_dur:.1f}s, {len(cues)} cues)")
    return out_paths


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
        lock_path = f"/tmp/gkd_tk_vid_colab_{acct}.lock"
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
    raise RuntimeError("No Colab slot available for video rendering!")


REMOTE_RENDER_SCRIPT = r'''#!/usr/bin/env python3
import glob, json, os, subprocess, sys, time
from pathlib import Path

def log(m): print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)
def sh(cmd, check=True):
    log("RUN: " + cmd)
    r = subprocess.run(cmd, shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        log("FAIL: " + r.stdout[-1500:])
        if check: raise RuntimeError(cmd)
    return r.stdout

# 1. Dedicated Tamil fonts apt call + hard verification (GEMINI.md §1.4)
sh("apt-get update -qq")
sh("DEBIAN_FRONTEND=noninteractive apt-get install -y -qq fonts-noto-core fonts-taml fonts-indic fonts-deva fonts-noto-cjk fonts-noto-hinted")
sh("fc-cache -f -v && fc-list :lang=ta family | grep -i tamil")

# 2. Dedicated Chromium libraries apt call
sh("DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxcomposite1 libxdamage1 libxrandr2 libgbm1 libpangocairo-1.0-0 libxshmfence1 libasound2t64 || DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxcomposite1 libxdamage1 libxrandr2 libgbm1 libpangocairo-1.0-0 libxshmfence1 libasound2")

# 3. Ensure Node 20+
node_v = sh("node -v || true", check=False).strip()
log(f"Node version: {node_v}")
if not node_v.startswith(("v20.", "v22.")):
    sh("curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && apt-get install -y -qq nodejs")

sh("rm -rf /content/proj && mkdir -p /content/proj /content/out_mp4")
sh("tar -xzf /content/tk_v4_bundle.tar.gz -C /content/proj")
os.chdir("/content/proj")
sh("npm ci --prefer-offline || npm install")

props_files = sorted(glob.glob("/content/proj/batch_props/*.json"))
log(f"Rendering {len(props_files)} Thirukkural Classroom v4 videos...")

sh("npx remotion bundle src/index.tsx --out-dir=/content/remotion_bundle")

# Render 1 proof still from first lesson (mid-verse/story) for visual Tamil glyph QA
first_p = props_files[0]
sh(f'npx remotion still /content/remotion_bundle GKD-Lesson-Classroom-v4 /content/out_mp4/proof_still_tk.png --props="{first_p}" --frame=420 --gl=angle')

cpu_cnt = os.cpu_count() or 4
conc = min(8, max(2, cpu_cnt))
log(f"CPU cores={cpu_cnt}, using Remotion concurrency={conc}")

for pf in props_files:
    d = json.loads(Path(pf).read_text(encoding="utf-8"))
    lid = d["lessonId"]
    out_mp4 = f"/content/out_mp4/{lid}.mp4"
    t0 = time.time()
    log(f"=== Rendering {lid} ({d['totalDurationSec']}s) ===")
    p = subprocess.Popen(
        f'npx remotion render /content/remotion_bundle GKD-Lesson-Classroom-v4 "{out_mp4}" --props="{pf}" --codec=h264 --crf=20 --pixel-format=yuv420p --concurrency={conc} --gl=angle',
        shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=1
    )
    last_beat = time.time()
    for line in p.stdout:
        if any(k in line for k in ("Rendered", "Encoded", "Stitch", "Error", "error", "Failed", "%")):
            if time.time() - last_beat >= 8 or "Error" in line or "Failed" in line:
                print(f"[{time.strftime('%H:%M:%S')}] [{lid}] {line.strip()}", flush=True)
                last_beat = time.time()
    rc = p.wait()
    if rc != 0 or not Path(out_mp4).exists():
        raise RuntimeError(f"Remotion render failed for {lid} (rc={rc})")
    sz = Path(out_mp4).stat().st_size / (1024 * 1024)
    log(f"DONE {lid}.mp4 ({sz:.1f} MB in {time.time()-t0:.1f}s)")

sh("cd /content && tar -czf /content/tk_videos_out.tar.gz out_mp4/ && ls -lh /content/out_mp4/")
log("TK_VIDEO_RENDER_DONE_SENTINEL")
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--lessons", nargs="*", default=None)
    ap.add_argument("--account", default="auto")
    ap.add_argument("--gdrive-dest", default="gdrive:GuruKulaDesam/VedicWisdomInstitute_Videos/Thirukkural_Online_Classes/mp4")
    args = ap.parse_args()

    props_paths = build_props_for_samples(args.lessons)
    if not props_paths:
        raise RuntimeError("No props built!")

    mp4_dir = VIDEO_DIR / "mp4"
    mp4_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="gkd_tk_vid_") as tmp:
        tmp_p = Path(tmp)
        bundle = tmp_p / "tk_v4_bundle.tar.gz"
        with tarfile.open(bundle, "w:gz") as tf:
            for rel in ("package.json", "package-lock.json", "tsconfig.json", "remotion.config.ts", "src"):
                src = PROJECT_DIR / rel
                if src.exists():
                    tf.add(src, arcname=rel)
            # Public static assets (fonts, mountain bg, logo intro, Teacher Lotus portrait, brand logo)
            for rel in (
                "public/bg_mountain_waterfalls.mp4",
                "public/logo_intro.mp4",
                "public/fonts",
                "public/images/brand_logo.png",
                "public/images/teacher_lotus_ref2.jpg",
            ):
                src = PROJECT_DIR / rel
                if src.exists():
                    tf.add(src, arcname=rel)
            # Lesson-specific audio + images + stripped props
            for pp in props_paths:
                d = json.loads(pp.read_text(encoding="utf-8"))
                srcs = d.pop("_localSources")
                clean_p = tmp_p / pp.name
                clean_p.write_text(json.dumps(d, ensure_ascii=False), encoding="utf-8")
                tf.add(clean_p, arcname=f"batch_props/{pp.name}")
                tf.add(srcs["audio"], arcname=f"public/{d['audioFile']}")
                tf.add(srcs["verseImage"], arcname=f"public/{d['verseImage']}")
                tf.add(srcs["storyImage"], arcname=f"public/{d['storyImage']}")
                tf.add(srcs["moralImage"], arcname=f"public/{d['moralImage']}")

        print(f"[{ts()}] Packed lean bundle: {bundle.stat().st_size / (1024*1024):.1f} MB", flush=True)
        runner = tmp_p / "remote_tk_render.py"
        runner.write_text(REMOTE_RENDER_SCRIPT, encoding="utf-8")

        acct, sid = provision_colab(args.account)
        try:
            time.sleep(4)
            for try_i in range(1, 5):
                rc, _ = colab_cmd(acct, ["upload", "-s", sid, str(bundle), "/content/tk_v4_bundle.tar.gz"], timeout=300, check=False)
                if rc == 0:
                    break
                if try_i == 4:
                    raise RuntimeError("Upload failed")
                time.sleep(6)
            time.sleep(6)
            rc, out = 1, ""
            for exec_try in range(1, 4):
                rc, out = colab_cmd(acct, ["exec", "-s", sid, "--timeout", "0", "-f", str(runner)], check=False, stream=True)
                if "TK_VIDEO_RENDER_DONE_SENTINEL" in out:
                    break
                if "RuntimeError: Connection was lost." in out and exec_try < 3:
                    print(f"[{ts()}] Transient Colab ZMQ drop (try {exec_try}/3); retrying exec in 8s...", flush=True)
                    time.sleep(8)
                    continue
                break
            if "TK_VIDEO_RENDER_DONE_SENTINEL" not in out:
                raise RuntimeError("Remote video render did not complete cleanly!")

            out_tar = mp4_dir / "tk_videos_out.tar.gz"
            colab_cmd(acct, ["download", "-s", sid, "/content/tk_videos_out.tar.gz", str(out_tar)], timeout=600)
            subprocess.run(["tar", "-xzf", str(out_tar), "-C", str(mp4_dir)], check=True)
            extracted = mp4_dir / "out_mp4"
            vlinks_p = mp4_dir / "gdrive_video_links.json"
            links = json.loads(vlinks_p.read_text(encoding="utf-8")) if vlinks_p.exists() else {}
            for f in sorted(extracted.iterdir()):
                if f.name == "proof_still_tk.png" and (mp4_dir / f.name).exists():
                    f.unlink(missing_ok=True)
                    continue
                dst = mp4_dir / f.name
                shutil.move(str(f), str(dst))
                if args.gdrive_dest and dst.suffix in (".mp4", ".png"):
                    dest = args.gdrive_dest.rstrip("/") + "/"
                    subprocess.run(["rclone", "copy", str(dst), dest], check=True)
                    lnk = subprocess.check_output(["rclone", "link", dest + dst.name], text=True).strip()
                    m_id = re.search(r"id=([A-Za-z0-9_-]+)|/d/([A-Za-z0-9_-]+)", lnk)
                    fid = (m_id.group(1) or m_id.group(2)) if m_id else ""
                    links[dst.name] = {
                        "drive_url": lnk,
                        "drive_id": fid,
                        "drive_embed_url": f"https://drive.google.com/file/d/{fid}/preview" if fid else lnk,
                    }
                    print(f"GDRIVE_VIDEO_LINK {dst.name} => {lnk}", flush=True)
            vlinks_p.write_text(json.dumps(links, indent=2), encoding="utf-8")
            shutil.rmtree(extracted, ignore_errors=True)
            out_tar.unlink(missing_ok=True)
        finally:
            print(f"[{ts()}] Stopping Colab session {sid} ({acct})...", flush=True)
            colab_cmd(acct, ["stop", "-s", sid], timeout=60, check=False)


if __name__ == "__main__":
    main()
