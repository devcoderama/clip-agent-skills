---
name: yt-dlp-download
description: "Download video/audio sources and references with yt-dlp — use when fetching clip sources, references, or audio from YouTube and other sites for the clip pipeline."
version: 3.0.2
last_verified: 2026-12-04
expires: 2027-03-04
---

# yt-dlp Download — Download Sources + References
> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

> How to **download** clip sources: one tool (`yt-dlp`) for video, sections,
> and audio. This skill does NOT cut, does NOT transcribe, and does NOT
> render — cut locally with `ffmpeg-cut-export`, transcribe with
> `whisper-subtitles`. Recipe labels: `[tested]` = run ourselves 4 Dec
> 2026 (yt-dlp 2026.11.23, ffmpeg 8.1.2); `[from-repo]` = from the repo pipeline;
> `[needs-verification]` = not yet confirmable on this machine.

## 1. Goal

Download video/audio sources to local files in the right format
(H.264, height ≤1080p), with the right section (not off by 10 sec),
and a clear fallback path if YouTube rejects an attempt.
Golden rule: **download first, process later** — ffmpeg never opens a video URL directly (see §7).

## 2. When to use

**Use when:** fetching clip sources from YouTube (streams, podcasts,
live music); downloading references (e.g. IShowSpeed, Windah clips);
downloading audio only for transcription; checking video format/metadata
without downloading. **Do not use when:** the source already exists
as a local file; only subtitles are needed (`--write-subs`, §6); cutting/trimming
is needed (that's `ffmpeg-cut-export` work after the file exists).

## 3. Prerequisites + installation

| Tool | Version | Description |
|---|---|---|
| yt-dlp | **2026.11.23** | Pin this version; old versions can fail against YouTube changes `[from-repo]` |
| ffmpeg / ffprobe | 8.1.2 | Result verification + local cutting `[tested]` |
| Python | 3.12 | Only for section math (§5) |

**Installation:** use the yt-dlp **standalone binary** (one file, no
`pip install`), put it on PATH. If the binary is not on PATH, set
`YT_DLP` to its binary location — commands in this skill are written as
`yt-dlp`; replace with `$YT_DLP` if needed `[needs-verification]`.
Check the version before starting (command below `[tested]`):

```bash
yt-dlp --version
```

Expected result: `2026.11.23`. **Do not put tokens, cookies,
or passwords** in shared yt-dlp commands.

## 4. Format selection — H.264 first, check the list first

yt-dlp's default format can fall to **SABR itag 616** (HLS that ffmpeg runs at
0,001x = impossible) or to **AV1** (stalls) `[from-repo]`. Force H.264
DASH with a 1080p height limit. Command below `[from-repo]`:

```bash
yt-dlp -f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio" "<url>"
```

`bestvideo[height<=1080]` = best video ≤1080p; `[vcodec^=avc1]` =
H.264 only (not AV1/VP9); `+bestaudio` = merge best audio
(without it, the result is silent video).

**Audio only:** format **249** (Opus ~50 kbps, light — for
transcription) or **251** (Opus ~107 kbps, better quality).
Command below `[from-repo]`:

```bash
yt-dlp -f "249/bestaudio[ext=opus]/bestaudio" -o "audio.%(ext)s" "<url>"
```

Chained fallback: try 249 first, then best Opus audio, then any
audio. **Check the format list first** if unsure — audio formats
have language suffixes (e.g. `249-22` / `251-22`) `[from-repo]`.
Command below `[tested]`:

```bash
yt-dlp -F --no-download "https://www.youtube.com/watch?v=q3h2CRhie3g"
```

4 Dec 2026 test result (A3): `249` Opus 48k, `251` Opus 107k, `137`
avc1 1920x1080, `136` avc1 1280x720 — matches the fixture manifest.
Format table details: `references/formats.md`.

**Metadata without download:** check title/duration/resolution first before
downloading a large file. Command below `[tested]`:

```bash
yt-dlp --print "%(title)s | %(duration)s dtk | %(height)s" --no-download "https://www.youtube.com/watch?v=q3h2CRhie3g"
```

Test result: `Five things you never knew about whiskers | The Royal Society | 343 dtk | 1080`.

## 5. Section download — cut on the server, verify its start

### 5.1 Main method: `--download-sections`

Download only the needed second range (saves bandwidth). Command below `[from-repo]`:

```bash
yt-dlp -f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio" \
  --downloader native --download-sections "*798-841" \
  -o "speed-avengers.mp4" "<url>"
```

