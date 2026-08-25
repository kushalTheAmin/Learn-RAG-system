# -*- coding: utf-8 -*-
"""Answer composition over retrieved passages.

Two rules drive the design, both agreed up front:

1. Never improvise.  If the retrieved passages do not contain the answer, say so.
   A fluent wrong answer attributed to Swamiji is worse than no answer.
2. Always show the source.  The passage is quoted verbatim with its citation, so
   a reader can check the model rather than trust it.

The LLM is pluggable and optional.  With no API key the system still returns the
retrieved passages, which is genuinely useful on its own.
"""
import hashlib, json, os, re, sqlite3, time

from .config import INDEX as IDX, GEMINI_MODEL
from .config import ANSWER_CACHE as CACHE

SYSTEM = """You answer questions about Swaminarayan satsang using ONLY the numbered passages provided.

Rules, in order of importance:
1. Use only what the passages say. Never add facts, names, dates or teachings that are not there.
2. If the passages do not answer the question, say exactly that and stop. Do not guess.
3. Cite the passage number(s) you used, like [1] or [2].
4. Answer in the SAME language the question was asked in. If the question is in Gujarati, answer in Gujarati. If it is romanized Gujarati, answer in Gujarati script.
5. Be brief - a few sentences. The passages themselves are shown to the reader separately.
6. A passage marked (auto-transcribed) came from speech recognition and may contain errors. You may use it for meaning, but never quote it as exact words.
"""

RATE_LIMITED = "__RATE_LIMITED__"

NOT_FOUND = {
    "gu": "આ પ્રશ્નનો ઉત્તર ઉપલબ્ધ સંદર્ભોમાં મળ્યો નથી.",
    "en": "I could not find an answer to this in the available sources.",
}


def q_lang(q):
    if re.search("[઀-૿]", q):
        return "gu"
    return "en"


def build_prompt(question, hits):
    lines = []
    for i, h in enumerate(hits, 1):
        tag = " (auto-transcribed, may contain errors)" if h.get("unverified") else ""
        lines.append(f"[{i}] Source: {h['cite']}{tag}\n{h['text']}")
    return f"PASSAGES:\n\n" + "\n\n".join(lines) + f"\n\nQUESTION: {question}"


# ---------- cache ----------
def _db():
    os.makedirs(IDX, exist_ok=True)
    c = sqlite3.connect(CACHE)
    c.execute("CREATE TABLE IF NOT EXISTS answers "
              "(k TEXT PRIMARY KEY, q TEXT, answer TEXT, hits TEXT, ts REAL)")
    return c


def norm_q(q):
    return re.sub(r"\s+", " ", q.strip().lower())


def cache_get(q):
    k = hashlib.sha256(norm_q(q).encode()).hexdigest()
    c = _db()
    r = c.execute("SELECT answer, hits FROM answers WHERE k=?", (k,)).fetchone()
    c.close()
    return (r[0], json.loads(r[1])) if r else None


def cache_put(q, answer, hits):
    k = hashlib.sha256(norm_q(q).encode()).hexdigest()
    c = _db()
    c.execute("INSERT OR REPLACE INTO answers VALUES (?,?,?,?,?)",
              (k, q, answer, json.dumps(hits, ensure_ascii=False), time.time()))
    c.commit(); c.close()


def cache_stats():
    c = _db()
    n = c.execute("SELECT COUNT(*) FROM answers").fetchone()[0]
    c.close()
    return n


# ---------- LLM ----------
def _retry_after(err, default=5.0, cap=15.0):
    """Gemini puts the wait in the error body ("Please retry in 4.1s")."""
    try:
        msg = err.read().decode("utf-8", "replace")
        m = re.search(r"retry in ([\d.]+)s", msg)
        if m:
            return min(float(m.group(1)) + 0.7, cap)
    except Exception:
        pass
    return default


def call_llm(question, hits):
    """Gemini free tier if a key is present; otherwise None (search-only mode)."""
    key = os.environ.get("GEMINI_API_KEY")
    if not key:
        return None
    import urllib.request
    model = GEMINI_MODEL
    url = (f"https://generativelanguage.googleapis.com/v1beta/models/{model}"
           f":generateContent?key={key}")
    body = {
        "systemInstruction": {"parts": [{"text": SYSTEM}]},
        "contents": [{"role": "user", "parts": [{"text": build_prompt(question, hits)}]}],
        # thinking is always on for 3.x flash and is billed from the same output
        # budget, so this has to be generous or answers truncate mid-word
        "generationConfig": {"temperature": 0.2, "maxOutputTokens": 4096},
    }
    # The free tier allows 20 requests/minute. A 429 is an expected condition
    # under load, not a crash: retry once, then degrade to search-only so the
    # user still gets cited passages instead of an error page.
    import time
    d = None
    for attempt in range(3):
        try:
            req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                         headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(req, timeout=60) as r:
                d = json.loads(r.read())
            break
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < 2:
                time.sleep(_retry_after(e))
                continue
            return RATE_LIMITED if e.code == 429 else None
        except Exception:
            return None
    if d is None:
        return None
    try:
        cand = d["candidates"][0]
        txt = cand["content"]["parts"][0]["text"].strip()
        if cand.get("finishReason") not in (None, "STOP"):
            txt += f"\n\n<sub>[truncated: {cand['finishReason']}]</sub>"
        return txt
    except (KeyError, IndexError):
        return None


def answer(corpus, question, k=6, use_cache=True):
    if use_cache:
        c = cache_get(question)
        if c:
            return {"answer": c[0], "hits": c[1], "cached": True}
    hits = corpus.search(question, k=k)
    if not hits:
        return {"answer": NOT_FOUND[q_lang(question)], "hits": [], "cached": False}
    text = call_llm(question, hits)
    limited = text == RATE_LIMITED
    if text is None or limited:
        text = ""          # search-only: the passages speak for themselves
    else:
        cache_put(question, text, hits)
    return {"answer": text, "hits": hits, "cached": False, "rate_limited": limited}
