---
name: whisper-subtitles
description: "Word-level transcription + karaoke/ASS subtitles with faster-whisper — use when words.json is needed for captions, karaoke, hooks, or punch in clips and Shorts."
version: 3.0.2
last_verified: 2026-12-04
expires: 2027-03-04
---

# Whisper Subtitles — Word-Level Transcription + Karaoke Subtitles

> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

> Transcribe speech into timestamped word-by-word output
> (`words.json`) with **faster-whisper**, then convert to ASS
> karaoke captions. Used by the `clip-production` pipeline
> (vertical clips) and `remotion-shorts` (TTS-narrated Shorts).
> No technique in this skill guarantees FYP/viral — what it can
> deliver is accurate word timing and readable subtitles.

## 1. Purpose

Produce `words.json` (words + accurate `start`/`end`) from clip
audio or TTS narration, then ASS karaoke captions that pass frame
verification. One rule runs through this whole skill:
**audio MUST be 16 kHz mono before entering Whisper** — otherwise
timing stretches ~1,378x and every later step (karaoke, hook,
punch) shifts with it.

## 2. When to use

**Use when:** word timing is needed for ASS karaoke captions,
Remotion karaoke, automatic hook detection, auto-punch, or
filler/deadair detection; transcribing real clips or TTS narration.
**Do not use when:** non-vocal content (music without speech —
Whisper only hallucinates words in silence, see §8);
finding moments in a long video without a transcript (use the
`youtube-clipping` skill — it calls Whisper itself);
translated subtitles are needed (this skill transcribes, it does not translate).

## 3. Prerequisites + installation

| Tool | Version | Notes |
|---|---|---|
| ffmpeg + ffprobe | 8.1.2 | Extract + resample audio, verify output |
| Python | 3.12.3 | System `python3` |
| faster-whisper | **1.2.1** | `device="cpu"`, `compute_type="int8"` (no GPU) |
| Free RAM | ≥1 GB | Do not run alongside a render; check `free -m` first |

Installation (if not yet installed) `[needs-verification]` — on this VM
faster-whisper 1.2.1 is already installed, so the command below has not
been re-run in this skill:

```bash
# [needs-verification] — system pip needs --break-system-packages on this VM
pip install --break-system-packages faster-whisper==1.2.1
```

**IMPORTANT quirk — PYTHONPATH** `[tested]`: the user-site package
(faster-whisper) lives outside system python3's `sys.path`, so
`import faster_whisper` fails even though the package is installed.
Run all Whisper scripts with:

```bash
# [tested] — without this: ImportError: No module named 'faster_whisper'
export PYTHONPATH=$HOME/.local/lib/python3.12/site-packages
PYTHONPATH=$HOME/.local/lib/python3.12/site-packages python3 scripts/smoke_test.py --help
```

This skill's script (`scripts/smoke_test.py`) also inserts that
user-site path into `sys.path` itself — the same pattern used by
`clipkit.py` in the repo `[from-repo]` — so it still runs even if
`PYTHONPATH` is forgotten. The `tiny`/`base`/`small` models are already
in the `$HOME/.cache/huggingface` cache (no re-download needed).

## 4. Steps

### 4.1 Golden rule: resample to 16 kHz mono FIRST

faster-whisper assumes **16 kHz** audio. Transcribing 22,05 kHz TTS
audio or 48 kHz stereo clip audio directly stretches word timing
**~1,378x** (22.050/16.000) `[from-repo]` — karaoke late, hook
missed, punch misplaced.

```bash
# [tested] — resample first, always; -ar 16000 -ac 1 is non-negotiable
ffmpeg -y -v error -i narasi.wav -ar 16000 -ac 1 narasi-16k.wav
ffmpeg -y -v error -i klip.mp4 -ac 1 -ar 16000 klip-16k.wav
```

Check the result before continuing `[tested]`:

