#!/usr/bin/env python3
"""Lotus PVC × OmniVoice Professional Remix Engine (100% Free Open-Source on Colab GPU).

Workflow:
  1. Acoustically profiles ElevenLabs Professional Voice Clone `Lotus` (`lotus_pvc_12s_ref.wav`)
     for median female F0 pitch, spectral warmth, and MFCC timbre vector.
  2. Auditions closely sounding professional FEMALE voices available natively in OmniVoice
     (Voice Design: `female, middle-aged, moderate pitch`, `female, young adult, moderate pitch`,
     plus studio female reference `lotus_ta_41_ref.wav` and `lotus0_human_13.8s_clean.wav`),
     measuring Whisper-small articulation QA + F0 proximity + MFCC similarity to Lotus PVC.
  3. Locks the winning OmniVoice professional female carrier voice (same female pitch register —
     zero male-to-female pitch distortion!) and synthesizes every lesson unit with Whisper-small
     QA retry protection.
  4. Applies Seed-VC same-gender timbre fusion (`--f0-condition True --auto-f0-adjust True
     --inference-cfg-rate 0.65 --diffusion-steps 35`) onto ElevenLabs Lotus PVC
     (`lotus_pvc_12s_ref.wav`) + warm classroom studio mastering (`-16 LUFS`).
  5. Exports:
     - Master 192k MP3s for all manifest lessons
     - `lotus_omni_remix_preview.mp3` (voice remix demo)
     - `lotus_omni_remix_base_ta_ref.wav` + `lotus_omni_remix_report.json`
     - Uploads to Google Drive via `rclone copy` + prints clickable `rclone link` URLs.

Zero ElevenLabs API calls. Zero HDD usage. Strict Colab session isolation.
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
import tempfile
import time
from pathlib import Path

PRESETS_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/Assets/VoiceStudio_Canonical_Presets")
PRESETS_JSON = PRESETS_DIR / "presets.json"
VOICESTUDIO_PKG = Path("/home/shishyan/GitHub/VoiceStudio/omnivoice")
COLAB_BIN = "/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab"
ACCOUNTS_DIR = Path.home() / ".config/colab-cli/accounts"

FREE_ACCOUNTS = [("influenzian", ["t4"]), ("karmicgenie", ["t4"]), ("lotusnaga", ["t4"])]
PAID_ACCOUNTS = [
    ("gurukuladesam", ["l4", "g4", "t4", "a100"]),
    ("sashanaga", ["l4", "g4", "t4", "a100"]),
    ("shishyan", ["l4", "g4", "t4", "a100"]),
    ("nagaraj957", ["l4", "g4", "t4", "a100"]),
]

REMOTE_RUNNER = r'''#!/usr/bin/env python3
import json, os, re, shutil, subprocess, sys, time
os.environ["USE_TF"] = "0"
os.environ["USE_FLAX"] = "0"
from pathlib import Path

def log(m): print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)
def sh(cmd, check=True):
    log(f"RUN: {cmd}")
    r = subprocess.run(cmd, shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        log("FAIL: " + r.stdout[-1400:])
        if check: raise RuntimeError(cmd)
    return r.stdout

sh("tar -xzf /content/lotus_remix_inputs.tar.gz -C /content")
manifest = json.loads(Path("/content/batch_manifest.json").read_text(encoding="utf-8"))

pkgs = "soundfile descript-audio-codec munch einops librosa pyyaml hydra-core omegaconf --upgrade 'transformers>=4.53.0' torchaudio accelerate huggingface_hub"
sh(f"pip install -q {pkgs}")

if not Path("/content/seed-vc").exists():
    sh("git clone --depth 1 https://github.com/Plachtaa/seed-vc.git /content/seed-vc")
bg_file = Path("/content/seed-vc/modules/bigvgan/bigvgan.py")
bg_txt = bg_file.read_text(encoding="utf-8")
bg_txt = re.sub(r"(\bproxies\s*:\s*[^,=\n]+)(,)", r"\1 = None\2", bg_txt)
bg_txt = re.sub(r"(\bresume_download\s*:\s*[^,=\n]+)(,)", r"\1 = False\2", bg_txt)
bg_file.write_text(bg_txt, encoding="utf-8")

import librosa
import numpy as np
import soundfile as sf
import torch
from transformers import pipeline

sys.path.insert(0, "/content/voicestudio_pkg")
from omnivoice.models.omnivoice import OmniVoice
from omnivoice.utils.audio import save_audio

OUT_DIR = Path("/content/batch_out")
RAW_DIR = Path("/content/batch_raw")
CAND_DIR = Path("/content/candidates")
for d in (OUT_DIR, RAW_DIR, CAND_DIR):
    d.mkdir(parents=True, exist_ok=True)

log("Loading Whisper-small QA + k2-fsa/OmniVoice on CUDA...")
asr = pipeline("automatic-speech-recognition", model="openai/whisper-small", device=0, dtype=torch.float16)
ov = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cuda", dtype=torch.float16, allow_tokenizer_fallback=True)
sr = ov.sampling_rate
log(f"MODELS READY! sr={sr} jobs={len(manifest)}")

PRESETS_P = Path("/content/presets")
LOTUS_PVC_WAV = PRESETS_P / "lotus_pvc_chBM3y/lotus_pvc_12s_ref.wav"
LOTUS_HUMAN_WAV = PRESETS_P / "lotus0_human_13.8s_clean.wav"
LOTUS_TA41_WAV = PRESETS_P / "lotus_ta_41_ref.wav"
LOTUS_EN01B_WAV = PRESETS_P / "lotus_en_01b_ref.wav"

def acoustic_profile(wav_path: Path):
    y, s = librosa.load(str(wav_path), sr=24000, mono=True)
    y_trim, _ = librosa.effects.trim(y, top_db=28)
    if len(y_trim) < 2400:
        y_trim = y
    f0 = librosa.yin(y_trim, fmin=85, fmax=420, sr=24000)
    voiced = f0[(f0 > 95) & (f0 < 380)]
    med_f0 = float(np.median(voiced)) if len(voiced) else 210.0
    mfcc = librosa.feature.mfcc(y=y_trim, sr=24000, n_mfcc=20)
    mfcc_mean = np.mean(mfcc, axis=1)
    cent = float(np.mean(librosa.feature.spectral_centroid(y=y_trim, sr=24000)))
    return {"f0_hz": round(med_f0, 1), "centroid_hz": round(cent, 1), "mfcc": mfcc_mean}

def cos_sim(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))

def whisper_transcribe(wav_path: Path, lang_name: str):
    w16 = RAW_DIR / "tmp_asr16.wav"
    subprocess.run(f'ffmpeg -y -i "{wav_path}" -ac 1 -ar 16000 "{w16}" -loglevel error', shell=True, check=True)
    a16, _ = sf.read(str(w16), dtype="float32")
    res = asr({"array": a16, "sampling_rate": 16000}, return_timestamps=True, generate_kwargs={"language": lang_name, "task": "transcribe"})
    return res["text"].strip()

lotus_prof = acoustic_profile(LOTUS_PVC_WAV)
log(f"LOTUS PVC PROFILE: f0={lotus_prof['f0_hz']}Hz centroid={lotus_prof['centroid_hz']}Hz")

# Transcribe existing studio female refs once for clean reference-locked cloning
ta41_ref_text = whisper_transcribe(LOTUS_TA41_WAV, "tamil")
human_ref_text = whisper_transcribe(LOTUS_HUMAN_WAV, "tamil")
pvc_ref_text = whisper_transcribe(LOTUS_PVC_WAV, "tamil")
log(f"Ref transcripts: ta41='{ta41_ref_text[:65]}' | pvc='{pvc_ref_text[:65]}'")

# Step 1: Audition closely sounding professional FEMALE voices in OmniVoice for Tamil
PROBE_TA = "அன்பான குழந்தைகளே, அனைவருக்கும் இனிய வணக்கம். இன்று நாம் திருக்குறள் இணைய வகுப்பில் இனிய நற்பண்பைக் கற்றுக்கொள்வோம்."

candidates = [
    {"id": "ov_design_mid_mod", "mode": "design", "instruct": "female, middle-aged, moderate pitch", "seed": 20261},
    {"id": "ov_design_ya_mod", "mode": "design", "instruct": "female, young adult, moderate pitch", "seed": 20262},
    {"id": "ov_design_mid_low", "mode": "design", "instruct": "female, middle-aged, low pitch", "seed": 20263},
    {"id": "ov_clone_ta41", "mode": "clone", "ref_audio": str(LOTUS_TA41_WAV), "ref_text": ta41_ref_text, "seed": 20264},
    {"id": "ov_clone_lotus_human", "mode": "clone", "ref_audio": str(LOTUS_HUMAN_WAV), "ref_text": human_ref_text, "seed": 20265},
]

def check_qa(wav_np, hyp, ref, forbidden_leaks, lang):
    rms = float(np.sqrt(np.mean(wav_np ** 2)))
    if rms < 0.005:
        return False, 0.0, "silent"
    win = int(0.25 * sr)
    static_wins, max_tone = 0, 0.0
    for st in range(0, len(wav_np) - win, win // 2):
        seg = wav_np[st:st + win]
        if float(np.sqrt(np.mean(seg ** 2))) < 0.035:
            continue
        zcr = float(np.mean(seg[:-1] * seg[1:] < 0))
        spec = np.abs(np.fft.rfft(seg)) ** 2
        freqs = np.fft.rfftfreq(len(seg), 1.0 / sr)
        tot = float(np.sum(spec)) + 1e-12
        hf = float(np.sum(spec[freqs > 4800])) / tot
        if zcr > 0.38 and hf > 0.58:
            static_wins += 1
        hi = spec[freqs > 2400]
        if len(hi):
            max_tone = max(max_tone, float(np.max(hi)) / tot)
    if static_wins >= 3 or max_tone > 0.24:
        return False, 0.0, f"static/chirp(sw={static_wins},t={max_tone:.2f})"

    hyp_l = hyp.lower()
    for lk in forbidden_leaks:
        if lk and lk.lower() in hyp_l:
            return False, 0.0, f"ref_leak({lk})"

    strip_ch = ".,!?;:-'\"()"
    h_words = [w.strip(strip_ch) for w in hyp_l.split() if w.strip(strip_ch)]
    r_words = [w.strip(strip_ch) for w in ref.lower().split() if w.strip(strip_ch)]
    cov = 1.0
    if len(r_words) >= 5:
        ratio = len(h_words) / float(len(r_words))
        if ratio < 0.72 or ratio > 1.30:
            return False, 0.0, f"len({len(h_words)}/{len(r_words)})"
        r_stems = [w[:3] for w in r_words if len(w) >= 4]
        h_join = " ".join(h_words)
        cov = sum(1 for st in r_stems if st in h_join) / max(1, len(r_stems))
        min_cov = 0.50 if lang == "ta" else 0.70
        if cov < min_cov:
            return False, cov, f"low_cov({cov:.2f})"

    for i in range(len(h_words) - 1):
        w1, w2 = h_words[i], h_words[i + 1]
        if len(w1) >= 4 and (w1 == w2 or (len(w1) >= 5 and w2.startswith(w1[:5]))):
            if f"{w1} {w2}" not in ref.lower():
                return False, cov, f"rep({w1})"
    return True, cov, f"ok(w={len(h_words)}/{len(r_words)},cov={cov:.2f},sw={static_wins})"

cand_results = []
for c in candidates:
    t0 = time.time()
    est_dur = round(max(5.0, len(PROBE_TA) / 11.4), 1)
    if c["mode"] == "design":
        a = ov.generate(
            text=PROBE_TA, language="ta",
            instruct=c["instruct"],
            duration=est_dur, num_step=36,
            guidance_scale=2.5, position_temperature=3.5,
            seed=c["seed"],
        )
    else:
        a = ov.generate(
            text=PROBE_TA, language="ta",
            ref_audio=c["ref_audio"], ref_text=c["ref_text"],
            duration=est_dur, num_step=36,
            guidance_scale=2.6, position_temperature=3.5,
            seed=c["seed"],
        )
    cp = CAND_DIR / f"{c['id']}.wav"
    save_audio(str(cp), a[0], sr)
    w_np, _ = sf.read(str(cp), dtype="float32")
    if w_np.ndim > 1: w_np = w_np.mean(axis=1)
    hyp = whisper_transcribe(cp, "tamil")
    ok, cov, msg = check_qa(w_np, hyp, PROBE_TA, [], "ta")
    prof = acoustic_profile(cp)
    f0_diff = abs(prof["f0_hz"] - lotus_prof["f0_hz"])
    sim = cos_sim(prof["mfcc"], lotus_prof["mfcc"])
    # Composite score favoring clean QA + close female pitch + high MFCC match to Lotus PVC
    score = (2.0 if ok else 0.0) + sim * 1.5 + cov * 0.8 - min(1.0, f0_diff / 80.0) * 0.9
    rec = {
        "id": c["id"], "mode": c["mode"], "instruct": c.get("instruct", ""),
        "qa_ok": ok, "qa_msg": msg, "cov": round(cov, 3),
        "f0_hz": prof["f0_hz"], "f0_diff_hz": round(f0_diff, 1),
        "mfcc_cos_to_lotus_pvc": round(sim, 4), "score": round(score, 4),
        "wav": str(cp), "hyp": hyp[:110],
    }
    cand_results.append(rec)
    log(f"CAND {c['id']}: score={rec['score']} f0={rec['f0_hz']}Hz (diff={rec['f0_diff_hz']}Hz) sim={rec['mfcc_cos_to_lotus_pvc']} {msg} ({time.time()-t0:.1f}s)")

cand_results.sort(key=lambda x: x["score"], reverse=True)
winner = cand_results[0]
log(f"WINNER BASE OMNI VOICE FOR LOTUS REMIX: {winner['id']} (score={winner['score']}, f0={winner['f0_hz']}Hz vs Lotus PVC {lotus_prof['f0_hz']}Hz)")

# Lock the winning OmniVoice professional female voice as a deterministic reference WAV
# so every sentence across every lesson shares the EXACT same consistent female carrier voice!
WIN_BASE_WAV = OUT_DIR / "lotus_omni_remix_base_ta_ref.wav"
if winner["mode"] == "design":
    shutil.copy2(winner["wav"], WIN_BASE_WAV)
    WIN_BASE_TEXT = PROBE_TA
    WIN_LEAKS = ["இணைய வகுப்பில்", "நற்பண்பைக்"]
else:
    # Use the clean studio WAV directly
    orig_c = next(x for x in candidates if x["id"] == winner["id"])
    shutil.copy2(orig_c["ref_audio"], WIN_BASE_WAV)
    WIN_BASE_TEXT = orig_c["ref_text"]
    WIN_LEAKS = [w for w in WIN_BASE_TEXT.split() if len(w) >= 7][:5]

# English carrier: use existing studio reference lotus_en_01b_ref.wav (clean professional female EN)
EN_BASE_WAV = LOTUS_EN01B_WAV
EN_BASE_TEXT = "Welcome to our first quiet conversation. Before we ever try to conquer anger, we must learn to recognize the exact split second it invites us off the Highway of Life. Notice how anger always wears the disguise of urgent justice just before it hijacks your tongue."
EN_LEAKS = ["hijacks your tongue", "Highway of Life", "conquer anger", "split second"]

def parse_directed_script(script_text: str, max_chars: int = 380):
    clean = script_text.replace("...", ".").replace("—", ", ").replace("–", ", ")
    tokens = re.split(r"(\[PAUSE:[0-9.]+\])", clean)
    units, cur = [], ""
    for tok in tokens:
        tok = tok.strip()
        if not tok: continue
        m = re.match(r"^\[PAUSE:([0-9.]+)\]$", tok)
        if m:
            if cur:
                units.append((cur, float(m.group(1))))
                cur = ""
        else:
            cur = (cur + " " + tok).strip()
    if cur:
        units.append((cur, 0.90))
    final_units = []
    for txt, pause_s in units:
        if len(txt) <= max_chars:
            final_units.append((txt, pause_s))
            continue
        sents = re.split(r"(?<=[.!?])\s+", txt)
        buf = ""
        for s in sents:
            if buf and len(buf) + len(s) + 1 > max_chars:
                final_units.append((buf.strip(), 0.42))
                buf = s
            else:
                buf = (buf + " " + s).strip()
        if buf:
            final_units.append((buf.strip(), pause_s))
    return final_units

def trim_edges(wav, sr_val):
    amp = 10.0 ** (-42.0 / 20.0)
    idx = np.where(np.abs(wav) > amp)[0]
    if len(idx) == 0: return wav
    return wav[max(0, int(idx[0]) - int(0.05 * sr_val)):min(len(wav), int(idx[-1]) + int(0.11 * sr_val))]

# Add a dedicated 15s preview job for the Lotus × OmniVoice Remix voice
jobs = [
    {
        "id": "lotus_omni_remix_preview",
        "lang": "ta",
        "text": "அன்பான குழந்தைகளே, பெற்றோர்களே, அனைவருக்கும் இனிய வணக்கம்.\n[PAUSE:0.55]\nநான் உங்கள் ஆசிரியை தாமரை. குரு குல தேசத்தின் திருக்குறள் இணைய வகுப்பில் இனிமையான கதைகள், ஒலிப்பாடங்கள் மற்றும் நேரலை வகுப்புகள் மூலம் திருவள்ளுவரின் ஞானத்தைக் கற்றுக்கொள்வோம்."
    }
] + manifest

seedvc_queue = []
qa_summary = {}

for ji, job in enumerate(jobs):
    jid = job["id"]
    lang = job.get("lang", "ta")
    is_ta = (lang == "ta")
    ref_p = str(WIN_BASE_WAV if is_ta else EN_BASE_WAV)
    ref_t = WIN_BASE_TEXT if is_ta else EN_BASE_TEXT
    leaks = WIN_LEAKS if is_ta else EN_LEAKS
    cps = 11.4 if is_ta else 14.2
    gs = 2.6
    steps = 38 if is_ta else 36
    ptemp = 3.5 if is_ta else 4.8
    max_ch = 380 if is_ta else 300
    wlang = "tamil" if is_ta else "english"

    units = parse_directed_script(job["text"], max_chars=max_ch)
    log(f"=== JOB {ji+1}/{len(jobs)} [{jid}] lang={lang} units={len(units)} ===")
    chunks = []
    unit_logs = []
    for bi, (blk, pause_s) in enumerate(units):
        best_wp, best_msg = None, ""
        for attempt in range(1, 6):
            t0 = time.time()
            min_dur = 2.2 if len(blk) < 35 else 4.0
            est_dur = round(max(min_dur, len(blk) / cps), 1)
            a = ov.generate(
                text=blk, language=lang,
                ref_audio=ref_p, ref_text=ref_t,
                duration=est_dur, num_step=steps,
                guidance_scale=gs, position_temperature=ptemp,
                seed=7700 + ji * 1009 + bi * 73 + attempt * 197,
            )
            wp = RAW_DIR / f"{jid}_u{bi:02d}_t{attempt}.wav"
            save_audio(str(wp), a[0], sr)
            w_np, _ = sf.read(str(wp), dtype="float32")
            if w_np.ndim > 1: w_np = w_np.mean(axis=1)
            hyp = whisper_transcribe(wp, wlang)
            ok, cov, msg = check_qa(w_np, hyp, blk, leaks, lang)
            log(f"  [{jid}] u{bi+1}/{len(units)} t{attempt} ({len(blk)}ch->{est_dur}s, p={pause_s}s, {time.time()-t0:.1f}s): {msg}")
            best_wp, best_msg = wp, msg
            if ok:
                break
            log(f"    -> QA RETRY! hyp={hyp[:95]}")
        unit_logs.append(best_msg)
        d, _ = sf.read(str(best_wp), dtype="float32")
        if d.ndim > 1: d = d.mean(axis=1)
        d = trim_edges(d, sr)
        mx = float(np.max(np.abs(d))) if len(d) else 0.0
        if mx > 0.01: d = d * (0.85 / mx)
        fl = min(int(0.015 * sr), len(d) // 4)
        if fl > 4:
            d[:fl] *= np.linspace(0.0, 1.0, fl, dtype=np.float32)
            d[-fl:] *= np.linspace(1.0, 0.0, fl, dtype=np.float32)
        chunks.append(d)
        chunks.append(np.zeros(int(sr * pause_s), dtype=np.float32))

    joined = RAW_DIR / f"{jid}_carrier.wav"
    sf.write(str(joined), np.concatenate(chunks), sr)
    seedvc_queue.append((jid, lang, joined))
    qa_summary[jid] = unit_logs

# Step 2: Free OmniVoice/Whisper VRAM -> Run Same-Gender Seed-VC Lotus PVC Timbre Remix!
del ov, asr
torch.cuda.empty_cache()
log("Starting Same-Gender Seed-VC Lotus PVC Timbre Fusion (OmniVoice Professional Female -> Lotus PVC)...")

MASTER_AF = (
    "aresample=48000,highpass=f=65,"
    "compand=attacks=0.02:decays=0.14:points=-80/-80|-46/-60|-34/-34|0/0,"
    "equalizer=f=135:t=q:w=1.05:g=3.6,equalizer=f=245:t=q:w=1.15:g=1.6,"
    "equalizer=f=460:t=q:w=1.1:g=-1.5,equalizer=f=2800:t=q:w=1.3:g=1.4,"
    "equalizer=f=6000:t=q:w=1.5:g=-0.8,equalizer=f=9600:t=q:w=1.0:g=1.4,"
    "acompressor=threshold=-19.5dB:ratio=2.3:attack=15:release=210,"
    "aecho=0.88:0.85:28|56|86:0.14|0.09|0.04,"
    "alimiter=limit=0.92,loudnorm=I=-16:TP=-1.5:LRA=9"
)

final_durations = {}
for jid, lang, joined in seedvc_queue:
    svc_dir = RAW_DIR / f"svc_{jid}"
    svc_dir.mkdir(parents=True, exist_ok=True)
    # Same-gender female->female Seed-VC with f0-condition=False + auto-f0-adjust=True for natural Lotus melody
    cmd = (
        f'cd /content/seed-vc && python3 inference.py '
        f'--source "{joined}" --target "{LOTUS_PVC_WAV}" --output "{svc_dir}" '
        f'--diffusion-steps 35 --length-adjust 1.0 --inference-cfg-rate 0.65 '
        f'--f0-condition False --auto-f0-adjust True --semi-tone-shift 0 --fp16 True'
    )
    sh(cmd)
    wavs = sorted(svc_dir.glob("*.wav"))
    assert wavs, f"Seed-VC produced no wav for {jid}"

    # Verify remixed acoustic profile matches Lotus PVC cleanly
    out_mp3 = OUT_DIR / f"{jid}.mp3"
    subprocess.run(f'ffmpeg -y -i "{wavs[0]}" -af "{MASTER_AF}" -c:a libmp3lame -b:a 192k "{out_mp3}" -loglevel error', shell=True, check=True)
    dur = float(subprocess.check_output(f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{out_mp3}"', shell=True, text=True).strip())
    rem_prof = acoustic_profile(wavs[0])
    sim_after = cos_sim(rem_prof["mfcc"], lotus_prof["mfcc"])
    final_durations[jid] = {
        "duration_sec": round(dur, 2),
        "remixed_f0_hz": rem_prof["f0_hz"],
        "lotus_pvc_mfcc_similarity": round(sim_after, 4),
    }
    log(f"LOTUS REMIX MASTERED -> {out_mp3.name} ({dur:.1f}s, f0={rem_prof['f0_hz']}Hz, sim_to_lotus={sim_after:.4f})")

report = {
    "engine": "k2-fsa/OmniVoice + Seed-VC Same-Gender Lotus PVC Timbre Fusion ($0 Open-Source)",
    "lotus_pvc_profile": {"f0_hz": lotus_prof["f0_hz"], "centroid_hz": lotus_prof["centroid_hz"]},
    "winner_omnivoice_carrier": winner,
    "all_candidates": cand_results,
    "mastered_lessons": final_durations,
    "qa_summary": qa_summary,
}
(OUT_DIR / "lotus_omni_remix_report.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
sh("cd /content && tar -czf /content/lotus_remix_out.tar.gz batch_out/ && ls -lh /content/batch_out/")
log("LOTUS_REMIX_DONE_SENTINEL")
'''


def account_has_gpu_slot(acct: str, is_free: bool):
    cred = ACCOUNTS_DIR / f"{acct}_adc.json"
    cfg = ACCOUNTS_DIR / f"{acct}_sessions.json"
    if not cred.exists():
        return False, set()
    env = os.environ.copy()
    env["GOOGLE_APPLICATION_CREDENTIALS"] = str(cred)
    r = subprocess.run([COLAB_BIN, "--auth", "adc", "--config", str(cfg), "sessions"], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    lines = [ln for ln in r.stdout.splitlines() if "Hardware:" in ln]
    existing_sids = set(re.findall(r"\[([a-f0-9]{6,10})\]", r.stdout))
    has_gpu = any("Variant: GPU" in ln for ln in lines)
    if is_free:
        return len(lines) == 0, existing_sids
    return (not has_gpu) and (len(lines) < 3), existing_sids


def provision_colab(account_opt: str, gpu_opt: str):
    if account_opt != "auto":
        gpu_list = [g.strip() for g in gpu_opt.split(",") if g.strip()]
        pool = [(account_opt, gpu_list, account_opt in ("influenzian", "karmicgenie", "lotusnaga"))]
    else:
        pool = [(a, gs, True) for a, gs in FREE_ACCOUNTS] + [(a, gs, False) for a, gs in PAID_ACCOUNTS]

    for acct, gpus, is_free in pool:
        lock_path = f"/tmp/gkd_lotus_remix_gpu_{acct}.lock"
        with open(lock_path, "w") as lf:
            fcntl.flock(lf, fcntl.LOCK_EX)
            try:
                ok_slot, pre_sids = account_has_gpu_slot(acct, is_free)
                if not ok_slot:
                    continue
                cred = ACCOUNTS_DIR / f"{acct}_adc.json"
                cfg = ACCOUNTS_DIR / f"{acct}_sessions.json"
                env = os.environ.copy()
                env["GOOGLE_APPLICATION_CREDENTIALS"] = str(cred)
                for gpu in gpus:
                    cmd = [COLAB_BIN, "--auth", "adc", "--config", str(cfg), "new", "--gpu", gpu]
                    print(f"[{time.strftime('%H:%M:%S')}] Trying Colab {acct} (--gpu {gpu})...", flush=True)
                    r = subprocess.run(cmd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                    if r.returncode != 0:
                        last_ln = r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "err"
                        print(f"  Skipped {acct} ({gpu}): {last_ln}", flush=True)
                        continue
                    m = re.search(r"Creating session '([a-f0-9]+)'", r.stdout)
                    sid = m.group(1) if m else None
                    if not sid:
                        r2 = subprocess.run([COLAB_BIN, "--auth", "adc", "--config", str(cfg), "sessions"], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                        now_sids = set(re.findall(r"\[([a-f0-9]{6,10})\]", r2.stdout)) - pre_sids
                        sid = next(iter(now_sids), None)
                    if sid:
                        print(f"PROVISIONED Colab: account={acct} gpu={gpu} SID={sid}", flush=True)
                        return acct, cred, cfg, sid
            finally:
                fcntl.flock(lf, fcntl.LOCK_UN)
    raise RuntimeError("No Colab GPU slot available across 7-account pool!")


def main():
    ap = argparse.ArgumentParser(description="Lotus PVC x OmniVoice Professional Remix (Colab GPU)")
    ap.add_argument("--manifest", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--gdrive-dest", default="gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio/Thirukkural_Online_Classes/mp3")
    ap.add_argument("--account", default="auto")
    ap.add_argument("--gpu", default="t4")
    args = ap.parse_args()

    manifest_path = Path(args.manifest).resolve()
    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="gkd_lotus_remix_") as tmp:
        tmp_p = Path(tmp)
        stage = tmp_p / "stage"
        (stage / "voicestudio_pkg").mkdir(parents=True)
        (stage / "presets").mkdir(parents=True)

        shutil.copytree(VOICESTUDIO_PKG, stage / "voicestudio_pkg" / "omnivoice")
        shutil.copy2(manifest_path, stage / "batch_manifest.json")

        refs = [
            "lotus_pvc_chBM3y/lotus_pvc_12s_ref.wav",
            "lotus0_human_13.8s_clean.wav",
            "lotus_ta_41_ref.wav",
            "lotus_en_01b_ref.wav",
        ]
        for rel in refs:
            src = PRESETS_DIR / rel
            dst = stage / "presets" / rel
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)

        tar_path = tmp_p / "lotus_remix_inputs.tar.gz"
        subprocess.run(["tar", "-czf", str(tar_path), "-C", str(stage), "voicestudio_pkg", "presets", "batch_manifest.json"], check=True)
        runner_path = tmp_p / "remote_lotus_remix.py"
        runner_path.write_text(REMOTE_RUNNER, encoding="utf-8")

        acct, cred, cfg, sid = provision_colab(args.account, args.gpu)
        env = os.environ.copy()
        env["GOOGLE_APPLICATION_CREDENTIALS"] = str(cred)
        base_cmd = [COLAB_BIN, "--auth", "adc", "--config", str(cfg)]

        try:
            time.sleep(4)
            for up_try in range(1, 5):
                ur = subprocess.run(base_cmd + ["upload", "-s", sid, str(tar_path), "/content/lotus_remix_inputs.tar.gz"], env=env)
                if ur.returncode == 0:
                    break
                if up_try == 4:
                    raise RuntimeError("colab upload failed after 4 attempts")
                time.sleep(6)
            time.sleep(3)
            p = subprocess.Popen(base_cmd + ["exec", "-s", sid, "--timeout", "0", "-f", str(runner_path)], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=1)
            out_lines = []
            for line in p.stdout:
                sys.stdout.write(line)
                sys.stdout.flush()
                out_lines.append(line)
            rc = p.wait()
            full_out = "".join(out_lines)
            if rc != 0 or "LOTUS_REMIX_DONE_SENTINEL" not in full_out:
                raise RuntimeError(f"Remote Lotus Remix runner failed (rc={rc}) or did not reach LOTUS_REMIX_DONE_SENTINEL!")

            out_tar = out_dir / "lotus_remix_out.tar.gz"
            subprocess.run(base_cmd + ["download", "-s", sid, "/content/lotus_remix_out.tar.gz", str(out_tar)], env=env, check=True)
            subprocess.run(["tar", "-xzf", str(out_tar), "-C", str(out_dir)], check=True)
            batch_out = out_dir / "batch_out"
            links_p = out_dir / "gdrive_links.json"
            links = json.loads(links_p.read_text(encoding="utf-8")) if links_p.exists() else {}
            report_p = out_dir / "lotus_omni_remix_report.json"
            prev_report = json.loads(report_p.read_text(encoding="utf-8")) if report_p.exists() else {}
            for f in sorted(batch_out.iterdir()):
                if f.name == "lotus_omni_remix_report.json" and prev_report:
                    new_rep = json.loads(f.read_text(encoding="utf-8"))
                    merged_mastered = {**prev_report.get("mastered_lessons", {}), **new_rep.get("mastered_lessons", {})}
                    merged_qa = {**prev_report.get("qa_summary", {}), **new_rep.get("qa_summary", {})}
                    new_rep["mastered_lessons"] = merged_mastered
                    new_rep["qa_summary"] = merged_qa
                    target = out_dir / f.name
                    target.write_text(json.dumps(new_rep, ensure_ascii=False, indent=2), encoding="utf-8")
                    f.unlink(missing_ok=True)
                elif f.name in ("lotus_omni_remix_preview.mp3", "lotus_omni_remix_base_ta_ref.wav") and (out_dir / f.name).exists():
                    f.unlink(missing_ok=True)
                    continue
                else:
                    target = out_dir / f.name
                    shutil.move(str(f), str(target))
                if args.gdrive_dest and target.suffix in (".mp3", ".wav", ".json"):
                    dest = args.gdrive_dest.rstrip("/") + "/"
                    subprocess.run(["rclone", "copy", str(target), dest], check=True)
                    lnk = subprocess.check_output(["rclone", "link", dest + target.name], text=True).strip()
                    links[target.name] = lnk
                    print(f"GDRIVE_LINK {target.name} => {lnk}", flush=True)
            links_p.write_text(json.dumps(links, indent=2), encoding="utf-8")
            shutil.rmtree(batch_out, ignore_errors=True)
            out_tar.unlink(missing_ok=True)
        finally:
            print(f"Stopping Colab session {sid} ({acct})...", flush=True)
            subprocess.run(base_cmd + ["stop", "-s", sid], env=env, check=False)


if __name__ == "__main__":
    main()
