# -*- coding: utf-8 -*-
"""Batch-transcribe the satsang audio/video with MLX Whisper on Apple Silicon.

Decoding is via macOS's built-in afconvert (no ffmpeg needed).  Each file is
converted to 16 kHz mono WAV, transcribed, written out as JSON + plain text,
and the temporary WAV is deleted immediately so disk use stays flat.

Resumable: a file whose .json already exists is skipped.
"""
import json, os, subprocess, sys, time, wave

import numpy as np

SRC_DIRS = ["/Users/kushal/Desktop/Satsang/Gosthi",
            "/Users/kushal/Desktop/Satsang",
            "/Users/kushal/Desktop/Smruti-Prabodh-Swamiji-Videos"]
OUT = "/Users/kushal/Desktop/Satsang/_transcripts"
TMP = "/private/tmp/claude-501/-Users-kushal-Desktop-Personal-New-Model-Project/9c53779b-900b-4423-9784-6ac980db1285/scratchpad/wav"
EXTS = (".mp3", ".m4a", ".wav", ".aac", ".mov", ".mp4")
MODEL = "mlx-community/whisper-large-v3-mlx"

PROMPT = ("સત્સંગ, સ્વામીશ્રી, પ્રબોધસ્વામી, ગુણાતીતાનંદ સ્વામી, અક્ષરબ્રહ્મ, પુરુષોત્તમ, "
          "ભગવાન સ્વામિનારાયણ, મહારાજ, વચનામૃત, સ્વામીની વાતો, હરિભક્ત, સેવા, ભક્તિ, "
          "નિષ્કપટભાવ, દિવ્યભાવ, ઘરસભા, પ્રાર્થના, મહિમા, સંત, સાધુ, અક્ષરધામ, "
          "શાસ્ત્રીજી મહારાજ, યોગીજી મહારાજ, પ્રમુખસ્વામી મહારાજ.")

OPTS = dict(language="gu", verbose=False, condition_on_previous_text=False,
            temperature=(0.0, 0.2, 0.4, 0.6, 0.8, 1.0),
            compression_ratio_threshold=2.2, no_speech_threshold=0.6)


def find_files():
    seen, out = set(), []
    for d in SRC_DIRS:
        if not os.path.isdir(d):
            continue
        for root, _dirs, files in os.walk(d):
            if "_transcripts" in root or "_converted" in root:
                continue
            for f in sorted(files):
                if f.lower().endswith(EXTS) and not f.startswith("."):
                    p = os.path.join(root, f)
                    if p not in seen:
                        seen.add(p); out.append(p)
    return out


def to_wav(src, dst):
    subprocess.run(["afconvert", "-f", "WAVE", "-d", "LEI16@16000", "-c", "1", src, dst],
                   check=True, capture_output=True)


def read_wav(path):
    w = wave.open(path)
    a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16)
    return a.astype(np.float32) / 32768.0, w.getnframes() / w.getframerate()


def main():
    os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True)
    import mlx_whisper
    files = find_files()
    print(f"[{time.strftime('%H:%M:%S')}] {len(files)} media files found", flush=True)
    done = 0
    for i, src in enumerate(files, 1):
        stem = os.path.splitext(os.path.basename(src))[0]
        jf = os.path.join(OUT, stem + ".json")
        if os.path.exists(jf):
            print(f"[{i}/{len(files)}] skip (done): {stem[:60]}", flush=True)
            done += 1
            continue
        wav = os.path.join(TMP, "cur.wav")
        try:
            t0 = time.time()
            to_wav(src, wav)
            audio, dur = read_wav(wav)
            if dur < 3:
                print(f"[{i}/{len(files)}] too short, skip: {stem[:60]}", flush=True)
                os.remove(wav); continue
            r = mlx_whisper.transcribe(audio, path_or_hf_repo=MODEL,
                                       initial_prompt=PROMPT, **OPTS)
            segs = [{"start": round(s["start"], 2), "end": round(s["end"], 2),
                     "text": s["text"].strip()} for s in r["segments"] if s["text"].strip()]
            json.dump({"source": src, "duration_sec": round(dur, 1),
                       "model": MODEL, "language": "gu", "segments": segs},
                      open(jf, "w"), ensure_ascii=False, indent=1)
            with open(os.path.join(OUT, stem + ".txt"), "w") as fh:
                for s in segs:
                    m, sec = divmod(int(s["start"]), 60)
                    fh.write(f"[{m:02d}:{sec:02d}] {s['text']}\n")
            el = time.time() - t0
            done += 1
            print(f"[{i}/{len(files)}] OK {dur/60:5.1f}min in {el/60:4.1f}min "
                  f"({dur/el:.1f}x) {len(segs):4d} segs  {stem[:48]}", flush=True)
        except Exception as e:
            print(f"[{i}/{len(files)}] FAIL {stem[:48]}: {type(e).__name__}: {e}", flush=True)
        finally:
            if os.path.exists(wav):
                os.remove(wav)
    print(f"[{time.strftime('%H:%M:%S')}] finished: {done}/{len(files)}", flush=True)


if __name__ == "__main__":
    main()
