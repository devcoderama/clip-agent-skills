# Preflight Checklist — Whop Clip Ship

> Machine-readable checklist per campaign. Checker script:
> `../scripts/preflight.py` — checks clip metadata (JSON) against this
> checklist and **REJECTS submission if any item fails** (exit 1 + failed-item
> list).
>
> **Top rule:** the campaign brief / Google Doc read after joining is the
> latest source. If this checklist conflicts with the brief, the BRIEF wins
> and this checklist must be updated.
>
> Fact labels: Mumford/Ella rules `[from-repo]` (brief read after joining);
> Slash rules `[needs-verification]` (brief locked until the application is
> approved).

---

## 1. Input format (clip.json)

```json
{
  "campaign": "mumford",
  "footage_from_official_folder": true,
  "audio_live_kept": true,
  "on_screen_text": true,
  "hook_word_count": 6,
  "hashtags": ["#mumfordandsons", "#chrisstapleton", "#cmas", "#performance"],
  "title": "Judul unik klip",
  "title_unique": true,
  "caption": "Caption postingan (untuk cek kata wajib)",
  "duration_sec": 36,
  "watermark": "none",
  "overlay_format_used": true,
  "platforms": ["youtube", "instagram", "tiktok"],
  "file_path": "clip.mp4",
  "accounts_connected": {"whop": true, "content_rewards": true},
  "submission_id": "UUID-dari-Content-Rewards",
  "url": "https://www.youtube.com/shorts/....",
  "posts_today": 1,
  "views_now": 1783,
  "hours_since_post": 12.5,
  "campaign_budget_verified_at": "2026-12-12T20:56:26+07:00",
  "campaign_slots_verified_at": "2026-12-12T20:56:26+07:00",
  "campaign_rules_verified_at": "2026-12-12T20:56:26+07:00"
}
```

| Field | Type | Description |
|---|---|---|
| `campaign` | string | `mumford` \| `ella` \| `slash` |
| `footage_from_official_folder` | boolean | `true` if ALL footage is from the official campaign folder |
| `audio_live_kept` | boolean | `true` if live audio is kept (not covered by music) |
| `on_screen_text` | boolean | `true` if there is on-screen text |
| `hook_word_count` | integer | Hook word count (optional, INFORMATIONAL only — NO minimum-word rule; correction 9 Dec 2026: the live brief does not require a word count) |
| `hashtags` | list string | Hashtags used in the post |
| `title` | string | Clip title |
| `title_unique` | boolean | `true` if this title has not been used by another clip |
| `caption` | string | Post caption (optional; used for the required-word check) |
| `duration_sec` | number | Clip duration in seconds |
| `watermark` | string | `none` \| `clip-ship` \| `other` — permission is PER-CAMPAIGN (see C4) |
| `overlay_format_used` | boolean | `true` if using the format from the ClipShip_Overlays folder |
| `platforms` | list string | Platforms where the clip is posted |
| `file_path` | string | (optional, v2.1.0) Clip file path for the ffprobe probe — duration/audio/vertical checked from the REAL FILE, not declarations. Alias: `video_path`. Without it, the probe is WARN |
| `accounts_connected` | dict/list | (optional, v2.1.0) `{"whop": true, "content_rewards": true}` or `["whop", "content_rewards"]`. Without it, the account check is WARN |
| `submission_id` | string | (optional, v2.1.0) Content Rewards submission UUID — used for the tracker duplicate check |
| `url` | string | (optional, v2.1.0) Public post URL — used for the duplicate check when there is no submission_id |
| `posts_today` | integer | (optional, v2.1.0) Number of this campaign's clips already posted today on this platform (max 3) |
| `views_now` | integer | (optional, v2.3.0) Current views — used for the 15-hour submit-window check (C10) |
| `hours_since_post` | number | (optional, v2.3.0) Hours since posting — used for the 15-hour submit-window check (C10) |
| `campaign_budget_verified_at` | ISO timestamp | When budget was checked live; TTL 24h. Required once built-in facts expire |
| `campaign_slots_verified_at` | ISO timestamp | When slots/creator count was checked live; TTL 24h |
| `campaign_rules_verified_at` | ISO timestamp | When campaign rules were checked live; TTL 7d |