```bash
# [tested] — must print: 16000 Hz, 1 channel
ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate,channels -of csv=p=0 narasi-16k.wav
```

### 4.2 Word-level transcription

Do NOT give faster-whisper a file path — the PyAV path is broken on
this VM (`av.open() ... metadata_errors`) `[tested]`. Decode the WAV
via Python's `wave` module → numpy array, then `transcribe()`:

```bash
# [from-repo] — clip-production pipeline script (auto-resamples if input is not WAV)
python3 transcribe_words.py --input klip-16k.wav --model small --language en --out words.json
python3 transcribe_words.py --input klip.mp4 --model small --out words.json
```

```python
# [from-repo] — the core of what the script above does (transcribe_words.py)
import wave
import numpy as np
from faster_whisper import WhisperModel

with wave.open("klip-16k.wav", "rb") as w:  # must be mono 16 kHz 16-bit
    raw = w.readframes(w.getnframes())
audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
model = WhisperModel("small", device="cpu", compute_type="int8")
segments, info = model.transcribe(audio, word_timestamps=True, language="en")
```

For TTS narration + script (Remotion), use `sync_words.py`
`[from-repo]` — it runs the same steps, then maps timing onto the
script words (see §4.4):

```bash
# [from-repo] — --resample = automatic resample to 16 kHz mono
python3 sync_words.py --audio narasi.wav --script naskah-topik.md --output words.json --model small --resample
```

### 4.3 Pick a model

| Model | Use when | Notes |
|---|---|---|
| `tiny` | Quick tests, moment hunting, smoke tests | Fast (~0,8x realtime); text often garbled on fast speech — timing only, not final text |
| `base` | Finding moments in long videos | Timing can be off by ~4,5 seconds — NEVER the subtitle reference |
| `small` | **Final subtitles + reference timing** | Slowest (~0,2x realtime, ~5x tiny) but its timing is what the pipeline uses |

Measured speed details + transcribe options: `references/models.md`.

### 4.4 words.json → karaoke (text from script, not Whisper)

Output format: `{"model", "language", "duration", "segments":
[{"start", "end", "text", "words": [{"word", "start", "end"}]}]}`
— `word` carries a leading space (`" I"`). Details + real examples:
`references/words-json.md`.

**DISPLAY text comes from the original script, not raw Whisper
output** `[from-repo]` — so spelling is correct. Whisper only gives
timing; script words are mapped via sequence matching (`difflib`),
unmatched words get interpolated timing (the `sync_words.py` way).
Evidence `[tested]`: in the B1 Speed clip, `tiny` wrote
"I'm up. I'm up. I'm up." repeatedly and `small` wrote
"I got I'm up" — timing right, text not.

Karaoke chunks: Remotion max **5 words/chunk**; clip ASS captions
max **4 words AND max 760 px rendered width** (see §4.5).

### 4.5 ASS captions (repo preset — do not invent numbers)

Full preset + verification method: `references/caption-ass.md`.
Key numbers `[from-repo]`: `PlayResX=1080`, `PlayResY=1920`
(so FontSize = real pixels); Font **Montserrat ExtraBold**;
**FontSize=88**, Outline=12, Shadow=0, MarginL/R=40, Alignment 2
(bottom-center), ALL CAPS; **MarginV=360** (Shorts-only, bottom edge
y1500–1560) / **MarginV=672** (cross-post, ≤1248); active word
yellow `&H00FFFF`.

Pipeline generator: `make_ass.py` (reads `words.json` → karaoke
ASS). **Render rule** `[from-repo]`: pre-trim the source to a clean
file first, then render **WITHOUT seeking** (`-ss` after `-i`
shifts subtitles because timestamps do not reset).

### 4.6 Verify words.json (REQUIRED before use)

Run this skill's smoke test (see §7) or check manually:
words **sorted** (`start` ascending), `start <= end`, `end` within
audio duration (+0,5 seconds tolerance). If 0 words in content that
clearly has speech: check the audio (silent? wrong language? model
too small?) — do not proceed to captions with an empty file.

