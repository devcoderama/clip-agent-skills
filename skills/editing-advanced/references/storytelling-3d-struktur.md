# Storytelling 3D — Structure + Recipe (7.5–§8)

> Split from `storytelling-3d.md` (12 Dec 2026, parent file too long).
> Content unchanged; § numbers same as in the parent file.

## 7.5 Problem → solution → escalation → payoff structure

**WHAT:** Every sentence = one new problem + one clever solution. This rhythm
keeps viewers until the end — there is always a "then what?".

**WHEN:** Any storytelling video (not only 3D). Full recipe in §8 below.

**EXAMPLE:** Ref 5 — flood → up-down tunnel; grenade → sharp turn; gas
→ water pool; intruder → bamboo trap; out of air → bamboo pipe; tracker dog
→ enemy soap. Every solution creates a NEW, heavier problem — escalation
keeps rising to the final payoff.

**Cost/effort:** Low in editing, high in script — this structure lives or
dies in the script, not in effects. **Visual risk:** flat escalation
(new problem not heavier) = viewers get bored; escalation must rise.

## 7.6 Progressive reveal / zoom-out payoff

**WHAT:** The video builds something bit by bit (each shot shows only one
part), then at the END the camera pulls far back and shows the WHOLE result
at once — a satisfying visual payoff.

**WHEN:** Closing any listicle/storytelling video: after every part has been
explained one by one, show them all at once.

**When NOT to use:** Videos with no "final result" that can be shown whole
(opinions, tips without an object) — zoom-out without an object = empty frame.

**EXAMPLE:** Ref 5 — the final shot shows the WHOLE base at once (rooms
+ hammock + lantern + traps + pipes + forest above) after 50 seconds showing
only one part per shot.

**Remotion:** zoom out with `interpolate` scale (e.g. 2→1) over the last
30–60 frames, or show the final wide shot (whole image) after the close-up
sequence. [from-repo]

**ffmpeg:** `zoompan` out (`z='max(1.2,2-0.5*on/30)'`).

Recipe status: [tested] — the command below was run 4 Dec 2026 on synthetic
image input (testsrc 270x480, ffmpeg 8.1.2); render succeeded, duration
3,0 seconds. Audit note: `zoompan d=1` on video input showed NO jitter in
the synthetic test — jitter status on real footage stays
[needs-verification]; test on a short segment first.

```bash
ffmpeg -i wide.jpg -vf "zoompan=z='max(1,2-0.03*on)':d=90:s=1080x1920:fps=30" -c:v libx264 -t 3 out.mp4
```

**Cost/effort:** Low — one final wide shot or one zoompan filter.
**Visual risk:** zoom-out too fast (<1 second) → payoff does not land;
too slow (>3 seconds) → viewers have scrolled.

**Working versions:** ffmpeg 8.1.2 [tested] (synthetic image input,
4 Dec 2026); `zoompan` jitter on real footage [needs-verification].
Remotion 4.0.548 [from-repo].

## 7.7 Minimal on-screen text — visuals carry the story

**WHAT:** ONLY karaoke — no pills, no badges, no big numbers, no other
overlays. The 3D visuals carry the story; text only guides the narration.

**WHEN:** When the visuals are already rich (3D, detailed illustration,
scenes that "tell their own story"). Do not cover good visuals with
unneeded text.

**When NOT to use:** Simple visuals (photo, talking head) — there text MAY
be richer (pills, kinetic typography, overlays).

**EXAMPLE:** Ref 5 — not a single pill/badge/big number in 51,5 seconds.
Contrast with the marksoy style (many overlays) — two equally valid poles.
Pick by video type: rich visuals → minimal text; simple visuals (photo,
talking head) → text may be richer (pills, kinetic typography, overlays).

**Cost/effort:** Low — it saves text work. **Visual risk:** minimal text on
visuals that turn out NOT to tell the story well enough → viewers lose the
narration; make sure each shot really "tells its own story" before removing
text.

## 7.8 One shot per idea — camera follows the new idea

**WHAT:** Every sentence/idea gets a NEW shot (change camera angle: digging
close-up → tunnel cross-section → surface + soldiers → trap from above →
wide shot of the base). The camera moves (pan, zoom, cut) following the new
idea — no static shot longer than ~3 seconds.

