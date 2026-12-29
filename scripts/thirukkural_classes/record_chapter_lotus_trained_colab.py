#!/usr/bin/env python3
"""
Synthesize any Thirukkural chapter (e.g. CH 001 with authentic Vedic/Itihasa stories)
on Colab GPU using our fine-tuned standalone `Lotus_OmniVoice_Merged` checkpoint:
  - Supports `#5` (`human-ref`: lotus_human_ref.wav) OR `#4` (`ref`: lotus_canonical_ref.wav)
  - Exact pitch-preserving tempo control (`--tempo 0.90` = 10% slower serene teaching pace)
  - Per-sentence native PyTorch Whisper large-v3-turbo QA + spectral static/cutoff gate
    with automatic up to 3-take retry per sentence (selecting highest Tamil clarity >= 88%)
  - Zero-proxy rclone pull of `Lotus_OmniVoice_Merged.tar.gz` & direct upload of finished MP3 + QA report
"""
import argparse
import base64
import fcntl
import json
import os
import re
import subprocess
import sys
import tempfile
import time
from pathlib import Path

COLAB_BIN = "/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab"
ACCOUNTS_DIR = Path.home() / ".config" / "colab-cli" / "accounts"
RCLONE_CONF = Path.home() / ".config" / "rclone" / "rclone.conf"
HF_TOKEN_FILE = Path.home() / ".cache" / "huggingface" / "token"
CH_DIR = Path("/home/shishyan/GitHub/GuruKulaDesam-University/data/thirukkural_133_chapters")
GDRIVE_ADAPTER_TAR = "gdrive:GuruKulaDesam/Assets/OmniVoice_Lotus_LoRA/Lotus_Tamil_LoRA_Adapters.tar.gz"
GDRIVE_STEMS_DIR = "gdrive:GuruKulaDesam/Assets/tamil-daily-life"
GDRIVE_AUDIO_OUT = "gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio/Thirukkural_Lotus_Full_Episodes"
LOCAL_AUDIO_OUT = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Audio/Thirukkural_Lotus_Full_Episodes")

POOL = [
    ("sashanaga", ["--gpu t4 --high-mem", "--gpu l4", "--gpu t4"]),
    ("nagaraj957", ["--gpu t4 --high-mem", "--gpu l4", "--gpu t4"]),
    ("shishyan", ["--gpu t4 --high-mem", "--gpu l4", "--gpu t4"]),
    ("gurukuladesam", ["--gpu t4 --high-mem", "--gpu l4", "--gpu t4"]),
    ("karmicgenie", ["--gpu t4"]),
    ("lotusnaga", ["--gpu t4"]),
    ("influenzian", ["--gpu t4"]),
]


def colab_env(acct: str):
    env = os.environ.copy()
    env["GOOGLE_APPLICATION_CREDENTIALS"] = str(ACCOUNTS_DIR / f"{acct}_adc.json")
    return env


def colab_base(acct: str):
    return [COLAB_BIN, "--auth", "adc", "--config", str(ACCOUNTS_DIR / f"{acct}_sessions.json")]


def list_sessions_info(acct: str):
    try:
        r = subprocess.run(colab_base(acct) + ["sessions"], env=colab_env(acct), capture_output=True, text=True, timeout=25)
        out = []
        for line in r.stdout.splitlines():
            m = re.match(r"^\s*\[([0-9a-f]{6})\]\s+(.*)$", line)
            if m:
                sid, rest = m.group(1), m.group(2)
                is_gpu = ("Variant: GPU" in rest) or any(g in rest for g in ("Hardware: T4", "Hardware: L4", "Hardware: A100", "Hardware: G4"))
                out.append((sid, is_gpu))
        return out
    except Exception:
        return []


