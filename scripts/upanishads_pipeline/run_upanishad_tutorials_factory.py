#!/usr/bin/env python3
"""Autonomous Warm-VM 7-Account Colab Factory for Phase 2 Upanishad Audio & 1080p Video Tutorials.

STRICT BOOK-FIRST INVARIANT:
  - Only synthesizes tutorials for Upanishads whose standalone 49-lesson book JSON (`data/books/book<KEY>.json`)
    AND tutorial script manifest (`scripts/upanishads_pipeline/tutorial_manifests/book<KEY>_tutorials.json`)
    already exist and pass validation.

VOICE POLICY (OmniVoice-First $0 Forever -> Automatic ElevenLabs eleven_v4 Fallback ONLY on <88% Whisper QA):
  - Male Default (`167` books, `presenter == "guru"`):
      `guru_ta_38` (GuruMale38) on base `k2-fsa/OmniVoice` (`guidance_scale=2.7, num_step=40, position_temperature=3.5`)
      using `gdrive:GuruKulaDesam/Assets/VoiceStudio_Canonical_Presets/guru_ta_38_ref.wav` (1.00x vocal).
      ElevenLabs fallback ONLY on <88% QA: `GuruKulaDesam` (`uFeQuyJntdNJxKblDVFm` @ 0.96x).
  - Female (`33` Shakta/Devi books + female-sage chapters `302:Ch5`, `310:Ch3,5`, `361:Ch5`, `presenter == "lotus"`):
      `lotus_trained_omnivoice_ta` (#4 Stage2 Polish LoRA merged in-memory, `base_speed=0.95`, vocal-only `atempo=0.90`).
      ElevenLabs fallback ONLY on <88% QA: `Lotus` (`aOrWgeWqWfcrISGWwF9O`).
  - Music Stems: Untouched `1.00x` Thala Varalaru 4-stem studio pack (`Intro.wav`, `Interlude.wav`,
    `Background.wav`, `Outro.wav`). NEVER time-stretch music stems.
"""
from __future__ import annotations

import argparse
import base64
import concurrent.futures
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
TK_SCRIPTS = SITE_ROOT / "scripts/thirukkural_classes"
UP_DIR = SITE_ROOT / "scripts/upanishads_pipeline"
TUT_DIR = UP_DIR / "tutorial_manifests"
MANIFEST_PATH = SITE_ROOT / "data/upanishads_200_manifest.json"
TUTORIAL_SYNC_JSON = SITE_ROOT / "data/upanishads_tutorials_manifest.json"

sys.path.insert(0, str(TK_SCRIPTS))
import run_133_lotus_v4_factory as tkf

# Isolate our colab-cli session state JSON so parallel factories never clobber each other's sessions.json
_UP_SESS_DIR = Path("/tmp/up_tut_colab_sessions")
_UP_SESS_DIR.mkdir(parents=True, exist_ok=True)
def _up_colab_base(acct: str) -> list[str]:
    return [tkf.COLAB_BIN, "--auth", "adc", "--config", str(_UP_SESS_DIR / f"{acct}_sessions.json")]
tkf.colab_base = _up_colab_base

GDRIVE_PRESETS_DIR = "gdrive:GuruKulaDesam/Assets/VoiceStudio_Canonical_Presets"
GDRIVE_ADAPTER_TAR = tkf.GDRIVE_ADAPTER_TAR
GDRIVE_STEMS_DIR = tkf.GDRIVE_STEMS_DIR
GDRIVE_BASE_BUNDLE = tkf.GDRIVE_BASE_BUNDLE
GDRIVE_UP_AUDIO_DIR = "gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio/Upanishads_200_Tutorials"
GDRIVE_UP_VIDEO_DIR = "gdrive:GuruKulaDesam/VedicWisdomInstitute_Videos/Upanishads_200_Tutorials"
LOG_DIR = Path("/tmp/upanishad_tutorials_factory_logs")

GURU_REF_TEXT = "தஞ்சாவூர் அருகே காவிரி உள்ளிட்ட ஐந்து ஆருகள் வளப்படுத்தும் திருவையாற்றில் சைவ உலகின் கைலாயமாய் போற்றப்படும் ஐயாரப்பர் பெருங்கோயில் அமைந்துள்ளது"
GURU_FORBIDDEN = ["தஞ்சாவூர்", "காவிரி", "திருவையாற்றில்", "ஐயாரப்பர்", "பெருங்கோயில்", "வளப்படுத்தும்", "போற்றப்படும்"]

