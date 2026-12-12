---
name: whop-clip-ship
description: Work The Clip Ship clipping campaigns on Whop and submit results via Content Rewards until paid per 1.000 views — pick a campaign, read the brief, make clips from the official folder, post, submit, and monitor review. Use when choosing or working a Whop/Content Rewards clipping campaign, submitting clips, or troubleshooting login and submissions.
version: 2.3.2
last_verified: 2026-12-09
---

# Whop Clip Ship

> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

Guide to working clipping campaigns in **The Clip Ship** (clipping
community on Whop) and submitting results via **Content Rewards** until paid.

> **Fact labels:** every number/fact in this skill is labeled `[tested]`
> (run/measured ourselves), `[from-repo]` (older claim, not re-tested),
> or `[needs-verification]`. Unknowns are written
> `[needs-verification]` — never guess. No technique guarantees
> FYP/viral; all we can do is raise the odds and measure.

---

## 1. Goal

Turn one active clipping campaign into review-passing clips, posted on
the specified platform, submitted on Content Rewards, and paid per
1.000 views — without violating campaign rules or platform policy.

**Top rule:** campaign and platform policy ALWAYS beat growth tactics.
If a tactic conflicts with Whop campaign rules (live audio, required
text, watermark ban, cross-platform), the campaign rule wins. The
campaign brief / Google Doc read **after joining** is the newest source
— this skill is a reference, not a brief replacement.

**Ethics bans (always):** no fake engagement/views, no misleading
titles, no reposting others' videos without transformation, no
copyrighted music without permission, no mass AI "slop" content, no
false claims on forms. Full detail: `../../references/policies.md`.

---

## 2. When to use

- Choosing a new clipping campaign in The Clip Ship.
- Working an already-joined campaign (make clip → post → submit).
- Submitting clips to Content Rewards or checking submission status.
- Troubleshooting: login, "Masuk lagi" accounts, verification codes,
  clip picker, failed submissions, Content ID claims, ejected social
  media sessions.
- Judging campaign viability before spending edit time.

**Not for:** non-Whop clipping (use `clip-production` /
`youtube-clipping`), general distribution strategy (use `fyp-strategy`),
post-posting performance analysis (use `clip-performance-loop`).

---

## 3. Required inputs

| Input | Notes |
|---|---|
| Target campaign | Campaign name + its Content Rewards page (see `campaign-rules.md`) |
| Connected accounts | TikTok, Instagram, YouTube connected on Whop **AND** Content Rewards (see `references/accounts.md`) |
| Asset folder | Official campaign footage folder (opens after join/approval) |
| Campaign brief | Google Doc / full guidelines — read to the end |
| Posting account | Own connected social account, matching the campaign platform |
| Configuration | Account/channel/path placeholders live in `../../config.example.yaml` — NEVER write real account data in the skill |

**Login safety (required):** the agent NEVER stores, guesses, or resends
any login/OTP code. Login (Whop, Content Rewards, TikTok, Instagram,
YouTube) is always done by the **account owner personally** — including
TikTok QR login and security-checkpoint completion. The agent only
states the steps and waits for the owner to finish logging in. Detail:
`references/accounts.md`.

---

## 4. Steps

### Step 1 — Pick and join a campaign

1. Open The Clip Ship clipping page.
2. Compare campaigns by their public numbers: rate, min/max payout,
   remaining budget, creator count, platform. Detailed rules + live
   numbers per campaign: see `campaign-rules.md`.
3. Judge viability with the calculator before editing — ROI as a
   three-scenario RANGE (pessimistic/realistic/optimistic), not a single
   number, net after the 10% platform fee and divided by work hours/clip.
   Fact TTLs: budget/slots 24h, campaign rules 7d. The built-in presets
   were verified 2026-12-04 and are now `fact_status: stale`; the
   calculator refuses them. Re-check live, then pass fresh numbers +
   verification timestamps in custom mode:

