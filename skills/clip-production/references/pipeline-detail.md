# Pipeline Detail — Download, Transcription, Seeking, Render

> Detail for Steps 1, 3, 5, and 6 from
> [`SKILL.md`](../SKILL.md). Moved here 4 Dec 2026 so `SKILL.md` stays
> ≤300 lines — content unchanged, only its location.
>
> Fact labels: `[tested]` = run/measured ourselves;
> `[from-repo]` = older claim, not re-tested;
> `[needs-verification]` = not yet confirmable.

## 1. Source download `[from-repo]`

Run `scripts/fetch_source.sh` (yt-dlp + documented fallbacks).
Basic rules:

- **ffmpeg CANNOT open Google Video URLs directly** (proxy fails).
  Always download with yt-dlp first; if `--download-sections` fails,
  download the full media and cut locally.
- Long production videos may be 30 fps and format `299` may NOT exist.
  The default format can resolve to SABR itag 616 (ffmpeg HLS runs at
  0,001x = impossible — just kill it) or stall on AV1. Force H.264 DASH
  `[from-repo]`:

```bash
yt-dlp -f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio" <url>
```

- **NEVER `--concurrent-fragments`** — resets `.part` to 0
  `[from-repo]`.
- Audio formats carry language suffixes (e.g. `249-22` / `251-22`).
  Check the format list before choosing `[from-repo]`.
- Section downloads land **+10 s late** (keyframe) — request the
  section 10 s early + verify the start via transcription before
  rendering (trap (a) in [`perangkap.md`](perangkap.md)).

## 2. Window selection — arc rule `[from-repo]`

The window must contain a complete arc (hook → body → close) and end
at the payoff/punchline — avoid long outros and "terima kasih sudah
menonton". An ending that connects back to the start (loop) raises
rewatch odds — see [`hook-pacing-reframe.md`](hook-pacing-reframe.md) §5.

## 3. Word-level transcription (timing reference)

Run `scripts/transcribe_words.py` (faster-whisper,
`word_timestamps=True`, resample 16 kHz, numpy input via `wave`).
Models:

- `"small"` = accurate subtitles — **its timing is the reference**.
  `"base"` = moment-finding only.
- **WARNING:** `base` model timing can be off by ~4,5 seconds
  (proven on one challenge-video transcript) `[from-repo]`.
  Always verify timing with `small` before rendering.
- **PyAV is broken — never use the PyAV path** `[from-repo]`: give
  faster-whisper a numpy array decoded via Python's `wave` module,
  not a file path. (Tested 4 Dec 2026: file path failed with
  `av.open() ... metadata_errors` on old `av`; the numpy path worked —
  word timestamps 1,04–18,36 s on a 19 s sample.)

Extract the audio segment for transcription — decode, **NEVER `-c copy`**
`[from-repo]`:

```bash
ffmpeg -ss <start> -t <dur> -i <opus> -ac 1 -ar 16000 <out.wav>
```

## 4. Auto-reframe — summary

Layout detail + ffmpeg templates: [`../layouts.md`](../layouts.md);
face detection + tracking + smoothing:
[`hook-pacing-reframe.md`](hook-pacing-reframe.md) §4.

## 5. Seeking & subtitles — ONE tested procedure `[from-repo]`

Never use output seeking (`-ss` after `-i`) when rendering with the
`subtitles`/`ass` filter — timestamps do not reset and subtitles shift.
Correct procedure (two steps):

1. Pre-trim the source to a clean file (no subtitle filter).
2. Render from that clean file **WITHOUT seeking**, with zero-based
   ASS (time 0; first word at clip t=0).

Evidence: explicit-PlayRes ASS render on a pre-trimmed file tested
4 Dec 2026 — text appears in frame t=2 s (dialog window 1–4 s),
cap height 42 px at FontSize=88 (equal to the old FontSize=13 quirk
without PlayRes: 42 px), bottom edge y≈1546 (Shorts-only preset).
See `../../references/caption-preset.md` §4.

## 6. Render — reliability rules `[from-repo]`

Run `scripts/render_clip.sh` (parameterized: input, layout, caption
preset, output). Reliability rules:

- **Run ffmpeg renders DETACHED (`nohup`)** — a service restart can
  kill/corrupt a running render.
- **v3 optimization:** `fast` preset + blur at quarter resolution
  (540x620), then scale up.
- **NEVER `pkill -f <pattern>`** when the pattern is in your own
  command line — that kills your own shell. Kill by PID.
- Audio: two-pass normalize to **-14 LUFS, true peak ≤ -1 dBTP**
  with `scripts/loudnorm.sh` (`[needs-verification]` as an official
  target; see `platform-specs.md` §3). Tested 4 Dec 2026:
  -35,76 LUFS → -14,03 LUFS, true peak -9,52 dBTP. Dialog ducking
  over SFX/music — see `transitions.md` §SFX.
- Transitions (zoom punch-in, whip pan, flash, speed ramp, etc.):
  [`../transitions.md`](../transitions.md). Every recipe is
  status-labeled; `[tested]` ones were measured on synthetic input.
- Professional encoding (official YouTube bitrate, AAC 384 kbps,
  faststart, bt709, hwaccel fallback): see
  [`encoding.md`](encoding.md).