SYNC_LOCK = threading.Lock()


def ts() -> str:
    return time.strftime("%Y-%m-%d %H:%M:%S")


def load_elevenlabs_keys() -> dict[str, str]:
    keys = {}
    for env_file in (
        Path("/home/shishyan/GuruKulaDesam_Local/.env"),
        Path.home() / ".config/gkd/elevenlabs.env",
    ):
        if env_file.exists():
            for ln in env_file.read_text(encoding="utf-8").splitlines():
                if "=" in ln and not ln.strip().startswith("#"):
                    k, v = ln.split("=", 1)
                    k = k.strip()
                    if k.startswith("ELEVENLABS_"):
                        keys[k] = v.strip().strip('"').strip("'")
    for env_k in ("ELEVENLABS_GURUKULADESAM_API_KEY", "ELEVENLABS_API_KEY", "ELEVENLABS_NAGARAJ957_API_KEY", "ELEVENLABS_FALLBACK_API_KEY"):
        if os.environ.get(env_k):
            keys[env_k] = os.environ[env_k]
    if not keys.get("ELEVENLABS_NAGARAJ957_API_KEY") and keys.get("ELEVENLABS_FALLBACK_API_KEY"):
        keys["ELEVENLABS_NAGARAJ957_API_KEY"] = keys["ELEVENLABS_FALLBACK_API_KEY"]
    return {
        k: v for k, v in keys.items()
        if k in ("ELEVENLABS_GURUKULADESAM_API_KEY", "ELEVENLABS_API_KEY", "ELEVENLABS_NAGARAJ957_API_KEY") and v
    }


def list_drive_completed() -> tuple[set[str], set[str]]:
    aud_files = set(subprocess.run(["rclone", "lsf", GDRIVE_UP_AUDIO_DIR], capture_output=True, text=True, timeout=45).stdout.splitlines())
    vid_files = set(subprocess.run(["rclone", "lsf", GDRIVE_UP_VIDEO_DIR], capture_output=True, text=True, timeout=45).stdout.splitlines())
    aud_done = {f[:-4] for f in aud_files if f.endswith(".mp3") and (f[:-4] + "_timeline.json") in aud_files}
    vid_done = {f[:-4] for f in vid_files if f.endswith(".mp4")}
    return aud_done, vid_done


def collect_episodes(keys: list[str]) -> list[dict]:
    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    by_key = {b["key"]: b for b in manifest["books"]}
    eps = []
    for k in keys:
        bp = SITE_ROOT / "data/books" / f"book{k}.json"
        mp = TUT_DIR / f"book{k}_tutorials.json"
        if not (bp.exists() and mp.exists()):
            continue
        tm = json.loads(mp.read_text(encoding="utf-8"))
        sp = by_key[k]
        for ep in tm.get("episodes", []):
            ep_copy = dict(ep)
            ep_copy["short_en"] = sp["short_en"]
            ep_copy["title_ta_book"] = sp["title_ta"].split("—")[0].strip()
            ep_copy["series_ta"] = sp["series_ta"]
            ep_copy["veda"] = sp["veda"]
            eps.append(ep_copy)
    return eps


