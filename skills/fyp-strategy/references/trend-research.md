# Measurable Trend Research — Choosing Rising Topics, Audio & Formats

> Detail from `fyp-strategy/SKILL.md` §5.6. Principle: follow a trend only
> if RELEVANT to the channel niche and CLEAN on copyright. A trend
> followed without relevance attracts the wrong viewers → retention drops.
> A trend followed without a license check → Content ID claim / suppression.
>
> Fact labels: `[tested]` / `[from-repo]` / `[needs-verification]`.

## 1. Sources — official + public tools

| Source | What to check | Notes |
|---|---|---|
| TikTok Creative Center (official TikTok trend tool) | Rising hashtags, songs, creators, and videos — filterable by country & category | Official source; no login needed for general trends. Check INDONESIA trends, not global |
| TikTok Search (search box + autocomplete) | Suggested keywords when typing niche topics | Autocomplete = what people actually search; record exact phrases for captions/titles |
| YouTube Trending / charts | Rising videos & music | YouTube trends ≠ TikTok trends — record per platform, never equate |
| Google Trends (trends.google.com) | Topic search interest by region & time | Good for education/facts/review topics; less sensitive for audio trends |
| Instagram Explore / Reels trends | Repeated formats & audio in the niche | Observe, do not copy raw (see §4 on originality) |
| Platform search (TikTok/YouTube/IG) | Niche keywords + "7 hari terakhir" | Official ranking signal: video information (caption, sound, hashtag, topic) is a medium TikTok signal (RESEARCH §2.2) — right keywords help discovery, never guarantee FYP |

**NOT trend sources:** "jam viral / hashtag viral" articles without dates
or data; screenshots of others' FYP; claims like "lagu ini jamin FYP".
All are `[needs-verification]` until checked against the sources above.

## 2. Procedure — 6 steps, 30 minutes per week

| Step | Do | Output |
|---|---|---|
| 1. Set the niche | Write 1 niche sentence for the channel (e.g. "klip streamer Indonesia main horor") — trends outside this sentence are REJECTED | Written niche sentence |
| 2. Check 3 sources | Creative Center (Indonesia filter) + TikTok search autocomplete + Google Trends for niche topics | List of 5–10 rising topics/audio/formats |
| 3. Filter for relevance | Score each candidate: niche-relevant? (yes/no), makeable from EXISTING material? (yes/no), own angle? (yes/no). Only 3× "yes" proceeds | Shortlist of 2–3 candidates |
| 4. Check audio copyright | See §3 — NEVER skip this step for audio | Audio: clean / rejected + reason |
| 5. Test 1 clip | Make 1 clip per candidate (not 5 at once) with a hook from `references/hook-library.md` + score with `../scripts/score_hook.py` | 1 test clip per candidate |
| 6. Decide from data | Compare test-clip 3-second retention + completion vs channel median (see `../clip-performance-loop`) — not vs views | Continue / stop, in writing |

**Frequency:** trend research 1× per week (not daily — daily trends are
too noisy and encourage copycatting). Calendar: see
`references/experiment-playbook.md` §4 (research week = Week 1).

## 3. Audio copyright check — REQUIRED before using trend audio

Rules (RESEARCH §1.6, OFFICIAL FACTS — read the sources there):

- All three platforms' in-app music libraries are licensed for **personal,
  non-commercial use** only. Commercial/brand/sponsored content must use
  commercial libraries: TikTok Commercial Music Library, Meta
  Sound Collection.
- **NEVER attach commercial songs from an external editor** — an externally
  attached commercial song = unlicensed → claim/block possible. One song
  carries TWO rights (composition + recording); a license covering only
  one does not clear the song.
- YouTube Shorts: in-app Shorts audio library (some songs max 60–90 s) +
  YouTube Audio Library (royalty-free, no Content ID claims; CC tracks
  need description credit). Shorts >1 minute + active Content ID claim:
  since 24 Sep 2026 no longer auto-blocked (can still be restricted /
  monetized by others).
- **NEVER replace Whop campaign live audio with music** (existing repo
  rule) — trend audio does not apply to campaign clips.

**Checklist before using any audio:**

| # | Check | Passes if... |
|---|---|---|
| 1 | Audio source | From the in-app library of the platform WHERE the video is posted, or YouTube Audio Library / Pixabay / Freesound-CC0 — not a download from someone else's video |
| 2 | Commercial license | If campaign / monetized clip: audio from a commercial library (Commercial Music Library / Sound Collection) or royalty-free — not a personal library |
| 3 | Duration limit | 60–90 s-limited in-app Shorts songs are not used for longer clips |
| 4 | Not someone else's recording | Others' live audio / concert recordings without permission = reject |
| 5 | Attribution | CC tracks: credit written in the description (the Audio Library Copy button writes the credit) |

If in doubt on even ONE row: **reject that audio**. Rejected trend audio
is no loss — audio claimed after upload damages more (edit time +
channel risk).

## 4. Niche relevance — never chase off-niche trends

Irrelevant trends attract the wrong viewers: they click for the trend,
leave because the content is not what they wanted → retention drops →
worse subsequent distribution. That is why "follow every trend" is a
losing strategy for a small channel.

**3-question relevance test (all must be "yes"):**

1. Would this channel's viewers recognize this topic/audio as
   "this channel's content" without the channel name?
2. Is there material (footage / moments / knowledge) in the repo to make
   this clip WITHOUT inventing?
3. Does this clip add its own angle / commentary / context — not merely
   repeat the trend format? (IG test, RESEARCH §1.3: "bila kontribusimu
   dihapus dan postingannya praktis tetap sama, itu butuh lebih banyak
   dirimu di dalamnya.")

If one answer is "no": reject the trend, or change the angle until
3× "yes". Record rejected trends (topic + reason) so they are not
proposed again next week.

## 5. Never do in the name of trends

- Follow dangerous trends / challenges that endanger yourself or
  others — reject whatever the risk.
- Use copyrighted trend audio "sebentar saja" / "dipotong pendek"
  — short duration does not clear copyright.
- Change the channel niche for one trend (e.g. a gaming channel suddenly
  posting a dance trend) — breaks existing viewers' expectations.
- Copy a trend format word-for-word without transformation — that is
  "unoriginal/reused" (TikTok CG 24 Sep 2026, IG 30 Apr 2026, YouTube
  "inauthentic" 15 Jul 2025 — see `references/series-playbook.md` §4).
- Buy / fake engagement to "ride" a trend — prohibited
  (`../../references/policies.md` §5).
