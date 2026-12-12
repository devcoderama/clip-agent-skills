---
name: remotion-shorts
description: Make Indonesian unique-fact YouTube Shorts with Remotion + TTS — use when making narrated fact, quote, ranking, story, or commented-reaction Shorts, word-level karaoke, and vertical 1080x1920 renders.
version: 3.0.1
last_verified: 2026-12-04
expires: 2027-03-04
---

# Remotion Shorts — Unique-Fact Listicle Shorts
> Language: see [CONVENTIONS.md](../../CONVENTIONS.md).

> Workflow for making Indonesian unique-fact niche YouTube Shorts with
> **Remotion + TTS**. Target output: vertical **1080x1920, 30fps, H.264 +
> AAC**. No technique in this skill guarantees FYP/viral — what can be
> done is maximize measured signals (1–3 sec hook, retention,
> completion, rewatch) and maintain technical quality + compliance. Policy details:
> see `../../references/policies.md`.

## 1. Goal

Produce listicle Shorts ("7...") whose hook reads within ≤3 sec,
every scene uses a truly different image, narration is synced
word-by-word (karaoke), and which pass frame verification + reviewer review
before going public. Since v3.0.0 there are **5 compositions** (§5.6):
`FactsShort`, `QuoteShort`, `RankingShort`, `StoryShort`, `ReactionOverlay` — all props/JSON-based, built from the script.

## 2. When to use

**Use when:** making Indonesian narrated fact/listicle Shorts (mystery,
forbidden places, discoveries, haunted places, retro tech); quotes, top-N rankings,
3-act stories, or commented reactions; need word-level karaoke and a progress bar.
**Do not use when:** clip sourced from a stream/gameplay (use `clip-production`);
Whop campaign with live-audio rules (use `whop-clip-ship` — campaign policy
beats tactics in this skill); content needing long real footage, not still images + narration.

## 3. Required input

| Input | Description |
|---|---|
| Topic + 3–7 facts | Each fact verified from a trusted source |
| `naskah-<topik>.md` | Final script (see §5 script formula) |
| `sources.md` | REQUIRED per video — source URL per fact, license per image, attribution if needed (see §6 + `references/sources-template.md`) |
| Image per scene | REAL photo (not AI), one different image per scene (see §6) |
| TTS voice | Choice from §7 table + its license checked |
| Music bed (optional) | Only from safely licensed sources (see §8) |
| Props/JSON format | For §5.6: fill `template/src/data/formats.ts` (quote/ranking/story/reaction) from the script — do not write personal data |
| Configuration | Fill `config.example.yaml` → `config.yaml` (channel, work paths, voice, caption preset) — do not write personal data in skill text |

## 4. Prerequisites

| Tool | Version | Description |
|---|---|---|
| Remotion | **4.0.548** | `last_verified: 2026-12-03`, `expires: 2027-03-04` [from-repo] |
| Node | 24.x | `last_verified: 2026-12-03` [from-repo] |
| npm | 10.9.4 | `last_verified: 2026-12-03` [from-repo] |
| ffmpeg | 8.1.2 | For audio resampling + output checks [from-repo] |
| Render browser | Playwright Chromium (headless shell) | Downloaded automatically by Remotion; **no manual Chrome download needed** [from-repo] |

A clone-ready project template is in `template/` (see §9). Tool versions above
go stale fast — check the latest release before starting a new project if `expires`
has passed `[needs-verification]`.

## 5. Steps

### 5.1 Write the script — hook → stakes → open loop → payoff → ending loop formula

1. **Hook ≤3 sec:** first sentence = strongest moment / strangest claim, not an intro ("Halo guys..."). Hook visual + text must make sense without sound.
2. **Clear stakes:** why viewers should care ("kalau ini benar, semua yang kamu tahu soal X salah").
3. **Open loop:** hold the answer / most surprising fact until the end ("nomor 1 bakal bikin kamu...").
4. **Payoff per fact:** each fact = one claim + one brief proof (number, name, year) — without proof, the fact doesn't enter the script.
5. **Ending loop:** final sentence connects back to the start (bait rewatch) or a fast punchline. Avoid long outros / "terima kasih sudah menonton".

**Hook templates per niche** (pick one, fill with specific facts — do not use raw without facts behind it):

