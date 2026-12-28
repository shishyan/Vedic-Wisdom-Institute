#!/usr/bin/env python3
"""
Zero-dependency PyTorch FP16 GPU translator for facebook/nllb-200-distilled-1.3B on Google Colab.
Uses Colab's native pre-installed PyTorch + CUDA (avoids ctranslate2 libcublas.so.12 mismatch
and skips the 5-minute CT2 model conversion step).
"""
import argparse
import json
import re
import time
from pathlib import Path

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

SENT_SPLIT_EN = re.compile(r'(?<=[.!?])\s+(?=[A-Z"\'\(\d])')
SENT_SPLIT_TA = re.compile(r'(?<=[.!?।])\s+')


def split_preserving_layout(text: str, src_lang: str, max_len: int = 260):
    splitter = SENT_SPLIT_TA if src_lang != "eng_Latn" else SENT_SPLIT_EN
    paras = text.split("\n\n")
    para_sents = []
    for p in paras:
        p = p.strip()
        if not p:
            para_sents.append([])
            continue
        if len(p) <= max_len:
            para_sents.append([p])
        else:
            raw_sents = splitter.split(p)
            merged = []
            buf = ""
            for rs in raw_sents:
                if buf and len(buf) + 1 + len(rs) <= max_len:
                    buf = buf + " " + rs
                else:
                    if buf:
                        merged.append(buf)
                    buf = rs
            if buf:
                merged.append(buf)
            para_sents.append(merged)
    return para_sents


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--out-dir", required=True)
    ap.add_argument("--src", default="tam_Taml")
    ap.add_argument("--targets", default="en:eng_Latn,hi:hin_Deva,te:tel_Telu")
    ap.add_argument("--model", default="facebook/nllb-200-distilled-1.3B")
    ap.add_argument("--batch-size", type=int, default=64)
    args = ap.parse_args()

    t0 = time.time()
    strings = json.loads(Path(args.input).read_text(encoding="utf-8"))
    layouts = [split_preserving_layout(s, args.src) for s in strings]
    uniq_sents = []
    sent_to_idx = {}
    for lay in layouts:
        for para in lay:
            for s in para:
                if s not in sent_to_idx:
                    sent_to_idx[s] = len(uniq_sents)
                    uniq_sents.append(s)

    print(f"[init] {len(strings):,} strings -> {len(uniq_sents):,} unique sentences | CUDA={torch.cuda.is_available()} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'cpu'})", flush=True)

    tokenizer = AutoTokenizer.from_pretrained(args.model, src_lang=args.src)
    dtype = torch.float16 if torch.cuda.is_available() else torch.float32
    model = AutoModelForSeq2SeqLM.from_pretrained(args.model, torch_dtype=dtype)
    if torch.cuda.is_available():
        model = model.to("cuda")
    model.eval()
    print(f"[ready] Loaded {args.model} ({dtype}) in {time.time()-t0:.1f}s", flush=True)

    # Sort by length for tight GPU batch padding (3x faster)
    order = sorted(range(len(uniq_sents)), key=lambda i: len(uniq_sents[i]))
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    targets = [pair.split(":") for pair in args.targets.split(",") if ":" in pair]
    for code, tgt_lang in targets:
        t_lang = time.time()
        forced_bos = tokenizer.convert_tokens_to_ids(tgt_lang)
        translated_sents = [""] * len(uniq_sents)
        done = 0
        last_log = time.time()
        bs = args.batch_size
        print(f"=== TRANSLATING {args.src} -> {tgt_lang} ({code}) | bs={bs} ===", flush=True)

        with torch.inference_mode():
            for start in range(0, len(order), bs):
                idxs = order[start : start + bs]
                batch_texts = [uniq_sents[i] for i in idxs]
                enc = tokenizer(
                    batch_texts,
                    return_tensors="pt",
                    padding=True,
                    truncation=True,
                    max_length=256,
                )
                if torch.cuda.is_available():
                    enc = {k: v.to("cuda", non_blocking=True) for k, v in enc.items()}
                # Dynamic max_new_tokens keeps short batches ultra-fast
                src_len = enc["input_ids"].shape[1]
                max_new = min(256, max(48, int(src_len * 1.45) + 16))
                gen = model.generate(
                    **enc,
                    forced_bos_token_id=forced_bos,
                    num_beams=1,
                    do_sample=False,
                    max_new_tokens=max_new,
                    use_cache=True,
                )
                decoded = tokenizer.batch_decode(gen, skip_special_tokens=True)
                for i, txt in zip(idxs, decoded):
                    translated_sents[i] = txt.strip()
                done += len(idxs)
                now = time.time()
                if now - last_log >= 10.0 or done == len(order):
                    rate = done / max(0.1, now - t_lang)
                    eta = (len(order) - done) / max(0.1, rate)
                    print(f"  [{code}] {done:,}/{len(order):,} ({done*100/len(order):.1f}%) | {rate:.1f} sent/s | ETA {eta:.0f}s", flush=True)
                    last_log = now

        result_map = {}
        for orig, lay in zip(strings, layouts):
            rebuilt_paras = []
            for para in lay:
                rebuilt_paras.append(" ".join(translated_sents[sent_to_idx[s]] for s in para))
            result_map[orig] = "\n\n".join(rebuilt_paras)

        out_path = out_dir / f"out_{code}.json"
        out_path.write_text(json.dumps(result_map, ensure_ascii=False), encoding="utf-8")
        print(f"=== DONE {code} ({len(result_map):,} strings) in {time.time()-t_lang:.1f}s -> {out_path} ===", flush=True)

    print("ALL_I18N_DONE_SENTINEL", flush=True)


if __name__ == "__main__":
    main()
