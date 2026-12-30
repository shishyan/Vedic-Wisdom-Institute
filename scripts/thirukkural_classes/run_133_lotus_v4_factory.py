#!/usr/bin/env python3
"""Autonomous Warm-VM 7-Account Colab Factory for ALL 133 Thirukkural Episodes (`#4` Lotus `90%` + 4-Stem + 1080p Video).

Architecture:
  - Resumable & Idempotent: scans Google Drive via `rclone lsf` before dispatching every batch so
    completed MP3s and MP4s are never re-done.
  - Stage A — Warm-VM Parallel GPU Audio Pool (`--audio-workers 5`, `--audio-batch-size 6`):
      * Claims free GPUs across `sashanaga`, `nagaraj957`, `shishyan`, `gurukuladesam`, `karmicgenie`, `lotusnaga`
        using non-blocking per-account flock (`/tmp/gkd_ov_gpu_provision_{acct}.lock`).
      * Installs OmniVoice, merges Stage 1 + Stage 2 Lotus LoRA in-memory ONCE, pre-encodes `#4`
        `lotus_canonical_ref.wav` into `VoiceClonePrompt` ONCE, pulls untouched `1.00x` Thala Varalaru
        4 stems ONCE, then synthesizes 6 chapters sequentially (~6–7 min/ch) uploading each chapter's
        `.mp3`, `_qa.json`, `_timeline.json` immediately to Google Drive after completion.
  - Stage B — Warm-VM Parallel High-RAM 1080p Video Pool (`--video-workers 6`, `--video-batch-size 2`):
      * Runs simultaneously alongside Stage A using Paid accounts' High-RAM CPU slots 2 & 3!
      * Picks up any chapter whose `#4` MP3 + `_timeline.json` is on Drive and MP4 is missing.
      * Installs Tamil fonts + Chromium libs + `npm ci` + `npx remotion bundle` ONCE per VM, then
        renders 2 episodes sequentially (`--concurrency=6`, both Intro & Outro proof stills) and uploads
        each finished 1080p MP4 directly from Colab -> Google Drive!
  - Stage C — Continuous Manifest & Website Catalog Sync:
      * Updates `gdrive_133_lotus_v4_manifest.json` with clickable Drive links and runs `export_133_chapters.py`.
  - Session Isolation: ALWAYS stops ONLY its own newly provisioned SID in `finally:`. NEVER touches
    pre-existing sessions from Book 10 or any other concurrent pipeline.
"""
from __future__ import annotations

import argparse
import base64
import concurrent.futures
import fcntl
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import threading
import time
from pathlib import Path

SITE_ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
SCRIPTS_DIR = SITE_ROOT / "scripts/thirukkural_classes"
CH_DIR = SITE_ROOT / "data/thirukkural_133_chapters"
INDEX_PATH = SITE_ROOT / "data/thirukkural_133_index.json"
PROJECT_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/Vedic_777_Books/online_classes/gkd_classroom_v4")

sys.path.insert(0, str(SCRIPTS_DIR))
import render_133_silent_videos_colab as r133

COLAB_BIN = "/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab"
ACCOUNTS_DIR = Path.home() / ".config/colab-cli/accounts"
RCLONE_CONF = Path.home() / ".config/rclone/rclone.conf"
HF_TOKEN_FILE = Path.home() / ".cache/huggingface/token"

GDRIVE_ADAPTER_TAR = "gdrive:GuruKulaDesam/Assets/OmniVoice_Lotus_LoRA/Lotus_Tamil_LoRA_Adapters.tar.gz"
GDRIVE_STEMS_DIR = "gdrive:GuruKulaDesam/Assets/tamil-daily-life"
GDRIVE_AUDIO_DIR = "gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio/Thirukkural_Lotus_Full_Episodes"
GDRIVE_VIDEO_DIR = "gdrive:GuruKulaDesam/VedicWisdomInstitute_Videos/Thirukkural_Lotus_Full_Episodes"
GDRIVE_BASE_BUNDLE = "gdrive:GuruKulaDesam/tmp_colab_bundles/gkd_classroom_v4_base.tar.gz"

LOCAL_VIDEO_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Videos/Thirukkural_Lotus_Full_Episodes")
MANIFEST_JSON = LOCAL_VIDEO_DIR / "gdrive_133_lotus_v4_manifest.json"
LOG_DIR = LOCAL_VIDEO_DIR / "factory_logs"

GPU_POOL = [
    ("sashanaga", ["--gpu t4 --high-mem", "--gpu l4", "--gpu t4"]),
    ("nagaraj957", ["--gpu t4 --high-mem", "--gpu l4", "--gpu t4"]),
    ("shishyan", ["--gpu t4 --high-mem", "--gpu l4", "--gpu t4"]),
    ("gurukuladesam", ["--gpu t4 --high-mem", "--gpu l4", "--gpu t4"]),
    ("karmicgenie", ["--gpu t4"]),
    ("lotusnaga", ["--gpu t4"]),
]
PAID_ACCOUNTS = ("sashanaga", "nagaraj957", "shishyan", "gurukuladesam")

SYNC_LOCK = threading.Lock()
DRIVE_STATE_LOCK = threading.Lock()


def ts() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def colab_env(acct: str) -> dict:
    env = os.environ.copy()
    env["GOOGLE_APPLICATION_CREDENTIALS"] = str(ACCOUNTS_DIR / f"{acct}_adc.json")
    return env


def colab_base(acct: str) -> list[str]:
    return [COLAB_BIN, "--auth", "adc", "--config", str(ACCOUNTS_DIR / f"{acct}_sessions.json")]


def list_sessions_info(acct: str) -> list[tuple[str, bool]]:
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


def list_drive_completed() -> tuple[set[int], set[int]]:
    """Return (audio_done_chs, video_done_chs) directly from Google Drive."""
    with DRIVE_STATE_LOCK:
        aud_files = set(subprocess.run(["rclone", "lsf", GDRIVE_AUDIO_DIR], capture_output=True, text=True, timeout=45).stdout.splitlines())
        vid_files = set(subprocess.run(["rclone", "lsf", GDRIVE_VIDEO_DIR], capture_output=True, text=True, timeout=45).stdout.splitlines())
    aud_done = set()
    for ch in range(1, 134):
        b = f"tk_ch{ch:03d}_lotus_v4_final"
        if f"{b}.mp3" in aud_files and f"{b}_timeline.json" in aud_files:
            aud_done.add(ch)
    vid_done = set()
    for ch in range(1, 134):
        b = f"tk_ch{ch:03d}_lotus_v4_final.mp4"
        if b in vid_files:
            vid_done.add(ch)
    return aud_done, vid_done


