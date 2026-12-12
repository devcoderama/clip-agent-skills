# (o) Transition SFX — sound effect at EVERY scene change

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
>
> **Boundary with `transitions.md`:** this file = WHEN to use + emotion +
> mapping table + synthesis + post-render mixing. Transition catalog +
> ducking + clipping checks are in
> [`../../clip-production/transitions.md`](../../clip-production/transitions.md)
> § "Suara transisi (SFX)" — do not duplicate mixing recipes in two places.
>
> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` = old claim,
> not re-tested; `[needs-verification]` = not yet certain.

## Purpose

Every scene change/transition gets a sound effect matching its transition
type. Not decoration — SFX is what makes fast cuts feel "smooth" and
intentional, not rough. Reviewer review confirms:
"setiap ganti transisi di kasih sound efek lebih bagus tuh" — and video
scores rose after SFX were added (see `../SKILL.md` §8.1).

## When to use

At EVERY transition — not just some. 8 scenes means 7 transitions, meaning
7 SFX. Silent transitions feel "dry" (principle §1.6 in `../SKILL.md` §2).

## When NOT to use

- Transitions that must be silent (intentional dramatic pause) — SFX there
  ruins the silence.
- SFX covering campaign live audio — SFX allowed, AS LONG AS live audio is
  not covered (same as technique (n)).
- Two different SFX for consecutive transitions of the same type —
  consistency matters more than variety (one SFX type per transition type).

## Required inputs

- Transition list + types + scene-boundary timestamps.
- SFX files (Pixabay / Freesound) or ffmpeg synthesis below.

## Steps

### WHAT

Every scene change/transition gets a sound effect matching its transition
type. Not decoration — SFX is what makes fast cuts feel "smooth" and
intentional, not rough.

### Mapping table (one SFX type per transition type, consistent across the video)

| Transition | SFX | Duration | Notes |
|---|---|---|---|
| Whip pan / slide | Whoosh (rising hiss) | ~0,5 s | Most common — use on most transitions. |
| Punch / circle / iris | Pop (short burst) | ~0,12 s | Sharp, exactly at the cut point. |
| Blur crossfade | Swoosh (soft, long hiss) | ~0,8 s | Smoother than whoosh — suits soft transitions. |
| Dip / fade to black | Soft thump (low hum) | ~0,25 s | Do not use whoosh on fades — too harsh for quiet moments. |
| Before punchline | Riser (rising tone) | ~0,6 s | Builds tension 0,6 s before the punchline. |
| At punchline | Hit / thump | ~0,25 s | Impact point — together with flash/big number. |

### Volume — subtle, under narration

SFX emphasizes transitions, NOT covers narration. Target: SFX ~-18 to
-12 dB BELOW narration level. In ffmpeg: `volume=0.2–0.3` per SFX (in the
mixing example below). In Remotion: `volume={0.25–0.35}`. If SFX sounds
louder than narration, lower it — do not raise narration.

### SFX sources

1. **Pixabay sound effects** (pixabay.com/sound-effects) — free, no login,
   direct CDN links — download via curl. Search "whoosh", "pop",
   "swoosh", "thump", "riser".
2. **Freesound** (freesound.org) — free, use direct file links.
3. **Fallback: synthesize with ffmpeg** — if no SFX files, make your own
   (commands below; quality is enough for transitions; for a whoosh with a
   real frequency sweep, use a real SFX file (ffmpeg `bandpass` / `lowpass`
   filters do NOT accept frequency sweeps — `t` is not a valid variable in
   the `f` option)).

Synthesis recipe status: [tested] — all five commands below were run
4 Dec 2026 (ffmpeg 8.1.2, `lavfi` input); all rendered WAV correctly.

```bash
# whoosh — noise + fixed bandpass + fade in/out (0,5 s)
ffmpeg -y -f lavfi -i "anoisesrc=color=white:duration=0.5" -af "bandpass=f=1200:width_type=h:width=300,afade=t=in:st=0:d=0.08,afade=t=out:st=0.3:d=0.2,volume=0.4" whoosh.wav
# pop — short sine burst + fast fade out (0,12 s)
ffmpeg -y -f lavfi -i "sine=frequency=700:duration=0.12" -af "afade=t=out:st=0.04:d=0.08,volume=0.5" pop.wav
# swoosh — noise + low bandpass, longer + softer (0,8 s)
ffmpeg -y -f lavfi -i "anoisesrc=color=white:duration=0.8" -af "bandpass=f=900:width_type=h:width=400,afade=t=in:st=0:d=0.2,afade=t=out:st=0.5:d=0.3,volume=0.3" swoosh.wav
# thump — low sine 120 Hz + fade (0,25 s)
ffmpeg -y -f lavfi -i "sine=frequency=120:duration=0.25" -af "afade=t=in:st=0:d=0.02,afade=t=out:st=0.12:d=0.13,volume=0.6" thump.wav
# riser — rising chirp (frequency 300 Hz → ~2700 Hz) via aevalsrc (0,6 s)
ffmpeg -y -f lavfi -i "aevalsrc=sin(2*PI*(300*t+2000*t*t)):s=48000:d=0.6" -af "afade=t=in:st=0:d=0.1,afade=t=out:st=0.35:d=0.25,volume=0.35" riser.wav
```

### Mixing — post-render, WITHOUT re-rendering video

SFX are mixed into the FINISHED video (narration + picture already final)
with `adelay` (placing each SFX at a scene-boundary timestamp) + `amix` +
`loudnorm`. If SFX are wrong/off, just redo this mixing (seconds) — no
video re-render needed (minutes). Example: transitions at t=5,0 / 12,3 /
20,1 s.

Mixing recipe status: [tested] — the `adelay` + `amix` + `loudnorm` pattern
below was run 4 Dec 2026 (ffmpeg 8.1.2) on a 3-second synthetic clip with
SFX at t=1,0 / 2,0 / 2,5 s; output duration intact, render succeeded.
Timestamps 5,0 / 12,3 / 20,1 s in the example below are EXAMPLES (adjust
to your own video's scene boundaries).

```bash
ffmpeg -y -i video-narasi.mp4 -i whoosh.wav -i pop.wav -i swoosh.wav -filter_complex "[1:a]adelay=5000|5000,volume=0.25[w1];[2:a]adelay=12300|12300,volume=0.25[p1];[3:a]adelay=20100|20100,volume=0.25[w2];[0:a][w1][p1][w2]amix=inputs=4:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac out.mp4
```

- `adelay` in milliseconds, one value per channel separated by `|` (stereo →
  `5000|5000`, mono → `5000`). ffmpeg handles sample-rate / mono-stereo
  differences automatically.
- `-c:v copy` = video NOT re-encoded (fast, no quality loss). `loudnorm`
  normalizes the final result and prevents clipping.
- **Verification** [from-repo]: `silencedetect` on the mixing result proves
  SFX exactly at the timestamps (sound only at 5,0 / 12,3 / 20,1 s, silent
  between); `volumedetect` max_volume -10,2 dB = no clipping. Those numbers
  are from old repo testing, not repeated in this refactor. Run the same
  checks on your own video: `volumedetect` max_volume must be < 0 dB, and
  narration must stay clear at every point.

### Frame-exact placement (sfx-sync) `[needs-verification]`

Late, too-loud, or stacked SFX are the most common defect in AI-agent-edited
video — agents are great at motion graphics but their SFX often do not stick
to the picture (Reel @dikawbo, Dec 2026: `sfx-sync` pattern). Explicit rules:

1. **Log every event first** — title appears, button clicked, number
   appears, scene changes — before placing any sound.
2. **Check the exact frame** — SFX placed EXACTLY at that event's frame
   (not "around" its second). One transition/event = **1 sound**; do not
   stack two SFX on one moment (see also technique (p): one moment = one
   SFX).
3. **Right volume** — under narration (target §Volume above); too-loud SFX
   covering narration = fail.
4. **Verify audible + no double-mix** — listen to the final result: each SFX
   must be clearly audible at its frame and there must NOT be two identical
   SFX stacked (double-mix). For whoosh, verify with a difference signal as
   in `../clip-production/SKILL.md` Step 6: SFX only at its timestamp,
   silent between.

Additional SFX source: `openverse-audio` (Openverse API — real openly
licensed SFX; obey that skill's §3 license rules for monetized projects)
or ffmpeg synthesis above.

### Rules

- SFX at EVERY transition (not just some). One SFX type per transition
  type — do not randomize (whip always whoosh, punch always pop).
- Do not use the same SFX twice in a row for different transition types —
  viewers feel the repetition.
- For Whop campaigns (live audio): SFX allowed, AS LONG AS live audio is
  not covered (same as technique (n)).

### Remotion

CAN use `<Audio>` like technique (n) — but BETTER to mix in ffmpeg after
render (see above). If SFX are final before render and will not change,
`<Audio>` in Remotion is allowed. [from-repo]

## Cost / effort

- Low — synthesize 5 SFX in one run (±1 minute), post-render mixing takes
  seconds per attempt; no video re-render needed.

## Visual risks (audio risks)

- Synthesized SFX sound "thin" vs real SFX files (especially whoosh without
  frequency sweep) — for final videos, use real SFX files when available.
- `loudnorm` on a near-silent test mix raises max_volume to ~0 dB
  (normalization artifact) — ALWAYS measure clipping on the final mix with
  narration, not on a silent test mix (see technique (p)).
- SFX late from the cut point → transition feels "dry" again.

## Output & pass criteria

- SFX at every transition, type consistent per transition type, subtle volume.
- `volumedetect` max_volume < 0 dB on the final mix; narration clear at
  every point; output duration = video duration (not stretched by SFX audio).

## Pitfalls

- Mixing SFX BEFORE the video is final (inside the Remotion render) — if SFX
  are wrong, the video must re-render (minutes). Mix post-render in ffmpeg.

## Working versions

- ffmpeg 8.1.2 [tested] — synthesis of 5 SFX + mixing pattern (synthetic
  input, 4 Dec 2026). Old `silencedetect`/`volumedetect` values (-10,2 dB)
  [from-repo].
- Remotion 4.0.548 [from-repo] — `<Audio>` example above not re-rendered in
  this refactor [needs-verification].

## References

- Parent: `../SKILL.md` §2 (principle 6), §3 (decision matrix), §8.1 (anecdote).
- Catalog + ducking + clipping:
  `../../clip-production/transitions.md` § "Suara transisi (SFX)".
- Moment SFX (different from transitions): `teknik-p.md`.
- Reference videos: Ref 1–4 (`../SKILL.md` §9).