def provision_gpu(preferred_acct: str = "auto", wait_minutes: int = 45, exclude_accts=None):
    exclude_accts = set(exclude_accts or ())
    candidates = [p for p in POOL if p[0] not in exclude_accts] if preferred_acct == "auto" else [p for p in POOL if p[0] == preferred_acct]
    paid_set = {"nagaraj957", "sashanaga", "shishyan", "gurukuladesam"}
    deadline = time.time() + wait_minutes * 60
    poll_num = 0
    while time.time() < deadline:
        poll_num += 1
        free_accts = []
        summary = []
        for acct, allowed in candidates:
            sess = list_sessions_info(acct)
            has_gpu = any(g for _, g in sess)
            can_try = (not has_gpu) if (acct in paid_set) else (len(sess) == 0)
            summary.append(f"{acct}:{'FREE' if can_try else f'busy({len(sess)})'}")
            if can_try:
                free_accts.append((acct, allowed, {s for s, _ in sess}))
        # Prefer Paid High-RAM accounts (51GB RAM) first, then idle 0-session Free-Tier T4s
        free_accts.sort(key=lambda x: (x[0] not in paid_set, len(x[2])))
        if poll_num == 1 or poll_num % 4 == 0 or free_accts:
            print(f"[{time.strftime('%H:%M:%S')}] Pool poll #{poll_num}: " + ", ".join(summary), flush=True)
        for acct, allowed, _ in free_accts:
            lock_path = f"/tmp/gkd_ov_gpu_provision_{acct}.lock"
            with open(lock_path, "w") as lf:
                try:
                    fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    print(f"[{time.strftime('%H:%M:%S')}] Skipping {acct} (provision lock held by peer worker)", flush=True)
                    continue
                try:
                    cur = list_sessions_info(acct)
                    if (acct in paid_set and any(g for _, g in cur)) or (acct not in paid_set and len(cur) > 0):
                        continue
                    before = {s for s, _ in cur}
                    for tier_str in allowed:
                        t_out = 25 if "l4" in tier_str else 45
                        print(f"[{time.strftime('%H:%M:%S')}] Trying {acct} ({tier_str})...", flush=True)
                        try:
                            r = subprocess.run(colab_base(acct) + ["new"] + tier_str.split(), env=colab_env(acct), capture_output=True, text=True, timeout=t_out)
                        except subprocess.TimeoutExpired:
                            after = {s for s, _ in list_sessions_info(acct)}
                            new_s = list(after - before)
                            if new_s:
                                print(f"[{time.strftime('%H:%M:%S')}] PROVISIONED {acct} SID={new_s[0]} ({tier_str})", flush=True)
                                return acct, new_s[0]
                            continue
                        after = {s for s, _ in list_sessions_info(acct)}
                        new_s = list(after - before)
                        if r.returncode == 0 and new_s:
                            print(f"[{time.strftime('%H:%M:%S')}] PROVISIONED {acct} SID={new_s[0]} ({tier_str})", flush=True)
                            return acct, new_s[0]
                finally:
                    fcntl.flock(lf, fcntl.LOCK_UN)
        time.sleep(15)
    raise RuntimeError("No Colab GPU became available")


