---
name: konten-com
description: Work clipping campaigns on konten.com (Indonesian clipper marketplace, paid in Rupiah per 1.000 views) — pick a campaign, read the brief, make a Shorts clip from official material, post on KlipIndo, submit, and monitor admin review. Use when picking or working a konten.com clipping campaign, submitting a clip, or troubleshooting login and submissions.
version: 1.4.0
last_verified: 2026-12-17
---

# konten-com

> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

## 1. Purpose

Turn one active konten.com clipping campaign into one YouTube Shorts
clip that passes admin review, airs on the KlipIndo channel, and is paid in
Rupiah per 1.000 views.

- **One campaign = one clip, one platform.** One video may only be
  submitted to ONE platform (YouTube Shorts) and ONE campaign.
- **The brief above all.** Mandatory narration, closing CTA, duration, material, and
  forbidden segments are set by the campaign brief — not producer taste.
- **Paid by views, not promises.** Paid from 1.000 views (CPM Awal);
  full CPM from 10.000 views. Once the threshold is reached, ALL views since
  posting count retroactively `[tested]`.
- **Not Whop.** Whop/Content Rewards campaigns (dollars, Content Rewards)
  use `whop-clip-ship`, not this skill.

## 2. When to use

**Use when:**

- Picking the next konten.com campaign from the rotation (`campaign-rules.md`).
- Reading a campaign brief and preparing material before production.
- Making a clipping clip from official campaign material (TikTok/Drive).
- Posting the clip to KlipIndo and submitting to konten.com.
- Monitoring review status (Pending → Approved/Rejected) and computing payout.
- Troubleshooting konten.com login or a failed submission.

**Do NOT use when:**

- Whop/Content Rewards campaign → `whop-clip-ship`.
- General clipping with no campaign (Speed/MrBeast/Windah) → `youtube-clipping`
  + `clip-production`.
- Making your own content (UGC) → this skill is ONLY for clipping (official
  campaign material), not self-made video.
- Computing performance of all clips across platforms → `clip-performance-loop`.

## 3. Input

| Input | Description |
|---|---|
| Target campaign | Campaign name + rate + min views + max views (see `campaign-rules.md` §1) |
| Campaign brief | konten.com brief page — read IN FULL before production |
| Official material | TikTok clip / Drive folder from the brief (optional if the brief says so) |
| KlipIndo channel | YouTube Shorts @KlipIndo-u2r — konten.com account connected via Google |
| Posting date | Submit MUST be within 24 hours after posting |
| `references/submission-tracker.csv` | Submission log (status, views, payout) |

## 4. Steps

### Step 1 — Pick a campaign from the rotation

1. Open `campaign-rules.md` §1 (rotation table, sorted highest rate →
   lowest, clipping-only, YouTube Shorts).
2. Take the next campaign in the rotation — do not repeat the same
   campaign two days in a row.
