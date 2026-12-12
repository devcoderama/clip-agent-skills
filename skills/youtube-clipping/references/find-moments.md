# `find_moments.py` — Multi-Signal Moment Research (Procedure Detail)

> This document is the procedure detail for `skills/youtube-clipping/SKILL.md`
> §4.7. The skill body only summarizes; this file governs if there is a
> detail difference. `last_verified: 2026-12-04`.
>
> Fact labels: `[tested]` = run/measured 2026-12-04 (evidence below);
> `[needs-verification]` = not yet confirmable.

Script: `skills/youtube-clipping/scripts/find_moments.py` (v1.0.0).
Tests: `tests/test_find_moments.py` (31 tests: 26 synthetic + 4 real local
videos + 1 live heatmap — all passed 2026-12-04).

## 1. Six signals (weights in `config.yaml`)

| # | Signal | How measured | Default weight |
|---|---|---|---|
| 1 | yt-dlp heatmap `[tested]` | Maximum `value` of heatmap segments intersecting the window (0–1, relative per video) | 0,30 |
| 2 | Audio energy | RMS per second (ffmpeg decode 16 kHz mono, read in 10 sec chunks — not loaded whole, tight RAM), normalized against the video max | 0,20 |
| 3 | Transcript: word density + intonation | Words/second vs video median; emotion words; `!`/`?` marks (intonation proxy — NOT pitch tracking `[needs-verification]` as a predictor); filler lowers the score | 0,20 |
| 4 | Laughter / shouts / pause-then-burst | Transcript markers (`hahaha`, `wkwk`, `[tawa]`, `[teriakan]`) + silent pause ≥0,8 sec followed by energy ≥2× median within 2,5 sec | 0,10 |
| 5 | Scene change `[tested]` | scenedetect 0.7.3 ContentDetector; cut count in window vs the most cuts in a window of that length in this video | 0,10 |
| 6 | Timestamped comments | Density of unique comments in window; exact duplicates counted once (spam) | 0,10 |

Default weights are an **uncalibrated starting point** — the procedural
reasoning: heatmap is the only signal from real viewer behavior
(rewatch); audio + transcript are direct content signals; scene change and
comments are smallest because visual change is not necessarily a moment, and
comments are spam-prone. **Do not change weights without data** — procedure in
[calibration.md](calibration.md).

Candidate seeds: heatmap peaks (top 10), energy peaks (z-score
> 1,5 against median + MAD, adaptive minimum distance), emotional sentences
(≥2 emotion words), pause-burst points. Seeds < merge distance (adaptive:
`max(8 dtk, 0,4 × target)`) are merged (priority heatmap > energy >
transcript). Each seed → `smart_cut` → score → ranking → drop overlaps
> 5 sec (highest score wins).

## 2. `config.yaml` format (`find_moments` section)

```yaml
find_moments:
  weights: {heatmap: 0.30, audio_energy: 0.20, transcript: 0.20,
            laugh_shout_burst: 0.10, scene_change: 0.10, comments: 0.10}
  window: {target_seconds: 45, min_seconds: 8, max_seconds: 180,
           preroll_seconds: 1.5}
  layout_default: v3-split
  content_type: stream   # stream | podcast | production | wide
  yt_dlp: /path/ke/yt-dlp   # optional; default: PATH then ~/workspace/tools/yt-dlp
```

If the file/config is missing or PyYAML is absent → default weights are used.
Written weights are normalized to sum to 1,0. `min_seconds: 8`
= campaign minimum (Whop); `max_seconds: 180` = Shorts maximum.
For short videos (< 3× target), the target shrinks automatically to
`durasi/3` (still ≥ minimum) so windows do not swallow each other.

## 3. Transcript rubric (6 dimensions → 7 criteria in SKILL.md §4.6)

Score EVERY candidate on the 6 dimensions below (0–10), then map to the
7 moment-rubric criteria (total 0–100). Mapping:

