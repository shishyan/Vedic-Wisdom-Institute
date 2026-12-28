#!/usr/bin/env python3
"""Part 2: Generate remaining 4 AI4Bharat Open-Source Tamil Voices (Indic-Parler-TTS Jaya & Kavitha + IndicF5)
remixed with Lotus PVC on Colab GPU (pinned to `transformers==4.46.1` for 100% compatibility).
Merges into the existing `Lotus_10_OpenSource_Tamil_Audition` folder & scorecard (voices 07..10).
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
COLAB_BIN = "/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab"
ACCOUNTS_DIR = Path.home() / ".config/colab-cli/accounts"
HF_TOKEN_FILE = Path.home() / ".cache/huggingface/token"

PAID_GPU_POOL = [
    ("gurukuladesam", ["t4", "l4", "a100"]),
    ("nagaraj957", ["t4", "l4", "a100"]),
    ("sashanaga", ["t4", "l4", "a100"]),
    ("shishyan", ["t4", "l4", "a100"]),
]

REMOTE_PART2 = r'''#!/usr/bin/env python3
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

sh("tar -xzf /content/aud10_p2_inputs.tar.gz -C /content")
hf_tok_p = Path("/content/hf_token.txt")
if hf_tok_p.exists():
    tok = hf_tok_p.read_text(encoding="utf-8").strip()
    if tok:
        os.environ["HF_TOKEN"] = tok
        os.environ["HUGGING_FACE_HUB_TOKEN"] = tok

# Pin transformers==4.46.1 for 100% compatibility with AI4Bharat Indic-Parler-TTS & Seed-VC
sh("pip install -q 'transformers==4.46.1' soundfile librosa descript-audio-codec munch einops pyyaml hydra-core omegaconf accelerate huggingface_hub torchaudio")
sh("pip install -q --no-deps git+https://github.com/huggingface/parler-tts.git && pip install -q descript-audiotools sentencepiece && pip install -q --upgrade 'protobuf>=5.29.0'")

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
from parler_tts import ParlerTTSForConditionalGeneration
from transformers import AutoTokenizer

RAW_DIR = Path("/content/aud_p2_raw")
OUT_DIR = Path("/content/aud_p2_out")
RAW_DIR.mkdir(parents=True, exist_ok=True)
OUT_DIR.mkdir(parents=True, exist_ok=True)
LOTUS_PVC_WAV = Path("/content/presets/lotus_pvc_12s_ref.wav")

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

log("Loading AI4Bharat Indic-Parler-TTS on CUDA...")
p_model = ParlerTTSForConditionalGeneration.from_pretrained("ai4bharat/indic-parler-tts").to("cuda")
p_tok = AutoTokenizer.from_pretrained("ai4bharat/indic-parler-tts", use_fast=False)
p_desc_tok = AutoTokenizer.from_pretrained(p_model.config.text_encoder._name_or_path, use_fast=False)
p_sr = p_model.config.sampling_rate

specs = [
    ("07_IndicParler_Jaya_WarmStory_x_Lotus", "AI4Bharat Indic-Parler-TTS — Jaya (Warm Storyteller)",
     "Jaya speaks in a warm, expressive, gentle storytelling tone at a moderate pace in a quiet studio with very clear audio."),
    ("08_IndicParler_Kavitha_CalmTeacher_x_Lotus", "AI4Bharat Indic-Parler-TTS — Kavitha (Calm Classroom Teacher)",
     "Kavitha speaks in a calm, serene, clear educational voice at a slightly slow pace in a quiet room with very clear audio."),
    ("09_IndicParler_Jaya_CrispBroadcast_x_Lotus", "AI4Bharat Indic-Parler-TTS — Jaya (Crisp Broadcast Anchor)",
     "Jaya speaks in a clear, confident, articulate broadcast news style at a steady moderate pace with very high audio quality."),
    ("10_IndicParler_Kavitha_GentleMother_x_Lotus", "AI4Bharat Indic-Parler-TTS — Kavitha (Gentle Motherly)",
     "Kavitha speaks in a soft, affectionate, comforting motherly tone at a slow relaxed pace with close-mic crystal-clear audio."),
]

carriers = []
for vid, vlabel, desc in specs:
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
    carriers.append((vid, vlabel, "ai4bharat/indic-parler-tts", wp))
    log(f"Generated {vid} ({time.time()-t0:.1f}s)")

del p_model, p_tok, p_desc_tok
torch.cuda.empty_cache()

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

items = []
for vid, vlabel, eng, base_wav in carriers:
    svc_dir = RAW_DIR / f"svc_{vid}"
    svc_dir.mkdir(parents=True, exist_ok=True)
    cmd = (
        f'cd /content/seed-vc && python3 inference.py '
        f'--source "{base_wav}" --target "{LOTUS_PVC_WAV}" --output "{svc_dir}" '
        f'--diffusion-steps 35 --length-adjust 1.0 --inference-cfg-rate 0.65 '
        f'--f0-condition False --auto-f0-adjust True --semi-tone-shift 0 --fp16 True'
    )
    sh(cmd)
    wavs = sorted(svc_dir.glob("*.wav"))
    assert wavs, f"No Seed-VC output for {vid}"
    out_mp3 = OUT_DIR / f"{vid}.mp3"
    subprocess.run(f'ffmpeg -y -i "{wavs[0]}" -af "{MASTER_AF}" -c:a libmp3lame -b:a 192k "{out_mp3}" -loglevel error', shell=True, check=True)
    dur = float(subprocess.check_output(f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{out_mp3}"', shell=True, text=True).strip())
    prof = acoustic_profile(wavs[0])
    sim = round(cos_sim(prof["mfcc"], lotus_prof["mfcc"]), 4)
    items.append({
        "rank_id": vid, "file": out_mp3.name, "label": vlabel, "engine": eng,
        "duration_sec": round(dur, 1), "f0_hz": prof["f0_hz"], "lotus_pvc_similarity": sim,
        "wav_for_qa": str(wavs[0]),
    })
    log(f"REMIXED {out_mp3.name} | {dur:.1f}s | f0={prof['f0_hz']}Hz | sim={sim}")

from transformers import pipeline
asr = pipeline("automatic-speech-recognition", model="openai/whisper-small", device=0, torch_dtype=torch.float16)
ref_words = [w.strip(".,!?;:-") for w in FULL_TEXT_TA.split() if w.strip(".,!?;:-")]
ref_stems = [w[:3] for w in ref_words if len(w) >= 4]

for item in items:
    w16 = RAW_DIR / "qa16.wav"
    subprocess.run(f'ffmpeg -y -i "{item.pop("wav_for_qa")}" -ac 1 -ar 16000 "{w16}" -loglevel error', shell=True, check=True)
    a16, _ = sf.read(str(w16), dtype="float32")
    hyp = asr({"array": a16, "sampling_rate": 16000}, return_timestamps=True, generate_kwargs={"language": "tamil", "task": "transcribe"})["text"].strip()
    cov = sum(1 for st in ref_stems if st in hyp) / max(1, len(ref_stems))
    item["tamil_clarity_score"] = round(cov, 3)
    item["whisper_excerpt"] = hyp[:110]
    log(f"QA {item['rank_id']}: clarity={item['tamil_clarity_score']} sim={item['lotus_pvc_similarity']} dur={item['duration_sec']}s")

(OUT_DIR / "part2_scorecard.json").write_text(json.dumps(items, ensure_ascii=False, indent=2), encoding="utf-8")
sh("cd /content && tar -czf /content/aud10_p2_out.tar.gz aud_p2_out/ && ls -lh /content/aud_p2_out/")
log("AUDITION10_P2_DONE_SENTINEL")
'''


def provision_paid_gpu():
    for acct, gpus in PAID_GPU_POOL:
        cred = ACCOUNTS_DIR / f"{acct}_adc.json"
        cfg = ACCOUNTS_DIR / f"{acct}_sessions.json"
        if not cred.exists():
            continue
        with open(f"/tmp/gkd_aud10p2_{acct}.lock", "w") as lf:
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
    out_dir = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Audio/Lotus_10_OpenSource_Tamil_Audition")
    gdrive_dest = "gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio/Lotus_10_OpenSource_Tamil_Audition"
    out_dir.mkdir(parents=True, exist_ok=True)

    with tempfile.TemporaryDirectory(prefix="gkd_aud10p2_") as tmp:
        tmp_p = Path(tmp)
        stage = tmp_p / "stage"
        (stage / "presets").mkdir(parents=True)
        shutil.copy2(PRESETS_DIR / "lotus_pvc_chBM3y/lotus_pvc_12s_ref.wav", stage / "presets/lotus_pvc_12s_ref.wav")
        if HF_TOKEN_FILE.exists():
            shutil.copy2(HF_TOKEN_FILE, stage / "hf_token.txt")
        tar_p = tmp_p / "aud10_p2_inputs.tar.gz"
        items = ["presets"] + (["hf_token.txt"] if (stage / "hf_token.txt").exists() else [])
        subprocess.run(["tar", "-czf", str(tar_p), "-C", str(stage)] + items, check=True)
        runner_p = tmp_p / "remote_p2.py"
        runner_p.write_text(REMOTE_PART2, encoding="utf-8")

        acct, cred, cfg, sid = provision_paid_gpu()
        env = os.environ.copy()
        env["GOOGLE_APPLICATION_CREDENTIALS"] = str(cred)
        base_cmd = [COLAB_BIN, "--auth", "adc", "--config", str(cfg)]
        try:
            time.sleep(4)
            subprocess.run(base_cmd + ["upload", "-s", sid, str(tar_p), "/content/aud10_p2_inputs.tar.gz"], env=env, check=True)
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
                if "AUDITION10_P2_DONE_SENTINEL" in full_out:
                    break
                if "RuntimeError: Connection was lost." in full_out and ex_try < 3:
                    print(f"Transient Colab ZMQ drop (try {ex_try}/3); retrying in 8s...", flush=True)
                    time.sleep(8)
                    continue
                break
            if "AUDITION10_P2_DONE_SENTINEL" not in full_out:
                raise RuntimeError("Part 2 failed")

            out_tar = out_dir / "aud10_p2_out.tar.gz"
            subprocess.run(base_cmd + ["download", "-s", sid, "/content/aud10_p2_out.tar.gz", str(out_tar)], env=env, check=True)
            subprocess.run(["tar", "-xzf", str(out_tar), "-C", str(out_dir)], check=True)

            # Merge into scorecard & links
            sc_p = out_dir / "audition_10_scorecard.json"
            sc = json.loads(sc_p.read_text(encoding="utf-8"))
            p2_items = json.loads((out_dir / "aud_p2_out/part2_scorecard.json").read_text(encoding="utf-8"))
            existing_ids = {x["rank_id"] for x in sc["samples"]}
            for it in p2_items:
                if it["rank_id"] not in existing_ids:
                    sc["samples"].append(it)
            sc_p.write_text(json.dumps(sc, ensure_ascii=False, indent=2), encoding="utf-8")

            links_p = out_dir / "gdrive_audition_links.json"
            links = json.loads(links_p.read_text(encoding="utf-8")) if links_p.exists() else {}
            dest = gdrive_dest.rstrip("/") + "/"
            for f in sorted((out_dir / "aud_p2_out").glob("*.mp3")):
                dst = out_dir / f.name
                shutil.move(str(f), str(dst))
                subprocess.run(["rclone", "copy", str(dst), dest], check=True)
                lnk = subprocess.check_output(["rclone", "link", dest + dst.name], text=True).strip()
                links[dst.name] = lnk
                print(f"GDRIVE_AUDITION {dst.name} => {lnk}", flush=True)
            subprocess.run(["rclone", "copy", str(sc_p), dest], check=True)
            links_p.write_text(json.dumps(links, indent=2), encoding="utf-8")
            shutil.rmtree(out_dir / "aud_p2_out", ignore_errors=True)
            out_tar.unlink(missing_ok=True)
        finally:
            print(f"Stopping Colab GPU session {sid} ({acct})...", flush=True)
            subprocess.run(base_cmd + ["stop", "-s", sid], env=env, check=False)


if __name__ == "__main__":
    main()
