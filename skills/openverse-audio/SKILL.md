---
name: openverse-audio
description: "Search + download openly licensed audio (SFX & background music) via the Openverse API — use when real SFX are needed instead of synthesis, or Content ID-safe background music for Shorts and clips."
version: 3.0.3
last_verified: 2026-12-09
expires: 2027-03-04
---

# Openverse Audio — Openly Licensed SFX & Background Music

> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

> Search + download openly licensed audio from **Openverse**
> (openverse.org, WordPress Foundation) — a search engine for openly
> licensed media. Audio catalog ~5,2 million files: Wikimedia Commons
> ~4,01 million, Jamendo ~645 thousand, Freesound ~592 thousand [tested —
> `GET /v1/audio/stats/`, 4 Dec 2026]. No technique in this skill guarantees
> FYP/viral — what it protects is license compliance + audio technical quality.

## 1. Purpose

Replace synthesized SFX (`synth_fallback` in the `editing-advanced` skill)
with REAL SFX from Freesound, and provide background music (bed) safe for
monetized content — all searched via one public API, no API key, no
credentials stored.

## 2. When to use

**Use when:** real SFX needed (whoosh, thump, riser, ding, etc.) for
transitions/moments in Shorts or clips; music bed needed for narration;
replacing one `synth_fallback` role with a licensed downloaded file.
**Do not use when:** music/effects from commercial songs or copyrighted
recordings are needed (Openverse does NOT provide those); specially
recorded voice is needed (use TTS/synthesis/own foley); images are needed
(the `/v1/images/` image endpoint is outside this skill's scope).

## 3. License rules — read first, no exceptions

Full rules + license matrix + attribution templates: `references/licenses.md`.
Summary:

1. **Main filter: `license=cc0`** (no attribution, free to use) — if results
   are thin, loosen to `license_type=commercial` (drops NC).
2. **SKIP results whose license contains `nd`** (no derivatives) — trimming,
   fade, mixing, and ducking are changes, so ND must not be used. **SKIP
   `nc` too** — YouTube monetization = commercial use.
3. **BY / BY-SA: MUST write the `attribution` string** (from the API,
   paste-ready) into the video description or `CREDITS.md`. CC0/PDM do not
   require attribution, but keep a record anyway.
4. **Openverse does NOT verify licenses** — always open the source page
   (`foreign_landing_url`) and confirm its license matches the API's before
   using the file.
5. **Background music must be Content ID-safe:** pick CC0/CC-BY + attribution,
   not just a "royalty-free" label. Some tracks are registered in Content
   ID — keep `license_url` + `foreign_landing_url` + download date as
   dispute evidence.

## 4. API — endpoint, parameters, limits

| Item | Value |
|---|---|
| Endpoint | `GET https://api.openverse.org/v1/audio/?q=...` |
| Auth | **No API key (anonymous)**. Optional free registration for higher limits — registration is done by the user themselves if wanted; this skill stores NO credentials |
| Anonymous rate limit | ~20 req/minute, ~200 req/day; over → HTTP 429 |
| `page_size` | Max **20** for anonymous |
| Per-item results | `title`, `creator`, `creator_url`, `license`, `license_url`, `url` (direct file), `foreign_landing_url`, `attribution`, `duration` (ms), `filetype`, `source`, `tags` |

Parameters this skill uses: `q`, `license`, `license_type`, `source`,
`length`, `page_size` (details + valid values: `references/queries.md` §1).

**Two API traps [tested, 4 Dec 2026] — do not repeat:**

- **Do NOT use `category=sound_effect`** — that filter returns **0 results
  for every query** (`q=whoosh&category=sound_effect` → 0, without the
  filter → 240). Most Freesound items have no category. Instead:
  `source=freesound` + `length=shortest`.
- **`license_type` only accepts `all` / `commercial` / `non-commercial`** —
  the value `all-commercial` returns **HTTP 400**.

## 5. Steps — search → filter → check source → download → verify

### 5.1 Search SFX

Command below [tested] — HTTP 200, `result_count` 240, 4 Dec 2026:

```bash
# [tested] — CC0 whoosh SFX query, duration < 30 s, 5 results
curl -s --max-time 30 "https://api.openverse.org/v1/audio/?q=whoosh&license=cc0&length=shortest&page_size=5" -o whoosh.json
python3 -c "import json; d=json.load(open('whoosh.json')); print(d['result_count']); [print(r['title'],'|',r['license'],'|',r['duration'],'ms') for r in d['results']]"
```

First result then: "Deep Whoosh #1" by Kinoton, CC0, 3.155 s, Freesound.
If results are thin, swap keywords for synonyms (`whoosh` → `swoosh`,
`swish`, `air pass`) before loosening the license filter — do not loosen
license first.

### 5.2 Filter results

- Drop results whose `license` contains `nc` or `nd` — even if
  `license_type=commercial` was used, re-check per result (API filter +
  manual filter = two layers).
- For SFX: pick durations close to the role (transition whoosh ideally
  0,3–1 s; riser ~0,6 s; thump < 0,5 s). If the first result is too long,
  take another result on the same page.
- For music: check each result's `license` — Jamendo music is usually `by`
  (attribution required), not CC0. Details: `references/queries.md` §3.

### 5.3 Check the source page (mandatory)

Open `foreign_landing_url` for every file to be used. Confirm the source
page license matches the API license. If the page cannot be opened or the
license differs/is unclear — **do not use that file**, take another result.

### 5.4 Download + verify the file

Command below [tested] — downloaded 69.196 bytes, ffprobe 3,156 s, 4 Dec 2026:

```bash
# [tested] — download first result + verify codec/duration
curl -sL --max-time 60 "https://cdn.freesound.org/previews/351/351256_2247456-hq.mp3" -o whoosh.mp3
file whoosh.mp3
ffprobe -v error -show_entries stream=codec_name,codec_type,sample_rate,channels -show_entries format=duration -of default=noprint_wrappers=1 whoosh.mp3
```

Expected result: `file` = MPEG layer III 44,1 kHz; `ffprobe` =
`codec_name=mp3`, `codec_type=audio`, `duration` > 0 and matching the API
`duration` (±0,1 s). If duration is 0 / codec is not audio / download
fails — delete the file, take another result, do not use a broken file.

Note: the `url` field is a **preview** (Freesound: MP3 128 kbps) — enough
for SFX and Shorts beds. `alt_files` sometimes contains full-quality WAV
via Freesound download URLs [needs-verification — untested because it needs
a Freesound account].

### 5.5 Convert to the pipeline working format

Command below [tested] — WAV 48 kHz mono, 3,156 s, 4 Dec 2026:

```bash
# [tested] — MP3 preview -> WAV 48 kHz mono (pipeline working format)
ffmpeg -y -v error -i whoosh.mp3 -ar 48000 -ac 1 -c:a pcm_s16le whoosh-48k.wav
ffprobe -v error -show_entries stream=codec_name,sample_rate,channels -show_entries format=duration -of default=noprint_wrappers=1 whoosh-48k.wav
```

SFX are mixed under narration (volume 0,2–0,3; target SFX -18 to -12 dB
below narration) — full mixing + ducking rules stay in the
`editing-advanced` skill (`sfx/README.md` §3), not here.

### 5.6 Save + record attribution

- Save files in the project working folder (`sfx/kit/whoosh.wav`,
  `music/bed-ambient.wav`).
- Write one line per file in `CREDITS.md` (title, creator, license,
  `foreign_landing_url`, download date) — template:
  `references/queries.md` §4. For BY/BY-SA, also copy the `attribution`
  string into the video description.
- If the file enters a permanent kit: fill `file_url` (source page, NOT the
  direct file `url`), `sha256`, `downloaded_at`, `status: terverifikasi` in
  `assets.yaml`. Do not fill `file_url` with a guess.

## 6. SFX — replacing `synth_fallback` in `assets.yaml`

The `sfx/assets.yaml` file in the `editing-advanced` skill registers 9
roles (whoosh, swoosh, pop, thump, hit, riser, ding, error-sting,
cash-register), all still `status: perlu-verifikasi` with `synth_fallback`
from `synth_sfx.sh`. Mapping of each role to Openverse queries + synonyms +
real example results: `references/queries.md` §2.

Replacement rules:

1. One role = one downloaded file. `hit` uses the same `thump` file — do not
   download a second file for `hit`.
2. `synth_fallback` stays as fallback (do not delete its column) until the
   downloaded file is verified; after that the entry may point to the
   downloaded file as the main source.
3. Role-usage validation by `clipkit.py` (`load_sfx_roles`) is unchanged —
   role names stay the same, only file contents are now real.
4. Do not replace ALL roles at once without hearing each file — one role per
   turn, listen to its preview, match it to its moment.

**SFX for AI-agent-edited video (sfx-sync):** Openverse is an additional SFX
source when an agent edits video — agents are great at motion graphics but
their SFX are often late/too loud/stacked (Reel @dikawbo, Dec 2026). Flow:
search + download via the API in this skill, then place **frame-exact** —
one sound exactly at the event frame, right volume — see
`editing-advanced/references/teknik-o.md` § "Frame-exact placement
(sfx-sync)". **License warning for monetized projects:** §3 rules MUST be
obeyed — each file's license differs (some require attribution, some forbid
commercial use); check every file before use, do not use NC/ND files for
monetized video.