def provision_gpu(preferred_acct: str = "auto", wait_minutes: int = 30) -> tuple[str, str]:
    paid_set = set(PAID_ACCOUNTS)
    candidates = GPU_POOL if preferred_acct == "auto" else [p for p in GPU_POOL if p[0] == preferred_acct]
    deadline = time.time() + wait_minutes * 60
    while time.time() < deadline:
        free_accts = []
        for acct, allowed in candidates:
            sess = list_sessions_info(acct)
            has_gpu = any(g for _, g in sess)
            can_try = (not has_gpu) if (acct in paid_set) else (len(sess) == 0)
            if can_try:
                free_accts.append((acct, allowed, len(sess)))
        free_accts.sort(key=lambda x: (x[0] not in paid_set, x[2]))
        for acct, allowed, _ in free_accts:
            lock_path = f"/tmp/gkd_ov_gpu_provision_{acct}.lock"
            with open(lock_path, "w") as lf:
                try:
                    fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    continue
                try:
                    cur = list_sessions_info(acct)
                    if (acct in paid_set and any(g for _, g in cur)) or (acct not in paid_set and len(cur) > 0):
                        continue
                    before = {s for s, g in cur if g}
                    for tier_str in allowed:
                        t_out = 25 if "l4" in tier_str else 45
                        try:
                            r = subprocess.run(colab_base(acct) + ["new"] + tier_str.split(), env=colab_env(acct), capture_output=True, text=True, timeout=t_out)
                        except subprocess.TimeoutExpired:
                            after = {s for s, g in list_sessions_info(acct) if g}
                            new_s = list(after - before)
                            if new_s:
                                return acct, new_s[0]
                            continue
                        after = {s for s, g in list_sessions_info(acct) if g}
                        new_s = list(after - before)
                        if r.returncode == 0 and new_s:
                            return acct, new_s[0]
                finally:
                    fcntl.flock(lf, fcntl.LOCK_UN)
        time.sleep(15)
    raise RuntimeError("No Colab GPU slot became available")


def provision_highmem_cpu(wait_minutes: int = 30) -> tuple[str, str]:
    """Claim a High-RAM CPU slot on Paid accounts (up to 3 total sessions per paid account)."""
    deadline = time.time() + wait_minutes * 60
    while time.time() < deadline:
        cands = []
        for acct in PAID_ACCOUNTS:
            sess = list_sessions_info(acct)
            if len(sess) < 3:
                cands.append((acct, len(sess)))
        cands.sort(key=lambda x: x[1])
        for acct, _ in cands:
            lock_path = f"/tmp/gkd_tk_cpu_provision_{acct}.lock"
            with open(lock_path, "w") as lf:
                try:
                    fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    continue
                try:
                    cur = list_sessions_info(acct)
                    if len(cur) >= 3:
                        continue
                    before = {s for s, g in cur if not g}
                    try:
                        r = subprocess.run(colab_base(acct) + ["new", "--high-mem"], env=colab_env(acct), capture_output=True, text=True, timeout=45)
                    except subprocess.TimeoutExpired:
                        after = {s for s, g in list_sessions_info(acct) if not g}
                        new_s = list(after - before)
                        if new_s:
                            return acct, new_s[0]
                        continue
                    after = {s for s, g in list_sessions_info(acct) if not g}
                    new_s = list(after - before)
                    if r.returncode == 0 and new_s:
                        return acct, new_s[0]
                finally:
                    fcntl.flock(lf, fcntl.LOCK_UN)
        time.sleep(20)
    raise RuntimeError("No Colab High-RAM CPU slot became available")


def stage_base_remotion_bundle() -> None:
    """Upload the shared gkd_classroom_v4 base bundle ONCE to Google Drive (~18 MB)."""
    with tempfile.TemporaryDirectory(prefix="gkd_v4_base_") as tmp:
        bundle = Path(tmp) / "gkd_classroom_v4_base.tar.gz"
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
        subprocess.run(["rclone", "copyto", str(bundle), GDRIVE_BASE_BUNDLE], check=True)
        print(f"[{ts()}] Staged shared Remotion base bundle ({bundle.stat().st_size/1e6:.1f} MB) -> {GDRIVE_BASE_BUNDLE}", flush=True)


