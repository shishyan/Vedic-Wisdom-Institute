#!/usr/bin/env python3
"""Unified Resumable Colab GPU Audiobook Worker (Guru Kula Desam)
Uses locked voices from data/audiobook_voice_map.json:
  - lotus_trained_omnivoice_ta (Lotus / ஆசிரியை தாமரை — in-memory LoRA, post_tempo=0.90)
  - guru_ta_38 (Guru canonical voice — direct OmniVoice)

Zero local rendering, zero local Whisper, zero MP3 hairpinning:
MP3s upload DIRECTLY from Colab GPU -> gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio/Book<key>/.
Only the tiny manifest JSON returns locally to update data/book_audio.json.

Usage:
  python3 scripts/colab_audiobook_worker.py --book 12 --account nagaraj957
"""
from __future__ import annotations

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
VOICE_MAP_PATH = REPO_ROOT / "data/audiobook_voice_map.json"
BOOK_AUDIO_PATH = REPO_ROOT / "data/book_audio.json"
PRESETS_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/Assets/VoiceStudio_Canonical_Presets")
PRESETS_JSON = PRESETS_DIR / "presets.json"
VOICESTUDIO_PKG = Path("/home/shishyan/GitHub/VoiceStudio/omnivoice")
COLAB_BIN = "/home/shishyan/GuruKulaDesam_Local/.venv/bin/colab"
ACCOUNTS_DIR = Path.home() / ".config/colab-cli/accounts"
RCLONE_CONF = Path.home() / ".config/rclone/rclone.conf"
GDRIVE_ROOT = "gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio"

