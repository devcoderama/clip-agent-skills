# Queries — Mapping Needs to Openverse Queries

> How to map pipeline SFX/music needs to API queries.
> Every example query below uses `license=cc0` or
> `license_type=commercial` — never drop that filter (see §1).

## 1. Parameters this skill uses

| Parameter | Value used | Notes |
|---|---|---|
| `q` | English keywords | Title/tag/description are indexed; use English |
| `license` | `cc0` (primary) / `by` / `by-sa` | One value, or comma list: `license=cc0,by` [tested] |
| `license_type` | `commercial` | Drops all NC; valid values: `all`, `commercial`, `non-commercial` — `all-commercial` returns HTTP 400 [tested] |
| `source` | `freesound` (SFX) / `jamendo` (music) | `wikimedia_audio` rarely fits SFX/music beds |
| `length` | `shortest` (SFX) / `short` / `medium` | `shortest` < 30 s; `short` 30 s–2 min [tested]; `medium` 2–10 min, `long` > 10 min [needs-verification] |
| `page_size` | 5 (search) / 20 (anonymous max) | Anonymous: max 20; more is rejected by the API |

**NEVER use `category=sound_effect`** — that filter returns 0 results
for every query [tested, 4 Dec 2026: `q=whoosh&category=sound_effect` → 0,
without the filter → 240]. Most Freesound items have no category
(`category: null`); category is filled only on some Jamendo music.
Replace `category` with `source=freesound` + `length=shortest`.

## 2. SFX — `assets.yaml` role → query

Roles below = the `role` column in skill `editing-advanced`, file
`sfx/assets.yaml` (repo version: 9 roles, all still `status: perlu-verifikasi`
with `synth_fallback` from `synth_sfx.sh`). Openverse downloads REPLACE
`synth_fallback` — fill `file_url` (source page), `sha256`,
`downloaded_at`, and set `status` to `terverifikasi` per file.

| Role (`assets.yaml`) | Use when | Openverse query (add `&license=cc0&source=freesound&length=shortest&page_size=5`) |
|---|---|---|
| `whoosh` | whip pan / slide transition | `q=whoosh` (synonyms if thin: `swoosh`, `swish`, `air pass`) |
| `swoosh` | soft transition (blur crossfade) | `q=swoosh` (synonyms: `soft whoosh`, `swish`) |
| `pop` | punch / big number appears | `q=pop` (synonyms: `click pop`, `bubble pop`) |
| `thump` | dip / fade to black; punchline impact | `q=thump` (synonyms: `deep impact`, `boom`) |
| `hit` | punchline impact | **SAME as `thump`** — one kit file `thump.wav`, never download a second file |
| `riser` | 0,6 s before punchline | `q=riser` (synonyms: `build up`, `tension riser`) |
| `ding` | new fact / notification appears | `q=ding` (synonyms: `notification bell`, `chime`) |
| `error-sting` | scary moment / mockery / glitch | `q=error` (synonyms: `horror sting`, `glitch`) |
| `cash-register` | money figure / price appears | `q=cash register` (synonyms: `money`, `coin`) |

Real result example [tested, 4 Dec 2026] — `q=whoosh&license=cc0&length=shortest`:
`result_count` 240; first 5: "Deep Whoosh #1" (Kinoton, 3.155 s),
"Swosh swoosh whoosh air sound" (0.490 s), "Swipe Whoosh" (0.447 s),
"Cartoony whooshes" (2.344 s), "processed swish, swoosh, whoosh" (5.800 s).

**Choosing among results:** listen to the preview (field `url`) — pick the
duration and character closest to the role (transition whoosh ideally
0,3–1 s; riser ~0,6 s; thump < 0,5 s). If the first result is too long,
take another result on the same page before changing keywords. Never take
a file far from the role's duration and cut it extremely — cutting ≤30% of
the original duration is reasonable; beyond that, find another file.

## 3. Background music — starting queries

| Bed need | Starting query (add `&license_type=commercial&source=jamendo&page_size=5`) |
|---|---|
| Neutral ambient (facts/mystery) | `q=ambient` |
| Calm piano | `q=piano ambient` / `q=soft piano` |
| Cinematic / tense | `q=cinematic` |
| Light upbeat (ranking/quote) | `q=upbeat` / `q=happy` |

Real result example [tested, 4 Dec 2026] — `q=ambient&source=jamendo&
license_type=commercial`: 195 results, first 3 licensed `by` ("Ambient
Flight", "Ambient Dance", "Ambient Voyager", ~4 min) — so Jamendo music is
generally **BY (attribution required)**, not CC0. Never assume CC0 for
music; check each result's `license`. If attribution-free is required, try
`license=cc0` first — for music results are thin (example: `q=ambient+piano&
license=cc0&source=jamendo` → 0 results [tested]) — then decide: BY +
attribution, or search elsewhere (YouTube Audio Library / Pixabay Music,
see skill `remotion-shorts` §8).

**Bed length:** music beds are cut/looped to video duration; pick a track
≥ video duration (Shorts generally ≤ 60 s — `length=short` or `medium`).
If the track is shorter than the video, loop with a short crossfade, never
repeat raw with a silent gap.

## 4. Saving results — same structure as `assets.yaml`

One audio file = one entry. Save the file in the project working folder
(e.g. `sfx/kit/whoosh.wav` for SFX, `music/bed-ambient.wav` for beds),
then record in the per-project `CREDITS.md`:

```text
- sfx/kit/whoosh.wav — "Deep Whoosh #1" by Kinoton, CC0 1.0,
  source page: https://freesound.org/people/Kinoton/sounds/351256,
  license: https://creativecommons.org/publicdomain/zero/1.0/,
  downloaded: 2026-12-04, via Openverse (no API key)
```

If the file enters the permanent kit (`assets.yaml`): set `file_url` to
`foreign_landing_url` (source page, NOT the direct file `url`),
`sha256` of the downloaded file, `downloaded_at` download date, and
`status: terverifikasi`. Never fill `file_url` with a guess — only page
URLs actually opened (same rule as `assets.yaml`).