## 5. Output & pass criteria

| Output | Pass criteria |
|---|---|
| `audio-16k.wav` | `ffprobe`: 16000 Hz, 1 channel |
| `words.json` | Words sorted, `start <= end`, within duration; `language` matches content; model recorded |
| ASS caption | §4.5 preset; bottom edge per preset; max 2 lines; active word yellow |
| Remotion karaoke | Display text = original script; chunk ≤5 words |

## 6. Test evidence [tested, 4 Dec 2026]

Smoke test `scripts/smoke_test.py` run 3x on this VM
(CPU-only, faster-whisper 1.2.1) — all three **passed validation**
(exit 0). Output stored in the work dir (not a deliverable):

| Test | Audio | Model | Result |
|---|---|---|---|
| B1 Speed `final.mp4` (10,4 seconds) | 10,30 seconds | tiny | **29 words**, 1 segment, `en`, 12,8 seconds transcribe; first word `" I'm"` 0,0–0,76; last `' a'` 10,2–10,28 |
| B1 Speed `final.mp4` (10,4 seconds) | 10,30 seconds | small | **30 words**, 4 segments, `en`, 63,7 seconds transcribe; first `' I'` 0,0–0,38; last `' got'` 10,04–10,14 |
| A1 podcast `window.mp4` (29,7 seconds) | 29,72 seconds | tiny | **81 words**, 7 segments, `en`, 39,8 seconds transcribe; first `' moment'` 0,0–0,54; last `' film.'` 29,52–29,62 |

```bash
# [tested] — command run (swap --model/--input per test)
PYTHONPATH=$HOME/.local/lib/python3.12/site-packages python3 scripts/smoke_test.py --input <klip.mp4> --model tiny --workdir <dir-output>
```

Findings from these tests: `tiny` emitted **5 words of 0 seconds duration**
(e.g. `1.82–1.82`) — rounding artifact, passed as a warning
(see §8); `small` 0 duration-0 words on B1. B1 text garbled in
both models (fast speech + overlap + game audio) — the reason
display text must come from the script, not Whisper (§4.4).

## 7. Traps

Full table: `references/perangkap.md`. The most lethal ones,
memorize:

| Symptom | Fix |
|---|---|
| Karaoke timing stretched ~1,378x | Resample 16 kHz mono first (§4.1) |
| Transcription fails PyAV | Decode via `wave` → numpy, never give a file path |
| Timing off by ~4,5 seconds | Use `small`, not `base`, for final subtitles |
| Hallucinated words in trailing silence | Cut trailing silence / ignore words outside speech segments |
| Pre-deadair `words.json` used post-deadair | **Re-transcribe after deadair** (`words_final.json`) |
| `hook_reorder` fails rc=2 on non-vocal content (Defect 5) | Resume `--skip-steps hook`; fill hook manually from the work's title |

## 8. References

- Model details + measured speed: `references/models.md`
- `words.json` format + karaoke: `references/words-json.md`
- ASS caption preset: `references/caption-ass.md`
- Full traps table: `references/perangkap.md`
- Smoke test (extract → resample → transcribe → validate): `scripts/smoke_test.py`

## 9. What not to do

- Do not transcribe 22,05/48 kHz audio without 16 kHz resampling.
- Do not give faster-whisper a file path (PyAV broken) — always
  numpy via `wave`.
- Do not use the `base` model as the final subtitle timing reference.
- Do not take karaoke display text from raw Whisper.
- Do not use a pre-deadair `words.json` for a post-deadair file.
- Do not "fix" FontSize=13 to 40 in old ASS files.
- Do not use output seeking (`-ss` after `-i`) when rendering
  with the `subtitles`/`ass` filter.
- Do not claim accurate subtitles from non-vocal content — Whisper
  hallucinates words in silence (see §7).
