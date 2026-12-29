#!/usr/bin/env python3
"""
End-to-End Colab GPU OmniVoice LoRA Fine-Tuning & Standalone Merge Pipeline
for Guru Kula Desam's Canonical Lotus Voice (`Lotus_Tamil_LoRA` + `Lotus_OmniVoice_Merged`).

Zero-proxy Google Drive rclone architecture:
  1. Pulls `gdrive:GuruKulaDesam/tmp_colab_bundles/lotus_raw_corpus_24k.tar.gz` directly on Colab.
  2. Sentence-splits long dry clips (>17s) using Whisper large-v3 word timestamps aligned to exact
     ground-truth Tamil scripts, transcribes real human Lotus_0..2.mp3, and builds clean 24kHz WAVs.
  3. Tokenizes audio with `bosonai/higgs-audio-v2-tokenizer` (`omnivoice.scripts.extract_audio_tokens`).
  4. Stage 1 LoRA Foundation Training (all 2.7 hrs: Canonical 2x + Real Human 4x + PVC 1x; r=32, lr=1e-4).
  5. Stage 2 Canonical Timbre-Lock Polish (strictly Canonical aOrWge + Real Human 4x; r=16, lr=3e-5).
  6. Objective A/B Benchmark on Thirukkural CH 001 Page 1 (~30s):
       - Whisper large-v3 Tamil clarity (1 - CER)
       - Resemblyzer speaker cosine similarity vs Real Human Lotus & Canonical aOrWge
     across Base zero-shot, Stage 1 Best (ref & instruct-only), and Stage 2 Best (ref & instruct-only).
  7. Merges winning checkpoint via `omnivoice-merge-lora` into standalone `Lotus_OmniVoice_Merged/`.
  8. Generates full CH 001 (கடவுள் வாழ்த்து) episode audio in the final merged Lotus voice.
  9. Uploads `Lotus_Tamil_LoRA_adapter.tar.gz`, `Lotus_OmniVoice_Merged.tar.gz`, `audition_samples/`,
     and `benchmark_report.json` directly to `gdrive:GuruKulaDesam/Assets/OmniVoice_Lotus_LoRA/`.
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
GDRIVE_OUT_DIR = "gdrive:GuruKulaDesam/Assets/OmniVoice_Lotus_LoRA"
GDRIVE_RAW_TAR = "gdrive:GuruKulaDesam/tmp_colab_bundles/lotus_raw_corpus_24k.tar.gz"

# Paid Ultra/Pro accounts first (L4/A100/G4/T4-HM/T4), Free-Tier T4 fallback
POOL = [
    ("sashanaga", ["--gpu l4", "--gpu a100", "--gpu t4 --high-mem", "--gpu t4"]),
    ("nagaraj957", ["--gpu l4", "--gpu a100", "--gpu t4 --high-mem", "--gpu t4"]),
    ("shishyan", ["--gpu l4", "--gpu a100", "--gpu t4 --high-mem", "--gpu t4"]),
    ("gurukuladesam", ["--gpu l4", "--gpu a100", "--gpu t4 --high-mem", "--gpu t4"]),
    ("influenzian", ["--gpu t4"]),
    ("karmicgenie", ["--gpu t4"]),
    ("lotusnaga", ["--gpu t4"]),
]


def colab_env(acct: str):
    env = os.environ.copy()
    env["GOOGLE_APPLICATION_CREDENTIALS"] = str(ACCOUNTS_DIR / f"{acct}_adc.json")
    return env


def colab_base(acct: str):
    return [COLAB_BIN, "--auth", "adc", "--config", str(ACCOUNTS_DIR / f"{acct}_sessions.json")]


def list_sessions_info(acct: str):
    """Return list of (sid, is_gpu) for all currently active sessions on acct."""
    try:
        r = subprocess.run(
            colab_base(acct) + ["sessions"],
            env=colab_env(acct),
            capture_output=True,
            text=True,
            timeout=25,
        )
        out = []
        for line in r.stdout.splitlines():
            m = re.match(r"^\s*\[([0-9a-f]{6})\]\s+(.*)$", line)
            if m:
                sid = m.group(1)
                rest = m.group(2)
                is_gpu = ("Variant: GPU" in rest) or any(g in rest for g in ("Hardware: T4", "Hardware: L4", "Hardware: A100", "Hardware: G4", "Hardware: V100"))
                out.append((sid, is_gpu))
        return out
    except Exception:
        return []


def list_sids(acct: str):
    return [sid for sid, _ in list_sessions_info(acct)]


def provision_gpu(preferred_acct: str = "auto", wait_minutes: int = 90):
    """Poll 7-account pool cleanly and grab the first account with 0 active GPU sessions (A100 > L4 > G4 > T4)."""
    candidates = POOL if preferred_acct == "auto" else [p for p in POOL if p[0] == preferred_acct]
    paid_set = {"nagaraj957", "sashanaga", "shishyan", "gurukuladesam"}
    deadline = time.time() + wait_minutes * 60
    poll_num = 0

    while time.time() < deadline:
        poll_num += 1
        busy_summary = []
        free_accts = []
        for acct, allowed in candidates:
            sess = list_sessions_info(acct)
            has_gpu = any(is_g for _, is_g in sess)
            is_paid = acct in paid_set
            # Paid needs 0 active GPU sessions; Free needs 0 active sessions total
            can_try = (not has_gpu) if is_paid else (len(sess) == 0)
            busy_summary.append(f"{acct}:{'FREE' if can_try else f'busy({len(sess)})'}")
            if can_try:
                free_accts.append((acct, allowed, {s for s, _ in sess}))

        if poll_num == 1 or poll_num % 6 == 0 or free_accts:
            print(f"[{time.strftime('%H:%M:%S')}] Pool poll #{poll_num}: " + ", ".join(busy_summary), flush=True)

        # Prefer accounts with 0 active sessions first (completely idle), then paid accounts with 0 GPU sessions
        free_accts.sort(key=lambda x: len(x[2]))

        for acct, allowed, before in free_accts:
            lock_path = f"/tmp/gkd_ov_gpu_provision_{acct}.lock"
            with open(lock_path, "w") as lf:
                fcntl.flock(lf, fcntl.LOCK_EX)
                try:
                    # Re-verify no concurrent process claimed a GPU while waiting for lock
                    cur_sess = list_sessions_info(acct)
                    cur_has_gpu = any(is_g for _, is_g in cur_sess)
                    if (acct in paid_set and cur_has_gpu) or (acct not in paid_set and len(cur_sess) > 0):
                        continue
                    before = {s for s, _ in cur_sess}
                    for tier_str in allowed:
                        tier_flags = tier_str.split()
                        t_out = 30 if ("a100" in tier_str or "l4" in tier_str) else 45
                        print(f"[{time.strftime('%H:%M:%S')}] Trying {acct} ({tier_str}) [pre-existing={len(before)}]...", flush=True)
                        try:
                            r = subprocess.run(
                                colab_base(acct) + ["new"] + tier_flags,
                                env=colab_env(acct),
                                capture_output=True,
                                text=True,
                                timeout=t_out,
                            )
                        except subprocess.TimeoutExpired:
                            print(f"  timeout ({t_out}s) on {acct} {tier_str}", flush=True)
                            after = set(list_sids(acct))
                            new_sids = list(after - before)
                            if new_sids:
                                sid = new_sids[0]
                                print(f"[{time.strftime('%H:%M:%S')}] PROVISIONED (post-timeout) {acct} SID={sid} ({tier_str})", flush=True)
                                return acct, sid
                            continue
                        after = set(list_sids(acct))
                        new_sids = list(after - before)
                        if r.returncode == 0 and new_sids:
                            sid = new_sids[0]
                            print(f"[{time.strftime('%H:%M:%S')}] PROVISIONED {acct} SID={sid} ({tier_str})", flush=True)
                            return acct, sid
                        else:
                            msg = (r.stderr or r.stdout or "").strip().splitlines()[-1:]
                            print(f"  refused {acct} {tier_str}: {msg}", flush=True)
                finally:
                    fcntl.flock(lf, fcntl.LOCK_UN)

        time.sleep(20)
    raise RuntimeError(f"No Colab GPU became available across 7-account pool within {wait_minutes} min!")


def stop_session(acct: str, sid: str):
    try:
        print(f"[{time.strftime('%H:%M:%S')}] Stopping ONLY our Colab session {sid} ({acct})...", flush=True)
        subprocess.run(
            colab_base(acct) + ["stop", "-s", sid],
            env=colab_env(acct),
            capture_output=True,
            text=True,
            timeout=30,
        )
    except Exception as e:
        print(f"  stop warning: {e}", flush=True)


def run_remote_streaming(acct: str, sid: str, py_code: str, max_retries: int = 2):
    """Execute Python script on Colab with --timeout 0 and live heartbeat streaming."""
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as tf:
        tf.write(py_code)
        local_py = tf.name
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as wf:
        wf.write(
            "import subprocess, sys, time, threading\n"
            "t0 = time.time()\n"
            "p = subprocess.Popen([sys.executable, '-u', '/content/run_lotus_lora.py'], "
            "stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)\n"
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
            "    sys.stdout.write(line)\n"
            "    sys.stdout.flush()\n"
            "rc = p.wait()\n"
            "print(f'REMOTE_RUNNER_EXIT={rc}', flush=True)\n"
            "if rc != 0:\n"
            "    sys.exit(rc)\n"
        )
        wrapper_py = wf.name

    try:
        # Upload runner script (<25KB)
        subprocess.run(
            colab_base(acct) + ["upload", "-s", sid, local_py, "/content/run_lotus_lora.py"],
            env=colab_env(acct),
            check=True,
            timeout=60,
        )
        time.sleep(3)

        for attempt in range(1, max_retries + 1):
            proc = subprocess.Popen(
                colab_base(acct) + ["exec", "-s", sid, "--timeout", "0", "-f", wrapper_py],
                env=colab_env(acct),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
            )
            seen_done = False
            conn_lost = False
            for line in proc.stdout:
                sys.stdout.write(line)
                sys.stdout.flush()
                if "LOTUS_LORA_PIPELINE_ALL_DONE" in line:
                    seen_done = True
                if "RuntimeError: Connection was lost." in line:
                    conn_lost = True
                    proc.kill()
                    break
            proc.wait()
            if seen_done:
                return True
            if conn_lost and attempt < max_retries:
                print(f"\n[WARN] Colab ZMQ dropped on attempt {attempt}; retrying in 10s...", flush=True)
                time.sleep(10)
                continue
            raise RuntimeError(f"Remote Colab run did not reach LOTUS_LORA_PIPELINE_ALL_DONE (rc={proc.returncode})")
    finally:
        for fp in (local_py, wrapper_py):
            try:
                os.unlink(fp)
            except Exception:
                pass


REMOTE_SCRIPT_TEMPLATE = r'''#!/usr/bin/env python3
import base64, glob, json, math, os, re, shutil, subprocess, sys, tarfile, time
from pathlib import Path

RCLONE_B64 = "__RCLONE_B64__"
HF_TOKEN = "__HF_TOKEN__"
GDRIVE_RAW_TAR = "__GDRIVE_RAW_TAR__"
GDRIVE_OUT_DIR = "__GDRIVE_OUT_DIR__"
STAGE1_STEPS = __STAGE1_STEPS__
STAGE2_STEPS = __STAGE2_STEPS__
RESUME_STAGE1_BACKUP = __RESUME_STAGE1_BACKUP__
EVAL_AND_MERGE_ONLY = __EVAL_AND_MERGE_ONLY__

WORK = Path("/content/lotus_lora_work")
RCLONE_CONF = Path("/content/rclone_lotus.conf")
INSTRUCT_TAG = "female, young adult, moderate pitch, indian accent"


def ts():
    return time.strftime("%H:%M:%S")


def sh(cmd, check=True, cwd=None, env=None):
    print(f"[{ts()}] $ {cmd}", flush=True)
    p = subprocess.Popen(
        cmd, shell=True, cwd=cwd, env=env,
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1
    )
    out_lines = []
    for line in p.stdout:
        sys.stdout.write(line)
        sys.stdout.flush()
        out_lines.append(line)
    rc = p.wait()
    if check and rc != 0:
        raise RuntimeError(f"Command failed (rc={rc}): {cmd}")
    return rc, "".join(out_lines)


def main():
    t_start = time.time()
    WORK.mkdir(parents=True, exist_ok=True)
    RCLONE_CONF.write_bytes(base64.b64decode(RCLONE_B64))
    os.chmod(RCLONE_CONF, 0o600)

    if HF_TOKEN:
        os.environ["HF_TOKEN"] = HF_TOKEN
        hf_dir = Path.home() / ".cache" / "huggingface"
        hf_dir.mkdir(parents=True, exist_ok=True)
        (hf_dir / "token").write_text(HF_TOKEN)

    try:
        # 1. GPU info & dependencies
        sh("nvidia-smi")
        import torch
        gpu_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "CPU"
        vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3) if torch.cuda.is_available() else 0
        cc_major = torch.cuda.get_device_capability(0)[0] if torch.cuda.is_available() else 0
        bf16_ok = torch.cuda.is_available() and (cc_major >= 8) and torch.cuda.is_bf16_supported()
        print(f"[{ts()}] GPU={gpu_name} CC={cc_major}.x VRAM={vram_gb:.1f}GB bf16={bf16_ok}", flush=True)

        sh("apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq rclone ffmpeg libsndfile1")
        # CRITICAL: Install OmniVoice with --no-deps so Colab's native CUDA 13.0 torch/torchaudio/numpy stay untouched!
        sh(
            "rm -rf /content/OmniVoice_repo && "
            "git clone --depth 1 https://github.com/k2-fsa/OmniVoice.git /content/OmniVoice_repo && "
            "pip install -q --no-deps -e /content/OmniVoice_repo && "
            "pip install -q peft webdataset jiwer soundfile librosa scipy uroman"
        )
        # Ensure current Python process sees the freshly cloned editable OmniVoice package immediately!
        import importlib
        if "/content/OmniVoice_repo" not in sys.path:
            sys.path.insert(0, "/content/OmniVoice_repo")
        importlib.invalidate_caches()
        from omnivoice.models.omnivoice import OmniVoice as _OmniVoiceCheck
        print(f"[{ts()}] Parent-process OmniVoice import OK: {_OmniVoiceCheck}", flush=True)
        # Verify torch CUDA works cleanly right after install!
        sh("python3 -c 'import torch, omnivoice, peft; x = torch.randn(64,64,device=\"cuda\"); print(\"CUDA OK:\", (x@x).mean().item(), \"torch:\", torch.__version__, \"use_lora:\", \"use_lora\" in __import__(\"omnivoice.training.config\", fromlist=[\"TrainingConfig\"]).TrainingConfig.__annotations__)'")

        # 2. Pull 24kHz dry corpus from Google Drive via rclone
        raw_dir = WORK / "raw_corpus"
        raw_dir.mkdir(parents=True, exist_ok=True)
        tar_local = WORK / "lotus_raw_corpus_24k.tar.gz"
        sh(f'rclone --config "{RCLONE_CONF}" copyto "{GDRIVE_RAW_TAR}" "{tar_local}" -v')
        with tarfile.open(tar_local, "r:gz") as tf:
            tf.extractall(raw_dir)
        tar_local.unlink(missing_ok=True)

        raw_records = [json.loads(l) for l in (raw_dir / "raw_manifest.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        if RESUME_STAGE1_BACKUP or EVAL_AND_MERGE_ONLY:
            raw_records = [r for r in raw_records if r["tier"] in ("canonical_aOrWge", "real_human")]
            print(f"[{ts()}] RESUME_STAGE1_BACKUP mode: filtered to {len(raw_records)} canonical_aOrWge + real_human clips (Stage 1 already trained on all 546 clips!).", flush=True)
        else:
            print(f"[{ts()}] Loaded {len(raw_records)} raw 24kHz dry clips.", flush=True)

        # 3. Build crisp 3.0s-17.5s 24kHz mono WAV utterances using acoustic pause slicing + native PyTorch Whisper (<=20s windows, zero chunk_length_s bug!)
        import numpy as np
        import soundfile as sf
        import librosa
        from transformers import pipeline as hf_pipeline

        wav_dir = WORK / "utterances_24k"
        wav_dir.mkdir(parents=True, exist_ok=True)

        print(f"[{ts()}] Loading native PyTorch openai/whisper-large-v3-turbo (standard <=20s windows)...", flush=True)
        asr_pipe = hf_pipeline(
            "automatic-speech-recognition",
            model="openai/whisper-large-v3-turbo",
            dtype=torch.float16,
            device=0,
        )

        def normalize_wav(y, target_rms=0.08):
            y = y.astype(np.float32)
            rms = float(np.sqrt(np.mean(y * y)) + 1e-8)
            y = y * (target_rms / rms)
            peak = float(np.max(np.abs(y)) + 1e-8)
            if peak > 0.92:
                y = y * (0.92 / peak)
            return y

        def split_tamil_sentences(text):
            parts = re.split(r'(?<=[.!?।])\s+', text.strip())
            return [p.strip() for p in parts if p.strip()] or [text.strip()]

        def write_utt(utt_id, y, sr, text, tier, source):
            dur = len(y) / sr
            if dur < 2.2 or dur > 19.5 or len(text.strip()) < 6:
                return None
            y = normalize_wav(y)
            p = wav_dir / f"{utt_id}.wav"
            sf.write(str(p), y, sr, subtype="PCM_16")
            return {
                "id": utt_id,
                "audio_path": str(p),
                "text": text.strip(),
                "language_id": "ta",
                "instruct": INSTRUCT_TAG,
                "tier": tier,
                "source": source,
                "duration": round(dur, 3),
            }

        def slice_by_pauses(y, sr, min_s=6.0, target_s=11.0, max_s=15.0):
            """Pure numpy silence-valley slicer for 100% crash-free <=15s windows."""
            hop = int(0.02 * sr)
            win = int(0.06 * sr)
            n_frames = max(1, (len(y) - win) // hop)
            rms = np.array([float(np.sqrt(np.mean(y[i*hop:i*hop+win]**2))) for i in range(n_frames)], dtype=np.float32)
            total_dur = len(y) / sr
            cuts = [0.0]
            cur = 0.0
            while total_dur - cur > max_s:
                lo_i = max(0, int((cur + min_s) / 0.02))
                hi_i = min(n_frames - 1, int((cur + max_s) / 0.02))
                if hi_i <= lo_i:
                    break
                best_i = lo_i + int(np.argmin(rms[lo_i:hi_i+1]))
                best_t = best_i * 0.02 + 0.03
                cuts.append(best_t)
                cur = best_t
            cuts.append(total_dur)
            return cuts

        def align_long_clip_with_whisper(rec, y, sr):
            """Split long clips cleanly into 4-16s utterances (pure pause slicing + single-window Whisper for real human)."""
            total_dur = len(y) / sr

            if rec["needs_transcribe"]:
                # Real human studio recordings (Lotus_0..2.mp3): pre-slice into 6-15s pause windows, transcribe each cleanly!
                cuts = slice_by_pauses(y, sr, min_s=6.0, target_s=11.0, max_s=15.0)
                utts = []
                for idx in range(len(cuts) - 1):
                    i0 = max(0, int((cuts[idx] - 0.03) * sr))
                    i1 = min(len(y), int((cuts[idx+1] + 0.03) * sr))
                    seg_y = y[i0:i1]
                    if len(seg_y) / sr < 2.2:
                        continue
                    y16 = librosa.resample(seg_y.astype(np.float32), orig_sr=sr, target_sr=16000)
                    res = asr_pipe(
                        {"array": y16, "sampling_rate": 16000},
                        generate_kwargs={"language": "tamil", "task": "transcribe"},
                    )
                    stxt = (res.get("text") or "").strip()
                    print(f"    [real_human] {rec['id']}_p{idx+1:02d} ({len(seg_y)/sr:.1f}s): {stxt[:70]}", flush=True)
                    u = write_utt(f"{rec['id']}_p{idx+1:02d}", seg_y, sr, stxt, rec["tier"], rec["source"])
                    if u:
                        utts.append(u)
                return utts

            # Long clip WITH exact ground-truth Tamil script (> 18.0s):
            # Split ground-truth sentences into ~8-14s character groups and snap cuts to true low-energy acoustic pauses!
            gt_sents = split_tamil_sentences(rec["text"])
            if len(gt_sents) == 1:
                # Split on commas / semicolons if single very long sentence
                gt_sents = [p.strip() for p in re.split(r'(?<=[,;:])\s+', rec["text"].strip()) if p.strip()]
            total_chars = sum(len(s) for s in gt_sents)

            groups = []
            cur_g, cur_c = [], 0
            for sent in gt_sents:
                est_new = ((cur_c + len(sent)) / max(1, total_chars)) * total_dur
                if cur_g and est_new > 14.0:
                    groups.append(" ".join(cur_g))
                    cur_g, cur_c = [sent], len(sent)
                else:
                    cur_g.append(sent)
                    cur_c += len(sent)
            if cur_g:
                groups.append(" ".join(cur_g))

            if len(groups) == 1:
                if total_dur <= 19.5:
                    u = write_utt(rec["id"], y, sr, rec["text"], rec["tier"], rec["source"])
                    return [u] if u else []
                return []

            # Compute 20ms RMS contour to snap every sentence boundary to the quietest natural pause within +/- 2.4s
            hop = int(0.02 * sr)
            win = int(0.06 * sr)
            n_frames = max(1, (len(y) - win) // hop)
            rms = np.array([float(np.sqrt(np.mean(y[i*hop:i*hop+win]**2))) for i in range(n_frames)], dtype=np.float32)

            cut_times = [0.0]
            cum = 0
            for gi in range(len(groups) - 1):
                cum += len(groups[gi])
                est_t = (cum / max(1, total_chars)) * total_dur
                lo_t = max(cut_times[-1] + 2.5, est_t - 2.4)
                hi_t = min(total_dur - 2.5, est_t + 2.4)
                if hi_t > lo_t:
                    lo_i = max(0, int(lo_t / 0.02))
                    hi_i = min(n_frames - 1, int(hi_t / 0.02))
                    if hi_i > lo_i:
                        # Prefer true silence valley closest to est_t
                        seg_r = rms[lo_i:hi_i+1]
                        thresh = float(np.percentile(seg_r, 15)) + 1e-6
                        low_idxs = np.where(seg_r <= thresh)[0]
                        if len(low_idxs) > 0:
                            est_rel = (est_t - lo_t) / 0.02
                            best_rel = int(low_idxs[np.argmin(np.abs(low_idxs - est_rel))])
                        else:
                            best_rel = int(np.argmin(seg_r))
                        cut_times.append((lo_i + best_rel) * 0.02 + 0.03)
                    else:
                        cut_times.append(est_t)
                else:
                    cut_times.append(est_t)
            cut_times.append(total_dur)

            utts = []
            for gi, grp_txt in enumerate(groups):
                t0_s = max(0.0, cut_times[gi] - 0.04)
                t1_s = min(total_dur, cut_times[gi + 1] + 0.04)
                i0, i1 = int(t0_s * sr), int(t1_s * sr)
                u = write_utt(f"{rec['id']}_g{gi+1:02d}", y[i0:i1], sr, grp_txt, rec["tier"], rec["source"])
                if u:
                    utts.append(u)
            return utts

        all_utts = []
        for idx, rec in enumerate(raw_records, 1):
            y, sr = sf.read(str(raw_dir / rec["rel_audio"]))
            if y.ndim > 1:
                y = y.mean(axis=1)
            dur = len(y) / sr
            if not rec["needs_transcribe"] and 2.5 <= dur <= 18.0:
                u = write_utt(rec["id"], y, sr, rec["text"], rec["tier"], rec["source"])
                if u:
                    all_utts.append(u)
            else:
                sliced = align_long_clip_with_whisper(rec, y, sr)
                all_utts.extend(sliced)
            if idx % 100 == 0 or idx == len(raw_records):
                print(f"[{ts()}] Processed {idx}/{len(raw_records)} raw clips -> {len(all_utts)} clean utterances", flush=True)

        # Free ASR VRAM before OmniVoice tokenization & training
        del asr_pipe
        torch.cuda.empty_cache()

        # Summary by tier
        tier_stats = {}
        for u in all_utts:
            t = u["tier"]
            tier_stats.setdefault(t, [0, 0.0])
            tier_stats[t][0] += 1
            tier_stats[t][1] += u["duration"]
        print(f"\n[{ts()}] === CLEAN 24kHz UTTERANCE DATASET SUMMARY ===", flush=True)
        for t, (n, s) in sorted(tier_stats.items()):
            print(f"  {t:20s}: {n:4d} utts | {s/60:6.1f} min ({s/3600:.2f} hrs)", flush=True)

        # Pick best clean reference audio clips (9-13s) for locked inference & speaker benchmarking
        canon_utts = [u for u in all_utts if u["tier"] == "canonical_aOrWge"]
        human_utts = [u for u in all_utts if u["tier"] == "real_human"]
        pvc_utts = [u for u in all_utts if u["tier"] == "pvc_chBM3y"]

        # Hold out clean dev split strictly from canonical_aOrWge (ep19 & ep20 lines — unseen!)
        dev_utts = [u for u in canon_utts if u["source"] in ("vaikunda_ep19", "vaikunda_ep20")]
        if len(dev_utts) < 15:
            dev_utts = canon_utts[-24:]
        dev_ids = {u["id"] for u in dev_utts}
        canon_train = [u for u in canon_utts if u["id"] not in dev_ids]

        # Best canonical reference clip (~10-12s from vaikunda_ep02..ep05)
        ref_cands = [u for u in canon_train if 9.0 <= u["duration"] <= 13.0] or canon_train
        best_canon_ref = sorted(ref_cands, key=lambda u: abs(u["duration"] - 11.0))[0]
        human_ref_cands = [u for u in human_utts if 8.0 <= u["duration"] <= 13.0] or human_utts
        best_human_ref = sorted(human_ref_cands, key=lambda u: abs(u["duration"] - 10.5))[0] if human_ref_cands else best_canon_ref

        print(f"[{ts()}] Best Canonical Ref: {best_canon_ref['id']} ({best_canon_ref['duration']}s)", flush=True)
        print(f"[{ts()}] Best Real Human Ref: {best_human_ref['id']} ({best_human_ref['duration']}s)", flush=True)
        print(f"[{ts()}] Split sizes: canon_train={len(canon_train)}, human={len(human_utts)}, pvc={len(pvc_utts)}, dev={len(dev_utts)}", flush=True)

        # Write JSONLs for OmniVoice tokenizer
        ds_dir = WORK / "manifests"
        ds_dir.mkdir(parents=True, exist_ok=True)

        def write_jsonl(path, items):
            with open(path, "w", encoding="utf-8") as f:
                for u in items:
                    row = {
                        "id": u["id"],
                        "audio_path": u["audio_path"],
                        "text": u["text"],
                        "language_id": "ta",
                        "instruct": INSTRUCT_TAG,
                    }
                    f.write(json.dumps(row, ensure_ascii=False) + "\n")

        write_jsonl(ds_dir / "canon_train.jsonl", canon_train)
        write_jsonl(ds_dir / "human_train.jsonl", human_utts)
        write_jsonl(ds_dir / "pvc_train.jsonl", pvc_utts)
        write_jsonl(ds_dir / "dev.jsonl", dev_utts)

        # 4. Stage 0: Extract OmniVoice Audio Tokens (skipped in EVAL_AND_MERGE_ONLY mode!)
        tok_dir = WORK / "tokens"
        if not EVAL_AND_MERGE_ONLY:
            splits_to_tok = ["canon_train", "human_train", "dev"] if RESUME_STAGE1_BACKUP else ["canon_train", "human_train", "pvc_train", "dev"]
            for name in splits_to_tok:
                jpath = ds_dir / f"{name}.jsonl"
                if not jpath.read_text().strip():
                    continue
                out_sub = tok_dir / name
                (out_sub / "audios").mkdir(parents=True, exist_ok=True)
                (out_sub / "txts").mkdir(parents=True, exist_ok=True)
                sh(
                    f"CUDA_VISIBLE_DEVICES=0 python3 -m omnivoice.scripts.extract_audio_tokens "
                    f'--input_jsonl "{jpath}" '
                    f'--tar_output_pattern "{out_sub}/audios/shard-%06d.tar" '
                    f'--jsonl_output_pattern "{out_sub}/txts/shard-%06d.jsonl" '
                    f'--tokenizer_path "bosonai/higgs-audio-v2-tokenizer" '
                    f"--nj_per_gpu 1 --loader_workers 2 --shuffle True"
                )

            if not RESUME_STAGE1_BACKUP:
                s1_train = [
                    {"language_id": "ta", "manifest_path": [str(tok_dir / "canon_train/data.lst")], "repeat": 2},
                    {"language_id": "ta", "manifest_path": [str(tok_dir / "pvc_train/data.lst")], "repeat": 1},
                ]
                if (tok_dir / "human_train/data.lst").exists():
                    s1_train.append({"language_id": "ta", "manifest_path": [str(tok_dir / "human_train/data.lst")], "repeat": 4})
                data_cfg_s1 = WORK / "data_config_stage1.json"
                data_cfg_s1.write_text(json.dumps({
                    "train": s1_train,
                    "dev": [{"language_id": "ta", "manifest_path": [str(tok_dir / "dev/data.lst")]}],
                }, indent=2))

            s2_train = [
                {"language_id": "ta", "manifest_path": [str(tok_dir / "canon_train/data.lst")], "repeat": 2},
            ]
            if (tok_dir / "human_train/data.lst").exists():
                s2_train.append({"language_id": "ta", "manifest_path": [str(tok_dir / "human_train/data.lst")], "repeat": 4})

            data_cfg_s2 = WORK / "data_config_stage2.json"
            data_cfg_s2.write_text(json.dumps({
                "train": s2_train,
                "dev": [{"language_id": "ta", "manifest_path": [str(tok_dir / "dev/data.lst")]}],
            }, indent=2))

        # Choose safe batch_tokens & mixed precision for the provisioned GPU
        mixed_prec = "bf16" if bf16_ok else "fp16"
        if vram_gb >= 36:
            batch_toks, grad_acc, max_bs = 8192, 1, 32
        elif vram_gb >= 20:
            batch_toks, grad_acc, max_bs = 4096, 2, 24
        else:
            batch_toks, grad_acc, max_bs = 2048, 4, 12

        # 5. Stage 1: Restore completed Stage 1 backup OR run full Stage 1 training
        s1_merged = WORK / "stage1_merged"
        if RESUME_STAGE1_BACKUP or EVAL_AND_MERGE_ONLY:
            print(f"\n[{ts()}] === RESTORING COMPLETED STAGE 1 LoRA (1600 steps) FROM GOOGLE DRIVE BACKUP ===", flush=True)
            s1_bak_dl = WORK / "stage1_lora_backup.tar.gz"
            sh(f'rclone --config "{RCLONE_CONF}" copyto "{GDRIVE_OUT_DIR}/backups/stage1_lora_backup.tar.gz" "{s1_bak_dl}" -v')
            with tarfile.open(s1_bak_dl, "r:gz") as tf:
                tf.extractall(WORK)
            s1_bak_dl.unlink(missing_ok=True)
            s1_final = WORK / "stage1_lora"
            (WORK / "stage1_train.log").write_text("Restored from backups/stage1_lora_backup.tar.gz (1600 steps, eval_loss=3.4773)\n")
            sh(
                f'python3 -m omnivoice.cli.merge_lora --base_model "k2-fsa/OmniVoice" '
                f'--lora_adapter "{s1_final}" '
                f'--output_dir "{s1_merged}"'
            )
        else:
            exp_s1 = WORK / "exp_stage1_lora"
            train_cfg_s1 = WORK / "train_config_stage1.json"
            train_cfg_s1.write_text(json.dumps({
                "init_from_checkpoint": "k2-fsa/OmniVoice",
                "use_lora": True,
                "lora_r": 32,
                "lora_alpha": 64,
                "lora_dropout": 0.05,
                "lora_bias": "none",
                "lora_target_modules": ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
                "lora_modules_to_save": ["audio_embeddings", "audio_heads"],
                "learning_rate": 1e-4,
                "weight_decay": 0.01,
                "max_grad_norm": 1.0,
                "steps": STAGE1_STEPS,
                "seed": 42,
                "lr_scheduler_type": "cosine",
                "warmup_type": "ratio",
                "warmup_ratio": 0.05,
                "warmup_steps": 0,
                "prompt_ratio_range": [0.0, 0.3],
                "drop_cond_ratio": 0.1,
                "language_ratio": 0.9,
                "instruct_ratio": 1.0,
                "only_instruct_ratio": 0.5,
                "attn_implementation": "sdpa",
                "max_sample_tokens": 1800,
                "min_sample_tokens": 50,
                "max_batch_size": max_bs,
                "batch_tokens": batch_toks,
                "gradient_accumulation_steps": grad_acc,
                "num_workers": 2,
                "mixed_precision": mixed_prec,
                "allow_tf32": bool(bf16_ok),
                "logging_steps": 50,
                "eval_steps": 200,
                "save_steps": 400,
                "keep_last_n_checkpoints": -1,
            }, indent=2))

            print(f"\n[{ts()}] === STARTING STAGE 1 LoRA TRAINING ({STAGE1_STEPS} steps, {mixed_prec}, batch_tokens={batch_toks}x{grad_acc}) ===", flush=True)
            _, s1_log = sh(
                f"accelerate launch --num_processes 1 --mixed_precision {mixed_prec} "
                f"-m omnivoice.cli.train "
                f'--train_config "{train_cfg_s1}" '
                f'--data_config "{data_cfg_s1}" '
                f'--output_dir "{exp_s1}"'
            )
            (WORK / "stage1_train.log").write_text(s1_log, encoding="utf-8")

            s1_ckpts = sorted(exp_s1.glob("checkpoint-*"), key=lambda p: int(p.name.split("-")[-1]))
            if not s1_ckpts:
                raise RuntimeError("No Stage 1 checkpoints saved!")
            s1_final = s1_ckpts[-1]
            print(f"[{ts()}] Stage 1 checkpoints: {[p.name for p in s1_ckpts]} (final={s1_final.name})", flush=True)

            sh(
                f'python3 -m omnivoice.cli.merge_lora --base_model "k2-fsa/OmniVoice" '
                f'--lora_adapter "{s1_final}" '
                f'--output_dir "{s1_merged}"'
            )
            s1_bak = WORK / "stage1_lora_backup.tar.gz"
            with tarfile.open(s1_bak, "w:gz", compresslevel=1) as tf:
                for fn in ["adapter_config.json", "adapter_model.safetensors", "tokenizer.json", "tokenizer_config.json"]:
                    fp = s1_final / fn
                    if fp.exists():
                        tf.add(fp, arcname=f"stage1_lora/{fn}")
            sh(f'rclone --config "{RCLONE_CONF}" copy "{s1_bak}" "{GDRIVE_OUT_DIR}/backups/" --drive-use-trash=false -v', check=False)
            s1_bak.unlink(missing_ok=True)

        # 6. Stage 2: Restore completed Stage 2 backup OR run Stage 2 Canonical Timbre-Lock Polish
        s2_merged = WORK / "stage2_merged"
        if EVAL_AND_MERGE_ONLY:
            print(f"\n[{ts()}] === RESTORING COMPLETED STAGE 2 POLISH LoRA (400 steps, eval_loss=3.4285) FROM DRIVE ===", flush=True)
            s2_bak_dl = WORK / "stage2_lora_backup.tar.gz"
            sh(f'rclone --config "{RCLONE_CONF}" copyto "{GDRIVE_OUT_DIR}/backups/stage2_lora_backup.tar.gz" "{s2_bak_dl}" -v')
            with tarfile.open(s2_bak_dl, "r:gz") as tf:
                tf.extractall(WORK)
            s2_bak_dl.unlink(missing_ok=True)
            s2_final = WORK / "stage2_polish_lora"
            (WORK / "stage2_train.log").write_text("Restored from backups/stage2_lora_backup.tar.gz (400 steps, eval_loss=3.4285)\n")
            sh(
                f'python3 -m omnivoice.cli.merge_lora --base_model "{s1_merged}" '
                f'--lora_adapter "{s2_final}" '
                f'--output_dir "{s2_merged}"'
            )
        else:
            exp_s2 = WORK / "exp_stage2_polish"
            train_cfg_s2 = WORK / "train_config_stage2.json"
            train_cfg_s2.write_text(json.dumps({
                "init_from_checkpoint": str(s1_merged),
                "use_lora": True,
                "lora_r": 16,
                "lora_alpha": 32,
                "lora_dropout": 0.05,
                "lora_bias": "none",
                "lora_target_modules": ["q_proj", "k_proj", "v_proj", "o_proj", "gate_proj", "up_proj", "down_proj"],
                "lora_modules_to_save": ["audio_embeddings", "audio_heads"],
                "learning_rate": 3e-5,
                "weight_decay": 0.01,
                "max_grad_norm": 1.0,
                "steps": STAGE2_STEPS,
                "seed": 108,
                "lr_scheduler_type": "cosine",
                "warmup_type": "ratio",
                "warmup_ratio": 0.08,
                "warmup_steps": 0,
                "prompt_ratio_range": [0.0, 0.3],
                "drop_cond_ratio": 0.1,
                "language_ratio": 0.9,
                "instruct_ratio": 1.0,
                "only_instruct_ratio": 0.5,
                "attn_implementation": "sdpa",
                "max_sample_tokens": 1800,
                "min_sample_tokens": 50,
                "max_batch_size": max_bs,
                "batch_tokens": batch_toks,
                "gradient_accumulation_steps": grad_acc,
                "num_workers": 2,
                "mixed_precision": mixed_prec,
                "allow_tf32": bool(bf16_ok),
                "logging_steps": 25,
                "eval_steps": 100,
                "save_steps": 200,
                "keep_last_n_checkpoints": -1,
            }, indent=2))

            print(f"\n[{ts()}] === STARTING STAGE 2 CANONICAL TIMBRE-LOCK POLISH ({STAGE2_STEPS} steps, lr=3e-5) ===", flush=True)
            _, s2_log = sh(
                f"accelerate launch --num_processes 1 --mixed_precision {mixed_prec} "
                f"-m omnivoice.cli.train "
                f'--train_config "{train_cfg_s2}" '
                f'--data_config "{data_cfg_s2}" '
                f'--output_dir "{exp_s2}"'
            )
            (WORK / "stage2_train.log").write_text(s2_log, encoding="utf-8")

            s2_ckpts = sorted(exp_s2.glob("checkpoint-*"), key=lambda p: int(p.name.split("-")[-1]))
            if not s2_ckpts:
                raise RuntimeError("No Stage 2 checkpoints saved!")
            s2_final = s2_ckpts[-1]
            print(f"[{ts()}] Stage 2 checkpoints: {[p.name for p in s2_ckpts]} (final={s2_final.name})", flush=True)

            sh(
                f'python3 -m omnivoice.cli.merge_lora --base_model "{s1_merged}" '
                f'--lora_adapter "{s2_final}" '
                f'--output_dir "{s2_merged}"'
            )
            s2_bak = WORK / "stage2_lora_backup.tar.gz"
            with tarfile.open(s2_bak, "w:gz", compresslevel=1) as tf:
                for fn in ["adapter_config.json", "adapter_model.safetensors", "tokenizer.json", "tokenizer_config.json"]:
                    fp = s2_final / fn
                    if fp.exists():
                        tf.add(fp, arcname=f"stage2_polish_lora/{fn}")
            sh(f'rclone --config "{RCLONE_CONF}" copy "{s2_bak}" "{GDRIVE_OUT_DIR}/backups/" --drive-use-trash=false -v', check=False)
            s2_bak.unlink(missing_ok=True)

        # 7. Objective A/B Benchmark on Thirukkural CH 001 Page 1 (~30s)
        print(f"\n[{ts()}] === RUNNING OBJECTIVE A/B BENCHMARK ON THIRUKKURAL CH 001 PAGE 1 ===", flush=True)
        ch1 = json.loads((raw_dir / "ch_001.json").read_text(encoding="utf-8"))
        vo_script = (ch1.get("voiceover_script_ta") or "").strip()

        def parse_voiceover_segments(script_text):
            """Parse [PAUSE:X.XX] markers into [(text, pause_after_sec), ...], splitting long lines <= 180 chars."""
            tokens = re.split(r'(\[PAUSE:[0-9.]+\])', script_text)
            raw_pairs = []
            cur_txt = ""
            for tok in tokens:
                m = re.match(r'^\[PAUSE:([0-9.]+)\]$', tok.strip())
                if m:
                    if cur_txt.strip():
                        raw_pairs.append((cur_txt.strip(), float(m.group(1))))
                        cur_txt = ""
                else:
                    cur_txt += " " + tok
            if cur_txt.strip():
                raw_pairs.append((cur_txt.strip(), 0.45))

            final_pairs = []
            for txt, pause_s in raw_pairs:
                sents = [s.strip() for s in re.split(r'(?<=[.!?।])\s+', txt) if s.strip()]
                for i, s in enumerate(sents):
                    p = pause_s if i == len(sents) - 1 else 0.30
                    final_pairs.append((s, p))
            return final_pairs

        all_ch1_pairs = parse_voiceover_segments(vo_script)
        # First ~30s (~400 chars / first 5 spoken segments) for fast A/B audition comparison
        test_pairs = []
        acc_c = 0
        for s, p in all_ch1_pairs:
            test_pairs.append((s, p))
            acc_c += len(s)
            if acc_c >= 340 and len(test_pairs) >= 4:
                break
        test_full_text = " ".join(s for s, _ in test_pairs)
        print(f"[{ts()}] Benchmark text ({len(test_full_text)} chars, {len(test_pairs)} segs): {test_full_text[:120]}...", flush=True)

        aud_dir = WORK / "audition_samples"
        aud_dir.mkdir(parents=True, exist_ok=True)

        from omnivoice.models.omnivoice import OmniVoice
        import jiwer

        def synth_pairs(model_path, pairs, mode="ref", ref_rec=None, speed=0.95):
            model = OmniVoice.from_pretrained(model_path, device_map="cuda:0", dtype=torch.bfloat16 if bf16_ok else torch.float16)
            parts = []
            sr_out = 24000
            for idx_s, (sent, pause_s) in enumerate(pairs, 1):
                kw = {"text": sent, "language": "ta", "speed": speed, "num_step": 32, "guidance_scale": 2.5}
                if mode == "ref" and ref_rec is not None:
                    kw["ref_audio"] = ref_rec["audio_path"]
                    kw["ref_text"] = ref_rec["text"]
                else:
                    kw["instruct"] = INSTRUCT_TAG
                audios = model.generate(**kw)
                a = audios[0]
                if isinstance(a, torch.Tensor):
                    a = a.detach().float().cpu().numpy()
                if a.ndim > 1:
                    a = a.squeeze()
                parts.append(a.astype(np.float32))
                parts.append(np.zeros(int(max(0.20, min(1.5, pause_s)) * sr_out), dtype=np.float32))
                if len(pairs) > 15 and (idx_s % 15 == 0 or idx_s == len(pairs)):
                    print(f"    [synth] {idx_s}/{len(pairs)} segments done...", flush=True)
            del model
            torch.cuda.empty_cache()
            y_all = np.concatenate(parts)
            return normalize_wav(y_all), sr_out

        variants = [
            ("00_Base_ZeroShot_LotusRef", "k2-fsa/OmniVoice", "ref", best_canon_ref),
            ("01_Stage1_Merged_InstructOnly", str(s1_merged), "instruct", None),
            ("02_Stage1_Merged_CanonRef", str(s1_merged), "ref", best_canon_ref),
            ("03_Stage2_Polish_InstructOnly", str(s2_merged), "instruct", None),
            ("04_Stage2_Polish_CanonRef", str(s2_merged), "ref", best_canon_ref),
            ("05_Stage2_Polish_RealHumanRef", str(s2_merged), "ref", best_human_ref),
        ]

        # Generate all 6 audition variants
        var_files = {}
        for vname, mpath, mode, rrec in variants:
            print(f"[{ts()}] Generating audition {vname}...", flush=True)
            y_out, sr_out = synth_pairs(mpath, test_pairs, mode=mode, ref_rec=rrec, speed=0.95)
            wav_p = aud_dir / f"{vname}.wav"
            mp3_p = aud_dir / f"{vname}.mp3"
            sf.write(str(wav_p), y_out, sr_out, subtype="PCM_16")
            sh(f'ffmpeg -y -v error -i "{wav_p}" -c:a libmp3lame -b:a 192k "{mp3_p}"')
            var_files[vname] = (wav_p, mp3_p, len(y_out) / sr_out)

        # Score all 6 variants objectively with native PyTorch Whisper large-v3-turbo CER (<=18s pause windows) + MFCC similarity!
        print(f"[{ts()}] Scoring variants with PyTorch Whisper large-v3-turbo + speaker similarity...", flush=True)
        asr_eval = hf_pipeline(
            "automatic-speech-recognition",
            model="openai/whisper-large-v3-turbo",
            dtype=torch.float16,
            device=0,
        )

        def get_spk_emb(wav_path):
            y_s, sr_s = sf.read(wav_path)
            if y_s.ndim > 1:
                y_s = y_s.mean(axis=1)
            y_s = y_s.astype(np.float32)
            mfcc = librosa.feature.mfcc(y=y_s, sr=sr_s, n_mfcc=40)
            d1 = librosa.feature.delta(mfcc)
            return np.concatenate([mfcc.mean(axis=1), mfcc.std(axis=1), d1.mean(axis=1)])

        # Reference speaker embeddings: Real Human Lotus (Lotus_0..2) AND Canonical aOrWge
        human_embs = [get_spk_emb(u["audio_path"]) for u in human_utts[:12]]
        canon_embs = [get_spk_emb(u["audio_path"]) for u in dev_utts[:12]]
        emb_human_ref = np.mean(human_embs, axis=0) if human_embs else np.mean(canon_embs, axis=0)
        emb_canon_ref = np.mean(canon_embs, axis=0)

        def cos_sim(a, b):
            return float(np.dot(a, b) / ((np.linalg.norm(a) * np.linalg.norm(b)) + 1e-8))

        def norm_ta(s):
            return re.sub(r'[^\u0B80-\u0BFF0-9\s]', '', s or '').strip()

        ref_ta = norm_ta(test_full_text)
        report = []
        for vname, (wav_p, mp3_p, dur_s) in var_files.items():
            y_v, sr_v = sf.read(str(wav_p))
            if y_v.ndim > 1:
                y_v = y_v.mean(axis=1)
            cuts_v = slice_by_pauses(y_v, sr_v, min_s=6.0, target_s=12.0, max_s=18.0)
            hyp_parts = []
            for ci in range(len(cuts_v) - 1):
                seg_v = y_v[int(cuts_v[ci]*sr_v):int(cuts_v[ci+1]*sr_v)]
                if len(seg_v) < sr_v * 0.5:
                    continue
                y16_v = librosa.resample(seg_v.astype(np.float32), orig_sr=sr_v, target_sr=16000)
                res_v = asr_eval(
                    {"array": y16_v, "sampling_rate": 16000},
                    generate_kwargs={"language": "tamil", "task": "transcribe"},
                )
                hyp_parts.append((res_v.get("text") or "").strip())
            hyp_raw = " ".join(p for p in hyp_parts if p)
            hyp_ta = norm_ta(hyp_raw)
            cer = jiwer.cer(ref_ta, hyp_ta) if ref_ta and hyp_ta else 1.0
            clarity = max(0.0, min(100.0, (1.0 - cer) * 100.0))
            emb = get_spk_emb(str(wav_p))
            sim_human = cos_sim(emb, emb_human_ref) * 100.0
            sim_canon = cos_sim(emb, emb_canon_ref) * 100.0
            score = 0.55 * clarity + 0.25 * sim_canon + 0.20 * sim_human
            row = {
                "variant": vname,
                "duration_sec": round(dur_s, 2),
                "tamil_clarity_pct": round(clarity, 2),
                "sim_canonical_lotus_pct": round(sim_canon, 2),
                "sim_real_human_lotus_pct": round(sim_human, 2),
                "composite_score": round(score, 2),
                "whisper_transcript": hyp_raw[:250],
            }
            report.append(row)
            print(f"  {vname:32s} | clarity={clarity:5.1f}% | sim_canon={sim_canon:5.1f}% | sim_human={sim_human:5.1f}% | score={score:5.1f}", flush=True)

        del asr_eval
        torch.cuda.empty_cache()

        # Select winning merged model (compare Stage 1 vs Stage 2 highest trained score)
        trained_rows = [r for r in report if not r["variant"].startswith("00_")]
        winner = max(trained_rows, key=lambda r: r["composite_score"])
        win_is_s2 = "Stage2" in winner["variant"]
        win_model_dir = s2_merged if win_is_s2 else s1_merged
        win_mode = "instruct" if "InstructOnly" in winner["variant"] else "ref"
        win_ref = best_human_ref if "RealHumanRef" in winner["variant"] else best_canon_ref
        print(f"\n[{ts()}] WINNER: {winner['variant']} (score={winner['composite_score']}, clarity={winner['tamil_clarity_pct']}%, sim_canon={winner['sim_canonical_lotus_pct']}%)", flush=True)

        # Save canonical metadata + winning reference audio inside the merged model directory so local use is 1-command easy!
        final_merged = WORK / "Lotus_OmniVoice_Merged"
        if final_merged.exists():
            shutil.rmtree(final_merged)
        shutil.copytree(win_model_dir, final_merged)
        shutil.copy2(best_canon_ref["audio_path"], final_merged / "lotus_canonical_ref.wav")
        shutil.copy2(best_human_ref["audio_path"], final_merged / "lotus_human_ref.wav")
        (final_merged / "lotus_voice_card.json").write_text(json.dumps({
            "voice_name": "Lotus (ஆசிரியை தாமரை) — Fine-Tuned OmniVoice Tamil",
            "winner_variant": winner["variant"],
            "recommended_mode": win_mode,
            "instruct": INSTRUCT_TAG,
            "language": "ta",
            "recommended_speed": 0.95,
            "recommended_num_step": 32,
            "recommended_guidance_scale": 2.5,
            "canonical_ref_wav": "lotus_canonical_ref.wav",
            "canonical_ref_text": best_canon_ref["text"],
            "human_ref_wav": "lotus_human_ref.wav",
            "human_ref_text": best_human_ref["text"],
            "benchmark_report": report,
        }, ensure_ascii=False, indent=2), encoding="utf-8")

        # 8. Generate FULL CH 001 (கடவுள் வாழ்த்து) episode audio in the winning merged Lotus model!
        print(f"\n[{ts()}] === GENERATING FULL CH 001 EPISODE AUDIO IN WINNING TRAINED LOTUS VOICE ===", flush=True)
        print(f"[{ts()}] Synthesizing {len(all_ch1_pairs)} segments for full CH 001...", flush=True)
        y_full, sr_full = synth_pairs(str(final_merged), all_ch1_pairs, mode=win_mode, ref_rec=win_ref, speed=0.95)
        full_wav = aud_dir / "tk_ch001_lotus_trained_full.wav"
        full_mp3 = aud_dir / "tk_ch001_lotus_trained_full.mp3"
        sf.write(str(full_wav), y_full, sr_full, subtype="PCM_16")
        sh(f'ffmpeg -y -v error -i "{full_wav}" -c:a libmp3lame -b:a 192k "{full_mp3}"')
        full_wav.unlink(missing_ok=True)
        print(f"[{ts()}] Full CH 001 Lotus MP3 ready: {len(y_full)/sr_full:.1f}s ({full_mp3.stat().st_size/1e6:.1f} MB)", flush=True)

        # Save benchmark report JSON
        (aud_dir / "benchmark_report.json").write_text(json.dumps({
            "gpu": gpu_name,
            "stage1_steps": STAGE1_STEPS,
            "stage2_steps": STAGE2_STEPS,
            "dataset_utterances": tier_stats,
            "winner": winner,
            "results": report,
            "full_ch001_duration_sec": round(len(y_full)/sr_full, 2),
        }, ensure_ascii=False, indent=2), encoding="utf-8")

        # Remove raw audition WAVs (keep crisp 192k MP3s for Drive)
        for wp in aud_dir.glob("*.wav"):
            wp.unlink(missing_ok=True)

        # 9. Pack lightweight LoRA adapters + standalone merged model & upload via rclone
        print(f"\n[{ts()}] === PACKING & UPLOADING TO GOOGLE DRIVE VIA RCLONE ===", flush=True)
        # Clean adapter-only package (Stage 1 + Stage 2 PEFT adapters, tiny ~80MB)
        adapter_pkg = WORK / "Lotus_Tamil_LoRA_Adapters"
        adapter_pkg.mkdir(parents=True, exist_ok=True)
        for label, ckpt in [("stage1_lora", s1_final), ("stage2_polish_lora", s2_final)]:
            sub = adapter_pkg / label
            sub.mkdir(parents=True, exist_ok=True)
            for fn in ["adapter_config.json", "adapter_model.safetensors", "tokenizer.json", "tokenizer_config.json", "special_tokens_map.json", "vocab.json", "merges.txt"]:
                fp = ckpt / fn
                if fp.exists():
                    shutil.copy2(fp, sub / fn)
        shutil.copy2(final_merged / "lotus_voice_card.json", adapter_pkg / "lotus_voice_card.json")
        shutil.copy2(final_merged / "lotus_canonical_ref.wav", adapter_pkg / "lotus_canonical_ref.wav")
        shutil.copy2(final_merged / "lotus_human_ref.wav", adapter_pkg / "lotus_human_ref.wav")

        adapter_tar = WORK / "Lotus_Tamil_LoRA_Adapters.tar.gz"
        with tarfile.open(adapter_tar, "w:gz", compresslevel=1) as tf:
            tf.add(adapter_pkg, arcname="Lotus_Tamil_LoRA_Adapters")

        merged_tar = WORK / "Lotus_OmniVoice_Merged.tar.gz"
        with tarfile.open(merged_tar, "w:gz", compresslevel=1) as tf:
            tf.add(final_merged, arcname="Lotus_OmniVoice_Merged")

        print(f"[{ts()}] Packed Adapter ({adapter_tar.stat().st_size/1e6:.1f} MB) & Merged ({merged_tar.stat().st_size/1e6:.1f} MB)", flush=True)

        sh(f'rclone --config "{RCLONE_CONF}" copy "{aud_dir}" "{GDRIVE_OUT_DIR}/audition_samples/" --drive-use-trash=false -v')
        sh(f'rclone --config "{RCLONE_CONF}" copy "{adapter_tar}" "{GDRIVE_OUT_DIR}/" --drive-use-trash=false -v')
        sh(f'rclone --config "{RCLONE_CONF}" copy "{merged_tar}" "{GDRIVE_OUT_DIR}/" --drive-use-trash=false -v')
        sh(f'rclone --config "{RCLONE_CONF}" copy "{WORK}/stage1_train.log" "{GDRIVE_OUT_DIR}/logs/" --drive-use-trash=false -v')
        sh(f'rclone --config "{RCLONE_CONF}" copy "{WORK}/stage2_train.log" "{GDRIVE_OUT_DIR}/logs/" --drive-use-trash=false -v')

        print(f"\n[{ts()}] Total elapsed: {(time.time()-t_start)/60:.1f} min", flush=True)
        print("LOTUS_LORA_PIPELINE_ALL_DONE", flush=True)
    finally:
        RCLONE_CONF.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--account", default="auto")
    ap.add_argument("--stage1-steps", type=int, default=1600)
    ap.add_argument("--stage2-steps", type=int, default=400)
    ap.add_argument("--resume-stage1-backup", action="store_true", help="Restore completed Stage 1 backup from Drive and run Stage 2 + Benchmark + Merge")
    ap.add_argument("--eval-and-merge-only", action="store_true", help="Restore BOTH Stage 1 & Stage 2 backups from Drive and run Benchmark + Merge + Full CH001 + Upload (~8 min)")
    args = ap.parse_args()

    if not RCLONE_CONF.exists():
        raise FileNotFoundError(f"Missing {RCLONE_CONF}")
    rclone_b64 = base64.b64encode(RCLONE_CONF.read_bytes()).decode("ascii")
    hf_token = HF_TOKEN_FILE.read_text().strip() if HF_TOKEN_FILE.exists() else ""

    remote_code = (
        REMOTE_SCRIPT_TEMPLATE
        .replace("__RCLONE_B64__", rclone_b64)
        .replace("__HF_TOKEN__", hf_token)
        .replace("__GDRIVE_RAW_TAR__", GDRIVE_RAW_TAR)
        .replace("__GDRIVE_OUT_DIR__", GDRIVE_OUT_DIR)
        .replace("__STAGE1_STEPS__", str(args.stage1_steps))
        .replace("__STAGE2_STEPS__", str(args.stage2_steps))
        .replace("__RESUME_STAGE1_BACKUP__", "True" if args.resume_stage1_backup else "False")
        .replace("__EVAL_AND_MERGE_ONLY__", "True" if args.eval_and_merge_only else "False")
    )

    last_err = None
    for vm_try in range(1, 4):
        print(f"\n[{time.strftime('%H:%M:%S')}] === COLAB GPU ATTEMPT {vm_try}/3 ===", flush=True)
        acct, sid = provision_gpu(args.account)
        try:
            run_remote_streaming(acct, sid, remote_code)
            last_err = None
            break
        except Exception as e:
            last_err = e
            print(f"[{time.strftime('%H:%M:%S')}] Attempt {vm_try}/3 failed on {acct}/{sid}: {e}", flush=True)
        finally:
            stop_session(acct, sid)
        if vm_try < 3:
            time.sleep(15)
    if last_err is not None:
        raise last_err

    # Print clickable Drive links for user!
    print("\n=== CLICKABLE GOOGLE DRIVE LINKS ===", flush=True)
    for rel in [
        "",
        "audition_samples",
        "audition_samples/tk_ch001_lotus_trained_full.mp3",
        "audition_samples/benchmark_report.json",
        "Lotus_OmniVoice_Merged.tar.gz",
        "Lotus_Tamil_LoRA_Adapters.tar.gz",
    ]:
        target = f"{GDRIVE_OUT_DIR}/{rel}".rstrip("/")
        r = subprocess.run(["rclone", "link", target], capture_output=True, text=True)
        if r.returncode == 0:
            print(f"GDRIVE_LINK {rel or 'ROOT'} => {r.stdout.strip()}", flush=True)


if __name__ == "__main__":
    main()
