# -*- coding: utf-8 -*-
"""English -> Gujarati query translation, cached permanently.

The corpus is overwhelmingly Gujarati.  A dense multilingual model bridges some
English questions to Gujarati passages, but not reliably for domain concepts
("atmabuddhi", "the soul leaving the body").  Translating the query and searching
with both versions attacks that directly instead of tuning channel weights.

Cost is negligible: one small call per *distinct* question, cached forever, so
repeat traffic is free.  Falls back to a built-in glossary when no API key is
present, so the system never depends on the network to work at all.
"""
import json, os, re, sqlite3, urllib.request

from .config import INDEX as IDX, GEMINI_MODEL
from .config import QTRANS_CACHE as CACHE

# Core satsang vocabulary. Used as the offline fallback, and injected into the
# translation prompt so the model uses the community's own terms.
GLOSSARY = {
    "soul": "આત્મા", "self": "આત્મા", "god": "ભગવાન", "lord": "ભગવાન",
    "guru": "ગુરુ", "saint": "સંત", "sadhu": "સાધુ", "devotee": "ભક્ત",
    "devotion": "ભક્તિ", "worship": "પૂજા", "prayer": "પ્રાર્થના",
    "glory": "મહિમા", "greatness": "મહિમા", "knowledge": "જ્ઞાન",
    "detachment": "વૈરાગ્ય", "desire": "વાસના", "anger": "ક્રોધ",
    "greed": "લોભ", "lust": "કામ", "ego": "અહંકાર", "pride": "માન",
    "jealousy": "ઈર્ષ્યા", "death": "મૃત્યુ", "body": "દેહ",
    "liberation": "મોક્ષ", "scripture": "શાસ્ત્ર", "temple": "મંદિર",
    "service": "સેવા", "company": "સંગ", "association": "સત્સંગ",
    "faith": "શ્રદ્ધા", "conviction": "નિશ્ચય", "mind": "મન",
    "peace": "શાંતિ", "happiness": "સુખ", "misery": "દુઃખ",
    "form": "મૂર્તિ", "image": "મૂર્તિ", "command": "આજ્ઞા",
    "discipline": "નિયમ", "virtue": "ગુણ", "fault": "દોષ",
    "purity": "શુદ્ધિ", "meditation": "ધ્યાન", "remembrance": "સ્મરણ",
    "teaching": "ઉપદેશ", "life": "જીવન", "childhood": "બાળપણ",
    "story": "પ્રસંગ", "incident": "પ્રસંગ", "daily": "રોજ",
    "maya": "માયા", "atma": "આત્મા", "brahmarup": "બ્રહ્મરૂપ",
    "akshar": "અક્ષર", "purushottam": "પુરુષોત્તમ", "satsang": "સત્સંગ",
    "bhakti": "ભક્તિ", "gyan": "જ્ઞાન", "vairagya": "વૈરાગ્ય",
    "dharma": "ધર્મ", "moksha": "મોક્ષ", "murti": "મૂર્તિ",
    "seva": "સેવા", "agna": "આજ્ઞા", "nishtha": "નિષ્ઠા",
    "mahima": "મહિમા", "swarup": "સ્વરૂપ", "prasang": "પ્રસંગ",
    "vachanamrut": "વચનામૃત", "kirtan": "કીર્તન", "puja": "પૂજા",
    "renunciation": "ત્યાગ", "scriptures": "શાસ્ત્ર", "human": "મનુષ્ય",
    "birth": "જન્મ", "rare": "દુર્લભ", "obey": "આજ્ઞા", "wish": "રાજીપો",
}

PROMPT = ("Translate this question into Gujarati for searching Swaminarayan satsang "
          "scripture. Output ONLY the Gujarati translation, nothing else. Use the "
          "traditional satsang term where one exists (soul=આત્મા, glory=મહિમા, "
          "devotion=ભક્તિ, detachment=વૈરાગ્ય, saint=સંત).\n\nQuestion: ")


def _db():
    os.makedirs(IDX, exist_ok=True)
    c = sqlite3.connect(CACHE)
    c.execute("CREATE TABLE IF NOT EXISTS t (q TEXT PRIMARY KEY, gu TEXT)")
    return c


def glossary_expand(q):
    """Offline fallback: swap in known Gujarati terms for English concepts."""
    out = [GLOSSARY[w] for w in re.findall(r"[A-Za-z]+", q.lower()) if w in GLOSSARY]
    return " ".join(out)


def translate(q, use_api=True):
    if re.search("[઀-૿]", q):
        return ""                       # already Gujarati
    c = _db()
    row = c.execute("SELECT gu FROM t WHERE q=?", (q,)).fetchone()
    if row:
        c.close()
        return row[0]
    gu = ""
    key = os.environ.get("GEMINI_API_KEY")
    if use_api and key:
        model = GEMINI_MODEL
        url = (f"https://generativelanguage.googleapis.com/v1beta/models/{model}"
               f":generateContent?key={key}")
        body = {"contents": [{"parts": [{"text": PROMPT + q}]}],
                "generationConfig": {"temperature": 0.0, "maxOutputTokens": 2048}}
        # The free tier allows only 20 requests/minute, so a 429 is normal
        # under load rather than an error; fall back instead of failing.
        import time
        for attempt in range(2):
            try:
                req = urllib.request.Request(url, data=json.dumps(body).encode(),
                                             headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=30) as r:
                    d = json.loads(r.read())
                gu = d["candidates"][0]["content"]["parts"][0]["text"].strip()
                gu = "".join(ch for ch in gu if not ch.isascii() or ch.isspace()).strip()
                break
            except urllib.error.HTTPError as e:
                if e.code == 429 and attempt == 0:
                    time.sleep(2)
                    continue
                gu = ""
                break
            except Exception:
                gu = ""
                break
    if not gu:
        gu = glossary_expand(q)
    c.execute("INSERT OR REPLACE INTO t VALUES (?,?)", (q, gu))
    c.commit(); c.close()
    return gu