REMOTE_AUDIO_BATCH = r'''#!/usr/bin/env python3
import base64, gc, importlib, json, os, re, shutil, subprocess, sys, time
from pathlib import Path

RCLONE_B64 = "__RCLONE_B64__"
HF_TOKEN = "__HF_TOKEN__"
JOBS_B64 = "__JOBS_B64__"
GDRIVE_ADAPTER_TAR = "__GDRIVE_ADAPTER_TAR__"
GDRIVE_STEMS_DIR = "__GDRIVE_STEMS_DIR__"
GDRIVE_AUDIO_DIR = "__GDRIVE_AUDIO_DIR__"
TEMPO = 0.90
BASE_SPEED = 0.95
SR = 44100

WORK = Path("/content/lotus_batch_audio")
RCLONE_CONF = Path("/content/rclone_batch_aud.conf")

def ts(): return time.strftime("%H:%M:%S")
def sh(cmd, check=True):
    print(f"[{ts()}] $ {cmd}", flush=True)
    p = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
    for ln in p.stdout:
        sys.stdout.write(ln); sys.stdout.flush()
    rc = p.wait()
    if check and rc != 0:
        raise RuntimeError(f"rc={rc}: {cmd}")
    return rc

def main():
    t0 = time.time()
    WORK.mkdir(parents=True, exist_ok=True)
    RCLONE_CONF.write_bytes(base64.b64decode(RCLONE_B64))
    os.chmod(RCLONE_CONF, 0o600)
    if HF_TOKEN:
        os.environ["HF_TOKEN"] = HF_TOKEN
        hf_dir = Path.home() / ".cache/huggingface"
        hf_dir.mkdir(parents=True, exist_ok=True)
        (hf_dir / "token").write_text(HF_TOKEN)

    try:
        jobs = json.loads(base64.b64decode(JOBS_B64).decode("utf-8"))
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

        # Pull 231MB LoRA adapters ONCE + untouched 1.00x Thala Varalaru 4 stems ONCE!
        tar_local = WORK / "Lotus_Tamil_LoRA_Adapters.tar.gz"
        sh(f'rclone --config "{RCLONE_CONF}" copyto "{GDRIVE_ADAPTER_TAR}" "{tar_local}" -v')
        sh(f'tar -xzf "{tar_local}" -C "{WORK}"')
        tar_local.unlink(missing_ok=True)
        ad_dir = WORK / "Lotus_Tamil_LoRA_Adapters"
        card = json.loads((ad_dir / "lotus_voice_card.json").read_text(encoding="utf-8"))

        stems_local = WORK / "stems"
        stems_local.mkdir(parents=True, exist_ok=True)
        for fn in ("Intro.wav", "Interlude.wav", "Background.wav", "Outro.wav"):
            sh(f'rclone --config "{RCLONE_CONF}" copyto "{GDRIVE_STEMS_DIR}/{fn}" "{stems_local}/{fn}" -v')

        import numpy as np, soundfile as sf, librosa, torch, jiwer
        from transformers import pipeline as hf_pipeline
        from omnivoice.models.omnivoice import OmniVoice
        from omnivoice.utils.lora import load_lora_adapter

        def load_stem_44k(path, tag=None):
            tmp_s = WORK / f"stem_{tag or Path(path).stem}_44k.wav"
            sh(f'ffmpeg -y -v error -i "{path}" -ar {SR} -ac 2 -c:a pcm_s16le "{tmp_s}"')
            y_s, _ = sf.read(str(tmp_s), dtype="float32")
            tmp_s.unlink(missing_ok=True)
            return np.stack([y_s, y_s], axis=1) if y_s.ndim == 1 else y_s

        def fade_edges(y_s, fin_s=0.35, fout_s=0.9):
            y_out = y_s.copy()
            ni, no = min(len(y_out), int(fin_s * SR)), min(len(y_out), int(fout_s * SR))
            if ni > 0: y_out[:ni] *= np.linspace(0.0, 1.0, ni, dtype=np.float32)[:, None]
            if no > 0: y_out[-no:] *= np.linspace(1.0, 0.0, no, dtype=np.float32)[:, None]
            return y_out

        def match_rms(y_s, target_rms):
            return y_s * (target_rms / (float(np.sqrt(np.mean(y_s**2))) + 1e-8))

        y_intro = fade_edges(match_rms(load_stem_44k(stems_local / "Intro.wav"), 0.14), fin_s=0.25, fout_s=1.2)
        y_inter = fade_edges(match_rms(load_stem_44k(stems_local / "Interlude.wav"), 0.13), fin_s=0.45, fout_s=1.1)
        y_bg_one = match_rms(load_stem_44k(stems_local / "Background.wav"), 0.024)
        y_outro_fallback = fade_edges(match_rms(load_stem_44k(stems_local / "Outro.wav"), 0.15), fin_s=0.80, fout_s=2.5)

        cc_major = torch.cuda.get_device_capability(0)[0]
        dtype = torch.bfloat16 if (cc_major >= 8 and torch.cuda.is_bf16_supported()) else torch.float16
        print(f"[{ts()}] Loading OmniVoice + in-memory Stage1+Stage2 Lotus LoRA ({dtype}) for {len(jobs)} chapters...", flush=True)
        model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cuda:0", dtype=dtype, low_cpu_mem_usage=True)
        model = load_lora_adapter(model, str(ad_dir / "stage1_lora"), merge=True)
        model = load_lora_adapter(model, str(ad_dir / "stage2_polish_lora"), merge=True)
        model.eval()
        asr = hf_pipeline("automatic-speech-recognition", model="openai/whisper-small", dtype=torch.float16, device=0)

        # #4 Canonical Lotus pre-encoded ONCE for all chapters in this VM batch!
        ref_audio = str(ad_dir / card["canonical_ref_wav"])
        ref_text = card["canonical_ref_text"]
        voice_clone_prompt = model.create_voice_clone_prompt(ref_audio=ref_audio, ref_text=ref_text)
        print(f"[{ts()}] Warm VM ready ({time.time()-t0:.0f}s)! #4 VoiceClonePrompt locked.", flush=True)

        vocal_af = (
            f"atempo={TEMPO:.4f},highpass=f=60,"
            "equalizer=f=160:width_type=o:width=1.2:g=2.2,"
            "equalizer=f=480:width_type=o:width=1.2:g=-1.0,"
            "equalizer=f=3200:width_type=o:width=1.4:g=1.8,"
            "acompressor=threshold=-18dB:ratio=2.4:attack=15:release=140,alimiter=limit=0.92"
        )

        def parse_events(txt, max_chars=175):
            tokens = re.split(r"(\[PAUSE:[0-9.]+\]|\[INTERLUDE\]|\[OUTRO_SONG\])", txt)
            events, cur = [], ""
            def flush_cur(tp=0.45):
                nonlocal cur
                blk = cur.strip(); cur = ""
                if not blk: return
                sents = [s.strip() for s in re.split(r"(?<=[.!?।])\s+", blk) if s.strip()]
                for si, sent in enumerate(sents):
                    p = tp if si == len(sents) - 1 else 0.36
                    if len(sent) <= max_chars:
                        events.append(("SPEAK", sent, p))
                    else:
                        buf = ""
                        for sub in [x.strip() for x in re.split(r"(?<=,)\s+", sent) if x.strip()]:
                            if buf and len(buf) + len(sub) + 1 > max_chars:
                                events.append(("SPEAK", buf, 0.25)); buf = sub
                            else:
                                buf = (buf + " " + sub).strip()
                        if buf: events.append(("SPEAK", buf, p))
            for tok in tokens:
                t = tok.strip()
                if not t: continue
                mp = re.match(r"^\[PAUSE:([0-9.]+)\]$", t)
                if mp: flush_cur(float(mp.group(1)))
                elif t == "[INTERLUDE]": flush_cur(0.65); events.append(("INTERLUDE", "", 0.0))
                elif t == "[OUTRO_SONG]": flush_cur(0.85); events.append(("OUTRO_SONG", "", 0.0))
                else: cur += " " + t
            flush_cur(0.60)
            return events

        def norm_ta(s): return re.sub(r"[^\u0B80-\u0BFF0-9\s]", "", s or "").strip()

        def score_clip(wav_np, sr, ref_sent):
            rms = float(np.sqrt(np.mean(wav_np**2)) + 1e-8)
            if rms < 0.005 or len(wav_np) / sr < 0.6:
                return 0.0, ""
            win = int(0.25 * sr); static_w = 0
            for st in range(0, max(1, len(wav_np) - win), max(1, win // 2)):
                seg = wav_np[st:st+win]
                if len(seg) < win or float(np.sqrt(np.mean(seg**2))) < 0.03: continue
                zcr = float(np.mean(seg[:-1] * seg[1:] < 0))
                spec = np.abs(np.fft.rfft(seg))**2
                freqs = np.fft.rfftfreq(len(seg), 1.0 / sr)
                if zcr > 0.38 and (float(np.sum(spec[freqs > 4800])) / (float(np.sum(spec)) + 1e-12)) > 0.58:
                    static_w += 1
            y16 = librosa.resample(wav_np.astype(np.float32), orig_sr=sr, target_sr=16000)
            hyp = (asr({"array": y16, "sampling_rate": 16000}, generate_kwargs={"language": "tamil", "task": "transcribe"}).get("text") or "").strip()
            r_ta, h_ta = norm_ta(ref_sent), norm_ta(hyp)
            cer = jiwer.cer(r_ta, h_ta) if r_ta and h_ta else 1.0
            clarity = max(0.0, min(100.0, (1.0 - cer) * 100.0))
            if static_w > 0: clarity = max(0.0, clarity - 25.0 * static_w)
            return clarity, hyp

        for job in jobs:
            ch = int(job["ch"])
            out_base = f"tk_ch{ch:03d}_lotus_v4_final"
            ch_t0 = time.time()
            seg_dir = WORK / f"ch_{ch:03d}_segs"
            shutil.rmtree(seg_dir, ignore_errors=True)
            seg_dir.mkdir(parents=True, exist_ok=True)

            # Pull THIS chapter's actual produced Thirukkural Adhikaram song for the Outro (1.00x untouched!)
            ch_song_gdrive = job.get("outro_gdrive_audio", "")
            y_outro = y_outro_fallback
            outro_song_used = "Outro.wav (fallback)"
            if ch_song_gdrive:
                ext = Path(ch_song_gdrive).suffix or ".mp3"
                ch_song_local = WORK / f"ch_{ch:03d}_outro_song{ext}"
                rc_song = sh(f'rclone --config "{RCLONE_CONF}" copyto "{ch_song_gdrive}" "{ch_song_local}" -v', check=False)
                if rc_song == 0 and ch_song_local.exists() and ch_song_local.stat().st_size > 100_000:
                    y_outro = fade_edges(match_rms(load_stem_44k(ch_song_local, tag=f"ch{ch:03d}_outro"), 0.15), fin_s=0.80, fout_s=2.5)
                    outro_song_used = Path(ch_song_gdrive).name
                    print(f"[{ts()}] CH {ch:03d} Outro Song loaded: {outro_song_used} ({len(y_outro)/SR:.1f}s @ 1.00x)", flush=True)
                    ch_song_local.unlink(missing_ok=True)

            events = parse_events(job["script_ta"], max_chars=175)
            speak_total = sum(1 for e in events if e[0] == "SPEAK")
            print(f"\n[{ts()}] === CH {ch:03d}: {speak_total} segs ===", flush=True)

            qa_rows, rendered_events = [], []
            s_idx = 0
            for ev_kind, sent, pause_s in events:
                if ev_kind != "SPEAK":
                    rendered_events.append((ev_kind, None, 0.0, ""))
                    continue
                s_idx += 1
                best_sc, best_wav, best_hyp, best_take = -1.0, None, "", 1
                for take in range(1, 4):
                    torch.manual_seed(10000 * ch + 200 * s_idx + 89 * take)
                    audios = model.generate(
                        text=sent, language="ta", voice_clone_prompt=voice_clone_prompt,
                        speed=BASE_SPEED, num_step=32, guidance_scale=2.5,
                    )
                    a = audios[0]
                    if isinstance(a, torch.Tensor): a = a.detach().float().cpu().numpy()
                    a = a.squeeze().astype(np.float32)
                    a = a * (0.085 / (float(np.sqrt(np.mean(a * a))) + 1e-8))
                    pk = float(np.max(np.abs(a)) + 1e-8)
                    if pk > 0.92: a = a * (0.92 / pk)
                    sc, hyp = score_clip(a, 24000, sent)
                    if sc > best_sc:
                        best_sc, best_wav, best_hyp, best_take = sc, a, hyp, take
                    if sc >= 89.0: break

                raw_seg = seg_dir / f"s{s_idx:03d}_raw.wav"
                slow_seg = seg_dir / f"s{s_idx:03d}_slow.wav"
                sf.write(str(raw_seg), best_wav, 24000, subtype="PCM_16")
                subprocess.run(
                    ["ffmpeg", "-y", "-v", "error", "-i", str(raw_seg), "-af", vocal_af, "-ar", str(SR), "-ac", "2", "-c:a", "pcm_s16le", str(slow_seg)],
                    check=True,
                )
                slow_y, _ = sf.read(str(slow_seg), dtype="float32")
                if slow_y.ndim == 1: slow_y = np.stack([slow_y, slow_y], axis=1)
                eff_pause = max(0.25, min(1.8, pause_s / TEMPO))
                rendered_events.append(("SPEAK", slow_y, eff_pause, sent))
                qa_rows.append({"idx": s_idx, "text": sent, "clarity_pct": round(best_sc, 2), "take": best_take, "dur_90pct_s": round(len(slow_y)/SR, 3), "hyp": best_hyp[:140]})
                if s_idx == 1 or s_idx % 10 == 0 or s_idx == speak_total:
                    print(f"  [CH {ch:03d} {s_idx:02d}/{speak_total}] take={best_take} clarity={best_sc:5.1f}% | {sent[:50]}", flush=True)

            # Mix untouched 1.00x 4-stem studio music + 90%-speed isolated vocals
            timeline = {"events": [], "cues": [], "markers": {}}
            timeline["markers"]["intro_start"] = 0.0
            timeline["markers"]["intro_end"] = round(len(y_intro) / SR, 3)
            cur_smp = int((len(y_intro) / SR - 0.65) * SR)
            timeline["markers"]["speech_start"] = round(cur_smp / SR, 3)

            inter_idx, placed_speech, placed_inter, speech_regions = 0, [], [], []
            reg_start, outro_start_smp = cur_smp, None
            for ev_kind, slow_y, eff_pause, sent in rendered_events:
                if ev_kind == "SPEAK":
                    s0, s1 = cur_smp, cur_smp + len(slow_y)
                    placed_speech.append((s0, s1, slow_y))
                    timeline["cues"].append({"start": round(s0/SR, 3), "end": round(s1/SR, 3), "text": sent})
                    cur_smp = s1 + int(eff_pause * SR)
                elif ev_kind == "INTERLUDE":
                    speech_regions.append((reg_start, cur_smp))
                    inter_idx += 1
                    i0, i1 = cur_smp, cur_smp + len(y_inter)
                    placed_inter.append((i0, i1))
                    timeline["markers"][f"interlude_{inter_idx}_start"] = round(i0/SR, 3)
                    timeline["markers"][f"interlude_{inter_idx}_end"] = round(i1/SR, 3)
                    cur_smp = i1 - int(0.45 * SR); reg_start = cur_smp
                elif ev_kind == "OUTRO_SONG":
                    speech_regions.append((reg_start, cur_smp))
                    outro_start_smp = cur_smp
                    timeline["markers"]["outro_song_start"] = round(outro_start_smp/SR, 3)
                    cur_smp = outro_start_smp + len(y_outro)
                    timeline["markers"]["outro_song_end"] = round(cur_smp/SR, 3)

            if outro_start_smp is None:
                speech_regions.append((reg_start, cur_smp))
                outro_start_smp = cur_smp
                timeline["markers"]["outro_song_start"] = round(outro_start_smp/SR, 3)
                cur_smp = outro_start_smp + len(y_outro)
                timeline["markers"]["outro_song_end"] = round(cur_smp/SR, 3)

            mix = np.zeros((cur_smp + int(0.8 * SR), 2), dtype=np.float32)
            mix[:len(y_intro)] += y_intro
            for r0, r1 in speech_regions:
                rlen = max(0, r1 - r0)
                if rlen <= 0: continue
                reps = (rlen // len(y_bg_one)) + 2
                mix[r0:r1] += fade_edges(np.tile(y_bg_one, (reps, 1))[:rlen], fin_s=1.0, fout_s=1.2)
            for i0, i1 in placed_inter: mix[i0:i1] += y_inter
            for s0, s1, sy in placed_speech: mix[s0:s1] += sy
            mix[outro_start_smp:outro_start_smp + len(y_outro)] += y_outro

            pk = float(np.max(np.abs(mix)) + 1e-8)
            if pk > 0.94: mix = mix * (0.94 / pk)
            mix_wav = WORK / f"{out_base}_mix.wav"
            sf.write(str(mix_wav), mix, SR, subtype="PCM_16")
            del mix, placed_speech, rendered_events; gc.collect()

            final_mp3 = WORK / f"{out_base}.mp3"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(mix_wav), "-af", "alimiter=limit=0.94", "-ar", str(SR), "-ac", "2", "-c:a", "libmp3lame", "-b:a", "192k", str(final_mp3)], check=True)
            mix_wav.unlink(missing_ok=True)
            shutil.rmtree(seg_dir, ignore_errors=True)

            final_dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(final_mp3)], text=True).strip())
            timeline["total_duration_sec"] = round(final_dur, 3)
            timeline["outro_song_used"] = outro_song_used
            tl_json = WORK / f"{out_base}_timeline.json"
            tl_json.write_text(json.dumps(timeline, ensure_ascii=False, indent=2), encoding="utf-8")

            avg_c = sum(r["clarity_pct"] for r in qa_rows) / max(1, len(qa_rows))
            min_c = min(r["clarity_pct"] for r in qa_rows)
            qa_json = WORK / f"{out_base}_qa.json"
            qa_json.write_text(json.dumps({"basename": out_base, "mode": "ref", "tempo": TEMPO, "with_4stems": True, "outro_song_used": outro_song_used, "segments": len(qa_rows), "avg_clarity_pct": round(avg_c, 2), "min_clarity_pct": round(min_c, 2), "final_duration_sec": round(final_dur, 2), "markers": timeline["markers"], "rows": qa_rows}, ensure_ascii=False, indent=2), encoding="utf-8")

            for f_up in (final_mp3, qa_json, tl_json):
                sh(f'rclone --config "{RCLONE_CONF}" copy "{f_up}" "{GDRIVE_AUDIO_DIR}/" --drive-use-trash=false')
                f_up.unlink(missing_ok=True)
            print(f"[{ts()}] CHAPTER_AUDIO_DONE:{ch} clarity={avg_c:.2f}% dur={final_dur:.1f}s ({(time.time()-ch_t0)/60:.1f} min)", flush=True)
        print("LOTUS_BATCH_AUDIO_ALL_DONE", flush=True)
    finally:
        RCLONE_CONF.unlink(missing_ok=True)

if __name__ == "__main__":
    main()
'''


