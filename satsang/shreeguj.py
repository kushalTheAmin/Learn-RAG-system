# -*- coding: utf-8 -*-
"""Shree Lipi Gujarati (SHREE-GUJ*) legacy font -> Unicode Gujarati.

Same structural family as the Krishna converter:
  - some consonants are drawn as <base glyph> + a completer stroke ('$' or '>'),
    with any matra sitting BETWEEN the two, so the completer is simply dropped;
  - independent vowels are composed as A + matra;
  - the o/au matras are composed as kano + e/ai;
  - i-matra is stored in visual order and repha after the cluster.
"""
import re

REPHA = ""

# characters that merely complete a preceding consonant glyph
COMPLETER = set("$>")

CHAR = {
    "\u201e": "\u0a82",   # anusvara  (akhand, chetanaanun)
    "y": "\u0ac1",        # u-matra   (chetanaanun, sadhune)
    "q": "\u0abf",        # i-matra   (divya)
    "r": "\u0abf",        # i-matra   (Swaminarayan, Upanishad)
    "[": "\u0abf",        # i-matra   (bhakti)
    "n": "\u0a95\u0acd\u0ab7",   # ksha (Aksharadham)
    "^": "\u0aa7",        # dha  (Aksharadham, dhanya)
    "X": "\u0aa1",        # dda  (akhand)
    "Q": "\u0a9a",        # cha  (chetana)
    "\u00e2": "\u0aaa\u0acd\u0ab0",  # pra (pratik, pramane)
    "c": "\u0aad",        # bha  (Bhagwan)
    "N": "\u0a97",        # ga   (Bhagwan)
    "\u00ee": "\u0ab6\u0acd\u0ab0",  # shra (Shri)
    "\u00f5": "\u0ab8\u0acd",  # s+virama (Swaminarayan)
    "\u00eb": "\u0ab2\u0acd",  # l+virama (sankalp)
    "\u00a5": "\u0ac8",  # ai-matra; kano+ai composes to au (saune)
    "\u00ea": "\u0ab0\u0AC2",  # ruu (aksharrup)
    "\u00a9": "\u0ac3",  # vocalic-r matra (prithvi, Krishna)
    "\u00d5": "\u0aa5\u0acd",  # th+virama (prithvi)
    "\u00bf": "\u0a96\u0acd",  # kh+virama (rakhya)
    "\u00ec": "\u0ab5\u0acd",  # v+virama (divya)
    "g": "\u0ab2",        # la   (chhupayeli)
    "m": "\u0ab3",        # lla  (sambandhvalama)
    "\u00c5": "\u0a9c\u0abe",  # jaa (thai jaay)
    "\u00c6": "\u0a9c\u0ac0",  # jii (jivan)
    "\u00f0": "\u0ab6\u0acd\u0ab5",  # shva (Ishwar)
    "\u00b0": "\u0acd\u0ab0",  # virama+ra (brahma)
    "\u00fb": "\u0ab9\u0acd\u0aae",  # hma (brahma)
    "\u00f4": "\u0ab7\u0acd\u0a9f",  # shtta (spashta)
    "\u00ba": "\u0ac1",  # u-matra variant (bahu)
    "j": "\u0ab7",        # ssa (Purushottam)
    "{": "\u0ab0\u0ac1",  # ru (Purushottam)
    "\u00d1": "\u0aa4\u0acd\u0aa4",  # tta (Purushottam)
    "\u00d3": "\u0aa4\u0acd\u0ab0",  # tra (trikon)
    "\u201d": "\u0ab8\u0acd\u0aa4\u0acd\u0ab0",  # stra (shastro)
    "i": "\u0ab6",        # sha (shastra)
    "\u00de": "\u0aa8\u0acd",  # n+virama (dhanya)
    "\u00d9": "\u0aa6\u0acd\u0aa7",  # ddha (siddhanto)
    "]": "\u0ac0\u0a82",  # ii+anusvara (ahin)
    "\u00f3": "\u0ab7\u0acd",  # sh+virama (Krishna)
    "\u00e9": "\u0acd\u0aaf",  # y+virama (pragatya)
    "D": "\u0a89",        # u (upasana)
    "B": "\u0a88",        # ii (Divine)
    "\u00bc": "\u0a95\u0acd",  # k+virama (bhakti)
    "\u00b9": "\u0acd",  # virama (Bhagwat, Upanishad)
    "\u00f9": "\u0ab9\u0ac3",  # h+vocalic-r (suhrudbhav, sahrudayi)
    "v": "\u0aa6",        # da (suhrudbhav)
    "\u00d2": "\u0aa4\u0acd\u0aa4\u0acd",  # tt+virama (tattvo)
    "\u00fc": "\u0ab9\u0acd\u0aaf",  # hya (guhya, bahya)
    "\u00d0": "\u0aa4\u0acd",        # t+virama (astitva)
    "\u00a3": REPHA,                  # repha variant
    "\u00fa": "\u0ab9\u0ac3",        # h+vocalic-r variant (sahrudayi)
    "a": "\u0aab",                    # pha (sphurta)
    "\u00d6": "\u0aa6\u0acd\u0ab0",  # dra (indriyo)
    "\u00dc": "\u0aa6\u0acd\u0ab5",  # dva (dvare)
    "\u00fe": "\u0ab3\u0acd",        # ll+virama (talyanun)
    "\u00d7": "\u0aa6\u0ac3",        # d+vocalic-r (drudh, drashtant)
    "Y": "\u0aa2",                    # ddha (drudh)
    "O": "\u0a98",                    # gha (ghaat)
    "\u203a": "\u0ab7\u0acd\u0aa0",  # shttha (sanghnishtha)
    "_": "\u0aa8",        # na  - variant code used by MANAN CHINTAN / Bhede Sakshi
    "`": "\u0aaa",        # pa  - same variant
    "\\": "\u0aa5",       # tha - same variant
    "t": "\u0abf\u0a82",              # i-matra+anusvara  (chintavan, sindhu)
    "\u00a2": "\u0ac7\u0a82",         # e-matra+anusvara  (vahenchi, khenchan)
    "E": "\u0a8a",                    # uu   (ubha)
    "\u00c4": "\u0a9c\u0acd",        # j+virama  (avibhajya, jyare)
    "T": "\u0a9d",                    # jha  (jhankhi)
    "z": "\u0ac1",                    # u-matra variant  (hun)
    "\u00c1": "\u0a97\u0acd",        # g+virama  (lagyo, saubhagyavati)
    "\u00e0": "\u0aaa\u0acd",        # p+virama  (apya, pappa)
    "\u00af": REPHA + "\u0a82",       # repha+anusvara  (karyun, sarvang)
    "\u00b8": "\u0ac5",               # candra-e  (air-conditioned, operation)
    "\u00dd": "\u0aa7\u0acd",        # dh+virama  (adhyatmik)
    "\u00c3": "\u0a9a\u0acd",        # ch+virama  (ichchha)
    "\u00cf": "\u0aa3\u0ac1",        # nna+u  (jamanun, sahishnuta)
    "\u00ed": "\u0ab6\u0acd",        # sh+virama  (Kashmir, avashyak)
    "\u00e5": "\u0aac\u0acd",        # b+virama  (shabdo)
    "\u00be": "\u0a95\u0acd\u0ab0",  # kra  (kram)
    "\u00f2": "\u0ab6\u0acd\u0a9a",  # shcha  (nishchint, tapashcharya)
    "\u00e1": "\u0aaa\u0acd\u0aa4",  # pta  (prapt)
    "\u00bd": "\u0a95\u0acd\u0a95",       # kka (nakki, dhikkar)
    "\u00d8": "\u0aa6\u0acd\u0aa6",       # dda (taddan)
    "\u00ff": "\u0a95\u0acd\u0ab7\u0acd", # kshm- (sukshma, bakshyun)
    "\u2030": "\u0ab2\u0acd\u0ab2",       # lla (Vallabh, Vallabhipur)
    "\u00e4": "\u0aab\u0acd\u0ab0",       # phra (Africa)
    "\u00db": "\u0aa6\u0acd\u0aaf",       # dya (vaidya, adya)
    "\u0178": "\u0ac2",                     # uu-matra variant (hubahu, phul)
    "\u00e6": "\u0aad\u0acd",              # bh+virama (abhyaas, sabhya)
    "F": "\u0a8b",                           # vocalic R (rishi)
    "\u00c2": "\u0a98\u0acd",              # gh+virama (vighna)
    "\u201a": "\u0a97\u0acd\u0aa8",       # gna (agni)
    "W": "\u0aa0",                # ttha (uthaav) [page-verified]
    "\u00e7": "\u0aae\u0acd",    # m+virama (sadharmya) [page-verified]
    "o": "\u0a9c\u0acd\u0a9e",   # jna (gnan) [page-verified]
    "\u00f7": "\u0ab8\u0acd\u0aa4\u0acd\u0ab0",  # stra (shastrarth)
    "J": "\u0a89\u0a82",                          # u+anusvara (thaun, jaun)
    "K": "\u0a8a\u0a82",                          # uu+anusvara (undan, unchi)
    "\u00b2": "\u0acd\u0ab0",                    # virama+ra (industrial, rashtra)
    "\u00f1": "\u0ab6\u0acd\u0aa8",             # shna (prashna)
    "\u00ce": "\u0aa3\u0acd\u0aaf",             # nya (aranya, paranya)
    "\u00df": "\u0aa8\u0acd\u0aa8",             # nna (banne, sannidhya)
    "\u00cc": "\u0aa0\u0acd\u0aa0",             # ththa (chhaththa, bhaththi)
    "w": "\u0ac2",                                 # uu-matra (foot, phul)
    "\u00ef": "\u0ab6\u0acd\u0ab2",             # shla (shlok)
    "\u00a6": "\u0ac8\u0a82",                    # ai+anusvara (main - Hindi)
    "I": "\u0a87\u0a82",                          # i+anusvara (England)
    "\u00cb": "\u0a9f\u0acd\u0a9f",             # tta (batto, Bhatt)
    "\u00fd": "\u0ab3\u0acd",                    # ll+virama (malya, nikalyun)
    "H": "\u0a88\u0a82",             # ii+anusvara (int - brick)
    "\u00bb": "\u0a82",              # anusvara (kinchit)
    "\u2026": "\u0abf\u0a82",       # i-matra+anusvara (boarding, recording)
    "\u00e3": "\u0aab\u0acd",       # ph+virama (photographs)
    "\u00d4": "\u0aa4\u0acd\u0ab0\u0acd",  # tr+virama (charitrya)
    "\u00c0": "\u0a96\u0acd\u0ab0",       # khra (Christi)
    "\u00b3": "\u0acd\u0ab0\u0ac1",       # virama+ru (instrument)
    "P": "\u0a97\u0acd",                    # g+virama (digmudh)
    "\u0152": "\u0ab9\u0acd\u0aa8",       # hna (chihno)
    "\u00f6": "\u0ab8\u0acd\u0aa4\u0acd\u0ab0",  # stra (striyadik)
    "\u00b5": "\u0ac5",                     # candra-e (operation)
    "\u00ae": REPHA,      # repha (marg, sarva)

    "p": "ા",        # aa-matra
    "¡": "ે",   # e-matra
    "“": "ન",   # na
    "A": "અ",        # a
    "u": "ી",        # ii-matra
    "h": "વ",        # va
    "d": "મ",        # ma
    "f": "ર",        # ra
    "L": "ક",        # ka
    "s": "ત",        # ta
    "‘": "પ",   # pa
    "k": "સ",        # sa
    "e": "ય",        # ya
    "l": "હ",        # ha
    "S": "જ",        # ja
    "Z": "ણ",        # nna
    "R": "છ",        # chha
    "b": "બ",        # ba
    "V": "ટ",        # tta
    "M": "ખ",        # kha
    "|": "ૂ",        # uu-matra
    "C": "ઈ",        # ii
    "’": "થ",   # tha
}

