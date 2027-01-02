#!/usr/bin/env python3
"""
Fast FP16/BF16 GPU translator for facebook/nllb-200-distilled-1.3B on Google Colab.
Reads gzipped or plain JSON list of Tamil strings; writes gzipped hash-keyed JSON dicts
matching hashProseKey() in assets/js/univ-portal.js directly on Colab for tiny transfer!
"""
import argparse
import gzip
import json
import re
import time
from pathlib import Path

import torch
from transformers import AutoModelForSeq2SeqLM, AutoTokenizer

SENT_SPLIT_TA = re.compile(r'(?<=[.!?।])\s+')
B36 = "0123456789abcdefghijklmnopqrstuvwxyz"


def to_base36(n: int) -> str:
    n &= 0xFFFFFFFF
    if n == 0:
        return "0"
    chars = []
    while n:
        n, r = divmod(n, 36)
        chars.append(B36[r])
    return "".join(reversed(chars))


def hash_prose_key(s: str) -> str:
    norm = re.sub(r"\s+", " ", str(s or "")).strip()
    h1 = 0x811C9DC5
    h2 = 0x9E3779B9
    u16 = norm.encode("utf-16-le")
    for idx in range(0, len(u16), 2):
        c = u16[idx] | (u16[idx + 1] << 8)
        i = idx // 2
        h1 = ((h1 ^ c) * 0x01000193) & 0xFFFFFFFF
        h2 = ((h2 ^ (c + i)) * 0x85EBCA6B) & 0xFFFFFFFF
    return f"{to_base36(h1)}_{to_base36(h2)}"


def split_preserving_layout(text: str, max_len: int = 280):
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
            raw_sents = SENT_SPLIT_TA.split(p)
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
    ap.add_argument("--batch-size", type=int, default=0)
    args = ap.parse_args()

    t0 = time.time()
    inp = Path(args.input)
    raw_bytes = gzip.decompress(inp.read_bytes()) if inp.suffix == ".gz" else inp.read_bytes()
    strings = json.loads(raw_bytes.decode("utf-8"))
    layouts = [split_preserving_layout(s) for s in strings]
    uniq_sents = []
    sent_to_idx = {}
    for lay in layouts:
        for para in lay:
            for s in para:
                if s not in sent_to_idx:
                    sent_to_idx[s] = len(uniq_sents)
                    uniq_sents.append(s)

    gpu_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"
    vram_gb = (torch.cuda.get_device_properties(0).total_memory / 1e9) if torch.cuda.is_available() else 0
    bs = args.batch_size
    if bs <= 0:
        if vram_gb >= 35:
            bs = 192
        elif vram_gb >= 20:
            bs = 128
        elif vram_gb >= 12:
            bs = 64
        else:
            bs = 16
    print(f"[init] {len(strings):,} strings -> {len(uniq_sents):,} unique sents | GPU={gpu_name} ({vram_gb:.1f} GB) | bs={bs}", flush=True)

    tokenizer = AutoTokenizer.from_pretrained(args.model, src_lang=args.src)
    dtype = torch.float16 if torch.cuda.is_available() else torch.float32
    model = AutoModelForSeq2SeqLM.from_pretrained(args.model, torch_dtype=dtype)
    if torch.cuda.is_available():
        model = model.to("cuda")
    model.eval()
    print(f"[ready] Loaded {args.model} ({dtype}) in {time.time()-t0:.1f}s", flush=True)

    order = sorted(range(len(uniq_sents)), key=lambda i: len(uniq_sents[i]))
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    keys = [hash_prose_key(s) for s in strings]

    targets = [pair.split(":") for pair in args.targets.split(",") if ":" in pair]
    for code, tgt_lang in targets:
        t_lang = time.time()
        forced_bos = tokenizer.convert_tokens_to_ids(tgt_lang)
        translated_sents = [""] * len(uniq_sents)
        done = 0
        last_log = time.time()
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
                src_len = enc["input_ids"].shape[1]
                max_new = min(256, max(40, int(src_len * 1.45) + 12))
                gen = model.generate(
                    **enc,
                    forced_bos_token_id=forced_bos,
                    num_beams=1,
                    do_sample=False,
                    max_new_tokens=max_new,
                    no_repeat_ngram_size=3,
                    repetition_penalty=1.18,
                    use_cache=True,
                )
                decoded = tokenizer.batch_decode(gen, skip_special_tokens=True)
                for i, txt in zip(idxs, decoded):
                    translated_sents[i] = txt.strip()
                done += len(idxs)
                now = time.time()
                if now - last_log >= 15.0 or done == len(order):
                    rate = done / max(0.1, now - t_lang)
                    eta = (len(order) - done) / max(0.1, rate)
                    print(f"  [{code}] {done:,}/{len(order):,} ({done*100/len(order):.1f}%) | {rate:.1f} sent/s | ETA {eta:.0f}s", flush=True)
                    last_log = now

        result_map = {}
        for k_hash, lay in zip(keys, layouts):
            rebuilt_paras = [" ".join(translated_sents[sent_to_idx[s]] for s in para) for para in lay]
            result_map[k_hash] = "\n\n".join(rebuilt_paras)

        out_path = out_dir / f"out_{code}.json.gz"
        out_path.write_bytes(gzip.compress(json.dumps(result_map, ensure_ascii=False).encode("utf-8"), compresslevel=6))
        print(f"=== DONE {code} ({len(result_map):,} keys, {out_path.stat().st_size/1024/1024:.2f} MB) in {time.time()-t_lang:.1f}s ===", flush=True)

    print("ALL_I18N_DONE_SENTINEL", flush=True)


if __name__ == "__main__":
    main()
