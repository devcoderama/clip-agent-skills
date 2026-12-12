# HyperFrames Composition Contract (clip pipeline adaptation)

Summary of the official HyperFrames render contract (skill `/hyperframes`,
`references/format.md` in the `heygen-com/hyperframes` repo) adapted
to vertical 1080x1920 segments. On conflict, the official contract wins
— but the numbers here are the ones tested in this pipeline.

## Project shape

- `index.html` = root composition: declares variables, mounts one scene
  per sub-composition from `compositions/`. Media + fonts in `assets/`.
- New project: `npx hyperframes init <dir> --resolution portrait
  --non-interactive --skip-skills` [needs-verification for flags beyond
  those tested in SKILL.md §5.1].
- Give host, scene root, and timeline key the SAME id. A host id that
  differs from its scene makes every render wait 45 seconds per scene
  then show a static frame.
- Style the scene root with `inset: 0`, don't hardcode pixels; canvas
  is `data-width` × `data-height`.
- Ids must be unique across the assembled page (prefix them,
  e.g. `#intro-title`). One scene's timeline can't reach elements
  outside its file.

## Most-used attributes

| Attribute | Meaning |
|---|---|
| `data-start`, `data-duration` | Seconds, local to the file declaring the element |
| `data-track-index` | Studio lane only (see Lanes); draw order = CSS `z-index` |
| `data-track-kind` | `graphics` or `captions` on the scene host (video/audio from their tags) |
| `data-composition-src`, `data-variable-values` | Mount a scene file; per-mount variable values (JSON object) |
| `data-media-start` | Offset into source media (trim) |
| `data-playback-rate` | Constant speed, 0,1–10 |
| `data-has-audio="true"` | `<video>` keeps its sound; a timed `<video>` without this or `muted` = lint failure |
| `data-volume`, `data-fade-in`, `data-fade-out` | Gain (1 = 0 dB, max 3,98 = +12 dB) + edge fades |
| `data-hidden` | Hidden in preview and render; can be restored |
| `data-no-timeline` | On a still composition root: no timeline to wait for |

## Lanes

`data-track-index` doesn't change the render; it's how edits read in Studio.
Clips that never overlap share one lane:

- Sequential scenes and full-frame parts: one lane.
- Overlays, cards, and captions over a scene: next lane; one more
  only if two overlays overlap.
- Each sound effect: one lane; music: its own lane; voice: its own lane.
- A new clip goes in the lowest same-kind lane that doesn't overlap —
  don't create a new lane for every clip.

## Variables

- Declare an array of `{id, type, label, default}`: video variables in
  the `<html>` of `index.html`, scene/block variables in the `<html>` (or root
  element) of their file. Types: `string`, `number`, `color`, `boolean`, `enum`.
- Bind without script: `data-var-text="id"`, `data-var-src="id"`,
  `var(--id)` in CSS; for logic, `window.__hyperframes.getVariables()`
  once at init.
- Values are objects keyed by id. Host `data-variable-values` sets
  one mount; the Studio Variables panel and batch render only set
  root variables — so to vary one block, change its host values.
  Variables can't change the root `data-duration`.

## Fonts

- Built-in (resolve by name): Inter, Montserrat, Outfit, Nunito, Oswald,
  League Gothic, Archivo Black, Space Mono, IBM Plex Mono, JetBrains Mono,
  EB Garamond, Playfair Display, Source Code Pro, Noto Sans JP, Roboto,
  Open Sans, Lato, Poppins. Common system fonts (Helvetica, Arial, Times,
  Menlo, etc.) are swapped to the nearest from this list.
- The bundle only contains Latin text in a few weights per family (Inter:
  400, 700, 900). Other families need `@font-face` to files in `assets/fonts/`.
  This example uses Arial (swapped to the nearest built-in family at render)
  to avoid external font dependencies.

## Timing and timelines

- Clips show on `[start, start + duration)`: an end state landing
  exactly at the end is never rendered.
