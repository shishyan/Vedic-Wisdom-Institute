# 10,000+ Google Drive PDF → NotebookLM Knowledge Brain → 18-Guru Enrichment & Unique Pages Pipeline

Production-grade distributed pipeline for **Guru Kula Desam** (`https://gurukuladesam.org`) that transforms 10,000+ archival Google Drive PDFs into **NotebookLM-style structured, page-cited Knowledge Brains** across the **7-account 15-slot Google Colab GPU/CPU pool**, enriches all **18 Rishis & Annai Saptha Mathar**, and generates dedicated web study pages **ONLY for unique content collections** not already present on `gurukuladesam.org`.

> **Strict Compliance Invariants**:
> - **ZERO Local Heavy Processing**: All PDF text extraction, Tesseract OCR (`tam+hin+tel+eng`), and optional open-weight SLM synthesis (`Qwen2.5-3B-Instruct` / `Qwen3-4B`) run strictly inside Google Colab VMs.
> - **ZERO HDD Usage**: Every script programmatically blocks `/media/shishyan/Shishyan` and `/dev/sda3`. Only local SSD (`/tmp/...`) and Google Drive (`gdrive:`) are ever touched.
> - **ZERO Frontier Models**: Pure deterministic NLP (`fast-extract`) or local open-weight SLMs (`slm-synth`).
> - **Pre-Existing Colab Session Protection**: The dispatcher snapshots every account's active sessions before provisioning and **never** stops or alters pre-existing sessions.

---

## Architecture Overview

```text
Google Drive (10,000+ PDFs)
   │
   ▼  Step 1: Inventory Manifest (JSONL)
gdrive_pdfs_full_manifest.jsonl
   │
   ▼  Step 2-3: Lightweight Local Coordinator (dispatch_7acct_colab_shards.py)
   ├── Balanced LPT Byte-Size Sharding (up to 15 shards)
   ├── 4 Paid Accounts × 3 slots (1 GPU [G4→L4→T4→A100] + 2 High-RAM CPU) = 12 slots
   └── 3 Free Accounts × 1 slot  (Free T4 GPU → CPU fallback)            =  3 slots
          │
          ▼  Inside Each Colab VM (colab_notebook_worker.py)
          ├── Streams batches of 10 PDFs via rclone -> /tmp/pdf_work (wiped every batch!)
          ├── PyMuPDF page-by-page extraction + automatic Tesseract OCR (<80 chars/page)
          ├── Builds NotebookLM JSON (outline, page-cited passages, formulas, glossary, Q&A, audio brief)
          └── Atomic checkpoint + rclone sync every 25 PDFs -> gdrive:GuruKulaDesam/AI_Gurus_Vault/notebooks/<domain>/
                 │
                 ▼  Step 4: Merge & Deduplicate (merge_notebooks_into_gurus_and_pages.py)
                 ├── Action A: Compact <300 KB shards -> data/gurus/notebooks/<guru_id>_notebooks.json
                 │             + registers `notebookCollections` in data/gurus/registry.json
                 └── Action B: Deduplicates vs books/, courses/, boards/, levels/, videos/, audio/
                               -> Generates /notebooks/index.html & /notebooks/<collection-slug>/index.html
                                  ONLY for unique collections (wired to GKD_BOARDS_GURU.openDirectGuru)
```

---

## Files in This Pipeline

| File | Runs Where | Responsibility |
| --- | --- | --- |
| `colab_notebook_worker.py` | **Colab GPU/CPU VM** | Streaming batch PDF download (`batch_size=10`), disk wipe per batch, PyMuPDF + Tesseract OCR fallback, `fast-extract` / `slm-synth` NotebookLM JSON builder, atomic checkpoint, periodic `rclone copy` every 25 PDFs. |
| `dispatch_7acct_colab_shards.py` | **Local SSD (lightweight)** | Reads manifest, skips already-synced notebooks on Drive, balances shards across the 7-account 15-slot pool (`~/.config/colab-cli/accounts/`), protects pre-existing sessions, uploads with 3s settle guard, launches detached workers, monitors `--status`, and safely stops only our own sessions (`--stop-ours`). |
| `merge_notebooks_into_gurus_and_pages.py` | **Local SSD (fast JSON/HTML)** | Pulls compiled Notebook JSONs from Drive, packs `< 300 KB` Guru Notebook Index shards into `data/gurus/notebooks/`, updates `data/gurus/registry.json`, deduplicates against existing site directories, and generates v22.0 `/notebooks/` pages ONLY for unique collections. |

---

## Step-by-Step Runbook

### Step 1: Verify the Google Drive PDF Inventory Manifest

Ensure the full manifest JSONL exists (default path from inventory scan):

```bash
ls -lh /home/shishyan/.gemini/antigravity/brain/08e5ddbd-90c3-4488-90db-e3b69e877c06/scratch/gdrive_pdfs_full_manifest.jsonl
```

### Step 2: Dry-Run Plan & Pilot 30 PDFs on 1 Colab VM

First preview the exact shard plan without provisioning any VMs:

```bash
python3 scripts/pdf_to_notebook_pipeline/dispatch_7acct_colab_shards.py \
  --manifest /path/to/gdrive_pdfs_full_manifest.jsonl \
  --pilot 30 --stratified --dry-run
```