REMOTE_VIDEO_BATCH = r'''#!/usr/bin/env python3
import base64, json, os, shutil, subprocess, sys, time
from pathlib import Path
import numpy as np

RCLONE_B64 = "__RCLONE_B64__"
META_B64 = "__META_B64__"
GDRIVE_BASE_BUNDLE = "__GDRIVE_BASE_BUNDLE__"
GDRIVE_AUDIO_DIR = "__GDRIVE_AUDIO_DIR__"
GDRIVE_VIDEO_DIR = "__GDRIVE_VIDEO_DIR__"
GDRIVE_IMG_TAR = "__GDRIVE_IMG_TAR__"
FPS = 30

RC_CFG = Path("/content/rclone_batch_vid.conf")

def log(m): print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)
def sh(cmd, check=True):
    log("RUN: " + cmd)
    r = subprocess.run(cmd, shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if r.returncode != 0:
        log("FAIL: " + r.stdout[-1500:])
        if check: raise RuntimeError(cmd)
    return r.stdout

def compute_rms_30fps(mp3_path: Path):
    raw = subprocess.check_output(["ffmpeg", "-v", "error", "-i", str(mp3_path), "-ac", "1", "-ar", "24000", "-f", "f32le", "pipe:1"])
    pcm = np.frombuffer(raw, dtype=np.float32)
    sr = 24000
    audio_dur = len(pcm) / sr
    total_dur = audio_dur + 0.5
    n_frames = int(np.ceil(total_dur * FPS))
    hop = sr // FPS
    vals = [float(np.sqrt(np.mean(pcm[i*hop:min(len(pcm), (i+1)*hop)] ** 2))) for i in range(int(np.ceil(audio_dur * FPS)))]
    peak = max(1e-5, float(np.percentile(vals, 96))) if vals else 1.0
    rms_list = [0.0] * n_frames
    for i, r in enumerate(vals):
        if i < n_frames: rms_list[i] = round(min(1.0, r / peak), 3)
    return rms_list, audio_dur

def main():
    RC_CFG.write_bytes(base64.b64decode(RCLONE_B64))
    os.chmod(RC_CFG, 0o600)
    try:
        items = json.loads(base64.b64decode(META_B64).decode("utf-8"))
        sh("apt-get update -qq")
        sh("DEBIAN_FRONTEND=noninteractive apt-get install -y -qq rclone ffmpeg fonts-noto-core fonts-taml fonts-indic fonts-deva fonts-noto-cjk fonts-noto-hinted")
        sh("fc-cache -f -v && fc-list :lang=ta family | grep -i tamil")
        sh("DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxcomposite1 libxdamage1 libxrandr2 libgbm1 libpangocairo-1.0-0 libxshmfence1 libasound2t64 || DEBIAN_FRONTEND=noninteractive apt-get install -y -qq libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxcomposite1 libxdamage1 libxrandr2 libgbm1 libpangocairo-1.0-0 libxshmfence1 libasound2")
        node_v = sh("node -v || true", check=False).strip()
        if not node_v.startswith(("v20.", "v22.")):
            sh("curl -fsSL https://deb.nodesource.com/setup_20.x | bash - && apt-get install -y -qq nodejs")

        sh("rm -rf /content/proj /content/out_mp4 && mkdir -p /content/proj /content/out_mp4 /content/proj/public/media")
        sh(f'rclone --config "{RC_CFG}" copyto "{GDRIVE_BASE_BUNDLE}" /content/base.tar.gz -v')
        sh("tar -xzf /content/base.tar.gz -C /content/proj")
        sh(f'rclone --config "{RC_CFG}" copyto "{GDRIVE_IMG_TAR}" /content/imgs.tar.gz -v')
        sh("tar -xzf /content/imgs.tar.gz -C /content/proj/public/media")

        os.chdir("/content/proj")
        sh("npm ci --prefer-offline || npm install")
        sh("npx remotion bundle src/index.tsx --out-dir=/content/remotion_bundle")

        cpu_cnt = os.cpu_count() or 4
        conc = min(6, max(2, cpu_cnt))

        for it in items:
            ch = int(it["ch"])
            lid = f"tk_ch{ch:03d}_lotus_v4_final"
            mp3_local = Path(f"/content/proj/public/media/{lid}.mp3")
            tl_local = Path(f"/content/{lid}_timeline.json")
            sh(f'rclone --config "{RC_CFG}" copyto "{GDRIVE_AUDIO_DIR}/{lid}.mp3" "{mp3_local}" -v')
            sh(f'rclone --config "{RC_CFG}" copyto "{GDRIVE_AUDIO_DIR}/{lid}_timeline.json" "{tl_local}" -v')

            tl = json.loads(tl_local.read_text(encoding="utf-8"))
            rms30fps, audio_dur = compute_rms_30fps(mp3_local)
            total_dur = round(audio_dur + 0.5, 3)

            cues = []
            for qc in tl.get("cues", []):
                txt = (qc.get("text") or "").strip()
                s0, s1 = float(qc["start"]), float(qc["end"])
                if len(txt) <= 78:
                    cues.append({"start": round(s0, 3), "end": round(s1, 3), "text": txt})
                else:
                    words, chunks, buf = txt.split(), [], []
                    for w in words:
                        if buf and len(" ".join(buf + [w])) > 72:
                            chunks.append(" ".join(buf)); buf = [w]
                        else: buf.append(w)
                    if buf: chunks.append(" ".join(buf))
                    tot_c = sum(len(x) for x in chunks) or 1
                    cur_t = s0
                    for ci, ch_txt in enumerate(chunks):
                        dt = (s1 - s0) * (len(ch_txt) / tot_c)
                        e_t = s1 if ci == len(chunks) - 1 else cur_t + dt
                        cues.append({"start": round(cur_t, 3), "end": round(e_t, 3), "text": ch_txt})
                        cur_t = e_t

            mk = tl.get("markers", {})
            t_intro_end = float(mk.get("speech_start", 11.0)) + 16.0
            needles = it.get("kural_needles", [])
            for ci, qc in enumerate(tl.get("cues", [])):
                if ci >= 3 and any(nd in qc["text"] for nd in needles):
                    t_intro_end = float(qc["start"]); break
            t_story_start = float(mk.get("interlude_1_start", audio_dur * 0.22))
            t_moral_start = float(mk.get("interlude_2_start", audio_dur * 0.66))
            t_reflect_start = t_moral_start + 18.0
            for qc in tl.get("cues", []):
                if "குடும்பத்தோடு" in qc["text"]:
                    t_reflect_start = float(qc["start"]); break
            t_outro_start = float(mk.get("outro_song_start", audio_dur - 108.0))

            props = dict(it["props_base"])
            props["audioDurationSec"] = round(audio_dur, 3)
            props["totalDurationSec"] = total_dur
            props["segments"] = [
                {"kind": "intro", "moduleIdx": 0, "start": 0.0, "end": round(t_intro_end, 2)},
                {"kind": "verse", "moduleIdx": 1, "start": round(t_intro_end, 2), "end": round(t_story_start, 2)},
                {"kind": "story", "moduleIdx": 2, "start": round(t_story_start, 2), "end": round(t_moral_start, 2)},
                {"kind": "moral", "moduleIdx": 3, "start": round(t_moral_start, 2), "end": round(t_reflect_start, 2)},
                {"kind": "reflect", "moduleIdx": 4, "start": round(t_reflect_start, 2), "end": round(t_outro_start, 2)},
                {"kind": "outro_kurals", "moduleIdx": 5, "start": round(t_outro_start, 2), "end": round(total_dur, 2)},
            ]
            props["subCues"] = cues
            props["rms30fps"] = rms30fps

            pf = Path(f"/content/{lid}_props.json")
            pf.write_text(json.dumps(props, ensure_ascii=False), encoding="utf-8")

            # Re-bundle is NOT needed — Remotion reads public/media/* at runtime? No, staticFile() reads FROM bundle public/!
            # Copy the freshly fetched mp3 & chapter images into /content/remotion_bundle/public/media/ directly (~10ms)!
            b_media = Path("/content/remotion_bundle/public/media")
            b_media.mkdir(parents=True, exist_ok=True)
            shutil.copy2(mp3_local, b_media / mp3_local.name)
            for fn in os.listdir("/content/proj/public/media"):
                if fn.startswith(lid) and fn.endswith(".jpg"):
                    shutil.copy2(f"/content/proj/public/media/{fn}", b_media / fn)

            out_mp4 = f"/content/out_mp4/{lid}.mp4"
            p_intro = f"/content/out_mp4/proof_still_{lid}.png"
            p_outro = f"/content/out_mp4/proof_outro_{lid}.png"
            sh(f'npx remotion still /content/remotion_bundle GKD-Lesson-Classroom-v4 "{p_intro}" --props="{pf}" --frame=420 --gl=angle', check=False)
            outro_f = int((t_outro_start + 8.0) * 30)
            sh(f'npx remotion still /content/remotion_bundle GKD-Lesson-Classroom-v4 "{p_outro}" --props="{pf}" --frame={outro_f} --gl=angle', check=False)

            log(f"Rendering CH {ch:03d} ({total_dur:.1f}s, conc={conc})...")
            p = subprocess.Popen(
                f'npx remotion render /content/remotion_bundle GKD-Lesson-Classroom-v4 "{out_mp4}" --props="{pf}" --codec=h264 --crf=20 --pixel-format=yuv420p --concurrency={conc} --gl=angle',
                shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=1,
            )
            last_b = time.time()
            for ln in p.stdout:
                if any(k in ln for k in ("Rendered", "Encoded", "Error", "Failed")):
                    if time.time() - last_b >= 15 or "Error" in ln or "Failed" in ln:
                        print(f"[{time.strftime('%H:%M:%S')}] [{lid}] {ln.strip()}", flush=True)
                        last_b = time.time()
            rc = p.wait()
            if rc != 0 or not Path(out_mp4).exists():
                raise RuntimeError(f"Remotion failed CH {ch:03d} rc={rc}")

            sh(f'rclone --config "{RC_CFG}" copy "{out_mp4}" "{GDRIVE_VIDEO_DIR}/" --drive-use-trash=false -v')
            for pp in (p_intro, p_outro):
                if Path(pp).exists():
                    sh(f'rclone --config "{RC_CFG}" copy "{pp}" "{GDRIVE_VIDEO_DIR}/" --drive-use-trash=false')
                    Path(pp).unlink(missing_ok=True)
            Path(out_mp4).unlink(missing_ok=True)
            mp3_local.unlink(missing_ok=True)
            (b_media / f"{lid}.mp3").unlink(missing_ok=True)
            log(f"CHAPTER_VIDEO_DONE:{ch}")
        log("LOTUS_BATCH_VIDEO_ALL_DONE")
    finally:
        RC_CFG.unlink(missing_ok=True)

if __name__ == "__main__":
    main()
'''


