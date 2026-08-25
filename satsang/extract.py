# -*- coding: utf-8 -*-
"""Font-aware text extraction for legacy-encoded Gujarati PDFs.

The core problem with plain extract_text(): a page mixes several fonts, and each
legacy font needs a DIFFERENT byte->Unicode table.  Running Latin or Devanagari
runs through the Gujarati table is what produced most of the residual garbage.

Here each span is routed by its font name:
    SHREE-GUJ* / Krishna family  -> the matching legacy Gujarati table
    SHREE-DEV*                   -> the legacy Devanagari table
    Latin text fonts             -> passed through untouched
    symbol fonts                 -> dropped
"""
import re

from . import shreeguj, shreedev, krishna

_K2G = None


def _k2g():
    global _K2G
    if _K2G is None:
        _K2G = krishna._char_to_glyph()
    return _K2G

GUJ_LEGACY = re.compile(r"SHREE-?GUJ", re.I)
KRISHNA = re.compile(r"krishna|girdhar|giridhar|govardhan|mani\d|suchitra|gokul|chitra|panna|palmsprings", re.I)
SANSKRIT_ORN = re.compile(r"omkar|chanakya", re.I)
DEV_LEGACY = re.compile(r"SHREE-?DEV", re.I)
SYMBOL = re.compile(r"wingdings|symbol|zapf|dingbat|SHREE-?SYM", re.I)
LATIN = re.compile(
    r"times|arial|helvetica|calibri|cambria|baskerville|courier|georgia|verdana|"
    r"garamond|palatino|bookantiqua|tahoma|segoe|pramukh|ottawa|charter|minion|myriad|book\\s?antiqua|century|franklin|gill|optima|futura",
    re.I,
)


def classify(font):
    f = re.sub(r"^[A-Z]{6}\+", "", font or "")
    if SYMBOL.search(f) or SANSKRIT_ORN.search(f):
        return "drop"
    if KRISHNA.search(f):
        return "kri"
    if GUJ_LEGACY.search(f):
        return "guj"
    if DEV_LEGACY.search(f):
        return "dev"
    if LATIN.search(f):
        return "latin"
    return "guj"          # unknown legacy font: assume the dominant Gujarati table


# Legacy Gujarati fonts encode text as Latin bytes, so "mostly ASCII" does NOT
# mean English.  What distinguishes them is the accented/punctuation glyphs the
# legacy tables lean on ($ ¡ „ ° © ® ¥ « » ² ¹ ...), which real English text has
# essentially none of.
LEGACY_MARK = re.compile(r"[\u00a1-\u00ff\u0152-\u017f\u02c6-\u02dd"
                         r"\u2013-\u203a\u2044\u2122\u2202-\u2265\ufb01\ufb02$>{}\[\]]")
ENGLISH_WORD = re.compile(r"\b(the|and|of|to|in|is|that|was|for|with|his|"
                          r"he|as|by|on|it|from|this|are|not|but|had|have|"
                          r"which|were|been|their|would|there)\b", re.I)


def looks_english(t):
    letters = [c for c in t if c.isalpha()]
    if len(letters) < 12:
        return False
    if sum(1 for c in letters if c.isascii()) / len(letters) < 0.95:
        return False
    marks = len(LEGACY_MARK.findall(t))
    if marks / max(len(letters), 1) > 0.02:
        return False                      # legacy-encoded, not English
    return bool(ENGLISH_WORD.search(t))


def page_text(page):
    """Return the page's text with each span converted by its own font's table."""
    out_lines = []
    for blk in page.get_text("dict")["blocks"]:
        for line in blk.get("lines", []):
            buf = []
            for sp in line.get("spans", []):
                t = sp.get("text", "")
                if not t:
                    continue
                kind = classify(sp.get("font", ""))
                if kind == "guj" and looks_english(t):
                    kind = "latin"
                if kind == "drop":
                    continue
                if kind == "kri":
                    buf.append(krishna.convert(t, _k2g()))
                elif kind == "guj":
                    buf.append(shreeguj.convert(t))
                elif kind == "dev":
                    buf.append(shreedev.convert(t))
                else:
                    buf.append(t)
            if buf:
                out_lines.append("".join(buf))
    s = "\n".join(out_lines)
    # pypdf/mupdf sometimes split a matra off its base
    s = re.sub(r"(?<=[ऀ-ॿ])[ \t]+(?=[ऀ-ःा-्])", "", s)
    return s


def doc_text(doc, limit=None):
    n = len(doc) if limit is None else min(limit, len(doc))
    return "\n".join(page_text(doc[i]) for i in range(n))
