---
name: youtube-clipping
description: Research viral moments from YouTube videos/streams via heatmap, Whisper transcripts, and a scoring rubric — find 5–10 ranked Shorts clip candidates before rendering. Use when selecting moments from a long video/stream, before handoff to clip-production.
version: 2.2.1
last_verified: 2026-12-11
---

# YouTube Clipping — Moment Research

> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

> Fact labels: `[tested]` = run/measured firsthand; `[from-repo]` = older claim, not retested; `[needs-verification]` = not yet confirmable. No technique in this skill guarantees FYP/viral — what is measured is moment signals (hook, emotion, payoff) and results are recorded in the performance loop.

## 1. Purpose

Find moments from long YouTube videos/streams worthy of short-form clips, then hand them to production as `moments.json`: 5–10 RANKED candidates with scores + reasons — not a single pick.

This skill is research ONLY (pick moments + windows). Rendering, captions, and upload live in `clip-production` — see [clip-production/SKILL.md](../clip-production/SKILL.md).

## 2. When to use

- A long video/stream exists (generic examples: public creator game stream like IShowSpeed, challenge video like MrBeast, gameplay like Windah Basudara) and its best moments must be found.
- A new video has no heatmap — use fallback signals (§4.4).
- DO NOT use for: choosing music, writing fact scripts, or judging Whop campaign eligibility (see `whop-clip-ship`).

## 3. Required inputs

- Source YouTube video/stream URL or ID.
- Content type: facecam stream / produced video without facecam / talking/podcast content (determines the suggested layout).
- Destination channel + applicable campaign rules (if the clip is for a campaign) — channel/account identity lives in [config.example.yaml](../../config.example.yaml).
- If available: campaign brief (minimum duration, mandatory text, prohibitions) — campaign/platform policy ALWAYS beats growth tactics.

## 4. Steps

### 4.1 6-step research flow `[from-repo]`

1. **Find a viral video/stream** from a large channel (generic example sources in `references/examples-2026-12-03.md` — dated appendix).
2. **Read the video heatmap** — heatmap peaks = viral moments (§4.2). For automation, run `find_moments.py` (§4.7), which combines heatmap + 5 other signals.
3. **Download full audio** with yt-dlp (download rules in `clip-production/SKILL.md` §1–§2).
4. **Transcribe with Whisper** to find moments (§4.3) — or give an existing transcript to `find_moments.py` (§4.7).
5. **Set adaptive windows** around the best moments (§4.5).
6. **Hand off to production** (§6): `moments.json` + transcript + layout.

### 4.2 Heatmap procedure `[tested]`

Read heatmap peaks FIRST before downloading anything — this narrows the search from hours of video to a few candidate windows. Heatmap peaks = moments most watched/replayed by viewers.

The following command `[tested]` (yt-dlp 2026.11.23, verified 2026-12-04):

```bash
yt-dlp --dump-json --no-download "https://www.youtube.com/watch?v=<VIDEO_ID>"
```

Expected result `[tested]`: JSON output contains a `heatmap` field — a list of segments `{start_time, end_time, value}` (0–1); in the 2026-12-04 test: 100 segments, highest peak `value=1.0`. Sort peaks by highest `value`, take the top 5–10 peaks — `find_moments.py` (§4.7) does this automatically along with 5 other signals. Peak numbers differ per video — dated real-number examples are in [references/examples-2026-12-03.md](references/examples-2026-12-03.md), DO NOT use those numbers as a rule.

Note: `value` is relative intensity (0–1) within that video, NOT absolute viewer counts. If the `heatmap` field is absent, continue to fallback signals (§4.4). Heatmap only shows "heavily rewatched", not "clip-worthy": every peak is still scored with the §4.6 rubric.

### 4.3 Transcription & moment search `[from-repo]`

Extract audio segments for transcription (decode, DO NOT `-c copy`). The following command `[from-repo]`:

```bash
ffmpeg -ss <start> -t <dur> -i <input.opus> -ac 1 -ar 16000 <out.wav>
```

Whisper models `[from-repo]`: `"base"` = **moment search** (fast, enough for hunting moments); `"small"` = **final timing** — accurate subtitles, its timing is the reference. **WARNING:** `base` model timing can be off by ~4,5 seconds (proven on the Cheetah transcript). Do not set final windows from `base` timing alone — verify with `small`.

Search the transcript for: high-emotion sentences, punchlines, reactions, numbers/stakes ("$1M", "kalah", "menang"), and quotable moments.

### 4.4 Fallback signals when there is no heatmap

Use when the `heatmap` field is unavailable, combined (not a single signal alone). All signals below are `[needs-verification]` as moment predictors — record which were used per candidate in the `alasan` field:

1. **Audio energy spike** — audio clearly louder/busier than its surroundings (shouts, cheers, audience laughter).
2. **Laughter / shouts** — detected from the transcript (markers `[tawa]`, `[teriakan]`) or from audio energy spikes.
3. **Emotional keywords in the transcript** — exclamations, profanity, people's names, stake numbers, "tidak mungkin", "gila", and the like.
4. **Chat replay if available** — message/donation spikes on a stream (if available); busy chat ≠ good moment if it is spam — read its content.

