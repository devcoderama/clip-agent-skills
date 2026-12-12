# Recipe: Gaming / stream reaction — clutch + freeze + overlay

> Parent: [`../SKILL.md`](../SKILL.md). Style preset: `../styles/gaming-hype.yaml`.
> Example: 30-45 second stream/gameplay clip (Speed/Windah-style: facecam +
> gameplay). NEVER replace live stream/game audio with music.
> Fact labels: `[tested]` = run/measured first-hand; `[from-repo]` = old
> claim, not re-tested; `[needs-verification]` = not yet confirmable.

## When to use

A gameplay/stream moment with ONE emotional peak (clutch, kill, funny fail,
jump scare). If there is no clear peak, do not use this recipe — use a plain
highlight cut from `clip-production`.

## Technique order

| Part | Technique | Notes |
|---|---|---|
| Hook (0-3 seconds) | Giant-word kinetic typography + zoom punch-in | The shout/clutch word MUST be giant; start at the loudest moment. |
| Middle | B-roll cutaway gameplay <-> facecam + pill caption | Cut every 1-2 seconds (hard cut); pill for score/terms. |
| Peak (clutch) | Freeze frame + arrow/circle + hit | Freeze MAX 1x per video, 1-3 seconds; arrow points at the detail. |
| Reaction | Graphic overlay (heart/icon) + dynamic caption | Max 1-2 overlays per scene; move caption if it covers the facecam. |
| Ending | Loop to start / fast punchline | Final frame flows into the first frame (loop close). |
| Throughout | Transition SFX at EVERY scene change + matched SFX at key moments | Clutch = hit; funny fail = error-sting; score up = pop. |

Technique files: (a) `../references/teknik-a.md`, (b) `../references/teknik-b.md`,
(d) `../references/teknik-d.md`, (j) `../references/teknik-j.md`,
(l) `../references/teknik-l.md`, (o) `../references/teknik-o.md`,
(p) `../references/teknik-p.md`. SFX kit: `../sfx/README.md`.

## Per-second beat sheet (36-second example)

| Second | Visual | Audio / SFX | Technique |
|---|---|---|---|
| 0-1 | Giant word "CLUTCH!" fills the screen over gameplay | Streamer shout (live) + hit | (a) |
| 1-3 | Zoom punch-in to facecam, word shrinks into pill "1 VS 3" | Whoosh on cut | (a)+(b)+(o) |
| 3-8 | Gameplay + facecam alternate every 1-2 seconds (hard cut) | Live audio; whoosh at every scene change | (c)+(o) |
| 8-10 | Pill "HP TINGGAL 10" over gameplay | Pop when pill appears | (b)+(p) |
| 10-14 | Build-up: riser + slow zoom to crosshair | Riser 0,6 seconds before the shot | (o)+(n) |
| 14-17 | FREEZE kill frame + arrow to crosshair + circle | Hit exactly on the frozen frame; 0,5 seconds silence after | (j)+(p) |
| 17-22 | Unfreeze: gameplay continues, heart overlay "+1.2K" | Live cheering; ding when overlay appears | (d)+(p) |
| 22-28 | Big facecam reaction + dynamic caption (moves up when hands cover the bottom) | Live audio; whoosh on every cut | (l)+(o) |
| 28-33 | Flash replay of the kill moment (0,5x, 3 seconds) + giant word "GILA!" | Hit on every replay cut | (a)+(o) |
| 33-36 | CTA pill "KOMEN MOMEN TERBAIKMU" + loop to first frame | Pop; live audio fades | (b) |

## Expected result

- Viewers grasp the stakes (1 vs 3, HP 10) without sound within 3 seconds.
- The clutch peak feels like it "stops" (freeze) then explodes (hit + reaction).
- One video = one peak; do not stack 2 clutches in one clip.

## Pass criteria

- [ ] `../SKILL.md` §8.2 rubric total ≥15 of 25.
- [ ] Freeze frame 1-3 seconds with arrow/circle; frozen-frame angle = clip angle.
- [ ] Captions inside the preset (measure from rendered frames).
- [ ] SFX on every transition + matched SFX at the clutch only; max_volume < 0 dB.
- [ ] Live audio NOT replaced with music; SFX below live audio.
- [ ] `pacing_report.py` on the shot list: pass (no LONG_STATIC_SHOT).
