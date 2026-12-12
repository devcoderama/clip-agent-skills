# Hook Library — Hook Patterns by Content Type

> Detail from `fyp-strategy/SKILL.md` §5.1. NOT empty templates: each pattern
> has BEFORE/AFTER examples (generic hook text — replace with the actual
> moment's words), why it works, when NOT to use it, and how to measure it.
>
> General rules for all patterns: hook ≤3 seconds, strongest moment first,
> readable muted, and the hook's promise MUST be paid off inside the clip
> (not clickbait).
> **How to measure (all patterns):** first-3-seconds retention — % of viewers
> still watching after second 3. Compare medians across variants in
> `clip-performance-loop`, minimum sample ≥5 clips per variant
> (see `../SKILL.md` §5.4). `[needs-verification]` — "good" thresholds per
> channel not yet set from our own data.
>
> **HONESTY STATUS (repo owner decision D12, 4 Dec 2026):
> `[awaiting-native-speaker-review]`** — the 34 patterns below are written in
> natural Indonesian (not stiff translation), BUT that "natural" claim must
> NOT be marked `[tested]` before native-speaker review (repo owner — review
> scheduled tomorrow, 5 Dec 2026). If review finds a pattern sounding
> stiff/foreign, fix or delete that pattern — do not use patterns review
> marks unnatural.
> Honest correction (UPGRADE-PLAN §1.2): library v2's weakness was COUNT
> (11 patterns) + missing niches — not language. Of the 11 v2 patterns, 9
> AFTER examples were already fully natural Indonesian.
>
> Other fact labels: `[tested]` / `[from-repo]` / `[needs-verification]`
> (see `../SKILL.md` §1).

## Pattern count per niche (total 34)

| Niche | Patterns | Numbers |
|---|---|---|
| Viral streamer | 4 | 1A–1D |
| Challenge | 3 | 2A–2C |
| Indonesian gaming | 4 | 3A–3D |
| Fact listicle | 3 | 4A–4C |
| Music / live | 3 | 5A–5C |
| Podcast / conversation | 4 | 6A–6D |
| Education / tutorial | 4 | 7A–7D |
| Review / unboxing | 4 | 8A–8D |
| Motivation / life story | 3 | 9A–9C |
| Storytelling | 1 | 10A |
| General (cross-niche) | 1 | 11A |

## 11. General pattern (cross-niche)

### 11A. Promise + problem `[needs-verification]`

- **BEFORE:** "Di video ini saya akan membahas sound design untuk video yang diedit AI."
- **AFTER (hook text):** "CLAUDE UDAH JAGO / BIKIN MOTION GRAPHIC" — giant bold caps text at second 0–1, keyword ("MOTION GRAPHIC") given a **solid color block highlight** (orange) over the text — then straight to the problem at second 1–2: "TAPI SFX-NYA JELEK". No intro.
- **Why it works:** a big promise stops the scroll; the problem immediately following gives a reason to stay — viewers who have felt that problem think "ini gue banget". Two short sentences = two visual ideas in 2 seconds (1–3 second visual rhythm, see `editing-advanced` §2). Example from Reel @dikawbo, Dec 2026.
- **When NOT to use:** if the promise is not paid off in the clip (that is clickbait, not a hook); if the target audience has not experienced the problem (they do not feel called out); if the campaign requires specific text/title at the start (campaign brief wins).
- **How to measure:** 3-second retention; if low, the problem is usually too generic (not a specific problem the audience recognizes) or the promise too weak.
- **Text style:** solid color block highlight for keywords is a variant of yellow text — see `editing-advanced/references/teknik-a.md` (block highlight variant). Use for keywords only, not the whole sentence.

## Pattern index per niche (files split 12 Dec 2026)

- §1 Viral streamer, §2 Challenge, §3 Indonesian gaming:
  [`hook-library-streamer-gaming.md`](hook-library-streamer-gaming.md)
- §4 Fact listicle, §5 Music / live, §6 Podcast / conversation:
  [`hook-library-fakta-musik-podcast.md`](hook-library-fakta-musik-podcast.md)
- §7 Education / tutorial, §8 Review / unboxing, §9 Motivation / life
  story, §10 Storytelling:
  [`hook-library-edukasi-review.md`](hook-library-edukasi-review.md)

## How to use this library

1. Pick content type → pick 1 pattern whose promise REALLY exists in the moment.
2. Score hook text with `../scripts/score_hook.py` (checklist + 3 A/B
   variants) before rendering — score <60 = rewrite.
3. Write 3 hook-text variants from the same pattern (change opening words /
   point of view / visual order — not three different patterns).
4. Test variants as a single-variable experiment (`../SKILL.md` §5.4),
   judged by 3-second retention (median, ≥5 clips per variant).
5. A pattern winning on one channel may not win on another — do not move
   results across channels without re-testing.
6. **Originality limit (RESEARCH §1.3):** do not use the same pattern with
   the same words on every clip — repetitive templates without per-video
   substance variation risk being judged "inauthentic" (YouTube,
   15 Jul 2025) / FYF-ineligible (TikTok, CG 24 Sep 2026) / not
   recommended (IG, 30 Apr 2026). Vary hook, pacing, and point of view per
   clip — see `references/series-playbook.md` §4.
