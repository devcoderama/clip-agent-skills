# Campaign Rules — konten.com (KlipIndo)

> Source: konten.com campaign pages (read directly 6 Dec 2026) +
> campaign briefs (Teh Pucuk read in full 5 Dec 2026; Miranda read in full
> 6 Dec 2026). Fact labels: `[tested]` = already run/measured,
> `[from-repo]` = from repo files/this report, `[needs-verification]` =
> not yet checked directly. Rates below are GROSS — NET payout = 80%.

## 1. Campaign rotation (clipping-only, YouTube Shorts)

Ordered largest → smallest rate (decision 6 Dec 2026; UGC
dropped — clipping focus, not self-made videos).

| # | Campaign | Rate/1K | NET/1K | Min views | Max/video | Status |
|---|---|---|---|---|---|---|
| 1 | Teh Pucuk Harum Lychee Bliss (Clipping) | Rp8.000 | Rp6.400 | 1.000 | 1.000.000 | aktif |
| 2 | MIRANDA HAIR COLOR — THANK YOU, MINDIE! | Rp5.000 | Rp4.000 | 500 | 200.000 | aktif |
| 3 | King Cello | Rp5.000 | Rp4.000 | 1.000 | 1.000.000 | aktif |
| 4 | Monster Hunter Outlanders | Rp5.000 | Rp4.000 | 5.000 | [needs-verification] | aktif |
| 5 | Milkow | Rp6.000 | Rp4.800 | 1.000 | 2.000.000 | aktif |
| 6 | Karomah Insani | Rp3.500 | Rp2.800 | 1.000 | [needs-verification] | aktif |
| 7 | David Wijaya x FYP Media | Rp2.700 | Rp2.160 | 10.000 | [needs-verification] | aktif |
| 8 | Cenli Yani x Samuel Christ | Rp2.000 | Rp1.600 | 10.000 | [needs-verification] | aktif |
| 9 | Cenli Yani x Atta Halilintar | Rp2.000 | Rp1.600 | 10.000 | [needs-verification] | aktif |

Note: the `aktif` status values stay verbatim as recorded.

**Campaign-switch rule** `[tested]` (decision 6 Dec 2026): if the running
campaign's clip is STUCK below min views, the next campaign switches
to the next in rotation (Teh Pucuk clip 3 < 1.000 views →
next is Miranda).

## 2. General konten.com rules

### 2.1 Payment

- **Net = 80% of rate** (20% platform fee) `[tested]`.
- **Paid from 1.000 views (CPM Awal)**; **full CPM from 10.000 views**
  `[tested]`.
- Once a threshold is reached, **ALL views since posting count
  retroactively** `[tested]`.
- Each campaign has a **"Max Views per Video"** — views above that cap
  are not paid.
- **Withdrawal:** min Rp50.000; flat Rp10.000 fee; max Rp10.000.000/day,
  Rp50.000.000/month `[tested]`.

### 2.2 Submit & review

- **Submit WITHIN 24 HOURS of posting** `[tested]` (hard platform limit).
- **Universal 15-hour submit rule `[tested]` (repo owner decision
  7 Dec 2026, reinforced 16:35 — applies to konten.com AND Whop):**
  submit ONLY after the video reaches the **campaign min views WITHIN 15 hours
  of posting**. If it does not hit min views within 15 hours →
  **do NOT auto-submit** — report the numbers to the repo owner and
  await their decision. Detail: `SKILL.md` §4 Step 5.
- **Admin review ~1 working day** — and review starts AFTER the video
  reaches min views `[tested]`.
- **konten.com view counts LAG YouTube** (periodic sync)
  — the payment basis is konten.com views `[tested]`.
- Submission status: Pending → Approved / Rejected.

### 2.3 Hard rules (ban risk)

- One video = **ONE platform only**.
- **Do NOT delete** a video before the campaign ends.
- **No other-platform watermark.**
- The konten.com account + channel **must be your own**.
- **Do not edit/delete after review.**
- **Do not re-upload** content already distributed on konten.com.

### 2.4 Production (KlipIndo standard)

- 1080×1920 30fps, hook 1–2 s, no silent gap > 2 s, target 25–35 s.
- Loudnorm −14 LUFS (TP ≤ −1,5 dBTP, `alimiter=limit=-1.5dB:level=false`,
  `aresample=48000`).
- Karaoke ONE Dialogue event per word (never `\t` — sticky).
- Frame QA per segment, SFX at every transition.
- Question in the caption + a question comment, do NOT pin it.
- Detail: `SKILL.md` §4 Step 3.

### 2.5 Stock & recycling `[tested]`

- **Fresh-moment stock can run out.** If a stock audit finds no more
  viable fresh moments (Teh Pucuk, audit 8 Dec 2026), do NOT
  force the same moment with the same edit.
- **Recycling is LEGITIMATE when:** (1) the source window has **never aired on
  that channel** (e.g. a KlipIndo window never aired on
  KlipLokal), AND (2) the **angle/edit is new** — not a copy of the old edit.
  Precedent `[tested]`: Teh Pucuk clips 4/6/7 — all three recycled the same
  moment on KlipLokal with different angles, with the repo owner's
  approval (8 Dec 2026: "asal editannya beda walaupun videonya sama ya aman
  aja"). The underlying platform rule: **1 video = 1 platform** —
  a new edit of the same moment on another channel = a different video.
- **Recycling is NOT legitimate when:** the edit copies an old clip, or the same
  window already aired on the same channel (that is a re-upload, not a
  new clip — see §2.3).
- Record in the clip report: source window, channel, and new angle — so the
  next stock audit can tell recycling from duplicates.

## Index (file split 12 Dec 2026)

- §3 Teh Pucuk, §4 Miranda Hair Color, §5 King Cello:
  [`references/campaign-teh-pucuk-miranda-king-cello.md`](references/campaign-teh-pucuk-miranda-king-cello.md)
- §6 Milkow Berhadiah, §7 Other campaigns, §8 New-campaign template:
  [`references/campaign-milkow-lainnya.md`](references/campaign-milkow-lainnya.md)