| Transcript dimension (0–10) | Rubric criterion (SKILL.md §4.6) | How computed |
|---|---|---|
| Hook potential | 1. Strong hook (0–20) = hook × 2 | First-sentence hook score (hook/conflict words, `?`, `!`, numbers) + heatmap/energy signal at window start |
| Emotion | 2. Emotion peak (0–20) = emotion × 2 | Emotion words + laughter/shouts + energy spike |
| Standalone-ness | 3. Stands alone (0–15) = standalone × 1,5 | Context completeness − penalty if the opening sentence starts with a pronoun (`dia`, `itu`, `mereka`, `he`, `it`) or the phrase `seperti yang kubilang` |
| Payoff | 4. Clear payoff (0–15) = payoff × 1,5 | Payoff words in the final sentence + final sentence ending `.`/`!` |
| Conflict / curiosity | 5. Quotable (0–10) | ≥6 → 10; hook ≥6 → 7; otherwise 4 |
| Context completeness | (feeds criterion 3, see standalone) | Ratio of complete sentences + sentence count |
| — | 6. Visual dynamics (0–10) = 3 + 7 × scene change signal | Not from text |
| — | 7. Copyright risk (0–10) | rendah = 10, sedang = 5, tinggi = 0 (see §5) |

Without a transcript: all six dimensions = 5 (neutral) + `tanpa_transkrip` flag
in alasan — that score is NOT evidence, a reviewer must verify manually
before production. Ranking uses `signal_score` as tie-break
so a 1,0 heatmap peak stays on top when all scores are neutral-identical.

Word lexicon (Indonesian + English, slang including `gila`, `anjir`,
`wkwk`, `ngakak`, `ternyata`, `kok bisa`) lives in the script as
transparent constants — every score can be traced to its trigger words.
This lexicon is a HEURISTIC, not a language model; the final decision stays with a
human reviewer.

## 4. Smart cut points (`smart_cut`)

- Start at the START of the sentence/claim containing the peak, minus pre-roll
  (default 1,5 sec), not < 0. Not mid-word.
- End at the END of the first sentence after peak + target/2 is reached
  (payoff not cut), capped by `max_seconds`. If the closing
  sentence runs far past the target (rough SRT sentences can be 8+ sec without
  punctuation), cut at the END of the last WORD before `start + target`
  — never mid-word.
- Short fragments (< 3 words, no final punctuation, e.g. `First` from an
  SRT segment pause) merge into the next sentence.
- Cold open suggestion: if the strongest hook sentence inside the window starts
  > 5 sec after the window start, the script suggests moving that sentence
  to the front (reorder, not cutting content) — field `potong.saran_cold_open`.
- Without a transcript: symmetric window around the peak (target/2 each side).

## 5. Risk markers

`detect_risks` checks window text (lexicon in the script):

- **Copyright** — music/song/singing (`lagu`, `musik`, `[musik]`,
  `soundtrack`, `konser`, `song`, `singing`) or clips of other film/video
  (`film`, `movie`, `cuplikan`, `trailer`) in the background. ≥2 music
  markers → `tinggi`; 1 music/film marker → `sedang`; none →
  `rendah`. Negations (`tanpa musik`, `tidak ada lagu`) are NOT markers.
  Honest limitation: the lexicon cannot distinguish a word MENTIONED
  (`trailer Avengers`) from footage SHOWN — this flag is for the
  reviewer, not a verdict.
- **Profanity** — flag for the reviewer, does not change the copyright score.
- **Policy check** — words `penipuan`, `scam`, `hoax`, `judi`, etc. →
  flag, reviewer decides.
- **Needs context** — opening-sentence pronoun / `seperti yang kubilang`
  → standalone score drops (see §3).

High-risk candidates are still listed with a warning — DO NOT
hide them (SKILL.md §4.6 rule).

## 6. Indonesian language support

- Transcription: `--language id` is passed to faster-whisper (`tiny`/`base`
  models find moments, `small` final timing). Auto-detect
  if empty.
