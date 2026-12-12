# Style preset schema — editing-advanced v3

> Used by `clipkit.py --style <nama>` (Wave C, clipkit) to pick
> techniques + captions + pacing + SFX from the content type, without guessing.
> `last_verified: 2026-12-04`. Repo rules still apply: max 2-3 techniques
> per video, campaign/platform policy wins (see `../../references/policies.md`).

## Schema (all fields required unless marked optional)

| Field | Type | Rules |
|---|---|---|
| `name` | string | File name = preset name (e.g. `podcast-clean.yaml` -> `podcast-clean`). |
| `version` | integer | Starts at 1; bump on every change that alters render output. |
| `description` | string | One sentence: what content + the intended feel. |
| `content_type` | string | Content type: `podcast`, `gaming`, `fakta-listicle`, `musik-perform`, `storytelling`. |
| `techniques` | list of 2-3 items | Technique IDs (a)-(p) + `name` + `when` (when used). MUST be 2-3, from ONE row of the SKILL.md §3 matrix — do not mix rows. |
| `caption.style` | enum | `karaoke` (word-by-word, color change only) / `pill` / `dynamic` (moving position) / `minimal` (keywords only). |
| `caption.font` | string | Main caption font. Repo default: Montserrat ExtraBold. |
| `caption.size_px` | integer | 7-9% of the 1920 frame height = 134-173 px for giant text; regular captions 56-70 px (see RESEARCH-2026-12 §3.2). |
| `caption.active_color` | string | Active-word color (hex). |
| `caption.preset` | enum | `shorts-only` (bottom edge y1500-1560) / `cross-post` (y<=1248). Default `cross-post` when publishing on >1 platform. |
| `caption.max_words_per_chunk` | integer | Max 5 words per chunk (skill rule). |
| `pacing.cuts_per_minute` | string "min-max" | Target range; measured by `pacing_report.py`. |
| `pacing.max_static_shot_sec` | number | 3 (rule: static shot >3 sec = warning). |
| `pacing.max_transitions_per_5s` | integer | 1 (effect transitions only; tight hard cuts are allowed). |
| `pacing.visual_change_every_sec` | number | Minimum seconds between visual changes (target <=4). |
| `sfx.transition` | string | Default SFX per transition (from the SFX kit: `whoosh`/`pop`/`riser`/`hit`). |
| `sfx.moment_map` | map | Moment -> matched SFX (technique (p)); one moment = one SFX. |
| `sfx.ducking_db` | number | SFX under narration/main audio, -18 to -12 dB. |
| `sfx.max_volume_db` | number | Final peak < 0 dB (check `volumedetect`). |
| `sfx.music_bed_volume` | number/null | Music bed volume 0-1; `null` = no bed (pure dialogue/live). |
| `colors` | map | `primary`, `accent`, `background` (hex). |
| `fonts` | map | `headline`, `body`, `script` (optional). |
| `notes` | list | Preset-specific warnings (e.g. "do not cover the performer's face"). |

## Validation (run by clipkit before rendering)

1. `techniques` contains 2-3 IDs that all exist in SKILL.md §4 (a)-(p).
2. `caption.size_px` within 40-200; `max_words_per_chunk` <= 5.
3. `pacing.max_static_shot_sec` <= 3; `max_transitions_per_5s` <= 1.
4. `sfx.transition` + all `moment_map` values exist in the SFX kit
   (`../sfx/assets.yaml` or `synth_sfx.sh` output).
5. `sfx.ducking_db` between -24 and -6; `max_volume_db` < 0.

## Preset list

| Preset | For | Techniques |
|---|---|---|
| `podcast-clean` | Podcast / talking-head | (a) kinetic, (e) blur-focus, (b) pill |
| `gaming-hype` | Gaming / stream reaction | (a) kinetic, (j) freeze frame, (d) overlay |
| `fakta-listicle` | Facts / listicle | (a) kinetic, (k) grow, (b) pill |
| `musik-perform` | Music / live performance | (d) overlay, (m) grading, (l) dynamic caption |
| `storytelling` | Storytelling / process | (l) dynamic caption, (c) B-roll, (k) grow |

Preset status: [needs-verification] on real clips — the technique mapping is
taken from the SKILL.md §3 matrix [from-repo]; the pacing/SFX numbers follow
repo rules already [tested] in the ffmpeg/synthesis recipes. A/B test via the
performance loop before claiming a preset raises retention.
