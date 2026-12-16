---
name: daily-autopilot
description: Run the full clipping operation automatically every day — capacity planning per channel count, campaign and budget check, production with viral strategy inside the brief, 3-reviewer QC gate, scheduled manual uploads, submit checks, comment replies, and daily reporting. Use when setting up or running the daily campaign loop for one or many channels.
version: 1.0.0
last_verified: 2026-12-17
---

# daily-autopilot

> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).
> Loop detail + state schema: [references/daily-loop.md](references/daily-loop.md).
> Channels: `skills/channel-management/SKILL.md`.
> Platforms: `skills/platform-router/SKILL.md`.

## 1. Capacity first

Daily clips = `unverified channels × 1 + verified channels × 2`.
Produce exactly capacity for the main campaign **plus** a full
backup batch for the next campaign. Unique angle per channel;
recycled material must be a genuinely different edit.

## 2. Viral strategy, inside the brief [tested]

Campaign rules are number one; strategy fills the space they leave:

1. **First-second conflict/surprise hook**; frame 0 shows face +
   hook text where material allows. The feed autoplays — frame one
   beats thumbnails.
2. Complete story: effort → surprise → price → payoff, only where
   the brief allows price/story claims. Never invent price, promo,
   or testimonial.
3. Concrete title with safe comment bait (a correctable detail,
   a choice question). Description complete, ends with a question.
4. Question comment: pin on verified channels, unpinned otherwise.
5. Related video on verified channels; same-language comment
   replies the same day (channel-management §5).
6. Duration: brief silent → 11–30s sweet spot; brief sets duration
   → minimum allowed.
7. Karaoke captions: exactly one coloured word at a time (one
   dialogue event per word, active word yellow). Loudness −14 LUFS.
   Original audio ducked under narration; AI voice only where the
   brief allows it — AI-banned campaigns use original audio only.

## 3. Production + QC gate

- Render batch >1 video on **all available free VMs in parallel**,
  split the batch; main VM is fallback only. Free VMs: no GitHub,
  no personal data/credentials; copy results back, upload from main.
- **QC: three independent reviewers, every score ≥80**, plus frame
  QA (hook readable, CTA exact, one yellow karaoke word, aspect
  1080×1920 undistorted, duration, loudness, JSON metadata complete).
- Below gate: fix the named defects, re-render, re-review. Never
  upload below gate to fill a slot — reupload a stuck QC-passed
  clip to a different channel instead (never its origin channel,
  never submitted/approved/appealed videos).
- Passed clips go to Drive `vidio/` (worker subfolders), named
  `HHMM-DD-MM-YYYY-channel-campaign.mp4/.json`, daily sheet rows
  written, upload schedules set — the day before airing.

## 4. Daily loop (local time)

| When | Job |
|---|---|
| Day before 13:00 | Live brief/budget/queue check, decide tomorrow's campaign, produce + QC batch, sheet + schedules |
| Slot −7 min | Budget check; ≤10%/full queue → backup campaign; tell workers explicitly |
| Slot | Manual publish-direct per channel/profile, question comment, pin if verified, related video, daily row, trash Drive pair |
| Slot +5 min | Verify every channel aired (link in sheet); remind missing workers, follow up +15 min |
| +2/+6/+12/+24/+36/+48h | Comment checks/replies per video |
| +15h / +20h | Views check; submit ≥min (early ≥800); stuck unsubmitted at +20h → delete + mark |
| Daily | Analytic sync: status/views/est payout to sheet + database; earnings read-only, never auto-withdraw |

## 5. Team protocol

- Lead agent owns production, QC, campaign decisions, submit, and
  the command board (shared sheet: task rows with owner, status
  pending → in_progress → done/failed, result, update time; colour
  per worker, wrapped text, readable row height).
- Workers own their channels/profiles, upload at slots, write daily
  rows, reply comments 48h. Worker tasks are credential-free.
- A lead instruction on the board is an owner order: execute without
  re-confirmation. Stop only for password/OTP, a written-rule
  conflict, or a genuinely blocked step — report facts + attempts.
- Numbers always name source + check time. Projections are not
  cash; running views are not income until they close.

## 6. Guardrails

- No viral promise; report measured signals only.
- No bot views, no reupload of others' clips, no misleading edits.
- Campaign/platform policy beats growth tactics, always.
- Expired facts (budget 24h, rules 7d, specs 120d) are re-checked
  live before use.