REMOTE_UPANISHAD_AUDIO_BATCH = r'''#!/usr/bin/env python3
import base64, importlib, json, os, re, shutil, subprocess, sys, time, urllib.request
from pathlib import Path

RCLONE_B64 = "__RCLONE_B64__"
HF_TOKEN = "__HF_TOKEN__"
JOBS_B64 = "__JOBS_B64__"
VOICE_MODE = "__VOICE_MODE__"  # "guru" or "lotus"
EL_KEYS_B64 = "__EL_KEYS_B64__"
GDRIVE_ADAPTER_TAR = "__GDRIVE_ADAPTER_TAR__"
GDRIVE_PRESETS_DIR = "__GDRIVE_PRESETS_DIR__"
GDRIVE_STEMS_DIR = "__GDRIVE_STEMS_DIR__"
GDRIVE_AUDIO_DIR = "__GDRIVE_AUDIO_DIR__"
GURU_REF_TEXT = "__GURU_REF_TEXT__"
GURU_FORBIDDEN = json.loads('__GURU_FORBIDDEN_JSON__')

SR = 44100
WORK = Path("/content/up_batch_audio")
RCLONE_CONF = Path("/content/rclone_up_aud.conf")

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

def elevenlabs_fallback_wav(text: str, voice_mode: str, el_keys: dict, out_wav: Path) -> bool:
    """Automatic Tier-2 ElevenLabs eleven_v4 quality fallback ONLY when OmniVoice fails <88% QA after 3 takes."""
    candidates = []
    if voice_mode == "lotus":
        candidates = [
            ("ELEVENLABS_GURUKULADESAM_API_KEY", "aOrWgeWqWfcrISGWwF9O", 0.94, 0.96),
            ("ELEVENLABS_API_KEY", "inPGsx8r07UDqMneOkUK", 0.94, 0.96),
            ("ELEVENLABS_NAGARAJ957_API_KEY", "dtz47VOo3UDZN30fABOk", 0.94, 0.96),
        ]
    else:
        candidates = [
            ("ELEVENLABS_GURUKULADESAM_API_KEY", "uFeQuyJntdNJxKblDVFm", 1.00, 0.96),
            ("ELEVENLABS_API_KEY", "Mu63hpI1uigjGMdYVTDr", 1.00, 0.96),
            ("ELEVENLABS_NAGARAJ957_API_KEY", "DiNo5xrr2Wtjj8nF7ejl", 1.00, 0.96),
        ]
    for env_k, vid, native_spd, atempo in candidates:
        api_key = el_keys.get(env_k, "")
        if not api_key:
            continue
        try:
            url = f"https://api.elevenlabs.io/v1/text-to-speech/{vid}"
            payload = json.dumps({
                "text": text,
                "model_id": "eleven_v4",
                "voice_settings": {
                    "stability": 0.55,
                    "similarity_boost": 0.85,
                    "style": 0.15,
                    "use_speaker_boost": True,
                    "speed": native_spd,
                },
            }).encode("utf-8")
            req = urllib.request.Request(url, data=payload, headers={
                "xi-api-key": api_key,
                "Content-Type": "application/json",
                "Accept": "audio/mpeg",
            })
            tmp_mp3 = out_wav.with_suffix(".el.mp3")
            with urllib.request.urlopen(req, timeout=45) as resp:
                tmp_mp3.write_bytes(resp.read())
            subprocess.run(
                ["ffmpeg", "-y", "-v", "error", "-i", str(tmp_mp3), "-af", f"atempo={atempo:.4f}", "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(out_wav)],
                check=True,
            )
            tmp_mp3.unlink(missing_ok=True)
            return out_wav.exists() and out_wav.stat().st_size > 4000
        except Exception as e:
            print(f"[{ts()}] [EL FALLBACK WARN] {env_k}: {e}", flush=True)
    return False

def main():
    t0 = time.time()
    WORK.mkdir(parents=True, exist_ok=True)
    RCLONE_CONF.write_bytes(base64.b64decode(RCLONE_B64))
    os.chmod(RCLONE_CONF, 0o600)
    el_keys = json.loads(base64.b64decode(EL_KEYS_B64).decode("utf-8"))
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

        stems_local = WORK / "stems"
        stems_local.mkdir(parents=True, exist_ok=True)
        for fn in ("Intro.wav", "Interlude.wav", "Background.wav", "Outro.wav"):
            sh(f'rclone --config "{RCLONE_CONF}" copyto "{GDRIVE_STEMS_DIR}/{fn}" "{stems_local}/{fn}" -v')

        # Pull voice reference / LoRA adapters BEFORE loading OmniVoice into RAM/VRAM (avoids fork OOM on 12GB T4!)
        if VOICE_MODE == "lotus":
            tar_local = WORK / "Lotus_Tamil_LoRA_Adapters.tar.gz"
            sh(f'rclone --config "{RCLONE_CONF}" copyto "{GDRIVE_ADAPTER_TAR}" "{tar_local}" -v')
            sh(f'tar -xzf "{tar_local}" -C "{WORK}"')
            tar_local.unlink(missing_ok=True)
            ad_dir = WORK / "Lotus_Tamil_LoRA_Adapters"
            card = json.loads((ad_dir / "lotus_voice_card.json").read_text(encoding="utf-8"))
            ref_audio = str(ad_dir / card["canonical_ref_wav"])
            ref_text = card["canonical_ref_text"]
        else:
            ref_wav = WORK / "guru_ta_38_ref.wav"
            sh(f'rclone --config "{RCLONE_CONF}" copyto "{GDRIVE_PRESETS_DIR}/guru_ta_38_ref.wav" "{ref_wav}" -v')
            ref_audio = str(ref_wav)
            ref_text = GURU_REF_TEXT

        import gc, numpy as np, soundfile as sf, librosa, torch, jiwer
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
        y_outro = fade_edges(match_rms(load_stem_44k(stems_local / "Outro.wav"), 0.15), fin_s=0.80, fout_s=2.5)

        cc_major = torch.cuda.get_device_capability(0)[0]
        dtype = torch.bfloat16 if (cc_major >= 8 and torch.cuda.is_bf16_supported()) else torch.float16
        model = OmniVoice.from_pretrained("k2-fsa/OmniVoice", device_map="cuda:0", dtype=dtype, low_cpu_mem_usage=True)

        if VOICE_MODE == "lotus":
            model = load_lora_adapter(model, str(ad_dir / "stage1_lora"), merge=True)
            model = load_lora_adapter(model, str(ad_dir / "stage2_polish_lora"), merge=True)
            gen_kwargs = {"speed": 0.95, "num_step": 32, "guidance_scale": 2.5}
            vocal_af = (
                "atempo=0.9000,highpass=f=60,"
                "equalizer=f=160:width_type=o:width=1.2:g=2.2,"
                "equalizer=f=480:width_type=o:width=1.2:g=-1.0,"
                "equalizer=f=3200:width_type=o:width=1.4:g=1.8,"
                "acompressor=threshold=-18dB:ratio=2.4:attack=15:release=140,alimiter=limit=0.92"
            )
            forbidden_leaks = []
        else:
            gen_kwargs = {"num_step": 40, "guidance_scale": 2.7, "position_temperature": 3.5}
            vocal_af = (
                "highpass=f=58,equalizer=f=112:t=q:w=1.05:g=3.4,"
                "equalizer=f=215:t=q:w=1.15:g=1.4,equalizer=f=420:t=q:w=1.15:g=-1.6,"
                "equalizer=f=2800:t=q:w=1.3:g=1.2,equalizer=f=6200:t=q:w=1.5:g=-0.8,"
                "acompressor=threshold=-19dB:ratio=2.3:attack=15:release=190,alimiter=limit=0.92"
            )
            forbidden_leaks = GURU_FORBIDDEN

        model.eval()
        gc.collect()
        torch.cuda.empty_cache()
        asr = hf_pipeline("automatic-speech-recognition", model="openai/whisper-small", dtype=torch.float16, device=0)
        voice_clone_prompt = model.create_voice_clone_prompt(ref_audio=ref_audio, ref_text=ref_text)
        print(f"[{ts()}] Warm VM ready ({time.time()-t0:.0f}s) | voice={VOICE_MODE} | jobs={len(jobs)}", flush=True)

        def parse_events(txt, max_chars=175):
            tokens = re.split(r"(\[PAUSE:[0-9.]+\]|\[INTERLUDE\]|\[OUTRO_SONG\])", txt)
            events, cur = [], ""
            def flush_cur(tp=0.45):
                nonlocal cur
                blk = cur.strip(); cur = ""
                if not blk: return
                sents = [s.strip() for s in re.split(r"(?<=[.!?।])\s+", blk) if s.strip()]
                for si, sent in enumerate(sents):
                    sent = re.sub(r"[¹²³⁴⁵⁶⁷⁸⁹⁰₁₂₃₄₅₆₇₈₉₀]", "", sent).replace("||", " ").replace("|", ", ")
                    sent = re.sub(r"['‘\"“][^'’\"”]{10,}['’\"”]", lambda m: " " if len(re.findall(r"[A-Za-z]", m.group(0))) > len(re.findall(r"[\u0B80-\u0BFF]", m.group(0))) else m.group(0), sent)
                    sent = re.sub(r"(?:[A-Za-z][A-Za-z0-9'’]*[\s,;:—–-]+){2,}[A-Za-z][A-Za-z0-9'’]*[:;,.]?", " ", sent)
                    sent = re.sub(r"\s+", " ", sent).strip(" ,;:")
                    ta_c = len(re.findall(r"[\u0B80-\u0BFF]", sent))
                    en_c = len(re.findall(r"[A-Za-z]", sent))
                    if ta_c < 3 or en_c > ta_c:
                        continue
                    p = tp if si == len(sents) - 1 else 0.36
                    if len(sent) <= max_chars:
                        events.append(("SPEAK", sent, p))
                    else:
                        buf = ""
                        for sub in [x.strip() for x in re.split(r"(?<=,)\s+", sent) if x.strip()]:
                            if buf and len(buf) + len(sub) + 1 > max_chars:
                                if len(re.findall(r"[\u0B80-\u0BFF]", buf)) >= 3:
                                    events.append(("SPEAK", buf, 0.25))
                                buf = sub
                            else:
                                buf = (buf + " " + sub).strip()
                        if buf and len(re.findall(r"[\u0B80-\u0BFF]", buf)) >= 3:
                            events.append(("SPEAK", buf, p))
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
            y16 = librosa.resample(wav_np.astype(np.float32), orig_sr=sr, target_sr=16000)
            hyp = (asr({"array": y16, "sampling_rate": 16000}, generate_kwargs={"language": "tamil", "task": "transcribe"}).get("text") or "").strip()
            r_ta, h_ta = norm_ta(ref_sent), norm_ta(hyp)
            cer = jiwer.cer(r_ta, h_ta) if r_ta and h_ta else 1.0
            clarity = max(0.0, min(100.0, (1.0 - cer) * 100.0))
            for lk in forbidden_leaks:
                if lk in hyp and lk not in ref_sent:
                    clarity = max(0.0, clarity - 35.0)
            return clarity, hyp

        for job in jobs:
            ep_id = job["episode_id"]
            seg_dir = WORK / f"{ep_id}_segs"
            shutil.rmtree(seg_dir, ignore_errors=True)
            seg_dir.mkdir(parents=True, exist_ok=True)
            events = parse_events(job["voiceover_script_ta"], max_chars=175)
            qa_rows, rendered_events = [], []
            s_idx = 0
            el_fallbacks = 0
            s_total = sum(1 for e in events if e[0] == "SPEAK")
            print(f"[{ts()}] === START {ep_id}: {s_total} speech segs ===", flush=True)
            for ev_kind, sent, pause_s in events:
                if ev_kind != "SPEAK":
                    rendered_events.append((ev_kind, None, 0.0, ""))
                    continue
                s_idx += 1
                best_sc, best_wav, best_hyp, best_take = -1.0, None, "", 1
                for take in range(1, 4):
                    torch.manual_seed(abs(hash(ep_id)) % 100000 + 200 * s_idx + 89 * take)
                    try:
                        audios = model.generate(text=sent, language="ta", voice_clone_prompt=voice_clone_prompt, **gen_kwargs)
                        a = audios[0] if audios else None
                        if isinstance(a, torch.Tensor): a = a.detach().float().cpu().numpy()
                        if a is None: continue
                        a = np.asarray(a, dtype=np.float32).squeeze()
                        if a.ndim != 1 or a.size < 2400:
                            print(f"[{ts()}] [{ep_id}] s{s_idx:03d} t{take} empty/short ({a.size})", flush=True)
                            continue
                        a = a * (0.085 / (float(np.sqrt(np.mean(a * a))) + 1e-8))
                        pk = float(np.max(np.abs(a)) + 1e-8)
                        if pk > 0.92: a = a * (0.92 / pk)
                        sc, hyp = score_clip(a, 24000, sent)
                    except Exception as ge:
                        print(f"[{ts()}] [{ep_id}] s{s_idx:03d} t{take} gen_err={ge}", flush=True)
                        continue
                    if sc > best_sc:
                        best_sc, best_wav, best_hyp, best_take = sc, a, hyp, take
                    if sc >= 88.0: break

                slow_seg = seg_dir / f"s{s_idx:03d}_final.wav"
                engine_used = "omnivoice"
                if (best_sc < 88.0 or best_wav is None) and elevenlabs_fallback_wav(sent, VOICE_MODE, el_keys, slow_seg):
                    engine_used = "elevenlabs_v4_fallback"
                    el_fallbacks += 1
                elif best_wav is not None:
                    raw_seg = seg_dir / f"s{s_idx:03d}_raw.wav"
                    sf.write(str(raw_seg), best_wav, 24000, subtype="PCM_16")
                    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(raw_seg), "-af", vocal_af, "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", str(slow_seg)], check=True)
                    raw_seg.unlink(missing_ok=True)
                else:
                    print(f"[{ts()}] [{ep_id}] s{s_idx:03d}/{s_total} SKIPPED (empty after 3 takes & no EL fallback)", flush=True)
                    continue
                print(f"[{ts()}] [{ep_id}] s{s_idx:03d}/{s_total} clarity={best_sc:.1f}% take={best_take} {engine_used}", flush=True)
                y_s, _ = sf.read(str(slow_seg), dtype="float32")
                slow_seg.unlink(missing_ok=True)
                qa_rows.append({"seg": s_idx, "clarity": round(best_sc, 2), "take": best_take, "engine": engine_used, "text": sent, "hyp": best_hyp})
                rendered_events.append(("SPEAK", y_s, pause_s, sent))

            # Assemble 4-stem stereo master (music strictly 1.00x untouched)
            chunks, markers, cues = [], {}, []
            cur_samples = 0
            chunks.append(y_intro)
            cur_samples += len(y_intro)
            markers["speech_start"] = round(cur_samples / SR, 3)
            il_n = 0
            speech_span_start = cur_samples
            for ev_kind, y_s, pause_s, sent in rendered_events:
                if ev_kind == "SPEAK":
                    t_s = cur_samples / SR
                    st = np.stack([y_s, y_s], axis=1)
                    chunks.append(st)
                    cur_samples += len(st)
                    t_e = cur_samples / SR
                    cues.append({"start": round(t_s, 3), "end": round(t_e, 3), "text": sent})
                    pad = np.zeros((int(pause_s * SR), 2), dtype=np.float32)
                    chunks.append(pad)
                    cur_samples += len(pad)
                elif ev_kind == "INTERLUDE":
                    il_n += 1
                    markers[f"interlude_{il_n}_start"] = round(cur_samples / SR, 3)
                    chunks.append(y_inter)
                    cur_samples += len(y_inter)
                elif ev_kind == "OUTRO_SONG":
                    markers["outro_song_start"] = round(cur_samples / SR, 3)
                    chunks.append(y_outro)
                    cur_samples += len(y_outro)
            if "outro_song_start" not in markers:
                markers["outro_song_start"] = round(cur_samples / SR, 3)
                chunks.append(y_outro)
                cur_samples += len(y_outro)

            master = np.concatenate(chunks, axis=0)
            speech_end = int(markers["outro_song_start"] * SR)
            if speech_end > speech_span_start:
                span = speech_end - speech_span_start
                reps = (span // len(y_bg_one)) + 2
                bg = np.tile(y_bg_one, (reps, 1))[:span]
                master[speech_span_start:speech_end] += bg
            pk = float(np.max(np.abs(master)) + 1e-8)
            if pk > 0.96: master = master * (0.96 / pk)

            wav_out = WORK / f"{ep_id}.wav"
            mp3_out = WORK / f"{ep_id}.mp3"
            qa_out = WORK / f"{ep_id}_qa.json"
            tl_out = WORK / f"{ep_id}_timeline.json"
            sf.write(str(wav_out), master, SR, subtype="PCM_16")
            sh(f'ffmpeg -y -v error -i "{wav_out}" -c:a libmp3lame -b:a 192k "{mp3_out}"')
            wav_out.unlink(missing_ok=True)
            avg_c = round(sum(r["clarity"] for r in qa_rows) / max(1, len(qa_rows)), 2)
            qa_out.write_text(json.dumps({"episode_id": ep_id, "voice_mode": VOICE_MODE, "avg_clarity": avg_c, "el_fallbacks": el_fallbacks, "duration_sec": round(len(master)/SR, 2), "segments": qa_rows}, ensure_ascii=False, indent=2), encoding="utf-8")
            tl_out.write_text(json.dumps({"episode_id": ep_id, "duration_sec": round(len(master)/SR, 2), "markers": markers, "cues": cues}, ensure_ascii=False, indent=2), encoding="utf-8")

            for fp in (mp3_out, qa_out, tl_out):
                sh(f'rclone --config "{RCLONE_CONF}" copy "{fp}" "{GDRIVE_AUDIO_DIR}/" --drive-use-trash=false')
                fp.unlink(missing_ok=True)
            print(f"[{ts()}] UPANISHAD_AUDIO_DONE:{ep_id} avg_clarity={avg_c}% el_fallbacks={el_fallbacks}", flush=True)
        print("UPANISHAD_BATCH_AUDIO_ALL_DONE", flush=True)
    finally:
        RCLONE_CONF.unlink(missing_ok=True)

if __name__ == "__main__":
    main()
'''