VOWEL = [("અા", "આ"), ("અે", "એ"), ("અો", "ઓ"), ("અૈ", "ઐ"),
         ("અુ", "ઉ"), ("અૂ", "ઊ"), ("અી", "ઈ"), ("અૌ", "ઔ")]
COMPOSE = [("ાે", "ો"), ("ાૈ", "ૌ"), ("ેા", "ો"), ("ૈા", "ૌ"), ("ાો", "ો")]

CONS = set(chr(c) for c in range(0x0A95, 0x0AB4)) | set("વશષસહળ")
VIRAMA = "્"
IMATRA = "િ"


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
            while j < len(s) and s[j] == VIRAMA and j + 1 < len(s) and s[j + 1] in CONS:
                seq += [s[j], s[j + 1]]; j += 2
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
    s = re.sub(r"((?:[ક-હ]્)*[ક-હ][ા-ૌઁ-ઃ]*)" + REPHA, "ર્\\1", s)
    return s.replace(REPHA, "")


DIGRAPH = [("\u2013$", "\u0aa2\u0acd\u0aa2")]


# glyphs whose value is purely combining marks - they may sit between a
# consonant and its completer
MARKS = {k for k, v in CHAR.items()
         if v and all("\u0a81" <= c <= "\u0a83" or "\u0abe" <= c <= "\u0acd" for c in v)}

