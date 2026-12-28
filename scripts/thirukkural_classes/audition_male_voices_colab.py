#!/usr/bin/env python3
"""8-Sample Male Tamil Voice Audition Pack (OmniVoice + Meta MMS + AI4Bharat Indic-Parler-TTS) on Colab GPU.

Tests BOTH user male voices (`guru_ta_38_ref.wav` & `shishyan_ta_12s_ref.wav`) on the exact same
~30-second Page 1 of Thirukkural Chapter 1 (கடவுள் வாழ்த்து) — $0 ElevenLabs API cost:
  01. OmniVoice Direct Clone -> GuruMale38 (zero Seed-VC, pure native OmniVoice baritone)
  02. OmniVoice Direct Clone -> ShishyanTM (zero Seed-VC, pure native OmniVoice)
  03. OmniVoice Male VoiceDesign (low pitch) -> Seed-VC -> GuruMale38
  04. OmniVoice Male VoiceDesign (moderate)  -> Seed-VC -> ShishyanTM
  05. Meta MMS-TTS Tamil (VITS Calm 0.92x)   -> Seed-VC -> GuruMale38
  06. Meta MMS-TTS Tamil (VITS Calm 0.92x)   -> Seed-VC -> ShishyanTM
  07. AI4Bharat Indic-Parler (Male Warm)     -> Seed-VC -> GuruMale38
  08. AI4Bharat Indic-Parler (Male Warm)     -> Seed-VC -> ShishyanTM
"""
from __future__ import annotations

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
    ("gurukuladesam", ["t4", "l4", "a100"]),
    ("nagaraj957", ["t4", "l4", "a100"]),
    ("sashanaga", ["t4", "l4", "a100"]),
    ("shishyan", ["t4", "l4", "a100"]),
]

