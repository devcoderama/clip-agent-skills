# Licenses — hard rules of the openverse-audio skill

> Summary of license rules for Openverse audio. Not legal advice — if in
> doubt about a file, do not use that file.

## 1. License matrix (as appearing in the API)

| License | Commercial (YouTube monetization) | Trim/mix allowed | Attribution required |
|---|---|---|---|
| `cc0` (CC0 1.0) | Yes | Yes | No |
| `pdm` (Public Domain Mark) | Yes | Yes | No |
| `by` (CC BY) | Yes | Yes | **Yes** |
| `by-sa` (CC BY-SA) | Yes | Yes | **Yes** |
| `by-nc` / `by-nc-sa` | **No** | Yes | Yes |
| `by-nd` / `by-nc-nd` | **No** (nd) / Yes-non-commercial | **No** | Yes |

Filter rules (applied by `scripts/smoke_test.py` function `is_usable_commercial`):

1. **Reject anything containing `nc`** — YouTube monetization = commercial
   use. NC must not be used in monetized content, even with attribution.
2. **Reject anything containing `nd`** — trimming, fade, mixing, and ducking
   are modifications (derivatives). ND forbids modifications.
3. **First choice: `cc0`** — no attribution, no derivative conditions.
   Second choice: `by` / `by-sa` **with written attribution**.
4. **BY-SA:** the derivative work (the video using that audio) must be shared
   under the same/compatible license if distributed as a derivative work —
   for Shorts/clips, written attribution suffices; if republishing the audio
   file itself, check the ShareAlike terms first.

## 2. Attribution — paste the API string as-is

Every API result carries an `attribution` field (ready-to-paste string).
Real example [tested, 4 Dec 2026]:

> "Deep Whoosh #1" by Kinoton is marked with CC0 1.0. To view the terms,
> visit https://creativecommons.org/publicdomain/zero/1.0/.

Where to paste it:

- **BY / BY-SA:** REQUIRED — video description (YouTube/IG/TikTok) or a
  per-project `CREDITS.md` file. One line per audio file.
- **CC0 / PDM:** not required, but still keep it in `CREDITS.md` as a trail
  (useful if a claim lands).
- `CREDITS.md` line template (see also `references/queries.md` §4):

```text
- whoosh.wav — "Deep Whoosh #1" by Kinoton, CC0 1.0,
  source: https://freesound.org/people/Kinoton/sounds/351256,
  downloaded: 2026-12-04, via Openverse
```

## 3. Openverse does NOT verify licenses

Openverse terms: the platform is a metadata search engine — listed licenses
come from the source (Freesound/Jamendo/Wikimedia) and are **not verified**
by Openverse. Before using a file:

1. Open `foreign_landing_url` (source page) — confirm the license there
   matches what the API returned.
2. If the source page cannot be opened / its license differs / is unclear:
   **do not use that file**, find another result.
3. Save `foreign_landing_url` + `license_url` + download date in
   `CREDITS.md` / `assets.yaml` as evidence.

## 4. Background music vs Content ID

- "Royalty-free" ≠ Content ID safe. Choose **CC0 / CC-BY + attribution**,
  not just a "royalty-free" label from another site.
- Some tracks (especially from Jamendo) are registered in Content ID by
  their rights holders — a claim can appear even with a CC-BY license. If
  claimed: dispute with the `license_url` + `foreign_landing_url` +
  download date as evidence.
- Never register Openverse audio in Content ID under your own name, and
  never re-upload a standalone audio file as the channel's "own".
- For music beds, preference: CC0 first; BY if no suitable CC0 (attribution
  required). Selection details: `references/music-bed.md`.
