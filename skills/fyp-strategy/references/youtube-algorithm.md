# YouTube Shorts Algorithm — Signals, Stuck Diagnosis, Engagement

> Research synthesis 12 Dec 2026 (8 DeepSeek workers via Bansos, reviewed by
> the lead researcher) on top of the 11 Dec 2026 web research
> (`docs/RESEARCH-SHORTS-VIEWS-2026-12.md` — the strongest evidence source;
> this file is its production-rules version). The DeepSeek workers had no
> web access: their claims that did not match the 11 Dec research were
> rejected in synthesis and did not enter this file.
>
> Fact labels: `[tested]` = run/measured ourselves;
> `[from-repo]` = old repo claim; `[needs-verification]` = not yet
> confirmable. **There is no official percentage threshold from YouTube** — vendor
> viewed-vs-swiped/APV numbers are test hypotheses, not rules.

## 1. Signals judged (evidence order, not official weights)

1. **Appeal** — viewers choose to watch or swipe away (Studio:
   `Shown in feed` vs `How many chose to view`). Most swipe decisions
   are <2 seconds `[needs-verification]` (vendor data) — the frame 1 hook
   is the biggest lever we control.
2. **Engagement** — average view duration + average percentage viewed
   (APV). APV >100% (loop) correlates strongly with wide distribution;
   internal evidence: Karomah clip 25 rb+ views, APV 131,4%, +17 subs
   `[tested]` (own operations data, 12 Dec 2026).
3. **Satisfaction** — likes + post-watch surveys. A title/hook that
   promises something not in the clip damages this signal.
4. **Topic fit to the seed audience** — viewers' watch/search history;
   spoken words + on-screen text + title help YouTube find the right
   test viewers. Subscriber count is not decisive: the feed judges the clip, not the channel.
5. **Derived engagement** — shares > comments > likes (vendor
   consensus, not an official order). Save is a strong intent signal on
   other platforms; on YouTube there is no Shorts-specific save button
   besides playlists — do not chase "save rate" as a metric.

**First-hour velocity is not an official signal.** Good clips get views
fast AND keep rising (correlation); fast views do not cause
the rise. There is no legitimate tactic to manipulate it besides hook + topic.

## 2. Distribution mechanism (seed audience, in waves)

- Each Short is tested on a small group of likely viewers;
  good response → bigger wave, bad response → stops.
  Test-group size is unpublished — "first 100–500 views"
  claims are folklore `[needs-verification]`.
- **Judge at 48 hours vs the channel's own median**, not 8 hours and
  not an absolute number. Late surges on day 2–3 (sometimes later) are real
  in aggregate data; a flat clip at 8 hours is not necessarily dead.
- What "saves" you is not the stuck clip but the NEXT clip:
  different opening, clear topic, high APV. Re-uploading the same file
  risks being treated as spam (official Sherman statement) — make a
  new version with a different opening/hook.

## 3. Diagnosing a stuck clip (<10 views) — check Studio, not public numbers

Two different failures, two different fixes:

| Studio symptom (Analytics → Content → Shorts) | Meaning | Next-clip fix |
|---|---|---|
| `Shown in feed` very low | Barely tested: unclear topic, restriction (claim/restriction), or 1 Oct 2026 re-upload demotion | Clarify the topic (title + spoken words + on-screen text), check the Restrictions column, add your own commentary/story value |
| `Shown in feed` reasonable, `chose to view` low | Shown then swiped: opening failed | Change frame 1 (action/reaction/payoff), 4–7 word hook text fully visible in frame 1, visual change ~1 sec |
| Both reasonable, views feel small | Possibly a metric difference (headline views vs engaged views since Mar 2025) | Judge by engaged views + APV + chose-to-view |

Checklist before blaming the algorithm: Public status? In the Shorts tab
(not Videos)? No claim/restriction? Made for Kids setting correct?
Processing finished?

**Check channel-level originality demotion:** compare median `Shown in feed`
of the last 10 clips vs the previous 10. A sharp drop with no
format change = suspect the 1 Oct 2026 channel-level demotion;
the fix is changing format (your own commentary/story), not
adding captions/descriptive narration — that explicitly does not count.