REMOTE_MALE_RUNNER = r'''#!/usr/bin/env python3
import json, os, re, subprocess, sys, time, traceback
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

sh("tar -xzf /content/male_aud_inputs.tar.gz -C /content")
hf_tok_p = Path("/content/hf_token.txt")
if hf_tok_p.exists():
    tok = hf_tok_p.read_text(encoding="utf-8").strip()
    if tok:
        os.environ["HF_TOKEN"] = tok
        os.environ["HUGGING_FACE_HUB_TOKEN"] = tok

# Phase A: OmniVoice + Meta MMS-TTS + Whisper-small QA (transformers>=4.53)
sh("pip install -q soundfile librosa descript-audio-codec munch einops pyyaml hydra-core omegaconf accelerate huggingface_hub torchaudio 'transformers>=4.53.0'")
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
from transformers import VitsModel, AutoTokenizer as VitsTok, pipeline

RAW_DIR = Path("/content/male_raw")
OUT_DIR = Path("/content/male_out")
RAW_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)

GURU38_WAV = Path("/content/presets/guru_ta_38_ref.wav")
SHISHYAN_WAV = Path("/content/presets/shishyan_ta_12s_ref.wav")

SENTENCES_TA = [
    ("வணக்கம் அன்பர்களே. குருகுல தேசம் திருக்குறள் இணைய வகுப்பிற்கு உங்களை அன்போடு வரவேற்கிறோம்.", 0.55),
    ("இன்று நாம் காணும் முதல் அதிகாரம், கடவுள் வாழ்த்து.", 0.65),
    ("அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு.", 0.85),
    ("வள்ளுவர் இங்கு குருட்டுப் பக்தியையோ வெறும் சடங்குகளையோ போதிக்கவில்லை.", 0.55),
    ("இல்லறத்தில் மனசாட்சியோடு நேர்மையாக வாழ்வதே ஆதி பகவனுக்குச் செலுத்தும் உண்மையான வழிபாடு.", 0.70),
]
FULL_TEXT_TA = " ".join(s for s, _ in SENTENCES_TA)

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

# Transcribe shishyan_ta_12s_ref.wav accurately for clean OmniVoice direct cloning
asr_init = pipeline("automatic-speech-recognition", model="openai/whisper-small", device=0, dtype=torch.float16)
w16 = RAW_DIR / "sh16.wav"
subprocess.run(f'ffmpeg -y -i "{SHISHYAN_WAV}" -ac 1 -ar 16000 "{w16}" -loglevel error', shell=True, check=True)
a16, _ = sf.read(str(w16), dtype="float32")
SHISHYAN_REF_TXT = asr_init({"array": a16, "sampling_rate": 16000}, return_timestamps=True, generate_kwargs={"language": "tamil", "task": "transcribe"})["text"].strip()
GURU38_REF_TXT = "தஞ்சாவூர் அருகே காவிரி உள்ளிட்ட ஐந்து ஆருகள் வளப்படுத்தும் திருவையாற்றில் சைவ உலகின் கைலாயமாய் போற்றப்படும் ஐயாரப்பர் பெருங்கோயில் அமைந்துள்ளது"
log(f"ShishyanTM ref transcript: {SHISHYAN_REF_TXT[:90]}")
del asr_init
torch.cuda.empty_cache()

# 1. OmniVoice Direct Clones + Male Voice Designs
sys.path.insert(0, "/content/voicestudio_pkg")
from omnivoice.models.omnivoice import OmniVoice
from omnivoice.utils.audio import save_audio

ov = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cuda", dtype=torch.float16, allow_tokenizer_fallback=True)
ov_sr = ov.sampling_rate

def run_ov(vid, mode, arg1, arg2, seed):
    t0 = time.time()
    parts = []
    for si, (sent, pause_s) in enumerate(SENTENCES_TA):
        est_dur = round(max(3.0, len(sent) / 12.0), 1)
        if mode == "clone":
            a = ov.generate(text=sent, language="ta", ref_audio=arg1, ref_text=arg2, duration=est_dur, num_step=40, guidance_scale=2.7, position_temperature=3.5, seed=seed + si * 41)
        else:
            a = ov.generate(text=sent, language="ta", instruct=arg1, duration=est_dur, num_step=38, guidance_scale=2.6, position_temperature=3.5, seed=seed + si * 41)
        tw = RAW_DIR / f"{vid}_s{si}.wav"
        save_audio(str(tw), a[0], ov_sr)
        w_np, _ = sf.read(str(tw), dtype="float32")
        parts.append((w_np, pause_s))
    wp = RAW_DIR / f"{vid}_raw.wav"
    join_sentences(parts, ov_sr, wp)
    log(f"Generated OmniVoice {vid} ({time.time()-t0:.1f}s)")
    return wp

ov_direct_guru = run_ov("01_OmniVoice_Direct_GuruMale38", "clone", str(GURU38_WAV), GURU38_REF_TXT, 4201)
ov_direct_shishyan = run_ov("02_OmniVoice_Direct_ShishyanTM", "clone", str(SHISHYAN_WAV), SHISHYAN_REF_TXT, 4202)
ov_design_low = run_ov("ov_design_male_low", "design", "male, middle-aged, low pitch", None, 4203)
ov_design_mod = run_ov("ov_design_male_mod", "design", "male, middle-aged, moderate pitch", None, 4204)

del ov
torch.cuda.empty_cache()

# 2. Meta MMS-TTS Tamil (VITS native male calm 0.92x)
mms_model = VitsModel.from_pretrained("facebook/mms-tts-tam").to("cuda")
mms_tok = VitsTok.from_pretrained("facebook/mms-tts-tam")
mms_model.speaking_rate = 0.92
mms_parts = []
for sent, pause_s in SENTENCES_TA:
    inp = mms_tok(sent, return_tensors="pt").to("cuda")
    with torch.no_grad():
        out = mms_model(**inp).waveform.cpu().numpy().squeeze()
    mms_parts.append((out, pause_s))
mms_base = RAW_DIR / "mms_tamil_base.wav"
join_sentences(mms_parts, mms_model.config.sampling_rate, mms_base)
log("Generated Meta MMS-TTS Tamil male base.")
del mms_model, mms_tok
torch.cuda.empty_cache()

# 3. AI4Bharat Indic-Parler-TTS (Male warm baritone) in isolated subprocess after downgrading transformers cleanly
parler_script = RAW_DIR / "run_parler_male.py"
parler_script.write_text(r"""
import os, soundfile as sf, numpy as np, torch
from pathlib import Path
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer

p_model = ParlerTTSForConditionalGeneration.from_pretrained("ai4bharat/indic-parler-tts").to("cuda")
p_tok = AutoTokenizer.from_pretrained("ai4bharat/indic-parler-tts", use_fast=False)
p_desc_tok = AutoTokenizer.from_pretrained(p_model.config.text_encoder._name_or_path, use_fast=False)
p_sr = p_model.config.sampling_rate

SENTENCES_TA = [
    ("வணக்கம் அன்பர்களே. குருகுல தேசம் திருக்குறள் இணைய வகுப்பிற்கு உங்களை அன்போடு வரவேற்கிறோம்.", 0.55),
    ("இன்று நாம் காணும் முதல் அதிகாரம், கடவுள் வாழ்த்து.", 0.65),
    ("அகர முதல எழுத்தெல்லாம் ஆதி பகவன் முதற்றே உலகு.", 0.85),
    ("வள்ளுவர் இங்கு குருட்டுப் பக்தியையோ வெறும் சடங்குகளையோ போதிக்கவில்லை.", 0.55),
    ("இல்லறத்தில் மனசாட்சியோடு நேர்மையாக வாழ்வதே ஆதி பகவனுக்குச் செலுத்தும் உண்மையான வழிபாடு.", 0.70),
]

desc = "A calm, warm South Indian male narrator speaks clearly and expressively at a moderate pace in a quiet recording studio with very high audio quality."
d_in = p_desc_tok(desc, return_tensors="pt").to("cuda")
chunks = []
for sent, pause_s in SENTENCES_TA:
    pr_in = p_tok(sent, return_tensors="pt").to("cuda")
    with torch.no_grad():
        gen = p_model.generate(input_ids=d_in.input_ids, attention_mask=d_in.attention_mask, prompt_input_ids=pr_in.input_ids, prompt_attention_mask=pr_in.attention_mask)
    w = gen.cpu().numpy().squeeze().astype(np.float32)
    mx = float(np.max(np.abs(w))) if len(w) else 0.0
    if mx > 0.005: w = w * (0.85 / mx)
    chunks.append(w)
    chunks.append(np.zeros(int(p_sr * pause_s), dtype=np.float32))
sf.write("/content/male_raw/indic_parler_male_base.wav", np.concatenate(chunks), p_sr)
print("INDIC_PARLER_MALE_OK", flush=True)
""", encoding="utf-8")

sh("pip install -q 'transformers==4.46.1' && pip install -q --no-deps git+https://github.com/huggingface/parler-tts.git && pip install -q descript-audiotools sentencepiece && pip install -q --upgrade 'protobuf>=5.29.0'")
sh(f"python3 {parler_script}")
indic_base = RAW_DIR / "indic_parler_male_base.wav"

# Male Baritone Studio Mastering (canonical GuruKulaDesam baritone EQ + 3-tap studio reverb -16 LUFS)
MALE_MASTER_AF = (
    "aresample=48000,highpass=f=58,"
    "compand=attacks=0.02:decays=0.14:points=-80/-80|-48/-60|-36/-36|0/0,"
    "equalizer=f=112:t=q:w=1.05:g=3.6,equalizer=f=215:t=q:w=1.15:g=1.5,"
    "equalizer=f=420:t=q:w=1.15:g=-1.6,equalizer=f=2800:t=q:w=1.3:g=1.3,"
    "equalizer=f=6200:t=q:w=1.5:g=-0.9,equalizer=f=10000:t=q:w=1.0:g=1.4,"
    "acompressor=threshold=-19.5dB:ratio=2.3:attack=15:release=210,"
    "aecho=0.87:0.85:28|56|88:0.15|0.09|0.04,"
    "alimiter=limit=0.92,loudnorm=I=-16:TP=-1.5:LRA=9"
)

def acoustic_profile(wav_path: Path):
    y, _ = librosa.load(str(wav_path), sr=24000, mono=True)
    y_trim, _ = librosa.effects.trim(y, top_db=28)
    if len(y_trim) < 2400: y_trim = y
    f0 = librosa.yin(y_trim, fmin=65, fmax=280, sr=24000)
    voiced = f0[(f0 > 70) & (f0 < 250)]
    med_f0 = float(np.median(voiced)) if len(voiced) else 130.0
    mfcc = np.mean(librosa.feature.mfcc(y=y_trim, sr=24000, n_mfcc=20), axis=1)
    return {"f0_hz": round(med_f0, 1), "mfcc": mfcc}

def cos_sim(a, b):
    return float(np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b) + 1e-12))

guru_prof = acoustic_profile(GURU38_WAV)
shishyan_prof = acoustic_profile(SHISHYAN_WAV)

# Assemble all 8 male samples (2 Direct OmniVoice + 6 Seed-VC Male-to-Male Remixes)
plan = [
    ("01_OmniVoice_Direct_GuruMale38", "OmniVoice Direct Clone — GuruKulaDesam Male #38 (No Seed-VC)", "k2-fsa/OmniVoice (direct)", ov_direct_guru, None, guru_prof),
    ("02_OmniVoice_Direct_ShishyanTM", "OmniVoice Direct Clone — ShishyanTM Personal Voice (No Seed-VC)", "k2-fsa/OmniVoice (direct)", ov_direct_shishyan, None, shishyan_prof),
    ("03_OmniVoice_MaleDesign_x_GuruMale38", "OmniVoice Male Design (Low) × GuruMale38 Remix", "k2-fsa/OmniVoice + Seed-VC", ov_design_low, GURU38_WAV, guru_prof),
    ("04_OmniVoice_MaleDesign_x_ShishyanTM", "OmniVoice Male Design (Mod) × ShishyanTM Remix", "k2-fsa/OmniVoice + Seed-VC", ov_design_mod, SHISHYAN_WAV, shishyan_prof),
    ("05_MetaMMS_Tamil_x_GuruMale38", "Meta MMS-TTS Tamil (VITS) × GuruMale38 Remix", "facebook/mms-tts-tam + Seed-VC", mms_base, GURU38_WAV, guru_prof),
    ("06_MetaMMS_Tamil_x_ShishyanTM", "Meta MMS-TTS Tamil (VITS) × ShishyanTM Remix", "facebook/mms-tts-tam + Seed-VC", mms_base, SHISHYAN_WAV, shishyan_prof),
    ("07_IndicParler_Male_x_GuruMale38", "AI4Bharat Indic-Parler Male × GuruMale38 Remix", "ai4bharat/indic-parler-tts + Seed-VC", indic_base, GURU38_WAV, guru_prof),
    ("08_IndicParler_Male_x_ShishyanTM", "AI4Bharat Indic-Parler Male × ShishyanTM Remix", "ai4bharat/indic-parler-tts + Seed-VC", indic_base, SHISHYAN_WAV, shishyan_prof),
]

items = []
for vid, vlabel, eng, src_wav, target_ref, ref_prof in plan:
    if target_ref is not None:
        svc_dir = RAW_DIR / f"svc_{vid}"
        svc_dir.mkdir(parents=True, exist_ok=True)
        cmd = (
            f'cd /content/seed-vc && python3 inference.py '
            f'--source "{src_wav}" --target "{target_ref}" --output "{svc_dir}" '
            f'--diffusion-steps 35 --length-adjust 1.0 --inference-cfg-rate 0.65 '
            f'--f0-condition False --auto-f0-adjust True --semi-tone-shift 0 --fp16 True'
        )
        sh(cmd)
        wavs = sorted(svc_dir.glob("*.wav"))
        assert wavs, f"Seed-VC failed for {vid}"
        final_wav = wavs[0]
    else:
        final_wav = src_wav

    out_mp3 = OUT_DIR / f"{vid}.mp3"
    subprocess.run(f'ffmpeg -y -i "{final_wav}" -af "{MALE_MASTER_AF}" -c:a libmp3lame -b:a 192k "{out_mp3}" -loglevel error', shell=True, check=True)
    dur = float(subprocess.check_output(f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{out_mp3}"', shell=True, text=True).strip())
    prof = acoustic_profile(final_wav)
    sim = round(cos_sim(prof["mfcc"], ref_prof["mfcc"]), 4)
    items.append({
        "rank_id": vid, "file": out_mp3.name, "label": vlabel, "engine": eng,
        "duration_sec": round(dur, 1), "f0_hz": prof["f0_hz"], "target_similarity": sim,
        "wav_for_qa": str(final_wav),
    })
    log(f"MASTERED {out_mp3.name} | {dur:.1f}s | f0={prof['f0_hz']}Hz | sim={sim}")

# Whisper-small Tamil articulation QA on all 8 male samples
asr_qa = pipeline("automatic-speech-recognition", model="openai/whisper-small", device=0, torch_dtype=torch.float16)
ref_words = [w.strip(".,!?;:-") for w in FULL_TEXT_TA.split() if w.strip(".,!?;:-")]
ref_stems = [w[:3] for w in ref_words if len(w) >= 4]
for item in items:
    qa16 = RAW_DIR / "mqa16.wav"
    subprocess.run(f'ffmpeg -y -i "{item.pop("wav_for_qa")}" -ac 1 -ar 16000 "{qa16}" -loglevel error', shell=True, check=True)
    a16, _ = sf.read(str(qa16), dtype="float32")
    hyp = asr_qa({"array": a16, "sampling_rate": 16000}, return_timestamps=True, generate_kwargs={"language": "tamil", "task": "transcribe"})["text"].strip()
    cov = sum(1 for st in ref_stems if st in hyp) / max(1, len(ref_stems))
    item["tamil_clarity_score"] = round(cov, 3)
    item["whisper_excerpt"] = hyp[:110]
    log(f"QA {item['rank_id']}: clarity={item['tamil_clarity_score']} sim={item['target_similarity']} dur={item['duration_sec']}s")

report = {
    "script_ta": FULL_TEXT_TA,
    "guru_ta_38_target_f0_hz": guru_prof["f0_hz"],
    "shishyan_ta_target_f0_hz": shishyan_prof["f0_hz"],
    "cost": "$0 (100% Free Open-Source Models)",
    "samples": items,
}
(OUT_DIR / "male_audition_scorecard.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
sh("cd /content && tar -czf /content/male_aud_out.tar.gz male_out/ && ls -lh /content/male_out/")
log("MALE_AUDITION_DONE_SENTINEL")
'''


