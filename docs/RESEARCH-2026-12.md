# RESEARCH — clip-agent-skills v2.0.0 → v3.0.0 (Phase 1)

> **Status:** Phase 1 research completed 4 Dec 2026. This document is the ONLY
> Phase 1 output (`docs/RESEARCH-2026-12.md`), per UPGRADE-PLAN.md §4.
> Branch: `upgrade/skills-v3`. Work plan & order: UPGRADE-PLAN.md §2
> (P1 hook/moments → P2 professional → P3 clipkit → P4 QA/loop → P5
> Remotion/ROI/CI-eval).
>
> Fact labels: **OFFICIAL FACT** = a platform/project statement on its official
> page (may be stated as fact in skills); **RECOMMENDATION** = practice
> supported by public data/studies but not an official rule; **[needs-verification]**
> = not yet confirmable, do not write as fact.
> Every factual claim cites a source + `last_verified: 2026-12-04` +
> URL. There are no "guaranteed FYP/viral" claims in this document.
>
> Method: `browser.search` + `browser.open` (official sources first),
> then run-tests on the VM for each tooling candidate (§4). Official page
> read directly: YouTube channel monetization policies
> (support.google.com, read 2026-12-04).

## 0. Test environment (VM, 4 Dec 2026)

- Python 3.12.3, ffmpeg 8.1.2, Node v24.22.1, faster-whisper 1.2.1
  (via `PYTHONPATH=$HOME/.local/lib/python3.12/site-packages`).
- RAM VERY TIGHT during research: `free` 122–371 MB, `available` 560–1.042 MB
  (total 7,7 GB). All tooling tests ran ONE AT A TIME, not
  in parallel. Disk roomy (128 GB available). CPU-only, no GPU/hwaccel.
- Already installed before research (by the coordinator): **opencv 5.1.0**,
  **pytest 9.2.0** (user site, PYTHONPATH-gated). Installed during this
  research: scenedetect 0.7.3, mediapipe 1.2.3, matplotlib 3.11.2 (user site);
  system libs `libegl1` + `libgles2` via apt (see §4.5 — NOT persistent
  if the VM is replaced).
- Environment findings (important for Phase 2):
  - numpy 2.5.5 (pulled by opencv 5.1.0) vs scipy 1.11.4: pip complains
    `scipy requires numpy<1.28.0` — a conflict warning, not fatal
    for the §4 tests, but Phase 2 scripts using scipy must be tested
    explicitly.
  - System matplotlib 3.6.3 is BROKEN with numpy 2.x
    (`numpy.core.multiarray failed to import`) — fixed with
    matplotlib 3.11.2 in the user site. Scripts importing matplotlib
    must use the user-site PYTHONPATH.

## 1. Latest specs & policies (TikTok / Reels / Shorts)

### 1.1 Maximum duration — OFFICIAL FACT

