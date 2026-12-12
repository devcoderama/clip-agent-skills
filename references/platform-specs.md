---
last_verified: 2026-12-11
expires: 2027-03-03
---

# Platform Specs — Short-Form (TikTok / Reels / Shorts)

> Single source of truth for platform numbers. Every number below has a
> source + verification date. Platform-spec TTL is 120 days; re-check
> before use if `last_verified` is older than that or `expires` (when
> earlier) has passed.
>
> Fact labels: `[tested]` = run/measured ourselves; `[from-repo]` = old
> claim, not re-tested; `[needs-verification]` = not yet confirmable.

## 1. Maximum duration (verified 3 Dec 2026)

| Platform | Maximum | Source |
|---|---|---|
| YouTube Shorts | **3 min** (uploaded ≥15 Oct 2024; square/vertical) | support.google.com/youtube/answer/15424877 |
| TikTok — record in app | 10 min | TikTok Help Center (via hubstudio.ai, read 8 Oct 2026) |
| TikTok — upload file in app | 60 min (depends on account) | same source |
| TikTok — Studio web | **30 min (Help Center) vs 60 min (Creator Academy)** — two official pages DIFFER `[needs-verification]` | dev.to/deepege (8 Nov 2026) |
| TikTok — Content Posting API | 3 min (all creators); 5/10 min (some accounts) | TikTok for Developers |
| TikTok — in-feed ads | 10 min, ≤500 MB, ≥516 kbps, min 540×960 | TikTok Ads Help (June 2026) |
| Instagram Reels — in app | **20 min** (gradual rollout; some accounts still 3 min) | Instagram Help Center (via feedhive.com, 17 Nov 2026) |
| Instagram Reels — recommended to non-followers | **≤3 min** (since 21 Jan 2025; >3 min followers only) | same source |
| Instagram Reels — via API | 3 sec–15 min, ≤300 MB | Meta developer docs |

**Repo rule:** duration follows the campaign brief — campaign duration
rules always win. If the campaign states NO duration rule, default
Shorts clip 11–25 sec (Dec 2026 research `[needs-verification]` — dead
zone 31–90 sec); obey the brief's duration range if any (e.g. Nada Doaku
30–60 sec; Whop min 8 sec) and the platform maximums above. Cut as
short as possible without breaking the story arc.

## 2. Safe zone (verified 3 Dec 2026)

> All official numbers are AD templates, not organic. TikTok/IG/YouTube
> do not publish organic safe zones in pixels. Organic numbers below
> come from third-party measurements and differ between sources
> `[needs-verification]`.

### 2.1 Ad templates (1080×1920 frame)

| Platform | Top | Bottom | Left | Right | Notes |
|---|---|---|---|---|---|
| TikTok | 240 | 660 | 120 | 120 | Button column 180px (x780–960) from y840 |
| YouTube Shorts | 288 (15%) | 672 (35%) | 48 | 192 | Safe area: x48–888, y288–1248 |
| Instagram Reels | ~269 (14%) | ~672 (35%) | ~65 (6%) | ~65 (6%) | — |

Sources: TikTok 720×1280 template (Apr 2025) via primores.org (4 Nov 2026);
Google Ads Help vertical 9:16 via revid.ai (13 Oct 2026); Meta Reels ads
guide via primores.org (4 Nov 2026).

### 2.2 Measured organic (third-party — sources differ)

| Platform | Top | Bottom | Right | Source |
|---|---|---|---|---|
| TikTok | ~200 | ~334 | ~140 | adchecklab.com (2026) |
| YouTube Shorts | ~120–180 | ~300–350 | ~96–120 | postplanify.com |
| Instagram Reels | `[needs-verification]` | `[needs-verification]` | `[needs-verification]` | — |

### 2.3 Shared safe cross-post zone

**x120–888, y288–1248** (narrowing to x120–780 below y840, due to the
TikTok button column). This is the strictest zone of the three ad templates.

### 2.4 Repo caption presets (owner decision, 4 Dec 2026)

| Preset | Caption bottom edge | Use when |
|---|---|---|
| **Shorts-only** | y1500–1560 (PASS up to 1600; Shorts title ~y1620) | Clip airs ONLY on YouTube Shorts |
| **Cross-post** | y≤1248 | Clip airs on >1 platform (TikTok/Reels/Shorts) |

> **Honestly noted conflict:** the Shorts-only zone (y1500–1560) is consistent
> with ORGANIC Shorts measurement `[tested — green-circle method]`, but
> VIOLATES the Google ad-template safe zone (safe only up to y1248). For
> cross-post, captions at y1500–1560 still barely pass on organic TikTok
> (safe up to y1586) but FAIL the TikTok ad template (safe up to y1260).
> Default = cross-post if the clip airs on >1 platform.

## 3. Loudness

- General working target: **-14 LUFS integrated, true peak ≤ -1 dBTP**
  (YouTube/TikTok/Reels) — `[needs-verification]` as "official": YouTube does NOT
  publish an official target; TikTok/IG have no public spec at all.
  This is common practice, not an official spec.
- Two-pass `loudnorm` normalization (ffmpeg); measure with `ebur128`.
  Dialogue stays clear above SFX/music (ducking).
- Sources: audiopod.ai; nexivo.org.in (two-pass loudnorm, ffmpeg 6.1);
  flf.studio (2026–2027 table: YouTube/Shorts/Reels/TikTok −14 LUFS /
  −1,0 dBTP).

## 4. Technical output format

- 1080×1920, 9:16, H.264 High, `yuv420p`, AAC, `-movflags +faststart`.
- Keep source fps if needed (don't force 30 if source is 60 and
  motion is fast).
- Bitrate and file-size limits per platform (organic): `[needs-verification]`
  — TikTok/Reels/Shorts publish no official numbers.

## 5. Spec-related compliance notes

- Shorts **>1 min + active Content ID claim**: before 24 Sep 2026 blocked
  globally; since 24 Sep 2026 no longer auto-blocked (support.google.com
  answer 15424877). Clip Ship clips are generally <1 min → unaffected.
- Copyright / originality policy details: see `policies.md`.
