# -*- coding: utf-8 -*-
"""Krishna / Girdhar / Govardhan legacy Gujarati font -> Unicode.

Keyed on the font's own ASCII glyph names, so the table is stable regardless of
how the PDF text extractor renders the legacy bytes.

Three structural rules beyond plain substitution:
  1. KANO DIGRAPH - some letters are drawn as base glyph + the kano stem glyph
     ('Icircumflex'). The same glyph alone is the aa-matra, so these are
     resolved before substitution.
  2. COMPOSITION  - independent vowels are built as A + matra; the o/au matras
     are built as kano + e/ai.
  3. REORDER      - i-matra is stored in visual order (before its consonant) and
     repha is stored after the cluster. Both move to logical order.
"""
import json, os, re

from .config import KRISHNA_ENC
VISARGA_OR_DASH = "\u0002"
REPHA = ""   # internal sentinel

# glyph name -> Unicode Gujarati
GLYPH = {
    "Icircumflex": "ા",     # aa-matra
    "dotlessi": "ે",        # e-matra
    "fi": "ન",              # na
    "divide": "ત",          # ta
    "perthousand": "વ",     # va
    "guilsinglleft": "મ",   # ma
    "breve": "ો",           # o-matra
    "fl": "ર",              # ra
    "questiondown": "ક",    # ka
    "Igrave": "ી",          # ii-matra
    "plusminus": "અ",       # a
    "guilsinglright": "ય",  # ya
    "guillemotright": "છ",  # chha
    "Edieresis": "હ",       # ha
    "lozenge": "થ",         # tha
    "radical": "ગ",         # ga
    "currency": "ભ",        # bha
    "Agrave": "ટ",          # tta
    "underscore": "ં",      # anusvara
    "ydieresis": "દ",        # da
    "quoteright": "પ",      # pa
    "H": "ણ",               # nna  (needs kano)
    "Z": "ક્ષ",   # ksha (needs kano)
    "ellipsis": "જ",        # ja
    "Aacute": "સ",          # sa
    "l": "શ્ર",   # shra
    "V": "સ્",         # s + virama
    "Idieresis": "િ",       # i-matra
    "quotedblbase": "િ",    # i-matra (narrow variant)
    "Acircumflex": "શ",     # sha
    "fraction": "બ",        # ba
    "ogonek": "્ર",    # virama + ra
    "otilde": "હ્મ",  # hma
    "logicalnot": "ખ",      # kha  (khub, alekhva)
    "quotesinglbase": "ળ",  # lla (sambhali, bal, mul)
    "Otilde": "ડ",          # dda
    "periodcentered": "લ",  # la
    "quoteleft": "ધ",       # dha
    "notequal": "પ્ર",  # pra
    "mu": "ઉ",              # u
    "yen": "ઈ",             # ii
    "I": "ત્",         # t + virama
    "guillemotleft": "ચ",   # cha
    "infinity": "જી",  # jii
    "h": "ત્ર",   # tra (needs kano)
    "at": "ક્",        # k + virama
    "S": "લ્",         # l + virama
    "w": "રૂ",         # ruu
    "W": "ષ્",         # sh + virama
    "circumflex": "ૈ",      # ai-matra
    "florin": "દ્ર",   # dra
    "i": "જ્ઞ",   # jna
    "Uacute": "ૃ",          # vocalic r matra
    "F": "જ્",         # j + virama
    "Ydieresis": "ીં", # ii + anusvara
    "r": "શ્વ",   # shva
    "paragraph": "દ્વ",  # dva
    "copyright": "દ્ધ",  # ddha
    "Omega": "જા",     # ja + kano
    "k": "ત્ત",   # tta
    "J": "થ્",         # th + virama
    "L": "ન્",         # n + virama
    "oslash": "ક્ર",   # kra
    "AE": "જ્રા",  # jraa (vajrasana) [user-confirmed]
    "egrave": "હ્ય",   # hya
    "apple": "ુ",           # u-matra
    "v": "રુ",         # ru
    "summation": "ઋ",       # vocalic r
    "Ograve": "ૂ",         # uu-matra (khub, vibhuti, purvak)
    "Ecircumflex": "ષ",    # ssa (vishesh, varsh)
    "Atilde": "ઠ",         # ttha (kathin, kathor)
    "T": "વ્",       # v + virama
    "B": "ગ્",       # g + virama
    "M": "પ્",       # p + virama
    "Q": "મ્",        # m + virama (daramyaan)
    "ccedilla": "શ્ચ",  # shcha (tapashcharya)
    "OE": "ફ",             # pha (taraf)
    "Oacute": "ં",         # anusvara (nondh)
    "ring": "્",           # virama (sadguru)
    "C": "ઘ",              # gha (ghana)
    "backslash": "ુ",      # u-matra (haju)
    "partialdiff": "ઊ",    # uu
    "dieresis": "ઊ",       # uu (variant)
    "greaterequal": "ઇ",   # i (indra, idam)
    "ordmasculine": "દૃ", # da + vocalic-r (drashtant)
    "degree": "દ્દ",   # dda (uddeshine)
    "trademark": "ઉં",     # u + anusvara (umar, thaun)
    "exclamdown": "ફ",     # pha
    "udieresis": "\u0ad0",      # om
    "oe": "ઢ",             # ddha (kadhi) [confirmed by user]
    "germandbls": "ઠ્ઠ",  # tttha (chiththi)
    "edieresis": "શ્ન",  # shna (prashna)
    "lessequal": "ૃ",      # vocalic-r matra (samruddhi, pravrutti, vachanamrut)
    "dotaccent": "ૌ",      # au-matra (chaud, Saubhari, Kaurav)
    "caron": "્ર",     # virama+ra (Dhrutrashtra)
    "less": "ુ",           # u-matra (rajkunvar, rajkumar)
    "u": "્ય",        # y + virama (chadyo, puchhyo)
    "A": "ખ્",        # kh + virama (mukhya, rakhya)
    "Y": "ળ્",        # ll + virama (malyo, chhalyo)
    "O": "બ્",        # b + virama (shabda)
    "P": "ભ્",        # bh + virama (abhyaas)
    "f": "શ્",   # sh+virama (shlok)
    "K": "ધ્",        # dh + virama (dhyaan, madhya)
    "greater": "ૂ",        # uu-matra (kutra)
    "bullet": "દ્મ",   # dma (padmasana)
    "Ugrave": "ં",         # anusvara (karyun, karyaan)
    "emdash": VISARGA_OR_DASH,   # overloaded - resolved by context below
    "braceleft": "ઝ",      # jha (jhanjhvana - mirage)
    "p": "ષ્ટ",  # shtta (ashtanga, drashtant)
    "asterisk": "ં",       # anusvara (karyun)
    "Ucircumflex": REPHA,        # repha (narka) [user-confirmed]
    "pi": "ઈં",            # ii + anusvara (intadi, intala) [confirmed from page image]
    "E": "ચ્",        # ch + virama (ichchha)
    "t": "દ્દ",   # dda (uddeshine)
    "quotedblleft": "\u201c",
    "quotedblright": "\u201d",
    "z": "\u0aa6\u0acd\u0aaf",       # dya (kharidyun, vidya)
    "y": "\u0a95\u0acd\u0a95",       # kka (nakki, dhakka)
    "x": "\u0ab9\u0ac3",             # h+vocalic-r (hruday)
    "g": "\u0abf\u0a82",             # i-matra+anusvara (hindola, chintamani)
    "e": "\u0a9b\u0ac2",             # chhuu (chhute)
    "b": "\u0aa3\u0ac1",             # nna+u (nirdoshpanun, apanun)
    "o": "\u0a82",                    # anusvara (kanth, kanchan)
    "R": "\u0aaf\u0acd",             # y+virama (sukhashayya)
    "U": "\u0ab6\u0acd\u0aaf",      # shya (adrushyanti)
    "ucircumflex": "\u0abd",          # avagraha (jnatvaa'tha)
    "a": REPHA + "\u0ac0",       # repha + ii  (samadarshi)
    "integral": "\u0a87\u0a82",       # i+anusvara (England, English)
    "Oslash": "\u0a9c\u0acd\u0ab0",  # jra (vajrapat)
    "ocircumflex": "\u0ab8\u0acd\u0ab0",  # sra (sahasradal)
    "d": "\u0aab\u0ac1",              # phu (prafullit)
    "N": "\u0aab\u0acd",              # ph+virama (vedafya)
    "Ocircumflex": "",                 # kerning glyph, no letter (Gopalanand)
    "macron": "\u0aa8\u0acd\u0aa8",  # nna (nishpanna)
    "oacute": "\u2013",               # en dash (Vishwa-vyashti)
    "eacute": "\u0ab9\u0acd\u0aa8",    # hna (chihno)
    "daggerdbl": "\u0a9d\u0acd",        # jh+virama (sujhyun)
    "tilde": "\u0ac9",                   # candra-o (Dr.)
    "hungarumlaut": REPHA,       # repha marker
}