3. **Campaign-switch rule** `[tested]`: if the running campaign's clip is
   STUCK below min views (e.g. Teh Pucuk clip 3 < 1.000 views),
   the next campaign switches to the following one in the rotation
   (decision 6 Dec 2026: Teh Pucuk → Miranda). The "STUCK" verdict
   is at 48 hours, not 8 hours (Dec 2026 research: Shorts distribution runs
   in 24–72 hour waves; see `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §2).
4. Check the campaign is still **active** and its budget not exhausted on the konten.com campaign list page. Fact TTLs: budget/slots 24h, campaign rules 7d, platform specs 120d; expired/`fact_status: stale` facts need a live re-check.

### Step 2 — Read the brief in full

1. Open the campaign brief page and read ALL of it: mandatory narration,
   CTA, big idea, duration, hashtags, material, bans.
2. Note what MUST be in the clip:
   - **Mandatory narration** (exact sentence, if the brief sets one).
   - **Exact closing CTA** (closing sentence, if the brief sets one).
   - **Mandatory opening/closing** (e.g. Miranda: open by thanking
     Mindie + naming "Miranda Color Corner"; close with an appreciation
     sentence).
   - **Mandatory numbers** (e.g. Miranda: 4.500+ visitors, 250+ free hair
     coloring — use the REAL numbers from the brief).
   - **Mandatory hashtags** (if any; Teh Pucuk: NO hashtags).
3. Note what is FORBIDDEN: forbidden material segments (with timestamps),
   forbidden claims (price, availability outside the region, fake
   testimonials), competitors, and whether AI is banned (Teh Pucuk: AI FORBIDDEN —
   original footage + audio only).
4. Download the official material (TikTok/Drive) and note moments already used in
   previous clips — **do not reuse the same moment** for the next
   clip in the same campaign.

### Step 3 — Make the clip (KlipIndo standard)

Format and quality used by all KlipIndo clips `[tested]` (Teh Pucuk
clips 1–3 + Miranda clip 1):

- **Format:** 1080×1920, 30 fps, vertical 9:16.
- **Target duration:** the campaign brief's duration rule ALWAYS wins. If the brief
  sets NO duration rule, use 11–25 seconds (Dec 2026 research:
  best performance for small channels `[needs-verification]`); avoid the 31–90 second
  dead zone where possible. Example: Miranda 20–120 seconds →
  take 20–25 seconds, staying inside the brief range.
- **Hook in the first 1–2 seconds** — most engaging text + visual up front.
- **No silent gap > 2 seconds** — cut dead air, fill with SFX/music.
- **SFX at every transition.**
- **Karaoke: ONE Dialogue event per word**, full line, only the active word
  colored (yellow, via `\1c`) — **`\t` FORBIDDEN** (sticky: color
  sticks to following words — proven broken in the Windah +
  Teh Pucuk batches) and **`\k` + `\2c` also proven problematic**; use
  neither. Frame-verify: exactly 1 yellow word per karaoke frame.
- **Per-segment frame QA** before the final render — check each segment: exactly
  1 yellow word per karaoke frame, readable text, no glitches.
- **Loudness target −14 LUFS, TP ≤ −1,5 dBTP** `[tested]` (Teh Pucuk clip 3:
  −14,27 LUFS / TP −1,37 dBTP; Miranda clip 1: −14,08 LUFS / TP −2,78 dBTP):

```bash
ffmpeg -i input.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=-1.5dB:level=false,aresample=48000 -c:v copy output.mp4
```

  AAC lesson `[tested]` (Teh Pucuk clip 6 §7 + clip 7 §7, 8 Dec 2026):
  AAC 192k encoding raises true peak ~+1,5 dB — for peaky mixes,
  tame source transients first (segment volume), do NOT force it through an ever-lower
  TP cap (ruins loudness + worsens AAC ringing).
  Detail: `../clip-production/references/encoding.md` §2.

- **Caption + question comment** on every clip (a question inviting
  replies). **Do NOT pin** — pinning needs phone-number verification
  (channel-owner decision).
- **Mandatory originality layer (OFFICIAL YouTube fact 1 Oct 2026 — see
  `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §5 + `references/policies.md`
  §1):** descriptive narration that only explains what is visible on
  screen does NOT count for YouTube as added value; captions +
  audio normalization do not either. Every clip needs at least 2 original
  layers: (a) our opening claim/question (5–10 seconds,
  arguing/explaining/rebutting — not describing the clip),
  (b) our conclusion at the end, with campaign material as evidence.
  Mandatory narration + brief CTA are STILL used exactly — the originality
  layer is designed around them, not replacing them (campaign rule wins).
- Render production via `clip-production` (this skill governs the campaign, not
  rendering).

### Step 4 — Post to KlipIndo (YouTube Shorts)

1. **Verify the active channel in YouTube Studio BEFORE uploading** — Studio
   often defaults to the wrong channel. The correct channel: **KlipIndo**
   (@KlipIndo-u2r).