| Niche | Hook template (≤3 sec) |
|---|---|
| Mystery | "X sudah [angka] tahun tidak terpecahkan — dan jawabannya ada di [tempat]." / "Tidak ada yang boleh masuk [tempat] ini sejak [tahun]." / "Para ilmuwan baru sadar: [klaim aneh] itu benar." |
| Forbidden / haunted places | "Tempat ini dilarang masuk — bukan karena hantu, tapi karena [alasan nyata]." / "Yang masuk [tempat] ini [tahun] tidak pernah keluar — ini faktanya." / "Satu foto dari [tempat] ini cukup untuk [konsekuensi]." |
| Retro tech / discoveries | "Alat dari [tahun] ini masih mengalahkan teknologi sekarang." / "Penemuan ini [angka] tahun lebih dulu dari zamannya." / "Semua orang pikir X ditemukan [tahun] — salah [angka] tahun." |

**Script length vs TTS duration** (estimate, re-measure on final audio):

| TTS | Estimated duration | Description |
|---|---|---|
| Piper `length-scale 1.0` | ~14 characters/sec — 580-character script ≈ 41,9 sec [from-repo] | `length-scale 0.80` ≈ 35,9 sec for the same script [from-repo] |
| Piper `length-scale 0.80` | ~16 characters/sec [from-repo] | Faster, suits dense hooks |
| ElevenLabs | Varies per voice/model `[needs-verification]` | Always measure the rendered audio file's duration, do not guess from characters |

Target duration follows content, not a fixed number: cut as short as possible without breaking the story arc. Platform limit: Shorts max 3 min (see `../../references/platform-specs.md`).

### 5.2 Verify facts + write `sources.md` (REQUIRED)

- Every fact in the script must have a trusted source (e.g. museum,
  research institution, journal, Wikipedia as a starting point — not the only
  source).
- Per-video `sources.md` contains: source URL per fact; license per image (Creative Commons / public domain / licensed stock); attribution if the license requires it. Template + filled example: `references/sources-template.md`.
- **Real photo ≠ free to use.** Journalistic / museum / archive photos still have copyright holders — check the license BEFORE use, keep proof in `sources.md`. Image without a clear license = do not use.

### 5.3 Prepare images — scene rule (absolute)

> **When the scene CHANGES, the IMAGE must change too — a truly
> different photo, NOT just a re-zoom / re-tint of the same photo.** Applies to
> all unique-fact Shorts (Remotion workflow) going forward.

- Do not use the same photo in two consecutive scenes even with different zoom or color changes. Do not use AI images. Do not use source-watermarked images. One image per scene; prepare all images BEFORE rendering.

### 5.4 Make TTS narration (choose from §7 table)

1. Render TTS audio from the final script (not a draft).
2. Measure the actual audio duration (`ffprobe`) — this duration determines the
   composition's `durationInFrames`, not a character estimate.
3. Continue to §5.5 for word sync.

### 5.5 Word-timing sync — `scripts/sync_words.py`

Required flow (do not skip): resample audio to **16 kHz mono** → `faster-whisper` word timestamps → display text taken from the **original script**, not raw transcription (so spelling is correct) [from-repo].

```bash
# [tested] — resample first (see 16 kHz Whisper pitfall in §10); small model for final timing
python3 scripts/sync_words.py --audio narasi.wav --script naskah-<topik>.md --output words.json --model small --resample
```

Output `words.json` is used by the template's karaoke component (`template/`).
Usage details + how to test: see `scripts/sync_words.py`.
**Evidence [tested, 4 Dec 2026]:** `small` model on real TTS audio — Piper 97 words (35,9 sec,
0 warnings) + ElevenLabs Senandika 98 words (42,19 sec, 0 warnings); 67 aligned words matched
starts within 0,3 sec (100%). Details: `references/tts-id.md`; item G11 now **closed**.

### 5.6 Assemble the composition (template `template/`)

- Clone `template/` (Remotion 4.0.x, 1080x1920 30fps composition):
  hook → fact intro card → fact → CTA.
- Example scene structure: 8 scenes (hook → f1a → f1b → f2a → f2b → f3a → f3b → CTA) — adjust to fact count, do not force 8 if there are only 5 facts.
- Slide transitions **0,3 sec** between scenes (no black gap).
- Ken Burns (subtle zoom/pan) + per-fact color grading.
- **Word-by-word karaoke:** max **5 words per chunk**. Active word:
  yellow + enlarged. Past words: white. Upcoming words: gray.