REMOTE_SCRIPT = r'''#!/usr/bin/env python3
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path

os.environ["USE_TF"] = "0"
os.environ["USE_FLAX"] = "0"

def log(m):
    print(f"[{time.strftime('%H:%M:%S')}] {m}", flush=True)

def sh(cmd, check=True):
    r = subprocess.run(cmd, shell=True, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    if check and r.returncode != 0:
        log("CMD FAIL: " + cmd + "\n" + r.stdout[-1500:])
        raise RuntimeError(cmd)
    return r

RCONF = "/tmp/rclone.conf"
try:
    sh("tar -xzf /content/ab_inputs.tar.gz -C /content")
    sh("chmod 600 /content/rclone.conf && mv /content/rclone.conf /tmp/rclone.conf")
    if shutil.which("rclone") is None:
        log("Installing rclone...")
        sh("curl -fsSL https://rclone.org/install.sh | bash")
    log("Installing OmniVoice deps...")
    sh("pip install -q soundfile peft --upgrade 'transformers>=4.53.0' accelerate huggingface_hub")

    import numpy as np
    import soundfile as sf
    import torch

    has_cuda = torch.cuda.is_available()
    dev = "cuda" if has_cuda else "cpu"
    dt = torch.float16 if has_cuda else torch.float32
    if not has_cuda:
        torch.set_num_threads(os.cpu_count() or 8)
    log(f"Device={dev} dtype={dt} gpu={torch.cuda.get_device_name(0) if has_cuda else 'CPU'}")

    cfg = json.loads(Path("/content/job_cfg.json").read_text(encoding="utf-8"))
    book_key = str(cfg["book_key"])
    voice_name = cfg["voice_ta"]
    gdrive_dest = cfg["gdrive_dest"].rstrip("/")
    max_lessons = int(cfg.get("max_lessons", 0))

    book_data = json.loads(Path("/content/book.json").read_text(encoding="utf-8"))
    presets = json.loads(Path("/content/presets/presets.json").read_text(encoding="utf-8"))
    vc = presets["voices"].get(voice_name) or presets["voices"]["guru_ta_38"]

    # Check already uploaded MP3s on Google Drive (resumable!)
    r_ls = sh(f'rclone --config {RCONF} lsf "{gdrive_dest}/"', check=False)
    existing = set(ln.strip() for ln in r_ls.stdout.splitlines() if ln.strip().endswith(".mp3"))
    log(f"Drive {gdrive_dest}/ already has {len(existing)} MP3s")

    sys.path.insert(0, "/content/voicestudio_pkg")
    from omnivoice.models.omnivoice import OmniVoice
    from omnivoice.utils.audio import save_audio

    if voice_name == "lotus_trained_omnivoice_ta":
        merged_dir = Path("/content/Lotus_OmniVoice_Merged")
        if not (merged_dir / "model.safetensors").exists():
            def run_hb(cmd, label):
                t0 = time.time()
                p = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
                while p.poll() is None:
                    log(f"  [heartbeat] {label} ({time.time()-t0:.0f}s)")
                    time.sleep(5)
                out = p.stdout.read() if p.stdout else ""
                if p.returncode != 0:
                    raise RuntimeError(f"{label} failed rc={p.returncode}: {out[-600:]}")
                log(f"  [OK] {label} done in {time.time()-t0:.0f}s")
            log("Pulling Lotus_OmniVoice_Merged.tar.gz directly inside Colab via rclone...")
            run_hb(f'rclone --config {RCONF} copy "gdrive:GuruKulaDesam/Assets/OmniVoice_Lotus_LoRA/Lotus_OmniVoice_Merged.tar.gz" /content/ --transfers 4 --drive-chunk-size 64M', "rclone pull Lotus_OmniVoice_Merged.tar.gz")
            run_hb("tar -xzf /content/Lotus_OmniVoice_Merged.tar.gz -C /content/", "extract Lotus_OmniVoice_Merged.tar.gz")
            Path("/content/Lotus_OmniVoice_Merged.tar.gz").unlink(missing_ok=True)
        assert (merged_dir / "model.safetensors").exists(), "FATAL: Lotus_OmniVoice_Merged missing model.safetensors"
        log(f"Loading fine-tuned Lotus merged model from {merged_dir}...")
        ov = OmniVoice.from_pretrained(str(merged_dir), device_map=dev, dtype=dt)
        sr = ov.sampling_rate
        post_tempo = 0.90
        ref_p = str(merged_dir / "lotus_canonical_ref.wav")
        ref_t = (
            "பிரதோஷ தரிசனத்தின்போது பச்சைப் பயறு சுண்டல் அல்லது சர்க்கரைப் பொங்கல் நைவேத்தியம் செய்து "
            "பக்தர்களோடு பகிர்ந்து கொள்வது குடும்ப ஒற்றுமையையும் வளத்தையும் பெருக்கும்."
        )
    else:
        ov = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map=dev, dtype=dt, allow_tokenizer_fallback=True)
        sr = ov.sampling_rate
        ref_p = "/content/presets/" + Path(vc["ref_audio"]).name
        ref_t = vc.get("ref_text", "")
        post_tempo = float(vc.get("post_tempo", 1.0))

    cps = float(vc.get("chars_per_sec", 13.5))
    gs = float(vc.get("guidance_scale", 2.7))
    steps = min(32, int(vc.get("num_step", 36))) if has_cuda else 24
    ptemp = float(vc.get("position_temperature", 3.5))
    base_af = vc.get("mastering_filter", "highpass=70,acompressor=threshold=-20dB:ratio=2.5,loudnorm=I=-16:TP=-1.5")

    def clean_txt(s):
        s = re.sub(r"\s+", " ", str(s or "")).strip()
        return s.replace("...", ".").replace("—", ", ").replace("–", ", ")

    def build_lesson_script(les):
        parts = []
        if les.get("title_ta"):
            parts.append(clean_txt(les["title_ta"]) + ".")
        if les.get("verse_ta"):
            parts.append(clean_txt(les["verse_ta"]))
        if les.get("meaning"):
            parts.append(clean_txt(les["meaning"]))
        if les.get("story_title"):
            parts.append("கதை: " + clean_txt(les["story_title"]) + ".")
        for p in (les.get("story_paragraphs") or []):
            t = clean_txt(p)
            if t: parts.append(t)
        for p in (les.get("exposition_paragraphs") or []):
            t = clean_txt(p)
            if t: parts.append(t)
        if les.get("story_moral"):
            parts.append("கதையின் நீதி: " + clean_txt(les["story_moral"]))
        if les.get("key_takeaway"):
            parts.append("முக்கியப் பாடம்: " + clean_txt(les["key_takeaway"]))
        return parts

    def chunk_units(parts, max_chars=340):
        units = []
        for p in parts:
            if len(p) <= max_chars:
                units.append((p, 0.55))
                continue
            sents = re.split(r"(?<=[.!?।|])\s+", p)
            buf = ""
            for s in sents:
                if buf and len(buf) + len(s) + 1 > max_chars:
                    units.append((buf.strip(), 0.38))
                    buf = s
                else:
                    buf = (buf + " " + s).strip()
            if buf:
                units.append((buf.strip(), 0.55))
        return units

    def trim_edges(wav, sr_val):
        amp = 10.0 ** (-42.0 / 20.0)
        idx = np.where(np.abs(wav) > amp)[0]
        if len(idx) == 0:
            return wav
        return wav[max(0, int(idx[0]) - int(0.04 * sr_val)):min(len(wav), int(idx[-1]) + int(0.09 * sr_val))]

    raw_dir = Path("/content/ab_raw")
    out_dir = Path("/content/ab_out")
    raw_dir.mkdir(exist_ok=True)
    out_dir.mkdir(exist_ok=True)

    lessons_all = []
    for ci, ch in enumerate(book_data.get("chapters") or []):
        chn = ch.get("num") or ch.get("ch_num") or (ci + 1)
        for li, les in enumerate(ch.get("lessons") or []):
            code = str(les.get("code") or f"{chn}.{li+1}").replace(" ", "")
            lessons_all.append((code, les))

    log(f"Book {book_key}: {len(lessons_all)} lessons total | voice={voice_name} | steps={steps}")
    manifest_lessons = {}
    done_cnt = 0
    for idx, (code, les) in enumerate(lessons_all):
        if max_lessons > 0 and done_cnt >= max_lessons:
            log(f"Reached max_lessons={max_lessons}; stopping cleanly.")
            break
        fname = f"book{book_key}_{code.replace('.', '_')}_ta.mp3"
        if fname in existing:
            log(f"  [SKIP] {idx+1}/{len(lessons_all)} {fname} already on Drive")
            continue
        parts = build_lesson_script(les)
        units = chunk_units(parts)
        if not units:
            continue
        t_les = time.time()
        chunks = []
        for ui, (blk, pause_s) in enumerate(units):
            if voice_name == "lotus_trained_omnivoice_ta":
                a = ov.generate(
                    text=blk, language="ta", ref_audio=ref_p, ref_text=ref_t,
                    speed=float(vc.get("speed", 0.95)), num_step=steps, guidance_scale=gs,
                    seed=4200 + idx * 97 + ui * 31,
                )
            else:
                est_dur = round(max(2.2, len(blk) / cps), 1)
                a = ov.generate(
                    text=blk, language="ta", ref_audio=ref_p, ref_text=ref_t,
                    duration=est_dur, num_step=steps, guidance_scale=gs,
                    position_temperature=ptemp, seed=4200 + idx * 97 + ui * 31,
                )
            wp = raw_dir / f"u{ui:02d}.wav"
            save_audio(str(wp), a[0], sr)
            w, _ = sf.read(str(wp), dtype="float32")
            if w.ndim > 1: w = w.mean(axis=1)
            w = trim_edges(w, sr)
            mx = float(np.max(np.abs(w))) if len(w) else 0.0
            if mx > 0.01: w = w * (0.85 / mx)
            chunks.append(w)
            chunks.append(np.zeros(int(sr * pause_s), dtype=np.float32))
            log(f"    [heartbeat] {code}: unit {ui+1}/{len(units)} ({time.time()-t_les:.0f}s)")

        joined = raw_dir / f"{code}_joined.wav"
        sf.write(str(joined), np.concatenate(chunks), sr)
        out_mp3 = out_dir / fname
        af = base_af if abs(post_tempo - 1.0) < 0.01 else f"atempo={post_tempo:.2f},{base_af}"
        sh(f'ffmpeg -y -i "{joined}" -af "{af}" -c:a libmp3lame -b:a 128k "{out_mp3}" -loglevel error')
        dur_s = float(sh(f'ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1:nokey=1 "{out_mp3}"').stdout.strip() or "0")

        # Direct cloud-to-cloud upload to Google Drive
        sh(f'rclone --config {RCONF} copy "{out_mp3}" "{gdrive_dest}/" --drive-use-trash=false')
        r_lnk = sh(f'rclone --config {RCONF} link "{gdrive_dest}/{fname}"', check=False)
        drive_url = r_lnk.stdout.strip().splitlines()[-1] if r_lnk.returncode == 0 and r_lnk.stdout.strip() else ""
        mins, secs = divmod(int(round(dur_s)), 60)
        manifest_lessons[code] = {
            "id": code,
            "title_ta": les.get("title_ta", ""),
            "title_en": les.get("title_en", ""),
            "ta": {
                "voice": voice_name,
                "duration_sec": round(dur_s, 1),
                "duration_label": f"{mins}:{secs:02d}",
                "drive_file": fname,
                "drive_url": drive_url,
            },
        }
        # Cleanup per-lesson temp files to keep Colab disk clean
        for f in raw_dir.glob("*.wav"):
            f.unlink(missing_ok=True)
        out_mp3.unlink(missing_ok=True)
        done_cnt += 1
        log(f"  [UPLOADED] {idx+1}/{len(lessons_all)} {fname} ({mins}:{secs:02d}, took {time.time()-t_les:.0f}s)")

    out_json = Path("/content/manifest_out.json")
    out_json.write_text(json.dumps({"book_key": book_key, "voice": voice_name, "gdrive_dest": gdrive_dest, "lessons": manifest_lessons}, ensure_ascii=False, indent=2), encoding="utf-8")
    log(f"AUDIOBOOK_DONE_SENTINEL book={book_key} uploaded={done_cnt}")
finally:
    if os.path.exists(RCONF):
        os.remove(RCONF)
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--book", required=True, help="Book key (e.g. 12)")
    ap.add_argument("--account", required=True, help="Colab account name (e.g. nagaraj957)")
    ap.add_argument("--max-lessons", type=int, default=0, help="Limit lessons (0 = all)")
    ap.add_argument("--gpu", default="t4", help="Preferred GPU (t4 or l4)")
    ap.add_argument("--sid", default="", help="Reuse an existing Colab session id")
    args = ap.parse_args()

    vmap = json.loads(VOICE_MAP_PATH.read_text(encoding="utf-8"))["books"]
    if args.book not in vmap:
        raise SystemExit(f"Book {args.book} not found in audiobook_voice_map.json")
    binfo = vmap[args.book]
    book_json = REPO_ROOT / f"data/books/book{args.book}.json"
    if not book_json.exists():
        raise SystemExit(f"Missing {book_json}")

    voice_ta = binfo["voice_ta"]
    ref_file = "guru_ta_38_ref.wav" if voice_ta == "guru_ta_38" else "lotus_canonical_ref.wav"
    ref_path = PRESETS_DIR / ref_file
    if not ref_path.exists():
        # Check Lotus alternate local location
        alt = Path("/home/shishyan/GuruKulaDesam_Local/Models/Lotus_OmniVoice_Merged") / ref_file
        if alt.exists():
            ref_path = alt
        else:
            raise SystemExit(f"Missing ref audio {ref_file}")

    cred = ACCOUNTS_DIR / f"{args.account}_adc.json"
    cfg = ACCOUNTS_DIR / f"{args.account}_sessions.json"
    env = os.environ.copy()
    env["GOOGLE_APPLICATION_CREDENTIALS"] = str(cred)
    base_cmd = [COLAB_BIN, "--auth", "adc", "--config", str(cfg)]

    sid = args.sid.strip() or None
    if sid:
        print(f"[{time.strftime('%H:%M:%S')}] Reusing existing Colab session {sid} on {args.account} for Book {args.book} ({voice_ta})...", flush=True)
    else:
        print(f"[{time.strftime('%H:%M:%S')}] Provisioning Colab GPU ({args.gpu}) on {args.account} for Book {args.book} ({voice_ta})...", flush=True)
        gpu_order = []
        for g in (args.gpu, "g4", "l4", "a100", "t4"):
            if g not in gpu_order:
                gpu_order.append(g)
        for ca in [["new", "--gpu", g] for g in gpu_order]:
            r = subprocess.run(base_cmd + ca, env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=180)
            if r.returncode != 0:
                print(f"  skip {' '.join(ca)}: rc={r.returncode}", flush=True)
                continue
            m = re.search(r"Creating session '([a-f0-9]+)'", r.stdout)
            if m:
                sid = m.group(1)
                print(f"PROVISIONED {args.account} ({' '.join(ca[1:])}) SID={sid}", flush=True)
                break
        if not sid:
            raise RuntimeError(f"Could not provision GPU/CPU on {args.account}")

    gdrive_dest = f"{GDRIVE_ROOT}/Book{args.book}"
    with tempfile.TemporaryDirectory(prefix=f"gkd_ab_{args.book}_") as tmp:
        tp = Path(tmp)
        stage = tp / "stage"
        (stage / "voicestudio_pkg").mkdir(parents=True)
        (stage / "presets").mkdir(parents=True)
        shutil.copytree(VOICESTUDIO_PKG, stage / "voicestudio_pkg/omnivoice")
        shutil.copy2(PRESETS_JSON, stage / "presets/presets.json")
        shutil.copy2(ref_path, stage / f"presets/{ref_file}")
        shutil.copy2(book_json, stage / "book.json")
        shutil.copy2(RCLONE_CONF, stage / "rclone.conf")
        (stage / "job_cfg.json").write_text(json.dumps({
            "book_key": args.book,
            "voice_ta": voice_ta,
            "gdrive_dest": gdrive_dest,
            "max_lessons": args.max_lessons,
        }), encoding="utf-8")

        tar_p = tp / "ab_inputs.tar.gz"
        subprocess.run(["tar", "-czf", str(tar_p), "-C", str(stage), "voicestudio_pkg", "presets", "book.json", "rclone.conf", "job_cfg.json"], check=True)
        runner = tp / "run_ab.py"
        runner.write_text(REMOTE_SCRIPT, encoding="utf-8")

        try:
            import fcntl as _ufcntl
            time.sleep(4)
            with open("/tmp/gkd_colab_upload.lock", "w") as _ulf:
                _ufcntl.flock(_ulf, _ufcntl.LOCK_EX)
                try:
                    subprocess.run(base_cmd + ["upload", "-s", sid, str(tar_p), "/content/ab_inputs.tar.gz"], env=env, check=True)
                finally:
                    _ufcntl.flock(_ulf, _ufcntl.LOCK_UN)
            time.sleep(6)
            txt = ""
            for tr in range(1, 4):
                p = subprocess.Popen(base_cmd + ["exec", "-s", sid, "--timeout", "0", "-f", str(runner)], env=env, text=True, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, bufsize=1)
                full_out = []
                for ln in p.stdout:
                    sys.stdout.write(ln)
                    sys.stdout.flush()
                    full_out.append(ln)
                    if "RuntimeError: Connection was lost." in ln:
                        try: p.wait(timeout=8)
                        except subprocess.TimeoutExpired: p.kill()
                        break
                p.wait()
                txt = "".join(full_out)
                if "AUDIOBOOK_DONE_SENTINEL" in txt:
                    break
                if "RuntimeError: Connection was lost." in txt and tr < 3:
                    print(f"Retrying exec after socket reset (attempt {tr+1}/3)...", flush=True)
                    time.sleep(8)
                    continue
                break
            if "AUDIOBOOK_DONE_SENTINEL" not in txt:
                raise RuntimeError(f"Book {args.book} Colab synthesis did not hit sentinel!")

            local_m = tp / "manifest_out.json"
            subprocess.run(base_cmd + ["download", "-s", sid, "/content/manifest_out.json", str(local_m)], env=env, check=True)
            res = json.loads(local_m.read_text(encoding="utf-8"))

            # Merge cleanly into data/book_audio.json (locked for concurrent GPU workers)
            import fcntl
            with open("/tmp/gkd_book_audio.lock", "w") as lf:
                fcntl.flock(lf, fcntl.LOCK_EX)
                try:
                    ba = json.loads(BOOK_AUDIO_PATH.read_text(encoding="utf-8")) if BOOK_AUDIO_PATH.exists() else {"version": "1.0", "engine": "k2-fsa/OmniVoice", "books": {}}
                    bk_entry = ba["books"].setdefault(str(args.book), {
                        "folder": f"Book{args.book}",
                        "gdrive_folder_url": "",
                        "lessons_count": 0,
                        "total_duration_min": 0.0,
                        "lessons": {},
                    })
                    bk_entry["lessons"].update(res.get("lessons", {}))
                    bk_entry["lessons_count"] = len(bk_entry["lessons"])
                    total_sec = sum(float(v.get("ta", {}).get("duration_sec", 0)) for v in bk_entry["lessons"].values())
                    bk_entry["total_duration_min"] = round(total_sec / 60.0, 1)
                    BOOK_AUDIO_PATH.write_text(json.dumps(ba, ensure_ascii=False, indent=2), encoding="utf-8")
                    print(f"MERGED Book {args.book}: {bk_entry['lessons_count']} lessons, {bk_entry['total_duration_min']} min", flush=True)
                finally:
                    fcntl.flock(lf, fcntl.LOCK_UN)
        finally:
            print(f"Stopping Colab session {sid} ({args.account})...", flush=True)
            subprocess.run(base_cmd + ["stop", "-s", sid], env=env, check=False)


if __name__ == "__main__":
    main()
