# (p) Content-matched SFX (matched SFX) — sounds whose meaning fits the moment

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
>
> **Different from technique (o):** (o) = scene-CHANGE sound, (p) = moment-CONTENT sound.
> Both may exist in the same video — transition SFX at scene boundaries,
> moment SFX inside scenes.
>
> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` = old
> claim, not re-tested; `[needs-verification]` = not yet confirmable.

## Goal

SFX chosen because their MEANING fits the text/animation currently
on screen — not just transition sounds. SFX reinforce the
emotion/meaning of that moment.

## When to use

At key moments only — a large element appearing, a punchline, an
emotion change. Do NOT use on every word (it gets noisy and SFX
lose meaning).

## When NOT to use

- On every word — key moments only (large element appearing, punchline,
  emotion change). If everything sounds, nothing stands out.
- SFX with the wrong emotion (e.g. whoosh for a sad moment, ding for a
  scary moment) — wrong SFX are WORSE than no SFX.
- Two SFX stacked on one moment (error + pop together = noisy) — one
  moment = one SFX.
- SFX not locked to the event frame (late / too early) —
  frame-exact placement is required: check the moment's exact frame, one sound
  per event — see `teknik-o.md` § "Penempatan frame-exact (sfx-sync)".

## Required input

- List of key moments + each moment's emotion + element-appearance timestamps
  (from component timing constants, NOT from scene boundaries).
- SFX files (Freesound / Pixabay) or the ffmpeg synthesis below.

## Steps

### WHAT

SFX chosen because their MEANING fits the text/animation currently
on screen — not just transition sounds. SFX reinforce the
emotion/meaning of that moment. Real example (reviewer review, Gen Z v3 video):
when a giant skull appears with a glitch effect in the "EMOJI KETAWA
GEN Z" scene, add something like an **error sound** (computer error sound / horror
sting) — a "wrong" sound for a "wrong" moment. Reviewer: "tambahin
sound efek kayak sound error kalo ada teks atau animasi kayak gitu dengan
sound yang sesuai pasti mantap" — and the score rose 78 → toward 80 (see
`../SKILL.md` §8.1). This is NOT transition SFX — transitions are scene-change
sounds (technique (o)); this is moment-CONTENT sound.

### Moment → SFX mapping table (real examples from the Gen Z video + general)

| On-screen moment | SFX | Duration | Notes |
|---|---|---|---|
| Skull / glitch / scary moment | Error sting (two tones) / short horror sting | ~0,3 sec | Gen Z F2 example: skull appears → error sound. |
| "BOOMER!" (mockery) | Error buzz / record scratch / "bruh" (comedy) | ~0,3 sec | "Wrong" tone = the mockery lands. |
| Big number appears ("70%") | Pop / cash register / ding | ~0,15 sec | The number must "sound" as it appears. |
| "2X" / speed | Fast-forward whoosh / chipmunk | ~0,5 sec | Speeding sound = speeding feel. |
| Phone / telephone notification | Notification ding / short ringtone | ~0,3 sec | A sound viewers know from their own phone. |
| +999 / like | Heart pop / sparkle | ~0,2 sec | Light, sweet — no heavy thump. |
| Key text appears (pill) | Soft pop / typewriter tick | ~0,1 sec | One tick per pill, not per word. |
| "Wrong" moment / plot twist | Record scratch / sad trombone (womp) | ~0,25–0,6 sec | Scratch = "wait"; womp = "fail". |

### Volume — as subtle as transition SFX

~-18 to -12 dB below narration. Moment SFX reinforce, do NOT cover
narration.

### SFX sources

1. **Freesound** (freesound.org) — search "error", "horror sting",
   "record scratch", "cash register", "notification". Use direct file
   links.
2. **Pixabay sound effects** (pixabay.com/sound-effects) — free, no
   login. Note: Pixabay was once BLOCKED by Cloudflare 403 from the VM (while
   working on Gen Z v3) — if 403, use Freesound or synthesis.
3. **Fallback: ffmpeg synthesis** — commands below were TESTED
   through to rendering. Quality is enough for short moments; for a
   richer sound (e.g. a real Windows error), use a real SFX file.

Synthesis recipe status: [tested] — the three commands below run
4 Dec 2026 (ffmpeg 8.1.2, `lavfi` input); all rendered WAV correctly.

```bash
# error sound — two sequential sine tones: 660 Hz (0,15 sec) then 520 Hz (0,15 sec), total 0,3 sec
ffmpeg -y -f lavfi -i "sine=frequency=660:duration=0.15" -f lavfi -i "sine=frequency=520:duration=0.15" -filter_complex "[0:a]volume=0.5[a1];[1:a]adelay=150|150,volume=0.5[a2];[a1][a2]amix=inputs=2:normalize=0,afade=t=out:st=0.2:d=0.1" error.wav
# pop — 700 Hz sine burst + fast fade-out (0,12 sec) — same as technique (o)
ffmpeg -y -f lavfi -i "sine=frequency=700:duration=0.12" -af "afade=t=out:st=0.04:d=0.08,volume=0.5" pop.wav
# record scratch — short 0,25 sec noise burst, high bandpass + fast fade
ffmpeg -y -f lavfi -i "anoisesrc=color=white:duration=0.25" -af "bandpass=f=2500:width_type=h:width=800,afade=t=in:st=0:d=0.02,afade=t=out:st=0.15:d=0.1,volume=0.5" scratch.wav
```

### Mixing — same as technique (o), different timestamps

SFX are mixed post-render with `adelay` + `amix` + `loudnorm`. The difference:
moment SFX timestamps come from **component timing constants (when the element
appears)**, NOT from scene boundaries. Example: error sound at t=2,0 sec
(skull appears), scratch at t=3,5 sec.

Mixing recipe status: [tested] — pattern below run 4 Dec 2026
(ffmpeg 8.1.2) on a synthetic 3-sec clip with SFX at t=1,0 / 2,0 sec;
render succeeded, `volumedetect` max_volume -9,6 dB (no clipping).
The 2,0 / 3,5 sec timestamps in the example below are EXAMPLES (adjust
to element appearances in your video).

```bash
ffmpeg -y -i video-narasi.mp4 -i error.wav -i scratch.wav -filter_complex "[1:a]adelay=2000|2000,volume=0.25[e1];[2:a]adelay=3500|3500,volume=0.25[s1];[0:a][e1][s1]amix=inputs=3:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac out.mp4
```

- **Verification** [from-repo]: `silencedetect` on a test mix (silent base)
  proves EXACT placement — sound only at 2,00–2,30 sec (error,
  0,3 sec) and 3,50–3,75 sec (scratch, 0,25 sec), silence between.
  With narration present, `volumedetect` max_volume -9,2 dB = no
  clipping. Those numbers are from old repo testing, not repeated in
  this refactor. Run the same check on your own video: max_volume must be < 0 dB,
  narration stays clear.
- **Honest note:** on a silent-base test mix, `loudnorm` raises
  max_volume to -0,0 dB (normalization artifact on a near-silent
  file) — ALWAYS measure clipping on the final mix with narration, not
  on a silent test mix.

### Rules

- One moment = one SFX. Do not stack (error + pop together = noisy).
- Timing EXACTLY as the visual appears (same frame) — SFX late by
  0,2 sec feel wrong.
- SFX must match the moment's EMOTION. Wrong SFX (e.g. whoosh for a
  sad moment, ding for a scary moment) are WORSE than no SFX.
- Do not use SFX on EVERY word — key moments only (large element appearing,
  punchline, emotion change). If everything sounds, nothing
  stands out.
- Distinguish from transition SFX (o): (o) = scene-CHANGE sound, (p) = moment-
  CONTENT sound. Both may exist in the same video — transition SFX at scene
  boundaries, moment SFX inside scenes.
- For Whop campaigns (live audio): moment SFX allowed, PROVIDED live audio
  is not covered (same as techniques (n) + (o)).

### Remotion

CAN use `<Audio>` like technique (n) — but BETTER to
mix in ffmpeg after render (see above). Moment timestamps are already
certain from component timing constants, so ffmpeg mixing is direct.
[from-repo]

## Cost / effort

- Low — synthesize 3 SFX in one pass, post-render mixing in seconds;
  no need to re-render the video.

## Visual risks (audio risks)

- Moment SFX with the wrong emotion damage the moment worse than
  no SFX — test by watching without looking at the table (does the sound
  "feel right"?).
- Synthesized SFX (two-tone sine error) sound simple vs a real Windows
  error — for a final video's key moment, use a real SFX file if available.
- `loudnorm` on a silent test mix raises max_volume to ~0 dB (artifact) —
  don't panic; measure on the final mix with narration.

## Output & pass criteria

- One SFX per key moment, timing EXACTLY on the element-appearance frame,
  emotion matched, subtle volume, max_volume < 0 dB on the final mix.
- No SFX on every word; viewers can name each key moment's sound
  after watching once.

## Pitfalls

- Mixing moment SFX with scene-boundary timestamps (that's technique
  (o) territory) — moment timestamp = when the element appears inside the scene.

## Working versions

- ffmpeg 8.1.2 [tested] — synthesis of 3 SFX + mixing pattern (synthetic input,
  4 Dec 2026; max_volume -9,6 dB on test mix). Old `silencedetect` /
  `volumedetect` values (-9,2 dB) [from-repo].
- Remotion 4.0.548 [from-repo] — the `<Audio>` example above was not re-rendered
  in this refactor [needs-verification].

## References

- Parent: `../SKILL.md` §2 (principle 6), §3 (decision matrix), §8.1 (anecdote).
- Transition SFX (different from moment): `teknik-o.md`; general sound design:
  `teknik-n.md`.
- Catalog + ducking + clipping:
  `../../clip-production/transitions.md` § "Suara transisi (SFX)".
- Reference videos: Ref 1–4 (`../SKILL.md` §9).
