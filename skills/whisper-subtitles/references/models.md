# faster-whisper models — speed vs accuracy

> Fact labels: `[tested]` = run/measured directly;
> `[from-repo]` = from repo pipeline use; `[needs-verification]` =
> not yet confirmable. All times below are CPU-only, no GPU.

## 1. Model table

| Model | Use when | Accuracy / timing | Measured speed [tested] |
|---|---|---|---|
| `tiny` (~75 MB) | Quick test, moment hunting, smoke test | Text often garbled in fast/overlapping speech; timing is enough to find moments, **not** a final reference | B1 10,3 sec audio → **12,8 sec** (0,8x realtime); A1 29,7 sec → **39,8 sec** (0,7x realtime) |
| `base` | Finding moments in long videos (used by `youtube-clipping`) | Timing can be off by **~4,5 sec** — do NOT use as the final subtitle reference | `[from-repo]` |
| `small` | **Final subtitles + reference timing** (used by `clip-production`, `remotion-shorts`) | The pipeline's reference timing; the most reliable text of the three | B1 10,3 sec audio → **63,7 sec** (0,2x realtime, ~5x slower than tiny) |
| `medium` / `large` | Not used by the repo pipeline | More accurate, far slower + RAM-hungry | `[needs-verification]` on this VM |

Models available in the pipeline list (`clipkit.py` `WHISPER_MODELS`):
`tiny`, `base`, `small`, `medium`, `large` `[from-repo]`.
The `tiny`/`base`/`small` models are already in this VM's cache
(`$HOME/.cache/huggingface`), so they don't need re-downloading
`[tested]` — check the cache contents before assuming a download failed.

## 2. Model selection rules

- **Moment hunting / quick test → `tiny`.** Enough to find
  "where people are speaking" and rough hook windows.
- **Final subtitles / karaoke / punch → `small`.** The only model
  whose timing is the pipeline reference `[from-repo]`.
- **`base` NOT for final subtitles** — off by ~4,5 sec
  `[from-repo]`; in `youtube-clipping` it is only used to find
  moments, final timing still comes from `small`.
- **Don't run two Whisper jobs / Whisper + render at the same time** —
  VM RAM is tight (measured ~850 MB available during testing); `small` +
  render can OOM `[from-repo]`.

## 3. Transcribe options the pipeline uses

```python
# [from-repo] — same in transcribe_words.py and sync_words.py
model = WhisperModel("small", device="cpu", compute_type="int8")
segments, info = model.transcribe(
    audio, word_timestamps=True, language="en")
```

- `device="cpu"`, `compute_type="int8"` — the only configuration
  the repo uses on a GPU-less VM `[from-repo]`.
- `word_timestamps=True` is MANDATORY — without it there is no
  per-word timing.
- `language`: set the language code (`en`, `id`) if you know the
  language — auto-detection can be wrong (real example: a Khmer
  hallucination detected as language `la`, see `perangkap.md`).
