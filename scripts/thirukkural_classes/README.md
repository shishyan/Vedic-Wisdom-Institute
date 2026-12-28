# Thirukkural Online Classes — $0 Open-Source Production Pipeline (`gurukuladesam.org/thirukkural-classes/`)

## 1. Existing Companion Books (Already Live on `gurukuladesam.org`)
No duplicate textbooks needed — all 4 authoritative Thirukkural references already exist and are wired into `/thirukkural-classes/`:
1. **Book 106 (`/books/thiruvalluvar/`)**: *Thiruvalluvar — Sacred Autobiography & Complete Essence of All 1,330 Kurals* (7 chapters, 49 lessons + Illuminated Scroll Atlas PDF).
2. **Book 87 (`/books/vedic-wisdom-series-8/`)**: *Thirukkural Comparative Editions, Tamil Ethical Manuals & Sacred Stotras* (Parimelazhagar, Manakkudavar, G.U. Pope, Drew-Lazarus, Ellis).
3. **Book 79 (`/books/atchiyiyal/`)**: *Atchiyiyal — Thirukkural Porutpal Statecraft, Arthashastra & Chola Democracy*.
4. **Research Notebook (`/notebooks/thirukkural-3edition-and-tamil-devotional-classics/`)** + **125 Musical Thirukkural Chapters (`/audio/`)** & **8 Thirukkural Video Playlists (`/videos/`)**.

## 2. Lotus PVC × OmniVoice Professional Remix (`$0` Forever — Zero ElevenLabs API Cost)
- **Canonical Presets**: `lotus_omni_remix_ta` & `lotus_omni_remix_en` registered in `/home/shishyan/GoogleDrive_GuruKulaDesam/Assets/VoiceStudio_Canonical_Presets/presets.json`.
- **Method**:
  1. Acoustically profiles ElevenLabs Professional Voice Clone `Lotus` (`lotus_pvc_12s_ref.wav`, median `F0 = 251.0 Hz`).
  2. Synthesizes clean Tamil/English speech via `k2-fsa/OmniVoice` using the highest-scoring same-gender female carrier (`ov_clone_ta41`, `F0 = 231.1 Hz`, Whisper-small articulation QA).
  3. Runs Same-Gender Seed-VC timbre fusion onto `lotus_pvc_12s_ref.wav` (`--diffusion-steps 35 --inference-cfg-rate 0.65 --auto-f0-adjust True`) + classroom studio mastering (`-16 LUFS`), achieving **`0.993–0.997` MFCC cosine similarity** to Lotus PVC at `$0` API cost.

## 3. One-Command Production Workflow
```bash
# 1. Export readable lesson scripts (.md) + OmniVoice batch manifests
python3 scripts/thirukkural_classes/build_thirukkural_manifest.py

# 2. Record audio on Colab GPU ($0 Free-Tier T4 preferred) with Lotus x OmniVoice Remix
python3 scripts/thirukkural_classes/lotus_omnivoice_remix_colab.py \
  --manifest scripts/thirukkural_classes/manifests/all_lessons_manifest.json \
  --out-dir /home/shishyan/GoogleDrive_GuruKulaDesam/VedicWisdomInstitute_Audio/Thirukkural_Online_Classes/mp3 \
  --gdrive-dest gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio/Thirukkural_Online_Classes/mp3

# 3. Render 1080p Teacher Lotus Classroom v4 videos on Colab Cloud
python3 scripts/thirukkural_classes/render_thirukkural_videos_colab.py --account auto

# 4. Rebuild /thirukkural-classes/index.html with updated audio/video Drive links
python3 scripts/thirukkural_classes/build_thirukkural_classes_page.py
```
