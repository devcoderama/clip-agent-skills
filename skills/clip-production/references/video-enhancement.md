# Enhancing Video Without Enlarging the File — CPU ffmpeg Presets

> Research 12 Dec 2026 (DeepSeek worker + lead researcher render tests
> on this VM, ffmpeg 8.1.2). Context: CPU-only render without GPU,
> Shorts output 1080x1920, campaign sources often blurry/heavily
> compressed, YouTube re-encodes every upload. Enhancement is
> production hygiene, NOT a reach strategy — stuck clips do not heal
> by being sharper (see `fyp-strategy/references/youtube-algorithm.md`).
>
> Fact labels: `[tested]` = run/measured firsthand 12 Dec 2026;
> `[needs-verification]` = not yet tested.

## 1. Filter chain order (sharpen always last)

```text
deblock → denoise (hqdn3d) → deband → scale lanczos → cas/unsharp
```

Sharpening before denoise amplifies noise; scaling before denoise
enlarges artifacts. Safe parameters:

| Filter | Parameter | Notes |
|---|---|---|
| `cas` | `cas=0.3` to `cas=0.5` | Default. Contrast-adaptive, rarely halos |
| `unsharp` | `unsharp=5:5:0.8:5:5:0.0` | cas alternative, luma only; >1.2 = text-edge halo. Never cas+unsharp together |
| `hqdn3d` | `hqdn3d=1.5:1.5:6:6` | Light denoise; temporal >8 = plastic face |
| `deband` | `deband=range=16:1thr=0.02:2thr=0.02:3thr=0.02` | Positional syntax `deband=1:64:16:16` is WRONG (1thr max 0.5) `[tested]` — use parameter names |
| `deblock` | `deblock=filter=weak:block=4` | Block artifacts in ≤720p sources |
| scale | `scale=1080:1920:flags=lanczos` | Do not use bicubic for text/captions |
| `nlmeans` | — | Prohibited for daily production: far slower on CPU |

## 2. Presets by source condition

Classify the source BEFORE rendering. All presets: `yuv420p`,
x264 profile high, AAC audio (loudness -14 LUFS handled by a separate
loudnorm stage; do not touch it here). Burn ASS captions
AFTER the enhancement chain (sharpen must not touch karaoke
text — halo on letter edges).

**(a) Clean HD source (≥1080p, no artifacts)** — default `[needs-verification]` on real campaign sources:

```bash
ffmpeg -i in.mp4 -vf "scale=1080:1920:flags=lanczos,cas=0.3,format=yuv420p" \
  -c:v libx264 -crf 19 -preset medium -profile:v high -c:a aac -b:a 192k out.mp4
```

**(b) Lightly blurry (720p, soft, no blocks)** `[tested]` runs in the §2 test, `[needs-verification]` on real 720p sources:

```bash
ffmpeg -i in.mp4 -vf "hqdn3d=1.5:1.5:6:6,scale=1080:1920:flags=lanczos,cas=0.5,format=yuv420p" \
  -c:v libx264 -crf 19 -preset medium -profile:v high -c:a aac -b:a 192k out.mp4
```

**(c) Heavily blurry / block artifacts (≤720p download)** `[tested]` runs in the §2 test, `[needs-verification]` on real damaged sources:

```bash
ffmpeg -i in.mp4 -vf "deblock=filter=weak:block=4,hqdn3d=2:2:6:6,deband=range=16:1thr=0.02:2thr=0.02:3thr=0.02,scale=1080:1920:flags=lanczos,cas=0.4,format=yuv420p" \
  -c:v libx264 -crf 18 -preset medium -profile:v high -c:a aac -b:a 192k out.mp4
```

**Source <480p or blocks covering the face: reject the source.** Find
another source / recycle with a different edit; sharpening only amplifies
damage. `[needs-verification]` this threshold is a production heuristic.

### Test evidence `[tested]` 12 Dec 2026

A 5-second slice of a finished Karomah clip (1080x1920, with
burned captions — hardest case because text gets sharpened too):

| Render | 5 sec size | vs plain | Render time |
|---|---|---|---|
| Plain (scale lanczos, CRF 19, preset slow) | 3,92 MB | — | — |
| Preset (b) CRF 19 slow | 4,61 MB | +18% | 44 sec |
| Preset (c) CRF 18 slow | 6,52 MB | +66% | 61 sec |

Lessons: (1) enhancement is NOT free in size — on an already-HD
source, presets (b)/(c) enlarge the file with no benefit; use per
source classification, default (a). (2) `preset slow` on this VM
is ±9–12 sec render per second of video — for 10 clips/day use
`preset medium` (nearly same quality at the same CRF, far
faster); `slow` only for hero clips. `[needs-verification]` medium
vs slow difference on real campaign material.

## 3. Encoding for upload

- **x264 CRF 18–20** upload sweet spot. Higher CRF (small file)
  = source artifacts worsened by YouTube re-encode; CRF <18
  enlarges the file with no visible benefit after re-encode.
- **x265/AV1 rejected for daily production:** YouTube accepts them,
  but re-encoding erases the advantage and CPU encode is far
  slower.
- **2-pass rejected:** only for exact size targets. CRF wins
  for upload.
- Explicit bitrate not needed; CRF 19 at 1080x1920 talking-head/
  product typically 4–10 Mbps.

## 4. AI upscaler — not feasible on a CPU-only VM

Real-ESRGAN/waifu2x/SwinIR on CPU: seconds per frame. A 30-second clip
@30fps = 900 frames = tens of minutes to hours per clip.
`realesr-ncnn-vulkan` needs Vulkan/GPU, absent on this VM.
**Prohibited in the daily pipeline** (10 clips/day). At most 1–2 hero
clips/week if the owner decides, with time recorded.
Lanczos + §1 chain + 1440p experiment (§5) gives most of the
benefit at low cost.

## 5. 1440x2560 upload experiment (not yet default)

Consistent folklore: 1440p+ sources get a higher encode bitrate
/ VP9 from YouTube. No official 2026 document
guarantees it `[needs-verification]`. Real cost: file ~1,5–2x,
upload ~2x longer. Test before adopting: same campaign channel,
alternate 1080x1920 vs 1440x2560 (scale lanczos, CRF 19), check
published codec/bitrate (Stats for nerds) + APV 48 hours.
Do not make it default from folklore.

## 6. Mandatory QA before upload

Freeze-frame compare before/after at 3 points: karaoke text
edges (halo → lower cas), face (plastic/wax → lower
hqdn3d), sky/product gradient (banding → deband must
remove it, not add noise). Residual blocks in dark areas
after preset (c) = source fails (§2).

**Never delete + re-upload a published clip just
because the new version is sharper** — spam risk + throws away retention
data. The sharp version is only for the next clip or a truly
different recycled edit.
