# yt-dlp Formats — Quick Reference

> Summary of formats used by the `yt-dlp-download` skill. Sources:
> `fetch_source.sh` + `pipeline-detail.md` §1 in the repo
> (`[from-repo]`), and a `-F` test on fixture A3, 4 Dec 2026
> (`[tested]`).

## Video — force H.264 DASH

| Selector | Meaning |
|---|---|
| `bestvideo[height<=1080][vcodec^=avc1]+bestaudio` | Best H.264 video ≤1080p + best audio `[from-repo]` |
| `bestvideo[height<=720][vcodec^=avc1]+bestaudio` | Same, capped at 720p (saves bandwidth) `[needs-verification]` |
| `137` | Video only, avc1 1920x1080 (A3) `[tested]` |
| `136` | Video only, avc1 1280x720 (A3) `[tested]` |

Without `[vcodec^=avc1]`, the default format can resolve to **SABR
itag 616** (HLS where ffmpeg runs at 0.001x) or to **AV1**
(stalls) `[from-repo]`. Itag 616 is a YouTube SABR stream —
not plain DASH — and ffmpeg handles it poorly.

## Audio — 249 light, 251 better

| Format | Codec | Bitrate | Use for |
|---|---|---|---|
| `249` | Opus | ~48–50 kbps | Transcription (light, enough) `[tested]` |
| `251` | Opus | ~107 kbps | Better-quality audio `[tested]` |
| `140` | AAC (m4a) | ~129 kbps | When AAC is needed, not Opus `[tested]` |

Audio selector in the pipeline: `249/bestaudio[ext=opus]/bestaudio`
`[from-repo]` — try 249 first, then best Opus, then any audio.

**Language suffix:** audio formats can carry a language suffix, e.g.
`249-22` / `251-22` `[from-repo]`. If a video has several audio
tracks (dubbing), check `yt-dlp -F` first and pick the right
suffix — never guess the number.

## Check the format list first

Command below `[tested]` (A3, 4 Dec 2026 — lists 249,
251, 140, 136, 137 as in the tables above):

```bash
yt-dlp -F --no-download "https://www.youtube.com/watch?v=q3h2CRhie3g"
```
