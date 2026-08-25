# -*- coding: utf-8 -*-
"""Embed the chunks with a multilingual model and save a searchable index.

BGE-M3 is the default because it is the strongest open model for cross-lingual
retrieval over Indic scripts — the point is that a question typed in English or
romanized Gujarati still has to find a passage written in Gujarati script.
"""
import json, os, sys, time

import numpy as np

IDX = "/Users/kushal/Desktop/Satsang/_index"
CHUNKS = os.path.join(IDX, "chunks.jsonl")
MODEL = os.environ.get("EMBED_MODEL", "BAAI/bge-m3")


def load_chunks():
    return [json.loads(l) for l in open(CHUNKS)]


def main():
    rows = load_chunks()
    texts = [r["text"] for r in rows]
    print(f"embedding {len(texts):,} chunks with {MODEL}", flush=True)
    from sentence_transformers import SentenceTransformer
    import torch
    dev = "mps" if torch.backends.mps.is_available() else "cpu"
    m = SentenceTransformer(MODEL, device=dev)
    t0 = time.time()
    emb = m.encode(texts, batch_size=8, normalize_embeddings=True,
                   show_progress_bar=True, convert_to_numpy=True)
    el = time.time() - t0
    emb = emb.astype(np.float32)
    np.save(os.path.join(IDX, "emb.npy"), emb)
    json.dump({"model": MODEL, "dim": int(emb.shape[1]), "count": int(emb.shape[0]),
               "device": dev, "seconds": round(el, 1)},
              open(os.path.join(IDX, "index_meta.json"), "w"), indent=1)
    print(f"done: {emb.shape} in {el/60:.1f} min on {dev}", flush=True)


if __name__ == "__main__":
    main()