```bash
python3 scripts/campaign_calc.py --campaign custom --name Ella \
  --rate 3 --min-payout 4.50 --max-payout 400 \
  --budget-remaining 2471 --creators 31 --expected-views 5000 \
  --budget-verified-at <ISO-time> --slots-verified-at <ISO-time> \
  --rules-verified-at <ISO-time>
```

   Output: view threshold, ROI range per clip (net $/hour per scenario),
   budget-exhaustion risk + budget burn rate (estimate), recommendation
   KERJAKAN / KERJAKAN DENGAN HATI-HATI / LEWATI. Estimates are
   ASSUMPTIONS (`--expected-views` etc. parameters), not predictions.
   Default assumptions (1.000/5.000/20.000 views, 1 hour/clip) must be
   replaced with your own channel data (24-hour median views from the tracker).
4. Click the campaign → **Join** (or **Apply** if apply-only). Apply-only
   form: fill in HONESTLY — never write false claims (see
   `campaign-rules.md` §5.2).

### Step 2 — Read the rules until understood

1. **Read the campaign brief / Google Doc to the end.** The details that
   decide monetization pass/fail live here (audio, text, watermark,
   hashtag, duration, daily posting limit).
2. **Check the asset folder** — note which files MAY be used. Only
   footage from the approved folder may be used.
3. **Check the Overlays folder** if the campaign requires it — rules +
   the 13-format list have one source in `campaign-rules.md` §6.
4. Record for that campaign: rate, min, max, budget, deadline; audio
   rules; required text; hashtag + title words; minimum duration; daily
   posting limit; cross-platform allowed or not; bans; when to send analytics.

### Step 3 — Make the clip

