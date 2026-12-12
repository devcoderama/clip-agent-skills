# `moments.json` Schema — Moment Research Output

> **Schema owner: `skills/youtube-clipping/`.** This file is the only schema
> definition. `clip-production` consumes this file as-is.
> **Do not change field names/types without agreement with clip-production.**
>
> `last_verified: 2026-12-04` — schema agreed with clip-production in the
> skill v2 refactor.

## 1. Schema (exact)

```json
{"video_id": "string (YouTube ID)", "video_title": "string", "generated_at": "YYYY-MM-DD",
 "moments": [{"start": 123.4, "end": 168.9, "score": 0-100, "alasan": "string",
 "hook": "string (suggested hook text)", "layout": "v3-split | vertical-crop | split-bagi-dua | blur-bg",
 "risiko_hak_cipta": "rendah|sedang|tinggi + short reason"}]}
```

## 2. Field explanations

### 2.1 Video level

| Field | Type | Required | Notes |
|---|---|---|---|
| `video_id` | string | Yes | Source video YouTube ID (11 characters, e.g. `AbCdEfGhIjK`). Not a URL — ID only. |
| `video_title` | string | Yes | Source video title, copied as-is from YouTube. |
| `generated_at` | string | Yes | Date the research was made, format `YYYY-MM-DD` (e.g. `2026-12-04`). Not the video upload date. |
| `moments` | list | Yes | 5–10 moment candidates, ORDERED highest score first. Empty list = research failed, do not hand to production. |

### 2.2 Each moment

| Field | Type | Required | Notes |
|---|---|---|---|
| `start` | number (seconds, 1 decimal) | Yes | Window start. Must be `< end` and `>= 0`. Hook start point, pre-roll included. |
| `end` | number (seconds, 1 decimal) | Yes | Window end. Must be `> start` and `<=` video duration. Payoff end point. |
| `score` | integer 0–100 | Yes | Total score from the 7-criteria rubric (`youtube-clipping/SKILL.md` §4.6). Not a guess — sum of all seven criteria. |
| `alasan` | string | Yes | 1–2 sentences: what the moment is, why the score, what the risks are. Empty reason = candidate not yet judged. |
| `hook` | string | Yes | Suggested hook text for the clip's first 1–3 seconds (caption/overlay). Write the exact spoken sentence or a short paraphrase faithful to the content — do not invent quotes. |
| `layout` | enum | Yes | One of: `v3-split` (stream with facecam), `vertical-crop` (produced video without facecam), `split-bagi-dua` (talking/podcast content), `blur-bg` (16:9 content). Layout definitions in `clip-production/layouts.md`. |
| `risiko_hak_cipta` | string | Yes | Starts with one word: `rendah`, `sedang`, or `tinggi`, followed by `+ short reason`. Example: `"rendah - reaksi murni kreator, tanpa musik latar"`. This value MUST be consistent with rubric criterion 7 (rendah = 10, sedang = 5, tinggi = 0). |

### 2.3 Validation rules

- `start < end` for each moment; window duration (`end - start`) obeys the
  applicable campaign minimum and platform maximum (see
  `references/platform-specs.md`).
- `score` integer 0–100.
- `layout` exactly one of the 4 enum values (lowercase, `-` marks).
- `risiko_hak_cipta` starts with `rendah` / `sedang` / `tinggi`.
- `moments` ordered by descending score (first score >= second, etc.).
- No two moments overlap by more than 5 seconds — if overlap is large,
  merge into one window or pick the higher-scored one.

### 2.4 Optional fields (`find_moments.py` v1.0.0 additions — do NOT break the v2 schema)

Required fields in §2.1–§2.2 are unchanged. Fields below MAY be present or
absent; `clip-production` ignores them when absent.

| Field | Type | Notes |
|---|---|---|
| `signals` | object | Six per-moment signals (0–1): `heatmap`, `audio_energy`, `transcript`, `laugh_shout_burst`, `scene_change`, `comments` |
| `signal_score` | number 0–1 | Combined signal score (signal sum × `config.yaml` weights) — used as tie-break when rubric scores tie |
| `sumber_sinyal` | list string | Signals that triggered this candidate (e.g. `["heatmap", "audio_energy"]`) |
| `rubrik` | object | All seven rubric criteria (SKILL.md §4.6) by name: `hook_kuat`, `puncak_emosi`, `berdiri_sendiri`, `payoff_jelas`, `bisa_dikutip`, `dinamika_visual`, `risiko_hak_cipta` — their sum MUST = `score` |
| `rubrik_transkrip` | object | Six transcript-rubric dimensions (0–10): `hook`, `konflik`, `payoff`, `konteks`, `emosi`, `standalone` (see `references/find-moments.md` §3) |
| `potong` | object | `mulai_kalimat` (window's opening sentence) + `saran_cold_open` (string or `null`) |
| `risiko` | object | `level` (`rendah`/`sedang`/`tinggi`) + `flags` (list string: music/film, profanity, policy check) |
| `find_moments` (video level) | object | `version`, `weights` (weights used), `signals_used`, `kalibrasi` (calibration status, e.g. `"belum dikalibrasi"`), `transkrip_kata`, `heatmap_segmen`, `scene_cuts` |

## 3. Full example (generic numbers — not a real video)

The example below uses clearly generic example ID, title, and numbers
(not a real video). Do not use these numbers as research data.

```json
{
  "video_id": "AbCdEfGhIjK",
  "video_title": "Contoh Stream Gameplay — Momen Terbaik (contoh generik)",
  "generated_at": "2026-12-04",
  "moments": [
    {
      "start": 123.4,
      "end": 168.9,
      "score": 92,
      "alasan": "Puncak emosi tertinggi di video: kreator kalah taruhan besar di detik terakhir dan reaksinya spontan; berdiri sendiri tanpa konteks.",
      "hook": "Dia kehilangan semuanya di detik terakhir!",
      "layout": "v3-split",
      "risiko_hak_cipta": "rendah - reaksi murni kreator, tanpa musik latar"
    },
    {
      "start": 452.0,
      "end": 493.5,
      "score": 81,
      "alasan": "Momen lucu yang bisa dikutip, payoff jelas (tantangan selesai), tapi butuh sedikit konteks dari momen sebelumnya.",
      "hook": "Tantangan mustahil ini akhirnya selesai...",
      "layout": "v3-split",
      "risiko_hak_cipta": "rendah - dialog dan gameplay orisinal kreator"
    },
    {
      "start": 901.2,
      "end": 940.0,
      "score": 74,
      "alasan": "Kutipan kuat dan visual dinamis, tapi ada musik latar berlisensi singkat di tengah window sehingga risiko sedang.",
      "hook": "Kalimat ini yang bikin semua orang terdiam.",
      "layout": "vertical-crop",
      "risiko_hak_cipta": "sedang - ada musik latar berlisensi singkat di tengah window"
    }
  ]
}
```

## 4. How to validate

Validate JSON (syntax) with this command:

```bash
python3 -m json.tool moments.json > /dev/null && echo "JSON valid"
```

Expected result: prints `JSON valid` with no errors. If there is an error,
`json.tool` shows the broken line/column — fix it there, do not guess.

Validate content (schema) — check manually or with a small script:

1. `start < end`, `score` 0–100, `layout` one of the 4 enum values.
2. `risiko_hak_cipta` starts with `rendah` / `sedang` / `tinggi`.
3. `moments` ordered by descending score, 5–10 items, no overlap > 5 seconds.
4. Every `alasan` and `hook` filled (not empty strings).
