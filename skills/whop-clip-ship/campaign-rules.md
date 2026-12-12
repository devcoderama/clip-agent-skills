# Campaign Rules — The Clip Ship (Whop)

Detailed rules for campaigns already worked, general rules applying
to all campaigns, and a rate/budget comparison table.

> **Number sources:** campaign numbers here come from direct observation of
> public Content Rewards pages. View thresholds are computed from rate and
> min/max payout (calculations shown so they can be checked). Unknowns are
> written **`[needs-verification]`** — never guess them.
>
> **Warning:** each campaign's rules can change. The campaign brief / Google Doc
> read **after joining** is the newest source —
> this document is a reference, not a brief replacement.
>
> **STALE FACTS (2026-12-12):** `fact_status: stale` — budget/slots
> (24h TTL) and campaign rules (7d TTL) below were last verified
> 2026-12-04 and are expired. Do not produce, calculate ROI, or submit
> from these numbers until a live re-check updates
> `budget_verified_at` / `slots_verified_at` / `rules_verified_at`.
> `campaign_calc.py` and `preflight.py` refuse the stale presets.

---

## Index (file split 12 Dec 2026)

- §0 Important corrections — live check 4 December 2026:
  [`references/campaign-koreksi-2026-12-04.md`](references/campaign-koreksi-2026-12-04.md)
- §7 How to Submit (Summary), §8 New Campaign Rules Template,
  §9 References:
  [`references/campaign-submit-template.md`](references/campaign-submit-template.md)
- §6 Folder Overlays (Posting Formats):
  [`references/campaign-folder-overlays.md`](references/campaign-folder-overlays.md)

## 1. Comparison Table

| Campaign | Rate (per 1K views) | Min payout / clip | Max payout / clip | Budget (total / used / remaining) | Deadline | Creators | Same clip across platforms? |
|---|---|---|---|---|---|---|---|
| Mumford & Sons / Chris Stapleton | **$2** | **$3** (1.500 views) | **$600** (300.000 views) | $12.431 / $2.785 / **$9.646** | [needs-verification] | 58 | **ALLOWED** (1x per platform) |
| Ella Langley x Kameron Marlowe | **$3** | **$4,50** (1.500 views) | **$400** (≈133.333 views) | $4.144 / $1.673 / **$2.471** | [needs-verification] | 31 | **FORBIDDEN** (1 clip = 1 platform) |
| Slash | **$3** | **$6** (2.000 views) | **$200** (≈66.667 views) | $1.825 / $1.060 / **$765** [needs-verification] | [needs-verification] | 5 [needs-verification] | [needs-verification] |

Budget + creator numbers in this table are `[tested]` from public Content
Rewards pages, **last_verified: 2026-12-04** — except Slash (see §0 refresh
4 Dec: Slash numbers cannot be rechecked without its campaign page URL).

**10% platform fee:** payouts in this table are GROSS. Net after fee:
Mumford $1,80/1K (max $540/clip), Ella $2,70/1K (max $360/clip),
Slash $2,70/1K (max $180/clip). See §0.

**Reading view thresholds:**

- Min payout $3 at rate $2/1K → $3 ÷ $2 × 1.000 = **1.500 views**.
- Min payout $4,50 at rate $3/1K → $4,50 ÷ $3 × 1.000 = **1.500 views**.
- Min payout $6 at rate $3/1K → $6 ÷ $3 × 1.000 = **2.000 views**.
- Max payout $600 at rate $2/1K → $600 ÷ $2 × 1.000 = **300.000 views**.
- Max payout $400 at rate $3/1K → $400 ÷ $3 × 1.000 = **≈133.333 views**.
- Max payout $200 at rate $3/1K → $200 ÷ $3 × 1.000 = **≈66.667 views**.

**Rules shared by every campaign in the table:**

- Review **24–48 hours** after submit `[from-repo]`.
- Views count **AFTER the clip is approved**.
- Payment stops when the **campaign budget runs out**.
- Submit via Content Rewards → campaign → **Kiriman / Submit**.

---

## 2. General Rules (All Campaigns)

> Single source for general Whop rules — `SKILL.md` links here instead of
> repeating it. **Still read each campaign brief**; details can
> differ.

### 2.1 Required

