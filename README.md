# સત્સંગ શોધ · Satsang Search

Multilingual search and question-answering over Swaminarayan satsang literature.
Ask in **Gujarati, English, or romanized Gujarati** — every answer shows the
passages it came from, with book and page.

If the sources don't contain an answer, the system says so rather than guessing.
A fluent wrong answer attributed to a sadhu is worse than no answer.

---

## Why this exists

Most of this literature is only available as PDFs that predate Unicode. The text
is stored as **Latin bytes mapped to Gujarati glyphs by the font**, so ordinary
extraction produces garbage:

```
±ZÎﬂ⁄˛õ lÌ √HÎÎ÷Ì÷Îﬁ_ÿ V‰Î‹Ì±ı ‰Î÷ ¿ﬂÌ …ı        <- what extraction gives you
અક્ષરબ્રહ્મ શ્રી ગુણાતીતાનંદ સ્વામીએ વાત કરી જે      <- what the page actually says
```

This repo contains converters for those legacy font families, plus the retrieval
system built on top of the recovered text.

## Results

**Text conversion** — 653,500 Gujarati words across 9 books, **0.011% word error**,
verified page-by-page against rendered PDF images.

**Retrieval** — 54 held-out questions never used for tuning:

| Query language | Accuracy |
|---|---|
| Gujarati script | 18/18 (100%) |
| Romanized "Gujlish" | 19/19 (100%) |
| English | 15/17 (88%) |
| **Total** | **52/54 (96%)** |

English is the weakest axis: an English question about a Gujarati concept has to
cross scripts. Query translation and a bilingual glossary help; it hasn't closed.

## How it works

**Conversion** (`satsang/`)

Three structural facts about these fonts drive everything:

1. **Extraction must be font-aware.** One page mixes Gujarati, Devanagari,
   English and ornament fonts, each needing a *different* byte table. Routing
   everything through one table is where most garbage comes from.
2. **A bare consonant glyph is the half-form**; a completer stroke (`$`/`>` in
   Shree Lipi, the kano stem in Krishna) makes it a full letter. Getting this
   backwards silently drops viramas — `કયારેય` instead of `ક્યારેય`.
3. **Legacy fonts store visual order**: the i-matra precedes its consonant, repha
   follows the cluster, anusvara precedes the vowel sign, and `ો` is composed as
   `ા` + `ે`. All of it needs reordering into Unicode's logical order.

**Retrieval** (`satsang/search.py`) fuses five channels by reciprocal rank:
dense (BGE-M3), BM25, a transliteration skeleton, and — for English questions —
a translated-query dense/lexical pass. Weights vary by detected query language,
because for romanized input dense and BM25 both mislead.

The romanized channel transliterates the **corpus**, not the query: romanization
is ambiguous going in (`nishkapat`/`niskapat`/`nishkpat`) but deterministic
coming out. Both sides reduce to a consonant skeleton — `નિષ્કપટભાવ` → `nskptbv`,
`nishkapat bhav` → `nskpt bv` — matched by containment.

## Setup

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env      # add your key, or leave blank for search-only mode
```

The corpus is **not** in this repo — the books are copyrighted. Point
`SATSANG_DATA` at your own directory of PDFs, then:

```bash
python scripts/export_books.py     # legacy PDFs -> Unicode text
python scripts/verify_all.py       # word-error + unconverted-text report
python scripts/build_chunks.py     # passages with citations
python scripts/embed.py            # BGE-M3 index (~15 min on an M1 Pro)
python scripts/transcribe.py       # optional: audio -> timestamped transcripts
python app.py                      # http://127.0.0.1:7860
```

## The free tier, honestly

`gemini-3.5-flash-lite` is free and uses no thinking tokens. But the free quota
is **per model and small** — roughly 20 requests before a 429. The system handles
this by degrading to search-only (cited passages, no written answer) rather than
erroring, and caches every answer permanently so repeats are free.

For a public deployment that quota, not cost, is the binding constraint.

## Known limits

- **Audio transcripts are unreliable.** Gujarati speech recognition runs about
  60–75% word accuracy. Transcripts are marked `unverified`, shown with a
  warning, and the model is instructed never to quote them as exact words. Use
  them to *find* a discourse, not to cite it.
- **English retrieval sits at 88%** and resists tuning.
- **Sanskrit verses in two ornamental fonts are dropped**, not converted — no
  tables for them. Missing beats garbled for scripture.
- ~1,800 scanned pages still need OCR and are not yet in the index.

## Layout

```
satsang/     conversion + retrieval library
scripts/     pipeline stages (export, verify, chunk, embed, transcribe)
eval/        question sets — evalset is tuned against; holdout* are not
app.py       chat UI
```
