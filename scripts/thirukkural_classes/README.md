# Thirukkural Online Classes — 133 Adhikarams (`1,330` Kurals) Production Pipeline

## Canonical OmniVoice-First (`$0`) Voice Names (Tell Other Agents These Exact Preset IDs)
| Role | Primary OmniVoice Preset (`$0` Default) | Fallback (`eleven_v4` — ONLY if Whisper QA `< 88%`) |
| :--- | :--- | :--- |
| **Tamil / Indian Female (`ஆசிரியை தாமரை`)** | **`lotus_trained_omnivoice_ta`** (`#4` `04_Stage2_Polish_CanonRef`, `base_speed=0.95`, vocal-only `atempo=0.90`, local CLI: `lotus-speak`) | ElevenLabs **`Lotus`** (`aOrWgeWqWfcrISGWwF9O` / `dtz47VOo3UDZN30fABOk` / `inPGsx8r07UDqMneOkUK`) |
| **English Female (`Teacher Lotus`)** | **`lotus_en_01b`** (or `lotus_trained_omnivoice_ta`) | ElevenLabs **`Lotus`** (`aOrWgeWqWfcrISGWwF9O`) |
| **Tamil / Indian Male (`குரு`)** | **`guru_ta_38`** (**`GuruMale38`**, `guru_ta_38_ref.wav`) | ElevenLabs **`GuruKulaDesam`** (`uFeQuyJntdNJxKblDVFm` / `Mu63hpI1uigjGMdYVTDr` / `DiNo5xrr2Wtjj8nF7ejl` @ `0.96x`) |
| **English Male (`Guru` / `Shishyan`)** | **`guru_en_02`** (`guru_en_02_ref.wav`) | ElevenLabs **`ShishyanEN`** (`or59qp1AdLQQiyGE2f0K` / `5X5wSkiNuHhtqJ3HiYqS` / `Nk3ySQLp8D2ib5z5sqpT`) |

- **Registry:** `/home/shishyan/GoogleDrive_GuruKulaDesam/Assets/VoiceStudio_Canonical_Presets/presets.json`
- **Local Offline Lotus Model (`$0`):** `/home/shishyan/GuruKulaDesam_Local/Models/Lotus_OmniVoice_Merged` (CLI: `/home/shishyan/GuruKulaDesam_Local/lotus-speak`)
- **Colab Fast In-Memory LoRA Adapters (`231.8 MB`):** `gdrive:GuruKulaDesam/Assets/OmniVoice_Lotus_LoRA/Lotus_Tamil_LoRA_Adapters.tar.gz`

## 133-Episode Autonomous Factory (`#4` Lotus `90%` Vocal + 4-Stem `1.00x` Music + 1080p Video)
```bash
python3 /home/shishyan/GitHub/GuruKulaDesam-University/scripts/thirukkural_classes/run_133_lotus_v4_factory.py \
  --start 1 --end 133 --phase all --audio-workers 5 --audio-batch-size 6 --video-workers 6 --video-batch-size 2 --push-git
```
- **Music Stems (`1.00x` Untouched):** `gdrive:GuruKulaDesam/Assets/tamil-daily-life/{Intro,Interlude,Background,Outro}.wav`
- **Drive Audio Vault:** `gdrive:GuruKulaDesam/VedicWisdomInstitute_Audio/Thirukkural_Lotus_Full_Episodes/`
- **Drive Video Vault:** `gdrive:GuruKulaDesam/VedicWisdomInstitute_Videos/Thirukkural_Lotus_Full_Episodes/`
