# Campaign Rules — §0 Important Correction (live check 4 Dec 2026)

> Split from `campaign-rules.md` (12 Dec 2026; parent file too long).
> Content unchanged; § numbers match the parent file.

## 0. Important correction — live check 4 December 2026

**Note dated 2026-12-04 (retracting the AUDIT.md §12c recommendation):**

The 3 Dec 2026 audit recommended moving the Mumford & Sons / Chris Stapleton
campaign to `archive/` because its brief deadline (31 May 2026) had passed.
**That recommendation was WRONG and is retracted.** A live check of the public
Content Rewards page on 4 Dec 2026 00:10 WIB (no login) proved:

- **Mumford & Sons / Chris Stapleton: ACTIVE** — status "Menerima klip",
  launched 1 week ago. Budget used rose $2.693 → $2.782 in a day, and creator
  count rose 56 → 58. A dead campaign does not accept clips and its budget
  does not move.
- **Ella Langley x Kameron Marlowe: ACTIVE** — launched 2 months ago,
  creators rose 29 → 30.
- **Slash: ACTIVE** — launched 3 days ago, 5 creators.

**Audit error:** the 31 May 2026 date in the old brief was used as grounds for
archiving, even though the campaign page shows NO deadline date at all — and
the campaign is live, accepting clips, and its budget keeps being spent.
Lesson: **an old brief deadline CANNOT justify archiving without a live check
of the campaign page.** Since this correction, every campaign block below uses
`status:` + `last_verified:` + `expires:` — and `expires:` is written
`[needs-verification]` when the date appears on neither the public page nor
the brief. Until there is other evidence, all three campaigns are treated as
**"active until the budget runs out"**.

What CANNOT be checked without login (still `[needs-verification]`): own
account join/submission status, and the Slash application form. Do not ask
anyone for OTP/login to check them.

**No campaign was archived in this round.** The `archive/` folder was created
ready to use (see `archive/README.md`) for campaigns that have truly ended —
proven by a live check, not by an old brief date.

**Refresh 4 Dec 2026 02:39 WIB (recheck of the public Content Rewards page,
no login — direct crawl, not from memory):**

- **Mumford: ACTIVE, accepting clips** — used $2.782 → **$2.785**, remaining
  **$9.646** (total $12.431, min $3, max $600, rate $2/1K, 58 creators).
  ClippingAlpha (mirror of the same page, crawled 3 Dec 19:17 UTC):
  remaining $9.645, burn rate ~$58/day → budget left ~52 days (projection,
  NOT a deadline), $1.265 paid to clippers in 7 days.
- **Ella: ACTIVE, accepting clips** — used $1.666 → **$1.673**, remaining
  **$2.471** (total $4.144, min $4,50, max $400, rate $3/1K, creators
  30 → **31**). ClippingAlpha: remaining $2.477, burn rate ~$46/day → budget
  left ~38 days (projection, NOT a deadline), $429 paid in 7 days.
- **Slash: STILL LIVE per ClippingAlpha** ("Slash · Press Circuit
  Clips", $3/1K) — BUT budget is estimated to run out in **~2–3 days** at the
  current burn rate. Repo figures (used $1.060, remaining $765, 5 creators)
  **[needs-verification]**: the Slash Content Rewards page URL is not in the
  repo, so remaining budget/creators cannot be rechecked from a primary
  source. Do not work on Slash without a live check first.
- **Platform fee 10% (newly recorded):** payouts in this document are GROSS.
  Content Rewards deducts a 10% fee — net: Mumford $1,80/1K (max
  $540/clip), Ella/Slash $2,70/1K (max Ella $360/clip, Slash $180/clip).
  Sources: ClippingAlpha + dev.to + clipsdk (summarizing Content Rewards
  terms), crawled 3 Dec 2026.
- All three campaign deadlines remain **[needs-verification]** — listed on no
  campaign page.

---