## 7. Background music (bed)

- Search via `source=jamendo` + `license_type=commercial`, length
  `short`/`medium` (≥ video duration). Starting queries per mood:
  `references/queries.md` §3.
- Pick CC0 when available; if only BY exists, write attribution. Do not use
  tracks with unclear licenses even if they sound best.
- Bed level -18 to -24 dB below narration; ducking via volume envelope (not
  `sidechaincompress`); final loudness target -14 LUFS, true peak ≤ -1 dBTP
  as a working target [needs-verification]. Track selection details +
  fallback if nothing fits: `references/music-bed.md`.
- Do not put music over the first 3-second hook if it hurts hook readability.

## 8. Smoke test (must run before claiming this skill is ready)

The `scripts/smoke_test.py` script (stdlib only, no API key) tests three
things: (1) live query `q=whoosh&license=cc0&length=shortest&page_size=5` →
HTTP 200 + `result_count` > 0 + every result has `url` and `license`;
(2) offline license filter rules (9 cases: cc0/by/by-sa/pdm pass, nc/nd
rejected); (3) download the first result + verify with `file` + `ffprobe`
(audio codec, duration > 0). The API sometimes returns 504 — the script
retries 3x (5/10/20 s gaps); if the API stays down, exit code 2 =
network-dependent, report the exact HTTP status, do NOT claim a pass.

