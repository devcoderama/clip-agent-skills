---
name: clip-qa-gate
description: "Automated QA gate before uploading short-form clips — run qa_check.py after render and loudnorm to check duration, resolution, codec, black/frozen frames, silence, loudness, clipping, captions in the safe zone (ASS estimate + pixel measurement), readability, platform UI collisions, heuristic hook, pacing, and campaign compliance, then score a 0-5 rubric before uploading to TikTok, Reels, or Shorts."
version: 0.2.5
last_verified: 2026-12-09
---
> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

# Clip QA Gate — Pre-Upload QA Gate

> **Highest rule:** campaign and platform policy ALWAYS beat
> growth tactics. If a tactic conflicts with campaign rules or
> platform policy, the campaign/platform rule is used.
> Single source for platform numbers: `../../references/platform-specs.md`.
> Copyright/ethics rules: `../../references/policies.md`.
>
> **Honesty:** no skill or technique guarantees FYP/viral.
> This gate only ensures the clip is **technically upload-worthy and rule-
> compliant** — distribution is measured after airing, not promised here.
>
> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` = old
> claim, not re-tested; `[needs-verification]` = not yet confirmable.

## Goal

Stop defective clips before they reach viewers: one command
(`qa_check.py`) checks everything a machine can check, then a manual
rubric scores what only humans can judge (hook, retention,
originality). A clip that FAILs this gate **goes back to editing, not
upload** — no "just this once" exceptions.

## When to use

- **After render + loudnorm, BEFORE any upload** (Shorts, Reels,
  TikTok, Whop submit). Pipeline order:
  `youtube-clipping` (moments.json) → `clip-production` (render + ASS
  captions + loudnorm) → **clip-qa-gate (this skill)** → upload.
- Every re-render (edit fix, caption preset change, audio change)
  = run this gate again from the start. Don't use a QA report from an
  old render for a new file.
- Used for ALL clips, including clips that "only changed one caption
  word" — one wrong ASS line can shift every caption.

## Required input

| Input | Required? | Notes |
|---|---|---|
| Rendered video file (`.mp4`) | Yes | 1080x1920, H.264, yuv420p, AAC — see `platform-specs.md` §4 `[from-repo]` |
| Caption file (`.ass`) | Yes if the clip uses captions | Must have explicit `PlayResX=1080`, `PlayResY=1920`; presets in `config.example.yaml` (`shorts_only` bottom edge y1500–1560, `cross_post` y≤1248) `[from-repo]` |
| `moments.json` | If the clip is from `youtube-clipping` | Contains `start`/`end`/`score`/`alasan`/`hook`/`layout`/`risiko_hak_cipta` |
| Caption preset | Yes | `--caption-preset cross-post` (default, airs on >1 platform) or `shorts-only` (Shorts ONLY); or `--platform shorts|tiktok|reels|auto` (default `auto`) — `shorts` → `shorts-only`, others → `cross-post`; explicit `--caption-preset` beats `--platform` (contract D6, same as `make_ass.py`) |
| Active campaign rules | Yes if submitting to Whop | `--campaign mumford|ella|slash` + `--clip-json clip.json` (preflight) + `--required-text` if there is extra mandatory text; live audio, mandatory text, minimum duration, watermark ban — campaign brief beats this gate |

## Steps

### 1. Prepare files

Commands below `[tested]` — run 4 Dec 2026 (ffmpeg 8.1.2):

```bash
ls -la klip_final.mp4 caption.ass moments.json
```

Ensure the final filename (not `render_v7_coba.mp4`) — the QA report
records the filename as-is; an ambiguous name makes the report wrong-clip.

### 2. Run the automated gate

```bash
# [tested]
python3 scripts/qa_check.py klip_final.mp4 \
  --ass caption.ass --moments moments.json \
  --platform auto --campaign mumford --clip-json clip.json