def provision_paid_gpu():
    for acct, gpus in PAID_GPU_POOL:
        cred = ACCOUNTS_DIR / f"{acct}_adc.json"
        cfg = ACCOUNTS_DIR / f"{acct}_sessions.json"
        if not cred.exists():
            continue
        with open(f"/tmp/gkd_male_aud_{acct}.lock", "w") as lf:
            fcntl.flock(lf, fcntl.LOCK_EX)
            try:
                env = os.environ.copy()
                env["GOOGLE_APPLICATION_CREDENTIALS"] = str(cred)
                r = subprocess.run([COLAB_BIN, "--auth", "adc", "--config", str(cfg), "sessions"], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
                lines = [ln for ln in r.stdout.splitlines() if "Hardware:" in ln]
                pre_sids = set(re.findall(r"\[([a-f0-9]{6,10})\]", r.stdout))
                if any("Variant: GPU" in ln for ln in lines) or len(lines) >= 3:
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
    raise RuntimeError("No free GPU slot available!")


def main():
    out_dir = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Audio/Male_OpenSource_Tamil_Audition")
    gdrive_dest = "gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio/Male_OpenSource_Tamil_Audition"
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="gkd_male_aud_") as tmp:
        tmp_p = Path(tmp)
        stage = tmp_p / "stage"
        (stage / "voicestudio_pkg").mkdir(parents=True)
        (stage / "presets").mkdir(parents=True)
        shutil.copytree(VOICESTUDIO_PKG, stage / "voicestudio_pkg" / "omnivoice")
        shutil.copy2(PRESETS_DIR / "guru_ta_38_ref.wav", stage / "presets/guru_ta_38_ref.wav")
        shutil.copy2(PRESETS_DIR / "shishyan_ta_12s_ref.wav", stage / "presets/shishyan_ta_12s_ref.wav")
        if HF_TOKEN_FILE.exists():
            shutil.copy2(HF_TOKEN_FILE, stage / "hf_token.txt")
        tar_p = tmp_p / "male_aud_inputs.tar.gz"
        items = ["voicestudio_pkg", "presets"] + (["hf_token.txt"] if (stage / "hf_token.txt").exists() else [])
        subprocess.run(["tar", "-czf", str(tar_p), "-C", str(stage)] + items, check=True)
        runner_p = tmp_p / "remote_male.py"
        runner_p.write_text(REMOTE_MALE_RUNNER, encoding="utf-8")

        acct, cred, cfg, sid = provision_paid_gpu()
        env = os.environ.copy()
        env["GOOGLE_APPLICATION_CREDENTIALS"] = str(cred)
        base_cmd = [COLAB_BIN, "--auth", "adc", "--config", str(cfg)]
        try:
            time.sleep(4)
            subprocess.run(base_cmd + ["upload", "-s", sid, str(tar_p), "/content/male_aud_inputs.tar.gz"], env=env, check=True)
            time.sleep(6)
            full_out = ""
            for ex_try in range(1, 4):
                p = subprocess.Popen(base_cmd + ["exec", "-s", sid, "--timeout", "0", "-f", str(runner_p)], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=1)
                lines = []
                for ln in p.stdout:
                    sys.stdout.write(ln)
                    sys.stdout.flush()
                    lines.append(ln)
                    if "RuntimeError: Connection was lost." in ln:
                        try: p.wait(timeout=8)
                        except subprocess.TimeoutExpired: p.kill()
                        break
                p.wait()
                full_out = "".join(lines)
                if "MALE_AUDITION_DONE_SENTINEL" in full_out:
                    break
                if "RuntimeError: Connection was lost." in full_out and ex_try < 3:
                    print(f"Transient Colab ZMQ drop (try {ex_try}/3); retrying in 8s...", flush=True)
                    time.sleep(8)
                    continue
                break
            if "MALE_AUDITION_DONE_SENTINEL" not in full_out:
                raise RuntimeError("Male audition failed")

            out_tar = out_dir / "male_aud_out.tar.gz"
            subprocess.run(base_cmd + ["download", "-s", sid, "/content/male_aud_out.tar.gz", str(out_tar)], env=env, check=True)
            subprocess.run(["tar", "-xzf", str(out_tar), "-C", str(out_dir)], check=True)

            links = {}
            dest = gdrive_dest.rstrip("/") + "/"
            for f in sorted((out_dir / "male_out").iterdir()):
                dst = out_dir / f.name
                shutil.move(str(f), str(dst))
                subprocess.run(["rclone", "copy", str(dst), dest], check=True)
                lnk = subprocess.check_output(["rclone", "link", dest + dst.name], text=True).strip()
                links[dst.name] = lnk
                print(f"GDRIVE_MALE {dst.name} => {lnk}", flush=True)
            folder_lnk = subprocess.check_output(["rclone", "link", gdrive_dest], text=True).strip()
            links["_folder"] = folder_lnk
            print(f"GDRIVE_MALE_FOLDER => {folder_lnk}", flush=True)
            (out_dir / "gdrive_male_links.json").write_text(json.dumps(links, indent=2), encoding="utf-8")
            shutil.rmtree(out_dir / "male_out", ignore_errors=True)
            out_tar.unlink(missing_ok=True)
        finally:
            print(f"Stopping Colab GPU session {sid} ({acct})...", flush=True)
            subprocess.run(base_cmd + ["stop", "-s", sid], env=env, check=False)


if __name__ == "__main__":
    main()