- Only the root composition timeline is paused; nested timelines inside
  it aren't. Never `tl.play()`.
- The scene clock starts from 0 at its host's `data-start`; media `data-start`
  is local to its composition. `<video>`/`<audio>` without `data-duration`
  play their full length; `<img>` without duration lasts 3 seconds.
- Host `data-duration` slot = scene slot: a shorter scene timeline
  holds its last frame; a slot shorter than the video goes blank when it
  ends.
- `data-start="intro + 0.5"` starts after `intro` ends (spaces mandatory).
  Typos / missing ids / cycles silently become 0 — snapshot anything timed
  this way.
- A clip nested inside another timed element counts `data-start`
  from the composition, not from that element, and only shows while that
  element shows.
- `npx hyperframes timeline --json` [needs-verification] lists each clip
  by kind with `absStart`, `absEnd`, `file`, `src`, `playbackRate`,
  `nested`, `host`, `durationSource` — read that instead of opening every file.

## Vertical safe zone (tested in the burn-title example)

- Key text inside the 80% title-safe box; content inside 90%
  action-safe. Studio draws its guides — don't add your own lines.
- Measured example results (1080x1920, `hyperframes check`):
  - Title "BURN" 220 px passes; 240 px + letter-spacing 6 px hits the right
    edge (YouTube Shorts).
  - Subtitle "24 BASSOONS" 56 px + letter-spacing 10 px hits the right edge
    (TikTok); passes at 52 px + letter-spacing 4 px.
  - Lower third at `y≈1242–1437` (bottom margin 480 px) STILL hits the
    bottom edge (TikTok, Reels, Shorts); passes after rising to `y≈1010–1220`
    (bottom margin 700 px). Text at `x=60` hits the left edge (TikTok, Reels);
    passes at `x=134`.
- `letter-spacing` widens the text box to the right (including the space
  after the last glyph) — shrink spacing before shrinking the font.

## Layout audit opt-outs

`check` measures boxes at sample times; `overflow: hidden` doesn't
silence findings. Use the narrowest opt-out:

| Attribute | Silences |
|---|---|
| `data-layout-allow-overflow` | Overflow on the element + all descendants, including clipped-text checks — put it on the smallest decorative wrapper |
| `data-layout-bleed="true"` | One intentional main-text crop |
| `data-layout-allow-overlap` | Intentional text layering, on that block only (not inherited) |
| `data-layout-allow-occlusion` | An element that deliberately covers text |
| `data-layout-allow-caption-zone` | Intentional copy in the caption band |
| `data-layout-ignore` | Decorative element that is never audited |

## Most common lint errors

| Rule | Fix |
|---|---|
| `video_missing_muted` | Give the timed `<video>` `data-has-audio="true"` or `muted` |
| `gsap_css_transform_conflict` | Set initial state inside the tween (`gsap.fromTo`), not CSS `transform` |
| `gsap_animates_clip_element` | Animate `.clip` children, or its `opacity` |
| `video_nested_in_timed_element` | Time the `<video>`; wrapper stays untimed |
| `media_missing_id`, `media_crossorigin_breaks_preview` | Give each `<audio>` an `id`; remove `crossorigin` |
| `gsap_timeline_registered_before_async_build` | Register the timeline at the end of the async callback |
| `standalone_composition_wrapped_in_template` | Only scene files use `<template>` |
| `subcomposition_root_styled_by_class` | Style the scene root as `#root` |
| `subcomposition_blanks_before_host` | Make the scene slot cover the time it must show |
| `clip_ends_past_root_duration` | Raise the root `data-duration` |
| `sweep_static` | Video 3 s+ with no visual change: spread motion, or mark the still composition `data-no-timeline` |
| `missing_data_no_timeline` | Root/host without timeline: add `data-no-timeline`, or every render waits 45 s |
| `nested_structure_needs_subcomposition` | `.clip` element containing nested `<div>` — move it to a `compositions/` sub-composition (warning; accepted for the single-file example) |
