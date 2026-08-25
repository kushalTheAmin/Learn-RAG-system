# -*- coding: utf-8 -*-
"""Shree Lipi Devanagari (SHREE-DEV*) legacy font -> Unicode Devanagari.

Derived from the Sanskrit shlokas quoted in these books, e.g.
    JwUmVrVmo@ja§ ~«÷ ^JdmZ² nwéfmoÎm‘:&
      -> गुणातीतोऽक्षरं ब्रह्म भगवान् पुरुषोत्तमः।
Same structural rules as the Gujarati tables: completer glyphs, kano+e
composition for the o-matra, visual-order i-matra, and trailing repha.
"""
import re

REPHA = ""
COMPLETER = set("$>")

CHAR = {
    "J": "ग", "w": "ु", "U": "ण", "m": "ा", "V": "त", "r": "ी", "o": "े",
    "@": "ऽ", "j": "क्ष", "a": "र", "§": "ं", "~": "ब", "«": "्र",
    "÷": "ह्म", "^": "भ", "d": "व", "Z": "न", "²": "्", "n": "प",
    "é": "रु", "f": "ष", "Î": "त्त", "‘": "म", ":": "ः", "&": "।",
    "O": "ज", "{": "ि", "Ë": "त्", "Ý": "न्", "X": "द", "g": "स",
    "¶": "य", "À": "च्", "Y": "ध", "ê": "रू", "h": "ह", "Ì": "त्र",
    "b": "ल", "ì": "व्", "H": "क", "©": REPHA, "º": "क्त", "¥": "ृ",
    "î": "ष्", "ñ": "स्", "³": "क्", "¡": "ै", "W": "थ", "E": "ए",
    "C": "उ", "Ú": "द्य", "Ð": "द्र", "ö": "हृ", "ë": "ल्", "ð": "ष्ठ",
    "S": "ड", "à": "प्र", "ä": "भ्", "I": "ख", "¿": "घ्", "M": "च",
    "Ü": "ध्", "p": "ि", "ã": "ब्", "[": "ि", "ï": "ष्ट", "½": "ग्",
    "B": "इ", "e": "श", "ß": "प्", "A": "अ", "å": "म्", "T": "ठ",
    "R": "ठ", "Q": "छ", "K": "ख", "N": "ग", "G": "घ", "P": "फ",
    "L": "ळ", "y": "ु", "u": "ी", "s": "स", "k": "क",
}

COMPOSE = [("ाे", "ो"), ("ाै", "ौ")]
VOWEL = [("अा", "आ"), ("अे", "ए"), ("अै", "ऐ"), ("अाे", "ओ"), ("अु", "उ"), ("अू", "ऊ")]

CONS = set(chr(c) for c in range(0x0915, 0x093A))
VIRAMA = "्"
IMATRA = "ि"
SIGNS = "ँंः"


def reorder(s):
    out = []
    i = 0
    while i < len(s):
        if s[i] == IMATRA:
            j = i + 1
            tail = [IMATRA]
            while j < len(s) and s[j] in SIGNS:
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
    s = re.sub(r"((?:[क-ह]्)*[क-ह][ा-ौँ-ः]*)" + REPHA, "र्\\1", s)
    return s.replace(REPHA, "")


def convert(text):
    out = []
    for ch in text:
        if ch in COMPLETER:
            continue
        out.append(CHAR.get(ch, ch))
    s = "".join(out)
    for a, b in COMPOSE:
        s = s.replace(a, b)
    s = reorder(s)
    for a, b in VOWEL:
        s = s.replace(a, b)
    return s