1. **Use ONLY footage from the approved folder.** Other sources (YouTube, others' TikTok, etc.) = rejection reason.
2. **Follow campaign audio rules:** if the brief says keep the live audio, never cover it with music.
3. **On-screen text** (if required): text from the campaign-provided list; bold, high contrast, hook in the first 1 second
   (NO word-count rule — correction 9 Dec 2026: the live brief does not require min/max hook words). **NON-LYRIC text REQUIRED** (hook/comment/narration) — **lyric karaoke does NOT count as
   on-screen text** `[tested]` (6 Dec 2026 rejection: Mumford + Ella Clip 1 rejected, $10,08 reversed). Lyric karaoke MAY stay
   as subtitles, but the clip MUST have clear non-lyric text — a clip whose only text is lyrics = REJECTED.
4. **Vertical 9:16 format**, high resolution. Never re-encode until quality drops.
5. **Add no watermark at all** — unless the campaign explicitly allows it. Watermark rules are PER-CAMPAIGN:
   **Ella allows The Clip Ship watermark** (`clip-ship`); **Mumford allows no watermark at all** (`none` only);
   Slash `none` only (locked brief). Preflight enforces this per campaign (see §5).
6. **Title:** write your own title per clip (the same title on every clip can be rejected). Include the brief-required keywords
   in title/caption.
7. **Duration:** obey the minimum (generally min 8 seconds) and the suggested range.
8. **Verify before posting:** watch the clip to the end — check subtitles are right, no source text shows through, no
   black/empty frames, audio clear.

### Step 4 — Post to the platform

1. Post within the daily limit (generally **1–2 clips/day, max 3/day** per platform).
2. **Cross-platform rules DIFFER per campaign** — check `campaign-rules.md`: Mumford ALLOWED (1x per platform),
   Ella PROHIBITED (1 clip = 1 platform). Getting this wrong = unpaid.
3. Use the required hashtags + keywords in title/caption.
4. **Never post the same video more than 1x per platform** (including reposts with different edits).
5. Record each post's public URL — that URL is what gets submitted.

### Step 5 — Submit to Content Rewards (single source for how to submit)

**Universal 15-hour submit rule `[tested]`** (repo-owner decision 7 Dec 2026, reinforced 16:35 — Whop AND konten.com): submit ONLY after the clip reaches **1.500 views WITHIN 15 hours after posting**. If it does not reach that within 15 hours → **NEVER auto-submit** — report the numbers to the repo owner and wait for a decision. Preflight enforces via `check_submit_window` (`views_now` + `hours_since_post`; no data = WARN). The 1.500 threshold = min payout $4,50 @ $3/1K — different from the 2.000-view earnings-start threshold (`campaign-rules.md` §4.4).

1. Open Content Rewards → campaign page → **Kiriman / Submit**.
2. **Pick the account + clip via the form's built-in clip picker**: choose
   the matching social account, then pick the already-posted clip.
3. **If the clip does not appear in the picker** (especially YouTube):
   cancel the picker selection, then **paste the clip's public URL
   directly into the form's link box**. This is the proven method
   `[from-repo]`.
4. Submit. The **"Klip terkirim"** dialog signals success.
5. **Record the submission ID** (UUID format) and submit date — enter into
   `references/submission-tracker.csv` (one row per submission × platform;
   `account`, `submitted_at`, `review_status`, `payout_actual_usd`,
   `rejection_reason` columns must be filled when data exists; leave empty
   when not — never guess). Unknown account + post URL: write
   `[needs-verification]`, to be completed by the account owner.
6. Verify in the Kiriman list: the new submission must appear at the top
   row (Newest-first order) with status **MENUNGGU REVIEW**.

### Step 6 — After submitting

- Status **MENUNGGU REVIEW** — review takes **24–48 hours** `[from-repo]`.
- **Views count AFTER approval.** Pre-approval views earn nothing.
- Some campaigns ask to **send analytics after the clip reaches a set
  threshold** (e.g. 1.500 views) — record and do it when reached.
- Monitor the Kiriman list for status changes (Disetujui / Ditolak).
- Account totals on the Kiriman page: **Klip, Menunggu, Disetujui, Ditolak,
  Dihapus**.
- Record views @24 hours / @48 hours / @7 days + payout estimate in `references/submission-tracker.csv`; when review changes, fill
  `review_status` + `payout_actual_usd` (if paid) or `rejection_reason` (if rejected). Analyze patterns in
  `clip-performance-loop` (next-batch skill).

---

## 5. Outputs & pass criteria

| Output | Pass criterion |
|---|---|
| Chosen campaign | Passes `campaign_calc.py` (not LEWATI); brief read fully |
| Clip | Passes `scripts/preflight.py` (exit 0); watched fully, no defects |
| Post | Public URL recorded; required hashtags + words present; daily limit obeyed |
| Submission | "Klip terkirim" dialog; ID recorded; appears in Kiriman list, status MENUNGGU REVIEW |
| Tracker | New row in `references/submission-tracker.csv` per (submission × platform); `account` / `submitted_at` / `review_status` / `payout_actual_usd` / `rejection_reason` filled when data exists |

**Compliance preflight (required before submit):**

```bash
python3 scripts/preflight.py clip.json
python3 scripts/preflight.py clip.json --tracker path/ke/tracker.csv
python3 scripts/preflight.py clip.json --no-probe   # skip file probe
```

The script checks clip metadata against the per-campaign checklist
(`references/preflight-checklist.md`) and **REJECTS submission if any
item fails** (exit 1 + failed-item list). Fix FAIL items first, then
submit. What v2.2.0 checks — not only self-declared metadata:

- **Per-campaign watermark** (Ella may use `clip-ship`, Mumford `none` only).
- **Non-lyric text (MANUAL CHECK, v2.2.0):** the script CANNOT check text content — the producer MUST watch the clip and
  confirm clear non-lyric text (hook/comment/narration), not only lyric karaoke. See
  `references/preflight-checklist.md` item C9.
- **Real file probe (ffprobe):** file duration vs declaration, audio
  stream presence, vertical 9:16 format — fill `file_path` in `clip.json`.
- **Connected accounts:** Whop AND Content Rewards (lists are SEPARATE).
- **Submit duplication:** `submission_id`/`url` matched against the tracker.
- **Daily limit:** max 3 clips/day per platform (if `posts_today` filled).
- **15-hour submit window (v2.3.0):** `views_now` + `hours_since_post` vs the 1.500-view threshold — below threshold = FAIL (<15 hours: "jangan submit dulu"; ≥15 hours: "jangan submit otomatis, laporkan ke pemilik repo"). No data = WARN.
- Items without available data become **WARN** (not FAIL) — still
  PASS, but must be checked manually before submitting.

---

## 6. Traps

| Trap | Explanation |
|---|---|
| On-screen text ONLY lyric karaoke | **REJECTED — lyrics do not count as on-screen text** `[tested]` (6 Dec 2026: Mumford Clip 1 + Ella Clip 1 rejected, $10,08 reversed). Clips MUST have clear NON-LYRIC text (hook/comment/narration); lyric karaoke may stay as subtitles, but never as the only text |
| Whop vs Content Rewards account lists are SEPARATE | Refresh does NOT sync them. A "Masuk lagi" account on Content Rewards = failed submission. Fix directly in Content Rewards → Settings → Accounts. Detail: `references/accounts.md` |
| Sign-in via the Whop iframe | IMPOSSIBLE (cross-origin). Sign in directly on the Content Rewards login page |
| 5-minute login codes | Whop and Content Rewards codes come from DIFFERENT senders and expire within 5 minutes. Check the right sender |
| IG verification via bio code | Code added to bio, verified, then **DELETED** from bio |
| Empty clip picker (YouTube) | Cancel the picker, paste the public URL directly in the link box |
| False claims on forms | Application rejected + Whop account can be flagged. If no page qualifies, SKIP that campaign |
| Mixed-up cross-platform rules | Mumford ALLOWED, Ella PROHIBITED. Check `campaign-rules.md` every time |
| Mixed-up watermark rules | Ella MAY use `clip-ship`, Mumford may use NOTHING. Never equate; preflight enforces per campaign |
| Old brief vs new brief | The post-join brief is the newest source. If this skill conflicts with the brief, the BRIEF wins |
| "Proven priority" | ANECDOTE (1 person, no data): work campaigns with good rates AND large remaining budgets, with strong hooks. Not evidence — measure via the tracker |

Full troubleshooting (old §6.1–§6.8, tidied):
`references/troubleshooting.md`.

---

## 7. Golden Rules

1. Never repost others' videos without transformation.
2. Never make false claims on application forms.
3. Verify posting results (watch the clip, check the public URL, check
   submission status) before considering it done.
4. Report failures as they are — no retry in the same run if the failure
   needs account-owner action (login, checkpoint, OTP).
5. **Submit ONLY after 1.500 views within 15 hours** (universal 15-hour rule, Step 5) — below threshold = report to the repo owner, never auto-submit.
6. General Whop rules (required/prohibited) + Overlays folder: one source in
   `campaign-rules.md` — never memorize from here.

---

## 8. References

- Detailed per-campaign rules + comparison table + new-campaign template:
  `campaign-rules.md`
- Whop vs Content Rewards accounts, sign-in, login codes, IG verification:
  `references/accounts.md`
- Troubleshooting: `references/troubleshooting.md`
- Machine-readable preflight checklist:
  `references/preflight-checklist.md`
- Submission tracker: `references/submission-tracker.csv`
- Policies (copyright, originality, ethics): `../../references/policies.md`
- Platform specs (duration, safe zone, loudness):
  `../../references/platform-specs.md`
- Configuration (account/channel placeholders): `../../config.example.yaml`
- The Clip Ship (Whop): https://whop.com/theclipship/exp_gELKSum0xoWk9l/app/?type=clipping
- Content Rewards (direct login): https://contentrewards.com/login
- Content Rewards (Kiriman list): https://contentrewards.com/c/submissions
- Content Rewards (account settings): https://contentrewards.com/c/settings
- Whop (external account settings): https://whop.com/@me/settings/external-accounts/
- Overlays folder: https://drive.google.com/drive/folders/1tNb55mmteEYkZIs2GRyl-yI3pqQBEvYP