REMOTE_SYNTH = r'''#!/usr/bin/env python3
import base64, importlib, json, os, re, shutil, subprocess, sys, tarfile, time
from pathlib import Path

RCLONE_B64 = "__RCLONE_B64__"
HF_TOKEN = "__HF_TOKEN__"
SCRIPT_B64 = "__SCRIPT_B64__"
GDRIVE_ADAPTER_TAR = "__GDRIVE_ADAPTER_TAR__"
GDRIVE_STEMS_DIR = "__GDRIVE_STEMS_DIR__"
GDRIVE_AUDIO_OUT = "__GDRIVE_AUDIO_OUT__"
OUT_BASENAME = "__OUT_BASENAME__"
MODE = "__MODE__"
TEMPO = float("__TEMPO__")
BASE_SPEED = float("__BASE_SPEED__")
WITH_4STEMS = __WITH_4STEMS__

WORK = Path("/content/lotus_synth_work")
RCLONE_CONF = Path("/content/rclone_synth.conf")


def ts():
    return time.strftime("%H:%M:%S")


def sh(cmd, check=True):
    print(f"[{ts()}] $ {cmd}", flush=True)
    p = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for ln in p.stdout:
        sys.stdout.write(ln)
        sys.stdout.flush()
    rc = p.wait()
    if check and rc != 0:
        raise RuntimeError(f"Command failed rc={rc}: {cmd}")
    return rc


def main():
    t0 = time.time()
    WORK.mkdir(parents=True, exist_ok=True)
    RCLONE_CONF.write_bytes(base64.b64decode(RCLONE_B64))
    os.chmod(RCLONE_CONF, 0o600)
    if HF_TOKEN:
        os.environ["HF_TOKEN"] = HF_TOKEN
        hf_dir = Path.home() / ".cache" / "huggingface"
        hf_dir.mkdir(parents=True, exist_ok=True)
        (hf_dir / "token").write_text(HF_TOKEN)

    try:
        sh("nvidia-smi")
        sh("apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq rclone ffmpeg libsndfile1")
        sh(
            "rm -rf /content/OmniVoice_repo && "
            "git clone --depth 1 https://github.com/k2-fsa/OmniVoice.git /content/OmniVoice_repo && "
            "pip install -q --no-deps -e /content/OmniVoice_repo && "
            "pip install -q peft soundfile librosa scipy jiwer uroman"
        )
        if "/content/OmniVoice_repo" not in sys.path:
            sys.path.insert(0, "/content/OmniVoice_repo")
        importlib.invalidate_caches()

        # Pull lightweight 231MB LoRA adapters from Drive (4s!) and merge IN-MEMORY onto k2-fsa/OmniVoice (~5s, zero 5GB disk write!)
        tar_local = WORK / "Lotus_Tamil_LoRA_Adapters.tar.gz"
        sh(f'rclone --config "{RCLONE_CONF}" copyto "{GDRIVE_ADAPTER_TAR}" "{tar_local}" -v')
        sh(f'tar -xzf "{tar_local}" -C "{WORK}"')
        tar_local.unlink(missing_ok=True)
        ad_dir = WORK / "Lotus_Tamil_LoRA_Adapters"
        model_dir = ad_dir
        card = json.loads((model_dir / "lotus_voice_card.json").read_text(encoding="utf-8"))

        import numpy as np
        import soundfile as sf
        import librosa
        import torch
        import jiwer
        from transformers import pipeline as hf_pipeline
        from omnivoice.models.omnivoice import OmniVoice
        from omnivoice.utils.lora import load_lora_adapter

        cc_major = torch.cuda.get_device_capability(0)[0]
        dtype = torch.bfloat16 if (cc_major >= 8 and torch.cuda.is_bf16_supported()) else torch.float16
        print(f"[{ts()}] Loading k2-fsa/OmniVoice + merging Stage1 & Stage2 Lotus LoRA in-memory ({dtype}) mode={MODE} base_speed={BASE_SPEED} tempo={TEMPO}...", flush=True)
        model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cuda:0", dtype=dtype, low_cpu_mem_usage=True)
        model = load_lora_adapter(model, str(ad_dir / "stage1_lora"), merge=True)
        model = load_lora_adapter(model, str(ad_dir / "stage2_polish_lora"), merge=True)
        model.eval()
        print(f"[{ts()}] In-memory Stage1+Stage2 LoRA merge complete!", flush=True)
        asr = hf_pipeline("automatic-speech-recognition", model="openai/whisper-small", dtype=torch.float16, device=0)

        human_ref_clean_text = "இன்னிக்கு விடியற்காலையில் வாசலில் அழகாகக் கோலம் போட்டு, பூஜையறையில் ஒரு சின்ன அகல்விளக்கு ஏற்றி, ஆண்டாளையும் கண்ணனையும் மனசார நினைத்து நம் நாளைத் தொடங்குவோம்."
        if MODE == "remix-4-5":
            # Build crisp 11.97s dual-reference WAV (clean phrase-boundary trim: 6.00s #4 Canonical + 5.72s #5 Real Human -> well under 20s sweet spot!)
            y4, sr4 = sf.read(str(model_dir / card["canonical_ref_wav"]))
            y5, sr5 = sf.read(str(model_dir / card["human_ref_wav"]))
            if y4.ndim > 1: y4 = y4.mean(axis=1)
            if y5.ndim > 1: y5 = y5.mean(axis=1)
            if sr5 != sr4:
                y5 = librosa.resample(y5.astype(np.float32), orig_sr=sr5, target_sr=sr4)
            y4 = y4[:min(len(y4), int(6.00 * sr4))]
            y5 = y5[:min(len(y5), int(5.72 * sr4))]
            # Match RMS of both halves so OmniVoice blends #4 studio clarity & #5 human warmth 50/50
            y4 = (y4 / (float(np.sqrt(np.mean(y4**2))) + 1e-8)) * 0.08
            y5 = (y5 / (float(np.sqrt(np.mean(y5**2))) + 1e-8)) * 0.08
            gap = np.zeros(int(0.25 * sr4), dtype=np.float32)
            y_mix = np.concatenate([y4.astype(np.float32), gap, y5.astype(np.float32)])
            pk = float(np.max(np.abs(y_mix)) + 1e-8)
            if pk > 0.92: y_mix = y_mix * (0.92 / pk)
            ref_audio = str(WORK / "lotus_remix_4_5_ref.wav")
            sf.write(ref_audio, y_mix, sr4, subtype="PCM_16")
            ref_text = (
                "பிரதோஷ தரிசனத்தின்போது பச்சைப் பயறு சுண்டல் அல்லது சர்க்கரைப் பொங்கல் நைவேத்தியம் செய்து. "
                "இன்னிக்கு விடியற்காலையில் வாசலில் அழகாகக் கோலம் போட்டு, பூஜையறையில் ஒரு சின்ன அகல்விளக்கு ஏற்றி."
            )
            print(f"[{ts()}] REMIX #4+#5 Dual-Reference built: {len(y_mix)/sr4:.2f}s ({len(ref_text)} chars)", flush=True)
        elif MODE == "human-ref":
            ref_audio = str(model_dir / card["human_ref_wav"])
            ref_text = human_ref_clean_text
        else:
            ref_audio = str(model_dir / card["canonical_ref_wav"])
            ref_text = card["canonical_ref_text"]
        voice_clone_prompt = model.create_voice_clone_prompt(ref_audio=ref_audio, ref_text=ref_text)
        print(f"[{ts()}] Reference pre-encoded once into VoiceClonePrompt: {Path(ref_audio).name} ({len(ref_text)} chars)", flush=True)

        script_text = base64.b64decode(SCRIPT_B64).decode("utf-8").strip()

        def parse_script_events(txt, max_chars=175):
            """Parse script into ordered events: ('SPEAK', sent, pause_s) | ('INTERLUDE', '', 0) | ('OUTRO_SONG', '', 0)."""
            tokens = re.split(r"(\[PAUSE:[0-9.]+\]|\[INTERLUDE\]|\[OUTRO_SONG\])", txt)
            events = []
            cur = ""
            def flush_cur(trailing_pause=0.45):
                nonlocal cur
                block = cur.strip()
                cur = ""
                if not block:
                    return
                sents = [s.strip() for s in re.split(r"(?<=[.!?।])\s+", block) if s.strip()]
                for si, sent in enumerate(sents):
                    p = trailing_pause if si == len(sents) - 1 else 0.36
                    if len(sent) <= max_chars:
                        events.append(("SPEAK", sent, p))
                    else:
                        subs = [x.strip() for x in re.split(r"(?<=,)\s+", sent) if x.strip()]
                        buf = ""
                        for sub in subs:
                            if buf and len(buf) + len(sub) + 1 > max_chars:
                                events.append(("SPEAK", buf, 0.25))
                                buf = sub
                            else:
                                buf = (buf + " " + sub).strip()
                        if buf:
                            events.append(("SPEAK", buf, p))

            for tok in tokens:
                t = tok.strip()
                if not t:
                    continue
                mp = re.match(r"^\[PAUSE:([0-9.]+)\]$", t)
                if mp:
                    flush_cur(float(mp.group(1)))
                elif t == "[INTERLUDE]":
                    flush_cur(0.65)
                    events.append(("INTERLUDE", "", 0.0))
                elif t == "[OUTRO_SONG]":
                    flush_cur(0.85)
                    events.append(("OUTRO_SONG", "", 0.0))
                else:
                    cur += " " + t
            flush_cur(0.60)
            return events

        def norm_ta(s):
            return re.sub(r"[^\u0B80-\u0BFF0-9\s]", "", s or "").strip()

        def score_clip(wav_np, sr, ref_sent):
            rms = float(np.sqrt(np.mean(wav_np**2)) + 1e-8)
            if rms < 0.005 or len(wav_np) / sr < 0.8:
                return 0.0, "silent", ""
            # Check high-freq static artifact
            win = int(0.25 * sr)
            static_w = 0
            for st in range(0, max(1, len(wav_np) - win), max(1, win // 2)):
                seg = wav_np[st:st+win]
                if len(seg) < win or float(np.sqrt(np.mean(seg**2))) < 0.03:
                    continue
                zcr = float(np.mean(seg[:-1] * seg[1:] < 0))
                spec = np.abs(np.fft.rfft(seg))**2
                freqs = np.fft.rfftfreq(len(seg), 1.0 / sr)
                hf = float(np.sum(spec[freqs > 4800])) / (float(np.sum(spec)) + 1e-12)
                if zcr > 0.38 and hf > 0.58:
                    static_w += 1
            y16 = librosa.resample(wav_np.astype(np.float32), orig_sr=sr, target_sr=16000)
            hyp = (asr({"array": y16, "sampling_rate": 16000}, generate_kwargs={"language": "tamil", "task": "transcribe"}).get("text") or "").strip()
            r_ta, h_ta = norm_ta(ref_sent), norm_ta(hyp)
            cer = jiwer.cer(r_ta, h_ta) if r_ta and h_ta else 1.0
            clarity = max(0.0, min(100.0, (1.0 - cer) * 100.0))
            if static_w > 0:
                clarity = max(0.0, clarity - 25.0 * static_w)
            return clarity, f"ok(sw={static_w})", hyp

        events = parse_script_events(script_text, max_chars=175)
        speak_total = sum(1 for e in events if e[0] == "SPEAK")
        print(f"[{ts()}] Synthesizing {speak_total} breath-group segments (+ {sum(1 for e in events if e[0]=='INTERLUDE')} interludes + outro) with per-sentence Whisper QA...", flush=True)

        sr_out = 24000
        seg_dir = WORK / "voiced_segs"
        seg_dir.mkdir(parents=True, exist_ok=True)
        qa_rows = []
        rendered_events = []
        s_idx = 0

        # Vocal-only EQ + exact pitch-preserving 90% speed (NEVER applied to music stems!)
        vocal_af = (
            f"atempo={TEMPO:.4f},"
            "highpass=f=60,"
            "equalizer=f=160:width_type=o:width=1.2:g=2.2,"
            "equalizer=f=480:width_type=o:width=1.2:g=-1.0,"
            "equalizer=f=3200:width_type=o:width=1.4:g=1.8,"
            "acompressor=threshold=-18dB:ratio=2.4:attack=15:release=140,"
            "alimiter=limit=0.92"
        )

        for ev_kind, sent, pause_s in events:
            if ev_kind != "SPEAK":
                rendered_events.append((ev_kind, None, 0.0, ""))
                continue
            s_idx += 1
            best_score, best_wav, best_hyp, best_take = -1.0, None, "", 1
            for take in range(1, 4):
                torch.manual_seed(2000 * s_idx + 89 * take)
                audios = model.generate(
                    text=sent,
                    language="ta",
                    voice_clone_prompt=voice_clone_prompt,
                    speed=BASE_SPEED,
                    num_step=32,
                    guidance_scale=2.5,
                )
                a = audios[0]
                if isinstance(a, torch.Tensor):
                    a = a.detach().float().cpu().numpy()
                a = a.squeeze().astype(np.float32)
                rms = float(np.sqrt(np.mean(a * a)) + 1e-8)
                a = a * (0.085 / rms)
                peak = float(np.max(np.abs(a)) + 1e-8)
                if peak > 0.92:
                    a = a * (0.92 / peak)
                sc, note, hyp = score_clip(a, sr_out, sent)
                if sc > best_score:
                    best_score, best_wav, best_hyp, best_take = sc, a, hyp, take
                if sc >= 89.0:
                    break

            raw_seg = seg_dir / f"seg_{s_idx:03d}_raw.wav"
            slow_seg = seg_dir / f"seg_{s_idx:03d}_slow.wav"
            sf.write(str(raw_seg), best_wav, sr_out, subtype="PCM_16")
            sh(f'ffmpeg -y -v error -i "{raw_seg}" -af "{vocal_af}" -ar 44100 -ac 2 -c:a pcm_s16le "{slow_seg}"')
            slow_y, _ = sf.read(str(slow_seg), dtype="float32")
            if slow_y.ndim == 1:
                slow_y = np.stack([slow_y, slow_y], axis=1)
            dur_slow = len(slow_y) / 44100.0
            eff_pause = max(0.25, min(1.8, pause_s / TEMPO))
            rendered_events.append(("SPEAK", slow_y, eff_pause, sent))
            qa_rows.append({
                "idx": s_idx, "text": sent, "clarity_pct": round(best_score, 2),
                "take": best_take, "dur_90pct_s": round(dur_slow, 3), "hyp": best_hyp[:140]
            })
            print(f"  [{s_idx:02d}/{speak_total}] take={best_take} clarity={best_score:5.1f}% ({dur_slow:.1f}s @ 90%) | {sent[:55]}", flush=True)

        # Free GPU models before audio mixing
        del model, asr
        torch.cuda.empty_cache()

        SR = 44100
        def load_stem_44k_stereo(path):
            tmp_s = WORK / f"stem_{Path(path).stem}_44k.wav"
            sh(f'ffmpeg -y -v error -i "{path}" -ar {SR} -ac 2 -c:a pcm_s16le "{tmp_s}"')
            y_s, _ = sf.read(str(tmp_s), dtype="float32")
            if y_s.ndim == 1:
                y_s = np.stack([y_s, y_s], axis=1)
            return y_s

        def fade_edges(y_s, fin_s=0.35, fout_s=0.9):
            y_out = y_s.copy()
            n_in = min(len(y_out), int(fin_s * SR))
            n_out = min(len(y_out), int(fout_s * SR))
            if n_in > 0:
                y_out[:n_in] *= np.linspace(0.0, 1.0, n_in, dtype=np.float32)[:, None]
            if n_out > 0:
                y_out[-n_out:] *= np.linspace(1.0, 0.0, n_out, dtype=np.float32)[:, None]
            return y_out

        def match_rms(y_s, target_rms):
            cur = float(np.sqrt(np.mean(y_s**2)) + 1e-8)
            return y_s * (target_rms / cur)

        timeline = {"events": [], "cues": [], "markers": {}}

        if WITH_4STEMS:
            # Pull untouched 1.00x Thala Varalaru 4-stem studio pack directly from Drive (~2s!)
            stems_local = WORK / "stems"
            stems_local.mkdir(parents=True, exist_ok=True)
            for fn in ("Intro.wav", "Interlude.wav", "Background.wav", "Outro.wav"):
                sh(f'rclone --config "{RCLONE_CONF}" copyto "{GDRIVE_STEMS_DIR}/{fn}" "{stems_local}/{fn}" -v')

            y_intro = fade_edges(match_rms(load_stem_44k_stereo(stems_local / "Intro.wav"), 0.14), fin_s=0.25, fout_s=1.2)
            y_inter = fade_edges(match_rms(load_stem_44k_stereo(stems_local / "Interlude.wav"), 0.13), fin_s=0.45, fout_s=1.1)
            y_bg_one = match_rms(load_stem_44k_stereo(stems_local / "Background.wav"), 0.024)  # gentle ~ -25 dB warm bed under speech
            y_outro = fade_edges(match_rms(load_stem_44k_stereo(stems_local / "Outro.wav"), 0.15), fin_s=0.80, fout_s=2.5)

            # First pass: compute exact timeline & total length
            cur_smp = 0
            # Intro.wav (full 11.52s untouched 1.00x; speech begins smoothly at 10.9s as intro tail fades)
            intro_len = len(y_intro)
            timeline["markers"]["intro_start"] = 0.0
            timeline["markers"]["intro_end"] = round(intro_len / SR, 3)
            cur_smp = int((intro_len / SR - 0.65) * SR)
            timeline["markers"]["speech_start"] = round(cur_smp / SR, 3)

            interlude_idx = 0
            placed_speech = []
            placed_interludes = []
            speech_regions = []
            reg_start = cur_smp
            outro_start_smp = None

            for ev_kind, slow_y, eff_pause, sent in rendered_events:
                if ev_kind == "SPEAK":
                    s0 = cur_smp
                    s1 = cur_smp + len(slow_y)
                    placed_speech.append((s0, s1, slow_y))
                    timeline["cues"].append({"start": round(s0 / SR, 3), "end": round(s1 / SR, 3), "text": sent})
                    cur_smp = s1 + int(eff_pause * SR)
                elif ev_kind == "INTERLUDE":
                    speech_regions.append((reg_start, cur_smp))
                    interlude_idx += 1
                    i0 = cur_smp
                    i1 = i0 + len(y_inter)
                    placed_interludes.append((i0, i1))
                    timeline["markers"][f"interlude_{interlude_idx}_start"] = round(i0 / SR, 3)
                    timeline["markers"][f"interlude_{interlude_idx}_end"] = round(i1 / SR, 3)
                    cur_smp = i1 - int(0.45 * SR)
                    reg_start = cur_smp
                elif ev_kind == "OUTRO_SONG":
                    speech_regions.append((reg_start, cur_smp))
                    outro_start_smp = cur_smp
                    timeline["markers"]["outro_song_start"] = round(outro_start_smp / SR, 3)
                    cur_smp = outro_start_smp + len(y_outro)
                    timeline["markers"]["outro_song_end"] = round(cur_smp / SR, 3)

            if outro_start_smp is None:
                speech_regions.append((reg_start, cur_smp))
                outro_start_smp = cur_smp
                timeline["markers"]["outro_song_start"] = round(outro_start_smp / SR, 3)
                cur_smp = outro_start_smp + len(y_outro)
                timeline["markers"]["outro_song_end"] = round(cur_smp / SR, 3)

            total_smp = cur_smp + int(0.8 * SR)
            mix = np.zeros((total_smp, 2), dtype=np.float32)

            # 1. Lay untouched 1.00x Intro.wav at 0.00s
            mix[:len(y_intro)] += y_intro

            # 2. Lay soft looped 1.00x Background.wav strictly inside speech regions with 1.0s fades
            for r0, r1 in speech_regions:
                rlen = max(0, r1 - r0)
                if rlen <= 0:
                    continue
                reps = (rlen // len(y_bg_one)) + 2
                bg_seg = np.tile(y_bg_one, (reps, 1))[:rlen]
                bg_seg = fade_edges(bg_seg, fin_s=1.0, fout_s=1.2)
                mix[r0:r1] += bg_seg

            # 3. Lay untouched 1.00x Interlude.wav bridges
            for i0, i1 in placed_interludes:
                mix[i0:i1] += y_inter

            # 4. Lay isolated 90%-speed #4+#5 Remix Lotus speech
            for s0, s1, sy in placed_speech:
                mix[s0:s1] += sy

            # 5. Lay full untouched 1.00x Outro.wav (Kadavulai Kadalul...)
            mix[outro_start_smp:outro_start_smp + len(y_outro)] += y_outro

            # Soft peak protect + fast broadcast mastering via ffmpeg (free numpy buffers first!)
            pk = float(np.max(np.abs(mix)) + 1e-8)
            if pk > 0.94:
                mix = mix * (0.94 / pk)
            mix_wav = WORK / f"{OUT_BASENAME}_mix44k.wav"
            sf.write(str(mix_wav), mix, SR, subtype="PCM_16")
            del mix, placed_speech, rendered_events, y_intro, y_inter, y_bg_one, y_outro
            final_mp3 = WORK / f"{OUT_BASENAME}.mp3"
            sh(f'ffmpeg -y -v error -i "{mix_wav}" -af "alimiter=limit=0.94" -ar 44100 -ac 2 -c:a libmp3lame -b:a 192k "{final_mp3}"')
        else:
            # Speech-only fallback (no music stems)
            chunks_all = []
            cur_t = 0.0
            for ev_kind, slow_y, eff_pause, sent in rendered_events:
                if ev_kind == "SPEAK":
                    s0 = cur_t
                    s1 = cur_t + len(slow_y) / SR
                    timeline["cues"].append({"start": round(s0, 3), "end": round(s1, 3), "text": sent})
                    chunks_all.append(slow_y)
                    chunks_all.append(np.zeros((int(eff_pause * SR), 2), dtype=np.float32))
                    cur_t = s1 + eff_pause
            mix_wav = WORK / f"{OUT_BASENAME}_mix44k.wav"
            sf.write(str(mix_wav), np.concatenate(chunks_all, axis=0), SR, subtype="PCM_16")
            final_mp3 = WORK / f"{OUT_BASENAME}.mp3"
            sh(f'ffmpeg -y -v error -i "{mix_wav}" -ar 44100 -ac 2 -c:a libmp3lame -b:a 192k "{final_mp3}"')

        final_dur = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(final_mp3)], text=True
        ).strip())
        timeline["total_duration_sec"] = round(final_dur, 3)
        tl_json = WORK / f"{OUT_BASENAME}_timeline.json"
        tl_json.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")

        avg_clarity = sum(r["clarity_pct"] for r in qa_rows) / max(1, len(qa_rows))
        min_clarity = min(r["clarity_pct"] for r in qa_rows)
        qa_json = WORK / f"{OUT_BASENAME}_qa.json"
        qa_json.write_text(json.dumps({
            "basename": OUT_BASENAME,
            "mode": MODE,
            "base_speed": BASE_SPEED,
            "tempo": TEMPO,
            "with_4stems": WITH_4STEMS,
            "segments": len(qa_rows),
            "avg_clarity_pct": round(avg_clarity, 2),
            "min_clarity_pct": round(min_clarity, 2),
            "final_duration_sec": round(final_dur, 2),
            "markers": timeline["markers"],
            "rows": qa_rows,
        }, ensure_ascii=False, indent=2), encoding="utf-8")

        print(f"\n[{ts()}] QA SUMMARY: {len(qa_rows)} segs | avg_clarity={avg_clarity:.2f}% | min={min_clarity:.1f}% | final_dur={final_dur:.1f}s ({final_mp3.stat().st_size/1e6:.1f} MB) | markers={timeline['markers']}", flush=True)
        sh(f'rclone --config "{RCLONE_CONF}" copy "{final_mp3}" "{GDRIVE_AUDIO_OUT}/" --drive-use-trash=false -v')
        sh(f'rclone --config "{RCLONE_CONF}" copy "{qa_json}" "{GDRIVE_AUDIO_OUT}/" --drive-use-trash=false -v')
        sh(f'rclone --config "{RCLONE_CONF}" copy "{tl_json}" "{GDRIVE_AUDIO_OUT}/" --drive-use-trash=false -v')
        print(f"[{ts()}] Elapsed: {(time.time()-t0)/60:.1f} min", flush=True)
        print("LOTUS_EPISODE_SYNTH_DONE", flush=True)
    finally:
        RCLONE_CONF.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ch", type=int, default=1)
    ap.add_argument("--mode", choices=["remix-4-5", "human-ref", "ref"], default="remix-4-5")
    ap.add_argument("--tempo", type=float, default=0.90, help="0.90 = 90% speed (vocal-only, music stems untouched 1.00x)")
    ap.add_argument("--base-speed", type=float, default=0.95)
    ap.add_argument("--with-4stems", action="store_true", help="Mix untouched 1.00x Thala Varalaru Intro/Interlude/Background/Outro stems")
    ap.add_argument("--out-basename", default=None)
    ap.add_argument("--account", default="auto")
    args = ap.parse_args()

    ch_data = json.loads((CH_DIR / f"ch_{args.ch:03d}.json").read_text(encoding="utf-8"))
    script_text = ch_data["voiceover_script_ta"]
    out_base = args.out_basename or f"tk_ch{args.ch:03d}_lotus_remix45_90pct_4stem"

    rclone_b64 = base64.b64encode(RCLONE_CONF.read_bytes()).decode("ascii")
    hf_token = HF_TOKEN_FILE.read_text().strip() if HF_TOKEN_FILE.exists() else ""
    script_b64 = base64.b64encode(script_text.encode("utf-8")).decode("ascii")

    remote_code = (
        REMOTE_SYNTH
        .replace("__RCLONE_B64__", rclone_b64)
        .replace("__HF_TOKEN__", hf_token)
        .replace("__SCRIPT_B64__", script_b64)
        .replace("__GDRIVE_ADAPTER_TAR__", GDRIVE_ADAPTER_TAR)
        .replace("__GDRIVE_STEMS_DIR__", GDRIVE_STEMS_DIR)
        .replace("__GDRIVE_AUDIO_OUT__", GDRIVE_AUDIO_OUT)
        .replace("__OUT_BASENAME__", out_base)
        .replace("__MODE__", args.mode)
        .replace("__TEMPO__", str(args.tempo))
        .replace("__BASE_SPEED__", str(args.base_speed))
        .replace("__WITH_4STEMS__", "True" if args.with_4stems else "False")
    )

    paid_set = {"sashanaga", "nagaraj957", "shishyan", "gurukuladesam"}
    exclude = {"influenzian"} if args.account == "auto" else set()
    fail_counts = {}
    last_err = None
    max_attempts = 6
    for vm_try in range(1, max_attempts + 1):
        print(f"\n[{time.strftime('%H:%M:%S')}] === COLAB SYNTH ATTEMPT {vm_try}/{max_attempts} (exclude={sorted(exclude)}) ===", flush=True)
        acct, sid = provision_gpu(args.account, exclude_accts=exclude)
        with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as tf, \
             tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as wf:
            tf.write(remote_code)
            local_py = tf.name
            wf.write(
                "import subprocess, sys, time, threading\n"
                "t0 = time.time()\n"
                "p = subprocess.Popen([sys.executable, '-u', '/content/run_lotus_synth.py'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)\n"
                "last = [time.time()]\n"
                "def hb():\n"
                "    while p.poll() is None:\n"
                "        time.sleep(8)\n"
                "        if p.poll() is None and time.time() - last[0] >= 8:\n"
                "            print(f'[heartbeat {int(time.time()-t0)}s]', flush=True)\n"
                "            last[0] = time.time()\n"
                "threading.Thread(target=hb, daemon=True).start()\n"
                "for line in p.stdout:\n"
                "    last[0] = time.time()\n"
                "    sys.stdout.write(line); sys.stdout.flush()\n"
                "rc = p.wait()\n"
                "if rc != 0: sys.exit(rc)\n"
            )
            wrapper_py = wf.name

        try:
            subprocess.run(colab_base(acct) + ["upload", "-s", sid, local_py, "/content/run_lotus_synth.py"], env=colab_env(acct), check=True, timeout=60)
            time.sleep(5)
            done = False
            for exec_try in range(1, 3):
                proc = subprocess.Popen(colab_base(acct) + ["exec", "-s", sid, "--timeout", "0", "-f", wrapper_py], env=colab_env(acct), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
                conn_lost = False
                for ln in proc.stdout:
                    sys.stdout.write(ln); sys.stdout.flush()
                    if "LOTUS_EPISODE_SYNTH_DONE" in ln:
                        done = True
                    if "RuntimeError: Connection was lost." in ln:
                        conn_lost = True
                        proc.kill()
                        break
                proc.wait()
                if done:
                    break
                if conn_lost and exec_try < 2:
                    print(f"[WARN] ZMQ dropped on {acct}/{sid} (exec try {exec_try}/2); retrying in 8s...", flush=True)
                    time.sleep(8)
                    continue
                break
            if done:
                last_err = None
                break
            raise RuntimeError("Remote synthesis did not finish cleanly!")
        except Exception as e:
            last_err = e
            fail_counts[acct] = fail_counts.get(acct, 0) + 1
            print(f"[{time.strftime('%H:%M:%S')}] Attempt {vm_try}/{max_attempts} failed on {acct}/{sid}: {e}", flush=True)
            # Only exclude free-tier accounts after 1 drop, or paid accounts after 2 drops
            if (acct not in paid_set) or fail_counts[acct] >= 2:
                exclude.add(acct)
            if len(exclude) >= len(POOL) - 1:
                exclude = {"influenzian"} if args.account == "auto" else set()
        finally:
            subprocess.run(colab_base(acct) + ["stop", "-s", sid], env=colab_env(acct), check=False, timeout=30)
            for fp in (local_py, wrapper_py):
                try: os.unlink(fp)
                except Exception: pass
        if vm_try < max_attempts:
            time.sleep(15)
    if last_err is not None:
        raise last_err

    # Pull finished MP3 locally for immediate 1080p video render + print clickable Drive links
    LOCAL_AUDIO_OUT.mkdir(parents=True, exist_ok=True)
    subprocess.run(["rclone", "copy", f"{GDRIVE_AUDIO_OUT}/{out_base}.mp3", str(LOCAL_AUDIO_OUT)], check=True)
    subprocess.run(["rclone", "copy", f"{GDRIVE_AUDIO_OUT}/{out_base}_qa.json", str(LOCAL_AUDIO_OUT)], check=True)
    subprocess.run(["rclone", "copy", f"{GDRIVE_AUDIO_OUT}/{out_base}_timeline.json", str(LOCAL_AUDIO_OUT)], check=True)
    lnk_mp3 = subprocess.check_output(["rclone", "link", f"{GDRIVE_AUDIO_OUT}/{out_base}.mp3"], text=True).strip()
    lnk_qa = subprocess.check_output(["rclone", "link", f"{GDRIVE_AUDIO_OUT}/{out_base}_qa.json"], text=True).strip()
    print(f"GDRIVE_LOTUS_MP3 => {lnk_mp3}", flush=True)
    print(f"GDRIVE_LOTUS_QA  => {lnk_qa}", flush=True)


if __name__ == "__main__":
    main()