- Use **ONLY footage from the campaign's approved folder**.
- Read the campaign brief / Google Doc **to the end** before making a clip.
- **On-screen text** bold, high contrast, easy to read; hook in the first second.
- **On-screen text MUST be NON-LYRIC text** (hook/comment/narration) — **karaoke lyrics do NOT count as on-screen text** `[tested]` (rejections 6 Dec 2026: Mumford Clip 1 + Ella Clip 1 rejected, $10,08 reversed; Ella's reason: "no on-screen text lyrics doesn't count as on-screen text"; Mumford: "on-screen text doesn't fit the requirement"). Lyric karaoke MAY stay as subtitles, but the clip MUST have clear non-lyric text.
- **Vertical 9:16** format, high resolution.
- Write **your own title** for each clip.
- Use the campaign's **mandatory hashtags**.
- Post within daily limits (generally **1–2 clips/day, max 3/day** per platform).
- Social accounts connected on **Whop AND Content Rewards**.
- Record the **submission ID** and monitor status in the Kiriman list (https://contentrewards.com/c/submissions).

### 2.2 Forbidden (generally unpaid)

- Any watermark — **unless** the campaign explicitly allows a specific watermark.
- On-screen text that is **ONLY song lyrics (karaoke)** — lyrics do not count as on-screen text (rejections 6 Dec 2026, see §2.1).
- Original source text appearing in the clip.
- Misleading titles / titles not matching the content.
- The same title for every clip.
- Low-quality re-encodes.
- Reposting other people's videos without editing.
- Unedited video (uncut).
- AI content / deepfakes / "AI slop".
- Posting the same video more than 1x per platform.
- Reposting the same video with a different edit.
- False claims on application forms (rejection risk + Whop account flagged).
- Footage sources outside the approved folder.

### 2.3 What DIFFERS per campaign (must check in the brief)

- May the same clip **cross platforms**? (Mumford: allowed. Ella: forbidden.)
- Must **live audio be kept**, or may music replace it?
- The allowed **on-screen text** list (each folder may have its own).
- Is **The Clip Ship watermark** allowed?
- The views threshold to start earning and when to **send analytics**.
- **Max payout per clipper** (e.g. % of budget).
- Campaign deadline and what happens when the budget runs out.
- Screening requirements for apply-only campaigns.

### 2.4 15-hour submit window `[tested]`

**Universal 15-hour submit rule (repo owner decision 7 Dec 2026,
reinforced 16:35 — applies to Whop AND konten.com):** submit ONLY
after the clip reaches **1.500 views WITHIN 15 hours of posting**.
If it does not hit 1.500 views within 15 hours → **do NOT auto-submit**
— report the numbers to the repo owner and await their decision. The
1.500 threshold = the min-payout threshold ($4,50 at rate $3/1K); the
brief's earning-start threshold is 2.000 views (§4.4) — they differ,
never conflate them. Preflight enforces this rule
(`check_submit_window`, `SKILL.md` Step 5).

---

## 3. Mumford & Sons / Chris Stapleton

```yaml
status: aktif
fact_status: stale
last_verified: 2026-12-04
budget_verified_at: 2026-12-04
slots_verified_at: 2026-12-04
rules_verified_at: 2026-12-04
expires: [needs-verification]
rate: $2 per 1.000 views
min_payout: $3
max_payout: $600
budget_total: $12.431
budget_terpakai: $2.785
budget_sisa: $9.646
creators: 58
```

Note: yaml keys and `status` values (`aktif`, `kandidat`) stay verbatim.

| Item | Details |
|---|---|
| Campaign page | https://contentrewards.com/c/campaigns/ab601e43-9404-4375-8e1e-2b49db1aef26 |
| Rate | **$2 / 1.000 views** (net after 10% fee: $1,80/1K) |
| Min payout / clip | **$3** (1.500 views) |
| Max payout / clip | **$600** (300.000 views; net $540) |
| Budget | **$12.431** total; used **$2.785**; remaining **$9.646** `[tested]` 2026-12-04 (rechecked 02:39 WIB; burn rate ~$58/day → ~52 days left, ClippingAlpha projection, NOT a deadline) |
| Deadline | **[needs-verification]** — not listed on the campaign page. The old brief said 31 May 2026 (or until budget runs out), BUT the campaign is live + accepting clips + budget keeps being used (see correction §0). Treat as "until the budget runs out" until there is other evidence |
| Creators | **58** (up from 56 at join) `[tested]` 2026-12-04 |
| Max payout per clipper | **30% of budget** |
| Launched | 1 week ago (per campaign page, 2026-12-04) |

Budget note: the old repo number ($12.000) differed by $431 from the live
number ($12.431) — that gap is now closed: **$12.431 is the correct live
number** `[tested]` 2026-12-04.

### 3.1 DO rules

- **Use ONLY footage from the approved folder.**
- **KEEP THE LIVE AUDIO — never cover it with music.** (Key brief correction: "Keep the live performance audio... don't cover it with music".)
- On-screen text **bold, high contrast**; **hook in the first 1 second**. **Text MUST be NON-LYRIC** (hook/comment/narration) — lyric karaoke does NOT count as on-screen text (rejection 6 Dec 2026: Clip 1 rejected, $4,09 reversed, reason "on-screen text doesn't fit the requirement"). **CORRECTION (9 Dec 2026):** the live brief does NOT require a hook word count — the old "minimum 5 words / maximum 10–12 words" note was WRONG and has been removed from the skill + preflight + QA gate.
- **Vertical 9:16** format, high resolution.
- Post **1–2 clips/day** (max **3/day**).
- **1 clip per platform** — the same clip **MAY cross platforms, 1x per platform** (e.g. the same clip may post 1x on YouTube, 1x on Instagram, 1x on TikTok).
- Mandatory hashtags: **#mumfordandsons #chrisstapleton #cmas #performance**.
- **English only** (English-language content).
- Duration **min 8 seconds**.
- **The ClipShip_Overlays folder posting format is MANDATORY** (see section 6).
- **Send analytics after 1.500 views.**

### 3.2 DON'T rules (rejected / unpaid)

- Any watermark.
- Original source text appearing in the clip.
- Misleading titles / titles not matching the content.
- The same title for every clip.
- Low-quality re-encodes.
- **Covering live audio with music.**
- Sources outside the approved folder.

### 3.3 Notes

- A YouTube Content ID claim (e.g. a song melody/lyrics claim) **is not a strike** and generally **does not affect reach/visibility** — a claim does not block publishing or Whop submission. It only means YouTube ad revenue (if any) goes to the rights holder; Whop payment stays separate.
- The Google Doc brief was re-read 4 Dec 2026 and **its content is UNCHANGED**: live audio, min 8 seconds, analytics after 1.500 views, max 30% of budget per clipper, 4 mandatory hashtags.
- Example clip already worked: "Here" Live at CMA Awards 2026, window 74,8–111,5 s (36,7 s), overlay **04_Big_Meme_Caption**, Montserrat ExtraBold subtitles, live audio kept.
- **Potential conflict — the brief wins:** this campaign mandates the Overlays format, while some campaigns state "posting on your own page: remove the Clip Ship layer, no watermark". If the newest Mumford brief changes the overlay/watermark rule, **that brief applies** — not another campaign's rules, not this document.

---

## 4. Ella Langley x Kameron Marlowe

```yaml
status: aktif
fact_status: stale
last_verified: 2026-12-04
budget_verified_at: 2026-12-04
slots_verified_at: 2026-12-04
rules_verified_at: 2026-12-04
expires: [needs-verification]
rate: $3 per 1.000 views
min_payout: $4.50
max_payout: $400
budget_total: $4.144
budget_terpakai: $1.673
budget_sisa: $2.471
creators: 31
```

| Item | Details |
|---|---|
| Campaign page | https://contentrewards.com/c/campaigns/73994536-d25c-4577-b351-ddfee2e18586 |
| Rate | **$3 / 1.000 views** (net after 10% fee: $2,70/1K) |
| Min payout / clip | **$4,50** (1.500 views) |
| Max payout / clip | **$400** (≈133.333 views; net $360) |
| Budget | **$4.144** total; used **$1.673**; remaining **$2.471** `[tested]` 2026-12-04 (rechecked 02:39 WIB; burn rate ~$46/day → ~38 days left, ClippingAlpha projection, NOT a deadline) |
| Deadline | **[needs-verification]** — no date on the campaign page or brief |
| Creators | **31** (up from 30) `[tested]` 2026-12-04 |
| Launched | 2 months ago (per campaign page, 2026-12-04) |

### 4.1 DO rules

- **Use all 3 asset folders** provided.
- **On-screen text is MANDATORY on every clip** — text comes from the **per-folder text list** (each folder has its own list). **Text MUST be NON-LYRIC** (hook/comment/narration) — **lyric karaoke does NOT count as on-screen text** `[tested]` (rejection 6 Dec 2026: Clip 1 rejected, $5,99 reversed, official reason: "no on-screen text lyrics doesn't count as on-screen text"). Lyric karaoke MAY stay as subtitles, but the clip MUST have clear non-lyric text.
- **Write your own title** for each clip.
- Mandatory hashtags: **#kameronmarlowe #country #ellalangley** + the word **"Strangers"** in the title/caption.
- Duration **min 8 seconds** (posting table: **15 seconds – 2 minutes**).
- Post **1–2/day per platform, max 3/day**.
- Social accounts **must be connected to Whop**.

### 4.2 DON'T rules (UNPAID)

- No on-screen text.
- Reposting other people's videos.
- Unedited video (uncut).
- Hashtags other than "Strangers" (outside the listed hashtags).
- AI content / deepfakes / "AI slop".
- Posting the same video **more than 1x per platform**.
- Reposting the same video with a **different edit**.
- Watermarks — **EXCEPT The Clip Ship watermark is allowed**.

### 4.3 ⚠️ MOST IMPORTANT RULE — cross-platform FORBIDDEN

> **Ella FORBIDS the same clip across platforms. ONE clip = ONE platform only.**
>
> "Uploading the same clip across multiple platforms" is on the NOT-PAID list.
>
> Meaning: if a moment was already made into a TikTok clip, **never** post the same clip (or a differently edited version of the same moment) to YouTube or Instagram. Make a **new clip from a different moment** for each platform.

This is the reverse of Mumford — never mix them up.

### 4.4 Earning threshold

- The brief states: **a clip must reach 2.000 views before it starts earning**.
- (Min-payout math: $4,50 at rate $3/1K = 1.500 views. Both numbers are written in the brief — obey the **2.000 views** threshold as the earning-start requirement. Source: Ella campaign brief; this decision is documented here so it is not silently "fixed" to 1.500.)

---

## 5. Slash

```yaml
status: kandidat
fact_status: stale
last_verified: 2026-12-04
budget_verified_at: 2026-12-04
slots_verified_at: 2026-12-04
rules_verified_at: 2026-12-04
```

Apply-only candidate; screening requires a page with 200k+ views/month — never claim it without proof. Full rules: [`references/campaign-slash.md`](references/campaign-slash.md).