2. **1 YouTube channel = 1 browser profile — FIXED RULE `[tested]`
   (repo-owner decision 10 Dec 2026).** Each clipping channel has
   ONE dedicated browser profile (profile ID recorded in `config.yaml` →
   `browser_profiles`, not in the skill). Do NOT use the `default` /
   shared profile and do NOT use "Ganti akun" to switch channels inside
   one window/profile — YouTube treats channel-hopping in 1
   profile as spam and suppresses view traffic `[needs-verification]`
   (YouTuber-community claim, not independently verified — the rule
   still applies). Applies to ALL YouTube work: uploading, deleting
   videos, replying to comments, branding, and all YouTube Studio management.
   Uploads stay sequential (one at a time), not parallel. If the profile
   opens with the Google account's main channel active (not the target
   channel), pick the target channel ONCE at session start, verify,
   then work only as that channel.
3. Title + description + tags follow the brief (exact product name, hashtags
   if the brief requires them, NO hashtags if the brief forbids them).
4. **Upload spacing:** do not upload close to the previous upload on the
   same channel (spam risk) — leave a gap of a few hours, unless the
   channel owner says release immediately.
5. After it airs, record URL + posting time — that time sets the
   24-hour submit limit (platform) AND the 15-hour window (submit rule §4
   Step 5).

### Step 5 — Submit to konten.com (WITHIN 24 HOURS, AFTER MIN VIEWS WITHIN 15 HOURS)

**Universal 15-hour submit rule `[tested]` (repo-owner decision
7 Dec 2026, strengthened 16:35 — applies to konten.com AND Whop):**
submit ONLY after the video reaches the **campaign min views WITHIN 15 hours
after posting** (Teh Pucuk 1.000, Miranda 500, King Cello 1.000,
Milkow 1.000). If it does not hit min views within 15 hours → **do NOT
submit automatically** — report the numbers to the repo owner and wait for
their decision. The platform's hard limit stays 24 hours after posting; this
15-hour rule is STRICTER and is the one the agent uses.

1. Log in to konten.com (Google — KlipIndo channel-owner account).
2. Open the campaign page → submit the video with the YouTube Shorts URL.
3. Confirm "Selamat video kamu telah berhasil tersubmit" appears.
4. Check the "Video Kamu" tab: status **Pending**, "Min. Views Approve" filled
   (e.g. 1/1K), views starting to count.
5. Record the submission in `references/submission-tracker.csv` (campaign,
   platform, title, URL, posted_at, submitted_at, status Pending).
6. **Do NOT edit/delete the video after submitting** — and do not delete before
   the campaign ends.

### Step 6 — Monitor review + payout

1. **Admin review starts after the video reaches min views** — before that,
   status stays Pending even if submitted.
2. Admin review ~1 working day after min views is reached `[tested]`
   (Teh Pucuk clips 1+2: review due Monday 7 Dec 2026).
3. **konten.com view numbers LAG YouTube** (periodic sync;
   Teh Pucuk clip 1: YouTube ~29,7 rb vs konten.com 18.243 on
   6 Dec 2026) — the payment basis is konten.com views, not the momentary
   YouTube number.
4. After the decision (Approved/Rejected), update the tracker: status,
   views, actual payout.
5. **Compute payout:** views ÷ 1.000 × NET rate (rate × 80%). Example
   `[tested]`: Teh Pucuk clip 1, 29.872 views × Rp6.400/1K = Rp191.181.
6. **Withdrawal:** balance withdrawable if ≥ Rp50.000; flat Rp10.000 fee;
   max Rp10.000.000/day, Rp50.000.000/month.

## 5. Output & pass criteria

| Output | Pass criteria |
|---|---|
| Chosen campaign | In the rotation, active status, not yesterday's repeat |
| Final clip | 1080×1920 30fps, duration follows the brief (prefer 11–25 sec if the range allows), hook 1–2 sec, originality layer (claim + conclusion), no silent gap > 2 sec, loudness −14 LUFS, frame QA passes |
| Brief fulfilled | Mandatory narration + exact closing CTA + mandatory opening/closing + real numbers + hashtags per brief; NO forbidden segments |
| Post | Airs on KlipIndo (not another channel), title/description/tags per brief |
| Submission | Submitted within 24 hours AND after min views reached within 15 hours (15-hour rule §4 Step 5), Pending status on konten.com, recorded in tracker |
| Review | Approved/Rejected decision recorded in tracker with payout |

## 6. Traps

