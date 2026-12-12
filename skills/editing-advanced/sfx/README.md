# SFX kit — editing-advanced

> ffmpeg synthesis + safe-license asset list + mixing/ducking rules.
> `last_verified: 2026-12-04`. The single source of truth for mixing
> + ducking recipes is `../../clip-production/transitions.md` § "Suara
> transisi (SFX)" and § "Mixing: SFX di bawah dialog (ducking)" — this file
> does NOT duplicate those recipes, it only summarizes the rules + provides
> the SFX files.

## 1. Kit contents

| SFX | Duration | Use when | Source |
|---|---|---|---|
| `whoosh` | 0,5 sec | Whip pan / slide transition (most common) | Synthesis `synth_sfx.sh` [tested] |
| `swoosh` | 0,8 sec | Soft transition (blur crossfade) | Synthesis [tested] |
| `pop` | 0,12 sec | Punch / big number appears | Synthesis [tested] |
| `thump` | 0,25 sec | Dip / fade to black; punchline impact | Synthesis [tested] |
| `hit` | 0,25 sec | Punchline impact (technique (n)) — role name in style presets; sound = `thump.wav` file (not a new file) | Synthesis `thump.wav` [tested] |
| `riser` | 0,6 sec | 0,6 sec BEFORE the punchline (builds tension) | Synthesis [tested] |
| `ding` | 0,3 sec | New fact / notification appears | Synthesis [tested] |
| `error-sting` | 0,35 sec | Scary / mocking / glitch moment (technique (p)) | Synthesis [tested] |

Generate all of them with (ffmpeg 8.1.2):

```bash
./synth_sfx.sh ./kit   # [tested] — 7/7 files PASSED verification 4 Dec 2026 (duration ±0,05 sec, peak < 0 dB)
```

Script verification (4 Dec 2026): whoosh 0,50 sec / -19,5 dB; pop
0,12 sec / -24,1 dB; swoosh 0,80 sec / -18,6 dB; thump 0,25 sec /
-22,5 dB; riser 0,60 sec / -9,1 dB; ding 0,30 sec / -25,0 dB;
error-sting 0,35 sec / -0,9 dB. All peaks < 0 dB.

## 2. Safe-license assets (if synthesis is not enough)

Only these three sources (RESEARCH-2026-12 §5.2): **Pixabay** (Content
License — commercial OK, no attribution, no reselling
as-is), **Mixkit** (Free License — commercial OK, no attribution,
no standalone re-upload / Content ID registration),
**Freesound-CC0 only** (CC0 — no attribution; DO NOT use CC BY-NC /
Sampling+ for monetized content). Per-role file list + license
metadata: `assets.yaml`. Hard rules:

- Check the license PER FILE before use; save the file page URL +
  sha256 in `assets.yaml` when downloading (entries there stay
  [needs-verification] until the file is downloaded + verified).
- Save the Pixabay License Certificate in case of a Content ID claim
  (some tracks are registered in Content ID).
- Music bed: YouTube Audio Library (YouTube videos) / Pixabay Music
  (cross-post) — DO NOT attach commercial songs from external editors.

## 3. Mixing + ducking rules [tested]

Summary rules (full recipes + traps in `transitions.md`):

1. **SFX ALWAYS under the main audio:** volume 0,2-0,3 per SFX in
   ffmpeg (0,25-0,35 in Remotion); target SFX -18 to -12 dB under
   narration. If SFX sound louder than narration, lower the SFX.
2. **One SFX type per transition type**, consistent across the whole video.
3. **Matched SFX (technique (p)):** one key moment = one SFX, exactly at
   the element's appearance frame; DO NOT put one on every word; SFX emotion must fit
   (whoosh for a sad moment / ding for a scary moment = worse
   than no SFX).
4. **Dialog ducking (short SFX):** deterministic volume envelope
   (`volume='if(between(t,a,b),0.35,1)'`) — NOT `sidechaincompress`
   (reacts slowly: 0,2-0,3 sec SFX barely get ducked
   [tested]). `sidechaincompress` only for long background music.
5. **Post-render mixing:** `adelay` + `amix` + `loudnorm` (I=-16,
   TP=-1,5) on the FINISHED video; `-c:v copy` (video not
   re-encoded). If SFX are wrong, redo only the mixing (seconds),
   not a re-render (minutes).
6. **Final verification:** `volumedetect` on the mix result — peak
   (`max_volume`) MUST be < 0 dB; dialog stays clear. DO NOT use
   `volumedetect` + `-ss`/`-to` to measure ducking (misleading
   numbers [tested]) — decode to PCM + compute RMS per window.

Kit mixing evidence [tested 4 Dec 2026]: 6 sec synthetic clip
(testsrc 320x180 + sine 440 Hz as "narasi") + whoosh at t=2,0 +
pop at t=4,0 + error-sting at t=5,0 (each volume 0,25) +
`loudnorm` I=-16/TP=-1,5: output duration 6,1 sec, mean_volume -15,1 dB,
**max_volume -3,9 dB (< 0 dB)**, narration still audible. The exact command
is in `teknik-o.md` § "Mencampur" (same `adelay` + `amix` +
`loudnorm` pattern).

## 4. Limitations

- Synthesized whoosh has NO real frequency sweep (ffmpeg bandpass
  does not accept a sweep) — for a "sweeping" whoosh, use a real file
  from Pixabay/Mixkit (see `assets.yaml`).
- Piper `id_ID-news_tts` is NON-COMMERCIAL — do not use it for narration
  in monetized content; use ElevenLabs / Google Cloud TTS (RESEARCH §5.1).
- This SFX kit contains NO downloaded audio files — only synthesis +
  an asset list. Downloaded files are recorded in `assets.yaml` + stored outside
  the repo (do not commit licensed audio files without metadata).