- **Overlays:** pill badge (channel name from config), per-fact pill (e.g. "FAKTA 1 • UBUR-UBUR ABADI"), fact intro card **0,7 sec**, progress bar (gradient + thumb), big-number overlay (e.g. "400 TAHUN").
- **Font:** Montserrat ExtraBold (titles/captions) via `@font-face` with a local TTF file; load the font with `delayRender` / `document.fonts.load` before rendering. **Note:** `loadFont` and `Config.setChromiumOpenGl` **DO NOT EXIST** in Remotion 4.0.548 — do not use [from-repo].
- **Captions inside the safe zone:** use the caption preset in `../../config.example.yaml` (Shorts-only bottom edge y1500–1560; cross-post y≤1248). Number details + sources: `../../references/platform-specs.md`.

**New v3.0.0 compositions [tested — full 540p render, 4 Dec 2026]:** `QuoteShort`
(300f), `RankingShort` (60 + N×120 + 60f), `StoryShort` (N×150 + 60f),
`ReactionOverlay` (300f) — props/JSON-based from `template/src/data/formats.ts`,
registered in `template/src/Root.tsx`, using Wave-A components (do not change).
Table details + component rules + key frames per format: `references/formats.md`.

### 5.7 Render — optimization (tight RAM, CPU-only)

```bash
# [tested] — 540p test render first (fast), then full 1080p render
npx remotion render src/index.ts FactsShort out/test-540.mp4 --scale=0.5 --concurrency=1 --frames=0-89 && npx remotion render src/index.ts FactsShort out/final.mp4 --concurrency=1
```

- **Concurrency 1 + `--scale=0.5` for tests.** VM RAM is tight (~600 MB–1,7 GB free left); do not run render + Whisper + QA together. Check `free -m` before rendering.
- 540p test render times [tested, 4 Dec 2026, concurrency 1]: QuoteShort ~45 sec, RankingShort
  ~69 sec, StoryShort ~80 sec, ReactionOverlay ~75 sec. 1080p renders take longer — detached (nohup) + log; re-render if cut off.
- Check output with `ffprobe` (duration, 1080x1920, 30fps, H.264 + AAC) [from-repo]; working loudness target -14 LUFS, true peak ≤ -1 dBTP `[needs-verification]` (see `../../references/platform-specs.md`).

### 5.8 Frame verification (REQUIRED before upload)

Check key frames and ensure **ALL pass** before upload:

- Hook frame (first sec) — badge + hook title readable without sound.
- Each fact intro card (0,7 sec) — text not clipped.
- Each between-scene transition — no black gap, image already changed
  (scene rule §5.3).