# letters drawn as <base glyph> + kano stem
KANO_DIGRAPH = {"H", "Z", "h", "i", "egrave", "C", "k", "S"}
KANO_GLYPH = "Icircumflex"

# base+kano spells the full letter; the bare glyph is its half-form
KANO_FULL = {"S": "\u0ab2"}

DIGITS = {str(d): chr(0x0AE6 + d) for d in range(10)}

COMPOSE = [("ાે", "ો"), ("ાૈ", "ૌ"), ("ાો", "ો"), ("ેા", "ો"), ("્ૃ", "ૃ")]
VOWEL = [("અા", "આ"), ("અે", "એ"),
         ("અો", "ઓ"), ("અૈ", "ઐ"),
         ("અુ", "ઉ"), ("અૂ", "ઊ")]

CONS = set(chr(c) for c in range(0x0A95, 0x0AB4)) | set("વશષસહળ")
VIRAMA = "્"
IMATRA = "િ"


CONFUSABLE = {"\u03bc": "\u00b5", "\u03a9": "\u2126", "\u00b5": "\u00b5"}


def _char_to_glyph(encfile=None):
    rows = json.load(open(encfile or KRISHNA_ENC))
    m = {r["char"]: r["glyph"] for r in rows if r["char"]}
    for alt, canon in CONFUSABLE.items():
        if canon in m and alt not in m:
            m[alt] = m[canon]
    return m