| Platform | Maximum | Source |
|---|---|---|
| YouTube Shorts | **3 minutes** (uploads ≥15 Oct 2024, square/vertical; Official Artist Channel ≥8 Dec 2025) | https://support.google.com/youtube/answer/15424877?hl=en — `last_verified: 2026-12-04` |
| YouTube Shorts | Max resolution **1080p**; **no official minimum duration** | https://www.ytdetective.com/blog/youtube-shorts-length-and-size — `last_verified: 2026-12-04` (summarizes the YouTube Help page) |
| TikTok — in-app recording | 10 minutes | TikTok Help Center, Camera tools (via https://dev.to/deepege/how-long-can-tiktok-videos-be-in-2026-limits-for-the-app-web-schedulers-and-ads-4jpp — `last_verified: 2026-12-04`) |
| TikTok — in-app file upload | 60 minutes | same source |
| TikTok — Studio web | **30 min (Help Center) vs 60 min (Creator Academy)** — two official pages STILL DIFFER (see §1.6, item #9) | same source |
| TikTok — Content Posting API | 3 min (all creators); 5/10 min (some accounts) | TikTok for Developers (via dev.to above) |
| Instagram Reels — in app | **20 minutes** (gradual rollout; some accounts still 3 min) | Instagram Help Center (via https://buffer.com/resources/instagram-reels-length/ — `last_verified: 2026-12-04`) |
| Instagram Reels — recommended to non-followers | **≤3 minutes** (since 21 Jan 2025) | same source; also https://www.feedhive.com/blog/instagram-reels-length — `last_verified: 2026-12-04` |
| Instagram Reels — via API | 3 sec–15 min, ≤300 MB | Meta developer docs (via feedhive above) |

**Repo implication:** "40–47 seconds" is still NOT a platform limit — it is the starting
default for stream/challenge clips. Practical cross-post rule: obey the campaign
minimum (Whop min 8 sec) and the recommendation limits (Reels ≤3 min for
new reach; Shorts ≤3 min).

### 1.2 Safe zone / UI overlay — OFFICIAL FACT (ads) vs organic measurements

No platform publishes an ORGANIC safe zone in pixels.
All official figures are AD templates.

| Platform | Ad template (1080×1920) | Measured organic |
|---|---|---|
| TikTok | top 240, bottom 660, left/right 120; button column 180px (x780–960) from y840 | ~top 200, bottom 334, right ~140 (adchecklab, 2026) |
| YouTube Shorts | top 288 (15%), bottom 672 (35%), left 48, right 192 → safe x48–888, y288–1248 | **NEW Nov 2026:** top ~221, bottom ~317, right ~135 — see below |
| Instagram Reels | top ~269 (14%), bottom ~672 (35%), sides ~65 (6%) | `[needs-verification]` |
| Shared safe cross-post | **x120–888, y288–1248** (narrowing to x120–780 below y840) | — |

Ad template sources: https://www.revid.ai/youtube-shorts-safe-zone —
`last_verified: 2026-12-04`; https://www.markstudios.com/tools/safe-zone-checker —
`last_verified: 2026-12-04`.

**Latest organic Shorts measurement (RECOMMENDATION, not official):**
Fernya measured from YouTube iOS app screenshots v21.44.4 (Nov 2026):
top ~221 px, bottom ~317 px, right ~135 px; title+channel ~y1603–1776,
bottom tab bar y1824–1920. Self-labeled "preliminary estimate".
Source: https://fernya.netlify.app/guides/youtube-shorts-safe-zone/ —
`last_verified: 2026-12-04`.
Note: the Shorts player changed in June 2026 (thumbs-up → heart, dislike button
removed) — source: https://www.markstudios.com/tools/youtube-shorts-safe-zone —
`last_verified: 2026-12-04`.

**Repo implication:** the two-layer caption preset (D6) STAYS CORRECT.
Shorts-only y1500–1560 is consistent with Nov 2026 organic (bottom ~317 →
safe to ~y1603; title starts ~y1603), but violates the ad template
(safe to y1248). Cross-post ≤1248 stays the default preset when publishing on
>1 platform. Own-phone measurements are still needed for organic
TikTok/Reels (see §7, #3).

### 1.3 "Unoriginal / reused" content rules — OFFICIAL FACT (AUDIT §11 #8: CLOSED)

**YouTube — Channel monetization policies** (read directly 2026-12-04):
https://support.google.com/youtubecreatorstudio/answer/1311392?hl=en —
`last_verified: 2026-12-04`.
- 15 Jul 2025: the "repetitious content" policy was renamed
  **"inauthentic content"** (repetitive / mass-produced). The current page
  has three sections: **Generic or Repetitive Content**, **Unsatisfying or
  Off-putting Content**, **AI Personas Related to Sensitive Topics**.
- Content must be original & authentic: "not be mass-produced, generic,
  repetitive, or manipulative". Content that "looks like it's made with a
  template, or may feel repetitive to viewers after watching several
  videos in a row" = not monetizable.
- **AI-generated content made with generic or unoriginal templates giving
  the impression of mass production without adding the creator's original,
  authentic insights or perspective** = MUST NOT be monetized.
- **Reused content** (without significant original commentary / substantive
  modification / educational-entertainment value) is judged per whole CHANNEL;
  if a reviewer cannot tell you made it, monetization can be
  revoked from the ENTIRE channel. The original creator's permission does NOT save it
  (reused ≠ copyright).
- ALLOWED (official examples): clips for critical review; film scenes
  with rewritten dialogue + replaced voiceover; sports replays with
  explanation; reaction videos WITH commentary; edited footage + storyline
  and commentary; Shorts remix edits + original content; content mainly
  featuring the uploader; reused content where the creator appears
  or explains their addition; edits with audio-visual effects showing
  substantive editing.
- PROHIBITED (official examples): favorite show moments strung together without
  narration; compilations of short videos from other social media; mostly
  non-verbal reactions without voice commentary; exclusive readings of others'
  material; songs pitch/speed-changed but otherwise identical.
- **Direct impact on the repo:** Clip Ship clips (stream/concert cuts +
  captions + reframe + hook) fall in the "allowed" category ONLY if
  the transformation is real and visible (commentary/context/substantive
  editing), not a raw repost. Repetitive templates without per-video substance
  variation = "inauthentic" risk.

**TikTok — Community Guidelines** (effective 24 Sep 2026, released 25 Aug 2026):
- Content is **ineligible for the For You feed** if it "includes unoriginal or
  reused material without anything new"; examples: "Reused or unoriginal
  content posted without creative edits, such as clips that show someone
  else's watermark or logo" and "Low-quality or minimally edited content,
  such as short clips made from GIFs only".
- Originality guidance (Creator Academy): 4 types — copied whole from
  others; mostly repurposed without creative edits; combined from multiple
  sources without added info/value; others' watermark/logo.
- Consequence = distribution suppression (FYF-ineligible), not removal;
  also ineligible for the Creator Rewards Program.
- Sources: https://contentiq.media/rules/tiktok —
  `last_verified: 2026-12-04`; https://www.clyper.io/guides/tiktok-unoriginal-content —
  `last_verified: 2026-12-04`.

**Instagram — Recommendations Guidelines + monetization:**
- Since 30 Apr 2026 the originality rule expanded from Reels to photos &
  carousels: accounts that "primarily post unoriginal content" are not
  recommended to non-followers until most posts in a rolling 30-day
  window are judged original. Reported threshold:
  10+ unoriginal posts in 30 days → recommendation-ineligible.
- NOT enough (explicitly stated): borders, watermarks, subtitles,
  caption credits, speed changes. COUNTED: unique on-screen text
  giving context beyond mere description; creative graphics
  giving new info; transformative Remixes.
- Instagram's official test: "if your contribution were removed and the post
  stayed practically the same, it needs more of you in it."
- Duplicates: only the original version is recommended.
- IG monetization (Gifts + invite-only bonuses) excludes unoriginal
  content.
- Sources: https://fastclips.app/learn/instagram-reels-for-clippers —
  `last_verified: 2026-12-04`; https://www.tryclipup.com/instagram-unoriginal-content-policy —
  `last_verified: 2026-12-04`; https://stramedia.ch/thinking/instagram-original-content-rule/ —
  `last_verified: 2026-12-04`.

### 1.4 Monetization / Creator Rewards — OFFICIAL FACT

**YouTube Partner Program** (current thresholds; the 1 Feb 2027 change was
announced 10 Aug 2026):
- Fan funding + Shopping: 500 subscribers + 3 public uploads/90 days +
  3.000 valid watch hours/12 months OR 3 million valid Shorts views/90 days.
- Ad revenue + Premium: 1.000 subscribers + 4.000 watch hours/12 months OR
  10 million Shorts views/90 days (valid until 31 Jan 2027).
- **From 1 Feb 2027 (new entrants): 1.000 subscribers + 8.000 hours/365 days
  OR 20 million Shorts views/90 days.** Existing partners keep their status
  (must accept the new terms in Studio before 31 Jan 2027).
- From 1 Feb 2027, Shorts revenue sharing (ads + subscription)
  requires 10 million qualified Shorts views in a rolling 90 days.
- Sources (summarizing official YouTube Help pages):
  https://vidiq.com/youtube-monetization-checker/ —
  `last_verified: 2026-12-04`;
  https://air.io/en/monetization/youtube-partner-program-requirements-2026-the-complete-guide —
  `last_verified: 2026-12-04`;
  https://www.trackmedia.app/blog/how-to-make-money-on-youtube —
  `last_verified: 2026-12-04`.

**TikTok Creator Rewards Program:**
- Videos ≥1 minute, original content "designed, filmed, and produced by
  you"; needs 1.000 qualified For You feed views before rewards start
  accruing; the account needs 10.000 followers + 100.000 views in the
  last 30 days.
- NOT original per TikTok: Duet/Stitch; whole copies + others'
  watermarks; reproductions with minor modifications (including sped up,
  filters, static text, stickers); compilations without a new idea.
- Sources: https://www.clyper.io/guides/tiktok-unoriginal-content —
  `last_verified: 2026-12-04`; https://fyproof.com/guides/tiktok-creator-rewards-eligible-videos —
  `last_verified: 2026-12-04`.

**Instagram:** Reels payouts limited to invite-only bonuses + Gifts;
unoriginal content excluded. Source: https://fastclips.app/learn/instagram-reels-for-clippers —
`last_verified: 2026-12-04`.

### 1.5 AI-generated labels — OFFICIAL FACT

**YouTube (update 27 May 2026):**
- Disclosure required ONLY for AI content that is "meaningfully altered or
  generated and appears photorealistic": a real person appearing to say/do
  things they did not; real event/place footage altered; a realistic scene
  that never happened; AI music as the video's main focus.
- NOT required: minor aesthetic edits (filters, color correction), production
  help (AI script/outline), non-realistic content (animation/fantasy).
- The label moved to a more visible position: long-form right below the
  player; **Shorts as an overlay on the video itself**.
- From May 2026: automatic detection — if the creator skips the "AI use" survey
  at upload and the system detects significant photorealistic AI use,
  the label is applied automatically (correctable in Studio,
  except content from YouTube's own AI tools such as Veo/Dream Screen
  and files with full-generative C2PA metadata — those labels are permanent).
- **The label alone does NOT change recommendations or monetization eligibility**
  (stated explicitly by YouTube).
- Sources: https://blog.google/intl/en-in/products/platforms/improving-ai-labels-for-viewers-and-creators/ —
  `last_verified: 2026-12-04`; https://whatblag.com/guides/youtube-ai-disclosure/ —
  `last_verified: 2026-12-04`.

**TikTok:** label required (AIGC label, or a clear caption/watermark/sticker)
for significantly AI-generated/edited content showing realistic-looking
people/scenes (Creator Academy, updated 26 Sep
2026). Not needed for small edits (color correction, reframing,
cropping), artistic styles (anime), or generic TTS that is not a recognized
person's voice. Violations: removal/restriction/automatic label.
Source: https://www.oposto.app/en/blog/ai-generated-content-label-tiktok-instagram-youtube —
`last_verified: 2026-12-04`.

**Meta (Instagram/Facebook/Threads, since May 2024):** label required for
photorealistic video or realistic audio made/altered digitally
(including AI). Images do NOT require labels, but Meta may
label them itself if detected. The "AI info" label is applied automatically
when detected.
Source: https://bigpipe.agency/ai-disclosure-requirements —
`last_verified: 2026-12-04`.

**Repo implication:** Clip Ship clips (real live footage + captions + reframe)
are not photorealistic AI content → no AI label needed. A label IS required
if Phase 2 uses: realistic AI images replacing footage, a real
person's voice clone, or a scene that never happened. Practical
rule: answer the "AI use" survey honestly on every upload; TTS
narration (ElevenLabs/Piper) for Fakta = a generic narrator voice, not
an imitated real person's voice → not in the required category (but
note in each video's `sources.md` that the narration uses TTS).

### 1.6 Music policy — OFFICIAL FACT (summary)

- All three platforms license their in-app music libraries for **personal,
  non-commercial use** only. Commercial/brand/sponsored content must
  use commercial libraries: TikTok Commercial Music Library, Meta
  Sound Collection.
- YouTube Shorts: the in-app Shorts audio library (label-partner songs
  under Shorts agreements; some songs max 60–90 sec) + YouTube Audio
  Library (royalty-free, no Content ID claims; CC tracks need description
  credit). Commercial songs attached from an external editor = unlicensed
  → claims/blocks possible. Shorts >1 minute + an active Content ID claim:
  BEFORE 24 Sep 2026 blocked globally; SINCE 24 Sep 2026 no
  longer auto-blocked (can still be restricted/demonetized by others).
- One song carries TWO rights (composition + recording); a license covering
  only one does not clear the song.
- Sources: https://tallyterms.com/blog/music-in-sponsored-and-business-posts —
  `last_verified: 2026-12-04`; https://www.shortclips.jp/en/guides/short-video-bgm-copyright —
  `last_verified: 2026-12-04`; https://www.clyper.io/guides/how-to-add-music-to-a-video —
  `last_verified: 2026-12-04`.
- **Repo implication:** NEVER replace Whop campaign live audio
  with music (already a repo rule). Fakta/Remotion music beds ONLY from
  YouTube Audio Library / Pixabay / Freesound-CC0 (see §5.3).

### 1.7 AUDIT §11 re-verification — items #3, #4, #8, #9, #10

| # | Item | This research's verdict |
|---|---|---|
| #3 | ORGANIC safe zone per platform | **PARTIALLY CLOSED.** Organic Shorts now has a fresh Nov 2026 measurement (Fernya, iOS v21.44.4: top ~221, bottom ~317, right ~135 — "preliminary estimate"). Organic TikTok/Reels: still open (figures differ between sources, no fresh measurement cited). Own-phone screenshots still needed. |
| #4 | Bitrate + file size limits (organic) | **PARTIALLY CLOSED.** YouTube publishes RECOMMENDED upload bitrates (1080p SDR 8 Mbps @24–30 fps / 12 Mbps @48–60 fps; audio AAC-LC 48 kHz 384 kbps stereo; MP4 faststart) — https://support.google.com/youtube/answer/1722171?hl=en — `last_verified: 2026-12-04`. File size limits: TikTok Studio web <10 GB (official); YouTube 256 GB / 12 hours (verified accounts). Organic TikTok/IG: NO official figures → still open. |
| #8 | Latest reused/unoriginal monetization rules (YouTube) | **CLOSED.** Official YouTube page read directly (§1.3): "inauthentic content" (15 Jul 2025) + three policy sections + allowed/prohibited examples. TikTok CG 24 Sep 2026 + IG 30 Apr 2026 also verified. |
| #9 | TikTok Studio web: 30 vs 60 minutes | **PARTIALLY CLOSED (conflict VERIFIED still present).** Three independent sources (dev.to 8 Nov 2026, trackmedia 22 Oct 2026, postnext 19 Nov 2026) all found: Help Center "Tools for creators" = 30 min, MP4/WebM, ≥720×1280, <10 GB; Creator Academy "TikTok Studio on the web" (updated Jan 2026 / 10 Sep 2026) = 60 min, up to 30 GB. No source can determine which is true on your own account's upload screen. **Practical rule: plan web uploads ≤30 min and <10 GB; beyond that use the phone app.** |
| #10 | −14 LUFS as an OFFICIAL TikTok/IG target | **PARTIALLY CLOSED.** −14 LUFS is YouTube's "preferred loudness level" (Wikipedia, https://en.wikipedia.org/wiki/Loudness_normalization — `last_verified: 2026-12-04`); YouTube turns down louder videos, does not raise quiet ones. TikTok/IG: NO public spec found — all sources call it "common practice". So: **−14 LUFS / TP ≤ −1 dBTP stays the repo working target (common practice), NOT an official TikTok/IG spec.** Do not write "official" in skills. |

## 2. Officially stated ranking signals

> Principle: only official statements (official Help/blog pages, quoted
> platform staff statements) may become FACT in skills. Weights,
> percentage thresholds, and "points" are NEVER published by any
> platform — all such figures are **[needs-verification]**.

### 2.1 YouTube Shorts — OFFICIAL FACT

From the Help pages "Shorts search and discovery" + "performance signals"
(summarized and quoted by two independent authors who read the same
pages):
- Shorts are ranked by **performance + per-viewer personalization**.
  The system "has no opinion about what type of Shorts you make".
- Three sequential questions: (1) **Appeal** — do viewers choose to
  watch vs swipe away ("viewed vs swiped away", "Stayed to watch");
  (2) **Engagement** — do they stay (average view duration,
  average percentage viewed); (3) **Satisfaction** — do they enjoy it
  (likes + post-watch survey results).
- Personalization: Shorts & channels the viewer has enjoyed, topics
  watched, trending songs/audio they engaged with.
- External factors: topic interest, competition (other better-performing
  Shorts), seasonality.
- **No weights, swipe-away thresholds, or posting-frequency rules
  are published.**
- Since 24 Aug 2026: a view counts from the first frame; "engaged
  views" is the stricter count (and the basis of most Analytics + earnings).
- Sources: https://superdirector.app/how-to/youtube-shorts-algorithm-explained —
  `last_verified: 2026-12-04`; https://www.clyper.io/guides/youtube-shorts-algorithm —
  `last_verified: 2026-12-04`; https://creativital.space/blog/youtube-shorts-algorithm —
  `last_verified: 2026-12-04`.
- Staff statements (credible, not documentation): Todd Sherman (ex-product
  lead Shorts, 2023): "the audience is the algorithm" — reach grows/
  shrinks with seed-audience response. Todd Beaupre (Sr Director
  Growth & Discovery, Creator Insider 1 Sep 2026): recommendations are pulled
  per viewer on opening the app, using watch history, time of day,
  device. Rene Ritchie (Creator Liaison, 2024): "the algorithm follows
  the audience".

### 2.2 TikTok For You feed — OFFICIAL FACT

From TikTok Newsroom 2020, "How TikTok recommends videos #ForYou"
(still TikTok's canonical explanation; quoted consistently by all 2026
guides):
- Three signal groups, **with different weights**: (1) **User
  interactions — heaviest**: videos liked/shared/commented/
  watched to the end / skipped / marked "Not interested", accounts
  followed; (2) **Video information — medium**: captions, sounds,
  hashtags, effects, topics; (3) **Device & account settings — lightest**:
  language, country, device type.
- **The strongest explicitly stated interest indicator: whether the
  user watches the video to completion** — TikTok gives completing a longer
  video more weight than viewer-creator country match.
- **Follower count is NOT a direct ranking factor**; every video is tested
  with a fresh seed audience.
- "Your first set of likes, comments, and replays will initiate an
  early round of recommendations" (Newsroom) — early interaction triggers the
  next recommendation round.
- Sources: https://blog.hootsuite.com/tiktok-algorithm/ —
  `last_verified: 2026-12-04`; https://onlysocial.io/tiktok-algorithm/ —
  `last_verified: 2026-12-04`; https://medium.com/postbuzz/how-the-tiktok-algorithm-works-in-2026-and-what-it-ranks-6d3e03fe3daf —
  `last_verified: 2026-12-04`.

### 2.3 Instagram Reels — OFFICIAL FACT (limited) + vendor data

- Official statement found: Adam Mosseri — there is no single ideal
  duration; the system looks at **watch time AND percentage watched**. No
  Help page details Reels signal weights on par with TikTok/YouTube.
- **Vendor data (RECOMMENDATION, not official):** Buffer, 2,7 million Reels
  (1 Jan–15 Aug 2026): 90 sec–3 min Reels had the highest reach (+4–7%
  vs account baseline); >3 min Reels the highest engagement.
  FeedHive, a sample of 8.000 Reels (13 Jul–12 Nov 2026): 30–60 sec
  highest reach (+8–18%). Socialinsider, 6 million brand Reels
  (Jan–Jun 2026): 45–60 sec highest engagement (0,35%).
  Sources: https://buffer.com/resources/instagram-reels-length/ —
  `last_verified: 2026-12-04`; https://www.feedhive.com/blog/instagram-reels-length —
  `last_verified: 2026-12-04`.

### 2.4 What is NOT fact — community speculation, stays [needs-verification]

- Interaction point systems ("1 like = 1 point, share = 5 points", etc.):
  TikTok has NEVER confirmed any point system.
- Percentage thresholds ("needs 70% view-through", "Shorts 73% / TikTok 78% /
  Reels 65%", "3 sec retention >70%", "completion 55%+"): present on NO
  official page; those figures are vendor/creator hypotheses.
- "First 1.000-viewer seed", "5-second retention checkpoint since Apr
  2025", "loops count as extra views": unverified in
  official sources.
- Metric targets in skills MUST be written as comparisons against your own
  channel's median (as fyp-strategy already does), not universal
  thresholds.

## 3. Current short-form editing practice (2026)

Summary from credible sources (platform creator blogs, public data studies,
creators who open their metrics). Not a copy; quoted figures only where
sourced.

### 3.1 Hooks & retention

- **A hook in the first 1–3 seconds** is every source's consensus; some
  practitioners narrow it to the first 1,5 seconds (the opening frame must already
  contain a face mid-emotion / a contradictory claim / an unexpected
  visual). Social Media Examiner (quoted by terramarketgroup): the average
  TikTok/Reel loses **47% of its audience in the first 3 seconds**.
  Sources: https://www.writepanda.ai/blog/how-to-create-youtube-shorts-viral/ —
  `last_verified: 2026-12-04`; https://www.terramarketgroup.com/blog/short-form-video-retention-hooks-2026-25-openers-and-testable-formulas —
  `last_verified: 2026-12-04`.
- **ACM CHI 2024 study** (9,2 million TikTok recommendations, 347 users):
  only **45%** of recommended videos were watched to completion;
  **24%** skipped before 20% of duration; **40%** ended before halfway.
  Source (quoting the study): https://www.revid.ai/blog/how-to-make-cool-edits —
  `last_verified: 2026-12-04`.
- **A visual change every 1–3 seconds** (cut, punch-in, B-roll) before
  boredom; start right at the most surprising moment, trim throat-clearing.
- **Burned-in, word-by-word captions**, not
  platform captions (off by default & not where eyes look). The claim "80% of Shorts are watched muted" circulates widely
  (writepanda) — **its primary source is unverified**, so in skills
  write "most viewers watch muted" without a figure, or
  cite the Facebook study (captioned videos +16% reach, via Atlantis Press,
  quoted by revid.ai).
- **Loop close:** the final frame flows back into the opening frame so the
  platform replays it; pattern: end with the same setup as the start.
- **One idea per video; one payoff.** Narrative loop: open at 0–3 sec,
  close at the end; do not answer too early.
- **Sound design > music choice:** whoosh on each cut, thump on emphasis
  frames, a quiet music bed (~30% volume) under dialogue.
- **9:16 full-bleed, no letterbox.**
- **Duration sweet spots (practitioner RECOMMENDATION, not official):** 15–45 sec
  for the highest replay rate; 20–35 sec for informative; 12–18 sec
  for punchlines. Source: writepanda (above).

### 3.2 Caption style

- Bold sans-serif font, high contrast; **Montserrat ExtraBold/Black**
  is the most common caption font (see §3.4 for figures).
- 1–3 words per screen, word appearance synced to speech; keyword
  emphasis via color/size (not blink/pop-in animation — the repo rule
  still applies).
- Text under 5% of frame height is hard to read on phones; over 12% covers
  too much video; practically 7–9% of frame height (RECOMMENDATION from
  a 2026 caption guide — https://rendercut.io/best-fonts-for-video-captions-on-mobile —
  `last_verified: 2026-12-04`).
- Keep text inside the safe zone (§1.2); avoid the right 15% + bottom 20%
  (platform buttons & captions).

### 3.3 Series format (2026 playbook)

- Platforms now provide serialization infrastructure: **YouTube Shorts
  Series** (sequential episodes, custom thumbnail per episode),
  TikTok series tagging, Instagram's Series feature.
- 30–45 sec episode template: (1) **2–3 sec recap hook** (minimum context
  + the previous episode's open question); (2) **15–25 sec escalation**
  (this episode's payload — must satisfy standalone); (3)
  **3–5 sec cliffhanger** (one new question, ideally visual).
- Chain rule: **every episode resolves its OWN payload and
  opens a question the next episode answers**. Cliffhangers must be
  specific & imaginable ("apakah refund-nya
  disetujui?" — not "apa yang terjadi selanjutnya?"); the next episode
  MUST answer that loop within the first 5 seconds, or viewers feel
  trapped.
- Practical floor: minimum 3 parts; above 7–8 parts without a
  platform-native reason, attrition hardens.
- Measured signal: Episode 1 → 2 conversion is the series' "vital sign".
- Sprout Social Q2 2025 survey (2.000+ users): 57% want brands to
  prioritize **original content series**; Deloitte estimates
  in-app micro-series revenue at US$7,8 billion (2026) — both
  cited as market context, not performance promises.
- Sources: https://videoideas.org/blogs/youtube-shorts-series-retention-playbook —
  `last_verified: 2026-12-04`; https://www.influencers-time.com/cliffhanger-series-the-retention-loop-that-beats-one-off-pos/ —
  `last_verified: 2026-12-04`; https://www.nurdd.club/blogs/episodic-content-strategy-social-media-india-2026 —
  `last_verified: 2026-12-04`.

### 3.4 Caption font figures — AUDIT §11 #11: CLOSED

The repo claim "61% of 2 million videos; 34,8% of Submagic exports Oct–Nov 2026"
turned out to be TWO different samples mixed together — both now sourced:
- **61% of ~2 million videos** = Submagic's **April 2025** sample (TikTok,
  Reels, YouTube). Source: https://monty.fast/blog/best-font-for-subtitles/ —
  `last_verified: 2026-12-04`.
- **34,8% of Submagic export videos, 51,5% of creators** = exports 15 Oct–14 Nov
  2026 (not API). Montserrat stays #1, ahead of Arial (9,2%) and
  Poppins (6,6%). Submagic's own note: Montserrat is their template
  default font, so part of the lead comes from users who never change the default.
- Source: https://www.submagic.co/blog/best-font-for-subtitle —
  `last_verified: 2026-12-04`.
- **Correct wording in skills:** "Montserrat is the most common caption font
  in Submagic exports (34,8% of videos Oct–Nov 2026; 61% in the
  ~2 million-video Apr 2025 sample)". Do not merge the two figures into one claim.

## 4. Local tooling — transcription / diarization / face-tracking

All candidates run-tested on the VM (4 Dec 2026), ONE AT A TIME, `free -m`
before each heavy step. Per-tool decisions are in the §4.8 table.

### 4.1 faster-whisper 1.2.1 — USE (already installed)

- License: **MIT** (SYSTRAN; CTranslate2 also MIT). Latest stable version:
  **1.2.1** (31 Oct 2025). Source: https://whipscribe.com/tools/faster-whisper —
  `last_verified: 2026-12-04`.
- VM test: import OK; the `tiny` int8 CPU model loaded + transcribed 3,13 sec of
  Indonesian audio (Piper narration, §5) in **2,6 sec total**.
  Result: "Ubudu buat abadi bisa kembali menjadi baik." (mishearing
  "Ubur-ubur"→"Ubudu", "bayi"→"baik" — normal for the tiny model; timing was
  being tested, not content).
- **PITFALL (re-confirmed in this research): the path-file API is BROKEN
  in this env** — `transcribe('/tmp/x.wav')` fails:
  `TypeError: av.open() got an unexpected keyword argument
  'metadata_errors'` (PyAV mismatched with faster-whisper 1.2.1).
  **Working workaround:** decode via ffmpeg to 16 kHz mono PCM
  numpy, then `transcribe(ndarray)` — exactly the pitfall already
  documented in TESTING.md §3.1. Phase 2 scripts MUST use the numpy
  path, not file paths.
- The `small` model for final timing stays [needs-verification] on real TTS
  audio (Phase 3).

### 4.2 opencv 5.1.0 + pytest 9.2.0 — USE (already installed)

- opencv 5.1.0: license **Apache-2.0** (since 4.5.0). `import cv2` OK;
  used as the foundation for YuNet (§4.4) and scenedetect (§4.3).
  Note: opencv 5.x pulls numpy 2.5.5 (see the §0 conflict).
- pytest 9.2.0: license **MIT**. Installed; no tests were
  run in this research (tests written in Phase 2, G13).

### 4.3 scenedetect (PySceneDetect) 0.7.3 — USE

- License: **BSD-3-Clause**. Latest stable version: **0.7.3** (8 Nov 2026;
  0.7.2 on 12 Oct 2026). Source: https://pypi.org/project/scenedetect/0.7.2/ —
  `last_verified: 2026-12-04`.
- VM test: `pip install --user scenedetect` succeeded (pulling
  opencv-python 5.1.0.95 + numpy 2.5.5 + click/tqdm; a scipy 1.11.4 vs numpy 2.5.5
  conflict warning — not fatal).
- Detection test: synthetic 640×360 6 sec video (3 sec testsrc + 3 sec solid
  red) → `detect-content` found **2 scenes, cut exactly at 3,0 sec**,
  ~850 FPS. Control test (two identical testsrc segments) → 0 cuts, correct
  (no visual change).
- Suits G7 (scene-change signal in `find_moments.py`).

### 4.4 YuNet (OpenCV Zoo, 2023mar) — USE (main facecam detection)

- Weights license: **MIT** (LICENSE file in opencv_zoo); OpenCV library
  Apache-2.0. Model ~227 KB, ONNX, CPU. License source:
  https://www.aiterra.co.il/models/LICENSES.txt —
  `last_verified: 2026-12-04` (quoting the YuNet LICENSE in opencv_zoo).
- VM test: model `face_detection_yunet_2023mar.onnx` downloaded (232.589
  bytes); `cv2.FaceDetectorYN_create` + `detect` on a 512×512 Lena photo
  → **1 face, score 0,909, 0,09 sec** (same as the repo's earlier test).
- **PITFALL (new, important for `reframe.py`): in cv2 5.1.0, the result
  column order is NOT `[x, y, w, h, confidence, ...]`** — result rows are
  shaped `[x, y, w, h, landmark×10, confidence]`; confidence is the
  **LAST element (index 14)**, value 0,909. Reading `f[4]`
  as the score yields a landmark coordinate (271,6 in
  this test). `reframe.py` MUST read the last element as the score.

### 4.5 MediaPipe 1.2.3 — DEFER (backup; YuNet is lighter)

- License: **Apache-2.0** (Google). Latest stable version: **1.2.3**
  (PyPI, Nov 2026). BlazeFace face detection (short-range) + 478
  3D landmarks, 52 blendshapes, pose — capabilities YuNet does NOT have.
- VM test (succeeded, BUT with setup cost):
  - `pip install --user mediapipe` succeeded (1.2.3).
  - **First import failure:** `import mediapipe` pulled the broken system
    matplotlib 3.6.3 with numpy 2.x → fixed with
    matplotlib 3.11.2 in the user site (see §0).
  - **Second failure:** the Tasks API needs system libs `libEGL.so.1` then
    `libGLESv2.so.2`, absent on the headless VM → fixed with
    `apt-get install libegl1 libgles2` (succeeded, fast). **Neither lib
    persists if the VM is replaced** (outside `$HOME`).
  - **The legacy `mp.solutions` API is GONE in 1.2.x**
    (`AttributeError: module 'mediapipe' has no attribute 'solutions'`)
    — the **Tasks API** (`mp.tasks.python.vision`) is mandatory.
  - Final test (Tasks API, BlazeFace short-range .tflite model 229.746
    bytes, CPU XNNPACK): Lena photo → **1 face, score 0,866,
    bbox (197, 221, 160, 160), 0,59 sec** (including init).
- DEFER decision: for v3 needs (facecam detection + tracking),
  YuNet suffices, is faster (0,09 vs 0,59 sec), with no system
  dependencies and no matplotlib. MediaPipe gets used only if Phase 2
  needs landmarks/pose/blendshapes — with the setup notes above
  written into prerequisites (apt libegl1+libgles2, user-site matplotlib,
  Tasks API).

### 4.6 WhisperX 3.8.6 — DEFER (do not use on this VM)

- License: code **BSD-2-Clause**; uses faster-whisper (MIT) +
  wav2vec2 alignment + pyannote diarization (see §4.7). Latest stable
  version: **3.8.6** (25 May 2026). Source:
  https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/whisperx-diarization-word-level-timestamps —
  `last_verified: 2026-12-04`.
- Added value vs faster-whisper: word-level timestamps via wav2vec2 forced
  alignment + per-word speaker diarization. README claim: ~70×
  real-time with large-v2 on GPU.
- **Install facts (tested 4 Dec 2026): WhisperX pulls torch 2.8.0
  (887,9 MB wheel) plus a large dependency chain (torchaudio,
  transformers, pyannote.audio, speechbrain, etc.).** The first attempt
  FAILED: pip used /tmp (512 MB tmpfs) as its temp dir →
  `OSError: [Errno 28] No space left on device` at 225 MB of
  887,9 MB. Retry with `TMPDIR` on the home disk: ran **>13 minutes**,
  temp ballooned to 2,6 GB, **not a single package installed**
  (site-packages stayed 1,2 GB, `import whisperx` kept failing), pip still
  downloading/building dependencies — the install was STOPPED (SIGTERM) and
  temp cleaned; no torch/whisperx residue in the user site.
  Lesson: **large wheels REQUIRE `TMPDIR` on the home disk, not /tmp.**
- **DEFER decision:** the install weight is not worth the added
  value on this VM — faster-whisper already covers transcription +
  word timing; WhisperX's added value (wav2vec2 alignment +
  diarization) cannot be proven here, and its diarization
  still needs an HF token (below). Re-evaluate with a GPU machine /
  faster network.
- **Certain limitations (regardless of install):**
  diarization uses the gated model
  `pyannote/speaker-diarization-community-1` — needs an HF account, accepting
  the model terms, and an HF read token. This research was PROHIBITED from using
  any credentials/tokens, so **WhisperX diarization COULD NOT be
  tested in this research**; only transcription + alignment (without
  `--diarize`) could be tested. CPU mode exists
  (`--device cpu --compute_type int8`) but is slow vs GPU.

### 4.7 pyannote.audio (speaker-diarization-community-1) — DEFER

- License: code **MIT**; community-1 model weights **CC-BY-4.0**
  (commercial allowed, attribution required). **Model GATED on Hugging Face:**
  login + accepting terms required (including sharing contact info and
  receiving periodic pyannote email) + an HF read token to download.
  Sources: https://acta.ai/blogs/whisperx-vs-pyannote-local-speaker-diarization —
  `last_verified: 2026-12-04`; https://www.ssdnodes.com/learn/speaker-diarization-on-a-vps —
  `last_verified: 2026-12-04`.
- **NOT run-tested on the VM** (deliberately): without an HF token, the diarization
  pipeline cannot download the model; this research used no
  credentials/tokens. Installing also pulls torch (see §4.6).
- DEFER decision: diarization is deferred until (a) the owner accepts the
  HF model terms and provides a safe way to use the token (tokens NEVER
  enter the repo), and (b) a machine with roomier RAM /
  a GPU exists. For v3, diarization needs (2-speaker podcasts, G4)
  can first be approached without full diarization: active-face tracking
  (YuNet) + speech pauses (silencedetect) as a speaker-switch proxy.
- Noted alternatives (NOT tested, [needs-verification]):
  NVIDIA NeMo Sortformer (Apache-2.0) and NVIDIA Nemotron-3-Diarization
  (OpenMDW License, NOT gated — no token). Phase 2 candidates if
  pyannote stays blocked.

### 4.8 Tooling decisions

| Tool | Version | License | VM test result (4 Dec 2026) | Decision |
|---|---|---|---|---|
| faster-whisper | 1.2.1 | MIT | tiny int8: 3,13 sec ID audio → 2,6 sec; path-file API BROKEN (PyAV), numpy path OK | **USE** (main transcription) |
| opencv (cv2) | 5.1.0 | Apache-2.0 | import OK; YuNet/scenedetect foundation | **USE** |
| pytest | 9.2.0 | MIT | installed; tests written in Phase 2 | **USE** |
| scenedetect | 0.7.3 | BSD-3-Clause | synthetic 3 sec cut detected (2 scenes, ~850 FPS) | **USE** (G7 scene-change signal) |
| YuNet 2023mar | 2023mar | MIT (weights) | Lena: 1 face, score 0,909, 0,09 sec | **USE** (main facecam/reframe) |
| MediaPipe | 1.2.3 | Apache-2.0 | Lena: 1 face, score 0,866, 0,59 sec; needs apt libegl1+libgles2 + matplotlib 3.11.2; `solutions` API gone (Tasks API mandatory) | **DEFER** (backup; needed if landmarks/pose required) |
| WhisperX | 3.8.6 | BSD-2-Clause | install failed 2×: (1) /tmp tmpfs full at 225/888 MB torch; (2) TMPDIR-disk retry >13 min, 2,6 GB temp, 0 packages installed → stopped; diarization needs an HF token (untestable) | **DEFER** (do not use on this VM; re-evaluate with a GPU) |
| pyannote.audio | community-1 | MIT (code) / CC-BY-4.0 (weights, GATED) | NOT tested (needs an HF token — prohibited in this research) | **DEFER** (needs the owner to accept HF terms) |
| Piper (engine) | piper-tts 1.8.0 | GPL-3.0-or-later (OHF-Voice/piper1-gpl) | 3,13 sec ID audio generated (see §5) | **USE WITH LIMITS** (see §5: non-commercial ID voice) |

## 5. Safely licensed TTS & SFX/music

Comparison ONLY (D4: no new paid TTS yet). No
purchases/subscriptions were made. Prices in USD, checked Nov 2026
(may change — recheck before buying).

### 5.1 Indonesian TTS — comparison

| Option | ID quality | License | Cost (Nov 2026) | Verdict |
|---|---|---|---|---|
| **ElevenLabs** (already the repo's official option; the Senandika voice is used in production) | Best in class; Multilingual v2 supports ID (29 languages); v3 70+ languages; native ID voices: Andi, Putri Maharani, Bian, Dakocan, Ahmad | Commercial license on ALL paid plans; Free = non-commercial + attribution | Free 10 thousand credits/mo; Starter $6/mo (30 thousand credits); Creator $22/mo (121 thousand); Pro $99/mo (600 thousand); 1 credit/character. API: v3/Multilingual v2 $80/1 million characters; Turbo/Flash $40/1 million | **USE (main)** — already used in the field; the only premium ID TTS proven in repo production |
| **Piper `id_ID-news_tts-medium`** (already installed on the VM) | Good for drafts; Piper's only official ID voice | **NON-COMMERCIAL** — a Lessac descendant (research-only); on TTS.ai's non-commercial list + excluded by the loudness.ai license study (102 of 177 official Piper files excluded for this reason). Engine GPL-3.0-or-later; each voice has its own license | Free (local, CPU) | **DO NOT USE for monetized/Clip Ship content.** Allowed for internal drafts / timing tests. If Fakta narration must be commercial, move to ElevenLabs / Google Cloud TTS |
| **Google Cloud TTS (id-ID)** | Good (Neural2/WaveNet); no voice cloning | Google Cloud terms (commercial, pay per use) | Standard/WaveNet $4/1 million characters (4 million free/mo); Neural2 $16/1 million (1 million free); Chirp 3 HD $30/1 million (1 million free); Studio $160/1 million | **ALTERNATIVE** — cheapest for ID narration if ElevenLabs credits run out; the exact id-ID voice list is [needs-verification] on Google's voices page |
| Kokoro-82M | — (NO Indonesian; 8 languages: EN, JA, ZH, ES, FR, HI, IT, PT-BR) | Apache-2.0 (commercial OK) | Free (local, CPU, 82M params) | **DO NOT USE for ID**; allowed for English narration |
| Qwen3-TTS (0.6B/1.7B) | — (NO Indonesian; 10 languages: ZH, EN, JA, KO, DE, FR, RU, PT, ES, IT) | Apache-2.0 (commercial OK) | Free (local; cloning from a 3 sec clip; streaming) | **DO NOT USE for ID**; an EN voice-cloning candidate if needed |
| Coqui XTTS v2 | 17 languages (including ID) | **Coqui Public Model License — NON-COMMERCIAL ONLY** (model + output); the company shut down, no commercial licensing path | Free (non-commercial) | **DO NOT USE** |
| F5-TTS | Varies by checkpoint | Weights **CC-BY-NC-4.0 (non-commercial)** | Free (non-commercial) | **DO NOT USE** |

TTS sources: ElevenLabs — https://aivideotoolsguide.com/reviews/elevenlabs-review/ —
`last_verified: 2026-12-04`; https://aidealspro.com/elevenlabs-text-to-speech-indonesia/ —
`last_verified: 2026-12-04`; Google Cloud TTS — https://www.assemblyai.com/blog/tts-api-pricing —
`last_verified: 2026-12-04`; https://apis.io/plans/google-cloud-text-to-speech/google-cloud-text-to-speech-plans-pricing/ —
`last_verified: 2026-12-04`; Piper — https://loudness.ai/research/piper-tts-voices-ranked/ —
`last_verified: 2026-12-04`; https://freakyjolly.com/piper-tts-local/ —
`last_verified: 2026-12-04`; https://tts.ai/terms/ —
`last_verified: 2026-12-04`; Kokoro/Qwen3/XTTS/F5 —
https://www.assemblyai.com/blog/free-open-source-text-to-speech —
`last_verified: 2026-12-04`; https://www.cartesia.ai/learn/open-source-tts —
`last_verified: 2026-12-04`.
- **Key finding:** NO permissively licensed open-weight TTS model
  supports Indonesian (Kokoro & Qwen3-TTS do not cover
  ID). For commercial ID narration, the only options are paid services
  (ElevenLabs / Google Cloud TTS). This reinforces D4: no new TTS
  needs buying — ElevenLabs is already right.
- Note: an ElevenLabs review page says the old default voices
  expire 31 Dec 2026 — **[needs-verification]**; the Senandika voice
  (custom) is unaffected by that claim, but check before 2027.
- Piper VM test: `piper --model id.onnx` produced `speech.wav`
  3,13 sec from an Indonesian sentence — the engine works; only its voice
  license is the problem (above), not the tech.

### 5.2 SFX & music — license comparison

| Source | License | Commercial? | Attribution? | Notes |
|---|---|---|---|---|
| **YouTube Audio Library** (in YouTube Studio) | YouTube Audio Library / CC license (per track) | Yes, for YouTube videos (including YPP monetization) | CC tracks only (the Copy button writes the credit) | **Safest for YouTube** — pre-cleared against Content ID. Check the license before use outside YouTube |
| **Pixabay** (music + SFX, 120 thousand+ files) | Pixabay Content License | Yes (including ads & monetized videos) | No (appreciated) | Must not be resold as-is / used as a trademark. Keep the License Certificate if hit by a Content ID claim (some tracks are registered in Content ID) |
| **Mixkit** (curated SFX + music) | Mixkit Free License | Yes | No | No signup; WAV+MP3 |
| **Freesound** (700 thousand+ sounds) | **Per file: CC0 / CC BY / CC BY-NC / Sampling+** | Depends on the file — **CC BY-NC & Sampling+ PROHIBITED for commercial/ads** | CC BY: required (name + link + license); CC0: no | MUST check EVERY file's license; a free account is needed to download |
| **Free Music Archive** | CC per track (CC BY / CC BY-SA / CC0 safe; NC variants not) | Depends on the track | Mostly yes | Filter "commercial use" before downloading |
| **Epidemic Sound / Artlist / Musicbed** | Subscription (license per channel/use) | Yes, while the subscription is active | No | Only with an active subscription; productions finished while subscribed generally may stay published (check each one's terms) |

Sources: https://gyre.pro/blog/top--websites-with-free-sound-effects —
`last_verified: 2026-12-04`; https://skedcast.com/tools/sound-effects —
`last_verified: 2026-12-04`; https://seothemes.net/free-sound-effects-sites/ —
`last_verified: 2026-12-04`; https://polytested.com/blog/music-for-logos-intro-stingers —
`last_verified: 2026-12-04`.
- **Rule for Phase 2 (SFX kit, G6):** build the kit from Pixabay +
  Mixkit + Freesound-CC0 only (no attribution, no NC risk);
  record each file's `sumber + lisensi + URL` in the kit metadata; do NOT
  use Freesound CC BY-NC / Sampling+ for monetized content.
- **Remotion music bed:** YouTube Audio Library for YouTube videos;
  Pixabay Music for cross-posting (TikTok/Reels) — do NOT attach commercial
  songs from an external editor (see §1.6).

## 6. What stays [needs-verification] (AUDIT §11 — final Phase 1 status)

| # | Item | Status after Phase 1 |
|---|---|---|
| 1 | Zoompan `d=1` on real footage | **Still open** — only closed via a Phase 3 real-clip test. |
| 2 | libass ASS explicit PlayRes quirk | **CLOSED** (TESTING.md §3.1, tested 4 Dec 2026: FontSize=88 → cap 43 px; MarginV=672 → glyph bottom edge y1223 ≤1248). |
| 3 | ORGANIC safe zone per platform | **PARTIALLY CLOSED** (§1.7): organic Shorts has a Nov 2026 measurement; organic TikTok/Reels still open — needs own-phone screenshots. |
| 4 | Bitrate + file size limits (organic) | **PARTIALLY CLOSED** (§1.7): YouTube recommended bitrates + TikTok Studio web & YouTube file limits verified; organic TikTok/IG still open. |
| 5 | Mumford: deadline/budget/remaining live | **CLOSED** (live check 4 Dec 2026 00:10: ACTIVE, $9.649 remaining, 58 creators; "31 May 2026" CANNOT be used as the deadline — AUDIT §15). |
| 6 | Ella: deadline + creators live | **CLOSED** (live check 4 Dec: ACTIVE, $2.478 remaining, 30 creators; no deadline). |
| 7 | Slash: apply-only + 200rb+ views/month requirement | **PARTIALLY CLOSED** (live check 4 Dec: ACTIVE, $765 remaining, 5 creators; the 200rb+ requirement still cannot be verified from the public page — brief locked). |
| 8 | Latest reused/unoriginal monetization rules | **CLOSED** (§1.3 — official sources read directly). |
| 9 | TikTok Studio web 30 vs 60 min | **PARTIALLY CLOSED** (§1.7 — conflict verified still present; practical rule ≤30 min/<10 GB). |
| 10 | −14 LUFS as an OFFICIAL TikTok/IG target | **PARTIALLY CLOSED** (§1.7 — YouTube −14 LUFS verified as the preferred level; TikTok/IG stays common practice). |
| 11 | Montserrat "61% / 34,8%" | **CLOSED** (§3.4 — both figures sourced from Submagic). |
| 12 | Latest tool versions at refactor time | **PARTIALLY CLOSED** — verified in §4: opencv 5.1.0, pytest 9.2.0, scenedetect 0.7.3, mediapipe 1.2.3, whisperx 3.8.6, faster-whisper 1.2.1, piper-tts 1.8.0. **Still open:** Remotion, Node, yt-dlp (not rechecked in this research — check in Phase 2). |
| 13 | Effective Shorts minimum duration (<15 sec?) | **PARTIALLY CLOSED** — YouTube sets NO official minimum (no minimum figure on the Help page). "Effective for distribution" stays a data question → test via the performance loop, not a rule. |
| 14 | "24–48 hour review" + "views counted after approval" (Whop) | **Still open** — needs the next campaign brief. |
| 15 | `fadewhite`/`fadeblack` xfade | **Still open** — needs a Phase 2/3 ffmpeg test. |

Summary: **fully closed 6** (#2, #5, #6, #8, #11, + #13-partial
counted separately), **partially closed 6** (#3, #4, #7, #9, #10, #12),
**still open 3** (#1, #14, #15). The rest close only via Phase 3 real-clip
tests / the next brief — not via web research.

## 7. Phase 2 implications (per skill — changes from UPGRADE-PLAN.md)

- **clip-production (G1, G5):** align the `make_ass.py` ↔ `qa_check.py`
  caption preset defaults (UPGRADE-PLAN §1.1 finding) + auto-select
  by target platform (D6 — two presets stay). Export target:
  H.264 High Profile, 1080p SDR 8 Mbps @30fps / 12 Mbps @60fps, AAC-LC
  48 kHz 384 kbps, MP4 faststart (§1.7 #4). Loudnorm stays −14 LUFS /
  TP ≤ −1 dBTP as a **working target** (not "official"). Write the
  new pitfalls: faster-whisper numpy path (§4.1); YuNet confidence
  last index (§4.4).
- **editing-advanced (G6):** SFX kit built from Pixabay + Mixkit +
  Freesound-CC0, each file with license metadata (§5.2). Caption style:
  Montserrat ExtraBold stays (data §3.4); per-niche variants + keyword
  emphasis stay; text-size benchmark 7–9% of frame height (§3.2).
- **youtube-clipping (G7):** multi-signal `find_moments.py` +
  scenedetect as the scene-change signal (§4.3). Moment rubric ADDS an
  originality dimension: clips without creative edits = FYF-ineligible
  / YPP-reused risk (§1.3) — not merely a low score.
- **fyp-strategy (G8):** ID hook library ≥30 patterns + 4 niches (reviewer:
  the owner, D12). Official ranking signals enter as FACT (§2.1–§2.2);
  REMOVE/prohibit universal percentage thresholds (no official figures, §2.4).
  The series playbook enters this skill (§3.3: 30–45 sec episodes, 2–3 sec recap,
  specific cliffhanger, Ep1→2 conversion as vital sign). The 07:00+19:00 schedule
  stays an experiment (D7). Loop-ending expands from 1 line
  into a tested pattern.
- **clip-qa-gate (G9):** mock-UI overlay using Fernya's organic figures
  (Shorts, Nov 2026) + a strict ad-template mode (§1.2). Add a
  "reused" WARN check: others' watermarks / no creative edit detected.
  Pixel-measured caption checks stay the priority (G9).
- **clip-performance-loop (G10):** import starts from manual CSV (D5). Comparison
  target: your own channel's median; Buffer/FeedHive/Socialinsider data
  (§2.3) is external context only, not a target. Retention curve →
  per-second edit suggestions; "winners" → `winners.md` + rubric-weight
  proposals (procedure only, NO invented weights — R8).
- **remotion-shorts (G11):** ID TTS — ElevenLabs stays main; **Piper
  `news_tts` PROHIBITED for monetized content** (non-commercial, §5.1) —
  commercial Fakta narration moves to ElevenLabs (or Google Cloud TTS
  as a cheap backup). Test `sync_words.py` with the `small` model on real TTS
  audio (Phase 3). New Quote/Ranking/Story/Reaction compositions stay.
- **whop-clip-ship (G12):** preflight ADDS others'-watermark checks +
  AI labels (if realistic-AI content, §1.5). Fix the Ella watermark bug
  (UPGRADE-PLAN §1.1: Ella may use `clip-ship`) + a regression test. The 4 Dec
  campaign baseline data (Mumford $9.649 / Ella $2.478 / Slash $765)
  MUST be refreshed before Phase 2 ends (R7). ROI = payout ÷ hours +
  pessimistic/realistic/optimistic ranges.
- **Repo-level (G13):** tests/ pytest + CI first (D9, R1).
  New environment pitfalls enter prerequisites: user-site PYTHONPATH;
  user-site matplotlib 3.11.2; MediaPipe needs apt libegl1+libgles2
  (not persistent on a new VM); pip `TMPDIR` must be on the home disk for
  large wheels (the 888 MB torch wheel failed install via /tmp tmpfs —
  §4.6). Phase 3 validation: 3 clips uploaded PRIVATE to YouTube (D10
  revision, 4 Dec 2026) so the owner can watch them.
- **references/platform-specs.md + policies.md:** update from §1 of this
  document (durations, Nov 2026 organic safe zone, YouTube recommended
  bitrates, 2025–2026 inauthentic/reused policy, May 2026 AI labels,
  YPP 2027, TikTok Studio 30-vs-60, −14 LUFS as practice).
  New `last_verified`: 2026-12-04; next `expires`: 2027-03-04.

## 8. Honesty limits & sources

- **What could not be verified in this research:** the TikTok Studio upload
  screen contents on your own account (the 30 vs 60 min conflict can only be
  settled from that screen); organic TikTok/Reels safe zones (need
  phone screenshots); your own Whop account's join/submission status + the Slash
  application form (needs login — not part of this research); Google Cloud TTS's
  exact id-ID voice list; the ElevenLabs default-voices 31 Dec 2026 expiry
  claim; the "80% watch muted" figure (no primary source found).
- **What was not done:** no purchases/subscriptions; no
  credentials/tokens used (pyannote/WhisperX diarization untested because it
  needs an HF token); no uploads/publications; no other repo
  files changed.
- **Main source list (all `last_verified: 2026-12-04`):**
  YouTube Help — channel monetization policies
  (https://support.google.com/youtubecreatorstudio/answer/1311392?hl=en);
  YouTube Help — three-minute Shorts
  (https://support.google.com/youtube/answer/15424877?hl=en); YouTube
  Help — recommended upload encoding settings
  (https://support.google.com/youtube/answer/1722171?hl=en); Google Blog
  — Improving AI labels (https://blog.google/intl/en-in/products/platforms/improving-ai-labels-for-viewers-and-creators/);
  TikTok unoriginal content (https://contentiq.media/rules/tiktok,
  https://www.clyper.io/guides/tiktok-unoriginal-content); TikTok
  Creator Rewards (https://fyproof.com/guides/tiktok-creator-rewards-eligible-videos);
  TikTok lengths (https://dev.to/deepege/how-long-can-tiktok-videos-be-in-2026-limits-for-the-app-web-schedulers-and-ads-4jpp);
  Instagram originality (https://fastclips.app/learn/instagram-reels-for-clippers,
  https://www.tryclipup.com/instagram-unoriginal-content-policy,
  https://stramedia.ch/thinking/instagram-original-content-rule/);
  Instagram Reels length (https://buffer.com/resources/instagram-reels-length/,
  https://www.feedhive.com/blog/instagram-reels-length); YouTube Shorts
  algorithm (https://superdirector.app/how-to/youtube-shorts-algorithm-explained,
  https://www.clyper.io/guides/youtube-shorts-algorithm,
  https://creativital.space/blog/youtube-shorts-algorithm); TikTok
  algorithm (https://blog.hootsuite.com/tiktok-algorithm/,
  https://onlysocial.io/tiktok-algorithm/); YPP 2027
  (https://vidiq.com/youtube-monetization-checker/,
  https://air.io/en/monetization/youtube-partner-program-requirements-2026-the-complete-guide);
  AI labels cross-platform (https://bigpipe.agency/ai-disclosure-requirements,
  https://www.oposto.app/en/blog/ai-generated-content-label-tiktok-instagram-youtube,
  https://whatblag.com/guides/youtube-ai-disclosure/); music
  (https://tallyterms.com/blog/music-in-sponsored-and-business-posts,
  https://www.shortclips.jp/en/guides/short-video-bgm-copyright,
  https://www.clyper.io/guides/how-to-add-music-to-a-video); safe zone
  (https://www.revid.ai/youtube-shorts-safe-zone,
  https://fernya.netlify.app/guides/youtube-shorts-safe-zone/,
  https://www.markstudios.com/tools/safe-zone-checker); editing
  (https://www.writepanda.ai/blog/how-to-create-youtube-shorts-viral/,
  https://www.revid.ai/blog/how-to-make-cool-edits,
  https://www.terramarketgroup.com/blog/short-form-video-retention-hooks-2026-25-openers-and-testable-formulas,
  https://rendercut.io/best-fonts-for-video-captions-on-mobile); series
  (https://videoideas.org/blogs/youtube-shorts-series-retention-playbook,
  https://www.influencers-time.com/cliffhanger-series-the-retention-loop-that-beats-one-off-pos/,
  https://www.nurdd.club/blogs/episodic-content-strategy-social-media-india-2026);
  fonts (https://www.submagic.co/blog/best-font-for-subtitle,
  https://monty.fast/blog/best-font-for-subtitles/); loudness
  (https://en.wikipedia.org/wiki/Loudness_normalization); tooling
  (https://whipscribe.com/tools/faster-whisper,
  https://pypi.org/project/scenedetect/0.7.2/,
  https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/whisperx-diarization-word-level-timestamps,
  https://acta.ai/blogs/whisperx-vs-pyannote-local-speaker-diarization,
  https://www.ssdnodes.com/learn/speaker-diarization-on-a-vps,
  https://www.aiterra.co.il/models/LICENSES.txt); TTS
  (https://aivideotoolsguide.com/reviews/elevenlabs-review/,
  https://aidealspro.com/elevenlabs-text-to-speech-indonesia/,
  https://www.assemblyai.com/blog/tts-api-pricing,
  https://apis.io/plans/google-cloud-text-to-speech/google-cloud-text-to-speech-plans-pricing/,
  https://loudness.ai/research/piper-tts-voices-ranked/,
  https://freakyjolly.com/piper-tts-local/, https://tts.ai/terms/,
  https://www.assemblyai.com/blog/free-open-source-text-to-speech,
  https://www.cartesia.ai/learn/open-source-tts); SFX
  (https://gyre.pro/blog/top--websites-with-free-sound-effects,
  https://skedcast.com/tools/sound-effects,
  https://seothemes.net/free-sound-effects-sites/,
  https://polytested.com/blog/music-for-logos-intro-stingers).
