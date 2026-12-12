# words.json Format + Karaoke Use

> This format is written by `transcribe_words.py` (`clip-production`
> pipeline) and read by `make_ass.py`, `hook_reorder.py`,
> `auto_punch.py`, and `sync_words.py` (Remotion). Do not rename
> fields — every reader in the repo relies on this structure.

## 1. Structure

```json
{
  "model": "small",
  "language": "en",
  "duration": 10.304,
  "segments": [
    {
      "start": 0.0,
      "end": 3.54,
      "text": "I got I'm up. I got I'm up.",
      "words": [
        {"start": 0.0, "end": 0.38, "word": " I"},
        {"start": 0.4, "end": 0.72, "word": " got"}
      ]
    }
  ]
}
```

- `word` carries a **leading space** (`" I"`, `" got"`) — Whisper's
  native format. Join words as-is to reconstruct the sentence; do not
  `strip()` then join with spaces if exact text matters (double spaces
  can appear at punctuation).
- `start`/`end` are in **seconds**, relative to the start of the
  transcribed audio (not the source video start if audio was trimmed).
- `duration` = audio duration per Whisper (`info.duration`).

## 2. Minimum validation before use

Words must be **sorted** (`start` ascending), `start <= end`, and `end`
must not exceed audio duration (+0,5 s tolerance). `scripts/smoke_test.py`
checks all three and fails on any violation. Measured note `[tested]`:
the `tiny` model can emit **0 s**-duration words after rounding
(e.g. `1.82–1.82`, 5 of 29 words in B1) — a rounding artifact, not an
error, passed as a warning (see `perangkap.md`).

## 3. Word-level karaoke — display text from script, not Whisper

**Golden rule:** Whisper supplies only **timing** (`start`/`end`);
on-screen text comes from the **original script** `[from-repo]`. Reason:
raw Whisper spelling can be wrong ("TARDIGRADA" becomes something else)
and fast speech garbles its text — measured evidence `[tested]`: `tiny`
on clip B1 Speed wrote "I'm up. I'm up. I'm up." repeatedly; even `small`
wrote "I got I'm up", which does not match the actual speech.

Mapping method (used by `sync_words.py` `[from-repo]`):

1. Normalize script words + Whisper words (lowercase, strip
   punctuation), then match their sequences (`difflib.SequenceMatcher`).
2. Matched script words get Whisper `start`/`end`.
3. Unmatched script words get **interpolated** timing from neighbors
   (split the time difference evenly).
4. `sync_words.py` output adds `chunks`: groups of **≤5 words** for
   Remotion karaoke, and per-word `fact` (from "FAKTA n" markers in
   the script).

For clip ASS captions (`make_ass.py`), chunking differs: max
**4 words AND max render width 760 px** — pixel-width-based chunking,
not word count (see `caption-ass.md`).

## 4. Other words.json uses in the pipeline

| Reader | Uses words.json for |
|---|---|
| `make_ass.py` | ASS karaoke captions (yellow word highlight) |
| `hook_reorder.py` | Automatic hook window: 3 s window with most words |
| `auto_punch.py` | Emphasis (punch) words from word timing |
| `remove_deadair.py` | Filler detection ("eee", "anu", "um", "eh", "hmm") |
| `find_moments.py` | Sentence cut points + peak moments from transcript |
