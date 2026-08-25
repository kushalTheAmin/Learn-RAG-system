# -*- coding: utf-8 -*-
"""Romanized-Gujarati matching.

The naive approach — transliterate the *query* into Gujarati — is unreliable,
because casual romanization is ambiguous ("nishkapat", "nishkpat", "niskapat"
are all the same word).  Gujarati -> Latin, by contrast, is deterministic.

So we transliterate the *corpus* instead, then reduce both sides to a lossy
"fuzzy key" that collapses the distinctions people spell inconsistently:
long/short vowels, sh/s, v/w, doubled consonants, dropped inherent 'a'.
A romanized query and the Gujarati passage then meet in the middle.
"""
import re

CONS = {
    "ક": "k", "ખ": "kh", "ગ": "g", "ઘ": "gh", "ઙ": "n",
    "ચ": "ch", "છ": "chh", "જ": "j", "ઝ": "jh", "ઞ": "n",
    "ટ": "t", "ઠ": "th", "ડ": "d", "ઢ": "dh", "ણ": "n",
    "ત": "t", "થ": "th", "દ": "d", "ધ": "dh", "ન": "n",
    "પ": "p", "ફ": "ph", "બ": "b", "ભ": "bh", "મ": "m",
    "ય": "y", "ર": "r", "લ": "l", "ળ": "l", "વ": "v",
    "શ": "sh", "ષ": "sh", "સ": "s", "હ": "h",
}
VOWEL = {
    "અ": "a", "આ": "aa", "ઇ": "i", "ઈ": "ee", "ઉ": "u", "ઊ": "oo",
    "ઋ": "ru", "એ": "e", "ઐ": "ai", "ઓ": "o", "ઔ": "au",
}
MATRA = {
    "ા": "aa", "િ": "i", "ી": "ee", "ુ": "u", "ૂ": "oo", "ૃ": "ru",
    "ે": "e", "ૈ": "ai", "ો": "o", "ૌ": "au", "ૅ": "e", "ૉ": "o",
}
SIGN = {"ં": "n", "ઃ": "h", "ઁ": "n"}
VIRAMA = "્"
DIGIT = {chr(0x0AE6 + i): str(i) for i in range(10)}


def to_latin(s):
    """Deterministic Gujarati -> Latin with the implicit 'a' restored."""
    out = []
    i, n = 0, len(s)
    while i < n:
        c = s[i]
        if c in CONS:
            out.append(CONS[c])
            # inherent 'a' unless a matra, virama or sign follows
            nxt = s[i + 1] if i + 1 < n else ""
            if nxt in MATRA:
                out.append(MATRA[nxt]); i += 2; continue
            if nxt == VIRAMA:
                i += 2; continue
            if nxt in SIGN:
                out.append("a" + SIGN[nxt]); i += 2; continue
            out.append("a"); i += 1; continue
        if c in VOWEL:
            out.append(VOWEL[c])
            nxt = s[i + 1] if i + 1 < n else ""
            if nxt in SIGN:
                out.append(SIGN[nxt]); i += 2; continue
            i += 1; continue
        if c in MATRA:
            out.append(MATRA[c]); i += 1; continue
        if c in SIGN:
            out.append(SIGN[c]); i += 1; continue
        if c in DIGIT:
            out.append(DIGIT[c]); i += 1; continue
        if c == VIRAMA:
            i += 1; continue
        out.append(c); i += 1
    return "".join(out)


_FUZZ = [
    (r"chh", "c"), (r"ch", "c"), (r"sh", "s"), (r"kh", "k"), (r"gh", "g"),
    (r"jh", "j"), (r"th", "t"), (r"dh", "d"), (r"ph", "f"), (r"bh", "b"),
    (r"aa", "a"), (r"ee", "i"), (r"oo", "u"), (r"ai", "e"), (r"au", "o"),
    (r"w", "v"), (r"z", "j"), (r"q", "k"), (r"x", "ks"),
]


def fuzzy(s):
    """Collapse the spellings people vary on, so both sides can meet."""
    s = s.lower()
    s = re.sub(r"[^a-z઀-૿0-9\s]", " ", s)
    for a, b in _FUZZ:
        s = re.sub(a, b, s)
    s = re.sub(r"(.)\1+", r"\1", s)      # doubled letters
    s = re.sub(r"[aeiou]+", "a", s)      # every vowel to one class
    # Gujarati carries an inherent final 'a' that romanizers drop
    # (satsanga/satsang), so strip it from every token on both sides
    toks = [re.sub(r"a$", "", t) or t for t in s.split()]
    return " ".join(t for t in toks if t)


def skeleton(s):
    """Consonant skeleton: drops every vowel, so an internal inherent 'a'
    that a romanizer omitted (aksardam vs aksaradam) stops mattering."""
    return re.sub("[aeiou]", "", fuzzy(s))


def skel_tokens_gujarati(text):
    return [t for t in skeleton(to_latin(text)).split() if len(t) >= 2]


# Ordinary English words must not become skeleton tokens - "What" would reduce
# to "vht" and pollute the match.  Anything left after this filter is either a
# transliterated Indic term or a proper noun, which is exactly what we want.
ENGLISH_COMMON = set("""
a about all also am an and any are as at be because been before being between
both but by can could did do does doing done down during each few for from
further had has have having he her here hers him his how i if in into is it
its just me more most my no nor not now of off on once only or other our out
over own said same say says she should so some such than that the their them
then there these they this those through to too under until up very was way
we were what when where which while who whom why will with would you your
tell explain story stories mean means give list show find about life
""".split())


def is_foreign(tok):
    t = tok.lower()
    return t not in ENGLISH_COMMON and len(t) >= 4


def skel_tokens_query(q, foreign_only=False):
    toks = re.findall("[઀-૿]+|[A-Za-z0-9]+", q)
    if foreign_only:
        toks = [t for t in toks if re.match("[઀-૿]", t) or is_foreign(t)]
    if not toks:
        return []
    lat = " ".join(to_latin(t) if re.match("[઀-૿]", t) else t for t in toks)
    return [t for t in skeleton(fuzzy(lat)).split() if len(t) >= 2]


def key_for_gujarati(text):
    return fuzzy(to_latin(text))


def key_for_query(q):
    """Query may be romanized, Gujarati, or mixed - handle all three."""
    parts = []
    for tok in re.findall("[઀-૿]+|[A-Za-z0-9]+", q):
        parts.append(to_latin(tok) if re.match("[઀-૿]", tok) else tok)
    return fuzzy(" ".join(parts))


if __name__ == "__main__":
    tests = [("નિષ્કપટભાવ", "nishkapat bhav"), ("મહિમા", "mahima"),
             ("સત્સંગ", "satsang"), ("ગુણાતીતાનંદ", "gunatitanand"),
             ("અક્ષરધામ", "akshardham"), ("બ્રહ્મરૂપ", "brahmarup"),
             ("સ્વામીની વાતો", "swamini vato")]
    print(f"{'gujarati':<22}{'to_latin':<22}{'fuzzy(guj)':<18}{'fuzzy(roman)':<18} match")
    for g, r in tests:
        a, b = key_for_gujarati(g), key_for_query(r)
        print(f"{g:<22}{to_latin(g):<22}{a:<18}{b:<18} {'YES' if a == b else 'no'}")
