#!/home/shishyan/GuruKulaDesam_Local/.venv_lotus_tts/bin/python3
"""
100% Free ($0 Forever), Offline Local Lotus (ஆசிரியை தாமரை) Tamil TTS CLI
powered by our fine-tuned standalone `Lotus_OmniVoice_Merged` checkpoint.

Examples:
  # 1. Speak a single Tamil sentence locally (offline, $0):
  python3 speak_lotus_local.py --text "வணக்கம் அன்பர்களே! இன்று திருக்குறள் வகுப்பில் இணைவோம்." --out /tmp/lotus_test.mp3

  # 2. Speak an entire script file (supports [PAUSE:0.55] markers):
  python3 speak_lotus_local.py --file my_script.txt --out lesson.mp3

  # 3. Speak any Thirukkural 133-chapter JSON directly:
  python3 speak_lotus_local.py --ch 1 --out ch001_lotus.mp3
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

import numpy as np
import soundfile as sf
import torch

DEFAULT_MODEL_DIR = Path("/home/shishyan/GuruKulaDesam_Local/Models/Lotus_OmniVoice_Merged")
CH_DIR = Path("/home/shishyan/GitHub/GuruKulaDesam-University/data/thirukkural_133_chapters")

# Prefer the official upstream omnivoice installed in .venv_lotus_tts; fallback to VoiceStudio only if missing
try:
    import omnivoice as _ov_check  # noqa: F401
except ImportError:
    VOICESTUDIO_ROOT = Path("/home/shishyan/GitHub/VoiceStudio")
    if VOICESTUDIO_ROOT.exists() and str(VOICESTUDIO_ROOT) not in sys.path:
        sys.path.insert(0, str(VOICESTUDIO_ROOT))


def normalize_wav(y: np.ndarray, target_rms: float = 0.085) -> np.ndarray:
    y = y.astype(np.float32)
    rms = float(np.sqrt(np.mean(y * y)) + 1e-8)
    y = y * (target_rms / rms)
    peak = float(np.max(np.abs(y)) + 1e-8)
    if peak > 0.92:
        y = y * (0.92 / peak)
    return y


def parse_script_segments(script_text: str):
    """Split text on [PAUSE:X.XX] markers and Tamil sentence boundaries."""
    tokens = re.split(r"(\[PAUSE:[0-9.]+\])", script_text.strip())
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
        raw_pairs.append((cur.strip(), 0.40))

    final_pairs = []
    for txt, pause_s in raw_pairs:
        sents = [s.strip() for s in re.split(r"(?<=[.!?।])\s+", txt) if s.strip()]
        for i, s in enumerate(sents):
            final_pairs.append((s, pause_s if i == len(sents) - 1 else 0.30))
    return final_pairs


def main():
    ap = argparse.ArgumentParser(description="Free Offline Local Lotus (ஆசிரியை தாமரை) OmniVoice TTS")
    ap.add_argument("--model-dir", default=str(DEFAULT_MODEL_DIR), help="Path to Lotus_OmniVoice_Merged directory")
    ap.add_argument("--text", default=None, help="Direct Tamil text to synthesize")
    ap.add_argument("--file", default=None, help="Path to UTF-8 Tamil text/markdown file")
    ap.add_argument("--ch", type=int, default=None, help="Thirukkural chapter number (1..133)")
    ap.add_argument("--out", required=True, help="Output audio path (.mp3 or .wav)")
    ap.add_argument("--mode", choices=["auto", "ref", "human-ref", "instruct"], default="auto")
    ap.add_argument("--speed", type=float, default=None, help="Speech speed (default from lotus_voice_card.json, ~0.95)")
    ap.add_argument("--num-step", type=int, default=None, help="Diffusion steps (default 32; use 16-24 for faster CPU)")
    ap.add_argument("--guidance-scale", type=float, default=None, help="CFG guidance scale (default 2.5)")
    ap.add_argument("--device", default="auto", help="auto | cpu | cuda:0")
    args = ap.parse_args()

    model_dir = Path(args.model_dir)
    if not model_dir.exists():
        raise FileNotFoundError(
            f"Merged Lotus model not found at {model_dir}. "
            "Run download/install from gdrive:GuruKulaDesam/Assets/OmniVoice_Lotus_LoRA/Lotus_OmniVoice_Merged.tar.gz first."
        )

    card = {}
    card_path = model_dir / "lotus_voice_card.json"
    if card_path.exists():
        card = json.loads(card_path.read_text(encoding="utf-8"))

    if args.ch is not None:
        ch_path = CH_DIR / f"ch_{args.ch:03d}.json"
        ch_data = json.loads(ch_path.read_text(encoding="utf-8"))
        raw_text = ch_data["voiceover_script_ta"]
    elif args.file:
        raw_text = Path(args.file).read_text(encoding="utf-8")
    elif args.text:
        raw_text = args.text
    else:
        raise ValueError("Provide one of --text, --file, or --ch")

    pairs = parse_script_segments(raw_text)
    if not pairs:
        raise ValueError("No speakable text found!")

    mode = card.get("recommended_mode", "ref") if args.mode == "auto" else args.mode
    speed = args.speed if args.speed is not None else float(card.get("recommended_speed", 0.95))
    num_step = args.num_step if args.num_step is not None else int(card.get("recommended_num_step", 32))
    guidance = args.guidance_scale if args.guidance_scale is not None else float(card.get("recommended_guidance_scale", 2.5))
    instruct = card.get("instruct", "female, young adult, moderate pitch, indian accent")

    ref_audio, ref_text = None, None
    if mode == "ref":
        ref_audio = str(model_dir / card.get("canonical_ref_wav", "lotus_canonical_ref.wav"))
        ref_text = card.get("canonical_ref_text", "")
    elif mode == "human-ref":
        ref_audio = str(model_dir / card.get("human_ref_wav", "lotus_human_ref.wav"))
        ref_text = card.get("human_ref_text", "")

    if args.device == "auto":
        # Only use CUDA if VRAM >= 4 GB (skip 1 GB display GPUs like NVS 315)
        use_cuda = torch.cuda.is_available() and (torch.cuda.get_device_properties(0).total_memory >= 4 * 1024**3)
        device_map = "cuda:0" if use_cuda else "cpu"
    else:
        device_map = args.device
    dtype = torch.bfloat16 if (device_map.startswith("cuda") and torch.cuda.is_bf16_supported()) else torch.float32

    print(f"[Lotus Local TTS] Loading {model_dir.name} on {device_map} ({dtype}) | mode={mode} speed={speed} steps={num_step}", flush=True)
    from omnivoice.models.omnivoice import OmniVoice

    t0 = time.time()
    if device_map == "cpu":
        model = OmniVoice.from_pretrained(str(model_dir), dtype=dtype).to("cpu")
    else:
        model = OmniVoice.from_pretrained(str(model_dir), device_map=device_map, dtype=dtype)
    print(f"[Lotus Local TTS] Model loaded in {time.time()-t0:.1f}s. Synthesizing {len(pairs)} segment(s)...", flush=True)

    parts = []
    sr_out = 24000
    for idx, (sent, pause_s) in enumerate(pairs, 1):
        kw = {
            "text": sent,
            "language": "ta",
            "speed": speed,
            "num_step": num_step,
            "guidance_scale": guidance,
        }
        if ref_audio and ref_text:
            kw["ref_audio"] = ref_audio
            kw["ref_text"] = ref_text
        else:
            kw["instruct"] = instruct
        audios = model.generate(**kw)
        a = audios[0]
        if isinstance(a, torch.Tensor):
            a = a.detach().float().cpu().numpy()
        if a.ndim > 1:
            a = a.squeeze()
        parts.append(a.astype(np.float32))
        parts.append(np.zeros(int(max(0.18, min(1.5, pause_s)) * sr_out), dtype=np.float32))
        print(f"  [{idx}/{len(pairs)}] {len(a)/sr_out:.1f}s | {sent[:65]}", flush=True)

    y_all = normalize_wav(np.concatenate(parts))
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)

    if out_path.suffix.lower() == ".wav":
        sf.write(str(out_path), y_all, sr_out, subtype="PCM_16")
    else:
        tmp_wav = out_path.with_suffix(".tmp.wav")
        sf.write(str(tmp_wav), y_all, sr_out, subtype="PCM_16")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-i", str(tmp_wav), "-c:a", "libmp3lame", "-b:a", "192k", str(out_path)],
            check=True,
        )
        tmp_wav.unlink(missing_ok=True)

    print(f"[Lotus Local TTS] DONE => {out_path} ({len(y_all)/sr_out:.1f}s total, {time.time()-t0:.1f}s wall)", flush=True)


if __name__ == "__main__":
    main()
