# -*- coding: utf-8 -*-
"""Word-level quality measurement for the converted books."""
import sys, re, collections, fitz
sys.path.insert(0, "/private/tmp/claude-501/-Users-kushal-Desktop-Personal-New-Model-Project/9c53779b-900b-4423-9784-6ac980db1285/scratchpad")
import extract

BASE = "/Users/kushal/Desktop/Satsang/Books/"
GUJR = re.compile("[઀-૿]")
DEVR = re.compile("[ऀ-ॿ]")
# anything that should never appear inside a Gujarati word
JUNK = re.compile("[A-Za-z -˿ -⁯₠-⯿]")
PUNCT = re.compile("[0-9.,;:!?()\\[\\]{}'\"‘’“”—–/\\-।॥]")
MATRA = set("ાિીુૂૃેૈોૌૅ")
OK_WORDS = {"રૂા", "રૂા."}
VIR = "્"


def bad(w):
    if not GUJR.search(w):
        return None
    if w.strip(".,;:") in OK_WORDS:
        return None
    core = PUNCT.sub("", w)
    core = DEVR.sub("", core)
    core = re.sub("[A-Za-z]{3,}", "", core)
    if JUNK.search(core):
        return "junk-char"
    g = "".join(c for c in w if GUJR.match(c))
    if not g:
        return None
    if g[0] in MATRA or g[0] in "ંઃ" or g[0] == VIR:
        return "starts-matra"
    if re.search("[ા-ૃેૈોૌ]{2}", g):
        return "double-matra"
    if re.search(VIR + "[ા-ૃેૈોૌ]", g):
        return "virama-matra"
    if re.search("\u0a82[\u0abe-\u0acc]", g):
        return "anusvara-order"
    return None


def report(books, label):
    print(f"{'book':<34}{'words':>9}{'bad':>7}{'err%':>8}  causes")
    print("-" * 88)
    tw = tb = 0
    for b in books:
        d = fitz.open(BASE + b)
        dec = extract.doc_text(d)
        ws = [w for w in dec.split() if GUJR.search(w)]
        c = collections.Counter()
        for w in ws:
            x = bad(w)
            if x:
                c[x] += 1
        nb = sum(c.values()); tw += len(ws); tb += nb
        print(f"{b[:32]:<34}{len(ws):>9,}{nb:>7,}{nb*100.0/max(len(ws),1):>7.2f}%  {dict(c.most_common(3))}")
    print("-" * 88)
    print(f"{label:<34}{tw:>9,}{tb:>7,}{tb*100.0/max(tw,1):>7.2f}%")
    return tw, tb


if __name__ == "__main__":
    report(["SAHRADAYI.pdf", "4.MANAN CHINTAN.pdf", "Bhede Sakshi Anant na 2.pdf",
            "10-10-1993-Swamiji-Gosti.pdf", "ચિનમય ધોધ...pdf"],
           "SHREE LIPI TOTAL")
