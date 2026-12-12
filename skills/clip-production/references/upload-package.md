# Upload Package — `upload_package/` Schema

> Output spec for `scripts/upload_package.py`. Title/caption/
> hashtags/cover/posting time are **measured experiments** — see
> `fyp-strategy`. Never claim "guaranteed FYP/viral".
>
> Fact labels: `[tested]` = run/measured firsthand;
> `[from-repo]` = old claim, not retested;
> `[needs-verification]` = not yet confirmable.

## 1. Package structure `[tested]`

```
upload_package/<clip_id>/
  video.mp4        # klip final (salinan dari output render)
  cover.jpg        # 1080x1920, frame terbaik (lihat §2)
  metadata.json    # judul + caption + hashtag per platform (§3)
  checklist.md     # daftar periksa sebelum posting (§4)
  loop.mp4         # OPSIONAL — varian loop ending (bila diminta)
```

`upload_package.py` can be imported by `clipkit.py` (Wave C) as a module:
`build_package(...)` returns a summary dict; a small CLI in
`__main__` for manual use. Do not write personal data
(email, account name, personal path) into `metadata.json`.

## 2. Cover — best frame, not a flat frame `[tested]`

Automatic selection rules (`pick_cover_frame`):

1. Candidates: frames at emphasis-word seconds (from `auto_punch.py`
   / `words.json`) + clip middle + 25%/75% of duration.
2. Reject flat/black frames: mean luma <20 or luma standard deviation
   <10 (black/empty frame).
3. Score each candidate: sharpness (Laplacian variance) + detected-face
   bonus (YuNet, if the model is available) — pick the highest score.
4. Output `cover.jpg` 1080x1920 (vertical clip frame as-is;
   do not re-crop).

The cover MUST NOT mislead: the frame must actually be in the clip
and represent its content (misleading title/cover ban — see
`../../references/policies.md` §5).

## 3. `metadata.json` — per-platform schema `[tested]`

```json
{
  "clip_id": "speed-gta6-01",
  "video": "video.mp4",
  "cover": "cover.jpg",
  "duration_sec": 36.7,
  "platforms": {
    "youtube": {
      "title": "Judul ≤100 karakter",
      "description": "Deskripsi + hashtag",
      "hashtags": ["#tag1", "#tag2"],
      "playlist": "Nama playlist atau null",
      "schedule_wib": "19:00"
    },
    "tiktok": {
      "caption": "Caption + hashtag",
      "hashtags": ["#tag1", "#tag2"],
      "schedule_wib": "19:00"
    },
    "instagram": {
      "caption": "Caption + hashtag",
      "hashtags": ["#tag1", "#tag2"],
      "share_to_facebook": false,
      "schedule_wib": "19:00"
    }
  }
}
```

- YouTube title ≤100 characters; TikTok/IG captions follow platform
  limits (see `../../references/platform-specs.md`).
- Hashtags: from the campaign (Whop — see `whop-clip-ship`) or from
  `moments.json`; do not add hashtags irrelevant to the content.
- `share_to_facebook: false` for Reels (repo rule
  `[from-repo]` — turn off "Share to Facebook" per Reel).
- Default operational schedule: **2x/day (07:00 + 19:00 WIB) per
  channel** `[from-repo]`; other times are experiment variables.

## 4. Pre-posting checklist `[tested]`

The generated `checklist.md` MUST contain (checked manually):

- [ ] `qa_check.py` PASS + contact sheet inspected.
- [ ] Hook visible at seconds 0–3; hook text readable without sound.
- [ ] Caption does not cover face/mouth; not covered by platform UI.
- [ ] Title/caption/hashtags match the content (not misleading).
- [ ] YouTube Studio: correct target channel (name + ID checked).
- [ ] Instagram: "Share to Facebook" OFF per Reel.
- [ ] Posting schedule recorded (07:00 / 19:00 WIB or experiment).
- [ ] After publishing: verify on the public page (video plays
      normally, title + description + hashtags shown).