---

## 2. General items (all campaigns)

| # | Item | Passes if | Fail = |
|---|---|---|---|
| C0 | Campaign facts fresh | Budget/slots verified within 24h and rules within 7d (clip JSON timestamps override stale repo facts) | Expired fact = FAIL naming campaign, fact, verified timestamp, age, TTL; re-check live |
| C1 | Footage from official folder | `footage_from_official_folder` = true | Source outside the folder = rejected |
| C2 | Unique title per clip | `title` filled and `title_unique` = true | Empty/duplicate title = may be rejected |
| C3 | Minimum duration | `duration_sec` >= 8 | Below the 8-second minimum |
| C4 | Watermark allowed by campaign | `watermark` is in that campaign's allowed list — **Mumford: `none` only; Ella: `none` or `clip-ship`; Slash: `none` only** (brief locked, strict default) | Watermark outside that campaign's allowed list. Previously (bug §1.1.1 UPGRADE-PLAN) every watermark besides `none` was FAILed including `clip-ship` on Ella — fixed in v2.1.0 + regression test |
| C5 | Real-file probe (ffprobe) | `file_path` filled AND file duration ≈ declared (tolerance max 2 sec / 5%) AND file has an audio stream AND vertical resolution (height > width) | File not found / file duration ≠ declared / no audio stream / not vertical. Without `file_path` or if ffprobe is missing → **WARN** (check manually), not FAIL |
| C6 | Accounts connected (Whop + Content Rewards) | `accounts_connected` states Whop AND Content Rewards connected | One not yet connected. Without the field → **WARN** (check manually in both Settings — the lists are SEPARATE) |
| C7 | Duplicate submission (tracker) | `submission_id`/`url` not yet in `references/submission-tracker.csv` | Already in tracker = resubmission → FAIL. Without `submission_id`/`url` or tracker not found → **WARN** |
| C8 | Daily posting limit | `posts_today` (if filled) < 3 | Already 3 clips today on this platform. Without the field, this item is skipped |
| C9 | Non-lyric text present (MANUAL CHECK) | Producer watches the clip and confirms clear NON-LYRIC text (hook/comment/narration) — **not only karaoke lyrics** `[tested]` (rejection 6 Dec 2026: lyrics do not count as on-screen text) | Clip whose text is ONLY karaoke lyrics = REJECTED. **This item is NOT checked by the script** (the script only checks `on_screen_text` metadata, not text content) — must be checked manually before submit |
| C10 | 15-hour submit window (v2.3.0) | `views_now` >= 1.500 AND `hours_since_post` <= 15 (universal 15-hour rule — `campaign-rules.md` §2.4) | Below 1.500 views before 15 hours = do not submit yet; 15 hours passed without reaching 1.500 = do NOT auto-submit, report to the repo owner. Without `views_now`/`hours_since_post` → **WARN** (check manually) |

**C9 note:** `on_screen_text: true` in `clip.json` only states that text
exists on screen — the script cannot distinguish karaoke lyrics from
non-lyric text.
So C9 is always checked manually: watch the clip to the end, read all text
shown, and confirm at least one clear hook/comment/narration text
(e.g. "how is Kameron Marlowe not bigger??"). If all text shown is song
lyrics, do NOT submit — add non-lyric text first.

---

## 3. Mumford & Sons / Chris Stapleton-specific items

| # | Item | Passes if | Fail = |
|---|---|---|---|
| M1 | Live audio kept | `audio_live_kept` = true | Live audio covered/replaced by music — PROHIBITED |
| M2 | On-screen text | `on_screen_text` = true — AND the text is NON-LYRIC (see C9). `hook_word_count` is informational only (correction 9 Dec 2026: the live brief does NOT require a hook word count — the old "min 5 kata" rule was WRONG and removed) | No text / text ONLY karaoke lyrics |
| M3 | Overlays format used | `overlay_format_used` = true | Overlays format is REQUIRED in this campaign |
| M4 | Required hashtags | `#mumfordandsons #chrisstapleton #cmas #performance` all present | Required hashtag missing |
| M5 | Cross-platform | Same clip MAY go 1x per platform (not limited by preflight) | — |