## 4. Engagement — what to do, what not to

- **Own channel's question comment (unpinned, ~5 minutes after
  posting):** cosmetic for the algorithm, useful as a conversation
  starter. Owner comments carry no special weight.
  Unpinned is more natural for a small channel; a lone pinned comment
  looks like a bot. Questions must vary per clip —
  an identical template on every video looks like spam to viewers.
  Patterns that work: personal experience (product), A/B preference
  (music/comparison), relatable (emotion). Not "komen X".
- **Replying to viewer comments:** not proven to raise distribution,
  but extends the conversation and gives ideas for the next clip.
  Pattern: acknowledge + add + ask back. A "makasih" reply closes the
  conversation. Reply the same day (that day's comments).
- **Shares:** prompted by content (a rare moment, something useful, or
  "ini kamu banget"), not a "share ke teman" plea. Explicit
  save/share/follow pleas inside the video = engagement bait,
  forbidden (see `metadata-playbook.md` §6).
- **Community tab:** low priority below ~500 subs —
  its reach is near zero. Do not spend production time here.
- **Video reply to a comment:** a legitimate, clean format (automatic
  attribution) ONLY if the comment is real. Do not invent your own
  comment and then reply to it — it looks fake.

## 5. Channel strategy (paid-per-views campaign operations)

- **1 video/channel/day is already the ceiling** for small channels;
  more volume lowers per-clip quality. The owner's rule is the same.
- **Many small channels vs consolidation:** the 11 Dec research suggested
  consolidating 10→2–3 for signal; the 12 Dec strategy workers
  countered for the paid-per-views model: 10 channels = 10 submit slots/day
  + risk distribution + different brands not mixing.
  **This decision belongs to the repo owner** (see the synthesis report) —
  until decided, do not change channel structure from this skill.
  Both studies agree: 1 clip = 1 channel, identical files to many
  channels split signal + reused-content risk; recycle only with a truly
  different edit (hook, structure, text, pacing — at least 3 dimensions changed).
- **Topic consistency per channel** helps seed-audience matching.
  Do not mix categories with colliding audiences (e.g. feminine-care products
  + kids' milk) on the same channel.
- **Upload time:** small effect, conflicting evidence (Indonesia data:
  11:00–14:00 WIB +6% vs general guidance 19:00–22:00; YouTube: time
  is not optimized). Existing afternoon/evening slots can stay;
  test a midday slot on ONE channel only if you want your own data
  (experiment design in `experiment-playbook.md`).
- **Deleting stuck videos:** owner rule — stuck >24 hours and never
  submitted gets deleted; anything submitted/Pending/Approved is never
  deleted. Honest note: the 11 Dec research found deleting throws away
  retention data + a deleted clip cannot surge late, and re-uploading the
  same file risks spam. Deleting WITHOUT re-uploading the same file is the
  middle path this operation uses; its replacement must be a clearly different edit.

## 6. Cheap experiments (own data, single variable)

1. **Loop vs non-loop:** 5 clips with a closing line flowing into the
   opening vs 5 without, same category. Measure APV + 48-hour views vs
   channel median.
2. **Declarative vs question hook:** 5 vs 5, same category. Measure
   chose-to-view + APV at 48 hours.
3. **Midday slot:** 1 channel moves to 11:00–14:00 WIB for
   2 weeks, other channels unchanged. Compare 48-hour chose-to-view.
4. **Music caption chunks:** full lines vs 2–3 word chunks in a
   plateaued music campaign. Measure APV.

All experiments obey owner rules (1/day/channel, campaign minimum
duration, submit at threshold) and the design in
`experiment-playbook.md` (minimum sample, median, not mean).

## 7. Explicitly rejected

Bot views, engagement pods, buying likes/comments/subs, view-for-view
between your own channels, misleading thumbnails/frames, hooks promising
moments that are not there, keyword stuffing, hashtag walls. Besides
violating YouTube policy, at small-channel scale one penalty costs more
than a hundred failed clips.