| Trap | Explanation |
|---|---|
| One video = ONE platform only | The same video submitted to 2 platforms (e.g. YouTube + TikTok) = hard violation, ban risk |
| Deleting the video before the campaign ends | FORBIDDEN — the video must stay up until the campaign ends |
| Another platform's watermark | FORBIDDEN — the video must not carry a TikTok/other-platform watermark |
| Account not your own | FORBIDDEN — konten.com account + channel must belong to the same owner |
| Edit/delete after review | FORBIDDEN — after review, the video must not be edited or deleted |
| Re-uploading content already distributed on konten.com | FORBIDDEN — content previously distributed on konten.com must not be re-uploaded |
| Submit > 24 hours after posting | Late submission — ALWAYS submit within 24 hours after posting |
| Submit before min views reached within 15 hours | Automatic submit FORBIDDEN — universal 15-hour rule (§4 Step 5): a video below min views within 15 hours = report the numbers to the repo owner, wait for a decision. Premature submit = review does not run + submit slot wasted |
| AI in a campaign that bans it | Teh Pucuk: AI FORBIDDEN (original footage + audio only; text overlay allowed). Check each campaign's brief — the rule is per campaign |
| Descriptive narration only | YouTube 1 Oct 2026: voice-over that only describes screen content does NOT count as added value — the clip needs an original commentary layer (claim + conclusion); see Step 3 |
| Using forbidden segments | Teh Pucuk: anakmamii_7 t=27–31 ("Bandung"), ninoniagaragara t=29,4–46,2 (price "7.000/jam"), adityadarmawan33 t=37–41,6 ("gratis om") — using these segments = brief violation |
| Reusing a previous clip's moment | The same moment used in 2 clips in one campaign = clips feel duplicated; log used moments in the clip report |
| Pinning a comment | Pin the question comment ONLY on phone-verified channels; unverified channels post it unpinned (channel-management §2) |
| konten.com vs YouTube view numbers differ | Normal — konten.com syncs periodically and lags; payment basis = konten.com views |
| Availability claims outside the brief region | Teh Pucuk: Jabodetabek only — do not claim availability outside it |
| `\t` in karaoke | Sticky — color sticks to following words; use ONE Dialogue event per word |

## 7. Golden Rules

1. **Read the brief in full BEFORE production** — mandatory narration, CTA,
   forbidden segments, and AI rules are all in the brief.
2. **One video, one platform, one campaign** — no exceptions.
3. **Submit at min views (early at ≥800 when min is 1.000), checks at
   +15h/+20h, deadline 24h after posting** (platform-router §6).
   Budget ≤10%/exhausted/full queue at upload time = backup campaign
   clip instead (platform-router §4). Running views are not money.
4. **Do not delete, do not edit after submitting** — until the campaign ends.
5. **Net = 80% of the rate** — compute payout with the NET rate, not the gross
   rate.
6. **Review needs min views first** — a clip below min views is not
   reviewed, however long you wait.
7. **A new moment for every clip** — moment stock runs low; log what was
   used and do not repeat.
8. **Verify the active channel before uploading** — KlipIndo, not another
   channel.
9. **Clips must have an originality layer** — opening claim/question +
   our conclusion; descriptive narration alone is not enough (YouTube
   1 Oct 2026). The brief still wins: the originality layer is designed
   around the mandatory narration, not replacing it.

## 8. References

- `campaign-rules.md` — campaign rotation, rates, per-campaign briefs
  (Teh Pucuk, Miranda), general konten.com rules.
- `references/teh-pucuk-brief.md` — Teh Pucuk Harum
  Lychee Bliss brief summary (mandatory narration, CTA, material, forbidden segments).
- `references/miranda-brief.md` — MIRANDA HAIR COLOR —
  THANK YOU, MINDIE! brief summary (mandatory opening/closing, numbers, hashtags).
- `references/submission-tracker.csv` — log of all KlipIndo submissions
  (status, views, payout).
- Campaign list: https://konten.com/clipper-campaigns
- KlipIndo channel: https://www.youtube.com/@KlipIndo-u2r
- konten.com login: Google (KlipIndo channel-owner account).