def reorder(s):
    out = []
    i = 0
    while i < len(s):
        if s[i] == IMATRA:
            j = i + 1
            tail = [IMATRA]
            while j < len(s) and s[j] in "\u0a81\u0a82\u0a83":
                tail.append(s[j]); j += 1
            seq = []
            while j < len(s) and s[j] in CONS:
                seq.append(s[j]); j += 1
                if j < len(s) and s[j] == VIRAMA and j + 1 < len(s) and s[j + 1] in CONS:
                    seq.append(s[j]); j += 1
                else:
                    break
            if seq:
                out += seq + tail; i = j; continue
        out.append(s[i]); i += 1
    s = "".join(out)
    s = re.sub(r"((?:[ક-હ]્)*[ક-હ][ા-ૌઁ-ઃ]*)" + REPHA,
               "ર્\\1", s)
    # visarga if glued to a Gujarati letter, otherwise a real em-dash
    s = re.sub(r"(?<=[\u0A80-\u0AFF])" + VISARGA_OR_DASH, "ઃ", s)
    s = s.replace(VISARGA_OR_DASH, ":")
    s = s.replace("\u201c\u201c", "\u201c").replace("\u201d\u201d", "\u201d")
    s = s.replace("\u0acd\u0abe", "")     # stray virama+kano
    s = s.replace("\u0acd\u0acb", "\u0ac7")  # virama+o -> e (pratye, dhyeya)
    s = re.sub("\u0a82([\u0abe-\u0acc])", lambda m: m.group(1) + "\u0a82", s)
    s = s.replace("\u0acd\u0ac7", "\u0ac7")  # stray virama before e
    return s.replace(REPHA, "")


def convert(text, c2g=None):
    if c2g is None:
        c2g = _char_to_glyph()
    out = []
    i = 0
    while i < len(text):
        ch = text[i]
        g = c2g.get(ch)
        if g in KANO_DIGRAPH and i + 1 < len(text) and c2g.get(text[i + 1]) == KANO_GLYPH:
            out.append(KANO_FULL.get(g, GLYPH[g])); i += 2; continue
        if g and g in GLYPH:
            v = GLYPH[g]
            # a digraph letter written without its kano stem is the half-form
            nxt = c2g.get(text[i + 1]) if i + 1 < len(text) else None
            nxt_is_mark = bool(nxt and GLYPH.get(nxt) and
                               all("\u0a81" <= c <= "\u0a83" or "\u0abe" <= c <= "\u0acd"
                                   for c in GLYPH[nxt]))
            if (g in KANO_DIGRAPH and v and not v.endswith(VIRAMA)
                    and not nxt_is_mark):
                v = v + VIRAMA
            out.append(v); i += 1; continue
        if ch in DIGITS:
            out.append(DIGITS[ch]); i += 1; continue
        out.append(ch); i += 1
    s = "".join(out)
    for a, b in COMPOSE:
        s = s.replace(a, b)
    for a, b in VOWEL:
        s = s.replace(a, b)
    return reorder(s)
