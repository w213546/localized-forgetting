"""Encode all 36,478 clean unique RouterBench queries at full token-level precision
(tail-510 tokens + [CLS]/[SEP] = <=512 tokens, preserving 100.0% of complete prompts
for 99.69% of RouterBench and 100.0% of GSM8K target questions + MC options).

Saves deterministic cache: data/routerbench_0shot_bge_small_tok510.npz
Zero data leakage: purely unsupervised frozen encoder forward pass.
"""
from __future__ import annotations

import ast
import hashlib
import time
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from transformers import AutoModel, AutoTokenizer

ROOT = Path(__file__).resolve().parents[1]
DATA_PATH = ROOT / "data" / "routerbench_0shot.pkl"
MODEL_DIR = ROOT / "data" / "bge-small-en-v1.5"
OUT_NPZ = ROOT / "data" / "routerbench_0shot_bge_small_tok510.npz"


def clean_prompt_full(p: str) -> str:
    s = str(p).strip()
    if s.startswith("[") and s.endswith("]"):
        try:
            parsed = ast.literal_eval(s)
            if isinstance(parsed, list):
                return " ".join(str(x).strip() for x in parsed if str(x).strip())
        except Exception:
            pass
    return s


def norm_text_hash(s: str) -> str:
    return hashlib.sha256(" ".join(s.lower().split()).encode("utf-8")).hexdigest()[:16]


def main() -> None:
    df = pd.read_pickle(DATA_PATH)
    df = df[df["eval_name"] != "test-match"].copy()
    df["clean_text"] = [clean_prompt_full(p) for p in df["prompt"].tolist()]
    df["norm_hash"] = [norm_text_hash(t) for t in df["clean_text"].tolist()]
    df = df.drop_duplicates(subset=["norm_hash"], keep="first").reset_index(drop=True)

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print(f"Encoding {len(df)} clean queries with BGE-small (tail-510 tokens) on {device} (torch {torch.__version__})", flush=True)
    if device == "cuda":
        print(f"GPU: {torch.cuda.get_device_name(0)}", flush=True)

    tok = AutoTokenizer.from_pretrained(str(MODEL_DIR))
    model = AutoModel.from_pretrained(str(MODEL_DIR)).to(device)
    model.eval()

    cls_id = tok.cls_token_id
    sep_id = tok.sep_token_id
    pad_id = tok.pad_token_id

    texts = df["clean_text"].tolist()
    # Tokenize all queries and keep tail 510 content tokens (so [CLS] + tail510 + [SEP] <= 512)
    t0 = time.time()
    all_ids: list[list[int]] = []
    truncated_count = 0
    for start in range(0, len(texts), 4000):
        enc = tok(texts[start : start + 4000], add_special_tokens=False, truncation=False)["input_ids"]
        for ids in enc:
            if len(ids) > 510:
                ids = ids[-510:]
                truncated_count += 1
            all_ids.append([cls_id] + ids + [sep_id])
    print(f"Tokenized {len(all_ids)} queries in {time.time() - t0:.1f}s (tail-truncated >510 toks: {truncated_count})", flush=True)

    # Sort by token length for minimal padding waste, then unsort back to original order
    order = np.argsort([len(x) for x in all_ids])
    embs = np.zeros((len(all_ids), 384), dtype=np.float32)
    batch_size = 64  # Fits comfortably in ~1.5 GB VRAM on RTX 4060 8GB (avoids Windows WDDM spill)
    t1 = time.time()

    with torch.inference_mode():
        for b_start in range(0, len(order), batch_size):
            b_idx = order[b_start : b_start + batch_size]
            seqs = [all_ids[i] for i in b_idx]
            max_len = max(len(s) for s in seqs)
            inp = torch.full((len(seqs), max_len), pad_id, dtype=torch.long)
            mask = torch.zeros((len(seqs), max_len), dtype=torch.long)
            for row, s in enumerate(seqs):
                L = len(s)
                inp[row, :L] = torch.tensor(s, dtype=torch.long)
                mask[row, :L] = 1
            inp = inp.to(device, non_blocking=True)
            mask = mask.to(device, non_blocking=True)
            with torch.amp.autocast("cuda", enabled=(device == "cuda")):
                out = model(input_ids=inp, attention_mask=mask)
                # BGE uses CLS pooling + L2 normalization
                cls_vec = out.last_hidden_state[:, 0]
                cls_vec = torch.nn.functional.normalize(cls_vec.float(), p=2, dim=-1)
            embs[b_idx] = cls_vec.cpu().numpy()
            if (b_start // batch_size) % 50 == 0 or b_start + batch_size >= len(order):
                done = min(b_start + batch_size, len(order))
                print(f"  encoded {done}/{len(order)} ({time.time() - t1:.1f}s)", flush=True)

    np.savez_compressed(
        OUT_NPZ,
        sample_ids=df["sample_id"].to_numpy(),
        norm_hashes=df["norm_hash"].to_numpy(),
        embeddings=embs,
    )
    print(f"Saved {embs.shape} embeddings to {OUT_NPZ} in {time.time() - t1:.1f}s", flush=True)


if __name__ == "__main__":
    main()
