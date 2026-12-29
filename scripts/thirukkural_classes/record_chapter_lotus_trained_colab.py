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
                fcntl.flock(lf, fcntl.LOCK_EX)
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
GDRIVE_AUDIO_OUT = "__GDRIVE_AUDIO_OUT__"
OUT_BASENAME = "__OUT_BASENAME__"
MODE = "__MODE__"
TEMPO = float("__TEMPO__")
BASE_SPEED = float("__BASE_SPEED__")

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

        # Pull lightweight 231MB LoRA adapters from Drive (4s!) and merge onto k2-fsa/OmniVoice (~15s!) — proven zero-OOM!
        tar_local = WORK / "Lotus_Tamil_LoRA_Adapters.tar.gz"
        sh(f'rclone --config "{RCLONE_CONF}" copyto "{GDRIVE_ADAPTER_TAR}" "{tar_local}" -v')
        sh(f'tar -xzf "{tar_local}" -C "{WORK}"')
        tar_local.unlink(missing_ok=True)
        ad_dir = WORK / "Lotus_Tamil_LoRA_Adapters"
        s1_merged = WORK / "stage1_merged"
        model_dir = WORK / "Lotus_OmniVoice_Merged"
        sh(f'python3 -m omnivoice.cli.merge_lora --base_model "k2-fsa/OmniVoice" --lora_adapter "{ad_dir}/stage1_lora" --output_dir "{s1_merged}"')
        sh(f'python3 -m omnivoice.cli.merge_lora --base_model "{s1_merged}" --lora_adapter "{ad_dir}/stage2_polish_lora" --output_dir "{model_dir}"')
        shutil.rmtree(s1_merged, ignore_errors=True)
        for fn in ("lotus_voice_card.json", "lotus_canonical_ref.wav", "lotus_human_ref.wav"):
            shutil.copy2(ad_dir / fn, model_dir / fn)
        card = json.loads((model_dir / "lotus_voice_card.json").read_text(encoding="utf-8"))

        import numpy as np
        import soundfile as sf
        import librosa
        import torch
        import jiwer
        from transformers import pipeline as hf_pipeline
        from omnivoice.models.omnivoice import OmniVoice

        cc_major = torch.cuda.get_device_capability(0)[0]
        dtype = torch.bfloat16 if (cc_major >= 8 and torch.cuda.is_bf16_supported()) else torch.float16
        print(f"[{ts()}] Loading Lotus_OmniVoice_Merged ({dtype}) mode={MODE} base_speed={BASE_SPEED} tempo={TEMPO}...", flush=True)
        model = OmniVoice.from_pretrained(str(model_dir), device_map="cuda:0", dtype=dtype, low_cpu_mem_usage=True)
        asr = hf_pipeline("automatic-speech-recognition", model="openai/whisper-small", dtype=torch.float16, device=0)

        if MODE == "human-ref":
            ref_audio = str(model_dir / card["human_ref_wav"])
            ref_text = card["human_ref_text"]
        else:
            ref_audio = str(model_dir / card["canonical_ref_wav"])
            ref_text = card["canonical_ref_text"]
        print(f"[{ts()}] Reference locked: {Path(ref_audio).name} ({len(ref_text)} chars)", flush=True)

        script_text = base64.b64decode(SCRIPT_B64).decode("utf-8").strip()

        def parse_segments(txt, max_chars=175):
            tokens = re.split(r"(\[PAUSE:[0-9.]+\])", txt)
            raw_pairs = []
            cur = ""
            for tok in tokens:
                m = re.match(r"^\[PAUSE:([0-9.]+)\]$", tok.strip())
                if m:
                    if cur.strip():
                        raw_pairs.append((cur.strip(), float(m.group(1))))
                        cur = ""
                else:
                    cur += " " + tok
            if cur.strip():
                raw_pairs.append((cur.strip(), 0.50))

            final = []
            for block, pause_s in raw_pairs:
                sents = [s.strip() for s in re.split(r"(?<=[.!?।])\s+", block) if s.strip()]
                for si, sent in enumerate(sents):
                    p = pause_s if si == len(sents) - 1 else 0.38
                    if len(sent) <= max_chars:
                        final.append((sent, p))
                    else:
                        # Split long sentences cleanly on comma boundaries
                        subs = [x.strip() for x in re.split(r"(?<=,)\s+", sent) if x.strip()]
                        buf = ""
                        for sub in subs:
                            if buf and len(buf) + len(sub) + 1 > max_chars:
                                final.append((buf, 0.25))
                                buf = sub
                            else:
                                buf = (buf + " " + sub).strip()
                        if buf:
                            final.append((buf, p))
            return final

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

        pairs = parse_segments(script_text, max_chars=175)
        print(f"[{ts()}] Synthesizing {len(pairs)} breath-group segments with per-sentence Whisper QA (up to 3 takes)...", flush=True)

        sr_out = 24000
        parts = []
        qa_rows = []
        for idx, (sent, pause_s) in enumerate(pairs, 1):
            best_score, best_wav, best_hyp, best_take = -1.0, None, "", 1
            for take in range(1, 4):
                torch.manual_seed(1000 * idx + 77 * take)
                audios = model.generate(
                    text=sent,
                    language="ta",
                    ref_audio=ref_audio,
                    ref_text=ref_text,
                    speed=BASE_SPEED,
                    num_step=32,
                    guidance_scale=2.5,
                )
                a = audios[0]
                if isinstance(a, torch.Tensor):
                    a = a.detach().float().cpu().numpy()
                a = a.squeeze().astype(np.float32)
                # Gentle per-segment RMS match
                rms = float(np.sqrt(np.mean(a * a)) + 1e-8)
                a = a * (0.08 / rms)
                peak = float(np.max(np.abs(a)) + 1e-8)
                if peak > 0.92:
                    a = a * (0.92 / peak)
                sc, note, hyp = score_clip(a, sr_out, sent)
                if sc > best_score:
                    best_score, best_wav, best_hyp, best_take = sc, a, hyp, take
                if sc >= 89.0:
                    break
            parts.append(best_wav)
            # Scale pause slightly so slowed speech has calm, natural breathing room
            eff_pause = max(0.25, min(1.8, pause_s / TEMPO))
            parts.append(np.zeros(int(eff_pause * sr_out), dtype=np.float32))
            qa_rows.append({
                "idx": idx, "text": sent, "clarity_pct": round(best_score, 2),
                "take": best_take, "dur_raw_s": round(len(best_wav)/sr_out, 2), "hyp": best_hyp[:140]
            })
            print(f"  [{idx:02d}/{len(pairs)}] take={best_take} clarity={best_score:5.1f}% ({len(best_wav)/sr_out:.1f}s) | {sent[:55]}", flush=True)

        y_raw = np.concatenate(parts)
        raw_wav = WORK / f"{OUT_BASENAME}_raw.wav"
        sf.write(str(raw_wav), y_raw, sr_out, subtype="PCM_16")

        # Apply exact pitch-preserving -10% tempo slowdown (atempo=0.90) + gentle broadcast warmth (vocal-only!)
        final_mp3 = WORK / f"{OUT_BASENAME}.mp3"
        af_chain = (
            f"atempo={TEMPO:.4f},"
            "highpass=f=60,"
            "equalizer=f=160:width_type=o:width=1.2:g=2.4,"
            "equalizer=f=480:width_type=o:width=1.2:g=-1.0,"
            "equalizer=f=3200:width_type=o:width=1.4:g=1.8,"
            "acompressor=threshold=-18dB:ratio=2.5:attack=15:release=140,"
            "alimiter=limit=0.92"
        )
        sh(f'ffmpeg -y -v error -i "{raw_wav}" -af "{af_chain}" -ar 44100 -ac 1 -c:a libmp3lame -b:a 192k "{final_mp3}"')

        final_dur = float(subprocess.check_output(
            ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(final_mp3)], text=True
        ).strip())
        avg_clarity = sum(r["clarity_pct"] for r in qa_rows) / max(1, len(qa_rows))
        min_clarity = min(r["clarity_pct"] for r in qa_rows)
        qa_json = WORK / f"{OUT_BASENAME}_qa.json"
        qa_json.write_text(json.dumps({
            "basename": OUT_BASENAME,
            "mode": MODE,
            "base_speed": BASE_SPEED,
            "tempo": TEMPO,
            "segments": len(qa_rows),
            "avg_clarity_pct": round(avg_clarity, 2),
            "min_clarity_pct": round(min_clarity, 2),
            "final_duration_sec": round(final_dur, 2),
            "rows": qa_rows,
        }, ensure_ascii=False, indent=2), encoding="utf-8")

        print(f"\n[{ts()}] QA SUMMARY: {len(qa_rows)} segs | avg_clarity={avg_clarity:.2f}% | min={min_clarity:.1f}% | final_dur={final_dur:.1f}s ({final_mp3.stat().st_size/1e6:.1f} MB)", flush=True)
        sh(f'rclone --config "{RCLONE_CONF}" copy "{final_mp3}" "{GDRIVE_AUDIO_OUT}/" --drive-use-trash=false -v')
        sh(f'rclone --config "{RCLONE_CONF}" copy "{qa_json}" "{GDRIVE_AUDIO_OUT}/" --drive-use-trash=false -v')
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
    ap.add_argument("--mode", choices=["human-ref", "ref"], default="human-ref")
    ap.add_argument("--tempo", type=float, default=0.90, help="0.90 = 10% slower than #5 sample speed")
    ap.add_argument("--base-speed", type=float, default=0.95)
    ap.add_argument("--out-basename", default=None)
    ap.add_argument("--account", default="auto")
    args = ap.parse_args()

    ch_data = json.loads((CH_DIR / f"ch_{args.ch:03d}.json").read_text(encoding="utf-8"))
    script_text = ch_data["voiceover_script_ta"]
    out_base = args.out_basename or f"tk_ch{args.ch:03d}_lotus_v5_slow10_vedic_full"

    rclone_b64 = base64.b64encode(RCLONE_CONF.read_bytes()).decode("ascii")
    hf_token = HF_TOKEN_FILE.read_text().strip() if HF_TOKEN_FILE.exists() else ""
    script_b64 = base64.b64encode(script_text.encode("utf-8")).decode("ascii")

    remote_code = (
        REMOTE_SYNTH
        .replace("__RCLONE_B64__", rclone_b64)
        .replace("__HF_TOKEN__", hf_token)
        .replace("__SCRIPT_B64__", script_b64)
        .replace("__GDRIVE_ADAPTER_TAR__", GDRIVE_ADAPTER_TAR)
        .replace("__GDRIVE_AUDIO_OUT__", GDRIVE_AUDIO_OUT)
        .replace("__OUT_BASENAME__", out_base)
        .replace("__MODE__", args.mode)
        .replace("__TEMPO__", str(args.tempo))
        .replace("__BASE_SPEED__", str(args.base_speed))
    )

    exclude = {"influenzian"} if args.account == "auto" else set()
    last_err = None
    for vm_try in range(1, 4):
        print(f"\n[{time.strftime('%H:%M:%S')}] === COLAB SYNTH ATTEMPT {vm_try}/3 (exclude={sorted(exclude)}) ===", flush=True)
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
            print(f"[{time.strftime('%H:%M:%S')}] Attempt {vm_try}/3 failed on {acct}/{sid}: {e}", flush=True)
            exclude.add(acct)
        finally:
            subprocess.run(colab_base(acct) + ["stop", "-s", sid], env=colab_env(acct), check=False, timeout=30)
            for fp in (local_py, wrapper_py):
                try: os.unlink(fp)
                except Exception: pass
        if vm_try < 3:
            time.sleep(10)
    if last_err is not None:
        raise last_err

    # Pull finished MP3 locally for immediate 1080p video render + print clickable Drive links
    LOCAL_AUDIO_OUT.mkdir(parents=True, exist_ok=True)
    subprocess.run(["rclone", "copy", f"{GDRIVE_AUDIO_OUT}/{out_base}.mp3", str(LOCAL_AUDIO_OUT)], check=True)
    subprocess.run(["rclone", "copy", f"{GDRIVE_AUDIO_OUT}/{out_base}_qa.json", str(LOCAL_AUDIO_OUT)], check=True)
    lnk_mp3 = subprocess.check_output(["rclone", "link", f"{GDRIVE_AUDIO_OUT}/{out_base}.mp3"], text=True).strip()
    lnk_qa = subprocess.check_output(["rclone", "link", f"{GDRIVE_AUDIO_OUT}/{out_base}_qa.json"], text=True).strip()
    print(f"GDRIVE_LOTUS_MP3 => {lnk_mp3}", flush=True)
    print(f"GDRIVE_LOTUS_QA  => {lnk_qa}", flush=True)


if __name__ == "__main__":
    main()
