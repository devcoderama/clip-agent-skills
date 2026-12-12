# Research — Why Shorts Get Stuck at Low Views & How to Make Them Explode (11 Dec 2026)

> **Source:** deep web research 11 Dec 2026 (`research_notes/shorts-views-explode-research-20261211-1317/report.md`
> — read that file for full quotes + source list). This document is its
> operational summary for this repo; **do not duplicate its contents into
> other skills — link here.**
>
> **Field context (Dec 2026):** 10 small clipping channels (0–30 subscribers),
> 20–35 second vertical clips from creator material (podcasts, MVs, campaigns),
> karaoke captions + narration, loudnorm −14 LUFS. Typical result: **4–27
> public views after 8+ hours**, barely moving after that. One channel
> (30 subs) is consistently best.
>
> **Labels used in this document:**
> - `OFFICIAL FACT` = stated by YouTube (Help, blog, Creator Insider) + source URL.
> - `VENDOR DATA` = named dataset, **correlational** (not cause-effect), source +
>   sample size stated; not yet tested on our own channels.
> - `FOLKLORE` = widely repeated by creators, **no YouTube source and no dataset**
>   — not a rule, do not use as a rule.
> - Vendor threshold numbers (e.g. "viewed ≥75%") are **not rules** — see §2.
>
> **Do not duplicate §1.3:** the *monetization* policy side (YouTube "inauthentic
> content" 15 Jul 2025, TikTok CG 24 Sep 2026, IG 30 Apr 2026) is already
> complete in [`RESEARCH-2026-12.md`](RESEARCH-2026-12.md) §1.3. This document
> covers the 1 Oct 2026 *distribution/recommendation* change + Shorts tactics —
> a different mechanism.

## 1. Verdict — 3 causes of stuck clips (most structural first)

### 1.1 Originality rule 1 Oct 2026 — `OFFICIAL FACT`, biggest cause

- 1 Oct 2026 TeamYouTube: the recommendation system was changed to **"further prioritize
  original content and reduce the reach of content re-uploaded from other
  creators without adding anything of your own."** Channels "identified as
  primarily aggregating or re-uploading other creators' videos without
  significant changes will likely see less distribution within the Shorts feed."
  Source: https://pacinghouse.com/guides/youtube-shorts-original-content/
  (read directly, verified 11 Dec 2026);
  https://outlierkit.com/resources/youtube-shorts-original-content-update/
  (index).
- **What does NOT count** as added value (Rene Ritchie, Creator Liaison,
  Creator Insider 1 Oct 2026, via Pacing House — verified): voice-over that
  **only describes what is on screen**; flips, crops, speed changes, filters,
  borders, and mass template changes. "Minor technical edits or template-based
  changes" do not count (TeamYouTube).
- **Direct impact on this operation:** karaoke captions + descriptive narration +
  loudness normalization are exactly the technical/template edits YouTube says
  do not count. If narration only explains the on-screen action, the channel
  falls in the category whose reach is reduced.
- **What DOES count** (Pacing House, verified): original commentary, educational
  value, unique editing; own voice, storytelling, distinctive point of view;
  clips for critical review; reaction WITH commentary; edited footage +
  storyline and commentary. Pacing House test: *"if the borrowed clip were
  removed, would anything of yours be left? If not, it's a re-upload with
  extras."*
- **Judged per CHANNEL ("primarily"), not per video.** Reach is re-evaluated if
  a channel shifts to original content — **with no schedule published** by
  YouTube. Original-creator permission is a separate matter and does not
  replace added value.
- This change **does not delete videos and does not ban clipping** — it reduces
  reach. Clipping channels adding real commentary/story can still work;
  channels that are mostly raw re-uploads cannot expect old reach to return.

### 1.2 20–35 second duration stuck in the 31–90 second dead zone — `VENDOR DATA`

- Returbe (48.804 Shorts, channels 1k–200k subs): median views 21–30 s
  **25,0k** vs 31–45 s **10,4k** vs 46–60 s **6,1k**; "31 to 90
  seconds is the dead zone" — https://returbe.com/blog/how-long-should-a-youtube-short-be/
  (index, correlational).
- TrendReport (3,47M videos): <15 s **+13%**, 15–30 s **+8%**, 30–60 s
  **−1%** vs own-channel median —
  https://trendreport.com/intelligence/how-long-should-a-youtube-short-be/
  (index, correlational).
- Virlo: channels <1k subs, <15 s **1,04×**; channels 1–10k subs, <15 s
  **1,66×** — https://virlo.ai/data/how-long-should-a-youtube-short-be/
  (index, correlational).
- **Working target: 11–25 seconds + seamless loop** (end connects to start).
  The opposite claim ("30–45 s sweet spot") circulates in vendor guides
  **with no dataset** behind it — do not use.
- Note: **campaign/brief duration rules always win** — this 11–25 s target is
  ONLY used when the campaign states NO duration rule (Whop min 8 s still
  obeyed; Nada Doaku 30–60 s still obeyed). Cut as short as possible without
  breaking the story arc.

### 1.3 Judging at 8 hours uses the wrong metric — `OFFICIAL FACT` + `VENDOR DATA`

- Since **31 Mar 2025** a view counts as soon as a Short starts playing or is
  replayed, **with no minimum watch time**; the old strict metric survives as
  "engaged views" (viewer stays past the opening seconds, loops not counted)
  and that is what counts for earnings/Partner Program
  — https://outlierkit.com/resources/youtube-shorts-algorithm/ and
  https://superdirector.app/how-to/youtube-shorts-algorithm-explained
  (both read directly, verified 11 Dec 2026). **Judging a Short from headline
  views alone = misreading; use engaged views + APV + "chose to view".**
- Public view counts **lag** — YouTube itself says counts can take time and
  are verified, sometimes several days. Flat after 8 hours ≠ dead.
- Distribution tests run in **24–72 hour waves**; late spikes are normal
  (see §3). **Judge at 48 hours**, not 8 hours.

## 2. Shorts algorithm signals — what is rewarded, what is not

### 2.1 Mechanism — `OFFICIAL FACT`

- Every Short is shown to a small **seed audience** (people who might like
  it); reach expands or shrinks depending on their response. Todd Sherman
  (Shorts product lead), Creator Insider Q&A 23 Aug 2023:
  *"Find a set of people that may enjoy your video and depending on how
  that goes, it may get a lot more traffic or it may kind of taper off"*;
  *"The audience is the algorithm."* —
  https://outlierkit.com/resources/youtube-shorts-algorithm/ (verified).
  The same page confirms: **"YouTube has not published the signals
  or any weights for Shorts."**
- Three official signal groups (YouTube Help, via Superdirector — verified):
  **appeal** (viewer chooses to watch, ignores, or taps "Not interested" —
  visible in Studio as `Shown in feed` and `How many chose to view`);
  **engagement** (staying to watch: % who chose to view, average view
  duration, average percentage viewed); **satisfaction** (liked or not: likes
  + post-watch survey results).
- Personalization uses watch history, search history, likes/dislikes,
  "Not interested", and satisfaction surveys (YouTube Help, "How YouTube
  recommendations work"). Shorts and long-form have separate watch histories.
  A **clear topic** (title, spoken words, captions, on-screen text) finds the
  right seed audience — not channel subscriber count.

### 2.2 NO official thresholds — all % numbers online are vendor hypotheses

- YouTube **does not publish** good/bad values for viewed-vs-swiped-away, APV,
  or seed audience size. The correct comparison: each Short vs the **own
  channel's Shorts median**.
- Circulating numbers (mutually contradictory, no YouTube source):
  Autora (Nov 2026): viewed ≥75% + APV ≥90% to expand; <65% viewed /
  <75% APV = plateau; viral tier 76–85%+ viewed, 98–125%+ APV —
  https://www.autora.live/blog/youtube-shorts-explore-exploit-algorithm-retention-cohort-hack-2026
  (index). Socialync (2026): gate ≈65% retention for Shorts <30 s, 50% for
  30–60 s; seed 50–500 viewers, ~70% non-subscribers —
  https://www.socialync.io/blog/youtube-shorts-algorithm-2026 (index; the page
  itself admits its thresholds are "general guidance… not platform confirmed
  absolutes"). ContentMatch (Nov 2026): 70%+ viewed needed, 80%+ viral, APV
  >100% via loops; <70% stops being shown —
  https://contentmatch.io/youtube-shorts-algorithm-viewed-vs-swiped-ratio-2026/
  (index). Vendor seed batch sizes: 50–500, 500–1.500, or 500–2.000 — all guesses.
- **Loops/replays are a strong positive signal** (vendor): a Short watched
  1,5× is worth more than one watched 0,9×; APV can exceed 100% because
  Shorts auto-repeat.
- **Likes** = "one of hundreds of signals" (`OFFICIAL FACT`). The hierarchy
  shares > comments > remixes > likes is **vendor consensus, not official
  fact** — https://blitzcutai.com/blog/youtube-shorts-algorithm-2026,
  https://ytshark.com/youtube-shorts-algorithm/,
  https://audience.my/youtube/youtube-shorts-algorithm/ (all index).
- **"First-hour velocity" = `FOLKLORE`.** No official support; YouTube instead
  explains distribution expanding in waves as each new audience responds well,
  and Shorts can rise on day 2–3 or weeks later.

## 3. Diagnosing stuck Shorts — use Studio, not public numbers

- **"View jail" / "shadowban" = creator terms, not YouTube features**
  (`OFFICIAL FACT` in the negative): "Shorts view jail is creators' name for
  Shorts that stay stuck at 0, or close to it… You will not find the phrase
  in YouTube's help pages, and there is no switch or penalty by that name."
  — https://hookcompass.com/blog/youtube-shorts-0-views/ (verified).
  A Short at 0 after a day = barely shown to anyone.
- **Two different stalls — diagnose first, then fix**
  (https://www.ryxa.io/blog/why-are-my-youtube-shorts-not-getting-views —
  verified):
  - `Shown in feed` **low** = YouTube barely tested it. Causes:
    topic/competition/season, restrictions (copyright claim, age limit, Made
    for Kids), reused-content demotion, or the test queue has not reached it.
    Check the **Restrictions** column on the Content page.
  - `Shown in feed` OK but **few chose to view** = people saw it then swiped.
    The problem is the **opening** (§4).
- **48-hour rule:** "Give a new Short a day before you judge it" (HookCompass,
  verified); Trendo (12.076 Shorts): "At 24 hours, note views vs channel
  median and APV. At 48 hours, check again." —
  https://www.trendo.studio/blog/why-your-shorts-stopped-getting-views/
  (index).
- **Late spikes are normal (aggregate data)** — Socialinsider, 3M Shorts from
  56k accounts Jan–Dec 2025: average views days 1–5 **833**; days 5–10
  **1.786**; days 10–15 **150**; days 15–20 **555**; days 20–25 **500**;
  **days 25–30 3.310** — the biggest spike often comes almost a month after
  publishing — https://www.socialinsider.io/blog/how-long-does-it-take-for-yt-shorts-to-get-views/
  (verified). **Caveat:** sample is brands with 1k+ followers, not 0–30-sub
  channels — do not assume a 4-view Short will explode to 3.000. What it
  proves: "flat after 8 hours" ≠ dead.
- **Small 0-view recovery study** — AdaptiveMarketers (5 Dec 2026), 2.224
  Shorts from 316 channels, Oct 2026, median 27,1 hours between checks: of 22
  Shorts first seen at 0 views, 20 had views at the next check, 14 reached
  100+, 6 reached 1.000+; of 232 under 100 views, 155 reached 100+, 48
  reached 1.000+ —
  https://blog.adaptivemarketers.com/youtube-shorts-stuck-at-0-views.html
  (index; the zero group is small and non-random — "20 of 22 is not the chance
  that your Short recovers").
- **Subscriber count / channel age is NOT the cause** (`OFFICIAL FACT`):
  YouTube public documentation does not mention channel age as a barrier;
  Sherman explains the system tries to match each upload with a seed audience,
  not hold videos back based on channel age (HookCompass, verified). Metricool
  data via Superdirector (verified): accounts under 2.000 subscribers average
  482→1.290 views per Short (+168% year over year) — "Small accounts can reach
  strangers because the feed ranks the Short, not the channel."
- **What gets a Short unstuck:** nothing "rescues" one Short after its seed
  test fails — Sherman: "If that didn't go how you wanted to go, learn from it
  and move forward and try again" (via OutlierKit, verified). Breakout happens
  on the **NEXT Short** if: the seed audience stays past the opening seconds
  (high chose-to-view), APV is high (ideally via loop), and the topic matches
  a real audience cluster — then distribution expands in waves to ever-larger
  audiences.

## 4. Hook + captions

### 4.1 Hook — swipe decision under 1 second — `VENDOR DATA` + `OFFICIAL FACT` mechanism

- Astryx, analysis of 800 Shorts passing 500k views: average swipe decision
  **0,8 seconds**; surviving hooks have three traits — face ≥60% of frame,
  declarative sentence **<8 words** (no opener, no greeting, no "hey guys"),
  and a **visual change** (cut, zoom, text pop, color shift) exactly at
  **0,8–1,2 s**; without that change, retention drops 41% by second 3.
  **Question hooks underperform** because they need processing before the
  stay/swipe decision — https://www.astryxlab.net/youtube-short-script-guide
  (index; live open failed 11 Dec 2026 — treat as index-only).
- TalvexAI: "you really only get 1.5 seconds of visual permission"; pattern
  interrupt 0,0–0,5 s → payoff promise 0,5–1,5 s (specific result) → direct
  proof from 1,5 s; do not open with a logo, slow fade, or static talking
  head —
  https://talvexai.com/blog/youtube-shorts-automation-how-to-fix-low-views-and-retention-with-ai-in-2026
  (index).
- Vidgly: the hook happens in frames 1–3; after frame 5, 40% of casual
  scrollers are already gone — https://www.vidgly.com/blog/how-to-write-a-hook-that-stops-scrolls-in-05-seconds
  (index).
- **Patterns that work for cut clips** (vendor consensus):
  (1) **payoff first** — show the result/number/before-after/most shocking
  sentence at the start, then explain context ("the hook must state the
  payoff, not describe the topic"); (2) **pattern interrupt** — contradiction
  ("[ekspektasi] tapi [kenyataan berlawanan]"), bold claim, or visual jolt;
  (3) **curiosity gap** — hint, withhold the info, reveal at 0:20–0:30
  (weaker than payoff-first for cold audiences); (4) **start mid-action/
  mid-sentence** — open from the moment's most interesting frame, not the
  source clip's chronological start; (5) **stakes** — concrete cost, not
  vague promises.
- **Moments must be self-contained.** Podcast/music/campaign clips cut from
  the middle "often depends on something viewers never saw. Each Short
  needs to make sense on its own, to someone who has never heard of you."
  — https://www.ryxa.io/blog/why-are-my-youtube-shorts-not-getting-views
  (verified). Add a **1-second framing sentence** (on-screen text + voice)
  giving the missing context BEFORE the clip runs, or pick a standalone
  moment.
- **Pacing after the hook:** visual change every 2–3 seconds (TalvexAI;
  Socialync: "If a viewer sees the same frame for more than 4 seconds,
  they swipe" — index). Recurring structure: Hook 0–2 s → Context 2–5 s →
  Escalation (each beat faster) → Punch/payoff → Loop close. **Cut the video
  EXACTLY at the payoff**, not after it.

### 4.2 Captions — format matters more than mere presence — `VENDOR DATA`

- **Word-by-word / karaoke hybrid is the best data-supported format.**
  KreateFlo A/B test of 40 Shorts: word-by-word animated captions raised
  average watch time **48% → 79%**, and first-3-seconds swipe-away
  **41% → 19%**; "hybrid sweet spot" = **2–4 words visible together with
  karaoke highlight** on the active word — beats isolated one-word flash —
  https://kreateflo.com/blog/when-to-use-one-word-captions-vs-multi-line-captions
  (index; small vendor sample — treat as direction, not law).
- **Chunking:** 1–3 words per cluster, active word in high-contrast color
  (yellow/green/cyan), inactive words white/gray; thick bold sans-serif
  (Montserrat Extra Bold, Roboto, Inter) with shadow/stroke —
  https://scribestamp.com/blog/how-to-create-word-by-word-animated-subtitles-tiktok-reels-shorts/
  (index). RenderCut: 3–5 word chunks, highlight one keyword per chunk;
  static full-sentence captions feel dated —
  https://rendercut.io/how-to-add-captions-to-youtube-shorts (index).
- **Position/size:** center or bottom-center, in the bottom-third "safe zone"
  so YouTube UI does not cover it; large bold text (44–56 px, weight
  700–900) — https://capsai.co/blog/how-to-add-subtitles-to-youtube-shorts
  (index). CapsAI's claim "captioned videos see 12–25% higher AVD" is
  unsourced — `FOLKLORE`.
- **First caption line = hook**, not a verbatim transcript of a rambling
  opening (RenderCut).
- **Static full-sentence captions hurt:** viewers read ahead within 1,5 s,
  guess the punchline, then swipe (ScribeStamp).
- **Why captions help beyond retention:** YouTube indexes caption text and
  uses it to match Shorts to search queries; most Shorts are watched muted
  (RenderCut, index). **Add an SRT subtitle track in Studio** too, so text
  stays indexed for search while burned-in captions handle styling.
- **Plain transcript captions do not count as originality** (Vyro — index):
  captions must add context/hook/point of view, not mere transcription.

## 5. Titles, descriptions, hashtags, Shorts SEO

- **Titles do NOT appear in the Shorts feed** (`OFFICIAL FACT` by mechanism):
  in the feed, video auto-plays; viewers do not choose by title/thumbnail.
  OutlierKit: "What the viewer sees first: Title and thumbnail [long-form] vs
  The first seconds of the video [Shorts]"; "Most thumbnails are never seen
  because people are in the feed" (Sherman) —
  https://outlierkit.com/resources/youtube-shorts-algorithm/ (verified).
  Captson: "For viewers scrolling the Shorts feed, the video's opening
  matters more [than the title]" — https://captson.com/guides/youtube-shorts-seo
  (verified). **The title's job is search** — not stopping the swipe.
- **Titles (for search)** — YouTube Search weighs relevance ("how well the
  title, tags, description and video content match your search query"),
  engagement (watch time for that query), and quality (via Captson, verified).
  YouTube's own rules: "Be accurate" (mismatched titles make viewers stop
  watching, "which can impact discoverability"), "Be succinct" (most important
  words first, branding last), limit ALL CAPS and emoji. Max 100 characters;
  use **searchable titles** (plain words people type: objects, places,
  problems) over clickbait; under ~60 characters so it is not cut off in the
  player (Revid, index).
- **Spoken words + on-screen text + captions are SEO** — "the words you say
  and display are part of your SEO" —
  https://domer.io/blog/youtube-shorts-seo-analytics-and-audience-growth
  (index). Say the title's key phrase in the first seconds and show it on screen.
- **Description (short, for search)** — `OFFICIAL FACT`: descriptions "tell
  the YouTube algorithm and your viewers what the video is about" and "search
  terms are matched with the video and the text in the description"; max
  5.000 characters (via Captson, verified). First line: describe the video,
  repeat 1–2 main words in title + description, unique per video. Then 3–5
  hashtags.
- **Hashtags = light signal, not a hack** (`OFFICIAL FACT` + `VENDOR DATA`):
  >60 hashtags = all ignored; do not add unrelated hashtags; "the more tags
  you add, the less relevant they become". Max 3 description hashtags YouTube
  deems most engaging appear near the title — **YouTube chooses, not the
  first three** (the widely repeated "first three" claim is wrong). **#Shorts
  is not needed** — Shorts are classified by shape/duration (via Captson,
  verified). Metricool sample: hashtags drive **<1% of views** (via
  Superdirector, verified). Use 2–3 (or 3–5) topic hashtags in the
  description; do not waste title characters on hashtags unless the hashtag
  is the topic.
- **Pinned comments:** URLs in Shorts comments and descriptions **are not
  clickable** (YouTube anti-spam rule) — a pinned comment with a link is only
  a pointer, not a link; the only clickable exit from a Short is the **Related
  Video** link under the channel handle —
  https://everpop.app/blog/how-to-send-shorts-viewers-to-your-long-video
  (index). Pinned comments **do not raise Shorts distribution** (no YouTube
  source says so); their value is directing the few interested viewers +
  sparking discussion. OutlierKit: a 100k-view Short usually sends only a few
  hundred people to the linked long video —
  https://outlierkit.com/resources/youtube-shorts-to-long-form/ (index). Pin a
  question to invite replies, not a bare link.
- **Video tags:** `OFFICIAL FACT` — "Tags can be useful if the content of your
  video is commonly misspelled. Otherwise, tags play a minimal role in your
  video's discovery." Title, thumbnail, and description matter more (via
  Captson, verified).
- **Wastes of time:** hashtag walls; keyword-stuffing descriptions (banned —
  "adding ordinary descriptive tags or repetitive sentences in the description
  is (still) prohibited", video "may be removed or penalised" — Captson,
  verified); stacking tags; A/B-testing Shorts titles (not possible — Revid,
  index); obsessing over titles for feed performance (the feed does not show
  them); links in descriptions (not clickable in Shorts — Revid).
- Since **Jan 2026 YouTube search has a Shorts filter** (Type menu) — a
  well-titled Short can keep collecting search traffic for months, unlike
  feed traffic — https://www.clyper.io/guides/youtube-shorts-seo (index).
  This is the main reason titles are worth 2 minutes per Short.

## 6. Posting — frequency, timing, delete+reupload, multi-channel

### 6.1 Frequency — `OFFICIAL FACT` + `VENDOR DATA`

- YouTube Help: "There is no minimum posting cadence required for your
  videos to perform well." Sherman (2023): "There is nothing in our systems
  that's like when you hit the five video or 10 Short threshold per day that
  you somehow unlock a secret" — via OutlierKit (verified) and Superdirector
  (index).
- Metricool YouTube Trends 2026 (799.718 videos, 71.177 accounts): **best
  per-Short results at 2–4 uploads/week** (5.872 views/Short at 2–4/week vs
  5.087 at 4–7/week vs 3.535 at ≤0,5/week; monthly totals still rise with
  volume) — via https://abondy.com/blog/how-often-to-post-youtube-shorts
  (index, correlational); corroborated by Superdirector's table.
- Practitioners agree **1/day as the new-channel default** (testing, 30 fast
  data points) and 1–2/day as ceiling; 3/day practical ceiling for teams —
  https://slushybros.com/how-often-should-you-post-youtube-shorts/ (index).
  **For this operation: 1/day/channel is already at the ceiling — the problem
  is not volume. Do not add volume; add per-Short quality. If per-Short
  quality cannot be maintained at 1/day, drop to 3–4/week on the best
  channels and spend the saved time on hooks/commentary.**
- **Spacing:** Shorts posted **within 6 hours of the previous one measure
  worse** — space ≥6 hours (Trendo, index). Operations posting 1/day/channel
  are already safe within a channel; the problem only appears if several
  channels post the same clip at the same hour (see §6.3).

### 6.2 Posting time for Indonesian audiences — `VENDOR DATA` vs `OFFICIAL FACT` "timing does not matter"

- TrendReport, updated 9 Dec 2026, 50.220 uploads by 162 channels, last 52
  weeks: **Shorts in Indonesia best 11:00–14:00 WIB (+6% vs average upload
  hour); best day Tuesday (+5%)**. Best single hours: Tue 00:00 +49% (only 20
  channels, 70 uploads — noisy), Fri 23:00 +30%, Tue 22:00 +30%. The page
  itself warns: "Less than most advice suggests. The best three hours beat an
  average upload time by 19% [long-form], while… the title, the thumbnail and
  the topic move views far more than the clock." —
  https://trendreport.com/channels/best-time-to-upload/in-indonesia/
  (verified).
- Generic guides (contradicting each other): SocialPilot Indonesia (WIB)
  09:00–10:00, 12:00–14:00, 19:00–21:00, best days Fri/Sat/Thu —
  https://www.socialpilot.co/insights/best-time-to-post-on-youtube (index);
  Flonnect: Indonesia 19:00–22:00 WIB, after-dinner window —
  https://flonnect.com/blog/best-time-to-upload-youtube-shorts/ (index);
  YouSEO: viewing peak 19:00–22:00 WIB weekdays, second peak Sunday midday;
  "the Best Time to Post tool reads your own channel's viewer activity… which
  beats any general rule once you have a few weeks of data" —
  https://youseo.app/youtube-monetization-indonesia (index).
- Sherman (`OFFICIAL FACT`): publish time is "not something that we think
  about optimizing for" (except news, where speed matters) — via OutlierKit
  (verified). Superdirector: "Publish time is not known to affect long-term
  performance. Posting when your audience is active can help early viewership."
- **Verdict for this operation:** the current 18:00–20:00 WIB slot **is
  defensible** (inside the 19:00–22:00 evening peak per generic guides) and is
  **not** the cause of 4–27 views. The only cheap test worth running: move
  **one** channel to 11:00–14:00 WIB for 2 weeks and compare "chose to view" +
  48-hour views with evening channels. Do not move 10 channels at once — the
  comparison disappears. Once channels have a few weeks of data, use Studio's
  "When your viewers are on YouTube" report, not any generic table. Expected
  effect is small (±6%) — do not expect this to fix 4–27 views.

### 6.3 Delete + reupload: DO NOT — `OFFICIAL FACT` + practitioners

- Sherman: "There is a risk there that that gets seen as spam in our systems"
  — via OutlierKit (verified); HookCompass: "Sherman advised against it in the
  same Q&A, because it can be seen as spam. Make a new Short with a new
  opening instead" (verified).
- Kestroll (practitioner): the same file performs about the same the second
  time because nothing changed viewer-side; deleting throws away the retention
  data needed to learn; wait 24–48 hours; if shown but people swipe, re-cut
  the opening and post a genuinely new version; if barely shown, check
  topic/cover/caption and try a new version or hour; **only repost if
  something is broken** (wrong audio, bad export, captions off-screen, typo)
  — https://www.kestroll.com/blog/delete-and-repost-flopped-video (index).
- Trendo: "A deleted Short cannot pick up later" (late spikes, §3).
- Community-answer claims that fingerprinting limits several uploads after
  delete/reupload + "48-hour cooling-off" recipes are **community content, not
  YouTube** —
  https://support.google.com/youtube/thread/435016162/youtube-shorts-suddenly-not-getting-views?hl=en
  (index) — treat as `FOLKLORE`.

### 6.4 One clip, one channel — and consolidating 10 → 2–3 channels

- **Identical files on many channels hurt:** splits watch time/CTR/comments
  across many URLs instead of combining them on one URL, reused-content/spam
  flag risk via fingerprinting, and Copyright Match friction (first uploader
  establishes ownership) —
  https://medium.com/@md.abir1203/why-you-shouldnt-upload-the-same-video-twice-on-youtube-and-how-to-distribute-without-splitting-18693058c3a0
  (index, reasoned practitioner claim, not official). Combined with the
  channel-level "primarily aggregating" test (1 Oct 2026, §1.1), posting the
  same clip to 10 channels multiplies the reused-content footprint while
  dividing engagement signals. **Rule: 1 clip, 1 channel, 1 upload. If a
  moment deserves a second channel, re-edit it genuinely differently**
  (different hook, different commentary angle, different cut) — or do not post
  it there.
- **Many channels on one Google account are NOT in themselves punished:** one
  Google account can hold several YouTube channels via Brand Accounts;
  "YouTube does not penalize you for sharing a login across your own
  channels… Policy strikes land on the channel that broke the rule" —
  https://maqtai.com/blog/start-multiple-youtube-channels-one-email/ (index).
  **What hurts is the behavior that usually accompanies it:** "posting the
  same file everywhere, or starting more channels than you can feed" (same
  source); "uploading the same file to several channels, or posting
  near-identical videos over and over… reads as a spam pattern regardless of
  how it was made."
- Claims that YouTube applies Google-account-level penalties, or that separate
  devices/proxies are mandatory, come from large-scale operator marketing
  (e.g. https://www.conbersa.ai/learn/youtube-channel-creation-at-scale,
  index) **with no YouTube source** — `FOLKLORE`; the implied account-level
  collateral risk is **unconfirmed**.
- **Consolidation:** give each remaining channel **one distinct topic/creator
  vertical** so seed-audience matching is clean, with distinct branding and
  titles. Keep the 30-sub channel as lead (the only one with proven seed
  history); pause the weakest channels rather than feeding them identical
  clips.

## 7. Growth levers outside the video — all second-order

**Honest summary: none of the below has YouTube-documented power to raise
Shorts *distribution*. They help retention, conversion, and compounding —
real, but second-order compared to hook + originality + topic.**

- **Replying to comments.** No YouTube statement that reply speed raises
  Shorts ranking. What is documented: the YouTube Insider blog (7 Jul 2026)
  promotes **video replies** to comments (tap Reply → camera icon; the
  commenter gets a notification and the reply Short appears inside the
  comment feed) and Poll/Quiz/Q&A stickers as ways to "turn views into fans"
  — https://blog.youtube/creator-and-artist-stories/grow-youtube-channel-interactive-shorts/
  (index). Practitioner claims like "reply to every comment in the first hour
  — comment reply velocity is an engagement signal"
  (https://www.youtool.io/blog/youtube-growth-hacks, index) are `FOLKLORE`.
  Still reply — it builds returning viewers and gives topics for the next
  Short (reply-as-Short) — but do not expect it to rescue a Short's feed
  distribution.
- **Community posts.** Image posts can appear in the Shorts feed; posts appear
  in Home/Subscriptions and can tease launches (summary at
  https://agricidaniel.github.io/youtuber/concepts/Community-and-Engagement,
  index). At 0–30 subs, post audience is near zero, and some of these channels
  may not have unlocked the Community tab yet (needs 500 subs on most channels
  — **unverified** in this research; mark as an open question). **Low priority
  until channels have an audience.**
- **Companion long-form content.** `VENDOR DATA`: Metricool via Add Magazine —
  channels posting ~5 Shorts/month average ~46% higher long-form views per
  video than channels not posting Shorts —
  https://addmagazine.co.uk/youtube-views-how-to-grow-your-youtube-channel-fast-and-safely-in-2026/
  (index, correlational). OutlierKit: a 100k-view Short usually sends only a
  few hundred people to the linked long video —
  https://outlierkit.com/resources/youtube-shorts-to-long-form/ (index). Better
  Shorts use: **test topics, then make a long video about the winner**. For a
  clipping operation with no long-form library, the practical version:
  "long-form" is the creator's source content — link via Related Video only if
  it is the channel's own video; if not, use a pinned comment as a
  (non-clickable) pointer naming where the full moment is. Do not expect the
  funnel to fix feed distribution.
- **Playlists.** Grouping related Shorts into themed playlists helps
  bingeing/session time; keyword-cluster-titled playlists are an SEO asset for
  long-form (YouTool, index). **No evidence playlists raise a Short's feed
  distribution.** Cheap to do; do it for the best channel only.
- **Channel branding.** Consistent name, avatar, banner, About, and caption
  style help viewers landing on the channel subscribe — and distinct branding
  per channel helps avoid looking like a coordinated network
  (Maqtai/Conbersa, index). **No evidence branding changes feed ranking.**
  Worth doing once per channel; not a growth lever by itself.
- **Shorts Remix (others remix you; you remix others).** The Remix tool
  (Sound, Green Screen, Cut, Collab, plus AI "Reimagine" — 8 s Veo clip from
  one frame, released Mar 2026) lets you build a Short from parts of other
  videos; the original is credited and linked automatically. Trendo:
  "Remixes can help a channel grow, because they attach your Short to a
  topic people already watch. But each remix competes in the Shorts feed on
  its own merits" and only helps "when you add something real, such as
  an explanation, a correction or a reaction with substance" —
  https://www.trendo.studio/blog/youtube-shorts-remix-and-collab/ (index).
  For this operation, **remixing via YouTube's own Remix tool is a cleaner
  path than downloading and re-uploading** (automatic attribution, and the
  format forces your footage/commentary to be the bulk of the Short) — but
  only where the source video allows remix and the brief/permission allows it.
  YTShark calls remix a "major new 2026 signal" —
  https://ytshark.com/youtube-shorts-algorithm/ (index, vendor claim,
  unverified).
- **Shorts series.** Series (season/episode) released 23 Sep 2026 (OutlierKit
  changelog, verified page). **No performance data** on whether series raise
  distribution — treat as unproven; a series ("Part 1/2/3" from one story) is
  worth testing on the best channel because it gives a reason to return, not
  because YouTube is known to boost it.
- **What compounds:** topical consistency (one topic per channel gives
  seed-audience search a clear starting point — OutlierKit, verified),
  recognizable recurring formats, and learning from outliers (compare "chose
  to view" across the last 10 Shorts; repeat what the top 3 share — Ryxa,
  verified).

## 8. DO NOT list

- Do not delete + reupload the same file; do not post the same clip to many
  channels; do not add volume (2–3/day/channel) to compensate; do not buy
  views/engagement (not researched here, but incompatible with the
  seed-audience model); do not optimize hashtags/tags/timing before fixing
  the clip itself — per YouTube itself those are minor signals.
- Do not post descriptive narration + captions as the only "added value"
  (§1.1); do not use disguise edits (flip/crop/speed/filter/border) to hide
  re-uploads.
- Do not judge clips under 48 hours, from headline views, or from averages
  (use the own-channel median).
- Do not write FYP/viral guarantee claims anywhere — write "increase the
  odds" + how to measure it (repo rule).

## 9. Open questions (this research could not verify)

- **No official YouTube thresholds** for viewed-vs-swiped-away %, APV %, or
  seed audience size. Operations must set their own baselines (median "chose
  to view" from the last 10 Shorts per channel) instead of chasing published
  numbers.
- **How long post-1 Oct 2026 reach re-evaluation takes** after switching to
  original content — YouTube does not say; there is no notification/status
  screen telling a channel it is flagged "primarily aggregating".
- **What "primarily" means numerically** — no published number.
- **Account-level collateral risk** for multi-channel operations — claimed by
  scale-operator marketing, no YouTube source; the only confirmed statements:
  strikes land on the violating channel and sharing a login is not punished.
- **500-subscriber Community tab threshold** for these 0–30-sub channels is
  unverified; community posts are low priority at this size.
- **First-hour velocity** as a standalone signal — no official support; treat
  as `FOLKLORE`.
- **"Shorts older than ~30 days lose impressions"** — creator theory (Mario
  Joos, Dec 2025), explicitly "not a confirmed fact", YouTube has not
  confirmed.
- **The operation's own Studio data** (Shown in feed / chose-to-view /
  Restrictions / APV per Short) was unavailable for this research — the P0
  diagnosis in §3 cannot be completed without it, and that diagnosis decides
  whether the bottleneck is distribution (barely shown) or hook (shown but
  swiped).

## 10. Sources (read 11 Dec 2026)

Verified via browser_open: OutlierKit algorithm guide, Superdirector
algorithm guide, Pacing House original-content guide, HookCompass 0-views,
Ryxa 7 fixes, Captson SEO, Socialinsider timing, TrendReport Indonesia.
All other sources are index-only and labeled as such above.

- https://outlierkit.com/resources/youtube-shorts-algorithm/
- https://superdirector.app/how-to/youtube-shorts-algorithm-explained
- https://pacinghouse.com/guides/youtube-shorts-original-content/
- https://hookcompass.com/blog/youtube-shorts-0-views/
- https://www.ryxa.io/blog/why-are-my-youtube-shorts-not-getting-views
- https://captson.com/guides/youtube-shorts-seo
- https://www.socialinsider.io/blog/how-long-does-it-take-for-yt-shorts-to-get-views/
- https://trendreport.com/channels/best-time-to-upload/in-indonesia/
- https://outlierkit.com/resources/youtube-shorts-original-content-update/
- https://www.digitaltrends.com/phones/youtube-cracks-down-on-reposted-shorts-with-a-new-recommendation-update/
- https://www.dexerto.com/youtube/youtube-shorts-clipping-channels-in-shorts-update-prioritizing-original-content-3415700/
- https://vyro.com/blog/youtube-shorts-originality-update
- https://www.discords.ai/blog/how-youtube-clipping-works-2026
- https://autoclip.dev/blog/how-youtube-shorts-algorithm-treats-clipper-content
- https://blog.adaptivemarketers.com/youtube-shorts-stuck-at-0-views.html
- https://ismartanji.com/youtube-short-zero-views-fix/
- https://www.trendo.studio/blog/why-your-shorts-stopped-getting-views/
- https://support.google.com/youtube/thread/474919920/my-channel-was-consistently-getting-500-600-views-on-my-previous-videos-however-my-recent-video-is?hl=en
  (community answer, not official)
- https://support.google.com/youtube/thread/435016162/youtube-shorts-suddenly-not-getting-views?hl=en
  (community answer, not official)
- https://www.astryxlab.net/youtube-short-script-guide (index-only; live open failed)
- https://talvexai.com/blog/youtube-shorts-automation-how-to-fix-low-views-and-retention-with-ai-in-2026
- https://talvexai.com/blog/why-your-youtube-shorts-get-200-views-and-how-ai-automation-fixes-retention-in-30-days
- https://www.vidgly.com/blog/how-to-write-a-hook-that-stops-scrolls-in-05-seconds
- https://kreateflo.com/blog/when-to-use-one-word-captions-vs-multi-line-captions
- https://rendercut.io/how-to-add-captions-to-youtube-shorts
- https://scribestamp.com/blog/how-to-create-word-by-word-animated-subtitles-tiktok-reels-shorts/
- https://capsai.co/blog/how-to-add-subtitles-to-youtube-shorts
- https://returbe.com/blog/how-long-should-a-youtube-short-be
- https://virlo.ai/data/how-long-should-a-youtube-short-be/
- https://trendreport.com/intelligence/how-long-should-a-youtube-short-be/
- https://www.autora.live/blog/youtube-shorts-explore-exploit-algorithm-retention-cohort-hack-2026
- https://www.socialync.io/blog/youtube-shorts-algorithm-2026
- https://contentmatch.io/youtube-shorts-algorithm-viewed-vs-swiped-ratio-2026/
- https://blitzcutai.com/blog/youtube-shorts-algorithm-2026
- https://ytshark.com/youtube-shorts-algorithm/
- https://audience.my/youtube/youtube-shorts-algorithm/
- https://creativital.space/blog/youtube-shorts-algorithm
- https://www.clyper.io/guides/youtube-shorts-seo
- https://www.revid.ai/blog/youtube-shorts-seo
- https://domer.io/blog/youtube-shorts-seo-analytics-and-audience-growth
- https://creatortribune.com/youtube-shorts-views-stopped/
- https://www.kestroll.com/blog/delete-and-repost-flopped-video
- https://superdirector.app/how-to/how-often-to-post-youtube-shorts
- https://abondy.com/blog/how-often-to-post-youtube-shorts
- https://slushybros.com/how-often-should-you-post-youtube-shorts/
- https://www.socialpilot.co/insights/best-time-to-post-on-youtube
- https://flonnect.com/blog/best-time-to-upload-youtube-shorts/
- https://youseo.app/youtube-monetization-indonesia
- https://medium.com/@md.abir1203/why-you-shouldnt-upload-the-same-video-twice-on-youtube-and-how-to-distribute-without-splitting-18693058c3a0
- https://maqtai.com/blog/start-multiple-youtube-channels-one-email/
- https://www.conbersa.ai/learn/youtube-channel-creation-at-scale
  (scale-operator marketing — claims with no YouTube source)
- https://blog.youtube/creator-and-artist-stories/grow-youtube-channel-interactive-shorts/
- https://outlierkit.com/resources/youtube-shorts-to-long-form/
- https://everpop.app/blog/how-to-send-shorts-viewers-to-your-long-video
- https://www.trendo.studio/blog/youtube-shorts-remix-and-collab/
- https://addmagazine.co.uk/youtube-views-how-to-grow-your-youtube-channel-fast-and-safely-in-2026/
- https://www.youtool.io/blog/youtube-growth-hacks
- https://agricidaniel.github.io/youtuber/concepts/Community-and-Engagement
