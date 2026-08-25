# -*- coding: utf-8 -*-
"""Whole-book verification, including UNCONVERTED legacy text.

The word-level metric only inspects words that contain Gujarati characters, so a
span left completely unconverted is invisible to it. This adds the missing check:
in a Gujarati book, a run of Latin letters that is not real English is untranslated
legacy text.
"""
import sys, re, fitz
sys.path.insert(0,"/private/tmp/claude-501/-Users-kushal-Desktop-Personal-New-Model-Project/9c53779b-900b-4423-9784-6ac980db1285/scratchpad")
import extract
from qual import bad, GUJR
BASE="/Users/kushal/Desktop/Satsang/"
GU_BOOKS=["Books/Swamini_Vato_36.pdf","Books/Aksharbrahman_Gunatitanand_Swami_Part_1.pdf",
 "Books/Brahmswarup_Yogiji_Maharaj_Sanxispt_Jivancharitra_Sampurn.pdf","Books/SAHRADAYI.pdf",
 "Books/4.MANAN CHINTAN.pdf","Books/Bhede Sakshi Anant na 2.pdf","Books/Bhede Sakshi Anant na 3.pdf",
 "Books/10-10-1993-Swamiji-Gosti.pdf","Books/ચિનમય ધોધ...pdf"]
EN_BOOKS=["SahajanandCharitra-eng.pdf","Books/GhanshyamCharitra-eng.pdf","Books/KishoreSatsangPravesh-eng.pdf"]
WORD=re.compile(r"[A-Za-z]{2,}")
print(f"{'book':<44}{'guj words':>10}{'werr':>7}{'unconv latin':>14}")
print("-"*80)
tw=tb=0
for rel in GU_BOOKS:
    d=fitz.open(BASE+rel); t=extract.doc_text(d)
    ws=[w for w in t.split() if GUJR.search(w)]
    nb=sum(1 for w in ws if bad(w))
    # latin runs sitting inside a Gujarati book, minus real English lines
    unconv=0
    for line in t.split("\n"):
        if GUJR.search(line) or not WORD.search(line): 
            unconv += 0 if extract.looks_english(line) else len(WORD.findall(line))
        elif not extract.looks_english(line):
            unconv += len(WORD.findall(line))
    tw+=len(ws); tb+=nb
    print(f"{rel.split('/')[-1][:42]:<44}{len(ws):>10,}{nb*100.0/max(len(ws),1):>6.2f}%{unconv:>14,}")
print("-"*80)
print(f"{'GUJARATI TOTAL':<44}{tw:>10,}{tb*100.0/max(tw,1):>6.3f}%")
for rel in EN_BOOKS:
    d=fitz.open(BASE+rel); t=extract.doc_text(d)
    print(f"{rel.split('/')[-1][:42]:<44}{len(WORD.findall(t)):>10,} english words")
