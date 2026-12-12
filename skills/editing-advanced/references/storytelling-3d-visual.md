# Storytelling 3D — Visual Techniques (7.1–7.4)

> Split from `storytelling-3d.md` (12 Dec 2026, parent file too long).
> Content unchanged; § numbers same as in the parent file.

## 7.1 Low-poly 3D animation + consistent world

**WHAT:** All visuals are low-poly/stylized 3D renders — ONE main character,
ONE color palette (orange/brown earth, green forest, blue sky), ONE visual
style across the whole video. Feels like one series, not a pile of random
clips.

**WHEN:** Storytelling/series videos — once viewers know the world, they
return for the next episode. A consistent world = channel identity.

**When NOT to use:** Listicle videos where each fact needs a different photo
— a consistent world actually hinders (each fact may use a different image,
as long as it is genuinely different).

**EXAMPLE:** Ref 5 — the same male character in every shot; the same orange
earth; the same green forest; soldiers + dog in the same style.

**Adaptation (Remotion/ffmpeg):** Real low-poly 3D rendering needs Blender —
outside Remotion. What IS possible in Remotion: (a) use ONE consistent set
of visual assets (same character PNG, same color palette, same background)
in every scene of a series; (b) render the 3D visuals in Blender, then
assemble + caption + transition in Remotion/ffmpeg. Do not mix styles
(realistic photo + illustration + 3D) in one video — pick one, stay
consistent. [from-repo]

**Cost/effort:** High up front (building the asset set/world once), low per
episode after that. **Visual risk:** a half-consistent world (2 styles mixed)
looks like a mistake, not a style.

## 7.2 Cross-section / cutaway

**WHAT:** The underground scene is shown from the SIDE like an ant nest —
surface on top, corridor + rooms + traps + pool below, all visible AT ONCE
in one frame.

**WHEN:** When explaining a HIDDEN structure: underground, inside a body,
inside a machine, inside a building. One cross-section image is clearer
than 10 sentences.

**When NOT to use:** A structure already visible from outside — a cross-section
only confuses viewers who do not need it.

**EXAMPLE:** Ref 5 — corridor that descends then rises (water trapped below,
room stays dry); sharp turn (explosion held at the bend); water pool mid-corridor
(gas cannot pass); collapsing floor + sharpened bamboo beneath it; bamboo pipe
up to the surface — all visible in the same cross-section.

**Remotion:** build the cross-section as a layered SVG/CSS diagram
(surface → earth → corridor → room), each layer element appearing per beat
(`isInRange` + fade/spring). Or use a ready-made cross-section photo/diagram
as `<Img>`. [from-repo]

**ffmpeg:** overlay a ready-made cross-section image/diagram; animate element
appearance = overlay several images in different time ranges.

Recipe status: [tested] — command below run 4 Dec 2026 on synthetic input
(testsrc 270x480, ffmpeg 8.1.2); `between(t,4,12)` overlay rendered
successfully.

```bash
ffmpeg -i base.mp4 -i cross-section.png -filter_complex "[1:v]scale=1080:1920[cs];[0:v][cs]overlay=0:0:enable='between(t,4,12)'[v]" -map "[v]" -c:a copy out.mp4
```

**Cost/effort:** Medium — layered diagram built once, reused with elements
appearing per beat. **Visual risk:** diagram too detailed → viewers cannot
read it in time; simplify to 3–5 elements per frame.

**Working versions:** ffmpeg 8.1.2 [tested] (overlay pattern, synthetic
input, 4 Dec 2026). Remotion 4.0.548 [from-repo].

## 7.3 Caption in the CENTER of the frame + empty-space composition

**WHAT:** Karaoke sits in the vertical CENTER of the frame, NOT at the bottom.
Visuals are composed with EMPTY SPACE in the center reserved for captions
(e.g. plain orange earth in the middle, character above/below).

**WHEN:** Storytelling videos whose visuals are "designed" (3D, illustration,
diagram) — composition can be controlled. For photo/talking-head videos whose
subject fills the frame, keep dynamic-position captions + safe zone
(`teknik-l.md`).

**When NOT to use:** Videos whose subject fills the frame (talking head,
photo listicle) — no empty space in the center; use dynamic positioning.

**EXAMPLE:** Ref 5 — caption sits on plain orange earth in the center of the
frame; character digs above, corridor below; caption covers nothing.

**Lesson:** caption position is not just about "up/down" — it is about
COMPOSITION. Plan the caption zone FIRST when composing a scene, then place
the subject outside that zone. In Remotion: define `CAPTION_ZONE`
(center y, e.g. 800–1100) before arranging other visual elements. [from-repo]

**Cost/effort:** Low if planned from the start; high if fixed later (scene
must be recomposed). **Visual risk:** empty space too large → frame feels
empty; too small → caption covers the subject.

## 7.4 COLOR-CHANGE-ONLY karaoke — no blink, no pop-in (confirmation)

**WHAT:** Active word colored, other words white, black outline, ALL CAPS,
2–3 words per line, center-aligned. NO blink, NO pop-in scale, NO animation
of any kind on the word — only the color changes as the word is spoken.

**WHEN:** Always. This is the correct karaoke rule (see `teknik-l.md`).

**EXAMPLE:** Ref 5 — active words: cyan "LUBANG", pink "TETAP"/"GAS"/"KECIL",
red "DARI"/"CURIGA", green "ADA", yellow "DIMASUKI". Other words stay white.
No word grows, blinks, or moves — only the color changes. This video PROVES
the rule: a full 51,5 seconds, karaoke stays calmly readable.

**Remotion:** active word = change `color` only (color may cycle
yellow→cyan→pink→lime). Do NOT use `transform: scale` / `opacity` on the
active word. Instant color change (or crossfade ≤50ms), not a blink.
[from-repo]

**ffmpeg:** `subtitles` filter with `force_style` — active-word color cannot
be set per word in ASS without a karaoke tag (`{\1c&H00FFFF&}` per word in
the .ass file). Easiest way: render captions as ASS with per-word color
tags, without animation tags (`\t`, `\move`, `\fad` on the active word).
[from-repo]

**Cost/effort:** Low — color change only. **Visual risk:** blinking karaoke
(pop-in scale + color change together) hurts the eyes and confuses — remove
the blink (field-review finding, see `../SKILL.md` §8.1).
