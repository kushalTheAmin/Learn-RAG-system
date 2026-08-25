# -*- coding: utf-8 -*-
"""Split the converted books (and audio transcripts) into retrievable passages.

Every chunk keeps enough metadata to cite it exactly — book, page, or for audio
the recording and a timestamp — because the system must be able to show a user
where an answer came from rather than paraphrase from nowhere.
"""
import glob, json, os, re

CONV = "/Users/kushal/Desktop/Satsang/_converted"
TRANS = "/Users/kushal/Desktop/Satsang/_transcripts"
OUT = "/Users/kushal/Desktop/Satsang/_index/chunks.jsonl"

# human-readable titles for citation
TITLES = {
    "Swamini_Vato_36": ("સ્વામીની વાતો", "Swamini Vato", "gu"),
    "Aksharbrahman_Gunatitanand_Swami_Part_1": ("અક્ષરબ્રહ્મ ગુણાતીતાનંદ સ્વામી ભાગ ૧",
                                                "Aksharbrahman Gunatitanand Swami, Part 1", "gu"),
    "Brahmswarup_Yogiji_Maharaj_Sanxispt_Jivancharitra_Sampurn":
        ("બ્રહ્મસ્વરૂપ યોગીજી મહારાજ — સંક્ષિપ્ત જીવનચરિત્ર",
         "Brahmaswarup Yogiji Maharaj — Concise Life", "gu"),
    "SAHRADAYI": ("સહૃદયી", "Sahradayi", "gu"),
    "4.MANAN CHINTAN": ("મનન ચિંતન", "Manan Chintan", "gu"),
    "Bhede Sakshi Anant na 2": ("ભેદે સાક્ષી અનંતના — ભાગ ૨", "Bhede Sakshi Anantna, Part 2", "gu"),
    "Bhede Sakshi Anant na 3": ("ભેદે સાક્ષી અનંતના — ભાગ ૩", "Bhede Sakshi Anantna, Part 3", "gu"),
    "10-10-1993-Swamiji-Gosti": ("સ્વામીજી ગોષ્ઠિ ૧૦-૧૦-૧૯૯૩", "Swamiji Gosthi 10-10-1993", "gu"),
    "ચિનમય ધોધ..": ("ચિન્મય ધોધ", "Chinmay Dhodh", "gu"),
    "SahajanandCharitra-eng": ("સહજાનંદ ચરિત્ર", "Sahajanand Charitra", "en"),
    "GhanshyamCharitra-eng": ("ઘનશ્યામ ચરિત્ર", "Ghanshyam Charitra", "en"),
    "KishoreSatsangPravesh-eng": ("કિશોર સત્સંગ પ્રવેશ", "Kishore Satsang Pravesh", "en"),
}
SKIP = {"FINAL-SAMPLE", "SAMPLE-before-after", "PROOFREAD-ME"}

PAGE_RE = re.compile(r"^=====\s*\[(.+?)\]\s*page\s+(\d+)\s*=====$")
GUJ = re.compile("[઀-૿]")
TARGET, OVERLAP, MIN = 700, 120, 90


def lang_of(t):
    g = len(GUJ.findall(t))
    a = sum(1 for c in t if c.isascii() and c.isalpha())
    if g > a:
        return "gu"
    return "en" if a else "other"


def split_passage(text):
    """Greedy sentence-aware packing to ~TARGET chars with a little overlap."""
    parts = re.split(r"(?<=[.!?।])\s+|\n{2,}", text)
    parts = [p.strip() for p in parts if p and p.strip()]
    out, buf = [], ""
    for p in parts:
        if len(buf) + len(p) + 1 <= TARGET or not buf:
            buf = (buf + " " + p).strip()
        else:
            out.append(buf)
            tail = buf[-OVERLAP:]
            cut = tail.find(" ")
            buf = ((tail[cut + 1:] if cut > -1 else "") + " " + p).strip()
    if buf:
        out.append(buf)
    return [c for c in out if len(c) >= MIN]


def books():
    rows = []
    for f in sorted(glob.glob(os.path.join(CONV, "*.txt"))):
        stem = os.path.splitext(os.path.basename(f))[0]
        if stem in SKIP:
            continue
        gu, en, _ = TITLES.get(stem, (stem, stem, "gu"))
        page, buf = None, []
        for line in open(f):
            m = PAGE_RE.match(line.strip())
            if m:
                if buf and page is not None:
                    rows += emit_page(gu, en, page, "".join(buf))
                page, buf = int(m.group(2)), []
            else:
                buf.append(line)
        if buf and page is not None:
            rows += emit_page(gu, en, page, "".join(buf))
    return rows


def emit_page(gu, en, page, text):
    text = re.sub(r"[ \t]+", " ", text).strip()
    if len(text) < MIN:
        return []
    out = []
    for i, c in enumerate(split_passage(text)):
        out.append({"text": c, "source_type": "book", "title_gu": gu, "title_en": en,
                    "page": page, "lang": lang_of(c),
                    "cite": f"{en}, p. {page}", "cite_gu": f"{gu}, પૃ. {page}",
                    "id": f"{en}|p{page}|{i}"})
    return out


def transcripts():
    rows = []
    for f in sorted(glob.glob(os.path.join(TRANS, "*.json"))):
        d = json.load(open(f))
        name = os.path.splitext(os.path.basename(f))[0]
        segs = d.get("segments", [])
        buf, start, idx = "", None, 0
        for s in segs:
            if start is None:
                start = s["start"]
            buf = (buf + " " + s["text"]).strip()
            if len(buf) >= TARGET:
                rows.append(mk_audio(name, d, buf, start, s["end"], idx)); idx += 1
                buf, start = "", None
        if len(buf) >= MIN:
            rows.append(mk_audio(name, d, buf, start or 0, segs[-1]["end"] if segs else 0, idx))
    return rows


def mk_audio(name, d, text, start, end, i):
    m, sec = divmod(int(start), 60)
    return {"text": text, "source_type": "audio", "title_gu": name, "title_en": name,
            "start_sec": start, "end_sec": end, "lang": lang_of(text),
            "source_file": d.get("source", ""),
            "cite": f"{name} @ {m:02d}:{sec:02d}", "cite_gu": f"{name} @ {m:02d}:{sec:02d}",
            "id": f"{name}|{int(start)}|{i}", "unverified": True}


if __name__ == "__main__":
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    rows = books() + transcripts()
    with open(OUT, "w") as fh:
        for r in rows:
            fh.write(json.dumps(r, ensure_ascii=False) + "\n")
    import collections
    by = collections.Counter(r["title_en"] for r in rows)
    lang = collections.Counter(r["lang"] for r in rows)
    print(f"{len(rows):,} chunks -> {OUT}")
    print("by language:", dict(lang))
    for k, v in by.most_common():
        print(f"   {v:>6,}  {k[:60]}")