def build_video_item_meta(ch: int, idx_by_ch: dict) -> tuple[dict, list[tuple[Path, str]]]:
    c = json.loads((CH_DIR / f"ch_{ch:03d}.json").read_text(encoding="utf-8"))
    lid = f"tk_ch{ch:03d}_lotus_v4_final"
    s1, fd = c["story_1"], c["four_d"]
    s2 = c.get("story_2")
    outro_kurals = [{"num": int(k["num"]), "ta": k["ta"], "meaningTa": k["meaning_ta"]} for k in c.get("outro_kurals", [])]
    verse_img, story1_img, story2_img, moral_img = r133.pick_chapter_images(ch, c["paal_ta"])

    needles = ["முதல் குறளில்", "குறளில் வள்ளுவர்", "குறளில்,", "குறளைக் கேளுங்கள்", "குறள் சொல்கிறது"]
    idx_ch = idx_by_ch.get(ch)
    if idx_ch:
        for kn in (c.get("featured_kurals_nums") or [])[:2]:
            ko = next((k for k in idx_ch["kurals"] if int(k["num"]) == int(kn)), None)
            if ko:
                ft = " ".join(ko["line1"].split()[:2])
                if len(ft) >= 5:
                    needles.append(ft)

    props_base = {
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
        "teacherNameTa": "ஆசிரியை தாமரை",
        "teacherRoleTa": "திருக்குறள் வகுப்பு • குரு குல தேசம்",
        "teacherAvatar": "images/teacher_lotus_ref2.jpg",
        "audioFile": f"media/{lid}.mp3",
        "silentVoiceoverMode": False,
        "audioStartsAtZero": True,
        "outroKurals": outro_kurals,
        "verseImage": f"media/{lid}_verse.jpg",
        "verseCaptionTa": f"அதிகாரம் {ch} • {c['adhikaram_ta']}",
        "storyImage": f"media/{lid}_story1.jpg",
        "storyCaptionTa": f"வேத வரலாறு • {s1['title_ta']}" if not s2 else f"பார்வை 1 • {s1['title_ta']}",
        "moralImage": f"media/{lid}_moral.jpg",
        "moralCaptionTa": "கடமை • கண்ணியம் • கட்டுப்பாடு • தெய்வீகம்",
        "introLeadSec": 3.0,
        "outroHoldSec": 2.5,
    }
    imgs = [
        (verse_img, f"{lid}_verse.jpg"),
        (story1_img, f"{lid}_story1.jpg"),
        (story2_img, f"{lid}_story2.jpg"),
        (moral_img, f"{lid}_moral.jpg"),
    ]
    return {"ch": ch, "kural_needles": needles, "props_base": props_base}, imgs


