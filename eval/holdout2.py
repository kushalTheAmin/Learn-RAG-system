# -*- coding: utf-8 -*-
"""Second holdout — 36 questions written in one pass, never used for tuning.

The first holdout was 18 questions, small enough that a single flipped answer
moved the score by 6 points; that is noise, not signal. This set exists to give
a number worth quoting.
"""
QUESTIONS = [
    # ---- English ----
    dict(q="What is the importance of guru bhakti?", lang="en", expect_any=["ગુરુ", "ભક્તિ", "guru"]),
    dict(q="How should a devotee behave with other devotees?", lang="en", expect_any=["ભક્ત", "devotee", "હેત"]),
    dict(q="What did Gunatitanand Swami teach about maya?", lang="en", expect_any=["માયા", "maya"]),
    dict(q="the nature of the aksharbrahman guru", lang="en", expect_any=["અક્ષરબ્રહ્મ", "Aksharbrahman"]),
    dict(q="Why is human birth considered rare?", lang="en", expect_any=["મનુષ્ય", "દેહ", "human"]),
    dict(q="What is true renunciation?", lang="en", expect_any=["ત્યાગ", "વૈરાગ્ય", "renunciation"]),
    dict(q="teachings on controlling the mind", lang="en", expect_any=["મન", "mind"]),
    dict(q="What is the role of scriptures in satsang?", lang="en", expect_any=["શાસ્ત્ર", "scripture"]),
    dict(q="stories of Shastriji Maharaj", lang="en", expect_any=["શાસ્ત્રીજી", "Shastriji"]),
    dict(q="What is nishtha or firm faith?", lang="en", expect_any=["નિષ્ઠા", "નિશ્ચય", "faith"]),
    dict(q="How to overcome ego and pride?", lang="en", expect_any=["અહંકાર", "માન", "ego"]),
    dict(q="the importance of obeying the guru's wishes", lang="en", expect_any=["આજ્ઞા", "રાજીપો", "guru"]),

    # ---- Gujarati ----
    dict(q="માયા શું છે?", lang="gu", expect_any=["માયા"]),
    dict(q="સંતના સમાગમથી શું થાય?", lang="gu", expect_any=["સમાગમ", "સંત"]),
    dict(q="ભગવાનનું સ્વરૂપ કેવું છે?", lang="gu", expect_any=["સ્વરૂપ"]),
    dict(q="વૈરાગ્ય કેમ કેળવવો?", lang="gu", expect_any=["વૈરાગ્ય"]),
    dict(q="નિષ્ઠા દૃઢ કરવી", lang="gu", expect_any=["નિષ્ઠા", "નિશ્ચય"]),
    dict(q="સ્વામીની વાતોમાં જ્ઞાન વિશે", lang="gu", expect_any=["જ્ઞાન"]),
    dict(q="દેહાભિમાન ટાળવું", lang="gu", expect_any=["દેહ", "અભિમાન"]),
    dict(q="હરિભક્તનાં લક્ષણ", lang="gu", expect_any=["હરિભક્ત", "ભક્ત", "લક્ષણ"]),
    dict(q="મોટાપુરુષનો રાજીપો", lang="gu", expect_any=["રાજીપો", "મોટા"]),
    dict(q="ધર્મ અર્થ કામ મોક્ષ", lang="gu", expect_any=["ધર્મ", "મોક્ષ"]),
    dict(q="શ્રદ્ધા અને વિશ્વાસ", lang="gu", expect_any=["શ્રદ્ધા", "વિશ્વાસ"]),
    dict(q="કીર્તન ભક્તિ", lang="gu", expect_any=["કીર્તન", "ભક્તિ"]),

    # ---- romanized ----
    dict(q="maya na swarup", lang="rom", expect_any=["માયા"]),
    dict(q="sant samagam", lang="rom", expect_any=["સમાગમ", "સંત"]),
    dict(q="guru ni agna palvi", lang="rom", expect_any=["આજ્ઞા", "ગુરુ"]),
    dict(q="vairagya kem kelavvo", lang="rom", expect_any=["વૈરાગ્ય"]),
    dict(q="nishtha drudh karvi", lang="rom", expect_any=["નિષ્ઠા", "નિશ્ચય"]),
    dict(q="bhagwan nu swarup", lang="rom", expect_any=["સ્વરૂપ", "ભગવાન"]),
    dict(q="motapurush no rajipo", lang="rom", expect_any=["રાજીપો", "મોટા"]),
    dict(q="dehabhiman talvu", lang="rom", expect_any=["અભિમાન", "દેહ"]),
    dict(q="haribhakta na lakshan", lang="rom", expect_any=["હરિભક્ત", "લક્ષણ", "ભક્ત"]),
    dict(q="shastriji maharaj na prasango", lang="rom", expect_any=["શાસ્ત્રીજી"]),
    dict(q="kirtan bhakti", lang="rom", expect_any=["કીર્તન", "ભક્તિ"]),
    dict(q="manushya deh durlabh", lang="rom", expect_any=["મનુષ્ય", "દેહ", "દુર્લભ"]),
]
