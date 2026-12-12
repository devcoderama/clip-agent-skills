---
name: troubleshooting
description: "Symptom to cause to fix table for clipping work — expired login session, ffmpeg render errors, subtitle drift, rejected submit, sticky karaoke color, loudnorm true-peak overshoot, whoosh timing shift, YouTube daily upload limit on new channels, wrong channel in browser profile. Use whenever a step fails, before retrying."
version: 0.1.0
last_verified: 2026-12-12
---
> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

# Troubleshooting — Symptom → Cause → Fix

> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` =
> old claim, not re-tested; `[needs-verification]` = not yet
> confirmable. Dates are verification dates (2026-12-12 unless
> stated). Campaign/platform rules beat any fix here.

## When to use

- Any step fails: render, QA, upload, submit, login. This is step 5
  (error handling) of the agent protocol in `CONVENTIONS.md`
  (verified 2026-12-12).
- Before retrying anything: find the symptom below, apply the fix
  once, re-check. Same failure twice = stop and report (step,
  error message, last state, follow-up options). Never retry the
  identical command hoping for a different result.

## Table

| Symptom | Likely cause | Fix |
|---|---|---|
| Login session expired / login page appears mid-task | Platform session timed out `[from-repo]` | Stop. Ask the account owner to log in again. Never bypass, never store/guess/resend passwords or OTP codes (verified 2026-12-12) |
| ffmpeg render error / empty output file | Wrong filter syntax, missing input, or unsupported codec `[from-repo]` | Re-run without `-v error` and read the first error line; verify input exists and probes clean (`ffprobe` per qa-checklist); fix one thing, re-render |
| Subtitles drift / captions out of sync | Word timings from a different cut, or ASS PlayRes not explicit 1080x1920 (libass default 384x288 scales FontSize ±6,67x) `[from-repo]` | Regenerate timings from the final cut; set `PlayResX=1080`, `PlayResY=1920`; re-check sample frames (qa-checklist step 3) |
| Karaoke: every word after the active word turns yellow and stays yellow | ASS `\t` transform tag is sticky in libass — colors every word after the tag, persists past its time `[tested]` | Never use `\t`. One Dialogue event per word, recolor only the active word (`\1c`); optional pop `\fscx112` is tested without `\t`. `clipcore ass` does this by construction (verified 2026-12-12) |
| Loudnorm passes LUFS but true peak overshoots (TP > -1 dBTP) | `alimiter` default `level=true` adds makeup gain after loudnorm; loudnorm can also resample to 96 kHz `[tested]` | Always `alimiter=limit=-1.5dB:level=false` + `aresample=48000` after loudnorm (verified 2026-12-12). AAC encode raises TP ~+1,5 dB — tame source transients instead of forcing a lower TP cap `[tested]` 8 Dec 2026 |
| Whoosh SFX lands early / timing inconsistent (~40–130 ms) | MP3 decoder priming shifts each whoosh; AAC re-encode noise also hides bursts when verifying `[tested]` | Convert whoosh MP3 → WAV before mixing; build one whoosh track (adelay + amix); verify on PCM difference, not AAC diff (verified 2026-12-12) |
| Submit rejected | Mandatory text/hashtag missing, wrong channel submitted, duration under campaign minimum, or rules changed since `campaign-rules.md` was written `[from-repo]` | Read the rejection reason verbatim; re-open the live campaign page and compare rules (protocol step 3); fix the named item only; log reason in performance-tracking. Never resubmit unchanged |
| Upload blocked: daily limit on a new channel | New/unverified YouTube channel hit its daily upload limit `[from-repo]` | Do not force retries. Record the limit-hit time (Daily Report column K, `docs/SHEETS-FORMAT.md`), defer the upload, report. Phone verification is the owner's decision (verified 2026-12-12) |
| Wrong channel active in YouTube Studio | Studio defaults to the account's main channel, or channels were switched inside one profile `[tested]` | 1 channel = 1 dedicated browser profile (fixed rule, owner decision 10 Dec 2026). Open that channel's profile, pick the target channel once, verify active channel before any upload/delete/reply. Never switch channels inside one profile |
| QA FAIL: caption outside safe zone | Wrong caption preset (shorts-only y1500–1560 used for cross-post, limit y≤1248) `[tested]` | Switch preset to cross-post, raise `MarginV`, re-render, re-run qa-checklist (verified 2026-12-12) |
| Clip stuck at tiny views after 24h | Judged too early, or distribution vs hook problem `[from-repo]` | Wait for the 48-hour verdict vs own-channel median; diagnose in Studio (`Shown in feed` vs `How many chose to view`) per performance-tracking. Do not delete/re-upload on the 24h number |

## Steps on any failure

1. Stop the pipeline at the failed step; keep inputs and logs.
2. Match the symptom in the table; if absent, read the raw error
   message first — do not guess.
3. Apply one fix, re-run the failed step, re-run the QA checklist
   if the clip file changed.
4. Still failing: report step, exact error message, last
   `state.json` state, and follow-up options (protocol step 5).
5. Log the failure + fix in performance-tracking `notes` /
   `qa_result` so repeats show as a pattern.

## Example output

```text
FAILURE REPORT — 2026-12-12
Step: loudnorm (render pipeline)
Error: clipcore loudness FAIL — integrated -12.64 LUFS, TP -0.02 dBTP
Cause: alimiter default level=true added makeup gain [tested]
Fix: alimiter=limit=-1.5dB:level=false,aresample=48000, re-render
Re-check: PASS -14.10 LUFS, TP -1.44 dBTP
State: state.json updated, clip not posted yet
```

## Common mistakes

- **Retrying login with stored/guessed credentials.** Owner logs
  in; agents never handle passwords/OTP.
- **Fixing three things at once.** One fix per retry, or the cause
  stays unknown.
- **Resubmitting a rejected clip unchanged.** Read the reason,
  verify live rules, change the named item.
- **Switching channels inside one browser profile** to "save
  time" — breaks the 1 channel = 1 profile rule.
- **Deleting a stuck clip at 24h.** Verdict point is 48h.
- **Reporting "it failed" without step/error/state.** Protocol
  step 5 requires all four fields.

## References

- Agent protocol: [`../../CONVENTIONS.md`](../../CONVENTIONS.md)
- QA checklist: [`../qa-checklist/SKILL.md`](../qa-checklist/SKILL.md)
- Performance log:
  [`../performance-tracking/SKILL.md`](../performance-tracking/SKILL.md)
- Subtitle styles / karaoke rules:
  [`../clip-production/references/subtitle-styles.md`](../clip-production/references/subtitle-styles.md)
- Encoding + loudnorm lessons:
  [`../clip-production/references/encoding.md`](../clip-production/references/encoding.md)
- Browser profile rule:
  [`../konten-com/SKILL.md`](../konten-com/SKILL.md) Step 4
- Daily report columns (upload-limit time):
  [`../../docs/SHEETS-FORMAT.md`](../../docs/SHEETS-FORMAT.md)
