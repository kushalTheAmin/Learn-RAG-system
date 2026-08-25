# -*- coding: utf-8 -*-
"""Search over the converted books.

Four ways of matching, combined with reciprocal rank fusion:
  dense    - BGE-M3 embeddings, good at meaning and across languages
  bm25     - exact words, good at names and book titles
  roman    - consonant skeletons, for queries typed in Latin letters
  substr   - Gujarati substring match, since the language glues words together

None of them works alone. Dense blurs proper nouns, BM25 misses paraphrases,
and for romanized input both of them drift to the English books.
"""
import json, math, os, re, collections

import numpy as np

from . import translit as T
from . import qtrans

from .config import INDEX as IDX
GUJ = re.compile("[઀-૿]")
TOKEN = re.compile("[઀-૿]+|[A-Za-z]+|[0-9]+")


class Corpus:
    def __init__(self):
        self.rows = [json.loads(l) for l in open(os.path.join(IDX, "chunks.jsonl"))]
        self.emb = np.load(os.path.join(IDX, "emb.npy"))
        self.meta = json.load(open(os.path.join(IDX, "index_meta.json")))
        self._model = None
        self._build_bm25()
        self._build_roman()
        self._build_substr()

    # ---------- lexical ----------
    def _build_bm25(self):
        self.docs = [TOKEN.findall(r["text"].lower()) for r in self.rows]
        self.dl = np.array([len(d) for d in self.docs], dtype=np.float32)
        self.avgdl = float(self.dl.mean())
        self.post = collections.defaultdict(dict)
        for i, d in enumerate(self.docs):
            for t, c in collections.Counter(d).items():
                self.post[t][i] = c
        n = len(self.docs)
        self.idf = {t: math.log(1 + (n - len(p) + 0.5) / (len(p) + 0.5))
                    for t, p in self.post.items()}

    def bm25(self, query, k=50, k1=1.5, b=0.75):
        scores = collections.defaultdict(float)
        for t in TOKEN.findall(query.lower()):
            p = self.post.get(t)
            if not p:
                continue
            idf = self.idf[t]
            for i, c in p.items():
                denom = c + k1 * (1 - b + b * self.dl[i] / self.avgdl)
                scores[i] += idf * c * (k1 + 1) / denom
        return sorted(scores.items(), key=lambda x: -x[1])[:k]

    # ---------- romanized ----------
    def _build_roman(self):
        """Index a consonant skeleton per chunk so romanized queries can match
        Gujarati script. Built over the corpus (deterministic) rather than the
        query (ambiguous)."""
        self.skel_post = collections.defaultdict(set)
        for i, r in enumerate(self.rows):
            if r.get("lang") != "gu":
                continue
            for t in set(T.skel_tokens_gujarati(r["text"])):
                self.skel_post[t].add(i)
        self.skel_keys = list(self.skel_post.keys())
        n = max(len(self.rows), 1)
        self.skel_idf = {k: math.log(1 + n / (len(v) + 1)) for k, v in self.skel_post.items()}

    def roman(self, query, k=50, foreign_only=False):
        """Skeleton match. Precision matters more than recall here: a loose
        containment match on an English fragment ("importance" -> "mprtnc")
        produces noise that outranks the real answer once this channel is
        weighted up. So short tokens must match exactly, long ones need a high
        overlap ratio, and weak tails are dropped."""
        qs = T.skel_tokens_query(query, foreign_only=foreign_only)
        if not qs:
            return []
        scores = collections.defaultdict(float)
        matched = 0
        for qt in qs:
            best = {}
            for ck in self.skel_keys:
                if qt == ck:
                    w = 1.0
                elif len(qt) >= 5 and len(ck) >= 5 and (qt in ck or ck in qt):
                    ratio = min(len(qt), len(ck)) / max(len(qt), len(ck))
                    if ratio < 0.6:
                        continue
                    w = 0.6 * ratio
                else:
                    continue
                best[ck] = w
            if not best:
                continue
            matched += 1
            for ck, w in best.items():
                idf = self.skel_idf[ck]
                for i in self.skel_post[ck]:
                    scores[i] += w * idf
        if not scores:
            return []
        ranked = sorted(scores.items(), key=lambda x: -x[1])[:k]
        # drop the weak tail - it is almost always coincidental overlap
        floor = ranked[0][1] * 0.35
        return [(i, sc) for i, sc in ranked if sc >= floor]

    # ---------- gujarati substring ----------
    def _build_substr(self):
        """Gujarati is agglutinative: પૂજા appears inside નિત્યપૂજાનો, પૂજામાં,
        પૂજાનો. Whole-token BM25 misses all of those, so index the distinct
        Gujarati tokens and match query terms as substrings of them."""
        self.gvocab = collections.defaultdict(set)
        for i, r in enumerate(self.rows):
            for t in set(re.findall("[઀-૿]{2,}", r["text"])):
                self.gvocab[t].add(i)
        self.gkeys = list(self.gvocab.keys())
        n = max(len(self.rows), 1)
        self.gidf = {t: math.log(1 + n / (len(v) + 1)) for t, v in self.gvocab.items()}

    def substr(self, query, k=50):
        qs = [t for t in re.findall("[઀-૿]{3,}", query)]
        if not qs:
            return []
        scores = collections.defaultdict(float)
        for qt in qs:
            for ct in self.gkeys:
                if qt == ct:
                    w = 1.0
                elif qt in ct:
                    w = 0.8 * len(qt) / len(ct)
                else:
                    continue
                idf = self.gidf[ct]
                for i in self.gvocab[ct]:
                    scores[i] += w * idf
        return sorted(scores.items(), key=lambda x: -x[1])[:k]

    # ---------- dense ----------
    def model(self):
        if self._model is None:
            from sentence_transformers import SentenceTransformer
            import torch
            dev = "mps" if torch.backends.mps.is_available() else "cpu"
            self._model = SentenceTransformer(self.meta["model"], device=dev)
        return self._model

    def dense(self, query, k=50):
        q = self.model().encode([query], normalize_embeddings=True,
                                convert_to_numpy=True).astype(np.float32)
        sims = self.emb @ q[0]
        top = np.argpartition(-sims, min(k, len(sims) - 1))[:k]
        top = top[np.argsort(-sims[top])]
        return [(int(i), float(sims[i])) for i in top]

    # ---------- query typing ----------
    ENGLISH_HINT = re.compile(
        r"\b(what|who|why|how|when|where|is|are|the|of|and|to|in|about|does|do|"
        r"mean|means|explain|tell|story|stories|life|childhood)\b", re.I)

    def query_kind(self, q):
        if GUJ.search(q):
            return "gu"
        if self.ENGLISH_HINT.search(q):
            return "en"
        return "rom"          # latin letters, no English markers -> romanized Gujarati

    # ---------- fusion ----------
    def search(self, query, k=8, rrf_k=60):
        kind = self.query_kind(query)
        d = self.dense(query, k=50)
        l = self.bm25(query, k=50)
        # An English question about a Gujarati concept is best served by asking
        # the question in Gujarati as well; cached, so this costs nothing twice.
        td = tl = ts = []
        gu = qtrans.translate(query) if kind == "en" else query
        if gu:
            if kind == "en":
                td = self.dense(gu, k=50)
                tl = self.bm25(gu, k=50)
            ts = self.substr(gu, k=50)
        # For an English question, only the non-English words (transliterated
        # terms like "atmabuddhi") should drive the skeleton channel.
        rm = self.roman(query, k=50, foreign_only=(kind == "en"))
        # For romanized Gujarati both dense and BM25 are unreliable - they match
        # the English books on surface form - so the transliteration channel has
        # to outweigh them rather than be outvoted 2-to-1.
        w = {"gu": (1.0, 1.0, 0.6), "en": (0.8, 0.8, 0.8),
             "rom": (0.5, 0.4, 2.5)}[kind]
        rank = collections.defaultdict(float)
        for r, (i, _s) in enumerate(d):
            rank[i] += w[0] / (rrf_k + r + 1)
        for r, (i, _s) in enumerate(l):
            rank[i] += w[1] / (rrf_k + r + 1)
        for r, (i, _s) in enumerate(rm):
            rank[i] += w[2] / (rrf_k + r + 1)
        for r, (i, _s) in enumerate(td):
            rank[i] += 1.1 / (rrf_k + r + 1)
        for r, (i, _s) in enumerate(tl):
            rank[i] += 0.7 / (rrf_k + r + 1)
        for r, (i, _s) in enumerate(ts):
            rank[i] += (1.0 if kind == "en" else 0.7) / (rrf_k + r + 1)
        dense_s = dict(d)
        out = []
        for i, sc in sorted(rank.items(), key=lambda x: -x[1])[:k]:
            row = dict(self.rows[i])
            row["score"] = round(sc, 5)
            row["dense"] = round(dense_s.get(i, float("nan")), 4)
            out.append(row)
        return out


def show(hits):
    for h in hits:
        tag = "AUDIO*" if h.get("source_type") == "audio" else "book  "
        print(f"\n  [{tag}] {h['cite']}   (score {h['score']:.4f}, dense {h['dense']})")
        t = re.sub(r"\s+", " ", h["text"])
        print("    " + t[:260] + ("…" if len(t) > 260 else ""))


if __name__ == "__main__":
    import sys
    c = Corpus()
    print(f"loaded {len(c.rows):,} chunks, model {c.meta['model']}")
    for q in sys.argv[1:]:
        print("\n" + "=" * 78)
        print("QUERY:", q)
        print("=" * 78)
        show(c.search(q))