- Scoring: ID + EN lexicons mixed (slang, dialect, exclamations, filler
  `anu`, `eee`, `gitu`, `kayak`, `sih`, `dong`, `deh`, `loh`, `kan`).
  ID question sentences (`kenapa`, `kok bisa`, `berapa`) count as
  hook/conflict just like `why`/`how`.
- Limitation: the `tiny` model often mishears ID words and drops
  punctuation — final timing and hook quotes always come from the `small` model
  or a checked SRT.

## 7. Usage

```bash
# Full YouTube video (heatmap + metadata; no audio/transcript)
python3 find_moments.py --url "https://www.youtube.com/watch?v=<ID>" \
    --layout v3-split --out moments.json

# Local file + SRT / words.json transcript
python3 find_moments.py --input clip.mp4 --transcript clip.srt \
    --layout v3-split --out moments.json

# Local file + automatic transcription (numpy path — DO NOT pass a file path to Whisper)
python3 find_moments.py --input clip.mp4 --transcribe --model tiny \
    --language id --out moments.json

# With timestamped comments + custom weight config
python3 find_moments.py --url "https://www.youtube.com/watch?v=<ID>" \
    --comments comments.json --config config.yaml --out moments.json
```

Output: `moments.json` (schema in [moments-schema.md](moments-schema.md))
+ candidate summary on stdout + validation warnings on stderr.
Exit 1 only if ZERO candidates. < 5 candidates from a short source
(e.g. a 47 sec clip that is already a clip) is valid — the 5–10 rule
applies to handoff from long videos; short sources are noted
in the validation warning.

## 8. Test evidence `[tested]` 2026-12-04

- **Synthetic (pytest, 26 tests):** signals, rubric, cut points, risks,
  config, CLI end-to-end (fabricated SRT + WAV) — all passed.
- **Real local videos (4 tests, `CLIP_REAL_VIDEO=1`):** clip2/clip3/clip4
  (46–49 sec, SRT + audio + scenedetect) → 2–3 valid candidates per
  video; `clip-audio.wav` audio + `--transcribe tiny` → peak moment
  `He died!` became candidate #1 (score 54), 43,5 sec transcription in
  ~14 sec total. Runtime per local clip: ~14–29 sec.
- **Live heatmap (1 test, `network` marker):** Speed GTA 6
  (`91c96JtcIFg`, 17.550 sec) → 8 candidates; 1,0 peak
  (11759–11935) became candidate #1, followed by 0,595 / 0,557 / 0,482 —
  matches the peaks recorded in
  [examples-2026-12-03.md](examples-2026-12-03.md). Runtime ~5 sec.
- **Human reviewer:** top candidates judged by an agent (NOT Rams),
  from transcript content + window — per candidate:
  - clip2 (2 candidates): 2/2 viable — #1 `It doesn't take two brain cells
    to hate the bro` (quotable, emotion); #2 `Why do they call everything
    LARPing bro?` (question hook; sedang risk for mentioning a film
    trailer — lexicon flag, reviewer decides).
  - clip3 (3 candidates): 2/3 viable — #2/#3 rant `do not bring it on the
    internet` (funny, quotable; reviewer picks one, same rant);
    #1 `First ones to discover the planet` NOT viable standalone
    (cryptic without "Jupiter incident" context).
  - clip4 (3 candidates): 2/3 viable — #1 `20 seconds left!` (tension +
    `Did he stole it? No way`); #3 countdown `Seven... Five...
    Four... Yes!` (clear payoff); #2 `I can't find Randy` NOT viable
    (18 sec of confusion, weak standalone).
  - `He died!` audio (2 candidates): 1/2 viable — #1 peak moment `He
    died!` viable; #2 (`Okay, chat, let's play to see`, 27,8–40,3 sec)
    NOT viable (long pauses + flat sentences, no payoff).
  - **Total clip-worthy: 7/10 = 70%** — above the 60% threshold, with
    the note that the reviewer was an agent, not Rams.
  - Speed-full (8 heatmap candidates): NOT yet judged clip-worthy — without
    a transcript, hooks must be filled manually. 8/8 valid as *research seeds*
    (peaks match data recorded in the appendix).
