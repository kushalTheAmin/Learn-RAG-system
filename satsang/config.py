# -*- coding: utf-8 -*-
"""Where things live. Override with environment variables for deployment."""
import os

# Source PDFs / audio, and everything derived from them. Keep the corpus OUT of
# the repo: the books are copyrighted, and the index is large and rebuildable.
DATA_ROOT = os.environ.get("SATSANG_DATA", os.path.expanduser("~/Desktop/Satsang"))

BOOKS_DIR = os.path.join(DATA_ROOT, "Books")
CONVERTED = os.path.join(DATA_ROOT, "_converted")
TRANSCRIPTS = os.path.join(DATA_ROOT, "_transcripts")
INDEX = os.environ.get("SATSANG_INDEX", os.path.join(DATA_ROOT, "_index"))

CHUNKS = os.path.join(INDEX, "chunks.jsonl")
EMB = os.path.join(INDEX, "emb.npy")
INDEX_META = os.path.join(INDEX, "index_meta.json")
ANSWER_CACHE = os.path.join(INDEX, "answers.sqlite")
QTRANS_CACHE = os.path.join(INDEX, "qtrans.sqlite")

PKG_DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data")
KRISHNA_ENC = os.path.join(PKG_DATA, "krishna_enc_merged.json")

EMBED_MODEL = os.environ.get("EMBED_MODEL", "BAAI/bge-m3")
GEMINI_MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