def run_audio_batch_on_gpu(chs: list[int], idx_by_ch: dict, preferred_acct: str = "auto") -> list[int]:
    """Synthesize a batch of chapters on ONE warm Colab GPU VM with each chapter's actual Adhikaram song as Outro."""
    jobs = []
    for ch in chs:
        d = json.loads((CH_DIR / f"ch_{ch:03d}.json").read_text(encoding="utf-8"))
        outro_gdrive = ((idx_by_ch.get(ch) or {}).get("song") or {}).get("gdrive_audio", "")
        jobs.append({"ch": ch, "script_ta": d["voiceover_script_ta"], "outro_gdrive_audio": outro_gdrive})
    rclone_b64 = base64.b64encode(RCLONE_CONF.read_bytes()).decode("ascii")
    hf_token = HF_TOKEN_FILE.read_text().strip() if HF_TOKEN_FILE.exists() else ""
    jobs_b64 = base64.b64encode(json.dumps(jobs, ensure_ascii=False).encode("utf-8")).decode("ascii")

    code = (
        REMOTE_AUDIO_BATCH
        .replace("__RCLONE_B64__", rclone_b64)
        .replace("__HF_TOKEN__", hf_token)
        .replace("__JOBS_B64__", jobs_b64)
        .replace("__GDRIVE_ADAPTER_TAR__", GDRIVE_ADAPTER_TAR)
        .replace("__GDRIVE_STEMS_DIR__", GDRIVE_STEMS_DIR)
        .replace("__GDRIVE_AUDIO_DIR__", GDRIVE_AUDIO_DIR)
    )
    acct, sid = provision_gpu(preferred_acct)
    log_path = LOG_DIR / f"audio_{chs[0]:03d}_{chs[-1]:03d}_{acct}_{sid}.log"
    print(f"[{ts()}] [AUDIO START] Ch {chs} on {acct}/{sid} -> {log_path.name}", flush=True)

    done_chs = []
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as tf, \
         tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as wf:
        tf.write(code); local_py = tf.name
        wf.write(
            "import subprocess, sys, time, threading\n"
            "t0 = time.time()\n"
            "p = subprocess.Popen([sys.executable, '-u', '/content/run_lotus_batch_audio.py'], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)\n"
            "last = [time.time()]\n"
            "def hb():\n"
            "    while p.poll() is None:\n"
            "        time.sleep(8)\n"
            "        if p.poll() is None and time.time() - last[0] >= 8:\n"
            "            print(f'[heartbeat {int(time.time()-t0)}s]', flush=True); last[0] = time.time()\n"
            "threading.Thread(target=hb, daemon=True).start()\n"
            "for ln in p.stdout:\n"
            "    last[0] = time.time(); sys.stdout.write(ln); sys.stdout.flush()\n"
            "rc = p.wait()\n"
            "if rc != 0: sys.exit(rc)\n"
        )
        wrapper_py = wf.name

    try:
        subprocess.run(colab_base(acct) + ["upload", "-s", sid, local_py, "/content/run_lotus_batch_audio.py"], env=colab_env(acct), check=True, timeout=60)
        time.sleep(4)
        with open(log_path, "a", encoding="utf-8") as lf:
            proc = subprocess.Popen(colab_base(acct) + ["exec", "-s", sid, "--timeout", "0", "-f", wrapper_py], env=colab_env(acct), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            for ln in proc.stdout:
                lf.write(ln); lf.flush()
                m = re.search(r"CHAPTER_AUDIO_DONE:(\d+)", ln)
                if m:
                    ch_d = int(m.group(1))
                    done_chs.append(ch_d)
                    print(f"[{ts()}] [AUDIO DONE] Ch {ch_d:03d} ({acct}/{sid})", flush=True)
                if "RuntimeError: Connection was lost." in ln:
                    proc.kill(); break
            proc.wait()
    except Exception as e:
        print(f"[{ts()}] [AUDIO WARN] Ch {chs} on {acct}/{sid}: {e}", flush=True)
    finally:
        subprocess.run(colab_base(acct) + ["stop", "-s", sid], env=colab_env(acct), check=False, timeout=30)
        for fp in (local_py, wrapper_py):
            try: os.unlink(fp)
            except Exception: pass
    return done_chs


def run_video_batch_on_highmem(chs: list[int], idx_by_ch: dict) -> list[int]:
    """Render a batch of 1080p episodes on ONE warm Paid High-RAM Colab VM."""
    items, all_imgs = [], []
    for ch in chs:
        meta, imgs = build_video_item_meta(ch, idx_by_ch)
        items.append(meta)
        all_imgs.extend(imgs)

    tag = f"imgs_{chs[0]:03d}_{chs[-1]:03d}_{int(time.time())}.tar.gz"
    gdrive_img_tar = f"gdrive:GuruKulaDesam/tmp_colab_bundles/{tag}"
    with tempfile.TemporaryDirectory(prefix="gkd_v4_imgs_") as tmp:
        tpath = Path(tmp) / tag
        with tarfile.open(tpath, "w:gz") as tf:
            for src_p, arc_n in all_imgs:
                sp = Path(src_p)
                if sp.exists():
                    tf.add(sp, arcname=arc_n)
        subprocess.run(["rclone", "copyto", str(tpath), gdrive_img_tar], check=True)

    rclone_b64 = base64.b64encode(RCLONE_CONF.read_bytes()).decode("ascii")
    meta_b64 = base64.b64encode(json.dumps(items, ensure_ascii=False).encode("utf-8")).decode("ascii")
    code = (
        REMOTE_VIDEO_BATCH
        .replace("__RCLONE_B64__", rclone_b64)
        .replace("__META_B64__", meta_b64)
        .replace("__GDRIVE_BASE_BUNDLE__", GDRIVE_BASE_BUNDLE)
        .replace("__GDRIVE_AUDIO_DIR__", GDRIVE_AUDIO_DIR)
        .replace("__GDRIVE_VIDEO_DIR__", GDRIVE_VIDEO_DIR)
        .replace("__GDRIVE_IMG_TAR__", gdrive_img_tar)
    )
    acct, sid = provision_highmem_cpu()
    log_path = LOG_DIR / f"video_{chs[0]:03d}_{chs[-1]:03d}_{acct}_{sid}.log"
    print(f"[{ts()}] [VIDEO START] Ch {chs} on {acct}/{sid} -> {log_path.name}", flush=True)

    done_chs = []
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as tf:
        tf.write(code); runner_py = tf.name

    try:
        time.sleep(4)
        with open(log_path, "a", encoding="utf-8") as lf:
            proc = subprocess.Popen(colab_base(acct) + ["exec", "-s", sid, "--timeout", "0", "-f", runner_py], env=colab_env(acct), stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
            for ln in proc.stdout:
                lf.write(ln); lf.flush()
                m = re.search(r"CHAPTER_VIDEO_DONE:(\d+)", ln)
                if m:
                    ch_d = int(m.group(1))
                    done_chs.append(ch_d)
                    print(f"[{ts()}] [VIDEO DONE] Ch {ch_d:03d} ({acct}/{sid})", flush=True)
                if "RuntimeError: Connection was lost." in ln:
                    proc.kill(); break
            proc.wait()
    except Exception as e:
        print(f"[{ts()}] [VIDEO WARN] Ch {chs} on {acct}/{sid}: {e}", flush=True)
    finally:
        subprocess.run(colab_base(acct) + ["stop", "-s", sid], env=colab_env(acct), check=False, timeout=30)
        subprocess.run(["rclone", "deletefile", gdrive_img_tar], check=False, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        try: os.unlink(runner_py)
        except Exception: pass
    return done_chs


def sync_manifest_and_site(push_git: bool = False) -> None:
    with SYNC_LOCK:
        LOCAL_VIDEO_DIR.mkdir(parents=True, exist_ok=True)
        man = json.loads(MANIFEST_JSON.read_text(encoding="utf-8")) if MANIFEST_JSON.exists() else {}
        aud_done, vid_done = list_drive_completed()
        changed = False
        for ch in sorted(aud_done | vid_done):
            k = f"{ch:03d}"
            entry = man.get(k, {})
            b = f"tk_ch{ch:03d}_lotus_v4_final"
            if ch in aud_done and not entry.get("audio_mp3_url"):
                url = subprocess.run(["rclone", "link", f"{GDRIVE_AUDIO_DIR}/{b}.mp3"], capture_output=True, text=True).stdout.strip()
                if url:
                    entry["audio_mp3_url"] = url
                    changed = True
            if ch in vid_done and not entry.get("video_mp4_url"):
                url = subprocess.run(["rclone", "link", f"{GDRIVE_VIDEO_DIR}/{b}.mp4"], capture_output=True, text=True).stdout.strip()
                if url:
                    entry["video_mp4_url"] = url
                    m = re.search(r"id=([^&]+)", url)
                    if m:
                        entry["video_embed_url"] = f"https://drive.google.com/file/d/{m.group(1)}/preview"
                    entry["status"] = "ready"
                    changed = True
            if entry:
                if "status" not in entry:
                    entry["status"] = "audio_ready"
                man[k] = entry
        if changed or not MANIFEST_JSON.exists():
            MANIFEST_JSON.write_text(json.dumps(man, ensure_ascii=False, indent=2), encoding="utf-8")
            subprocess.run(["python3", str(SCRIPTS_DIR / "export_133_chapters.py")], check=False)
            print(f"[{ts()}] [SYNC] Manifest updated: {len(aud_done)}/133 audio, {len(vid_done)}/133 1080p video ready!", flush=True)
            if push_git:
                subprocess.run(["git", "-C", str(SITE_ROOT), "add", "data/thirukkural_133_master.json"], check=False)
                if subprocess.run(["git", "-C", str(SITE_ROOT), "diff", "--cached", "--quiet"]).returncode != 0:
                    subprocess.run(["git", "-C", str(SITE_ROOT), "commit", "-q", "-m", f"Sync Thirukkural Lotus #4 episodes ({len(vid_done)}/133 videos, {len(aud_done)}/133 audio)"], check=False)
                    subprocess.run(["git", "-C", str(SITE_ROOT), "push", "origin", "main"], check=False)


def main():
    ap = argparse.ArgumentParser(description="Autonomous 7-Account Colab Factory for ALL 133 Thirukkural Episodes (#4 Lotus + 4-Stem + 1080p)")
    ap.add_argument("--start", type=int, default=1)
    ap.add_argument("--end", type=int, default=133)
    ap.add_argument("--phase", choices=["all", "audio", "video", "sync"], default="all")
    ap.add_argument("--audio-workers", type=int, default=5)
    ap.add_argument("--audio-batch-size", type=int, default=6)
    ap.add_argument("--video-workers", type=int, default=6)
    ap.add_argument("--video-batch-size", type=int, default=2)
    ap.add_argument("--push-git", action="store_true", default=False)
    args = ap.parse_args()

    LOG_DIR.mkdir(parents=True, exist_ok=True)
    if args.phase == "sync":
        sync_manifest_and_site(push_git=args.push_git)
        return

    idx_data = json.loads(INDEX_PATH.read_text(encoding="utf-8"))
    idx_by_ch = {int(c["ch"]): c for c in idx_data["chapters"]}

    if args.phase in ("all", "video"):
        stage_base_remotion_bundle()

    target_chs = list(range(args.start, args.end + 1))
    in_flight_aud: set[int] = set()
    in_flight_vid: set[int] = set()
    state_lock = threading.Lock()
    stop_event = threading.Event()

    def audio_dispatcher(pool: concurrent.futures.ThreadPoolExecutor):
        futs: dict[concurrent.futures.Future, list[int]] = {}
        while not stop_event.is_set():
            # Reap completed futures
            done_f = [f for f in list(futs) if f.done()]
            for f in done_f:
                chs = futs.pop(f)
                try:
                    f.result()
                except Exception as e:
                    print(f"[{ts()}] [AUDIO ERR] {chs}: {e}", flush=True)
                with state_lock:
                    for c in chs: in_flight_aud.discard(c)
                sync_manifest_and_site(push_git=args.push_git)

            aud_done, _ = list_drive_completed()
            with state_lock:
                rem = [c for c in target_chs if c not in aud_done and c not in in_flight_aud]
            if not rem and not futs:
                print(f"[{ts()}] [AUDIO POOL] ALL {len(target_chs)} chapters audio complete!", flush=True)
                break
            while rem and len(futs) < args.audio_workers:
                batch = rem[:args.audio_batch_size]
                rem = rem[args.audio_batch_size:]
                with state_lock:
                    in_flight_aud.update(batch)
                f = pool.submit(run_audio_batch_on_gpu, batch, idx_by_ch, "auto")
                futs[f] = batch
                time.sleep(8)
            time.sleep(20)

    def video_dispatcher(pool: concurrent.futures.ThreadPoolExecutor):
        futs: dict[concurrent.futures.Future, list[int]] = {}
        while not stop_event.is_set():
            done_f = [f for f in list(futs) if f.done()]
            for f in done_f:
                chs = futs.pop(f)
                try:
                    f.result()
                except Exception as e:
                    print(f"[{ts()}] [VIDEO ERR] {chs}: {e}", flush=True)
                with state_lock:
                    for c in chs: in_flight_vid.discard(c)
                sync_manifest_and_site(push_git=args.push_git)

            aud_done, vid_done = list_drive_completed()
            with state_lock:
                ready_for_vid = [c for c in target_chs if c in aud_done and c not in vid_done and c not in in_flight_vid]
                all_vid_done = all(c in vid_done for c in target_chs)
            if all_vid_done and not futs:
                print(f"[{ts()}] [VIDEO POOL] ALL {len(target_chs)} chapters 1080p video complete!", flush=True)
                break
            while ready_for_vid and len(futs) < args.video_workers:
                batch = ready_for_vid[:args.video_batch_size]
                ready_for_vid = ready_for_vid[args.video_batch_size:]
                with state_lock:
                    in_flight_vid.update(batch)
                f = pool.submit(run_video_batch_on_highmem, batch, idx_by_ch)
                futs[f] = batch
                time.sleep(10)
            time.sleep(25)

    aud_pool = concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.audio_workers))
    vid_pool = concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.video_workers))
    threads = []
    if args.phase in ("all", "audio"):
        t_a = threading.Thread(target=audio_dispatcher, args=(aud_pool,), daemon=False)
        t_a.start(); threads.append(t_a)
    if args.phase in ("all", "video"):
        t_v = threading.Thread(target=video_dispatcher, args=(vid_pool,), daemon=False)
        t_v.start(); threads.append(t_v)

    for t in threads:
        t.join()
    aud_pool.shutdown(wait=True)
    vid_pool.shutdown(wait=True)
    sync_manifest_and_site(push_git=args.push_git)
    print(f"[{ts()}] === 133-EPISODE LOTUS #4 FACTORY COMPLETE ===", flush=True)


if __name__ == "__main__":
    main()
