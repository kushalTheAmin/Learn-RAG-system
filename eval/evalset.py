# -*- coding: utf-8 -*-
"""Retrieval evaluation set.

Deliberately mixes the three ways a satsangi will actually type: English,
Gujarati script, and romanized "Gujlish".  The cross-lingual rows are the ones
that matter most — an English or romanized question has to reach a passage that
exists only in Gujarati script.

`expect_any` lists substrings; a hit counts if a retrieved passage contains any
of them.  These are sanity anchors, not a gold standard.
"""

QUESTIONS = [
    # --- English question, Gujarati source ---
    dict(q="What is akshar and purushottam?", lang="en",
         expect_any=["અક્ષર", "પુરુષોત્તમ", "Akshar", "Purushottam"]),
    dict(q="Who was Gunatitanand Swami?", lang="en",
         expect_any=["ગુણાતીતાનંદ", "Gunatitanand"]),
    dict(q="What does it mean to become brahmarup?", lang="en",
         expect_any=["બ્રહ્મરૂપ", "brahmarup", "brahmic"]),
    dict(q="importance of the company of a true sadhu", lang="en",
         expect_any=["સાધુ", "સત્સંગ", "સંગ", "Sadhu", "Satsang", "company"]),
    dict(q="how to remove worldly desires and vasana", lang="en",
         expect_any=["વાસના", "vasana", "desire"]),
    dict(q="What is the glory of Bhagwan Swaminarayan?", lang="en",
         expect_any=["મહિમા", "ભગવાન", "glory", "Swaminarayan"]),

    # --- Gujarati script ---
    dict(q="અક્ષરબ્રહ્મ એટલે શું?", lang="gu", expect_any=["અક્ષરબ્રહ્મ"]),
    dict(q="ભક્તિ કેવી રીતે કરવી?", lang="gu", expect_any=["ભક્તિ"]),
    dict(q="સત્સંગનો મહિમા શું છે?", lang="gu", expect_any=["સત્સંગ", "મહિમા"]),
    dict(q="ગુરુની આજ્ઞા પાળવી", lang="gu", expect_any=["આજ્ઞા"]),
    dict(q="માન અને ઈર્ષ્યા કેમ ટાળવાં?", lang="gu", expect_any=["માન", "ઈર્ષ્યા"]),
    dict(q="દિવ્યભાવ એટલે શું?", lang="gu", expect_any=["દિવ્ય"]),
    dict(q="નિષ્કપટભાવ વિશે", lang="gu", expect_any=["નિષ્કપટ", "કપટ"]),
    dict(q="સ્વધર્મ પાલન", lang="gu", expect_any=["સ્વધર્મ", "ધર્મ"]),

    # --- romanized Gujarati / Gujlish ---
    dict(q="swamini vato mahima nu ang", lang="rom", expect_any=["મહિમા"]),
    dict(q="nishkapat bhav shu chhe", lang="rom", expect_any=["નિષ્કપટ", "કપટ"]),
    dict(q="brahmarup thaine bhakti karvi", lang="rom", expect_any=["બ્રહ્મરૂપ", "ભક્તિ"]),
    dict(q="gunatitanand swami ni vato", lang="rom", expect_any=["ગુણાતીતાનંદ"]),
    dict(q="satsang no mahima", lang="rom", expect_any=["સત્સંગ", "મહિમા"]),
    dict(q="akshardham ma javu", lang="rom", expect_any=["અક્ષરધામ"]),

    # --- specific / factual lookups ---
    dict(q="Yogiji Maharaj childhood", lang="en", expect_any=["યોગીજી", "જીવન", "Yogiji"]),
    dict(q="Ghanshyam Maharaj stories from childhood", lang="en",
         expect_any=["Ghanshyam", "childhood", "Bhagwan"]),
    dict(q="What are the five vartmans?", lang="en", expect_any=["વર્તમાન", "niyam", "vartman"]),
    dict(q="મૃગજળ અને ઝાંઝવાનાં પાણી", lang="gu", expect_any=["ઝાંઝવા", "મૃગ"]),
]