# consonants drawn as a half-form; the completer stroke makes them full letters
HALF_UNLESS_COMPLETED = set("\u00eaRSYWXLV\u00f4v{")


def convert(text):
    for a, b in DIGRAPH:
        text = text.replace(a, b)
    out = []
    i = 0
    n = len(text)
    while i < n:
        ch = text[i]
        if ch in COMPLETER:
            i += 1
            continue
        val = CHAR.get(ch, ch)
        if ch in HALF_UNLESS_COMPLETED:
            nxt = text[i + 1] if i + 1 < n else ""
            # a half-form cannot carry a vowel sign, so a following matra
            # means the letter is full even without the completer stroke
            if nxt not in COMPLETER and nxt not in MARKS:
                val = val + VIRAMA
        out.append(val)
        i += 1
    s = "".join(out)
    for a, b in COMPOSE:
        s = s.replace(a, b)
    s = reorder(s)
    s = re.sub("(?<=[\u0A80-\u0AFF])[ \t]+(?=[\u0A81-\u0A83\u0ABE-\u0ACD])", "", s)
    for a, b in VOWEL:
        s = s.replace(a, b)
    s = re.sub("\u0a82([\u0abe-\u0acc])", lambda m: m.group(1) + "\u0a82", s)  # anusvara after matra
    s = s.replace("\u0acd\u0ac7", "\u0ac7")   # stray virama before e
    s = s.replace("\u0acd\u0abe", "")          # stray virama+kano
    s = re.sub(r"(?<=[\u0A80-\u0AFF]):(?=[\u0A80-\u0AFF])", "\u0A83", s)
    return s