### 4.5 Adaptive windows

- **Shorts duration target 11–25 seconds + smooth loop — ONLY when the campaign does NOT state a duration rule** `[needs-verification]` (correlational vendor data: Returbe 48.804 Shorts, TrendReport 3,47 million videos — **31–90 sec is the dead zone**; details + sources: `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §1.2). Campaign/brief duration rules always win (e.g. Nada Doaku 30–60 sec). The old 40–47 sec default `[from-repo]` is NO LONGER used for Shorts.
- **Moments must be self-contained or marked `butuh-framing-1dtk`:** the window must make sense to someone who never saw the source. If a moment needs context not inside the window (rubric criterion 3 low), write `butuh-framing-1dtk` in the candidate's `alasan` field — production adds a 1-second framing sentence before the clip runs (`clip-production` §4 Step 2); if framing cannot cover the context, the candidate is REJECTED. Details: `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §4.1.
- **Campaign minimum & platform maximum bounds:** obey the campaign minimum (example: Whop min 8 seconds) and Shorts max 3 minutes — see [platform-specs.md](../../references/platform-specs.md).
- **Find sentence/beat boundaries:** the window starts just before the hook sentence/beat and ends just after the payoff (add 1–3 seconds pre-roll so the hook is not cut, then trim excess at the end). The window MUST contain one complete arc (hook–body–closing); do not cut mid-sentence/moment.
- If `--download-sections` fails or the section lands imprecisely, see traps in `clip-production/SKILL.md` §2.2 (request 10 seconds earlier, keyframe pre-roll ~5 seconds, etc.) `[from-repo]`.

### 4.6 Moment candidate scoring rubric

Score EVERY candidate on the 7 criteria below (total 0–100) and produce **5–10 RANKED candidates** (highest score first), each with score + reason — not a single pick. Details on scoring each criterion + mapping from the 6-dimension transcript rubric are in [references/find-moments.md](references/find-moments.md) §3.

| # | Criterion | Weight |
|---|---|---|
| 1 | Strong hook | 0–20 |
| 2 | Emotion peak | 0–20 |
| 3 | Stands alone without context | 0–15 |
| 4 | Clear payoff | 0–15 |
| 5 | Quotable | 0–10 |
| 6 | Visual dynamics | 0–10 |
| 7 | Copyright risk (rendah = 10, sedang = 5, tinggi = 0) | 0–10 |

Scoring rules:

- Total score = sum of all seven criteria (max 100).
- Candidates with criterion 7 = 0 (high risk) are still listed with a warning — DO NOT hide them, so the reviewer can decide.
- Candidates that do not stand alone (criterion 3 low) MUST be marked `butuh-framing-1dtk` in `alasan` (§4.5) — without that mark, production does not know 1-second framing must be added; candidates whose context cannot be covered by 1-second framing are REJECTED.
- If two candidates score close (±5), prefer the stronger hook (criterion 1) — the hook decides the first 1–3 seconds.
- Write each candidate's reason in 1–2 sentences: what moment, why that score, and what the risk is. Empty reason = candidate not yet scored.

### 4.7 `find_moments.py` — automated multi-signal research `[tested]`

The `scripts/find_moments.py` script (v1.0.0) produces `moments.json` from 6 combined signals: yt-dlp heatmap, audio energy, transcript (word density + intonation), laughter/shouts/pause-then-burst, scene change (scenedetect), and timestamped comments. Each signal's weight is set in the `find_moments` section of `config.yaml` — default weights are an UNcalibrated starting point (procedure: [references/calibration.md](references/calibration.md)). Full details in [references/find-moments.md](references/find-moments.md).

The following commands `[tested]` (2026-12-04, 3 local videos + 1 live heatmap):

```bash
python3 scripts/find_moments.py --url "https://www.youtube.com/watch?v=<ID>" \
    --layout v3-split --out moments.json
python3 scripts/find_moments.py --input clip.mp4 --transcript clip.srt \
    --layout v3-split --out moments.json
```

Expected result `[tested]`: valid `moments.json` + candidate summary on stdout. 2026-12-04 test: Speed GTA 6 (17.550 sec, heatmap only) → 8 candidates, 1,0 peak became #1; local 46–49 sec clips (SRT + audio + scene) → 2–3 valid candidates per video; `--transcribe tiny` on 43,5 sec audio → peak moment `He died!` became candidate #1. Reviewer judgment (agent, not Rams): 7/10 top candidates clip-worthy (70%, 60% threshold) — details in `references/find-moments.md` §8. Short videos (< 60 sec) generally produce 2–4 candidates, not 5–10 — that is valid; the 5–10 rule applies to long videos.

## 5. Output & pass criteria

### 5.1 Standard output: `moments.json`

One JSON file per source video. The schema is owned by this skill — full definition + examples + validation are in [references/moments-schema.md](references/moments-schema.md). In short: `video_id`, `video_title`, `generated_at`, and a `moments` list (`start`, `end`, `score`, `alasan`, `hook`, `layout`, `risiko_hak_cipta`). Fields/names must not be changed unilaterally — this schema is agreed with `clip-production`, which consumes it. `find_moments.py` may add OPTIONAL fields (signal, rubric, cut, risk — see schema §2.4); mandatory fields do not change.

### 5.2 Handoff to production

Hand off to [clip-production/SKILL.md](../clip-production/SKILL.md):

- `moments.json` (5–10 ranked candidates).
- `small` model transcript for subtitles.
- Suggested layout per moment ([layouts.md](../clip-production/layouts.md)): `v3-split` (facecam stream), `vertical-crop` (produced), `split-bagi-dua` (talking/podcast), `blur-bg` (16:9).
- Title, description, hashtags, playlist, and destination channel (from config).

### 5.3 Pass criteria (research is done when all are met)

- [ ] `moments.json` valid (passes `python3 -m json.tool`, see [moments-schema.md](references/moments-schema.md)).
- [ ] 5–10 candidates, ranked highest score first, each candidate has score + reason + suggested hook + layout + copyright risk.
- [ ] Every window contains a complete arc (hook–body–closing), does not cut mid-sentence/moment.
- [ ] Every window is self-contained or marked `butuh-framing-1dtk` in `alasan` (§4.5–§4.6) — no window with dangling context.
- [ ] Every window's duration obeys the campaign minimum and platform maximum.
- [ ] No candidate hidden because of copyright risk — high risk listed with a warning.

## 6. Copyright & policy

Single source of truth: [references/policies.md](../../references/policies.md). Summary applicable to moment research (not a replacement for that file):

- **Transformative or nothing.** Clips must be transformative: short cut + own editing (captions, reframing, pacing, new context) + source attribution. Reposting without transformation is PROHIBITED.
- **DO NOT promise "lolos copyright".** Content ID claims can appear anytime; claim ≠ strike. Live music clips are very prone to melody/lyric claims `[from-repo]`. Read platform notifications before panicking.
- **Reused/unoriginal content monetization risk** (YouTube): repetitive template content without added value risks being judged unoriginal `[needs-verification]` — vary hooks, pacing, and angles.
- **Copyrighted music without permission is PROHIBITED.** Do not replace live audio (Whop campaign) with music. Only free-license music/SFX.
- **Ethics prohibitions (explicit):** no fake engagement/views; no misleading titles/thumbnails; no reposting without transformation; no mass AI "slop" content; no false claims on forms; no storing/guessing/re-sending login/OTP codes — login is always done by the account owner.
- **Campaign/platform policy beats growth tactics.** If campaign rules (live audio, mandatory text, minimum duration, watermark bans) conflict with moment-selection tactics, campaign rules apply.

## 7. Traps

- **"Metode heatmap perlu dicek" — CLOSED `[tested]`.** The §4.2 procedure was verified 2026-12-04 (yt-dlp 2026.11.23): `heatmap` field exists, 100 segments, keys `start_time`/`end_time`/`value`.
- **`base` timing off by ~4,5 seconds `[from-repo]`** — final windows always from `small` timing, not `base`.
- **"40–47 seconds" NO LONGER USED for Shorts** — new target 11–25 sec + smooth loop `[needs-verification]` (vendor data; 31–90 sec dead zone — §4.5), BUT only when the campaign does NOT state a duration rule — brief duration rules always win; obey the brief duration range and platform maximum.
- **Views and heatmap peaks change.** Specific example numbers go stale fast — all in the dated appendix [references/examples-2026-12-03.md](references/examples-2026-12-03.md); do not copy numbers from the appendix into the skill body.
- **MrBeast videos: watch for SABR itag 616 and AV1 `[from-repo]`** — force H.264 DASH; videos can be 30fps (format 299 may NOT exist). Details in `clip-production/SKILL.md` §2.1.
- **Heatmap peak ≠ automatically clip-worthy moment.** Peaks from controversial/misleading moments must still pass the §4.6 rubric and §6 policy.

## 8. References

- [references/moments-schema.md](references/moments-schema.md) — `moments.json` schema (owner: this skill) + examples + validation.
- [references/find-moments.md](references/find-moments.md) — `find_moments.py` procedure: 6 signals, config format, transcript rubric, cut points, risks, `[tested]` test evidence.
- [references/calibration.md](references/calibration.md) — weight/rubric calibration procedure from `clip-performance-loop` (no invented numbers).
- [references/examples-2026-12-03.md](references/examples-2026-12-03.md) — dated appendix: specific examples (IDs, views, heatmap peaks).
- [references/platform-specs.md](../../references/platform-specs.md) — maximum duration, safe zones, loudness (source + verification date).
- [references/policies.md](../../references/policies.md) — copyright, originality, ethics prohibitions (single source of truth).
- [config.example.yaml](../../config.example.yaml) — channels/accounts/paths (generic placeholders, not real data).
- [clip-production/SKILL.md](../clip-production/SKILL.md) — render pipeline + download traps.
- [clip-production/layouts.md](../clip-production/layouts.md) — layout definitions (`v3-split`, `vertical-crop`, `split-bagi-dua`, `blur-bg`).
