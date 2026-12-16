---
name: platform-router
description: Route clipping work across campaign platforms — konten.com, Wefluence, Clippo, Ternak Klip, Whop — connect YouTube channels to each platform, read each platform's brief and rules live, compare rate/min-views/budget/queue, and switch campaigns before budget runs out. Use when choosing a campaign, connecting a channel, or reading platform rules.
version: 1.0.0
last_verified: 2026-12-17
---

# platform-router

> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).
> Per-platform detail: [references/platforms.md](references/platforms.md).
> Deep workflows: `skills/konten-com/SKILL.md`, `skills/whop-clip-ship/SKILL.md`.

## 1. Platforms at a glance

| Platform | URL | Notes |
|---|---|---|
| konten.com | https://konten.com | IDR per 1.000 views, budget % + queue shown live |
| Wefluence | https://wefluence.app | Brand clipping campaigns; verify live |
| Clippo | https://app.clippo.id | Rate per 1.000 views; conversion cut applies |
| Ternak Klip | https://ternakklip.com | IG/Threads proven; YouTube per campaign |
| Whop Clip Ship | https://whop.com | USD, Content Rewards; one channel only |

Platform facts go stale fast. Every rate, budget, quota, and rule
below is a starting point — **read the live brief before producing
or uploading**, every run, every slot.

## 2. Connect a channel to a platform

Generic flow, exact labels differ per platform:

1. Owner logs into the platform payout account (one account total).
2. Open connected-accounts / social-accounts settings → add account
   → choose YouTube (or TikTok/Instagram) → authorize the channel's
   Google account in that channel's own browser profile.
3. Confirm the channel handle appears in the connected list; record
   platform + handle + date in the channel registry.
4. Rules that bite: one social account connects to only one payout
   account; one person holds one payout account; connected channels
   submit without a new Google login.
5. Never create a second payout account to dodge a limit, never
   connect a channel you do not operate, never share credentials
   with workers — workers upload, the lead submits.

## 3. Read the brief like a contract

Before production, extract and write down, from the live brief:

- Rate per 1.000 views, min views to get paid, full-CPM views,
  max views per video, submit quota per account/day.
- Duration rule. No duration in brief → sweet spot **11–30s**.
  Duration in brief → use the **minimum allowed**.
- Mandatory CTA/hashtags/tags, verbatim. Big idea. Material links.
- AI ban? Original-audio only? Watermark/bio/overlay rules?
- Forbidden: competitor mention, invented price/promo/testimonial,
  availability claims outside the brief's region, exaggerated claims.
- Submit deadline after posting, keep-public verification days.
- Budget remaining % + budget queue state.

**The brief beats every growth tactic.** Strategy (hook, story,
comment bait) is applied only inside brief limits.

## 4. Budget guard — check before every upload [tested]

Percent shown = budget **remaining**; 100% is full, smaller is
closer to empty. Budget is deducted when running views close into
processing (daily 00:00 local). Running views that never close
before budget empties are **never paid** — running views are not
money.

1. Before each upload slot, live-check Budget Remaining % + Queue.
2. **>10% and queue smooth** → upload the planned campaign.
3. **≤10%, exhausted, or queue full** → do not upload that campaign.
   Upload the prepared backup-campaign clip for the same
   channel/slot (produce backups ahead, QC-passed, in Drive).
4. Thin but smooth: upload, then submit as soon as views cross the
   threshold; report budget % + queue + check time with the link.
5. Workers wait for the lead's explicit budget news per slot;
   no news = hold the upload, never guess.

## 5. Pick campaigns that pay fast

- Prefer min-views **100–1.000**; small rate is fine if payout is
  fast. Skip min-views above 1.000 unless the owner orders it.
- Compare net rate after platform cuts, not headline rate.
- One video = one platform = one campaign. Never submit the same
  video to two platforms.
- Keep a QC-passed backup batch ready for the next-best campaign
  (full channel capacity) before the main budget gets thin.

## 6. Submit discipline [tested]

- Submit at min views; early-submit at **≥800** when min is 1.000.
- Checks at **+15h and +20h** after airing; submit deadline is
  usually 24h after posting — never miss it on a qualifying video.
- Stuck (<800 views, never submitted) at +20h: delete, mark the
  daily sheet, free the slot. Never delete submitted/approved/
  appealed videos.
- Appeal/bot-flag: owner approves the draft first, evidence from
  Studio analytics; never delete/resubmit while appeal runs.
