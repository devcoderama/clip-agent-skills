---
name: fyp-strategy
description: "Honest, measurable short-form distribution strategy (TikTok FYP, Instagram Reels, YouTube Shorts): hook library, retention structure, per-platform title/caption/hashtag/cover, and posting experiment design. Use when planning a new clip, choosing a hook, writing metadata, or testing posting times."
version: 2.3.1
last_verified: 2026-12-12
---
> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

# FYP Strategy — Honest, Measurable Short-Form Distribution

> **Honesty first:** no technique guarantees FYP or viral. The algorithm isn't public. This skill maximizes measurable signals (1–3 second hook, retention, completion, rewatch/loop, shares, comments), keeps technical quality and compliance, then tests decisions with data — not guesses.
>
> **Fact labels:** `[tested]` = run/measured ourselves; `[from-repo]` = old repo claim, not re-tested; `[needs-verification]` = not yet confirmable, needs sources/further testing; `[hypothesis]` = a guess that must be tested, not a fact.
>
> **D12 status (repo owner decision, 4 Dec 2026):** the Indonesian hook library in this skill is `[awaiting-native-speaker-review]` — written naturally, BUT the "natural" claim must NOT be written as `[tested]` before native-speaker review (repo owner, review 5 Dec 2026).

## 1. Goal

- Turn one moment (from `youtube-clipping`) into a clip with the best possible distribution chance — **without** viral-guarantee claims.
- Give the agent: hook patterns, retention structure, per-platform metadata, and **experiment design** — all subject to campaign/platform policy.

## 2. When to use

- **Use:** before rendering a new clip (choose hook + structure), when writing title/caption/hashtag/cover, when planning a posting schedule, when old clip results are analyzed and a "try again / stop" decision is needed.
- **Don't use:** as a replacement for technical QA (see [`clip-qa-gate`](../clip-qa-gate/SKILL.md)) or metric recording (see [`clip-performance-loop`](../clip-performance-loop/SKILL.md)). This skill plans; those two check and measure the results.
- **End-to-end flow:** `youtube-clipping` (find moments) → this skill (hook + structure + metadata + experiment plan) → `clip-production` (render) → `clip-qa-gate` (pre-upload gate) → posting → `clip-performance-loop` (read results, decide next steps).

## 3. Required input

| Input | Notes |
|---|---|
| Moment + score | `moments.json` from `youtube-clipping` (start, end, alasan, suggested hook) |
| Content type | Viral streamer / challenge / Indonesian gaming / fact listicle / live music (see `references/hook-library.md`) |
| Target platforms | TikTok, Reels, Shorts — or all three (cross-post). Determines caption preset + metadata |
| Campaign rules | If a Whop campaign clip: read `campaign-rules.md` FIRST — minimum duration, live audio, mandatory text, mandatory hashtags, watermark ban. Campaign beats tactics in this skill |
| Old data (if any) | `clip-performance-loop` results: which hooks/times/durations are already tested on this channel |

## 4. Ethics & compliance prohibitions (summary — source of truth: `references/policies.md`)

Campaign and platform policy **always beat** growth tactics. On conflict, use policy, not tactics.

