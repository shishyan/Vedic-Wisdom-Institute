#!/usr/bin/env python3
"""10 Distinct 100% Free Open-Source Tamil Voices × Lotus PVC Remix Audition Pack (Colab GPU).

Generates 10 side-by-side ~30-second audition samples reading Page 1 of Thirukkural Chapter 1
(கடவுள் வாழ்த்து) across 4 completely open-source TTS families — ZERO ElevenLabs API calls:
  01. AI4Bharat Indic-Parler-TTS (Jaya — Warm Expressive Storyteller) -> Seed-VC Lotus Remix
  02. AI4Bharat Indic-Parler-TTS (Kavitha — Calm Classroom Teacher)   -> Seed-VC Lotus Remix
  03. AI4Bharat Indic-Parler-TTS (Jaya — Crisp News Anchor Cadence)   -> Seed-VC Lotus Remix
  04. AI4Bharat Indic-Parler-TTS (Kavitha — Soft Motherly Narration)  -> Seed-VC Lotus Remix
  05. AI4Bharat IndicF5 (Zero-Shot Direct Lotus PVC)                  -> Light Seed-VC Lotus Polish
  06. AI4Bharat IndicF5 (Studio Female Ref 41)                        -> Seed-VC Lotus Remix
  07. OmniVoice (Voice Design: female, middle-aged, moderate pitch)   -> Seed-VC Lotus Remix
  08. OmniVoice (Voice Design: female, young adult, moderate pitch)   -> Seed-VC Lotus Remix
  09. OmniVoice (Studio Female Ref 41)                                -> Seed-VC Lotus Remix
  10. Meta MMS-TTS Tamil (facebook/mms-tts-tam VITS, calm 0.92x)      -> Seed-VC Lotus Remix

Evaluates every sample with Whisper-small Tamil articulation QA + MFCC similarity to Lotus PVC,
uploads all 10 mastered MP3s + JSON scorecard to Google Drive, and prints clickable links.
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
VOICESTUDIO_PKG = Path("/home/shishyan/GitHub/VoiceStudio/omnivoice")
COLAB_BIN = "/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab"
ACCOUNTS_DIR = Path.home() / ".config/colab-cli/accounts"
HF_TOKEN_FILE = Path.home() / ".cache/huggingface/token"

PAID_GPU_POOL = [
    ("gurukuladesam", ["l4", "t4", "a100"]),
    ("nagaraj957", ["l4", "t4", "a100"]),
    ("sashanaga", ["l4", "t4", "a100"]),
    ("shishyan", ["l4", "t4", "a100"]),
]

REMOTE_AUDITION_RUNNER = r'''#!/usr/bin/env python3
import json, os, re, shutil, subprocess, sys, time, traceback
os.environ["USE_TF"] = "0"
os.environ["USE_FLAX"] = "0"
from pathlib import Path

def log(m): print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)
def sh(cmd, check=True):
    log("RUN: " + cmd)
    r = subprocess.run(cmd, shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        log("FAIL: " + r.stdout[-1500:])
        if check: raise RuntimeError(cmd)
    return r.stdout

sh("tar -xzf /content/audition10_inputs.tar.gz -C /content")
hf_tok_p = Path("/content/hf_token.txt")
if hf_tok_p.exists():
    tok = hf_tok_p.read_text(encoding="utf-8").strip()
    if tok:
        os.environ["HF_TOKEN"] = tok
        os.environ["HUGGING_FACE_HUB_TOKEN"] = tok
        log("Loaded HF token for AI4Bharat open-source weights.")

# Install all needed open-source TTS + Seed-VC packages cleanly
sh("pip install -q soundfile librosa descript-audio-codec munch einops pyyaml hydra-core omegaconf accelerate huggingface_hub torchaudio 'transformers>=4.53.0'")
sh("pip install -q git+https://github.com/huggingface/parler-tts.git")
sh("pip install -q f5-tts", check=False)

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

RAW_DIR = Path("/content/aud_raw")
OUT_DIR = Path("/content/aud_out")
RAW_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

LOTUS_PVC_WAV = Path("/content/presets/lotus_pvc_12s_ref.wav")
LOTUS_TA41_WAV = Path("/content/presets/lotus_ta_41_ref.wav")
GURU_TA38_WAV = Path("/content/presets/guru_ta_38_ref.wav")
LOTUS_HUMAN_WAV = Path("/content/presets/lotus0_human_13.8s_clean.wav")

# Exact ~30-second Page 1 of Thirukkural Chapter 1 (கடவுள் வாழ்த்து)
SENTENCES_TA = [
    ("வணக்கம் அன்பர்களே. குருகுல தேசம் திருக்குறள் இணைய வகுப்பிற்கு உங்களை அன்போடு வரவேற்கிறோம்.", 0.55),
    ("இன்று நாம் காணும் முதல் அதிகாரம், கடவுள் வாழ்த்து.", 0.65),
    ("அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு.", 0.85),
    ("வள்ளுவர் இங்கு குருட்டுப் பக்தியையோ வெறும் சடங்குகளையோ போதிக்கவில்லை.", 0.55),
    ("இல்லறத்தில் மனசாட்சியோடு நேர்மையாக வாழ்வதே ஆதி பகவனுக்குச் செலுத்தும் உண்மையான வழிபாடு.", 0.70),
]
FULL_TEXT_TA = " ".join(s for s, _ in SENTENCES_TA)
log(f"Audition text ready: {len(FULL_TEXT_TA)} chars (~30s)")

def norm_trim(wav, sr_val):
    wav = np.asarray(wav, dtype=np.float32)
    if wav.ndim > 1:
        wav = wav.mean(axis=0 if wav.shape[0] <= 2 else 1)
    amp = 10.0 ** (-42.0 / 20.0)
    idx = np.where(np.abs(wav) > amp)[0]
    if len(idx):
        wav = wav[max(0, int(idx[0]) - int(0.04 * sr_val)):min(len(wav), int(idx[-1]) + int(0.08 * sr_val))]
    mx = float(np.max(np.abs(wav))) if len(wav) else 0.0
    if mx > 0.005:
        wav = wav * (0.85 / mx)
    return wav

def join_sentences(wav_pause_list, sr_val, out_wav: Path):
    chunks = []
    for w, pause_s in wav_pause_list:
        w = norm_trim(w, sr_val)
        fl = min(int(0.012 * sr_val), len(w) // 4)
        if fl > 4:
            w[:fl] *= np.linspace(0.0, 1.0, fl, dtype=np.float32)
            w[-fl:] *= np.linspace(1.0, 0.0, fl, dtype=np.float32)
        chunks.append(w)
        chunks.append(np.zeros(int(sr_val * pause_s), dtype=np.float32))
    sf.write(str(out_wav), np.concatenate(chunks), sr_val)

generated_carriers = []  # list of (id, label, engine, raw_wav_path)

# =====================================================================
# FAMILY 1: AI4Bharat Indic-Parler-TTS (4 distinct Tamil voices/styles)
# =====================================================================
try:
    log("--- Loading Family 1: AI4Bharat Indic-Parler-TTS ---")
    from parler_tts import ParlerTTSForConditionalGeneration
    from transformers import AutoTokenizer

    p_model = ParlerTTSForConditionalGeneration.from_pretrained("ai4bharat/indic-parler-tts").to("cuda")
    p_tok = AutoTokenizer.from_pretrained("ai4bharat/indic-parler-tts")
    p_desc_tok = AutoTokenizer.from_pretrained(p_model.config.text_encoder._name_or_path)
    p_sr = p_model.config.sampling_rate

    parler_specs = [
        ("01_IndicParler_Jaya_WarmStory_x_Lotus", "AI4Bharat Indic-Parler-TTS — Jaya (Warm Storyteller)",
         "Jaya speaks in a warm, expressive, gentle storytelling tone at a moderate pace in a quiet studio with very clear audio."),
        ("02_IndicParler_Kavitha_CalmTeacher_x_Lotus", "AI4Bharat Indic-Parler-TTS — Kavitha (Calm Teacher)",
         "Kavitha speaks in a calm, serene, clear educational voice at a slightly slow pace in a quiet room with very clear audio."),
        ("03_IndicParler_Jaya_CrispBroadcast_x_Lotus", "AI4Bharat Indic-Parler-TTS — Jaya (Crisp Broadcast)",
         "Jaya speaks in a clear, confident, articulate broadcast news style at a steady moderate pace with very high audio quality."),
        ("04_IndicParler_Kavitha_GentleMother_x_Lotus", "AI4Bharat Indic-Parler-TTS — Kavitha (Gentle Motherly)",
         "Kavitha speaks in a soft, affectionate, comforting motherly tone at a slow relaxed pace with close-mic crystal-clear audio."),
    ]
    for vid, vlabel, desc in parler_specs:
        t0 = time.time()
        parts = []
        d_in = p_desc_tok(desc, return_tensors="pt").to("cuda")
        for sent, pause_s in SENTENCES_TA:
            pr_in = p_tok(sent, return_tensors="pt").to("cuda")
            with torch.no_grad():
                gen = p_model.generate(
                    input_ids=d_in.input_ids,
                    attention_mask=d_in.attention_mask,
                    prompt_input_ids=pr_in.input_ids,
                    prompt_attention_mask=pr_in.attention_mask,
                )
            parts.append((gen.cpu().numpy().squeeze(), pause_s))
        wp = RAW_DIR / f"{vid}_base.wav"
        join_sentences(parts, p_sr, wp)
        generated_carriers.append((vid, vlabel, "ai4bharat/indic-parler-tts", wp))
        log(f"  Generated {vid} ({time.time()-t0:.1f}s)")
    del p_model, p_tok, p_desc_tok
    torch.cuda.empty_cache()
except Exception as ex:
    log(f"WARN Indic-Parler-TTS failed: {ex}\n{traceback.format_exc()[-600:]}")

# =====================================================================
# FAMILY 2: AI4Bharat IndicF5 (Open-Source Zero-Shot Indic F5-TTS)
# =====================================================================
try:
    log("--- Loading Family 2: AI4Bharat IndicF5 ---")
    from transformers import AutoModel
    f5_model = AutoModel.from_pretrained("ai4bharat/IndicF5", trust_remote_code=True)
    if hasattr(f5_model, "to"):
        f5_model = f5_model.to("cuda")

    f5_specs = [
        ("05_IndicF5_LotusPVC_Direct_x_Lotus", "AI4Bharat IndicF5 — Direct Lotus PVC Zero-Shot",
         str(LOTUS_PVC_WAV),
         "வணக்கம் அன்பர்களே இன்று நாம் காண இருக்கும் பாடம் மிகவும் அழகான ஒன்று."),
        ("06_IndicF5_StudioFemale41_x_Lotus", "AI4Bharat IndicF5 — Tamil Studio Female 41",
         str(LOTUS_TA41_WAV),
         "அன்பான குழந்தைகளே அனைவருக்கும் இனிய வணக்கம்."),
    ]
    for vid, vlabel, ref_a, ref_t in f5_specs:
        t0 = time.time()
        parts = []
        for sent, pause_s in SENTENCES_TA:
            audio_out = f5_model(sent, ref_audio_path=ref_a, ref_text=ref_t)
            if isinstance(audio_out, tuple):
                audio_out = audio_out[0]
            if hasattr(audio_out, "dtype") and audio_out.dtype == np.int16:
                audio_out = audio_out.astype(np.float32) / 32768.0
            parts.append((audio_out, pause_s))
        wp = RAW_DIR / f"{vid}_base.wav"
        join_sentences(parts, 24000, wp)
        generated_carriers.append((vid, vlabel, "ai4bharat/IndicF5", wp))
        log(f"  Generated {vid} ({time.time()-t0:.1f}s)")
    del f5_model
    torch.cuda.empty_cache()
except Exception as ex:
    log(f"WARN IndicF5 failed: {ex}\n{traceback.format_exc()[-600:]}")

# =====================================================================
# FAMILY 3: Meta MMS-TTS Tamil (facebook/mms-tts-tam — Pure Open VITS)
# =====================================================================
try:
    log("--- Loading Family 3: Meta MMS-TTS Tamil (VITS) ---")
    from transformers import VitsModel, AutoTokenizer as VitsTok
    mms_model = VitsModel.from_pretrained("facebook/mms-tts-tam").to("cuda")
    mms_tok = VitsTok.from_pretrained("facebook/mms-tts-tam")
    mms_sr = mms_model.config.sampling_rate

    for vid, vlabel, rate in [
        ("07_MetaMMS_VITS_Tamil_Calm_x_Lotus", "Meta MMS-TTS Tamil (VITS Calm 0.90x)", 0.90),
        ("08_MetaMMS_VITS_Tamil_Brisk_x_Lotus", "Meta MMS-TTS Tamil (VITS Steady 1.02x)", 1.02),
    ]:
        t0 = time.time()
        mms_model.speaking_rate = rate
        parts = []
        for sent, pause_s in SENTENCES_TA:
            inp = mms_tok(sent, return_tensors="pt").to("cuda")
            with torch.no_grad():
                out = mms_model(**inp).waveform.cpu().numpy().squeeze()
            parts.append((out, pause_s))
        wp = RAW_DIR / f"{vid}_base.wav"
        join_sentences(parts, mms_sr, wp)
        generated_carriers.append((vid, vlabel, "facebook/mms-tts-tam", wp))
        log(f"  Generated {vid} ({time.time()-t0:.1f}s)")
    del mms_model, mms_tok
    torch.cuda.empty_cache()
except Exception as ex:
    log(f"WARN Meta MMS-TTS failed: {ex}\n{traceback.format_exc()[-600:]}")

# =====================================================================
# FAMILY 4: k2-fsa/OmniVoice (Fill to 10+ truly distinct Tamil voices)
# =====================================================================
try:
    log("--- Loading Family 4: k2-fsa/OmniVoice ---")
    sys.path.insert(0, "/content/voicestudio_pkg")
    from omnivoice.models.omnivoice import OmniVoice
    from omnivoice.utils.audio import save_audio
    from transformers import pipeline

    asr_tmp = pipeline("automatic-speech-recognition", model="openai/whisper-small", device=0, dtype=torch.float16)
    def quick_asr(p):
        w16 = RAW_DIR / "q16.wav"
        subprocess.run(f'ffmpeg -y -i "{p}" -ac 1 -ar 16000 "{w16}" -loglevel error', shell=True, check=True)
        a16, _ = sf.read(str(w16), dtype="float32")
        return asr_tmp({"array": a16, "sampling_rate": 16000}, return_timestamps=True, generate_kwargs={"language": "tamil", "task": "transcribe"})["text"].strip()

    ta41_txt = quick_asr(LOTUS_TA41_WAV)
    guru38_txt = "தஞ்சாவூர் அருகே காவிரி உள்ளிட்ட ஐந்து ஆருகள் வளப்படுத்தும் திருவையாற்றில் சைவ உலகின் கைலாயமாய் போற்றப்படும் ஐயாரப்பர் பெருங்கோயில் அமைந்துள்ளது"
    human_txt = quick_asr(LOTUS_HUMAN_WAV)
    del asr_tmp
    torch.cuda.empty_cache()

    ov = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cuda", dtype=torch.float16, allow_tokenizer_fallback=True)
    ov_sr = ov.sampling_rate

    ov_specs = [
        ("09_OmniVoice_Design_MidAgeMod_x_Lotus", "OmniVoice VoiceDesign (Female Middle-Aged Moderate)", "design", "female, middle-aged, moderate pitch", None, 3101),
        ("10_OmniVoice_Design_YoungAdultMod_x_Lotus", "OmniVoice VoiceDesign (Female Young-Adult Moderate)", "design", "female, young adult, moderate pitch", None, 3102),
        ("11_OmniVoice_StudioFemale41_x_Lotus", "OmniVoice Clone (Tamil Studio Female 41)", "clone", str(LOTUS_TA41_WAV), ta41_txt, 3103),
        ("12_OmniVoice_ExpressiveMale38_x_Lotus", "OmniVoice Clone (Expressive Male #38 -> Lotus F0)", "clone", str(GURU_TA38_WAV), guru38_txt, 3104),
    ]
    # Keep total to at least 10 distinct voices (include all ov_specs if earlier family skipped, or first 10!)
    needed_ov = ov_specs if len(generated_carriers) < 8 else ov_specs[: (10 - len(generated_carriers) + 2)]
    for vid, vlabel, mode, arg1, arg2, seed in needed_ov:
        t0 = time.time()
        parts = []
        for si, (sent, pause_s) in enumerate(SENTENCES_TA):
            est_dur = round(max(3.0, len(sent) / 11.4), 1)
            if mode == "design":
                a = ov.generate(text=sent, language="ta", instruct=arg1, duration=est_dur, num_step=36, guidance_scale=2.5, position_temperature=3.5, seed=seed + si * 37)
            else:
                a = ov.generate(text=sent, language="ta", ref_audio=arg1, ref_text=arg2, duration=est_dur, num_step=38, guidance_scale=2.6, position_temperature=3.5, seed=seed + si * 37)
            tmp_w = RAW_DIR / f"{vid}_s{si}.wav"
            save_audio(str(tmp_w), a[0], ov_sr)
            w_np, _ = sf.read(str(tmp_w), dtype="float32")
            parts.append((w_np, pause_s))
        wp = RAW_DIR / f"{vid}_base.wav"
        join_sentences(parts, ov_sr, wp)
        generated_carriers.append((vid, vlabel, f"k2-fsa/OmniVoice ({mode})", wp))
        log(f"  Generated {vid} ({time.time()-t0:.1f}s)")
    del ov
    torch.cuda.empty_cache()
except Exception as ex:
    log(f"WARN OmniVoice failed: {ex}\n{traceback.format_exc()[-600:]}")

# Select cleanly numbered 01..10 (or all up to 10 best distinct)
selected = generated_carriers[:10]
log(f"=== Running Seed-VC Lotus PVC Remix on all {len(selected)} open-source Tamil voices ===")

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

def acoustic_profile(wav_path: Path):
    y, _ = librosa.load(str(wav_path), sr=24000, mono=True)
    y_trim, _ = librosa.effects.trim(y, top_db=28)
    if len(y_trim) < 2400: y_trim = y
    f0 = librosa.yin(y_trim, fmin=85, fmax=420, sr=24000)
    voiced = f0[(f0 > 95) & (f0 < 380)]
    med_f0 = float(np.median(voiced)) if len(voiced) else 210.0
    mfcc = np.mean(librosa.feature.mfcc(y=y_trim, sr=24000, n_mfcc=20), axis=1)
    return {"f0_hz": round(med_f0, 1), "mfcc": mfcc}

def cos_sim(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))

lotus_prof = acoustic_profile(LOTUS_PVC_WAV)

remixed_items = []
for idx, (orig_id, vlabel, engine_name, base_wav) in enumerate(selected, 1):
    # Clean re-numbered filename 01_..10_
    clean_slug = re.sub(r"^\d+_", "", orig_id)
    out_id = f"{idx:02d}_{clean_slug}"
    svc_dir = RAW_DIR / f"svc_{out_id}"
    svc_dir.mkdir(parents=True, exist_ok=True)
    cmd = (
        f'cd /content/seed-vc && python3 inference.py '
        f'--source "{base_wav}" --target "{LOTUS_PVC_WAV}" --output "{svc_dir}" '
        f'--diffusion-steps 35 --length-adjust 1.0 --inference-cfg-rate 0.65 '
        f'--f0-condition False --auto-f0-adjust True --semi-tone-shift 0 --fp16 True'
    )
    sh(cmd)
    wavs = sorted(svc_dir.glob("*.wav"))
    assert wavs, f"No Seed-VC output for {out_id}"
    out_mp3 = OUT_DIR / f"{out_id}.mp3"
    subprocess.run(f'ffmpeg -y -i "{wavs[0]}" -af "{MASTER_AF}" -c:a libmp3lame -b:a 192k "{out_mp3}" -loglevel error', shell=True, check=True)
    dur = float(subprocess.check_output(f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{out_mp3}"', shell=True, text=True).strip())
    prof = acoustic_profile(wavs[0])
    sim = round(cos_sim(prof["mfcc"], lotus_prof["mfcc"]), 4)
    remixed_items.append({
        "rank_id": out_id,
        "file": out_mp3.name,
        "label": vlabel,
        "engine": engine_name,
        "duration_sec": round(dur, 1),
        "f0_hz": prof["f0_hz"],
        "lotus_pvc_similarity": sim,
        "wav_for_qa": str(wavs[0]),
    })
    log(f"REMIXED [{idx:02d}/{len(selected)}] {out_mp3.name} | {dur:.1f}s | f0={prof['f0_hz']}Hz | sim={sim}")

# Whisper-small Tamil articulation QA on all 10 final remixed voices
from transformers import pipeline
asr = pipeline("automatic-speech-recognition", model="openai/whisper-small", device=0, dtype=torch.float16)
ref_words = [w.strip(".,!?;:-") for w in FULL_TEXT_TA.split() if w.strip(".,!?;:-")]
ref_stems = [w[:3] for w in ref_words if len(w) >= 4]

for item in remixed_items:
    w16 = RAW_DIR / "qa16.wav"
    subprocess.run(f'ffmpeg -y -i "{item.pop("wav_for_qa")}" -ac 1 -ar 16000 "{w16}" -loglevel error', shell=True, check=True)
    a16, _ = sf.read(str(w16), dtype="float32")
    hyp = asr({"array": a16, "sampling_rate": 16000}, return_timestamps=True, generate_kwargs={"language": "tamil", "task": "transcribe"})["text"].strip()
    cov = sum(1 for st in ref_stems if st in hyp) / max(1, len(ref_stems))
    item["tamil_clarity_score"] = round(cov, 3)
    item["whisper_excerpt"] = hyp[:110]
    log(f"QA {item['rank_id']}: clarity={item['tamil_clarity_score']} sim={item['lotus_pvc_similarity']} dur={item['duration_sec']}s")

report = {
    "script_ta": FULL_TEXT_TA,
    "lotus_pvc_target_f0_hz": lotus_prof["f0_hz"],
    "cost": "$0 (100% Free Open-Source Models + Seed-VC Lotus Remix)",
    "samples": remixed_items,
}
(OUT_DIR / "audition_10_scorecard.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
sh("cd /content && tar -czf /content/audition10_out.tar.gz aud_out/ && ls -lh /content/aud_out/")
log("AUDITION10_DONE_SENTINEL")
'''


def provision_paid_gpu(preferred: str = "auto"):
    pool = PAID_GPU_POOL if preferred == "auto" else [x for x in PAID_GPU_POOL if x[0] == preferred]
    for acct, gpus in pool:
        cred = ACCOUNTS_DIR / f"{acct}_adc.json"
        cfg = ACCOUNTS_DIR / f"{acct}_sessions.json"
        if not cred.exists():
            continue
        lock_p = f"/tmp/gkd_aud10_gpu_{acct}.lock"
        with open(lock_p, "w") as lf:
            fcntl.flock(lf, fcntl.LOCK_EX)
            try:
                env = os.environ.copy()
                env["GOOGLE_APPLICATION_CREDENTIALS"] = str(cred)
                r = subprocess.run([COLAB_BIN, "--auth", "adc", "--config", str(cfg), "sessions"], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                lines = [ln for ln in r.stdout.splitlines() if "Hardware:" in ln]
                pre_sids = set(re.findall(r"\[([a-f0-9]{6,10})\]", r.stdout))
                has_gpu = any("Variant: GPU" in ln for ln in lines)
                if has_gpu or len(lines) >= 3:
                    continue
                for gpu in gpus:
                    print(f"[{time.strftime('%H:%M:%S')}] Trying Colab GPU {acct} (--gpu {gpu})...", flush=True)
                    try:
                        r2 = subprocess.run([COLAB_BIN, "--auth", "adc", "--config", str(cfg), "new", "--gpu", gpu], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=75)
                    except subprocess.TimeoutExpired:
                        continue
                    if r2.returncode != 0:
                        continue
                    m = re.search(r"Creating session '([a-f0-9]+)'", r2.stdout)
                    sid = m.group(1) if m else None
                    if not sid:
                        r3 = subprocess.run([COLAB_BIN, "--auth", "adc", "--config", str(cfg), "sessions"], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                        sid = next(iter(set(re.findall(r"\[([a-f0-9]{6,10})\]", r3.stdout)) - pre_sids), None)
                    if sid:
                        print(f"PROVISIONED Colab GPU: {acct} ({gpu}) SID={sid}", flush=True)
                        return acct, cred, cfg, sid
            finally:
                fcntl.flock(lf, fcntl.LOCK_UN)
    raise RuntimeError("No free GPU slot available across Paid Colab accounts!")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Audio/Lotus_10_OpenSource_Tamil_Audition")
    ap.add_argument("--gdrive-dest", default="gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio/Lotus_10_OpenSource_Tamil_Audition")
    ap.add_argument("--account", default="auto")
    args = ap.parse_args()

    out_dir = Path(args.out_dir).resolve()
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="gkd_aud10_") as tmp:
        tmp_p = Path(tmp)
        stage = tmp_p / "stage"
        (stage / "voicestudio_pkg").mkdir(parents=True)
        (stage / "presets").mkdir(parents=True)

        shutil.copytree(VOICESTUDIO_PKG, stage / "voicestudio_pkg" / "omnivoice")
        for src_rel, dst_name in [
            ("lotus_pvc_chBM3y/lotus_pvc_12s_ref.wav", "lotus_pvc_12s_ref.wav"),
            ("lotus_ta_41_ref.wav", "lotus_ta_41_ref.wav"),
            ("guru_ta_38_ref.wav", "guru_ta_38_ref.wav"),
            ("lotus0_human_13.8s_clean.wav", "lotus0_human_13.8s_clean.wav"),
        ]:
            shutil.copy2(PRESETS_DIR / src_rel, stage / "presets" / dst_name)
        if HF_TOKEN_FILE.exists():
            shutil.copy2(HF_TOKEN_FILE, stage / "hf_token.txt")

        tar_p = tmp_p / "audition10_inputs.tar.gz"
        items = ["voicestudio_pkg", "presets"] + (["hf_token.txt"] if (stage / "hf_token.txt").exists() else [])
        subprocess.run(["tar", "-czf", str(tar_p), "-C", str(stage)] + items, check=True)

        runner_p = tmp_p / "remote_aud10.py"
        runner_p.write_text(REMOTE_AUDITION_RUNNER, encoding="utf-8")

        acct, cred, cfg, sid = provision_paid_gpu(args.account)
        env = os.environ.copy()
        env["GOOGLE_APPLICATION_CREDENTIALS"] = str(cred)
        base_cmd = [COLAB_BIN, "--auth", "adc", "--config", str(cfg)]
        try:
            time.sleep(4)
            for up_i in range(1, 5):
                ur = subprocess.run(base_cmd + ["upload", "-s", sid, str(tar_p), "/content/audition10_inputs.tar.gz"], env=env)
                if ur.returncode == 0:
                    break
                if up_i == 4:
                    raise RuntimeError("upload failed")
                time.sleep(6)
            time.sleep(5)
            p = subprocess.Popen(base_cmd + ["exec", "-s", sid, "--timeout", "0", "-f", str(runner_p)], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=1)
            lines = []
            for ln in p.stdout:
                sys.stdout.write(ln)
                sys.stdout.flush()
                lines.append(ln)
                if "RuntimeError: Connection was lost." in ln:
                    try:
                        p.wait(timeout=8)
                    except subprocess.TimeoutExpired:
                        p.kill()
                    break
            rc = p.wait()
            full_out = "".join(lines)
            if "AUDITION10_DONE_SENTINEL" not in full_out:
                raise RuntimeError(f"Audition runner failed (rc={rc})")

            out_tar = out_dir / "audition10_out.tar.gz"
            subprocess.run(base_cmd + ["download", "-s", sid, "/content/audition10_out.tar.gz", str(out_tar)], env=env, check=True)
            subprocess.run(["tar", "-xzf", str(out_tar), "-C", str(out_dir)], check=True)

            links = {}
            dest = args.gdrive_dest.rstrip("/") + "/"
            for f in sorted((out_dir / "aud_out").iterdir()):
                dst = out_dir / f.name
                shutil.move(str(f), str(dst))
                subprocess.run(["rclone", "copy", str(dst), dest], check=True)
                lnk = subprocess.check_output(["rclone", "link", dest + dst.name], text=True).strip()
                links[dst.name] = lnk
                print(f"GDRIVE_AUDITION {dst.name} => {lnk}", flush=True)
            folder_lnk = subprocess.check_output(["rclone", "link", args.gdrive_dest], text=True).strip()
            links["_folder"] = folder_lnk
            print(f"GDRIVE_AUDITION_FOLDER => {folder_lnk}", flush=True)
            (out_dir / "gdrive_audition_links.json").write_text(json.dumps(links, indent=2), encoding="utf-8")
            shutil.rmtree(out_dir / "aud_out", ignore_errors=True)
            out_tar.unlink(missing_ok=True)
        finally:
            print(f"Stopping Colab GPU session {sid} ({acct})...", flush=True)
            subprocess.run(base_cmd + ["stop", "-s", sid], env=env, check=False)


if __name__ == "__main__":
    main()
