#!/usr/bin/env python3
"""
Autonomous Academic Books #4 Lotus Voice Audio + 1080p Video Factory (Books 11..28)
===================================================================================
Produces Tamil classroom audio & 1080p videos for ALL non-board Academic Books
missing videos (Books 11..28) using Wife's Canonical #4 Lotus Voice:
  - Engine: k2-fsa/OmniVoice + Lotus_Tamil_LoRA_Adapters.tar.gz (stage1_lora + stage2_polish_lora merged)
  - Ref:    lotus_canonical_ref.wav pre-encoded via create_voice_clone_prompt (#4 04_Stage2_Polish_CanonRef)
  - Pace:   0.90x calm vocal-only atempo + broadcast EQ; music stem strictly untouched 1.00x
  - Video:  build_classroom_video_props.py (auto-selects ஆசிரியை தாமரை medallion)
            -> run_core_books_video_queue.py -> publish_book_videos_to_site.py

ZERO-DUPLICATION GUARANTEE:
  Writes strictly to the EXACT canonical Drive & repo paths read by all other agents:
    - Audio Drive: gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio/<BookFolder>/mp3/<lesson_id>.mp3
    - Video Drive: gdrive:GuruKulaDesam/VedicWisdomInstitute_Videos/<BookFolder>/mp4/<lesson_id>.mp4
    - Registry:    gdrive:GuruKulaDesam/VedicWisdomInstitute_Videos/ACADEMIC_BOOKS_PRODUCTION_REGISTRY.json
    - Site JSONs:  data/book_audio.json & data/book_videos.json
  Always checks rclone ls before every lesson and NEVER touches pre-existing Colab sessions.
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

SITE_ROOT = Path("/home/shishyan/GitHub/GuruKulaDesam-University")
TOOLS_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/Tools")
AUDIO_ROOT = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Audio")
VIDEO_ROOT = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Videos")
REGISTRY_PATH = VIDEO_ROOT / "ACADEMIC_BOOKS_PRODUCTION_REGISTRY.json"
COLAB_BIN = Path("/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab")
COLAB_ACCTS_DIR = Path.home() / ".config/colab-cli/accounts"
RCLONE_CONF = Path.home() / ".config/rclone/rclone.conf"

GDRIVE_ADAPTER_TAR = "gdrive:GuruKulaDesam/Assets/OmniVoice_Lotus_LoRA/Lotus_Tamil_LoRA_Adapters.tar.gz"
GDRIVE_STEMS_DIR = "gdrive:GuruKulaDesam/Assets/tamil-daily-life"

ACADEMIC_KEYS = ["A", "B", "C"] + [str(i) for i in range(1, 29)]
BOOK_FOLDERS = {
    "A": "BookA_Anbiyal", "B": "BookB_Ezhuthiyal", "C": "BookC_Enniyal",
    "1": "Book1_Panbiyal", "2": "Book2_Gunaviyal", "3": "Book3_Kanmaviyal",
    "4": "Book4_Thanmaviyal", "5": "Book5_Andaviyal", "6": "Book6_Bhakthiyiyal",
    "7": "Book7_Vazhviyal", "8": "Book8_Poruliyal", "9": "Book9_Inbaviyal",
    "10": "Book10_Meiyiyal", "11": "Book11_Gnanaviyal", "12": "Book12_Yogaviyal",
    "13": "Book13_Sutraviyal", "14": "Book14_Vedangaviyal", "15": "Book15_Ramayanaviyal",
    "16": "Book16_Bharataviyal", "17": "Book17_Ilakkanaviyal", "18": "Book18_Shastraviyal",
    "19": "Book19_VedaMantraviyal", "20": "Book20_Agamaviyal", "21": "Book21_Bhashyaviyal",
    "22": "Book22_Upavedaviyal", "23": "Book23_PuranaVasishthaviyal", "24": "Book24_MadalayaMarabiyal",
    "25": "Book25_VadaShastra", "26": "Book26_OlaiChuvadiyiyal", "27": "Book27_SamarasaSampradaya",
    "28": "Book28_KovilAgamaDharma",
}

PAID_ACCOUNTS = ["gurukuladesam", "nagaraj957", "sashanaga", "shishyan"]
FREE_ACCOUNTS = ["lotusnaga", "influenzian", "karmicgenie"]


def ts() -> str:
    return time.strftime("%H:%M:%S")


def log(msg: str) -> None:
    print(f"[{ts()}] {msg}", flush=True)


def rclone_done_stems(gdrive_dir: str, ext: str, min_bytes: int = 80_000) -> set[str]:
    done = set()
    r = subprocess.run(["rclone", "ls", gdrive_dir], text=True, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL)
    if r.returncode == 0:
        for line in r.stdout.splitlines():
            parts = line.strip().split(None, 1)
            if len(parts) == 2 and parts[1].endswith(ext) and int(parts[0]) >= min_bytes:
                done.add(Path(parts[1]).stem)
    return done


def colab_cmd(acct: str, *args: str) -> tuple[list[str], dict]:
    env = os.environ.copy()
    env["GOOGLE_APPLICATION_CREDENTIALS"] = str(COLAB_ACCTS_DIR / f"{acct}_adc.json")
    cmd = [str(COLAB_BIN), "--auth", "adc", "--config", str(COLAB_ACCTS_DIR / f"{acct}_sessions.json"), *args]
    return cmd, env


def list_account_sessions(acct: str) -> list[tuple[str, bool]]:
    """Returns [(session_id_or_endpoint, is_gpu), ...] INCLUDING [?] remote sessions so we NEVER collide."""
    cmd, env = colab_cmd(acct, "sessions")
    r = subprocess.run(cmd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    out = []
    for line in r.stdout.splitlines():
        m = re.match(r"^\s*\[([a-z0-9?]+)\]\s+(\S+)\s+\|.*Variant:\s*(\S+)", line, re.I)
        if m:
            sid = m.group(1) if m.group(1) != "?" else f"remote:{m.group(2)}"
            out.append((sid, m.group(3).upper() == "GPU"))
    return out


def acquire_gpu_session(preferred_accounts: list[str], wait_sec: int = 7200) -> tuple[str, str]:
    """Safely claim a free GPU slot using shared account fcntl lock + before/after session diffing."""
    deadline = time.time() + wait_sec
    while time.time() < deadline:
        for acct in preferred_accounts:
            lock_path = f"/tmp/gkd_tk_gpu_provision_{acct}.lock"
            with open(lock_path, "w") as lf:
                try:
                    fcntl.flock(lf, fcntl.LOCK_EX | fcntl.LOCK_NB)
                except BlockingIOError:
                    continue
                try:
                    cur = list_account_sessions(acct)
                    if acct in PAID_ACCOUNTS:
                        if len(cur) >= 3 or any(is_gpu for _, is_gpu in cur):
                            continue
                        tiers = ["--gpu l4", "--gpu t4 --high-mem", "--gpu t4", "--gpu g4"]
                    else:
                        if len(cur) >= 1:
                            continue
                        tiers = ["--gpu t4"]
                    before = {s for s, _ in cur}
                    for tier_str in tiers:
                        cmd, env = colab_cmd(acct, "new", *tier_str.split())
                        try:
                            r = subprocess.run(cmd, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=45)
                        except subprocess.TimeoutExpired:
                            r = None
                        after = {s for s, _ in list_account_sessions(acct)}
                        diff = [s for s in sorted(after - before) if not s.startswith("remote:")]
                        if diff:
                            sid = diff[0]
                            log(f"Provisioned fresh GPU session [{sid}] on {acct} ({tier_str})")
                            return acct, sid
                        if r and r.stdout:
                            err_line = [ln.strip() for ln in r.stdout.splitlines() if "Error" in ln or "Cannot" in ln or "quota" in ln.lower() or "unavailable" in ln.lower()]
                            if err_line:
                                log(f"  [{acct} {tier_str}] {err_line[-1][:140]}")
                finally:
                    fcntl.flock(lf, fcntl.LOCK_UN)
        log("All preferred GPU slots currently busy — waiting 35s without touching active sessions...")
        time.sleep(35)
    raise TimeoutError("Timed out waiting for a free Colab GPU slot")


def release_session(acct: str, sid: str) -> None:
    cmd, env = colab_cmd(acct, "stop", "-s", sid)
    subprocess.run(cmd, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    log(f"Released Colab session [{sid}] on {acct}")


REMOTE_AUDIO_WORKER = r'''
import base64, importlib, json, os, re, subprocess, sys, time
from pathlib import Path

RCLONE_B64 = "__RCLONE_B64__"
JOB_B64 = "__JOB_B64__"
WORK = Path("/content/lotus_book_work")
WORK.mkdir(parents=True, exist_ok=True)
RCLONE_CONF = Path("/tmp/rclone_book_lotus.conf")
SR = 44100
TEMPO = 0.90

def sh(cmd, check=True):
    r = subprocess.run(cmd, shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if check and r.returncode != 0:
        raise RuntimeError(f"CMD FAILED ({r.returncode}): {cmd}\n{r.stdout[-1500:]}")
    return r.stdout

def ts(): return time.strftime("%H:%M:%S")

try:
    RCLONE_CONF.write_bytes(base64.b64decode(RCLONE_B64))
    os.chmod(str(RCLONE_CONF), 0o600)
    job = json.loads(base64.b64decode(JOB_B64).decode("utf-8"))
    book = job["book"]
    folder = job["folder"]
    lessons = job["lessons"]
    gdrive_mp3_dir = f"gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio/{folder}/mp3"

    t0 = time.time()
    print(f"[{ts()}] Installing OmniVoice + dependencies for Book {book} ({len(lessons)} lessons)...", flush=True)
    sh("which rclone >/dev/null 2>&1 || (curl -fsSL https://rclone.org/install.sh | bash)", check=True)
    if not Path("/content/OmniVoice_repo").exists():
        sh("git clone --depth 1 https://github.com/k2-fsa/OmniVoice.git /content/OmniVoice_repo")
    sh("pip install -q --no-deps -e /content/OmniVoice_repo && pip install -q soundfile librosa peft accelerate einops conformer")
    if "/content/OmniVoice_repo" not in sys.path:
        sys.path.insert(0, "/content/OmniVoice_repo")
    importlib.invalidate_caches()

    # Pull #4 Lotus LoRA adapters + untouched 1.00x Background stem ONCE
    tar_local = WORK / "Lotus_Tamil_LoRA_Adapters.tar.gz"
    sh(f'rclone --config "{RCLONE_CONF}" copyto "gdrive:GuruKulaDesam/Assets/OmniVoice_Lotus_LoRA/Lotus_Tamil_LoRA_Adapters.tar.gz" "{tar_local}"')
    sh(f'tar -xzf "{tar_local}" -C "{WORK}"')
    tar_local.unlink(missing_ok=True)
    ad_dir = WORK / "Lotus_Tamil_LoRA_Adapters"
    card = json.loads((ad_dir / "lotus_voice_card.json").read_text(encoding="utf-8"))

    bg_wav = WORK / "Background.wav"
    sh(f'rclone --config "{RCLONE_CONF}" copyto "gdrive:GuruKulaDesam/Assets/tamil-daily-life/Background.wav" "{bg_wav}"')

    import numpy as np, soundfile as sf, torch
    from omnivoice.models.omnivoice import OmniVoice
    from omnivoice.utils.lora import load_lora_adapter

    # Load 1.00x untouched stereo background stem
    bg_44 = WORK / "bg_44k.wav"
    sh(f'ffmpeg -y -v error -i "{bg_wav}" -ar {SR} -ac 2 -c:a pcm_s16le "{bg_44}"')
    y_bg, _ = sf.read(str(bg_44), dtype="float32")
    if y_bg.ndim == 1:
        y_bg = np.stack([y_bg, y_bg], axis=1)
    y_bg = y_bg * (0.022 / (float(np.sqrt(np.mean(y_bg**2))) + 1e-8))

    cc_major = torch.cuda.get_device_capability(0)[0]
    dtype = torch.bfloat16 if (cc_major >= 8 and torch.cuda.is_bf16_supported()) else torch.float16
    print(f"[{ts()}] Loading OmniVoice + merged Stage1+Stage2 Lotus LoRA ({dtype})...", flush=True)
    model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cuda:0", dtype=dtype, low_cpu_mem_usage=True)
    model = load_lora_adapter(model, str(ad_dir / "stage1_lora"), merge=True)
    model = load_lora_adapter(model, str(ad_dir / "stage2_polish_lora"), merge=True)
    model.eval()
    vcp = model.create_voice_clone_prompt(
        ref_audio=str(ad_dir / card["canonical_ref_wav"]),
        ref_text=card["canonical_ref_text"],
    )
    print(f"[{ts()}] #4 Lotus VoiceClonePrompt locked in {time.time()-t0:.0f}s!", flush=True)

    vocal_af = (
        f"atempo={TEMPO:.4f},highpass=f=60,"
        "equalizer=f=160:width_type=o:width=1.2:g=2.2,"
        "equalizer=f=480:width_type=o:width=1.2:g=-1.0,"
        "equalizer=f=3200:width_type=o:width=1.4:g=1.8,"
        "acompressor=threshold=-18dB:ratio=2.4:attack=15:release=140,alimiter=limit=0.92"
    )

    def split_events(txt, max_chars=175):
        tokens = re.split(r"(\[PAUSE:[0-9.]+\])", txt)
        events, cur = [], ""
        def flush_cur(tp=0.45):
            nonlocal cur
            blk = cur.strip(); cur = ""
            if not blk: return
            sents = [s.strip() for s in re.split(r"(?<=[.!?।])\s+", blk) if s.strip()]
            for si, sent in enumerate(sents):
                p = tp if si == len(sents) - 1 else 0.34
                if len(sent) <= max_chars:
                    events.append((sent, p))
                else:
                    buf = ""
                    for sub in [x.strip() for x in re.split(r"(?<=,)\s+", sent) if x.strip()]:
                        if buf and len(buf) + len(sub) + 1 > max_chars:
                            events.append((buf, 0.24)); buf = sub
                        else:
                            buf = (buf + " " + sub).strip()
                    if buf: events.append((buf, p))
        for tok in tokens:
            t = tok.strip()
            if not t: continue
            mp = re.match(r"^\[PAUSE:([0-9.]+)\]$", t)
            if mp: flush_cur(float(mp.group(1)))
            else: cur += " " + t
        flush_cur(0.60)
        return events

    done_count = 0
    for idx, les in enumerate(lessons, start=1):
        lid = les["id"]
        t_l = time.time()
        events = split_events(les["text"])
        segs = []
        for si, (sent, pause_s) in enumerate(events):
            with torch.inference_mode():
                out = model.generate(
                    text=sent,
                    language="ta",
                    voice_clone_prompt=vcp,
                    num_step=32,
                    guidance_scale=2.5,
                    speed=0.95,
                )
            wav_t = out[0] if isinstance(out, (list, tuple)) else out
            if hasattr(wav_t, "detach"):
                wav_np = wav_t.detach().float().cpu().numpy().squeeze()
            else:
                wav_np = np.asarray(wav_t, dtype=np.float32).squeeze()
            raw_p = WORK / "seg_raw.wav"
            eq_p = WORK / "seg_eq.wav"
            sf.write(str(raw_p), wav_np, 24000)
            sh(f'ffmpeg -y -v error -i "{raw_p}" -af "{vocal_af}" -ar {SR} -ac 2 -c:a pcm_s16le "{eq_p}"')
            y_seg, _ = sf.read(str(eq_p), dtype="float32")
            if y_seg.ndim == 1:
                y_seg = np.stack([y_seg, y_seg], axis=1)
            segs.append(y_seg)
            if pause_s > 0.05:
                segs.append(np.zeros((int(pause_s * SR), 2), dtype=np.float32))
        y_vox = np.concatenate(segs, axis=0)
        n_tot = len(y_vox)
        reps = int(np.ceil(n_tot / len(y_bg)))
        y_bed = np.tile(y_bg, (reps, 1))[:n_tot]
        y_mix = np.clip(y_vox + y_bed, -0.96, 0.96)
        mix_wav = WORK / f"{lid}.wav"
        mix_mp3 = WORK / f"{lid}.mp3"
        sf.write(str(mix_wav), y_mix, SR)
        sh(f'ffmpeg -y -v error -i "{mix_wav}" -b:a 192k -ar {SR} -ac 2 "{mix_mp3}"')
        sh(f'rclone --config "{RCLONE_CONF}" copy "{mix_mp3}" "{gdrive_mp3_dir}/" --drive-use-trash=false')
        mix_wav.unlink(missing_ok=True)
        mix_mp3.unlink(missing_ok=True)
        torch.cuda.empty_cache()
        done_count += 1
        print(f"[{ts()}] [{idx}/{len(lessons)}] UPLOADED {lid}.mp3 ({n_tot/SR:.1f}s audio, built in {time.time()-t_l:.1f}s)", flush=True)

    print(f"LOTUS_BOOK_BATCH_COMPLETE book={book} count={done_count}", flush=True)
finally:
    RCLONE_CONF.unlink(missing_ok=True)
'''


def synthesize_book_audio_colab(book_key: str, accounts: list[str], batch_size: int = 10) -> None:
    folder = BOOK_FOLDERS[book_key]
    manifest_p = AUDIO_ROOT / folder / f"book{book_key}_ta_manifest.json"
    if not manifest_p.exists():
        raise FileNotFoundError(f"Missing canonical manifest: {manifest_p}")
    items = json.loads(manifest_p.read_text(encoding="utf-8"))
    gdrive_mp3_dir = f"gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio/{folder}/mp3"
    done = rclone_done_stems(gdrive_mp3_dir, ".mp3", min_bytes=60_000)
    pending = [it for it in items if it["id"] not in done]
    log(f"Book {book_key} ({folder}) Audio on Drive: {len(done)}/{len(items)} | Pending: {len(pending)}")
    if not pending:
        return

    for start in range(0, len(pending), batch_size):
        chunk = pending[start : start + batch_size]
        ok = False
        for session_try in range(1, 13):
            # Re-check Drive before retry so we never redo already-uploaded lessons
            done_now = rclone_done_stems(gdrive_mp3_dir, ".mp3", min_bytes=60_000)
            chunk_rem = [it for it in chunk if it["id"] not in done_now]
            if not chunk_rem:
                ok = True
                break
            acct, sid = acquire_gpu_session(accounts)
            try:
                with tempfile.TemporaryDirectory(prefix=f"lotus_b{book_key}_") as td:
                    td_p = Path(td)
                    rclone_b64 = base64.b64encode(RCLONE_CONF.read_bytes()).decode("ascii")
                    job_b64 = base64.b64encode(
                        json.dumps({"book": book_key, "folder": folder, "lessons": chunk_rem}, ensure_ascii=False).encode("utf-8")
                    ).decode("ascii")
                    worker_code = (
                        REMOTE_AUDIO_WORKER
                        .replace("__RCLONE_B64__", rclone_b64)
                        .replace("__JOB_B64__", job_b64)
                    )
                    worker_p = td_p / "run_lotus_book_audio.py"
                    worker_p.write_text(worker_code, encoding="utf-8")
                    wrapper_p = td_p / "launch_detached.py"
                    wrapper_p.write_text(
                        "import subprocess, sys, os\n"
                        "logf = open('/content/lotus_book.log', 'w')\n"
                        "p = subprocess.Popen([sys.executable, '-u', '/content/run_lotus_book_audio.py'], stdout=logf, stderr=subprocess.STDOUT, start_new_session=True)\n"
                        "open('/content/lotus_book.pid', 'w').write(str(p.pid))\n"
                        "print(f'DETACHED_PID={p.pid}', flush=True)\n",
                        encoding="utf-8",
                    )
                    poll_p = td_p / "poll_detached.py"
                    poll_p.write_text(
                        "import os, subprocess\n"
                        "pid = int(open('/content/lotus_book.pid').read().strip()) if os.path.exists('/content/lotus_book.pid') else -1\n"
                        "alive = False\n"
                        "if pid > 0:\n"
                        "    try:\n"
                        "        os.kill(pid, 0)\n"
                        "        # Verify not zombie\n"
                        "        st = open(f'/proc/{pid}/stat').read()\n"
                        "        alive = ' Z ' not in st\n"
                        "    except Exception:\n"
                        "        alive = False\n"
                        "txt = open('/content/lotus_book.log', errors='replace').read() if os.path.exists('/content/lotus_book.log') else ''\n"
                        "lines = txt.splitlines()\n"
                        "print(f'POLL_STATUS alive={int(alive)} lines={len(lines)}')\n"
                        "for ln in lines[-12:]:\n"
                        "    print('LOG:', ln)\n",
                        encoding="utf-8",
                    )
                    c_up, e_up = colab_cmd(acct, "upload", "-s", sid, str(worker_p), "/content/run_lotus_book_audio.py")
                    subprocess.run(c_up, env=e_up, check=True, timeout=60)
                    time.sleep(3.5)

                    # Launch detached with bounded 45s timeout (never hangs forever on ZMQ)
                    launched = False
                    for exec_try in range(1, 4):
                        c, e = colab_cmd(acct, "exec", "-s", sid, "--timeout", "35", "-f", str(wrapper_p))
                        try:
                            r_launch = subprocess.run(c, env=e, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=50)
                            if "DETACHED_PID=" in r_launch.stdout:
                                log(f"[{acct}/{sid}] Launched detached worker: {[ln for ln in r_launch.stdout.splitlines() if 'DETACHED_PID=' in ln][-1]}")
                                launched = True
                                break
                            log(f"[{acct}/{sid}] Launch attempt {exec_try}/3 failed: {r_launch.stdout.strip().splitlines()[-1] if r_launch.stdout.strip() else 'empty'}")
                        except subprocess.TimeoutExpired:
                            log(f"[{acct}/{sid}] Launch attempt {exec_try}/3 timed out (50s)")
                        time.sleep(6)

                    if not launched:
                        raise RuntimeError(f"Could not launch detached worker on {acct}/{sid}")

                    # Poll detached worker every 25s (keeps VM active, survives any transient ZMQ drop!)
                    last_line_count = 0
                    consec_poll_errs = 0
                    last_progress_ts = time.time()
                    while True:
                        time.sleep(25)
                        c_p, e_p = colab_cmd(acct, "exec", "-s", sid, "--timeout", "25", "-f", str(poll_p))
                        try:
                            rp = subprocess.run(c_p, env=e_p, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=40)
                            out_p = rp.stdout
                        except subprocess.TimeoutExpired:
                            consec_poll_errs += 1
                            log(f"[{acct}/{sid}] Poll timeout ({consec_poll_errs}/4)...")
                            if consec_poll_errs >= 4:
                                break
                            continue

                        if "not found" in out_p.lower() or "404/401" in out_p:
                            log(f"[{acct}/{sid}] Session lost on Colab server.")
                            break

                        m_st = re.search(r"POLL_STATUS alive=(\d+) lines=(\d+)", out_p)
                        if not m_st:
                            consec_poll_errs += 1
                            if consec_poll_errs >= 4:
                                log(f"[{acct}/{sid}] 4 consecutive poll errors — rotating VM.")
                                break
                            continue

                        consec_poll_errs = 0
                        alive = (m_st.group(1) == "1")
                        n_lines = int(m_st.group(2))
                        if n_lines > last_line_count:
                            last_line_count = n_lines
                            last_progress_ts = time.time()
                        log_tail = [ln[5:] for ln in out_p.splitlines() if ln.startswith("LOG: ")]
                        for tl in log_tail[-3:]:
                            if any(k in tl for k in ("UPLOADED", "VoiceClonePrompt", "Loading OmniVoice", "LOTUS_BOOK_BATCH_COMPLETE", "Traceback", "Error")):
                                log(f"  [{acct}/{sid}] {tl}")

                        if any("LOTUS_BOOK_BATCH_COMPLETE" in tl for tl in log_tail):
                            ok = True
                            break
                        if not alive:
                            # Re-verify via Drive in case final lines rolled past tail
                            done_check = rclone_done_stems(gdrive_mp3_dir, ".mp3", min_bytes=60_000)
                            if all(it["id"] in done_check for it in chunk_rem):
                                ok = True
                            else:
                                log(f"[{acct}/{sid}] Detached worker exited early. Tail: {log_tail[-4:]}")
                            break
                        if time.time() - last_progress_ts > 420:
                            log(f"[{acct}/{sid}] No new log output for 7 min — rotating VM.")
                            break
            except Exception as ex:
                log(f"[{acct}/{sid}] Batch exception (session_try={session_try}/4): {ex}")
            finally:
                release_session(acct, sid)
            if ok:
                break
            log(f"Book {book_key} batch retry {session_try}/4 on fresh GPU session...")
            time.sleep(10)
        if not ok:
            raise RuntimeError(f"Book {book_key} audio batch failed after 4 GPU session attempts")


def update_registry_status(book_key: str, status: str) -> None:
    if not REGISTRY_PATH.exists():
        return
    reg = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    if book_key in reg.get("books", {}):
        reg["books"][book_key]["status"] = status
        reg["updated_at"] = time.strftime("%Y-%m-%dT%H:%M:%S+05:30")
        REGISTRY_PATH.write_text(json.dumps(reg, ensure_ascii=False, indent=2), encoding="utf-8")
        subprocess.run(
            ["rclone", "copy", str(REGISTRY_PATH), "gdrive:GuruKulaDesam/VedicWisdomInstitute_Videos/", "--drive-use-trash=false"],
            check=False,
        )


def audit_academic_books() -> list[str]:
    vids = json.loads((SITE_ROOT / "data/book_videos.json").read_text(encoding="utf-8")).get("books", {})
    auds = json.loads((SITE_ROOT / "data/book_audio.json").read_text(encoding="utf-8")).get("books", {})
    idx = {str(b["key"]): b for b in json.loads((SITE_ROOT / "data/library_index.json").read_text(encoding="utf-8"))}
    missing = []
    for k in ACADEMIC_KEYS:
        b = idx.get(k, {})
        v_cnt = int((vids.get(k) or {}).get("rendered_videos_count", 0))
        a_cnt = len((auds.get(k) or {}).get("lessons", {}))
        status = "DONE" if v_cnt > 0 else ("RENDERING/AUDIO_READY" if a_cnt > 0 else "CLAIMED_LOTUS_V4")
        print(f"  Book {k:>2} | {b.get('tier',''):<10} | {BOOK_FOLDERS[k]:<28} | vids={v_cnt:>2} | audio={a_cnt:>2} | {status}")
        if v_cnt == 0 and k != "10":
            missing.append(k)
    return missing


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--audit", action="store_true")
    ap.add_argument("--books", nargs="+", default=[str(i) for i in range(11, 29)])
    ap.add_argument("--accounts", nargs="+", default=FREE_ACCOUNTS + PAID_ACCOUNTS)
    ap.add_argument("--batch-size", type=int, default=10)
    ap.add_argument("--video-lanes", choices=["paid", "free", "all"], default="all")
    ap.add_argument("--audio-only", action="store_true")
    args = ap.parse_args()

    if args.audit:
        audit_academic_books()
        return

    for bk in args.books:
        folder = BOOK_FOLDERS[bk]
        gdrive_mp4_dir = f"gdrive:GuruKulaDesam/VedicWisdomInstitute_Videos/{folder}/mp4"
        done_vids = rclone_done_stems(gdrive_mp4_dir, ".mp4", min_bytes=200_000)
        manifest_p = AUDIO_ROOT / folder / f"book{bk}_ta_manifest.json"
        total_lessons = len(json.loads(manifest_p.read_text(encoding="utf-8"))) if manifest_p.exists() else 49
        if len(done_vids) >= total_lessons:
            log(f"Book {bk} ({folder}) ALREADY has {len(done_vids)}/{total_lessons} MP4s on Drive — skipping!")
            update_registry_status(bk, "DONE")
            continue

        update_registry_status(bk, "IN_PROGRESS_LOTUS_V4")
        synthesize_book_audio_colab(bk, accounts=args.accounts, batch_size=args.batch_size)
        if not args.audio_only:
            # Pull MP3s locally into mounted Drive audio folder if needed, build props (auto Lotus medallion), render & publish!
            subprocess.run(["python3", str(TOOLS_DIR / "build_classroom_video_props.py"), "--book", bk], check=True)
            subprocess.run(["python3", str(TOOLS_DIR / "run_core_books_video_queue.py"), "--books", bk, "--lanes", args.video_lanes], check=True)
            update_registry_status(bk, "DONE")


if __name__ == "__main__":
    main()
