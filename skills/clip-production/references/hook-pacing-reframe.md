# Hook, Pacing & Reframe — §5.2 Engine (v3)

> Detail for Steps 2/4/6 from [`SKILL.md`](../SKILL.md): hook reorder,
> dead-air removal, auto-punch, reframe/tracking, and loop ending.
> Written 4 Dec 2026 (Phase 2, §5.2).
>
> Fact labels: `[tested]` = run/measured ourselves;
> `[from-repo]` = older claim, not re-tested;
> `[needs-verification]` = not yet confirmable.

## 1. Hook reorder — `scripts/hook_reorder.py` `[tested]`

**Problem (G2):** cold open / hook reorder was text-only instruction in
v2; no execution. This script moves the hook window to seconds
0–3 (`[hook][awal-sampai-hook][sisa]`) via trim + single-pass `concat`
filter (video+audio cut with the same ranges).

**Reorder decision:** reorder only if the hook starts after 3 s AND
(if scored) `hook_score` > opening score. Hook window: explicit
(`--hook-start/--hook-end`) or automatic from `words.json` (3 s window
with most words — energy proxy; semantic hook scoring belongs to
`score_hook.py` in `fyp-strategy`).

**Hook text:** `--hook-text` + `--ass-out` write a 0–3 s ASS event
(Hook style via `make_ass.py`). Hook text position — **[tested] on real
clip B1** (Speed GTA 6, v3-split 1080x1920 render, measured via frame
difference with/without ASS):

| | Text top edge (y) | Verdict |
|---|---|---|
| MarginV=200 (old) | **213–283** | ABOVE cross-post safe zone (y288) — WRONG, never restore |
| **MarginV=300 (current)** | **313–383** | Inside safe zone y288–1248 ✓ |
| Default caption (cross-post) | 1170–1234 | ≤1248 ✓ |

**Test evidence `[tested]`:**

- Synthetic 12 s (red/green/blue color segments): hook 8–11 s moved to
  front — frame t=1 blue, t=5 red; duration stays 12,00 s; video vs
  audio duration difference ≤1 frame.
- Real clip B1 12 s (52 s source, 60fps): hook 8–11 s, duration stays
  12,00 s, A/V ≤1 frame.
- **Trap:** per-segment concat-demuxer (re-encode then `-c copy`)
  accumulates AAC priming — 3 segments give 0,046 s A/V difference
  (>1 frame). Fixed with single-pass `concat` filter (encode once):
  difference ≤0,02 s. Never return to concat-demuxer.

```bash
python3 scripts/hook_reorder.py --input clip.mp4 --moments moments.json \
  --moment-index 0 --words words.json --out clip_hook.mp4 \
  --plan-out plan.json --hook-text "TEKS HOOK" --ass-out hook.ass
```

## 2. Dead-air removal — `scripts/remove_deadair.py` `[tested]`

Silence detection via `silencedetect` (noise=-40dB, d=0,5 — v2
`[tested]` recipe) + fillers from `words.json` ("eee", "anu", "um", "eh",
"hmm"). Preserve dramatic pauses via `--keep START:END` or
`keep_ranges`/`dramatic_pauses` fields in `moments.json`. Cut with an
`xfade` (video) + `acrossfade` (audio) chain — both shorten the total
equally; pass criterion **A/V sync ≤1 frame**.

**xfade trap — 1-frame margin [tested]:** `offset` + `duration` must
NOT exceed the first segment's *frame-rounded* duration. Nominal
duration (e.g. 0,918 s) is rounded by trim to the frame grid (55 frames
@60fps = 0,9167 s); if the transition end passes the actual duration
even by <1 frame, `xfade` DROPS the first segment. Tested on B1 60fps
(no margin: video 7,03 s vs audio 10,09 s). Fix: `offset` = total −
duration − 1/fps; acrossfade d = duration + 1/fps. Same trap recorded
in [`../transitions.md`](../transitions.md) §1.

**Test evidence `[tested]`:**

| Test | Result |
|---|---|
| Synthetic 10 s, silence 3–5 s | 1 cut; 10,00 → 7,95 s (expected 7,95); A/V 0,000 s |
| Synthetic 60fps, first segment 0,918 s (B1 bug regression) | A/V ≤1 frame |
| Real clip B1 12 s, 60fps | 2 cuts (0,918–2,184 + 4,377–4,981); 12,00 → 10,07 s (expected 10,06); **A/V 0,011 s** |
| Dramatic pause `--keep 3.0:5.0` | Not cut, duration stays 10,00 s |
| Filler "eee" 4,0–4,6 s | 1 cut; A/V ≤1 frame |

```bash
python3 scripts/remove_deadair.py --input clip.mp4 --out clip_tight.mp4 \
  --report-out report.json [--words words.json] [--keep 12.0:14.5]
```

## 3. Auto-punch — `scripts/auto_punch.py` `[tested]` (synthetic)

