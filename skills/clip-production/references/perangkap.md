# Field Traps — Symptom → Cause → Fix

> Full table (a)–(j), moved from `SKILL.md` §6 (4 Dec 2026)
> so `SKILL.md` stays ≤300 lines. Content UNCHANGED.
>
> Fact labels: `[tested]` = run/measured ourselves;
> `[from-repo]` = old claim, not re-tested;
> `[needs-verification]` = not yet confirmable.

| # | Symptom | Cause | Fix | Status |
|---|---|---|---|---|
| (a) | Download section lands **+10 s late** | yt-dlp `--download-sections` starts from a keyframe | Request the section 10 s earlier + verify start via transcription before render | `[from-repo]` |
| (b) | Download section yields a **truncated** file | `--force-keyframes-at-cuts` + re-encode | Use `--downloader native` with `-c copy`, no re-encode. **Prefer `-c copy`.** | `[from-repo]` |
| (c) | `--download-sections` **fails entirely** | Some videos don't support sections | Download full audio (format 249) first, cut locally | `[from-repo]` |
| (d) | Section file has **~5 s keyframe pre-roll** | Keyframe before section start gets downloaded too | Don't assume the file starts at the section start | `[from-repo]` |
| (e) | Subtitles **shift** after render | Output seeking (`-ss` after `-i`) doesn't reset timestamps for the `subtitles` filter | Two steps: pre-trim source to a clean file, render from that file **without seeking** | `[from-repo]` |
| (f) | HLS download runs at 0,001x / AV1 stalls; `.part` file resets to 0 | Default format resolves to SABR itag 616 or AV1; `--concurrent-fragments` | Force H.264 DASH: `-f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio"`; don't use `--concurrent-fragments` | `[from-repo]` |
| (g) | Subtitle timing off by ~4,5 s | Whisper `base` model | Reference timing = `small` model | `[from-repo]` |
| (h) | Transcription fails `PyAV` / `av.open()` | faster-whisper given a file path (PyAV route, sensitive to `av` version) | Decode via `wave` → numpy array (see Step 3) | `[tested]` |
| (i) | Render dies/corrupts mid-run | Service restart kills foreground processes | Render detached (`nohup`); kill by PID, not `pkill -f` with your own pattern | `[from-repo]` |
| (j) | Giant / near-invisible subtitles | libass quirk: default PlayRes 384x288 → ~6,67x scale | Use the explicit-PlayRes ASS preset (`references/caption-preset.md`); DON'T "fix" old FontSize=13 to 40 in old files | `[from-repo]` |

## New traps (Phase 2, v3)

| # | Symptom | Cause | Fix | Status |
|---|---|---|---|---|
| (k) | Default-rendered clip + default QA = false caption FAIL (or false pass on TikTok/Reels) | Inconsistent caption preset defaults: `make_ass.py` used to be `shorts-only`, `qa_check.py` `cross-post` | Defaults unified to `cross-post` (4 Dec 2026); `--platform` picks the preset automatically; explicit `--preset` wins | `[tested]` |
| (l) | YuNet face score reads 271,6 (not 0–1) | In cv2 5.1.0, confidence is in the LAST element of the result row (index 14), not `f[4]` | `reframe.py` reads `row[-1]` as the score | `[tested]` |
| (m) | `remove_deadair` / `auto_punch` shift audio vs video | Audio segments cut without the same `atrim`, or `acrossfade` without a companion `xfade` | Cut video+audio with the same trim; pair every `acrossfade` with an equal-duration `xfade` | `[tested]` |
| (n) | `crop` + `enable` shake fails / static zoom on every frame | `crop` filter doesn't support timeline (`enable`) in ffmpeg 8.1.2 | Shake only via segmentation (cut → effect → assemble), see `transitions.md` §5 | `[tested]` |