```

Exit: `0` = PASS, `1` = FAIL, `2` = error (missing file / no ffmpeg).
Reports saved beside the video:
`klip_final_qa_report.txt`, `klip_final_qa_report.json`,
`klip_final_qa_report.md`, `klip_final_contact_sheet.png`, and
`klip_final_contact_sheet_ui.png` (contact sheet with platform UI overlay).

### 3. Read the report — fix ALL FAILs

Automated checks run by `qa_check.py` `[tested — ffmpeg 8.1.2]`:

**Check-count definition (official v0.2.0):** one check = one `check` name in
the JSON output — full v2 run = **14 names**, v3 = **20 names** (14 old +
6 new). Checks without input stay `SKIP`, not missing. Full details +
grouping: [`references/qa-checks-detail.md`](references/qa-checks-detail.md) §1.

| Check | Passes if | If FAIL |
|---|---|---|
| Duration | ≥8 s (Whop campaign minimum) `[from-repo]` | Lengthen the clip / pick a longer window |
| Resolution | 1080x1920 | Re-render `scale`+`crop` to 9:16, don't stretch |
| Codec + pix_fmt | H.264 + `yuv420p` | Re-encode `-c:v libx264 -pix_fmt yuv420p -movflags +faststart` |
| fps | 24–60 (outside that WARN) `[from-repo]` | Keep source fps |
| Audio | Present + AAC codec | Re-render with audio (`-c:a aac -b:a 128k`) |
| `blackdetect` | No black >0,5 s | Cut the black segment / fix the wrong fade |
| `freezedetect` | No freeze >1 s | Replace/cut the frozen segment |
| `silencedetect` | Total silence ≤30% of duration and single gap ≤3 s | Cut dead air, keep only dramatic pauses |
| Loudness (`ebur128`) | Integrated −14 LUFS ±2 | Re-normalize two-pass `loudnorm` to −14 LUFS `[from-repo]` |
| True peak (`loudnorm` stats) | ≤ −1 dBTP `[from-repo]` | Lower gain / `loudnorm TP=-1` |
| Clipping (`volumedetect`) | `max_volume` ≤ −1 dB (WARN −1 to −0,5 dB, FAIL ≥ −0,5 dB) | Lower gain, check SFX/music ducking |
| ASS captions | PlayRes 1080/1920, estimated bottom edge ≤ preset limit, max 2 lines/event | Raise `MarginV` / split caption chunks |
| Caption pixels (`caption_pixels`) | MEASURED glyph bottom edge in frame ≤ preset limit, max 2 measured lines | Same as above — but this is pixel evidence, not an estimate |
| Readability (`caption_readability`) | Cap height ≥30 px, contrast ≥3,0, max 2 lines | Raise `FontSize` (88 → cap ~43 px) / thicken outline / move to a dark background |
| UI overlay (`ui_overlay`) | Measured caption/hook bbox doesn't hit platform UI zones — `x_range` only glyph columns (a column counts if ≥ max(5, 15% of line height) candidate pixels; scattered bright background pixels, e.g. animal fur, don't count) | Move caption/hook out of the UI zone or switch preset to `cross-post` |
| Automated hook (`hook_auto`) | 4/4 signals (motion, hook text, audio onset <1 s, not black) — WARN if fewer, NEVER FAIL | Start from the strongest moment + hook text; final score stays with the step 5 rubric |
| Pacing (`pacing`) | No `pacing_report.py` warnings (static shot >3 s, transitions) — WARN if any, NEVER FAIL | Cut static shots / add a visual change every 1–3 s |
| Compliance (`compliance`) | Minimum duration + watermark allowed + campaign mandatory text (needs `--campaign`) | Fix per the brief — brief beats this gate |
| `moments.json` | Mandatory fields complete, `start`/`end` within duration | Complete it in `youtube-clipping` |
| Contact sheet | Frames 0, 1, 3, middle, end extracted successfully | Check ffmpeg can extract frames |

**Honest caption-check method [tested — 4 Dec 2026]:** the script now measures
text pixels in the render frame (not just the ASS estimate): luma threshold —
white glyphs (luma >200) with black outline (luma <60) within a
6 px radius, in the band around the ASS estimate. **NOT OCR** — tesseract isn't
on this VM, so letters aren't read; what's measured is bottom-edge
position, line count, and contrast. Tested: cross-post y1220–1240
(limit y1248; `g` descender reaches y1240), shorts-only y1544.
Full method + validation numbers:
[`references/qa-checks-detail.md`](references/qa-checks-detail.md) §2.
Requirement: captions must already be **burned into the video** — if not,
`caption_pixels` = WARN and only the ASS estimate applies. If
estimate and pixels conflict, trust the pixels + watch on a phone.

**What can't be fully judged automatically:** whether the hook is interesting,
whether retention holds, whether the clip feels original. `hook_auto` and
`pacing` only give heuristic signals (WARN if weak) — that's the
step 5 rubric's job. Don't claim "QA passed" from the machine report alone.

### 4. View the contact sheet (mandatory, 60 seconds)

Open `klip_final_contact_sheet.png` — 5 frames: seconds **0, 1, 3, middle,
end**. Then open `klip_final_contact_sheet_ui.png` — the same frames
with red platform-UI mock boxes (`--platform` used; `auto`
uses TikTok, the strictest). Red boxes = platform buttons/title/nav/
caption; if caption/hook enters a red box, that's what
`ui_overlay` reports — move the text out of that zone. Ask of
each frame:

1. **Seconds 0–1:** is the hook readable WITHOUT sound? (clear hook text,
   face/subject in the safe zone, not a black/blurry frame).
2. **Second 3:** does the viewer already know "what is this video about"?
3. **Middle:** are captions still inside the safe zone (not covered by UI)?
   Compare with the safe-zone guide overlay in `platform-specs.md` §2.
4. **End:** does the ending drive replay/loop, not a long outro?
5. All frames: clipped text/faces, artifacts, **distortion** (squashed/stretched people/objects, body proportions abnormal, picture not filling frame as layout intends)? Layout follows SOURCE DISPLAY aspect (ffprobe `stream_side_data=rotation`; ±90 swaps coded W/H). Blur-bg = display-landscape ONLY; display-portrait forced landscape = FAIL (aired 2026-12-12); blur bands top+bottom >25% of frame height with a display-portrait source = FAIL. Subtitles on picture, not empty blur. ffprobe 1080x1920 SAR 1:1 DAR 9:16.

If one answer is "no" — back to editing, even if the machine report PASSes.

### 5. Score the manual rubric (0–5 per item)

Score it yourself (or ask a second reviewer) **while watching the clip with
sound off AND with sound**. Score 0 = total failure, 3 = adequate, 5 = strong.

| # | Item | 0 means | 5 means |
|---|---|---|---|
| 1 | Hook (1–3 s) | Unclear what the video is | Strongest moment up front, readable without sound |
| 2 | Retention | Want to skip before second 5 | Pattern interrupt every ±2–4 s following content, no dead air |
| 3 | Captions | Unreadable / outside safe zone / >2 lines | Readable on a small phone, ≤2 lines, 3–5 words/chunk, in safe zone |
| 4 | Audio | Dialogue buried / clipping / long silence | Clear dialogue, SFX/music ducked, loudness −14 LUFS |
| 5 | Originality | Raw repost / repetitive template with no added value | Transformative edit: reframing, pacing, new context |
| 6 | Campaign compliance | Violates the brief (audio replaced, mandatory text missing, watermark) | All brief checklist items met; brief beats tactics |

**Thresholds (binding):**

- **Total <18 of 30 → back to editing, not upload.**
- **Any item = 0 → back to editing, not upload** (whatever the total).
- Total 18–23 → fix the weakest item first, then re-score.
- Total ≥24 AND `qa_check.py` PASS → may upload.

Record the score + reason for each item in the report (see § Output). A score without
a reason = doesn't count; "feels good" is not a score.

### 6. Final decision + record

- **PASS + rubric ≥24 → babu review, then upload** (owner rule
  2026-12-12, detail `../qa-checklist/SKILL.md` step 7): clip +
  3 frames + metadata to babu1/babu2/babu3 via `agent_tasks`;
  upload only when all scores ≥70; any <70 = fix named defects + resend; stuck
  watcher = wait + escalate, never bypass. Save report+verdicts.
- **FAIL / rubric <18 / an item is 0 → back to editing.** Record the failure
  (which check FAILed + rubric scores) in
  [`../clip-performance-loop/SKILL.md`](../clip-performance-loop/SKILL.md)
  so repeated failure patterns show in the weekly analysis.
- Don't upload "upload first, fix later" — a clip already aired with a
  technical defect damages the retention signals the learning loop uses.

## Output & pass criteria

- `klip_final_qa_report.txt` — PASS/FAIL verdict + per-check results + reason
  for each FAIL + fix suggestions. Verdict FAIL if ANY ONE check FAILs.
- `klip_final_qa_report.json` — same results, machine-readable
  (for tracker/learning loop), plus `total_checks`,
  `checks_by_status`, `auto_score` (PASS=1, WARN=0,5, FAIL=0 — NOT the
  manual rubric), and a `rubric_manual` skeleton (6 items, score `null` —
  filled in by a human).
- `klip_final_qa_report.md` — Markdown summary: check table + fix
  suggestions per FAIL/WARN + rubric table to fill in.
- `klip_final_contact_sheet.png` — 5 frames (0, 1, 3, middle, end).
- `klip_final_contact_sheet_ui.png` — same 5 frames + red platform-UI
  mock boxes (`--platform`; `auto` → TikTok).
- Rubric scores 0–5 × 6 items + reason per item (in the report / tracker).

**This gate's pass criteria:** `qa_check.py` verdict PASS (WARNs allowed if
read and consciously accepted) AND rubric total ≥24 AND no
rubric item = 0, AND babu1+babu2+babu3 scores all ≥70. One unmet
requirement = not passed yet.

## Traps

- **QA report from an old render used for a new file.** Same filename,
  different content. Always re-run after re-rendering.
- **Captions "look safe" in the editor but FAIL on a phone.** The editor uses
  libass's default PlayRes (384x288) if the ASS isn't explicitly 1080/1920 —
  `FontSize` scaled ±6,67x `[from-repo]`. Always check PlayRes + contact sheet.
- **Wrong caption preset.** Cross-post clip checked with the
  `shorts-only` preset (false pass on TikTok/Reels) or vice versa. Default =
  `cross-post` if unsure.
- **Loudness measured from the file BEFORE loudnorm.** Order: render →
  loudnorm → QA. QA on a pre-loudnorm file measures the wrong numbers.
- **Blackdetect false positive on deliberate dip-to-black.** Black
  0,15–0,3 s (transition) is WARN, not FAIL — FAIL threshold >0,5 s.
  Conversely, a wrong fade in+out makes the video almost fully black/white
  — that's FAIL and must be fixed, not accepted.
- **Sound "sounds fine" on laptop speakers.** Clipping and buried dialogue
  only become audible on a phone / earphones. Trust the numbers
  (`volumedetect`, `ebur128`), not ears on one device.
- **Contact sheet not opened.** The automated gate does NOT judge the hook.
  Skipping step 4 = skipping half the gate.
- **Rubric scored while reading the script, not watching.** Score while
  watching the clip muted + with sound, like a first-time viewer.
- **Pixel measurement run on a video whose captions aren't burned yet.**
  `caption_pixels` becomes WARN (not FAIL) and `ui_overlay` falls back to the
  ASS estimate — the gate looks passed with no pixel evidence.
  Always QA the `clip-production` render output (ASS already burned).
- **`hook_auto`/`pacing` WARN read as "passed".** They indeed
  never FAIL (heuristic), but WARN there means "weak signal,
  check manually" — not "safe". Read the signal details before uploading.

## Ethics prohibitions (explicit — apply to this skill)

- NO fake engagement / fake views — QA must not be used to
  polish clips whose views were bought.
- NO misleading titles/thumbnails — the rubric hook is judged from the clip's
  actual content, not unkept promises.
- NO reposting others' videos without transformation (rubric item 5 = 0).
- NO copyrighted music without permission.
- NO mass AI "slop" content (repetitive templates with no added value).
- NO false claims on campaign forms.
- NO storing / guessing / resending login codes / OTPs.
  Login is always done by the account owner; this gate never
  asks for or uses credentials.
- Don't write "guaranteed FYP/viral" in QA reports or anywhere.

## References

- Platform numbers + safe zone + loudness:
  [`../../references/platform-specs.md`](../../references/platform-specs.md)
- Copyright, originality, ethics:
  [`../../references/policies.md`](../../references/policies.md)
- Caption presets + configuration:
  [`../../config.example.yaml`](../../config.example.yaml) and caption presets
  [`../clip-production/references/caption-preset.md`](../clip-production/references/caption-preset.md).
- Gate script: [`scripts/qa_check.py`](scripts/qa_check.py)
  (stdlib + ffmpeg/ffprobe; PIL + numpy optional for pixel measurement;
  calls `pacing_report.py` for the pacing check).
- Pacing: [`../editing-advanced/scripts/pacing_report.py`](../editing-advanced/scripts/pacing_report.py)
  (binding location — called by `qa_check.py` with `--video`).
- Platform UI zones (mock overlay): `../../docs/RESEARCH-2026-12.md` §1.2
  (ad templates + organic Shorts measurements Nov 2026).
- Campaign rules (`compliance` check):
  [`../whop-clip-ship/references/preflight-checklist.md`](../whop-clip-ship/references/preflight-checklist.md)
  §2–§5 (C3/C4/M1/E1/E3/E4/E5).
- Moment research + `moments.json`: `../youtube-clipping/SKILL.md`
- Render + ASS captions + loudnorm: `../clip-production/SKILL.md`
- QA failure recording + weekly analysis:
  [`../clip-performance-loop/SKILL.md`](../clip-performance-loop/SKILL.md).
