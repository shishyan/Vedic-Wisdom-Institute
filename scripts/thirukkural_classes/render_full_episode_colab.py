#!/usr/bin/env python3
"""Render a FULL voiced 1080p Thirukkural Chapter Episode (6-slide, 2-story, GuruMale38) on Colab Cloud.

Waveform-locks every slide transition, 30fps vocal RMS medallion ripple, and bottom Tamil caption
to the actual mastered MP3 audio (zero drift), renders 1080p H.264 + AAC on Colab, and uploads
to Google Drive with clickable links.
"""
from __future__ import annotations

import argparse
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

# Reuse clean helper logic from silent renderer
sys.path.insert(0, "/home/shishyan/GitHub/GuruKulaDesam-University/scripts/thirukkural_classes")
import render_133_silent_videos_colab as r133

SITE_ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
MASTER_JSON = SITE_ROOT / "data/thirukkural_133_master.json"
PROJECT_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/Vedic_777_Books/online_classes/gkd_classroom_v4")
FPS = 30
INTRO_LEAD = 3.0
OUTRO_HOLD = 2.5


def load_pcm_24k(mp3_path: Path) -> np.ndarray:
    raw = subprocess.check_output(
        ["ffmpeg", "-v", "error", "-i", str(mp3_path), "-ac", "1", "-ar", "24000", "-f", "f32le", "pipe:1"]
    )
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
    for i in range(int(np.ceil(audio_dur * FPS))):
        s = i * hop
        e = min(len(pcm), s + hop)
        vals.append(float(np.sqrt(np.mean(pcm[s:e] ** 2))) if e > s else 0.0)
    peak = max(1e-5, float(np.percentile(vals, 96))) if vals else 1.0
    for i, r in enumerate(vals):
        idx = lead_frames + i
        if idx < n_frames:
            rms_list[idx] = round(min(1.0, r / peak), 3)
    return rms_list, audio_dur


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
            if dist <= 6.5:
                score = dist + abs(gd - pdur) * 1.3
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


def split_cues(units, spans, lead):
    cues = []
    for (txt, _), (s, e) in zip(units, spans):
        raw = [x.strip() for x in re.split(r"(?<=[.?!;])\s+", txt) if x.strip()]
        chunks = []
        for sent in raw:
            if len(sent) > 78:
                words, cur = sent.split(), []
                for w in words:
                    cur.append(w)
                    if len(" ".join(cur)) >= 60:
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
            cues.append({"start": round(lead + t, 2), "end": round(lead + min(e, t + cd), 2), "text": c})
            t += cd
    return cues


