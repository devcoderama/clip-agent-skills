---
name: channel-management
description: Manage many YouTube clipping channels safely — one browser profile per channel, phone-verification upload limits, slot scheduling, pinned question comments, related video, comment replies, and per-operator email isolation. Use when adding a channel, planning daily slots, uploading, or doing any YouTube Studio work.
version: 1.0.0
last_verified: 2026-12-17
---

# channel-management

> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).
> Schedule matrix + worked examples: [references/schedule-matrix.md](references/schedule-matrix.md).

## 1. Golden rules [tested]

1. **1 channel = 1 browser profile.** Never work two channels in one
   profile, never use "Switch account" inside a profile for upload,
   delete, comment reply, or branding. Channel switching inside one
   profile looks like spam and suppresses distribution.
2. **Verify the active channel before every Studio action** (name +
   handle). Wrong or unsure channel: stop, report, do not upload.
3. **Manual publish-direct at the slot.** Never use YouTube's schedule
   feature; scheduled Shorts can stick with no distribution.
4. **Separate Gmail per operator.** Each worker/operator holds their
   own channels under their own Gmail. The campaign-platform payout
   account stays ONE account owned by the owner, so payout and
   leaderboard never split. Never log into the payout platform with a
   worker Gmail; never create a second payout account.
5. **Credentials never in chat, sheets, or repos.** Passwords, OTPs,
   and phone codes are entered by the account owner only.

## 2. Upload quota by phone verification [tested]

| Channel state | Uploads/day | Pin question comment | Related video |
|---|---|---|---|
| Not phone-verified | **1** | No | No |
| Phone-verified | **2** | Yes | Yes |

- Verified channels: 2 uploads/day, gap **6–12 hours**, all inside
  the **06:30–20:00** local window. Pattern: first slot in the
  morning, second slot +12h (06:45 → 18:45, 07:00 → 19:00).
- Same/nearby times are fine across **different channels in
  different profiles**; stagger channels of the same operator.
- Daily capacity = `unverified × 1 + verified × 2`. Plan production
  to capacity, never above it.
- Phone verification: one number verifies at most 2 channels/year.
  Cooldown stacks per attempt and across channels on one Google
  account — after a "too many attempts" error, stop 48–72h, then
  one channel, one attempt. Never spam resend.

## 3. Add a channel (checklist)

1. Read the channel registry sheet first (name, handle, channel ID,
   profile ID, Gmail, verification state, prime-time slots). No
   duplicate channel, handle, or profile.
2. Create a dedicated browser profile for the channel; sign in with
   the operator's Gmail; create/claim the channel; set name, handle,
   avatar, banner.
3. Record channel ID + profile ID + Gmail in the registry.
4. Connect the channel to each campaign platform
   (`skills/platform-router/SKILL.md`) from the owner's payout
   account. A connected channel needs no new Google login at submit
   time — the lead submits from the payout account.
5. Phone-verify when the owner supplies number + code; update the
   registry the same day (quota changes 1 → 2).
6. Advanced-features verification can block extra brand channels
   (history wait, selfie video, or ID). That decision is the
   owner's; work with the channels that exist meanwhile.

## 4. Per-upload routine

1. Live-check campaign budget + queue before upload
   (`skills/platform-router/SKILL.md` §4). Budget ≤10% remaining,
   exhausted, or queue full → upload the prepared backup-campaign
   clip for the same channel/slot instead.
2. Verify active channel in its own profile.
3. Upload manual publish-direct at the slot; metadata exactly from
   the clip's JSON package (title, description, hashtags, tags).
4. Post the question comment from the JSON. **Pin it only if the
   channel is phone-verified.** Never pin someone else's comment.
5. Verified channels: set **related video** to the channel's
   previous/viral video on the same campaign when the brief allows.
6. Write the daily-report row immediately: link, exact air time,
   status `Belum Submit` (not submitted). Report link + air time.
7. Trash the Drive MP4+JSON pair after airing so the upload folder
   stays clean. File naming: `HHMM-DD-MM-YYYY-channel-campaign`.

## 5. Comments (48 hours)

Schedule checks at **+2, +6, +12, +24, +36, +48 hours** from exact
air time, per video, in the channel's own profile only.

- Reply in the commenter's language (Javanese → Javanese,
  Indonesian → Indonesian, English → English), short and natural.
- Never reply to your own question comment, never double-reply,
  never promise giveaways/discounts/prices outside the brief.
- Report replies per video per check, or 0.

## 6. Daily report + registry

- One daily sheet per date in the dated Drive folder, never root.
- Columns: date, campaign, platform, AI/operator, channel, title,
  link, views, check time, status, submit time, est payout, min/full
  CPM views, notes/source, status date, payout date.
- Indonesian-locale Sheets formulas use semicolons:
  `=HYPERLINK("url";"text")`.
- After any status change, sync sheet → database and read back.

## 7. Failure handling

- Daily upload limit hit: stop, report the exact message + time.
  Do not retry repeatedly or hop profiles to dodge the limit.
- Stuck scheduled upload: take over manually in the visible browser
  at once; the slot must not slip.
- Wrong active channel: stop before touching anything; report
  active vs expected channel.
