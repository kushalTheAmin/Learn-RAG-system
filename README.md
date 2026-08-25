# Learn RAG System

Building a RAG (retrieval-augmented generation) search system from scratch,
using my own Swaminarayan satsang books as the corpus. Notes on what I learned
are further down.

A search tool for Swaminarayan satsang books. You can ask a question in Gujarati,
in English, or in Gujarati typed with English letters ("nishkapat bhav shu chhe"),
and it finds the passage and tells you which book and page it came from.

If the books don't answer your question, it says so instead of making something up.
That mattered to me more than anything else here. A wrong answer that sounds
confident, sitting next to a saint's name, is worse than no answer.

---

## Why I started this

I have a folder of satsang PDFs and about 20 hours of recorded gosthis. Finding
anything in it meant remembering which book something was in and then flipping
through pages. I wanted to just ask.

I thought this would be a weekend thing. It was not.

---

## What I learned about RAG

I did not know much about this when I started, so here is the short version of
what I picked up, in plain words.

**RAG just means: search first, then answer.** You don't teach the model your
books. You keep the books in a searchable index, pull out the few paragraphs that
look relevant to the question, and hand only those to the model with an
instruction like "answer using only this". The model is doing reading
comprehension, not remembering.

**Fine-tuning would have been the wrong tool.** My first instinct was to train a
model on my books. But training changes *how a model writes*, not *what it knows*.
If I had fine-tuned on these books I would have got a model that sounds like
satsang literature while inventing verses. Retrieval is the right answer when you
need the actual text.

**The quality of the whole thing is decided before the model ever runs.** I spent
maybe 80% of my time on getting clean text out of PDFs and 20% on the actual
search. That ratio surprised me but it is correct. If the search hands the model
the wrong paragraph, no amount of clever prompting saves you.

**How the text is cut up matters a lot.** Too big and the search gets vague. Too
small and you lose the context that makes a passage make sense. I ended up around
700 characters with a little overlap, and every chunk carries its book and page so
it can be cited.

**One search method is never enough.** I use four and combine them:

- **Embeddings** are good at meaning. "What is true renunciation?" finds passages
  about ત્યાગ even though the words don't match.
- **Keyword search** is good at names. Embeddings blur ગુણાતીતાનંદ into general
  saint-ness; keyword search finds it exactly.
- **A transliteration match** for people typing Gujarati in English letters.
- **Substring match**, because Gujarati glues words together — પૂજા lives inside
  નિત્યપૂજાનો and normal word matching never sees it.

Each one alone was mediocre. Together they work.

**You have to test it, and you have to test it honestly.** I wrote a set of
questions, tuned the system until it scored 100%, and then realised that meant
nothing because I had tuned *to that test*. So I wrote 54 new questions afterwards,
ran them once, and used that number instead. It was lower. It was also real.

---

## What actually went wrong

**The PDFs were not really text.** This was the big one. Most of these books were
typeset before Unicode existed. The Gujarati you see on screen is drawn by the
font — the file underneath stores Latin letters. Copy a paragraph out and you get:

```
±ZÎﬂ⁄˛õ lÌ √HÎÎ÷Ì÷Îﬁ_ÿ V‰Î‹Ì±ı ‰Î÷ ¿ﬂÌ …ı
```

which is actually:

```
અક્ષરબ્રહ્મ શ્રી ગુણાતીતાનંદ સ્વામીએ વાત કરી જે
```

There was no tool for this. I had to work out the letter-by-letter mapping for
each font family by hand, using the fact that common words like છે and અને and
ભગવાન show up constantly. Two families, about 200 characters each.

**Three things about these fonts kept biting me:**

1. A bare consonant is the *half* form. A little stroke after it makes it a full
   letter. I had this backwards for hours and it was quietly deleting viramas —
   કયારેય instead of ક્યારેય. You cannot see this in a spot check.
2. The fonts store letters in the order they are *drawn*, not the order they are
   *spelled*. The િ vowel sign is written before its consonant. So is repha. All
   of it has to be shuffled.
3. One page uses four or five different fonts, and each needs a different table.
   Running everything through one table was where most of my garbage came from.

**My own test was blind to my worst bug.** I had a script measuring word errors,
and it said 0.01%. Then a search result came back as garbage. It turned out my
"is this English?" check was treating legacy Gujarati as English (it *is* mostly
ASCII, that's the whole trick) and leaving it unconverted. My error check only
looked at words containing Gujarati letters, so text left completely unconverted
was invisible to it. One book was missing 12,000 words and scoring perfectly.

Lesson: measure the thing you are afraid of, not the thing that is easy to count.

**Gujarati speech recognition is not good enough to quote.** Whisper gets maybe
60-75% of the words. You can tell what a discourse is about, but "પ્રબોધ સ્વામી"
comes out as "પ્રભો સાઈ". So transcripts are searchable, but they are flagged in
the interface and the model is told never to quote them as exact words.

**The free API quota is smaller than I expected.** Around 20 requests before it
cuts you off. So the app caches every answer forever, and when the quota runs out
it falls back to just showing the passages instead of showing an error.

---

## Where it got to

Text conversion, checked page by page against the actual PDF images:

| | |
|---|---|
| Gujarati words converted | 653,500 |
| Word error rate | 0.011% |
| Books | 9 Gujarati + 3 English |

Search, on 54 questions written *after* the tuning was finished:

| Question typed in | Correct |
|---|---|
| Gujarati | 18/18 |
| English letters | 19/19 |
| English | 15/17 |
| **Total** | **52/54 (96%)** |

English is the weak one. An English question about a Gujarati idea has to cross
scripts, and it doesn't always make it. Translating the question first helped.
It hasn't fixed it.

---

## Running it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env          # add a Google AI Studio key, or leave it empty
```

Without a key it still works, it just shows you the passages without writing an
answer on top. Honestly that mode is fine for most lookups.

The books are not in this repo — they're copyrighted, and the index is big and
can be rebuilt. Point `SATSANG_DATA` at your own folder, then:

```bash
python scripts/export_books.py     # PDFs -> clean Unicode text
python scripts/verify_all.py       # error report, including unconverted text
python scripts/build_chunks.py     # cut into passages with citations
python scripts/embed.py            # build the index, ~15 min on an M1 Pro
python scripts/transcribe.py       # optional, audio -> transcripts
python app.py                      # http://127.0.0.1:7860
```

---

## Still to do

- About 1,800 scanned pages that need OCR. Not in the index yet.
- English questions stuck at 88%.
- Sanskrit verses in two decorative fonts get dropped rather than converted. I
  don't have tables for those, and for scripture I'd rather have a gap than
  garbage.
- Audio transcripts need a better model for Gujarati.

---

## Layout

```
satsang/     the font converters and the search code
scripts/     pipeline steps, run in the order above
eval/        test questions. evalset was tuned against, holdout* were not
app.py       the chat interface
```
