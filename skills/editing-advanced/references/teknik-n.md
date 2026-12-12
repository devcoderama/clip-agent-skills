# (n) Sound design — whoosh / riser / hit at every change

> Parent: [`../SKILL.md`](../SKILL.md) (principles, decision matrix, index).
> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` = old claim,
> not retested; `[needs-verification]` = not yet confirmable.

## Purpose

Every major visual change gets a short SFX: whoosh (slide), riser (rising,
before the punchline), hit/impact (at the punchline). Without SFX, fast cuts
feel "dry" and harsh.

## When to use

At every transition, every giant-text appearance, every takeover, every big
number.

## When NOT to use

- SFX covering narration or campaign live audio — SFX ALWAYS below the main
  audio (target ~-18 to -12 dB below narration; volume 0.2–0.3 in
  ffmpeg, 0.25–0.35 in Remotion).
- SFX on every word (not every major change) — that is technique (p)
  territory, limited to key moments only; SFX on all words = noisy.

## Required input

- List of major change points + timestamps (scene boundaries / giant-text
  appearances / takeovers).
- SFX files (Pixabay / Freesound) or ffmpeg synthesis (technique (o)).

## Steps

### WHAT

Every major visual change gets a short SFX: whoosh (slide), riser (rising,
before the punchline), hit/impact (at the punchline).

### EXAMPLE (from reference videos)

All 4 reference videos use SFX at cut points — without SFX, fast cuts feel
"dry" and harsh.

### Full detail (table + mixing)

SFX-per-transition table + `amix`/`adelay` recipes: see
`../../clip-production/transitions.md` § "Suara transisi (SFX)" — that is the
catalog + mixing (single source of truth for mixing recipes; this file does
not duplicate it). The same rules apply here: SFX only at transition points
(0,2 sec), volume below the main audio. For Whop campaigns (live audio):
SFX allowed, AS LONG AS the live audio is not covered.

SFX synthesis commands (whoosh/pop/swoosh/thump/riser) + a full post-render
mixing example are in [`teknik-o.md`](teknik-o.md) — use that file when you
need to make your own SFX without external files.

### Remotion

SFX as `<Audio src={staticFile("whoosh.mp3")}
startFrom={transitionFrame} volume={0.35} />`. [from-repo]

## Cost / effort

- Low if SFX files already exist (one `<Audio>` / one `adelay` per point).
- Medium if SFX must be synthesized (see technique (o) — 5 commands, run
  once, reuse).

## Visual risks (audio risks)

- SFX louder than narration → viewers miss the key word; lower the SFX,
  do not raise the narration.
- Same SFX for every kind of change → viewers feel repetition; one SFX type
  per transition type (see technique (o)).
- SFX 0,2 seconds late vs the visual → feels wrong; timing EXACTLY at the
  change point.

## Output & pass criteria

- Every major visual change has SFX; narration stays clear at every point;
  `volumedetect` max_volume < 0 dB (no clipping).
- SFX does not cover live audio (Whop campaigns).

## Pitfalls

- Adding SFX but forgetting to check clipping — always measure
  `volumedetect` on the final mix with narration (not on a silent test mix;
  see the technique (p) note).

## Working versions

- ffmpeg 8.1.2 [tested] — SFX synthesis + mixing tested via technique (o)
  (synthetic input, 4 Dec 2026; see `teknik-o.md`).
- Remotion 4.0.548 [from-repo] — the `<Audio>` example above was not
  re-rendered in this refactor [needs-verification].

## References

- Parent: `../SKILL.md` §2 (principle 6), §3 (decision matrix).
- SFX catalog + mixing: `../../clip-production/transitions.md`
  § "Suara transisi (SFX)".
- Full synthesis + mixing: `teknik-o.md`; moment SFX: `teknik-p.md`.
- Reference videos: Ref 1–4 (`../SKILL.md` §9).