REMOTE_VOICED_RENDER = r'''#!/usr/bin/env python3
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

sh("apt-get update -qq")
sh("DEBIAN_FRONTEND=noninteractive apt-get install -y -qq rclone fonts-noto-core fonts-taml fonts-indic fonts-deva fonts-noto-cjk fonts-noto-hinted")
sh("fc-cache -f -v && fc-list :lang=ta family | grep -i tamil")
sh("DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxcomposite1 libxdamage1 libxrandr2 libgbm1 libpangocairo-1.0-0 libxshmfence1 libasound2t64 || DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxcomposite1 libxdamage1 libxrandr2 libgbm1 libpangocairo-1.0-0 libxshmfence1 libasound2")

node_v = sh("node -v || true", check=False).strip()
if not node_v.startswith(("v20.", "v22.")):
    sh("curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && apt-get install -y -qq nodejs")

import base64
rc_cfg = Path("/content/rclone_ep.conf")
rc_cfg.write_bytes(base64.b64decode("__RCLONE_B64__"))
sh(f'rclone --config "{rc_cfg}" copy "__BUNDLE_GDRIVE__" /content/ -v')

sh("rm -rf /content/proj && mkdir -p /content/proj /content/out_mp4")
sh("tar -xzf /content/tk_voiced_bundle.tar.gz -C /content/proj")
os.chdir("/content/proj")
sh("npm ci --prefer-offline || npm install")
sh("npx remotion bundle src/index.tsx --out-dir=/content/remotion_bundle")

pf = sorted(glob.glob("/content/proj/batch_props/*.json"))[0]
d = json.loads(Path(pf).read_text(encoding="utf-8"))
lid = d["lessonId"]
out_mp4 = f"/content/out_mp4/{lid}.mp4"
sh(f'npx remotion still /content/remotion_bundle GKD-Lesson-Classroom-v4 /content/out_mp4/proof_still_{lid}.png --props="{pf}" --frame=420 --gl=angle')
# If Outro Kurals showcase exists, also capture a proof still inside the Outro song!
outro_seg = next((s for s in d.get("segments", []) if s.get("kind") == "outro_kurals"), None)
if outro_seg:
    outro_frame = int((float(outro_seg["start"]) + 8.0) * 30)
    sh(f'npx remotion still /content/remotion_bundle GKD-Lesson-Classroom-v4 /content/out_mp4/proof_outro_{lid}.png --props="{pf}" --frame={outro_frame} --gl=angle', check=False)

cpu_cnt = os.cpu_count() or 4
conc = min(6, max(2, cpu_cnt))
log(f"Rendering FULL VOICED 1080p episode {lid} ({d['totalDurationSec']}s, conc={conc})...")
p = subprocess.Popen(
    f'npx remotion render /content/remotion_bundle GKD-Lesson-Classroom-v4 "{out_mp4}" --props="{pf}" --codec=h264 --crf=20 --pixel-format=yuv420p --concurrency={conc} --gl=angle',
    shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=1
)
last_b = time.time()
for ln in p.stdout:
    if any(k in ln for k in ("Rendered", "Encoded", "Stitch", "Error", "Failed")):
        if time.time() - last_b >= 10 or "Error" in ln or "Failed" in ln:
            print(f"[{time.strftime('%H:%M:%S')}] [{lid}] {ln.strip()}", flush=True)
            last_b = time.time()
rc = p.wait()
if rc != 0 or not Path(out_mp4).exists():
    raise RuntimeError(f"Render failed rc={rc}")

# Upload directly from Colab -> Google Drive over Google's backbone (~2s, zero proxy timeout!)
dest = Path("/content/proj/gdrive_dest.txt").read_text(encoding="utf-8").strip().rstrip("/") + "/"
sh(f'rclone --config "{rc_cfg}" copy "{out_mp4}" "{dest}" -v')
sh(f'rclone --config "{rc_cfg}" copy "/content/out_mp4/proof_still_{lid}.png" "{dest}" -v')
if Path(f"/content/out_mp4/proof_outro_{lid}.png").exists():
    sh(f'rclone --config "{rc_cfg}" copy "/content/out_mp4/proof_outro_{lid}.png" "{dest}" -v', check=False)
rc_cfg.unlink(missing_ok=True)
log("TK_VOICED_EP_DONE_SENTINEL")
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ch", type=int, default=1)
    ap.add_argument("--mp3", required=True)
    ap.add_argument("--out-dir", default="/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Videos/Thirukkural_Male_Full_Episodes")
    ap.add_argument("--gdrive-dest", default="gdrive:GuruKulaDesam/VedicWisdomInstitute_Videos/Thirukkural_Male_Full_Episodes")
    ap.add_argument("--presenter", choices=["guru", "lotus"], default="guru")
    ap.add_argument("--lesson-id", default=None, help="Optional custom output lessonId basename")
    ap.add_argument("--timeline", default=None, help="Optional exact millisecond timeline JSON from 4-stem synthesis")
    ap.add_argument("--account", default="auto")
    args = ap.parse_args()

    ch_file = Path(f"/home/shishyan/GitHub/GuruKulaDesam-University/data/thirukkural_133_chapters/ch_{args.ch:03d}.json")
    if ch_file.exists():
        c = json.loads(ch_file.read_text(encoding="utf-8"))
    else:
        master = json.loads(MASTER_JSON.read_text(encoding="utf-8"))
        c = next(x for x in master["chapters"] if int(x["ch"]) == args.ch)
    mp3_path = Path(args.mp3).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    pcm = load_pcm_24k(mp3_path)
    if args.timeline and Path(args.timeline).exists():
        tl = json.loads(Path(args.timeline).read_text(encoding="utf-8"))
        # 4-stem broadcast audio starts right at frame 0 (Intro.wav plays across the 3.0s logo fade!)
        rms30fps, audio_dur = compute_rms_30fps(pcm, 0.0, 0.5)
        total_dur = round(audio_dur + 0.5, 3)
        cues = []
        for qc in tl.get("cues", []):
            txt = (qc.get("text") or "").strip()
            s0, s1 = float(qc["start"]), float(qc["end"])
            # Split long subtitle cues into comfortable 1-2 line chunks proportional to char length
            if len(txt) <= 78:
                cues.append({"start": round(s0, 3), "end": round(s1, 3), "text": txt})
            else:
                words = txt.split()
                chunks, buf = [], []
                for w in words:
                    if buf and len(" ".join(buf + [w])) > 72:
                        chunks.append(" ".join(buf))
                        buf = [w]
                    else:
                        buf.append(w)
                if buf:
                    chunks.append(" ".join(buf))
                tot_c = sum(len(x) for x in chunks) or 1
                cur_t = s0
                for ci, ch_txt in enumerate(chunks):
                    dt = (s1 - s0) * (len(ch_txt) / tot_c)
                    e_t = s1 if ci == len(chunks) - 1 else cur_t + dt
                    cues.append({"start": round(cur_t, 3), "end": round(e_t, 3), "text": ch_txt})
                    cur_t = e_t

        mk = tl.get("markers", {})
        t_intro_end = float(mk.get("speech_start", 11.0)) + 16.0
        # Transition from Intro to Key Kurals right when the first spoken Kural begins (works for all 133 chapters!)
        kural_needles = ["முதல் குறளில்", "அகர முதல", "குறளில் வள்ளுவர்", "குறளில்,", "குறளைக் கேளுங்கள்", "குறள் சொல்கிறது"]
        idx_path = SITE_ROOT / "data/thirukkural_133_index.json"
        if idx_path.exists():
            try:
                idx_ch = next(x for x in json.loads(idx_path.read_text(encoding="utf-8"))["chapters"] if int(x["ch"]) == args.ch)
                for kn in (c.get("featured_kurals_nums") or [])[:2]:
                    ko = next((k for k in idx_ch["kurals"] if int(k["num"]) == int(kn)), None)
                    if ko:
                        first_two = " ".join(ko["line1"].split()[:2])
                        if len(first_two) >= 5:
                            kural_needles.append(first_two)
            except Exception:
                pass
        for ci, qc in enumerate(tl.get("cues", [])):
            if ci >= 3 and any(nd in qc["text"] for nd in kural_needles):
                t_intro_end = float(qc["start"])
                break
        t_story_start = float(mk.get("interlude_1_start", audio_dur * 0.30))
        t_moral_start = float(mk.get("interlude_2_start", audio_dur * 0.72))
        t_reflect_start = t_moral_start + 18.0
        for qc in tl.get("cues", []):
            if "குடும்பத்தோடு" in qc["text"]:
                t_reflect_start = float(qc["start"])
                break
        t_outro_start = float(mk.get("outro_song_start", audio_dur - 108.0))
        segments = [
            {"kind": "intro", "moduleIdx": 0, "start": 0.0, "end": round(t_intro_end, 2)},
            {"kind": "verse", "moduleIdx": 1, "start": round(t_intro_end, 2), "end": round(t_story_start, 2)},
            {"kind": "story", "moduleIdx": 2, "start": round(t_story_start, 2), "end": round(t_moral_start, 2)},
            {"kind": "moral", "moduleIdx": 3, "start": round(t_moral_start, 2), "end": round(t_reflect_start, 2)},
            {"kind": "reflect", "moduleIdx": 4, "start": round(t_reflect_start, 2), "end": round(t_outro_start, 2)},
            {"kind": "outro_kurals", "moduleIdx": 5, "start": round(t_outro_start, 2), "end": round(total_dur, 2)},
        ]
        audio_starts_at_zero = True
    else:
        rms30fps, audio_dur = compute_rms_30fps(pcm, INTRO_LEAD, OUTRO_HOLD)
        total_dur = round(INTRO_LEAD + audio_dur + OUTRO_HOLD, 3)

        units = r133.parse_script_units(c["voiceover_script_ta"])
        spans = detect_speech_spans(pcm, units)
        cues = split_cues(units, spans, INTRO_LEAD)

        def find_unit_idx(needles, fallback_frac: float) -> float:
            if isinstance(needles, str):
                needles = (needles,)
            for needle in needles:
                for i, (txt, _) in enumerate(units):
                    if needle in txt:
                        return INTRO_LEAD + spans[i][0]
            return INTRO_LEAD + audio_dur * fallback_frac

        t1 = INTRO_LEAD + spans[min(2, len(spans) - 1)][1] + 0.35
        t2 = find_unit_idx(("முன்னோர்களின் உயர்ந்த வரலாறுகளை", "வரலாற்றில் பார்ப்போம்", "தர்மவியாதர்", "கதையில்"), 0.34)
        t3 = find_unit_idx(("வேறொரு உயர்ந்த", "வேறொரு பார்வையில்"), 0.62)
        t4 = find_unit_idx(("அன்பர்களே, தர்மவியாதர்", "உணர்த்திய உண்மை ஒன்றே", "ஆறு அறவாழ்வு"), 0.84)
        t5 = find_unit_idx(("குடும்பத்தோடு",), 0.92)
        t2 = max(t1 + 10.0, t2)
        t3 = max(t2 + 20.0, t3)
        t4 = max(t3 + 20.0, t4)
        t5 = max(t4 + 10.0, min(total_dur - 8.0, t5))

        segments = [
            {"kind": "intro", "moduleIdx": 0, "start": round(INTRO_LEAD, 2), "end": round(t1, 2)},
            {"kind": "verse", "moduleIdx": 1, "start": round(t1, 2), "end": round(t2, 2)},
            {"kind": "story", "moduleIdx": 2, "start": round(t2, 2), "end": round(t3, 2)},
            {"kind": "story2", "moduleIdx": 3, "start": round(t3, 2), "end": round(t4, 2)},
            {"kind": "moral", "moduleIdx": 4, "start": round(t4, 2), "end": round(t5, 2)},
            {"kind": "reflect", "moduleIdx": 5, "start": round(t5, 2), "end": round(total_dur, 2)},
        ]
        audio_starts_at_zero = False

    lid = args.lesson_id or (f"tk_ch{args.ch:03d}_lotus_full" if args.presenter == "lotus" else f"tk_ch{args.ch:03d}_guru_male38_full")
    s1, fd = c["story_1"], c["four_d"]
    s2 = c.get("story_2")
    outro_kurals = [
        {"num": int(k["num"]), "ta": k["ta"], "meaningTa": k["meaning_ta"]}
        for k in c.get("outro_kurals", [])
    ]
    verse_img, story1_img, story2_img, moral_img = r133.pick_chapter_images(args.ch, c["paal_ta"])
    if args.presenter == "lotus":
        teacher_name_ta = "ஆசிரியை தாமரை"
        teacher_role_ta = "திருக்குறள் வகுப்பு • குரு குல தேசம்"
        teacher_avatar = "images/teacher_lotus_ref2.jpg"
    else:
        teacher_name_ta = "குரு ஆச்சாரியார்"
        teacher_role_ta = "திருக்குறள் வகுப்பு • குரு குல தேசம்"
        teacher_avatar = "images/guru_acharya_ref1.jpg"

    props = {
        "lessonId": lid,
        "classCode": f"GKD-CH{args.ch:03d}",
        "stageTa": f"{c['paal_ta']} • {c['iyal_ta']} • குறள் {c['kural_range']}",
        "bookTitleTa": "திருக்குறள் 133 அதிகார வகுப்புகள்",
        "chapterNum": args.ch,
        "chapterTitleTa": c["adhikaram_ta"],
        "lessonCode": f"CH-{args.ch:03d}",
        "lessonTitleTa": f"அதிகாரம் {args.ch}: {c['adhikaram_ta']}",
        "lessonTitleEn": f"Adhikaram {args.ch}: {c['adhikaram_en']} (Kurals {c['kural_range']})",
        "verseTa": c["featured_kural_ta"],
        "meaningTa": c["chapter_essence_ta"],
        "translitEn": c["featured_kural_translit"],
        "sourceTa": f"திருக்குறள் • அதிகாரம் {args.ch} ({c['adhikaram_ta']}) • குறள் {c['featured_kural_num']}",
        "storyTitleTa": s1["title_ta"],
        "storyPerspectiveTa": s1["perspective_ta"],
        "storyParagraphs": s1["paragraphs_ta"],
        "story2TitleTa": s2["title_ta"] if s2 else "",
        "story2PerspectiveTa": s2["perspective_ta"] if s2 else "",
        "story2Paragraphs": s2["paragraphs_ta"] if s2 else [],
        "story2Image": f"media/{lid}_story2.jpg",
        "story2CaptionTa": f"பார்வை 2 • {s2['title_ta']}" if s2 else "",
        "storyMoralTa": c["conscience_duty_lens_ta"],
        "dutyKadamai": fd.get("duty", ""),
        "dutyKanniyam": fd.get("dignity", ""),
        "dutyKattuppadu": fd.get("discipline", ""),
        "dutyDivinity": fd.get("divinity", ""),
        "dailyAction": c["daily_action_ta"],
        "reflectQuestionTa": c["reflect_question_ta"],
        "teacherNameTa": teacher_name_ta,
        "teacherRoleTa": teacher_role_ta,
        "teacherAvatar": teacher_avatar,
        "audioFile": f"media/{lid}.mp3",
        "silentVoiceoverMode": False,
        "audioStartsAtZero": audio_starts_at_zero,
        "outroKurals": outro_kurals,
        "verseImage": f"media/{lid}_verse.jpg",
        "verseCaptionTa": f"அதிகாரம் {args.ch} • {c['adhikaram_ta']}",
        "storyImage": f"media/{lid}_story1.jpg",
        "storyCaptionTa": f"வேத வரலாறு • {s1['title_ta']}" if not s2 else f"பார்வை 1 • {s1['title_ta']}",
        "moralImage": f"media/{lid}_moral.jpg",
        "moralCaptionTa": "கடமை • கண்ணியம் • கட்டுப்பாடு • தெய்வீகம்",
        "introLeadSec": INTRO_LEAD,
        "outroHoldSec": OUTRO_HOLD,
        "audioDurationSec": round(audio_dur, 3),
        "totalDurationSec": total_dur,
        "segments": segments,
        "subCues": cues,
        "rms30fps": rms30fps,
    }
    print(f"Built waveform-locked full episode props: {lid} ({total_dur:.1f}s, {len(cues)} cues, segs={[s['end'] for s in segments]})")

    with tempfile.TemporaryDirectory(prefix="gkd_tk_voiced_") as tmp:
        tmp_p = Path(tmp)
        prop_file = tmp_p / f"{lid}.json"
        prop_file.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")
        bundle = tmp_p / "tk_voiced_bundle.tar.gz"
        with tarfile.open(bundle, "w:gz") as tf:
            for rel in ("package.json", "package-lock.json", "tsconfig.json", "remotion.config.ts", "src"):
                src = PROJECT_DIR / rel
                if src.exists():
                    tf.add(src, arcname=rel)
            for rel in (
                "public/bg_mountain_waterfalls.mp4",
                "public/logo_intro.mp4",
                "public/fonts",
                "public/images/brand_logo.png",
                "public/images/guru_acharya_ref1.jpg",
                "public/images/teacher_lotus_ref2.jpg",
            ):
                src = PROJECT_DIR / rel
                if src.exists():
                    tf.add(src, arcname=rel)
            tf.add(prop_file, arcname=f"batch_props/{lid}.json")
            tf.add(mp3_path, arcname=f"public/{props['audioFile']}")
            tf.add(verse_img, arcname=f"public/{props['verseImage']}")
            tf.add(story1_img, arcname=f"public/{props['storyImage']}")
            tf.add(story2_img, arcname=f"public/{props['story2Image']}")
            tf.add(moral_img, arcname=f"public/{props['moralImage']}")
            dest_txt = tmp_p / "gdrive_dest.txt"
            dest_txt.write_text(args.gdrive_dest, encoding="utf-8")
            tf.add(dest_txt, arcname="gdrive_dest.txt")

        # Stage bundle via Google Drive rclone (~2s) — ZERO slow Colab Jupyter upload!
        bundle_gdrive = f"gdrive:GuruKulaDesam/tmp_colab_bundles/tk_voiced_bundle.tar.gz"
        subprocess.run(["rclone", "copyto", str(bundle), bundle_gdrive], check=True)
        print(f"[{time.strftime('%H:%M:%S')}] Staged bundle to Google Drive ({bundle.stat().st_size/(1024*1024):.1f} MB)", flush=True)

        import base64
        rclone_conf = Path.home() / ".config/rclone/rclone.conf"
        assert rclone_conf.exists(), f"Missing {rclone_conf}"
        rc_b64 = base64.b64encode(rclone_conf.read_bytes()).decode("ascii")
        runner = tmp_p / "remote_voiced_render.py"
        runner.write_text(
            REMOTE_VOICED_RENDER.replace("__RCLONE_B64__", rc_b64).replace("__BUNDLE_GDRIVE__", bundle_gdrive),
            encoding="utf-8",
        )

        acct = sid = None
        for w_try in range(1, 121):
            try:
                acct, sid = r133.provision_colab(args.account)
                break
            except RuntimeError:
                print(f"[{time.strftime('%H:%M:%S')}] All Colab slots briefly busy (poll #{w_try}); retrying in 15s...", flush=True)
                time.sleep(15)
        if not sid:
            raise RuntimeError("No Colab slot available after waiting 30 min")
        try:
            time.sleep(5)
            out = ""
            for try_i in range(1, 4):
                _, out = r133.colab_cmd(acct, ["exec", "-s", sid, "--timeout", "0", "-f", str(runner)], check=False, stream=True)
                if "TK_VOICED_EP_DONE_SENTINEL" in out:
                    break
                if "RuntimeError: Connection was lost." in out and try_i < 3:
                    time.sleep(8)
                    continue
                break
            if "TK_VOICED_EP_DONE_SENTINEL" not in out:
                raise RuntimeError("Voiced full episode render failed!")

            dest = args.gdrive_dest.rstrip("/") + "/"
            links = {}
            for fname in (f"{lid}.mp4", f"proof_still_{lid}.png"):
                lnk = subprocess.check_output(["rclone", "link", dest + fname], text=True).strip()
                links[fname] = lnk
                print(f"GDRIVE_FULL_EP {fname} => {lnk}", flush=True)
            # Pull tiny proof still locally for visual QA
            subprocess.run(["rclone", "copy", dest + f"proof_still_{lid}.png", str(out_dir)], check=False)
            (out_dir / "gdrive_full_ep_links.json").write_text(json.dumps(links, indent=2), encoding="utf-8")
        finally:
            r133.colab_cmd(acct, ["stop", "-s", sid], timeout=60, check=False)


if __name__ == "__main__":
    main()