Command below [tested] — exit 0, 4 Dec 2026:

```bash
# [tested] — run from the skill folder; --keep keeps downloaded files
python3 scripts/smoke_test.py --out-dir ./smoke-out --keep
```

Run evidence [tested, 4 Dec 2026]: HTTP 200, `result_count` 240, 5 results,
first "Deep Whoosh #1" (Kinoton, CC0, 3.155 s); 9/9 license cases OK;
downloaded 69.196 bytes; `file` = MPEG ADTS layer III 128 kbps 44,1 kHz;
`ffprobe` = mp3/audio, duration 3,156 s; exit 0.

## 9. Output & pass criteria

| Output | Pass criteria |
|---|---|
| SFX/music file in project folder | `ffprobe` passes (audio codec, duration > 0, matches API ±0,1 s) |
| Per-project `CREDITS.md` | Each file: title, creator, license, `foreign_landing_url`, download date; BY/BY-SA + `attribution` string in video description |
| `assets.yaml` entry (if in kit) | `file_url` = opened source page, `sha256` filled, `status: terverifikasi` |
| Smoke test | `scripts/smoke_test.py` exit 0 (or exit 2 with HTTP status reported, not claimed as pass) |

## 10. References

- License rules + matrix + attribution templates: `references/licenses.md`
- SFX role → query mapping + music queries + how to save: `references/queries.md`
- Choosing bed tracks + levels + fallback: `references/music-bed.md`
- Smoke test (live query + license filter + download + ffprobe): `scripts/smoke_test.py`
- Openverse API: https://api.openverse.org/v1/audio/ — catalog: https://openverse.org
- SFX mixing + ducking rules: `editing-advanced` skill (`sfx/README.md` §3);
  music bed ducking: `remotion-shorts` skill §8

## 11. Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Query returns 0 results despite a catalog of millions | `category=sound_effect` used [tested] | Remove `category`; use `source=freesound` + `length=shortest` (§4) |
| HTTP 400 from API | `license_type=all-commercial` is not a valid value [tested] | Use `all`, `commercial`, or `non-commercial` |
| HTTP 429 | Anonymous rate limit exceeded (~20/minute, ~200/day) | Stop, wait; do not loop queries. Free registration (by the user) raises limits |
| Occasional HTTP 504 | Openverse API sometimes times out | Retry 3x with gaps (already in `smoke_test.py`); if still down, report its status |
| `result_count` always 240 | API-returned value appears capped [tested — several different queries all 240] | Do not rely on `result_count` as catalog total; browse via `page` |
| Music results `category=music` licensed `by-nc-nd` | Category filter does not filter licenses [tested] | Always filter `license` per result (§5.2) — do not trust category |
| Downloaded file sounds "different" from preview | `url` = MP3 128 kbps preview, not master | For full quality check `alt_files` / source page [needs-verification] |
| Content ID claim appears | Track registered in Content ID despite CC-BY | Dispute with `license_url` + `foreign_landing_url` + download date |

## 12. What must not be done

- Do not use NC- or ND-licensed results in monetized content — even with
  attribution, even for only 1 second.
- Do not use a file without opening its `foreign_landing_url` first.
- Do not register Openverse audio in Content ID under your own name, and do
  not re-upload standalone audio files as channel property.
- Do not store any API key / token / credentials in this skill — the API is
  used anonymously; registration (if wanted) is done by the user themselves.
- Do not claim a file is "safe" just because it was found on Openverse —
  what decides is the source-page license + the attribution written.
- Do not delete `synth_fallback` from `assets.yaml` before its replacement
  file is verified (§6).