**Potential conflict (note):** this campaign requires the Overlays format
(M3), while some campaigns say "posting di halaman sendiri: hapus layer
Clip Ship, tanpa watermark". **This campaign's brief wins** — if the latest
Mumford brief changes the overlay/watermark rules, update this checklist
and do not use another campaign's rules.

---

## 4. Ella Langley x Kameron Marlowe-specific items

| # | Item | Passes if | Fail = |
|---|---|---|---|
| E1 | On-screen text REQUIRED | `on_screen_text` = true — AND the text is NON-LYRIC (see C9) | No text = NOT PAID; text ONLY karaoke lyrics = REJECTED (6 Dec 2026) |
| E2 | Required hashtags | `#kameronmarlowe #country #ellalangley` all present | Required hashtag missing |
| E3 | Required word in title/caption | The word `Strangers` is in the title or caption | Required word missing |
| E4 | 1 clip = 1 platform | `platforms` contains exactly 1 platform | Cross-platform PROHIBITED |
| E5 | Posting-table duration | 15 sec – 2 min (outside that but >= 8 sec = passes with a check-the-brief note) | Below the 8-sec minimum (fails at C3) |

**Views-threshold note:** the brief states a clip must reach **2.000 views**
before it starts earning, while the $4,50 minimum-payout calculation at a
$3/1K rate = 1.500 views. Both numbers are written in the brief — **obey
2.000 views**. Preflight does not check views (only known after posting);
record this threshold in the tracker.

---

## 5. Slash-specific items

| # | Item | Passes if | Fail = |
|---|---|---|---|
| S1 | Campaign rules known | Brief open (application approved) | Brief LOCKED — preflight always FAILS |

Slash is an apply-only campaign `[needs-verification]`: rules, asset folder,
hashtags, duration, and posting limits are **locked until the application is
approved**.
No checklist can be checked before that. Do not submit Slash clips before
approval and reading the brief.

---

## 6. Running preflight

```bash
# Dari folder skill whop-clip-ship:
python3 scripts/preflight.py clip.json
python3 scripts/preflight.py clip.json --json   # output JSON
python3 scripts/preflight.py clip.json --tracker path/ke/tracker.csv
python3 scripts/preflight.py clip.json --no-probe  # lewati probe file nyata

# Exit 0 = LOLOS (boleh submit). Exit 1 = DITOLAK (perbaiki item FAIL dulu).
# Exit 2 = file JSON tidak bisa dibaca / pemakaian salah.
# WARN tidak menggagalkan — tapi wajib diperiksa manual sebelum submit.
```

**Passing example** (Mumford, 10 items + 3 WARN without `file_path` /
`accounts_connected` / `submission_id`): see the JSON example in §1 with
`audio_live_kept: true`, `hook_word_count: 6`, all four required hashtags,
`overlay_format_used: true`, `watermark: "none"`, duration 36 sec.

**Passing Ella example with watermark** (regression test for bug §1.1.1):
`campaign: "ella"`, `watermark: "clip-ship"`, complete Ella hashtags,
title containing "Strangers", `platforms: ["tiktok"]` (exactly 1),
duration 36 sec → PASSES. The same watermark on Mumford → FAIL (C4).

**Failing example** (Ella, 2/8 items pass): `on_screen_text: false`,
`duration_sec: 5`, `watermark: "other"`, hashtag only `#country`,
`title_unique: false`, `platforms: ["youtube", "tiktok"]` — 6 items FAIL,
submission REJECTED.

---

## 7. References

- Checker script: `../scripts/preflight.py`
- Detailed per-campaign rules: `../campaign-rules.md`
- Submit workflow: `../SKILL.md` Steps 5–6
- Submission tracker: `submission-tracker.csv`
