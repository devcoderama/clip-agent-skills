# Music bed — choosing a track that is safe to use

> Supplement to SKILL.md §7. Full ducking + mixing rules are in the
> `remotion-shorts` skill §8 and the `editing-advanced` skill
> (`sfx/README.md` §3) — this file does NOT duplicate that recipe, only
> the track-selection rules.

## 1. Bed track requirements

1. **License:** CC0 first; if none fits, CC-BY + written attribution
   in the video description. Reject NC and ND (see
   `references/licenses.md`).
2. **Duration:** ≥ video duration (Shorts are usually ≤ 60 sec). If the
   track is shorter, loop it with a crossfade — don't repeat it raw
   with a silent gap.
3. **Character:** bed = background, not the lead. Pick a track with no
   prominent vocals and no extreme dynamics change in the middle (a
   sudden drop will drown the narration).
4. **Check the source page** (`foreign_landing_url`) before using it —
   the license on the source page is what applies, not only what the
   API returned.

## 2. Levels — working figures (not platform specs)

- Music bed **-18 to -24 dB below the narration** (ducking).
- Final video loudness target: **-14 LUFS, true peak ≤ -1 dBTP** as a
  working target [needs-verification — working target, not an official
  platform spec].
- Ducking = deterministic volume envelope (`duck_music.py` script in
  the `remotion-shorts` skill), NOT `sidechaincompress` — sidechain
  reacts too slowly for dialogue [from-repo].
- Don't put music over the first 3 seconds of the hook if it hurts
  hook readability — the hook must work without sound.

## 3. If no track on Openverse fits

Fallback order (don't jump to commercial songs):

1. Change keywords (synonyms §3 `references/queries.md`) or loosen
   `license=cc0` → `license_type=commercial` (BY + attribution).
2. YouTube Audio Library / Pixabay Music — check the license per file,
   attribute if required.
3. The `synth_fallback` SFX is still available for SFX (not for a
   music bed).
4. If still nothing: a video with no music bed is safer than a bed
   with a dubious license.