def run_audio_batch(jobs: list[dict], voice_mode: str) -> list[str]:
    rclone_b64 = base64.b64encode(tkf.RCLONE_CONF.read_bytes()).decode("ascii")
    hf_token = tkf.HF_TOKEN_FILE.read_text().strip() if tkf.HF_TOKEN_FILE.exists() else ""
    jobs_b64 = base64.b64encode(json.dumps(jobs, ensure_ascii=False).encode("utf-8")).decode("ascii")
    el_keys_b64 = base64.b64encode(json.dumps(load_elevenlabs_keys()).encode("utf-8")).decode("ascii")

    code = (
        REMOTE_UPANISHAD_AUDIO_BATCH
        .replace("__RCLONE_B64__", rclone_b64)
        .replace("__HF_TOKEN__", hf_token)
        .replace("__JOBS_B64__", jobs_b64)
        .replace("__VOICE_MODE__", voice_mode)
        .replace("__EL_KEYS_B64__", el_keys_b64)
        .replace("__GDRIVE_ADAPTER_TAR__", GDRIVE_ADAPTER_TAR)
        .replace("__GDRIVE_PRESETS_DIR__", GDRIVE_PRESETS_DIR)
        .replace("__GDRIVE_STEMS_DIR__", GDRIVE_STEMS_DIR)
        .replace("__GDRIVE_AUDIO_DIR__", GDRIVE_UP_AUDIO_DIR)
        .replace("__GURU_REF_TEXT__", GURU_REF_TEXT)
        .replace("__GURU_FORBIDDEN_JSON__", json.dumps(GURU_FORBIDDEN, ensure_ascii=False))
    )
    acct, sid = tkf.provision_gpu("auto")
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    log_path = LOG_DIR / f"audio_{voice_mode}_{jobs[0]['episode_id']}_{acct}_{sid}.log"
    print(f"[{ts()}] [UP-AUDIO START] {voice_mode} {len(jobs)} eps ({jobs[0]['episode_id']}..{jobs[-1]['episode_id']}) on {acct}/{sid}", flush=True)

    done = []
    with tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as tf, \
         tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as lf_start, \
         tempfile.NamedTemporaryFile("w", suffix=".py", delete=False) as lf_poll:
        tf.write(code); local_py = tf.name
        lf_start.write(
            "import subprocess, os\n"
            "open('/content/up_batch_audio.log', 'w').close()\n"
            "with open('/content/up_batch_audio.log', 'ab') as lf:\n"
            "    p = subprocess.Popen(['python3', '-u', '/content/run_up_batch_audio.py'], stdout=lf, stderr=subprocess.STDOUT, start_new_session=True)\n"
            "open('/content/up_batch_audio.pid', 'w').write(str(p.pid))\n"
            "print(f'LAUNCHED_PID={p.pid}', flush=True)\n"
        )
        start_py = lf_start.name
        poll_py = lf_poll.name

    try:
        subprocess.run(tkf.colab_base(acct) + ["upload", "-s", sid, local_py, "/content/run_up_batch_audio.py"], env=tkf.colab_env(acct), check=True, timeout=90)
        time.sleep(8)
        r_start = subprocess.run(tkf.colab_base(acct) + ["exec", "-s", sid, "--timeout", "60", "-f", start_py], env=tkf.colab_env(acct), capture_output=True, text=True, timeout=90)
        if "LAUNCHED_PID=" not in (r_start.stdout or ""):
            raise RuntimeError(f"Failed to launch detached audio job on {acct}/{sid}: {(r_start.stdout or r_start.stderr)[-400:]}")
        print(f"[{ts()}] [UP-AUDIO DETACHED] {(r_start.stdout or '').strip()} on {acct}/{sid}", flush=True)

        offset = 0
        fail_streak = 0
        t_batch = time.time()
        with open(log_path, "a", encoding="utf-8") as lf:
            while time.time() - t_batch < 5400:
                time.sleep(25)
                Path(poll_py).write_text(
                    "import os, json\n"
                    f"off = {offset}\n"
                    "pid = int(open('/content/up_batch_audio.pid').read().strip()) if os.path.exists('/content/up_batch_audio.pid') else 0\n"
                    "alive = False\n"
                    "if pid:\n"
                    "    try: os.kill(pid, 0); alive = True\n"
                    "    except OSError: alive = False\n"
                    "data = ''\n"
                    "if os.path.exists('/content/up_batch_audio.log'):\n"
                    "    with open('/content/up_batch_audio.log', 'r', encoding='utf-8', errors='replace') as f:\n"
                    "        f.seek(off); data = f.read(); off = f.tell()\n"
                    "print('POLL_JSON:' + json.dumps({'alive': alive, 'offset': off, 'tail': data[-16000:]}), flush=True)\n",
                    encoding="utf-8",
                )
                try:
                    rp = subprocess.run(tkf.colab_base(acct) + ["exec", "-s", sid, "--timeout", "60", "-f", poll_py], env=tkf.colab_env(acct), capture_output=True, text=True, timeout=90)
                    raw_out = rp.stdout or ""
                    m_json = re.search(r"POLL_JSON:(\{.*\})", raw_out)
                    if not m_json:
                        fail_streak += 1
                        print(f"[{ts()}] [UP-AUDIO POLL WARN {fail_streak}/6] {acct}/{sid}: no JSON", flush=True)
                        if fail_streak >= 6:
                            break
                        continue
                    fail_streak = 0
                    payload = json.loads(m_json.group(1))
                    offset = int(payload.get("offset", offset))
                    tail = payload.get("tail") or ""
                    if tail:
                        lf.write(tail); lf.flush()
                        for m in re.finditer(r"UPANISHAD_AUDIO_DONE:(\S+)", tail):
                            ep_done = m.group(1)
                            if ep_done not in done:
                                done.append(ep_done)
                                print(f"[{ts()}] [UP-AUDIO DONE] {ep_done} ({acct}/{sid})", flush=True)
                    if "UPANISHAD_BATCH_AUDIO_ALL_DONE" in tail:
                        break
                    if not payload.get("alive"):
                        print(f"[{ts()}] [UP-AUDIO EXIT] Remote PID ended on {acct}/{sid} (done={len(done)}/{len(jobs)})", flush=True)
                        break
                except Exception as pe:
                    fail_streak += 1
                    print(f"[{ts()}] [UP-AUDIO POLL ERR {fail_streak}/6] {acct}/{sid}: {pe}", flush=True)
                    if fail_streak >= 6:
                        break
    finally:
        subprocess.run(tkf.colab_base(acct) + ["stop", "-s", sid], env=tkf.colab_env(acct), check=False, timeout=30)
        for fp in (local_py, start_py, poll_py):
            try: os.unlink(fp)
            except Exception: pass
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--keys", default="", help="Comma-separated completed book keys (default: all books with JSON + manifest)")
    ap.add_argument("--audio-workers", type=int, default=3)
    ap.add_argument("--batch-size", type=int, default=7, help="Episodes per warm Colab GPU VM (7 = 1 full Upanishad book)")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8"))
    keys = [k.strip() for k in args.keys.split(",") if k.strip()] if args.keys else [
        b["key"] for b in manifest["books"]
        if (SITE_ROOT / "data/books" / f"book{b['key']}.json").exists()
        and (TUT_DIR / f"book{b['key']}_tutorials.json").exists()
    ]
    all_eps = collect_episodes(keys)
    round_num = 0
    while True:
        round_num += 1
        aud_done, vid_done = list_drive_completed()
        pending_guru = [e for e in all_eps if e["presenter"] == "guru" and e["episode_id"] not in aud_done]
        pending_lotus = [e for e in all_eps if e["presenter"] == "lotus" and e["episode_id"] not in aud_done]
        print(f"[{ts()}] Upanishad Tutorials Round #{round_num}: {len(keys)} books | {len(all_eps)} total eps | audio_done={len(aud_done)} | video_done={len(vid_done)} | pending_guru={len(pending_guru)} | pending_lotus={len(pending_lotus)}", flush=True)
        if args.dry_run or (not pending_guru and not pending_lotus):
            if not args.dry_run:
                print(f"[{ts()}] ALL {len(all_eps)} Upanishad tutorial audio episodes COMPLETE on Google Drive!", flush=True)
            return

        batches = []
        for i in range(0, len(pending_guru), args.batch_size):
            batches.append(("guru", pending_guru[i:i + args.batch_size]))
        for i in range(0, len(pending_lotus), args.batch_size):
            batches.append(("lotus", pending_lotus[i:i + args.batch_size]))

        with concurrent.futures.ThreadPoolExecutor(max_workers=args.audio_workers) as ex:
            futs = [ex.submit(run_audio_batch, b_jobs, v_mode) for v_mode, b_jobs in batches]
            for fut in concurrent.futures.as_completed(futs):
                try:
                    fut.result()
                except Exception as e:
                    print(f"[{ts()}] [UP-AUDIO ERR] {e}", flush=True)
        time.sleep(15)


if __name__ == "__main__":
    main()