Launch the **30-PDF Pilot** on **1 Colab VM** (`fast-extract` takes ~30–60 seconds; `slm-synth` takes ~3–5 minutes on GPU):

```bash
python3 scripts/pdf_to_notebook_pipeline/dispatch_7acct_colab_shards.py \
  --manifest /path/to/gdrive_pdfs_full_manifest.jsonl \
  --pilot 30 --stratified \
  --mode fast-extract \
  --state-dir /tmp/gkd_nb_pilot30
```

Monitor pilot progress & release the pilot VM once `SHARD_COMPLETE` appears:

```bash
python3 scripts/pdf_to_notebook_pipeline/dispatch_7acct_colab_shards.py --state-dir /tmp/gkd_nb_pilot30 --status
python3 scripts/pdf_to_notebook_pipeline/dispatch_7acct_colab_shards.py --state-dir /tmp/gkd_nb_pilot30 --stop-ours
```

### Step 3: Full 7-Account 15-Slot Colab Production Run (10,000+ PDFs)

#### Mode A — `fast-extract` (~15–25 minutes for 10,000 PDFs across all 15 slots)

```bash
python3 scripts/pdf_to_notebook_pipeline/dispatch_7acct_colab_shards.py \
  --manifest /path/to/gdrive_pdfs_full_manifest.jsonl \
  --mode fast-extract \
  --max-shards 15 \
  --batch-size 10 \
  --sync-every 25 \
  --state-dir /tmp/gkd_nb_full_run
```

#### Mode B — `slm-synth` (Deep Qwen2.5-3B-Instruct / Qwen3-4B synthesis on 7 primary GPU slots)

```bash
python3 scripts/pdf_to_notebook_pipeline/dispatch_7acct_colab_shards.py \
  --manifest /path/to/gdrive_pdfs_full_manifest.jsonl \
  --mode slm-synth \
  --base-model Qwen/Qwen2.5-3B-Instruct \
  --max-shards 7 \
  --batch-size 10 \
  --sync-every 25 \
  --state-dir /tmp/gkd_nb_slm_run
```

Monitor all shards anytime (completed notebooks are synced continuously to `gdrive:GuruKulaDesam/AI_Gurus_Vault/notebooks/<domain>/`):

```bash
python3 scripts/pdf_to_notebook_pipeline/dispatch_7acct_colab_shards.py --state-dir /tmp/gkd_nb_full_run --status
```

When all shards report `SHARD_COMPLETE`, cleanly release **only** our worker VMs (pre-existing sessions in `protected_sessions.json` are guaranteed untouched):

```bash
python3 scripts/pdf_to_notebook_pipeline/dispatch_7acct_colab_shards.py --state-dir /tmp/gkd_nb_full_run --stop-ours
```

### Step 4: Merge into the 18 Gurus & Build Dedicated Unique Collection Pages

Run the built-in sandbox self-test first (touches zero repo files):

```bash
python3 scripts/pdf_to_notebook_pipeline/merge_notebooks_into_gurus_and_pages.py --sample-test
```

Preview the real merge & uniqueness deduplication plan (`--dry-run`):

```bash
python3 scripts/pdf_to_notebook_pipeline/merge_notebooks_into_gurus_and_pages.py \
  --pull-from-gdrive \
  --notebooks-dir /tmp/gkd_notebooks_synced \
  --dry-run
```

Execute the live merge into `data/gurus/notebooks/`, `data/gurus/registry.json`, and `notebooks/`:

```bash
python3 scripts/pdf_to_notebook_pipeline/merge_notebooks_into_gurus_and_pages.py \
  --notebooks-dir /tmp/gkd_notebooks_synced \
  --max-shard-kb 290
```

Verify every Guru shard stays strictly under 300 KB:

```bash
ls -lh data/gurus/notebooks/
```

### Step 5: Verify & Push to GitHub Pages (`gurukuladesam.org`)

```bash
git status
git add data/gurus/notebooks/ data/gurus/registry.json notebooks/
git commit -m "Enrich 18-Guru Notebook Brains & publish unique study notebook pages"
git push origin main
```

---

## 7-Account 15-Slot Pool Mapping (`~/.config/colab-cli/accounts/`)

| Account | Tier | Max Slots | Primary Hardware Ladder | Secondary Slots |
| --- | --- | --- | --- | --- |
| `nagaraj957` | Paid Ultra | 3 | `G4 → L4 → T4+HighRAM → T4 → A100 → HighRAM` | 2× High-RAM CPU |
| `sashanaga` | Paid Ultra | 3 | `G4 → L4 → T4+HighRAM → T4 → A100 → HighRAM` | 2× High-RAM CPU |
| `shishyan` | Paid Ultra | 3 | `G4 → L4 → T4+HighRAM → T4 → A100 → HighRAM` | 2× High-RAM CPU |
| `gurukuladesam` | Paid Pro/Ultra | 3 | `G4 → L4 → T4+HighRAM → T4 → A100 → HighRAM` | 2× High-RAM CPU |
| `influenzian` | Free Tier | 1 | `Free T4 → CPU` | — |
| `karmicgenie` | Free Tier | 1 | `Free T4 → CPU` | — |
| `lotusnaga` | Free Tier | 1 | `Free T4 → CPU` | — |

0-active accounts are always claimed first so every job maximizes hardware GPUs before spilling into secondary High-RAM CPU slots.