- Each big-number overlay — fully readable, no overflow.
- CTA frame (end) — text + call to action clearly shown.
- New formats: Quote — keyword + author + source readable; Ranking — each rank
  (#N → #1) + CTA; Story — headline + keywords + karaoke (no duplication); Reaction — source panel + comment karaoke shown.

**Must not exist:** black/empty frames, clipped/overflow text, AI images, source watermarks, or the same image used in two consecutive scenes.

**Honest `clip-qa-gate` limits [tested]:** that gate is designed for footage clips — on Remotion
renders, `audio_stream` FAIL (no TTS audio), `resolusi` FAIL (540p test), `freezedetect` FAIL
(static gradient = "frozen"). What must PASS: `codec_pixfmt`, `fps`, `blackdetect`; final 1080p +
TTS audio closes the first two FAILs; `freezedetect` does not apply to motion graphics.

### 5.9 Upload

1. Upload as **PRIVATE** first.
2. Title + description + tags per script; category **Education (Pendidikan)**, language **Indonesia**.
3. Reviewer reviews. If rejected, delete and remake (do not publish the rejected version).
4. If approved, change visibility to **Public** and verify on the public page (video plays normally, not "Video pribadi").

## 6. Output & pass criteria

| Output | Pass criteria |
|---|---|
| `naskah-<topik>.md` | Hook ≤3 sec, clear stakes, open loop, payoff per fact, ending loop |
| `sources.md` | All facts + all images have source URLs + licenses |
| `words.json` | Word timing from 16 kHz audio; display text = original script |
| Final 1080x1920 30fps video | `ffprobe` passes; all key frames pass §5.8; no black frames/clipped text |
| New §5.6 compositions | Full render (frame count matches); key frames checked; `tests/test_remotion.py` green; `mix.wav` ducking within ±2 dB of target |
| Upload | PRIVATE first → reviewer review → then Public; public page verified playing |

**How to measure (not claims):** per-second retention in YouTube Studio (where viewers drop), completion rate, rewatch/loop, shares, comments. Compare across videos with ONE changed variable (e.g. hook) — not everything at once.

## 7. TTS table — pick a voice + check its license

> 4 Dec 2026 decision: **ElevenLabs is the primary TTS option** (Senandika voice
> used in Gen Z v3 production, 3 Dec 2026). Full comparison + test evidence:
> `references/tts-id.md`. **No permissively licensed open-weight Indonesian
> TTS exists** (Kokoro & Qwen3-TTS don't cover ID) [tested — research].

| Tool | Cost | Quality (Indonesian) | Limits / license |
|---|---|---|---|
| **ElevenLabs** (cloud) | Paid / account quota — check latest pricing + quota before use `[needs-verification]` | Very natural; Senandika voice used in production [tested] | **Check the license terms of the voice used** (cloned voice vs built-in voice) before use in commercial content `[needs-verification]`; do not imitate a real person's voice without permission |
| **Piper TTS** (`rhasspy/piper`, MIT) | Free, offline, CPU-only | News-reader, fairly natural; `length-scale` controls speed | `id_ID-news_tts-medium` voice is **NON-COMMERCIAL** — do NOT use for monetized content; allowed for internal drafts / timing tests [tested — research] |
| **Google Cloud TTS (id-ID)** | Standard/WaveNet $4/1 jt characters (4 jt free/mo); Neural2 $16/1 jt | Good (Neural2/WaveNet); no voice cloning | Google Cloud terms (commercial, pay per use); exact id-ID voice list `[needs-verification]` |
| Others — Libra-TTS, pocket-tts-indonesian, edge-tts | Free | See `references/tts-id.md` | F5-TTS + Coqui XTTS v2 = NON-COMMERCIAL, DO NOT USE; edge-tts fails if WebSocket is blocked [from-repo] |

Voice license rule (details: `../../references/policies.md` §3): the engine may be free (MIT/Apache) but **the voice can have a separate license** — always check the voice license, not just the engine license.

## 8. Music bed + ducking

- Only safely licensed music (YouTube Audio Library, Pixabay, Mixkit,
  Freesound-CC0 — details + attribution template: `references/music-bed.md`).
  Check the license PER FILE before use; attribute if the license requires it.
  Never use copyrighted music without permission. Freesound CC BY-NC /
  Sampling+ PROHIBITED for commercial use.
- Music bed = background, not the lead: music volume **-18 to -24 dB below narration** (ducking) — narration must stay clear above the music.
- **Ducking = volume envelope via `scripts/duck_music.py`, NOT `sidechaincompress`** [tested]:
  sidechain reacts slowly (a delayed 1-sec sidechain only lowers dialogue ~1,5 dB).
  The script detects speech segments, lowers music by a fixed factor, then re-measures RMS
  speech vs pauses: 2-sec segment → -11,5 dB (target -12 dB); 1-sec segment → -10,2 dB.
- Do not put music over the first 3-sec hook if it hurts hook readability — the hook must work without sound.
- Final loudness target: -14 LUFS, true peak ≤ -1 dBTP as a **working target** (not an official TikTok/IG spec — RESEARCH §1.7 #10).

## 9. References

- Platform specs (duration, safe zone, loudness): `../../references/platform-specs.md`
- Policies (copyright, originality, licenses, ethics prohibitions): `../../references/policies.md`
- Configuration (channel, paths, voice, caption preset): `../../config.example.yaml`
- Remotion project template (cloneable + renderable): `template/README.md`
- Word-timing sync tool: `scripts/sync_words.py`; music ducking: `scripts/duck_music.py`
- Indonesian TTS comparison + test evidence: `references/tts-id.md`
- §5.6 composition details (table + component rules + key frames): `references/formats.md`
- Background music + attribution template: `references/music-bed.md`
- `sources.md` template + example: `references/sources-template.md`
- Tests (composition renders + real sync_words + ducking): `../../tests/test_remotion.py`
- Remotion transition component examples (`clip-production` skill): [`../clip-production/examples/Transitions.tsx`](../clip-production/examples/Transitions.tsx).

## 10. Pitfalls

| Symptom | Cause | Fix |
|---|---|---|
| Karaoke timing stretched ~1,378x (words late) | `faster-whisper` `"small"` model assumes 16 kHz audio, while TTS audio is 22,05 kHz [from-repo] | Resample to **16 kHz mono** BEFORE transcription (`ffmpeg -i narasi.wav -ar 16000 -ac 1 narasi-16k.wav`) [from-repo]; run `scripts/sync_words.py` |
| Karaoke spelling wrong ("TARDIGRADA" becomes something else) | Display text taken from raw Whisper output | Take display text from the **original script**, Whisper only for timing (already applied in `sync_words.py`) |
| Render dies midway | Machine restart / process interrupted | Run detached (nohup) + persistent log; re-render if cut off [from-repo] |
| Font not loaded / fallback | Font not ready at render | Load with `delayRender` / `document.fonts.load`; do not use `loadFont` (doesn't exist in Remotion 4.0.548) [from-repo] |
| Cloud TTS fails entirely | Service uses WebSocket blocked by your network [from-repo] | Use offline TTS (Piper) as fallback; do not rely on one cloud service |
| Music drowns narration | Music bed too loud / no ducking | Ducking §8 (`duck_music.py`); measure final level before upload |
| Karaoke / text missing from frame | Absolute element INSIDE a panel: `top` computed from panel, not frame [tested — ReactionOverlay] | Place absolute overlays as panel siblings (top from frame), or compute top relative to panel |
| Text shown twice (headline + karaoke) | `StoryShort`: `scene.text` = full narration sentence [tested] | `text` = short headline; full narration only in karaoke `words` |
| Video rejected by reviewer | Same image in two scenes / clipped text / black frame | Back to §5.3 + §5.8 — do not upload the rejected version |

## 11. What must not be done

- Do not use AI images; do not use the same photo in two consecutive scenes (re-zoom/re-tint); do not use images without a clear license.
- Do not use the Piper `news_tts` voice on a monetized channel (non-commercial); do not imitate a real person's voice without permission.
- Do not use cloud TTS if the network blocks its service (without an offline fallback).
- Do not skip frame verification — a video whose frames haven't been checked must not be uploaded.
- Do not publish before reviewer approval (first upload always PRIVATE).
- **Ethics prohibitions (fully in force, details in `../../references/policies.md` §5):** no fake engagement/views; no misleading titles; no reposting others' videos without transformation; no copyrighted music without permission; no mass AI "slop" content; no false claims on forms; no storing/guessing/resending login/OTP codes — login is always done by the account holder themselves.

## 12. Mass-production warning — inauthentic-content risk

Fact content with a repetitive template (same hook, same structure, same visuals, only facts swapped) risks being judged **inauthentic** by platforms. YouTube (Channel monetization policies, read 4 Dec 2026 — RESEARCH §1.3): since 15 Jul 2025 the "repetitious content" policy is named **"inauthentic content"** — content that "looks like it's made with a template" = cannot be monetized. TikTok (CG 24 Sep 2026) and Instagram (30 Apr 2026) have equivalent rules. Variation checklist — REQUIRED before rendering the Nth video in one niche:

- [ ] Hook uses a different pattern from the last 2 videos (see §5.1 table).
- [ ] Fact order / point of view differs (not just a topic swap).
- [ ] At least 1 fact with proof you verified yourself from a primary source (not copied from another video/article).
- [ ] Visuals: grading style / card composition differs from the previous video.
- [ ] **Different format from the previous video** (switch §5.6 composition: Facts → Quote → Ranking → Story → Reaction) — do not render 3 consecutive videos with the same composition.
- [ ] Real added value: context, number comparisons, or misconception corrections — not just reading a list.
- [ ] Script rewritten in your own sentences, not a copy-paste template with words swapped.

If 3+ boxes are unchecked: stop mass production, vary first.