`*798-841` = 798–841 sec section on all streams (`*`).
`--downloader native` + `-c copy` (implicit, no re-encode) is the
fix for truncated section files — pitfall (b) §7. **Do not
add `--force-keyframes-at-cuts`**: that flag forces re-encoding
at the cut point and actually truncates section files `[from-repo]`.

### 5.2 Section trap (+10 sec off)

`--download-sections` starts from the nearest **keyframe**, so the result
can land **~10 sec later** than the requested start
(pitfall (a)) `[from-repo]`. The fix: **request the section 10 sec
earlier** (true start − 10, minimum 0), then cut the excess
locally. Example: clip 798–841 → request `*788-841`. Compute manually
with the command below `[from-repo]`:

```bash
python3 -c "print(max(0.0, float('798') - 10.0))"
```

Section files usually also carry **~5 sec of keyframe pre-roll**
(pitfall (d)) `[from-repo]` — do not assume the file starts exactly
at the section start. **Verify the true start via transcription**
before rendering (`whisper-subtitles` skill), not from the filename.

### 5.3 If a section FAILS — ordered fallback

YouTube sometimes rejects sections (flaky per-request bot-check "Sign in to confirm you're
not a bot") or specific videos do not
support sections `[from-repo]`. Fallback path (do not skip):

1. **Full download, cut locally.** Command below `[from-repo]`:

```bash
yt-dlp -f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio" -o "sumber.full.%(ext)s" "<url>"
ffmpeg -y -v error -ss 798 -t 43 -i sumber.full.mp4 -c copy klip.mp4
```

`-ss` BEFORE `-i` (input seeking / pre-trim) + `-c copy` (no
re-encode). Do not use output seeking (`-ss` after `-i`) when rendering
with subtitles — timestamps don't reset, subtitles shift (e) `[from-repo]`.

2. **Full audio download (format 249), cut locally.** If even the full video
fails, take its audio only — enough for transcription +
moment-finding. Command below `[from-repo]`:

```bash
yt-dlp -f "249/bestaudio[ext=opus]/bestaudio" -o "sumber.audio.%(ext)s" "<url>"
```

This attempt has never been triggered in repo tests `[needs-verification]`.
If all attempts fail: download manually (browser), then continue the
pipeline from the local file — do not force retries without a pause.

## 6. Output template (`-o`), naming, anti-failure

Always give an explicit `-o` — without it yt-dlp uses the video title
as the filename (spaces, odd characters, hard to script). Command
below `[tested]`:

```bash
yt-dlp -f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio" \
  --download-sections "*0-30" -o "a3-section.mp4" \
  "https://www.youtube.com/watch?v=q3h2CRhie3g"
```

4 Dec 2026 test result: the file became `a3-section.mp4.mkv` (not `.mp4`!) — yt-dlp
**changes the extension** if the merged container doesn't match `[tested]`. This is
normal, not a failure: remux to `.mp4` with the command below `[from-repo]`:

```bash
ffmpeg -y -v error -i "a3-section.mp4.mkv" -c copy "a3-section.mp4"
```

Naming rule: filename = `slug-sumber` + `slug-klip` (e.g.
`speed-avengers.mp4`, `a3-section.mp4`); keep downloads in the
work folder (`work/`), **not** in the skill folder; video is NEVER
committed to the repo. Useful `-o` templates:
`%(title)s.%(ext)s`, `%(id)s.%(ext)s`,
`%(upload_date)s-%(title)s.%(ext)s` `[needs-verification]`.

**Anti-failure:** **Do NOT use `--concurrent-fragments`** — it resets the
`.part` file to 0, download restarts from zero `[from-repo]`; leave
fragments sequential (default). **Resume:** run the SAME command
again — yt-dlp continues the existing `.part` `[needs-verification]`
(do not delete `.part` unless its size is already ≥ expected but the sha is wrong).
**Flaky YouTube bot-check:** a section can hit a bot-check on one
request then succeed on the next `[from-repo]` — wait
a bit, retry, then drop to the §5.3 fallback; do not spam retries.
**One download at a time** (tight VM RAM) `[from-repo]`.
**Subtitles (optional):** `--write-subs --sub-lang en` if built-in
subtitles are needed as a transcription comparison `[needs-verification]`.

## 7. Pitfalls — symptom → cause → fix

| # | Symptom | Cause | Fix | Status |
|---|---|---|---|---|
| (a) | Section lands +10 sec late | Starts from keyframe | Request 10 sec earlier (§5.2) | `[from-repo]` |
| (b) | Section file truncated | `--force-keyframes-at-cuts` + re-encode | `--downloader native` + `-c copy`, no re-encode | `[from-repo]` |
| (c) | `--download-sections` fails entirely | Video doesn't support sections | Full download / full audio, cut locally (§5.3) | `[from-repo]` |
| (d) | ~5 sec keyframe pre-roll downloaded too | Keyframe before start included | Do not assume the file starts at the section start | `[from-repo]` |
| (e) | Subtitles shift after render | Output seeking doesn't reset timestamps | Pre-trim (§5.3 step 1), render without seeking | `[from-repo]` |
| (f) | HLS runs 0,001x / AV1 stalls; `.part` resets to 0 | SABR itag 616 / AV1; `--concurrent-fragments` | Force H.264 DASH (§4); do not use that flag | `[from-repo]` |
| (g) | ffmpeg fails to open video URL | Google Video URL blocked by proxy | Download first with yt-dlp, do not give the URL to ffmpeg | `[from-repo]` |
| (h) | Audio extraction fails / timing stretched | Audio copied raw (`-c copy`) or wrong sample rate | Decode to 16 kHz mono WAV (§8) | `[from-repo]` |

Pitfall (g): **ffmpeg CANNOT download directly from a Google Video
URL** (proxy fails) `[from-repo]` — `ffmpeg -i "https://rr<...>.googlevideo.com/<...>"`
will fail. Always download first with yt-dlp, then give ffmpeg a **local file**.

## 8. Audio extraction for transcription — decode, do NOT `-c copy`

Audio for Whisper must be **16 kHz mono** WAV (the Whisper model assumes
16 kHz; 22,05 kHz audio stretches timing ~1,378x) `[from-repo]`. Extract
from a local file by **decoding**, not copying — command below `[tested]`:

```bash
ffmpeg -y -v error -ss 0 -t 5 -i a3-section.mp4.mkv -ac 1 -ar 16000 a3-16k.wav
```

4 Dec 2026 test result: `pcm_s16le`, 16000 Hz, 1 channel, duration 4,979
sec (of 5 sec requested). `-ac 1` = mono, `-ar 16000` = 16 kHz.
Do NOT `-c copy` for audio: raw copy doesn't change sample
rate/channel; faster-whisper is sensitive to the PyAV path — pass numpy via the
`wave` module, not a file path `[from-repo]`.

## 9. Result verification (REQUIRED before continuing the pipeline)

Every downloaded file is checked with `ffprobe` before use. Command below `[tested]`:

```bash
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,codec_name,width,height,r_frame_rate -of default=noprint_wrappers=1 a3-section.mp4.mkv
```

4 Dec 2026 test result (A3 section *0-30): duration `30.120000` sec,
size `8157580` bytes, video `h264` 1920x1080 25 fps, audio `opus`.
Checks that must pass: file exists + size > 0; duration ≈ section duration
(±2 sec, pre-roll tolerance); codec `h264` (not `av1`/`vp9` — unless the
source really is VP9 like the Wikimedia fixture); audio stream present. If
duration is far off or the codec is wrong → back to §4/§5.

## 10. Smoke test — `scripts/smoke_test.sh`

The smoke-test script downloads the 0–30 sec section of fixture A3 ("Five things
you never knew about whiskers" — The Royal Society, CC BY 3.0, YouTube
`q3h2CRhie3g`) then verifies with `ffprobe` (duration ≈30 sec,
h264+opus). Downloads do NOT enter the skill folder. Command below `[tested]`:

```bash
YT_DLP=yt-dlp ./scripts/smoke_test.sh --work-dir ./work/ytdlp
```

**Evidence [tested, 4 Dec 2026]:** section `*0-30` succeeded (8.157.580
bytes, 30,12 sec, h264 1920x1080 25fps + opus); audio-only 249 section
`*0-10` succeeded (62.843 bytes, 10,02 sec, opus); `-F` showed
249/251/136/137 per manifest; `--print` showed title + 343
sec + 1080. **Fallback if the network fails:** the script checks the local A3
fixture — sha256 matches the repo manifest + `ffprobe` (342,948
sec, 1920x1080, vp9+opus). Network failure = report the exact error,
do not claim the smoke test passed.

## 11. What must not be done

- Do not give a Google Video URL directly to ffmpeg (always download first with yt-dlp).
- Do not use `--concurrent-fragments`; do not use `--force-keyframes-at-cuts` without understanding its risk.
- Do not use the default format without H.264 `-f` (SABR/AV1 risk).
- Do not use `-c copy` for transcription audio extraction.
- Do not assume a section file starts exactly at the requested second — verify via transcription before rendering.
- Do not download copyrighted material without a lawful basis; keep the source URL + license for each file (A3 attribution: CC BY 3.0, The Royal Society — §10).
- Do not put tokens, cookies, or passwords in yt-dlp commands.