Zoom punch-in / pattern interrupt on emphasis words: per-word voice
energy (RMS WAV 16 kHz mono) + Indonesian keywords ("banget",
"gila", "parah", "luar", "paling", "terbaik", "jangan", "wajib",
"gratis", "rahasia", "pecah", "gokil", "sumpah", "wow", "hebat",
"menang", "gol", "pertama", "terakhir"). Punch selection: greedy from
highest energy, **minimum spacing 5 s** (max 1 transition style per
±5 s — [`../transitions.md`](../transitions.md)).

**ONLY tested recipe:** STATIC zoom (center 90% crop + scale back —
main recommendation `transitions.md` §2; `zoompan d=1` still
`[needs-verification]` on real footage) + optional `drawbox` flash
0,15 s (§4). Shake is NOT used here (only via §5 segmentation, very
short impact moments).

**Test evidence `[tested]` (synthetic 12 s):** 1 punch at 4,3 s (words
"GILA"/"banget"); duration 12,00 → 12,00 s; frames in the punch window
zoomed (MAD vs source **28,47**), outside identical (MAD **0,10**) —
276x ratio.

**Still `[needs-verification]`:** punch on real footage (needs
`words.json` from Whisper transcription of a real clip — not run in
this Phase 2 due to tight RAM; test in Phase 3 with B1/A3 transcripts).

```bash
python3 scripts/auto_punch.py --input clip.mp4 --words words.json \
  --out clip_punch.mp4 --report-out punch.json [--flash]
```

## 4. Reframe — `scripts/reframe.py` `[tested]`

YuNet face detection (OpenCV `FaceDetectorYN`, model
`face_detection_yunet_2023mar.onnx`, MIT license, 227 KB — download
once, NOT in repo):

```bash
curl -L -o face_detection_yunet_2023mar.onnx \
  https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx
```

**YuNet trap [tested]:** in cv2 5.1.0, confidence is the LAST element
of the result row (index 14), not `f[4]` — reading `f[4]` gives a
landmark coordinate (271,6 on the Lena test), NOT a score.
`reframe.py` reads `row[-1]`.

**Active-speaker tracking:** sample 1 fps → main face (highest score,
tie → largest area) → EMA smoothing (alpha 0,35) → pan-speed limit
(max 200 px/s in source coordinates) so the crop does not wobble.
`vertical-crop` uses the smoothed track per 2–3 s segment (median x
per segment — `layouts.md` §2.1 procedure).

**Modes:** `vertical-crop` (tracked / manual `--crop-x`), `v3-split`
(facecam = largest face in the bottom half, median position),
`blur-bg`, `pip`, `split-bagi-dua` (two 1080x960 panels, divider line
y=958). Automatic `split-bagi-dua`: 2 face clusters (left/right) → one
panel per speaker; 1 face → top speaker close-up, bottom context/B-roll
crop (single-speaker rule in `layouts.md` §3.1).

**Test evidence `[tested]`:**

| Test | Result |
|---|---|
| Lena 512×512 (research §4.4) | 1 face, score 0,909, 0,09 s |
| B1 Speed GTA 6, frame t=5 | Bottom-left facecam x=224 y=663 w=114 h=156 score **0,937** (consistent with `layouts.md` §1.2 fallback `crop=858:540:0:540`); second face (Kai, right) score 0,912 |
| A3 Robyn Grant — face scan every 1 s | Faces at 60, 66–68, 285, 295, 315, 320, 330 s (scores 0,92–0,96); faceless B-roll inserts between |
| **Real A3 split-bagi-dua, window 65–70 s** | Output 1080x1920, 5,00 s; 3/5 samples with faces; top/bottom panels differ (mean luma differs >1); divider line darker than neighboring content; face re-detected in top panel (score >0,7) |
| Synthetic: `blur-bg`, `split-bagi-dua` | 1080x1920; divider line over white source: strip y958–962 mean ~127 (50% black over white) |

**`split-bagi-dua` status [draft — needs a real podcast clip test]:**
evidence above CLOSES the technical test on 1 real podcast clip (A3, 1
speaker — bottom panel = context crop, not a second speaker).
`[draft]` label STAYS until a reviewer approves — and two things remain
open: (a) the 2-speakers-side-by-side case is untested on real footage
(no 2-person podcast fixture; A1 not downloaded); (b) reviewer judgment
of "speaker fully visible".

```bash
python3 scripts/reframe.py --input clip.mp4 --mode v3-split --out v3.mp4
python3 scripts/reframe.py --input clip.mp4 --mode split-bagi-dua \
  --top-crop 1215:1080:366:0 --bot-crop 1215:1080:0:0 --out s2.mp4
```

## 5. Loop ending — `scripts/loop_ending.py` `[tested]`

Ending connects to the start (RESEARCH §3.1: "loop close" — the last
frame flows back into the first so the platform replays).

- **`crossfade` mode (default):** last 0,5 s crossfaded (`xfade` +
  `acrossfade`) into the first 0,5 s. Total duration unchanged (minus
  1 frame — safety margin, see §2). Evidence `[tested]` (synthetic
  12 s): duration 12,00 → 12,00 s; last-vs-first frame pixel distance
  (MAD) **7,2 → 3,1**; join luma 124,0 (normal, no black frame).
