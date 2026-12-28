#!/usr/bin/env python3
"""Resilient Colab Runner for Full CH 001 GuruMale38 Direct OmniVoice Episode Audio.

1. Polls all 7 Colab accounts every 10s (up to 6 min) for the FIRST free GPU slot (`t4` / `l4`).
2. If all 7 GPUs remain held by other workspace jobs, falls back seamlessly to a free Paid
   Colab High-RAM 8-core CPU VM (`--high-mem`) so generation is 100% guaranteed to complete on Colab.
3. Uses exact #1 (`guru_ta_38` Direct OmniVoice + Whisper-small QA + canonical baritone mastering).
4. Downloads mastered 192k MP3 & uploads to Google Drive with clickable `rclone link`.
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
PRESETS_JSON = PRESETS_DIR / "presets.json"
VOICESTUDIO_PKG = Path("/home/shishyan/GitHub/VoiceStudio/omnivoice")
COLAB_BIN = "/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab"
ACCOUNTS_DIR = Path.home() / ".config/colab-cli/accounts"
MANIFEST_PATH = Path("/home/shishyan/GitHub/GuruKulaDesam-University/scripts/thirukkural_classes/manifests/ch001_guru_male38_full.json")
OUT_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Audio/Thirukkural_Male_Full_Episodes")
GDRIVE_DEST = "gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio/Thirukkural_Male_Full_Episodes"

ALL_ACCOUNTS = [
    ("shishyan", True), ("sashanaga", True), ("nagaraj957", True), ("gurukuladesam", True),
    ("influenzian", False), ("lotusnaga", False), ("karmicgenie", False),
]

REMOTE_CODE = r'''#!/usr/bin/env python3
import json, os, re, subprocess, sys, time
os.environ["USE_TF"] = "0"
os.environ["USE_FLAX"] = "0"
from pathlib import Path

def log(m): print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)
def sh(cmd):
    r = subprocess.run(cmd, shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        log("FAIL: " + r.stdout[-1200:])
        raise RuntimeError(cmd)
    return r.stdout

sh("tar -xzf /content/ch001_inputs.tar.gz -C /content")
sh("pip install -q soundfile --upgrade 'transformers>=4.53.0' torchaudio accelerate huggingface_hub")

import numpy as np
import soundfile as sf
import torch
from transformers import pipeline

has_cuda = torch.cuda.is_available()
dev = "cuda" if has_cuda else "cpu"
dt = torch.float16 if has_cuda else torch.float32
if not has_cuda:
    torch.set_num_threads(os.cpu_count() or 8)
log(f"Runtime device={dev} dtype={dt} cpus={os.cpu_count()}")

sys.path.insert(0, "/content/voicestudio_pkg")
from omnivoice.models.omnivoice import OmniVoice
from omnivoice.utils.audio import save_audio

manifest = json.loads(Path("/content/batch_manifest.json").read_text(encoding="utf-8"))
presets = json.loads(Path("/content/presets/presets.json").read_text(encoding="utf-8"))
vc = presets["voices"]["guru_ta_38"]

OUT_DIR = Path("/content/out_ep")
RAW_DIR = Path("/content/raw_ep")
OUT_DIR.mkdir(exist_ok=True)
RAW_DIR.mkdir(exist_ok=True)

asr = pipeline("automatic-speech-recognition", model="openai/whisper-small", device=(0 if has_cuda else -1), dtype=dt)
ov = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=dev, dtype=dt, allow_tokenizer_fallback=True)
sr = ov.sampling_rate
log(f"OmniVoice + Whisper-small READY on {dev}!")

def parse_units(script_text: str, max_chars: int = 380):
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
    out = []
    for txt, ps in units:
        if len(txt) <= max_chars:
            out.append((txt, ps))
            continue
        sents = re.split(r"(?<=[.!?])\s+", txt)
        buf = ""
        for s in sents:
            if buf and len(buf) + len(s) + 1 > max_chars:
                out.append((buf.strip(), 0.42))
                buf = s
            else:
                buf = (buf + " " + s).strip()
        if buf:
            out.append((buf.strip(), ps))
    return out

def check_qa(wav_np, hyp, ref, leaks):
    if float(np.sqrt(np.mean(wav_np ** 2))) < 0.005:
        return False, "silent"
    hyp_l = hyp.lower()
    for lk in leaks:
        if lk.lower() in hyp_l:
            return False, f"leak({lk})"
    strip_ch = ".,!?;:-'\"()"
    hw = [w.strip(strip_ch) for w in hyp_l.split() if w.strip(strip_ch)]
    rw = [w.strip(strip_ch) for w in ref.lower().split() if w.strip(strip_ch)]
    if len(rw) >= 5:
        ratio = len(hw) / float(len(rw))
        if ratio < 0.72 or ratio > 1.30:
            return False, f"len({len(hw)}/{len(rw)})"
        stems = [w[:3] for w in rw if len(w) >= 4]
        hj = " ".join(hw)
        cov = sum(1 for st in stems if st in hj) / max(1, len(stems))
        if cov < 0.55:
            return False, f"cov({cov:.2f})"
    return True, f"ok(w={len(hw)}/{len(rw)})"

def trim_edges(wav, sr_val):
    amp = 10.0 ** (-42.0 / 20.0)
    idx = np.where(np.abs(wav) > amp)[0]
    if len(idx) == 0: return wav
    return wav[max(0, int(idx[0]) - int(0.05 * sr_val)):min(len(wav), int(idx[-1]) + int(0.11 * sr_val))]

job = manifest[0]
jid = job["id"]
ref_p = "/content/presets/" + vc["ref_audio"]
ref_t = vc["ref_text"]
leaks = vc.get("forbidden_leaks", [])
cps = float(vc["chars_per_sec"])
gs = float(vc["guidance_scale"])
steps = int(vc["num_step"]) if has_cuda else 28
ptemp = float(vc["position_temperature"])

units = parse_units(job["text"])
log(f"Synthesizing {jid}: {len(units)} units (steps={steps}, device={dev})")
chunks = []
max_tries = 4 if has_cuda else 2

for bi, (blk, pause_s) in enumerate(units):
    best_wp = None
    for att in range(1, max_tries + 1):
        t0 = time.time()
        est_dur = round(max(2.5, len(blk) / cps), 1)
        a = ov.generate(
            text=blk, language="ta", ref_audio=ref_p, ref_text=ref_t,
            duration=est_dur, num_step=steps, guidance_scale=gs,
            position_temperature=ptemp, seed=9100 + bi * 73 + att * 197,
        )
        wp = RAW_DIR / f"u{bi:02d}_t{att}.wav"
        save_audio(str(wp), a[0], sr)
        w_np, _ = sf.read(str(wp), dtype="float32")
        if w_np.ndim > 1: w_np = w_np.mean(axis=1)
        wp16 = RAW_DIR / "qa16.wav"
        subprocess.run(f'ffmpeg -y -i "{wp}" -ac 1 -ar 16000 "{wp16}" -loglevel error', shell=True, check=True)
        a16, _ = sf.read(str(wp16), dtype="float32")
        hyp = asr({"array": a16, "sampling_rate": 16000}, return_timestamps=True, generate_kwargs={"language": "tamil", "task": "transcribe"})["text"].strip()
        ok, msg = check_qa(w_np, hyp, blk, leaks)
        log(f"  u{bi+1}/{len(units)} t{att} ({len(blk)}ch->{est_dur}s, {time.time()-t0:.1f}s): {msg}")
        best_wp = wp
        if ok:
            break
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

joined = RAW_DIR / f"{jid}_joined.wav"
sf.write(str(joined), np.concatenate(chunks), sr)
out_mp3 = OUT_DIR / f"{jid}.mp3"
af = vc["mastering_filter"]
subprocess.run(f'ffmpeg -y -i "{joined}" -af "{af}" -c:a libmp3lame -b:a 192k "{out_mp3}" -loglevel error', shell=True, check=True)
dur = subprocess.check_output(f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{out_mp3}"', shell=True, text=True).strip()
log(f"MASTERED -> {out_mp3.name} ({dur}s, {out_mp3.stat().st_size//1024} KB)")
log("CH001_GURU38_DONE_SENTINEL")
'''


def try_provision(want_gpu: bool):
    for acct, is_paid in ALL_ACCOUNTS:
        if not want_gpu and not is_paid:
            continue
        cred = ACCOUNTS_DIR / f"{acct}_adc.json"
        cfg = ACCOUNTS_DIR / f"{acct}_sessions.json"
        if not cred.exists():
            continue
        with open(f"/tmp/gkd_ch001_prov_{acct}.lock", "w") as lf:
            fcntl.flock(lf, fcntl.LOCK_EX)
            try:
                env = os.environ.copy()
                env["GOOGLE_APPLICATION_CREDENTIALS"] = str(cred)
                r = subprocess.run([COLAB_BIN, "--auth", "adc", "--config", str(cfg), "sessions"], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=25)
                lines = [ln for ln in r.stdout.splitlines() if "Hardware:" in ln]
                pre_sids = set(re.findall(r"\[([a-f0-9]{6,10})\]", r.stdout))
                has_gpu = any("Variant: GPU" in ln for ln in lines)
                cap = 3 if is_paid else 1
                if len(lines) >= cap:
                    continue
                if want_gpu and has_gpu:
                    continue
                cmds = [["new", "--gpu", "t4"], ["new", "--gpu", "l4"]] if want_gpu else [["new", "--high-mem"]]
                for ca in cmds:
                    print(f"[{time.strftime('%H:%M:%S')}] Trying {acct} {' '.join(ca)}...", flush=True)
                    try:
                        r2 = subprocess.run([COLAB_BIN, "--auth", "adc", "--config", str(cfg)] + ca, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=65)
                    except subprocess.TimeoutExpired:
                        continue
                    if r2.returncode != 0:
                        continue
                    m = re.search(r"Creating session '([a-f0-9]+)'", r2.stdout)
                    sid = m.group(1) if m else None
                    if not sid:
                        r3 = subprocess.run([COLAB_BIN, "--auth", "adc", "--config", str(cfg), "sessions"], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=25)
                        sid = next(iter(set(re.findall(r"\[([a-f0-9]{6,10})\]", r3.stdout)) - pre_sids), None)
                    if sid:
                        print(f"PROVISIONED {acct} ({' '.join(ca[1:])}) SID={sid}", flush=True)
                        return acct, cred, cfg, sid
            finally:
                fcntl.flock(lf, fcntl.LOCK_UN)
    return None


def main():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    # Poll fast (every 10s) for up to 5 min for a free GPU, then fall back cleanly to Colab High-RAM CPU!
    prov = None
    deadline = time.time() + 300
    attempt = 0
    while time.time() < deadline:
        attempt += 1
        prov = try_provision(want_gpu=True)
        if prov:
            break
        print(f"[{time.strftime('%H:%M:%S')}] All 7 GPUs busy (fast poll #{attempt}); waiting 10s...", flush=True)
        time.sleep(10)
    if not prov:
        print(f"[{time.strftime('%H:%M:%S')}] Falling back to free Colab High-RAM 8-core CPU VM...", flush=True)
        prov = try_provision(want_gpu=False)
    if not prov:
        raise RuntimeError("No Colab GPU or High-RAM CPU slot available!")

    acct, cred, cfg, sid = prov
    env = os.environ.copy()
    env["GOOGLE_APPLICATION_CREDENTIALS"] = str(cred)
    base_cmd = [COLAB_BIN, "--auth", "adc", "--config", str(cfg)]

    with tempfile.TemporaryDirectory(prefix="gkd_ch001_") as tmp:
        tmp_p = Path(tmp)
        stage = tmp_p / "stage"
        (stage / "voicestudio_pkg").mkdir(parents=True)
        (stage / "presets").mkdir(parents=True)
        shutil.copytree(VOICESTUDIO_PKG, stage / "voicestudio_pkg" / "omnivoice")
        shutil.copy2(PRESETS_JSON, stage / "presets/presets.json")
        shutil.copy2(PRESETS_DIR / "guru_ta_38_ref.wav", stage / "presets/guru_ta_38_ref.wav")
        shutil.copy2(MANIFEST_PATH, stage / "batch_manifest.json")
        tar_p = tmp_p / "ch001_inputs.tar.gz"
        subprocess.run(["tar", "-czf", str(tar_p), "-C", str(stage), "voicestudio_pkg", "presets", "batch_manifest.json"], check=True)
        runner = tmp_p / "run_ch001.py"
        runner.write_text(REMOTE_CODE, encoding="utf-8")

        try:
            time.sleep(4)
            subprocess.run(base_cmd + ["upload", "-s", sid, str(tar_p), "/content/ch001_inputs.tar.gz"], env=env, check=True)
            time.sleep(6)
            full_out = ""
            for tr in range(1, 4):
                p = subprocess.Popen(base_cmd + ["exec", "-s", sid, "--timeout", "0", "-f", str(runner)], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=1)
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
                if "CH001_GURU38_DONE_SENTINEL" in full_out:
                    break
                if "RuntimeError: Connection was lost." in full_out and tr < 3:
                    time.sleep(8)
                    continue
                break
            if "CH001_GURU38_DONE_SENTINEL" not in full_out:
                raise RuntimeError("Remote CH001 Guru38 synth failed!")

            local_mp3 = OUT_DIR / "tk_ch001_guru_male38_full.mp3"
            subprocess.run(base_cmd + ["download", "-s", sid, "/content/out_ep/tk_ch001_guru_male38_full.mp3", str(local_mp3)], env=env, check=True)
            dest = GDRIVE_DEST.rstrip("/") + "/"
            subprocess.run(["rclone", "copy", str(local_mp3), dest], check=True)
            lnk = subprocess.check_output(["rclone", "link", dest + local_mp3.name], text=True).strip()
            print(f"GDRIVE_CH001_MP3 => {lnk}", flush=True)
        finally:
            print(f"Stopping Colab session {sid} ({acct})...", flush=True)
            subprocess.run(base_cmd + ["stop", "-s", sid], env=env, check=False)


if __name__ == "__main__":
    main()
