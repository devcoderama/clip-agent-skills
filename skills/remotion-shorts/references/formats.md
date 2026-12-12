# Composition Formats §5.6 — Detail (Remotion Shorts v3.0.0)

> Detail moved from `SKILL.md` §5.6 to keep SKILL.md ≤280 lines.
> All compositions are props/JSON-based from `template/src/data/formats.ts`,
> registered in `template/src/Root.tsx`, using Wave-A components
> (`template/src/components/` — do not modify). Gradient backgrounds in
> examples = placeholders; replace with licensed real photos before
> production (§5.3).
> Render evidence [tested — full 540p renders, 4 Dec 2026]:
> QuoteShort 300f (~45 s), RankingShort 480f (~69 s),
> StoryShort 510f (~80 s), ReactionOverlay 300f (~75 s), concurrency 1.

## Composition table

| Composition | Duration | Structure | Used for |
|---|---|---|---|
| `QuoteShort` | 300f (10 s) | Large quote + keyword (`KineticType`) + author + source | Quotes/motivation; `source` REQUIRED |
| `RankingShort` | 60 + N×120 + 60f | Header + ranking cards (`TiltCard`), #N → #1 (open loop) + CTA | Top-N; each item needs brief evidence + clear ranking criteria |
| `StoryShort` | N×150 + 60f | 3 acts: short headline + keyword (`BlurFocus`) + narration karaoke | Story/narration; headline ≠ narration sentence (never show twice) |
| `ReactionOverlay` | 300f (10 s) | Source-clip panel + reaction panel (name, rating, comment karaoke) | Commented reactions — a comment is REQUIRED (silent reaction = not monetizable, see SKILL.md §12) |

## Component rules

- `PillCaption`/`OverlayGraphic` show for max ~2 seconds (default 60f) —
  set `durationInFrames` if they must span the whole scene.
- Absolute position (`top`) is computed from the 1080x1920 frame —
  components inside a panel use panel-relative `top`, not frame `top`
  (see SKILL.md §10: ReactionOverlay karaoke once vanished because
  `top: 1330` inside the bottom panel landed at y=2386, off-frame [tested]).
- `StoryShort`: `scene.text` = short headline (1–2 lines); full narration
  only in karaoke `words` — if `text` = the full narration sentence, text
  shows twice [tested].

## Key frames per format (SKILL.md §5.8)

- Quote — keyword + author + source readable, no overlap.
- Ranking — each rank (#N → #1) + CTA; avoid frames exactly at
  transition boundaries (0,3 s slide — content still off-frame).
- Story — headline + keyword + karaoke (no duplicated text); act pill
  visible (set PillCaption `durationInFrames` = scene duration).
- Reaction — source panel + comment karaoke visible; heart overlay
  only for the first ~2 seconds (component default).