- **`closing-line` mode:** black closing card + sentence (drawtext)
  1,5 s at the end; duration +1,5 s. Evidence `[tested]` (synthetic
  10 s): duration 10,00 → 11,50 s; card readable (mean luma <60,
  white text max >200).

```bash
python3 scripts/loop_ending.py --input clip.mp4 --mode crossfade --out loop.mp4
python3 scripts/loop_ending.py --input clip.mp4 --mode closing-line \
  --text "TONTON LAGI DARI AWAL" --out loop.mp4
```

## 6. Pacing, SFX, loop rules (research 12 Dec 2026)

DeepSeek staff synthesis reviewed by the lead researcher; vendor numbers
`[needs-verification]`, not official YouTube thresholds. Campaign minimum
duration always wins — an over-long-feeling clip is fixed with tighter
pacing, never by cutting below the minimum.

| Category | Visual-change interval | Total cuts (25–30 s) |
|---|---|---|
| Sales/product (Karomah, Milkow, Secret Clean) | 2–3 s | 8–12 |
| Crowd event (Miranda, Teh Pucuk) | 1,5–2 s | 12–18 |
| Music/religious (Nada Doaku) | follow beat, 2–4 s | 6–10 |
| Whop English (Ella/Mumford) | 2–3 s | 8–12 |

- **Punch-in** 110–120%, max 1x per 5–7 s, only on claim/emotion words;
  never combine with a whoosh on the same cut (double stimulus). Above
  125% looks like tacky digital zoom on double-compressed sources.
- **Whoosh/SFX** only on scene/topic-change cuts, max 3–4x per 30 s
  clip, **12–18 dB below dialog**. A whoosh aligned with dialog masks
  the next chunk's first word; whoosh on every cut sounds like an AI
  template and erodes added value. SFX recipes:
  [`transitions-sfx.md`](transitions-sfx.md).
- **Dialog on phone speakers:** high-pass 80–100 Hz + 3:1 compression
  before loudnorm -14 LUFS/TP ≤ -1,0. Mastering louder than -14 LUFS is
  wasted (YouTube normalizes back). Check on a real phone speaker, not
  only headphones.
- **Narrative loop:** write hook + closing as ONE sentence split
  ending→opening (viewers do not notice the restart), plus a visual
  match cut last frame≈first. Target APV ≥100%; Karomah clip pattern
  131,4% `[tested]` operations data. Loop render technique: §5.
- **Dead air:** cut every pause >0,5 s in sales/narration content
  (total non-functional pauses max 1,5 s per 30 s clip). A dramatic
  pause is legitimate only after a strong claim, max 1 s, visuals keep
  moving. Music/religious: pauses are rhythm, cut only verbal fillers.
  Tool: §2 `remove_deadair.py`.
- **Captions:** 2–4 word chunks, yellow word lands on a loaded word
  (number, product name, adjective), not a function word. Style + ASS
  spec: [`subtitle-styles.md`](subtitle-styles.md).

## 7. Hook clipper style — default hook layout (owner rule, 18 Dec 2026)

Default for every new clip **as long as it does not violate the
campaign brief/rules — the brief always wins** (duration, mandatory
CTA/hashtags/tag/opening text are never sacrificed for style).
Reference: TikTok @atraztok "Hook Clipper Viral" tutorial, checked
18 Dec 2026 (2,429 saves vs 2,741 likes — save-heavy tutorial
signal, not a viral guarantee).

- **Frame 0 = peak moment.** Open on the strongest/most surprising
  frame of the clip, already moving. Never start chronological,
  static, or with a greeting/logo. If the peak is mid-clip, reorder
  (§1).
- **0–3 s curiosity question, concrete.** Number/price/moment in the
  question ("Umroh Ramadan 55 juta, dapat hotel apa?"), not generic
  ("kalian pasti pernah lihat ini kan?"). Readable with sound off.
- **Title block:** white background, bold black text, left-aligned,
  square corners; highlight only the 2–3 most emotional keywords in
  red. Keep the block inside the safe zone (above y288, clear of the
  Shorts UI: right-side buttons, bottom-left title/channel area).
- **Black gradient at the bottom** so text/captions stay readable
  over any footage; do not cover the subject's face or mandatory
  brief text/posters.
- **Small consistent channel watermark** in a safe corner; it must
  not clash with campaign branding or cover brief-required elements.
- **Pointer arrow only when needed** — subject small or hard to
  spot. On every clip it looks cheap and covers footage.
- **Loop close:** the final payoff line connects back to the hook
  question so the restart feels seamless (§5, §6 narrative loop).
- **Campaign adaptation:** the brief's mandatory CTA stays at the
  end exactly as written; no early subscribe/save CTA at 3–8 s that
  cuts retention before the payoff. If the brief mandates opening
  text/VO, that text IS the hook — style it, never replace it.
