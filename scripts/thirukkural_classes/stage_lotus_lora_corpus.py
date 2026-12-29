#!/usr/bin/env python3
"""
Stage all verified 100% dry ElevenLabs Lotus (Canonical aOrWge + PVC chBM3y)
and Real Human Lotus (Lotus_0..2.mp3) studio recordings into a lossless 24kHz mono
FLAC tarball + raw_manifest.jsonl, and upload directly to Google Drive via rclone
for zero-proxy Colab GPU OmniVoice LoRA fine-tuning.
"""
import concurrent.futures
import glob
import json
import os
import shutil
import subprocess
import sys
import tarfile
import time
from pathlib import Path

STAGE_DIR = Path("/tmp/lotus_lora_stage")
AUDIO_DIR = STAGE_DIR / "audio_24k"
OUT_TAR = Path("/tmp/lotus_raw_corpus_24k.tar.gz")
GDRIVE_DEST = "gdrive:GuruKulaDesam/tmp_colab_bundles/lotus_raw_corpus_24k.tar.gz"

VAIKUNDA_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/Assets/Vaikunda_Ekadasi_Podcast_Series")
GRADE06_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/Vedic_777_Books/online_classes/grade06_ch02_l01_guru_bhakti")
MARGAZHI_DIR = Path("/home/shishyan/GuruKulaDesam_Local/lotusnaga_margazhi_batch")
HUMAN_DIR = Path("/home/shishyan/GoogleDrive_GuruKulaDesam/Assets/Lotus_Voice_Canonical_Samples")

CANONICAL_VOICE_IDS = {
    "aOrWgeWqWfcrISGWwF9O",
    "dtz47VOo3UDZN30fABOk",
    "inPGsx8r07UDqMneOkUK",
}
PVC_VOICE_IDS = {
    "chBM3yDFjv5lOWh6yX2D",
    "afG28uTUsQ1e3MwHwQln",
}


def clean_tamil_text(txt: str) -> str:
    txt = (txt or "").replace("\r\n", "\n").replace("\r", "\n")
    lines = [l.strip() for l in txt.split("\n") if l.strip()]
    return " ".join(lines).strip()


def collect_items():
    items = []

    # 1. Vaikunda Ekadasi Podcast Series (ep01..ep20 dry line_*.mp3)
    for tts_dir in sorted(VAIKUNDA_DIR.glob("ep*_tts_lines")):
        ep = tts_dir.name.split("_")[0]
        sp = VAIKUNDA_DIR / f"{ep}_script.json"
        if not sp.exists():
            continue
        data = json.loads(sp.read_text(encoding="utf-8"))
        vid = data.get("voice_id", "")
        if vid in CANONICAL_VOICE_IDS:
            tier = "canonical_aOrWge"
        elif vid in PVC_VOICE_IDS:
            tier = "pvc_chBM3y"
        else:
            print(f"[SKIP] {ep}: unknown voice_id={vid}")
            continue

        flat_lines = []
        for act in data.get("acts", []):
            for line in act.get("lines", []):
                flat_lines.append(clean_tamil_text(line))

        clips = sorted(list(tts_dir.glob("line_*.mp3")) + list(tts_dir.glob("line_*.wav")))
        if len(clips) != len(flat_lines):
            print(f"[WARN] {ep}: clip count ({len(clips)}) != script lines ({len(flat_lines)}) — skipping to prevent misalignment!")
            continue

        for idx, (clip, text) in enumerate(zip(clips, flat_lines), start=1):
            if not text:
                continue
            items.append({
                "id": f"ve_{ep}_line{idx:02d}",
                "src_path": str(clip),
                "text": text,
                "tier": tier,
                "source": f"vaikunda_{ep}",
                "style": "podcast_storytelling",
                "needs_transcribe": False,
            })

    # 2. Online School Grade 06 — Canonical aOrWge + PVC raw MP3s
    lm_path = GRADE06_DIR / "lecture_manifest.json"
    if lm_path.exists():
        lm = json.loads(lm_path.read_text(encoding="utf-8"))
        seg_map = {s["id"]: clean_tamil_text(s.get("text", "")) for s in lm.get("segments", [])}
        for seg_id, text in sorted(seg_map.items()):
            if not text:
                continue
            p_canon = GRADE06_DIR / "audio_canonical_lotus_aOrWge" / f"{seg_id}_lotus_aOrWge.raw.mp3"
            if p_canon.exists():
                items.append({
                    "id": f"g06_canon_{seg_id}",
                    "src_path": str(p_canon),
                    "text": text,
                    "tier": "canonical_aOrWge",
                    "source": "grade06_classroom",
                    "style": "classroom_teaching",
                    "needs_transcribe": False,
                })
            p_pvc = GRADE06_DIR / "audio_original_lotus_pvc" / f"{seg_id}_lotus_pvc_96.raw.mp3"
            if p_pvc.exists():
                items.append({
                    "id": f"g06_pvc_{seg_id}",
                    "src_path": str(p_pvc),
                    "text": text,
                    "tier": "pvc_chBM3y",
                    "source": "grade06_classroom_pvc",
                    "style": "classroom_teaching",
                    "needs_transcribe": False,
                })

    # 3. Margazhi 54 Episodes (270 dry WAVs s1..s5.wav — Lotus PVC chBM3y)
    mg_manifests = sorted(MARGAZHI_DIR.glob("batch_*_manifest.json"))
    mg_map = {}
    for mp in mg_manifests:
        for it in json.loads(mp.read_text(encoding="utf-8")):
            mg_map[it["key"]] = it

    for key, it in sorted(mg_map.items()):
        adir = MARGAZHI_DIR / "audio" / key
        if not adir.is_dir():
            continue
        for sk in ("s1", "s2", "s3", "s4", "s5"):
            wp = adir / f"{sk}.wav"
            text = clean_tamil_text(it.get(sk, ""))
            if wp.exists() and text:
                items.append({
                    "id": f"mg_{key}_{sk}",
                    "src_path": str(wp),
                    "text": text,
                    "tier": "pvc_chBM3y",
                    "source": f"margazhi_{key}",
                    "style": "devotional_explanation",
                    "needs_transcribe": False,
                })

    # 4. Real Human Lotus Studio Canonical Samples (Lotus_0..2.mp3)
    for mp in sorted(HUMAN_DIR.glob("Lotus_*.mp3")):
        items.append({
            "id": f"human_{mp.stem.lower()}",
            "src_path": str(mp),
            "text": "",
            "tier": "real_human",
            "source": "real_human_studio",
            "style": "real_human_natural",
            "needs_transcribe": True,
        })

    return items