- **Prohibited:** fake engagement / fake views; misleading titles or covers (content doesn't match the promise); reposting others' videos without transformation; copyrighted music without permission; mass AI "slop" content (repetitive templates with no added value); false claims on campaign/registration forms; storing, guessing, or resending login codes/OTPs (login always by the account owner).
- **Copyright:** clips must be transformative (short excerpt + own edit + source attribution). No guarantee of passing Content ID — claims can appear any time; claim ≠ strike. Details: [`../../references/policies.md`](../../references/policies.md).
- **Don't write distribution/viral guarantee claims anywhere** — in skills, titles, captions, reports. Write "increases the chance" + how to measure it (§7).

## 5. Steps

### 5.1 Choose the hook (seconds 0–3)

The hook is the first 1–3 seconds. **Payoff first:** frame 1 shows the most surprising result/number/sentence (large text + spoken), then a visual change (cut/zoom/text pop) at **~1 second** — without that change retention falls at second 3 `[needs-verification]` (vendor data: Astryx, 800 Shorts >500k views — average swipe decision 0,8 s). Start from the strongest moment (cold open), not an intro, not a logo, not "halo guys". Hook visuals and audio must make sense **without sound** — clear hook text inside the safe zone [`[from-repo]`; safe zone: `../../references/platform-specs.md` §2]. **Question hooks underperform** (need processing before the stay/swipe decision) `[needs-verification]` — use declarative sentences <8 words. The moment must be **self-contained**: a clip cut from the middle must make sense to someone who never saw the source, or add 1 second of framing (see `clip-production` §4 Step 2). Details + sources: `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §4.

- Pick 1 pattern from [`references/hook-library.md`](references/hook-library.md) matching the content type. Each pattern contains BEFORE/AFTER examples, why it works, when NOT to use it, and how to measure (3-second retention). Library v3: **34 patterns** (streamer 4, challenge 3, gaming 4, fact 3, music 3, podcast 4, education 4, review 4, motivation 3, storytelling 1, general 1) — status `[awaiting-native-speaker-review]` (see §1, D12).
- **Score hook text before rendering** with `scripts/score_hook.py --hook "..." --payoff` (measurable checklist: duration ≤3 s, trigger, readable without sound, word count ≤10, payoff in clip, specific; score 0–100 + 3 A/B variants). Score <60 = rewrite; the score judges TEXT, not a performance promise — what decides is 3-second retention from your own channel data.
- Make **3 hook text variants** per clip if asked (for A/B testing, §5.4). Variants change ONE thing only (opening word, or viewpoint, or visual order) — not three totally different clips.
- **Measure:** % of viewers surviving past second 3; record per clip in `clip-performance-loop` — don't judge from views. The per-channel "good" threshold isn't set from own data yet; set it after ≥10 recorded clips `[needs-verification]`.

### 5.2 Retention structure: hook → conflict → payoff → loop ending

| Part | Function | Rules |
|---|---|---|
| Hook (0–3 s) | Stop the scroll | Strongest moment + hook text; no intro |
| Conflict / curiosity (3 s – ¾ of clip) | Hold viewers | Open loop: question/stakes/problem whose answer is withheld; pattern interrupt every ±2–4 seconds (cut, zoom, text, B-roll) — **following content**, not effects for effects' sake `[from-repo]` |
| Payoff | Pay the hook's promise | Answer/climax/funny moment happens CLEARLY, not implied. If the payoff is weak, the moment is wrong — change the moment, don't add effects |
| Loop ending | Drive replay / rewatch | Ending connects to the start (same sentence/visual) or a fast punchline. Avoid long outros and generic closing sentences. Full technique + ideal duration per niche (as `[hypothesis]`, not fact): [`references/series-playbook.md`](references/series-playbook.md) §3 and §5 |

- **Remove dead air:** cut pauses and filler; keep deliberate dramatic pauses `[from-repo]`.
- **Shorts duration — campaign/brief rules always win; if the campaign does NOT state a duration rule, target 11–25 s + a smooth loop** `[needs-verification]` (correlational vendor data: Returbe 48.804 Shorts — median views 21–30 s 25,0k vs 31–45 s 10,4k; TrendReport 3,47M videos — <15 s +13%, 15–30 s +8%, 30–60 s −1% vs own channel median): **31–90 s is a dead zone**. End the clip so it connects to the start (loop). The old 40–47 s default `[from-repo]` for stream/challenge is NO LONGER used for Shorts — only if the brief/campaign demands a longer arc. Obey brief duration ranges if any (e.g. Nada Doaku 30–60 s; Whop min 8 s) and platform maximums (Shorts 3 min, TikTok 60 min, Reels 20 min, ≤3 min for non-followers) `[from-repo]`. Don't stretch for duration, don't cut the payoff for a short clip.

### 5.3 Title, caption, hashtag, cover, CTA

Per-platform details (hashtag count, placement, keywords, cover text) are in [`references/metadata-playbook.md`](references/metadata-playbook.md). Summary of rules applying to all platforms. Playbook v3 updated from official research (RESEARCH §1–§2): search keywords (TikTok/YouTube/IG SEO), descriptions, per-platform playlists/series, and the banned engagement-bait list (§6 of the playbook).

- **Title (Shorts: for SEARCH, not feed — titles don't show in the Shorts feed):** search phrase first (plain words people type + creator/topic name), <60 characters, accurate, branding last. 1 promise matching the clip content, not a bigger promise. Main keyword spoken in the first second + shown on screen (spoken words also count as SEO). Don't keyword-stuff.
- **Caption:** first sentence = written hook (many viewers read the caption before watching). Important info first; hashtags and links at the end.
- **Hashtags = light signal, not a hack:** 2–3 topic hashtags in the description (+ format/campaign hashtags if mandatory); >60 hashtags = all ignored; **#Shorts not needed**; Metricool sample: hashtags <1% of views. Don't use popular hashtags unrelated to the content for reach. Details + sources: `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §5.
- **Cover / thumbnail:** use the peak-moment frame (strongest expression/action), not the first frame if it's flat. Cover text ≤5 words, high contrast, inside the cross-post safe zone (x120–888, y288–1248 `[from-repo]`). Cover text must be true — not a promise absent from the video.
- **CTA (max 1, at the end, not in the hook):** allowed — open question ("menurutmu siapa yang menang?"), invitation to watch the follow-up clip, follow if there's a real reason. Prohibited (engagement bait, RESEARCH §1.3): "komen X", "like kalau kamu ...", "tag 3 teman", "komen biar FYP" — comments become same-word spam, not discussion.

### 5.4 Posting as an experiment (not a fixed schedule)

The **07:00 + 19:00 WIB, 2x/day per channel** schedule is the operational DEFAULT (repo owner decision D7, 4 Dec 2026 — see `config.example.yaml` `posting:`) `[from-repo]`. The default is NOT evidence those times are optimal — it's a starting point that **gets tested** as an experiment variable. Don't change times blindly, and don't keep times without data.

**Experiment design — single variable** (fill-in template + 4-week test calendar: [`references/experiment-playbook.md`](references/experiment-playbook.md)):

1. **Pick 1 variable** per experiment: hook, posting time, duration, cover, or title. Other variables kept the same (similar clips, same platform, same channel).
2. **Set 2 conditions** (A = default, B = new variant) and **alternate A/B/A/B** — not all A first then all B (daily/weekly trends confound results) `[needs-verification]`.
3. **Minimum sample ≥5 clips per condition** (≥10 better) `[needs-verification]` (practical number, not a formal statistical test).
4. **Decision metrics (order matters):** 3-second retention → completion % → avg watch time → shares/saves → meaningful comments → views (LAST — views are most affected by the distribution lottery).
5. **Decision rule:** adopt B only if **median** 3-second retention OR completion rises **≥5 percentage points** on the minimum sample, with no compliance violations. Difference <5 points / insufficient sample = **"not decidable yet — continue sampling"**.
6. **Record everything** in `clip-performance-loop` (date, time, variant, 24-hour / 48-hour / 7-day metrics). Without records, an experiment = a guess.

**MAY be tested:** hook, time, duration, cover, title. **MUST NOT be tested by breaking rules:** anything violating the campaign brief, platform policy, or §4 ethics prohibitions (e.g. testing a misleading title "for the data" stays prohibited).

**Shorts posting rules (Dec 2026 research — `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §6):** verdict at **48 hours** (not 8 hours — waved distribution tests 24–72 hours, late spikes days 5–10 / 25–30) vs **own channel median**; **don't delete + re-upload** the same file (spam risk — OFFICIAL FACT, Sherman; make a new version with a different opening); **1 clip = 1 channel** (identical files split signals + reused-content risk); 1/day/channel is already at the ceiling — if hook/comment quality can't be maintained, drop to 3–4/week on the best channel.

### 5.5 Series & repeating formats — without becoming "mass-produced"

Details: [`references/series-playbook.md`](references/series-playbook.md). One series = series name + hook pattern + visual template the SAME, each episode's content STANDS ALONE (payload finished in that episode; a specific cliffhanger answered in the next episode within the first 5 seconds). Episode template 30–45 s: recap hook 2–3 s → escalation 15–25 s → cliffhanger 3–5 s (RESEARCH §3.3). Series vital sign: Episode 1 → 2 conversion.

**Safe limits (OFFICIAL FACTS, RESEARCH §1.3):** YouTube "inauthentic content" (15 Jul 2025), TikTok CG (24 Sep 2026), IG (30 Apr 2026) — repetitive templates without substantive per-video variation = not monetizable / FYF-ineligible / not recommended. IG test: if your contribution is removed and the post stays practically the same, it needs more of you in it. Vary hook, pacing, and viewpoint each episode; each scene uses genuinely different images.

### 5.6 Measurable trend research

Details: [`references/trend-research.md`](references/trend-research.md). 6-step procedure (30 minutes/week): set the niche → check 3 official/public sources (TikTok Creative Center Indonesia filter, TikTok search autocomplete, Google Trends) → relevance filter (3× "yes") → **check audio copyright** (in-app / commercial library; DON'T paste commercial songs from an external editor; DON'T replace campaign live audio) → test 1 clip → decide from retention vs channel median. Trends outside the niche or without an audio license = REJECTED and the reason recorded.

## 6. Output & pass criteria

For each clip, this skill produces:

| Output | Pass criteria |
|---|---|
| Chosen hook + 3 text variants (if asked) | Variants from hook-library patterns; hook ≤3 seconds; readable without sound; not clickbait; `score_hook.py` score ≥60 (rewrite if <60) |
| Retention structure (beat sheet) | Hook → conflict/open loop → clear payoff → loop ending; each beat has a reason to stay |
| Series / repeating format (if any) | Series name + hook pattern + same visual template; each episode stands alone + specific cliffhanger; passes the series-playbook §4 safe-limits checklist |
| Trend research (if following a trend) | Topic/audio from §5.6 sources; niche relevance 3× "yes"; audio passes the copyright checklist |
| Per-platform metadata | Title + caption + hashtag + cover text per metadata-playbook; CTA ≤1 and not engagement bait; no viral-guarantee claims |
| Experiment plan | 1 variable, 2 conditions, minimum sample ≥5/condition, metrics + decision rule written before posting |
| Compliance | Passes campaign checks (if any) + `policies.md` policy; no §4 prohibition items |

**Overall pass:** all rows above met, and the clip forwarded to `clip-qa-gate` before upload. **Fail:** unmeasurable hook, metadata promising more than the content, or experiment without minimum sample — back to §5, don't upload yet.

## 7. Traps

| Trap | Why it's dangerous | Fix |
|---|---|---|
| Judging a hook from clip views | Views are affected by distribution, not just the hook | Judge from 3-second retention + completion |
| Judging a clip under 48 hours / from headline views | Waved distribution tests 24–72 hours; public numbers lag; headline views ≠ engaged views | Verdict at 48 hours vs own channel median (`clip-performance-loop` §4.1) |
| Delete + re-upload a quiet clip | Spam risk (Sherman); discards retention data; a deleted Short can't rise late | Make a new version with a different opening, not the same file |
| Posting the same clip to many channels | Splits engagement signals + reused-content risk | 1 clip = 1 channel; a moment fit for another channel is re-edited genuinely differently |
| Changing posting time after 1 quiet clip | 1 clip = noise, not signal | Wait for the minimum sample (§5.4); alternate A/B |
| Changing 2 things at once (hook + time) then claiming "the new time is better" | Cause of the change unknown | Single variable; keep the rest the same |
| Hook promising what's not in the clip | Clickbait → viewers leave fast, retention falls, and violates §4 | Hook = the strongest moment ACTUALLY in the clip |
| Pattern interrupt every second | Effects for effects' sake exhaust; viewers leave | Interrupts follow content, max ~1 style transition per ±5 seconds `[from-repo]` |
| "komen X" CTA on every clip | Comments become same-word spam; engagement-bait risk | 1 content-relevant CTA, at the end; open question |
| Unrelated popular hashtags | Attracts the wrong viewers → retention falls | Topic + campaign hashtags only |
| Assuming the 07:00/19:00 default is already optimal | Default = operational decision, not a test result | Test other times with a minimum sample |
| Reading mean views, not median | 1 viral clip masks 9 quiet clips | Use median for adoption decisions |

## 8. References

- [`references/hook-library.md`](references/hook-library.md) — 34 hook patterns per content type (index; content split into hook-library-streamer-gaming/fakta-musik-podcast/edukasi-review). Status `[awaiting-native-speaker-review]` (D12).
- [`references/hook-campaign.md`](references/hook-campaign.md) — hook examples per campaign category (viral selling, music, events, beauty, prize) + reorder rules without clickbait.
- [`references/youtube-algorithm.md`](references/youtube-algorithm.md) — Shorts signals, stuck-clip diagnosis via Studio, engagement (unpinned comments, replying to comments), campaign channel strategy, cheap experiments.
- [`references/metadata-playbook.md`](references/metadata-playbook.md) — per-platform title/caption/hashtag/cover + search keywords, descriptions, playlists/series, engagement-bait list.
- [`references/series-playbook.md`](references/series-playbook.md) — series formats + loop endings + ideal duration per niche (`[hypothesis]`) + "inauthentic/unoriginal" safe limits (YouTube 15 Jul 2025, TikTok 24 Sep 2026, IG 30 Apr 2026).
- [`references/trend-research.md`](references/trend-research.md) — 6-step trend research procedure + audio copyright checks + relevance test.
- [`references/experiment-playbook.md`](references/experiment-playbook.md) — fill-in experiment template + 4-week test calendar.
- [`scripts/score_hook.py`](scripts/score_hook.py) — measurable-checklist hook scorer (score 0–100 + suggestions + 3 A/B variants).
- [`../../references/platform-specs.md`](../../references/platform-specs.md) — max durations, safe zones, loudness (verified 3 Dec 2026).
- [`../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md`](../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md) — Dec 2026 research: why Shorts get stuck (originality rules 1 Oct 2026, duration dead zone 31–90 s, 48-hour verdict) + hooks, captions, SEO, posting.
- [`../../references/policies.md`](../../references/policies.md) — copyright, originality, ethics prohibitions, growth honesty.
- [`../whop-clip-ship/campaign-rules.md`](../whop-clip-ship/campaign-rules.md) — campaign rules (beat tactics in this skill).
- [`../clip-qa-gate/SKILL.md`](../clip-qa-gate/SKILL.md) — pre-upload QA gate.
- [`../clip-performance-loop/SKILL.md`](../clip-performance-loop/SKILL.md) — metric recording + weekly analysis.
- `config.example.yaml` (`posting:`) — default schedule 07:00 + 19:00 WIB.