**WHEN:** Always — this is the storytelling version of the core principle
(`../SKILL.md` §2.1: "cut every 1–2 seconds"). In storytelling, cuts follow
the IDEA, not only the beat.

**EXAMPLE:** Ref 5 — 51,5 seconds with a dozen-plus shots; every narration
sentence = a new camera angle. Not one shot stays static over ~3 seconds.

**Remotion:** each idea = one `<Sequence>`/scene with a different camera
composition (different zoom/pan/crop); do not use one static image for two
consecutive ideas. **ffmpeg:** cut per idea, assemble with hard cut /
whip / zoom (see `../../clip-production/transitions.md`). [from-repo]

**Cost/effort:** Medium — needs more shots/assets per video.
**Visual risk:** changing angle too often without an idea reason → viewers
get dizzy; cuts follow the NEW IDEA, not a schedule.

---

## 8. Recipe: "problem → solution" storytelling video

Use this recipe for story videos (not listicles). Script structure + which
§7 techniques are used in each part.

| Part | Script content | Technique (§7) | Duration |
|---|---|---|---|
| **Problem hook (0–3 sec)** | State the problem DIRECTLY, second person ("kamu"), present tense. Viewers must know the stakes within 3 seconds. | 7.1 consistent world (introduce world + character) + 7.4 color-only karaoke | 0–3 sec |
| **Solution 1** | First clever solution to the hook problem. One sentence = one idea = one shot. | 7.2 cross-section (show how it works) + 7.8 one shot per idea | ~5–8 sec |
| **Escalation 1** | NEW, heavier problem, arising because of/from solution 1. | 7.8 change camera angle + 7.5 problem→solution rhythm | ~5–8 sec |
| **Solution 2 … N** | Repeat 3–5 times: solution → heavier escalation. Each solution must be cleverer than the last. | 7.2 cross-section per solution + 7.3 center caption + 7.7 minimal text | ~5–8 sec per beat |
| **Final reveal / payoff** | Zoom out: show the WHOLE result at once. One closing sentence reframing the whole story. | 7.6 progressive reveal (zoom-out) + 7.1 consistent world (show the whole world) | ~5–8 sec |
| **CTA (optional, 2–3 sec)** | One short call to action (comment/subscribe) — keep it short, the payoff is already the emotional closer. | CTA pill (technique (b)) | 2–3 sec |

**Escalation rule:** every new problem MUST be heavier than the previous one
(flood < grenade < gas < intruder < out of air < tracker dog).
Flat escalation = viewers get bored; rising escalation = viewers stay to
the payoff.

**Narration:** second person ("kamu") — the viewer IS the protagonist.
Present tense, short sentences, one idea per sentence. Ref 5 example:
"Awalnya kamu cuma menggali lubang untuk bersembunyi, tapi saat hujan deras, lubangmu langsung banjir. Jadi kamu buat lorong yang turun lalu naik lagi."

**When to use this format vs listicle:**

| | Problem → solution storytelling (§8) | 3-fact listicle (`../recipes/fakta-listicle.md`) |
|---|---|---|
| Topic | PROCESS / story / "gimana cara X bekerja" / historical anecdote / "what if" | Collection of facts/tips NOT linked by cause and effect |
| Structure | Cause-effect chain (solution → new problem → solution) | Facts 1, 2, 3 — each stands alone |
| Visual world | ONE consistent world (3D / illustration / one same-style photo set) | Photos may differ per fact (as long as truly different) |
| On-screen text | Minimal — karaoke only (§7.7) | May be rich — pills, big numbers, kinetic typography |
| Closer | Progressive reveal / zoom-out (§7.6) | CTA pill + question to viewers |
| Example | "Markas Bawah Tanah" (Ref 5) | "3 Sifat Gen Z..." / "3 Hewan..." |

**Hybrid (allowed):** each listicle fact can be told as a mini
problem → solution (fact = problem, explanation = solution). Example: fact
"Gen Z takut nelpon" → problem: "ditelepon mendadak, langsung panik" →
solution: "lebih milih chat". This mini structure makes a fact feel like a
story, not a list.

**Expected result:** viewers stay to the final reveal because each beat
raises a new, heavier problem; the zoom-out closer delivers a satisfying
visual payoff.

**Pass criteria:** each beat 5–8 sec with rising escalation; no static shot
>3 sec; karaoke color-change only (§7.4); final reveal shows the whole
result at once.
