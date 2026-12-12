# Professional Encoding — Clip Render Presets

> Single source of truth for clip v3 encoding numbers. Bitrate/resolution
> figures from YouTube's official page (read in Phase 1, 4 Dec 2026); the loudness
> target is a common-practice working target, NOT an official
> TikTok/IG spec (see below).
>
> Fact labels: `[tested]` = run/measured firsthand;
> `[from-repo]` = old claim, not retested;
> `[needs-verification]` = not yet confirmable.

## 1. Official YouTube targets (upload) `[tested]`

Source: https://support.google.com/youtube/answer/1722171?hl=en —
`last_verified: 2026-12-04` (RESEARCH-2026-12 §1.7 #4).

| Parameter | Value |
|---|---|
| Container | MP4, `-movflags +faststart` (moov up front — streaming starts immediately) |
| Video codec | H.264 High Profile, `yuv420p` |
| Resolution | 1080x1920 (9:16, Shorts max 1080p) |
| Video bitrate 1080p SDR | **8 Mbps @24–30 fps / 12 Mbps @48–60 fps** |
| Audio codec | AAC-LC, 48 kHz, stereo |
| Audio bitrate | **384 kbps** |
| Colorspace | consistent bt709 (`-colorspace bt709` + `-x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709`) |
| Loudness | -14 LUFS integrated, true peak ≤ -1 dBTP (working target — see §2) |

**Colorspace pitfall [tested]:** the CLI flags `-color_primaries` /
`-color_trc` are IGNORED by ffmpeg 8.1.2 (the stream stays `unknown` even when the flags
are given — tested on plain testsrc). What works for libx264 is
`-x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709`
(tested: `ffprobe` shows all three as `bt709`). `render_clip.sh` uses
that path when the encoder = libx264.

Organic TikTok/IG: NO official bitrate figures are published
`[needs-verification]` — the preset above is used for all platforms
because it is safe on YouTube (the strictest documented) and accepted by
TikTok/Reels.

## 2. Loudness — working target, not an official spec `[tested]`

-14 LUFS is YouTube's "preferred loudness level"; YouTube
turns down louder videos, it does not raise quiet ones.
TikTok/IG: NO public spec — all sources call it
"common practice". So: **-14 LUFS / TP ≤ -1 dBTP stays the repo
working target (common practice), NOT an official TikTok/IG spec.** Do not
write "official" in skills. (RESEARCH-2026-12 §1.7 #10.)

Run `scripts/loudnorm.sh` (two-pass EBU R128). Tested note
`[tested]` (Teh Pucuk clip 6 §7 + clip 7 §7, 8 Dec 2026 — proven via
pre-encode FLAC): the **AAC 192k codec raises true peak by ~+1,5 dB** after
loudnorm (not ~0,3 dB as previously estimated). Therefore **do NOT force
loudness through an ever-lower TP cap** — a low cap wrecks loudness
and worsens AAC ringing. For peaky mixes, **tame the source
transients first** (lower the volume of sharp-transient segments), then
loudnorm. Always use `alimiter=limit=-1.5dB:level=false` + `aresample=48000`
after loudnorm (see the example command in `../konten-com/SKILL.md` §4
Step 3).

## 3. `render_clip.sh` presets

`render_clip.sh --encoding {crf|bitrate} [--hwaccel {auto|none}]`
`[tested]`:

| `--encoding` | Video | Audio | Use when |
|---|---|---|---|
| `crf` (default) | CRF 18, preset `fast` (v3 optimization), `-profile:v high` | AAC 384k, 48 kHz | Default — per-frame visual quality is more stable; file size follows complexity |
| `bitrate` | `-b:v 8M` (fps ≤30) / `12M` (fps >30), `-maxrate` = bitrate, `-bufsize` = 2× bitrate | AAC 384k, 48 kHz | Controlled file size / bitrate needed (per the official YouTube figures in §1) |

Both always use: `-pix_fmt yuv420p`, `-movflags +faststart`,
bt709 colorspace flags (§1), and **NO seeking** (ASS is based on
time 0 — see [`pipeline-detail.md`](pipeline-detail.md) §5).

Usage example `[tested]`:

```bash
./render_clip.sh --input clip_trim.mp4 --layout v3-split \
  --face-crop 858:540:0:540 --ass clip.ass \
  --encoding bitrate --output clip_final.mp4
```

## 4. HWAccel — optional, with fallback `[tested]`

This VM is CPU-only (no GPU; `ffmpeg -hwaccels` is compile-in only).
`render_clip.sh --hwaccel auto` checks which encoders actually
exist (`ffmpeg -encoders`): if `h264_nvenc` / `h264_vaapi` /
`h264_qsv` is available, it is used; if not, it falls back to
`libx264` with a warning — the render does NOT fail just because
hwaccel is missing. Do not force hwaccel on a machine without a GPU.

## 5. Output verification `[tested]`

After rendering, check with `ffprobe` (1080x1920 resolution,
h264 + aac codecs, `pix_fmt yuv420p`, bt709 colorspace) + `loudnorm.sh`
(verify I ±2 LU, TP ≤ -1,0 dBTP) + `qa_check.py` before upload.
Measured video bitrate must approach the target (`bitrate` mode:
±15% of 8/12 Mbps on clips ≥10 sec; very short clips may
deviate due to header/container).