def convert_one(item):
    out_flac = AUDIO_DIR / f"{item['id']}.flac"
    cmd = [
        "ffmpeg", "-y", "-v", "error",
        "-i", item["src_path"],
        "-ac", "1",
        "-ar", "24000",
        "-af", "highpass=f=50,silenceremove=start_periods=1:start_duration=0.08:start_threshold=-48dB:stop_periods=-1:stop_duration=0.6:stop_threshold=-48dB",
        "-c:a", "flac", "-compression_level", "5",
        str(out_flac),
    ]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0 or not out_flac.exists() or out_flac.stat().st_size < 2000:
        # Fallback without silenceremove in case clip is short
        cmd_fb = [
            "ffmpeg", "-y", "-v", "error",
            "-i", item["src_path"],
            "-ac", "1", "-ar", "24000",
            "-c:a", "flac", "-compression_level", "5",
            str(out_flac),
        ]
        r2 = subprocess.run(cmd_fb, capture_output=True, text=True)
        if r2.returncode != 0:
            return None, f"ffmpeg error on {item['id']}: {r2.stderr.strip()}"

    dur_str = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(out_flac)],
        text=True,
    ).strip()
    dur = float(dur_str) if dur_str else 0.0
    if dur < 1.0:
        return None, f"too short ({dur:.2f}s) on {item['id']}"

    rec = {
        "id": item["id"],
        "rel_audio": f"audio_24k/{item['id']}.flac",
        "text": item["text"],
        "tier": item["tier"],
        "source": item["source"],
        "style": item["style"],
        "needs_transcribe": item["needs_transcribe"],
        "duration_sec": round(dur, 3),
    }
    return rec, None


def main():
    t0 = time.time()
    if STAGE_DIR.exists():
        shutil.rmtree(STAGE_DIR)
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    items = collect_items()
    print(f"Collected {len(items)} candidate dry clips across all tiers.", flush=True)

    results = []
    errors = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(convert_one, it) for it in items]
        for i, fut in enumerate(concurrent.futures.as_completed(futs), 1):
            rec, err = fut.result()
            if err:
                errors.append(err)
            elif rec:
                results.append(rec)
            if i % 100 == 0 or i == len(items):
                print(f"  Converted {i}/{len(items)} clips ({len(errors)} errs)...", flush=True)

    results.sort(key=lambda r: r["id"])
    manifest_path = STAGE_DIR / "raw_manifest.jsonl"
    with open(manifest_path, "w", encoding="utf-8") as f:
        for r in results:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    # Also copy Thirukkural CH 001 chapter JSON so Colab can run exact A/B audition + full CH 001 synthesis!
    ch1_src = Path("/home/shishyan/GitHub/GuruKulaDesam-University/data/thirukkural_133_chapters/ch_001.json")
    if ch1_src.exists():
        shutil.copy2(ch1_src, STAGE_DIR / "ch_001.json")

    by_tier = {}
    for r in results:
        t = r["tier"]
        by_tier.setdefault(t, [0, 0.0])
        by_tier[t][0] += 1
        by_tier[t][1] += r["duration_sec"]

    print("\n=== STAGED LOSSLESS 24kHz CORPUS SUMMARY ===", flush=True)
    tot_n, tot_s = 0, 0.0
    for t, (n, s) in sorted(by_tier.items()):
        print(f"  {t:20s}: {n:4d} clips | {s/60:6.1f} min ({s/3600:.2f} hrs)", flush=True)
        tot_n += n
        tot_s += s
    print(f"  {'TOTAL':20s}: {tot_n:4d} clips | {tot_s/60:6.1f} min ({tot_s/3600:.2f} hrs)", flush=True)
    if errors:
        print(f"  Errors ({len(errors)}): {errors[:5]}", flush=True)

    print(f"\nPacking {OUT_TAR}...", flush=True)
    with tarfile.open(OUT_TAR, "w:gz", compresslevel=1) as tf:
        tf.add(STAGE_DIR, arcname=".")
    mb = OUT_TAR.stat().st_size / (1024 * 1024)
    print(f"Packed {OUT_TAR} ({mb:.1f} MB) in {time.time()-t0:.1f}s", flush=True)

    print(f"Uploading to {GDRIVE_DEST} via rclone...", flush=True)
    subprocess.run(["rclone", "copyto", str(OUT_TAR), GDRIVE_DEST, "--stats-one-line", "-v"], check=True)
    print("STAGE_AND_UPLOAD_OK", flush=True)


if __name__ == "__main__":
    main()
