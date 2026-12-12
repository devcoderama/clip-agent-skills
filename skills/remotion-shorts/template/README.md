# Remotion Template — Fakta Unik Listicle Shorts

A cloneable Remotion project template for Indonesian-language listicle
("7...") YouTube Shorts. Part of the `remotion-shorts` skill
(`../SKILL.md` — read it before using this template).

- Composition: **1080x1920, 30fps**, hook → fact intro card → facts → CTA flow
- Word-level karaoke (max 5 words/chunk), progress bar, 0,7-second intro cards
- v3.0.0 compositions (§5.6, all registered in `src/Root.tsx`): `FactsShort`
  (573f), `QuoteShort` (300f), `RankingShort` (480f, 3 items), `StoryShort`
  (510f, 3 acts), `ReactionOverlay` (300f) — example props/JSON in
  `src/data/formats.ts`; test render: `npx remotion render src/index.ts
  <Komposisi> out/test-540.mp4 --scale=0.5 --concurrency=1` [tested]
- Tool versions: Remotion **4.0.548**, Node 24.x, npm 10.9.4, ffmpeg 8.1.2
  (`last_verified: 2026-12-03`, `expires: 2027-03-04`) [from-repo]

## How to use

```bash
# [from-repo] — install, then render a low-res test (fast, ~3 seconds of video)
npm install
npm run test-render
# Bila lolos, render penuh:
npm run build
```

Test output is in `out/`. A full render can take long (field example: ~1256 frames,
~11 minutes, concurrency 2) [from-repo] — run it detached (nohup) with a persistent
log if the machine may restart mid-run.

## How to test the render (if `npm install` / render fails)

1. Confirm Node 24.x + npm 10.9.4 (`node --version`, `npm --version`).
2. `npm install` needs access to the npm registry — if your network blocks the
   registry, the install cannot proceed; report it as-is, do not claim the
   template rendered.
3. The first render downloads a headless browser (Playwright Chromium)
   automatically — it needs network access to the Remotion browser CDN. If the download
   fails, run `npx remotion browser download` manually, then retry the render.
4. Verify the output with `ffprobe` (duration, 1080x1920, 30fps, H.264 + AAC)
   and check key frames (see `../SKILL.md` §5.8).

## Template contents

| File | Contents |
|---|---|
| `src/index.ts` | Remotion entry point |
| `src/Root.tsx` | `RemotionRoot` + `FactsShort` composition |
| `src/compositions/FactsShort.tsx` | Hook → facts → CTA flow + 0,3 sec slide transitions |
| `src/compositions/QuoteShort.tsx` | Quote + keyword + author + source (300f) |
| `src/compositions/RankingShort.tsx` | Top-N ranking, #N → #1 + CTA (480f, 3 items) |
| `src/compositions/StoryShort.tsx` | 3-act story + narration karaoke (510f) |
| `src/compositions/ReactionOverlay.tsx` | Commented reaction over a source clip (300f) |
| `src/data/formats.ts` | Example props/JSON for the four §5.6 compositions |
| `src/components/Karaoke.tsx` | Word-by-word captions (chunks ≤5 words) |
| `src/components/ProgressBar.tsx` | Gradient progress bar + thumb |
| `src/components/IntroCard.tsx` | Per-fact intro card (0,7 seconds) |
| `src/components/FactCard.tsx` | Fact card: pill, big-number overlay, Ken Burns |
| `src/data/script.ts` | Example script + fact data (replace with your script) |
| `src/data/words.json` | Example word timings (generate real ones via `../scripts/sync_words.py`) |

## What must be replaced before production use

1. **Script + fact data** in `src/data/script.ts` — replace the example with
   your final script (follow the script formula in `../SKILL.md` §5.1).
2. **Real word timings** — generate `words.json` from your TTS audio with
   `../scripts/sync_words.py` (resample to 16 kHz first), then replace
   `src/data/words.json`.
3. **Background images** — the template uses color gradients as placeholders.
   Replace them with **real, clearly licensed photos** (one different image per
   scene — an absolute rule in `../SKILL.md` §5.3) and record the source +
   license in `sources.md`. Do not use AI / unlicensed images.
4. **Narration audio** — put the TTS audio file in `public/narasi.wav`, then
   enable the prepared (commented) `<Audio>` component in
   `FactsShort.tsx`. Adjust `durationInFrames` to the actual audio
   duration (`ffprobe`).
5. **Font** — the template uses a system font stack
   (`Montserrat, 'Arial Black', sans-serif`). For real Montserrat ExtraBold:
   install a local TTF file + `@font-face`, load it with `delayRender` /
   `document.fonts.load` before rendering (see `../SKILL.md` §5.6).
6. **Channel name / badge** — fill from configuration (`config.yaml`), do not
   hardcode the real channel name in the repo.

## Music bed + ducking (optional)

Only safely licensed music (YouTube Audio Library, Pixabay, Mixkit,
Freesound-CC0 — see `../references/music-bed.md`).
Mix music under the narration (-18 to -24 dB) with a volume envelope —
**do NOT use `sidechaincompress`**: its RMS detection reacts slowly
(a delayed 1 sec sidechain only lowers dialogue by ~1,5 dB) [tested].
Use `../scripts/duck_music.py`:

```bash
# [tested] — music -12 dB base, another -12 dB while narration speaks (total ~-24 dB)
python3 ../scripts/duck_music.py --narration narasi.wav --music music.wav --output mix.wav
```

The script detects speech segments (silencedetect), lowers the music by a
fixed factor during those segments, then re-measures music RMS in speech
vs pause windows (2 sec segments → -11,5 dB from the -12 dB target) [tested].

Check final levels with `volumedetect` / `loudnorm` before the final
render. Working loudness target: -14 LUFS, true peak ≤ -1 dBTP
`[needs-verification]` as an official spec (see
`../../references/platform-specs.md` §3).

## Troubleshooting (generic)

- **Render dies mid-run:** run detached (nohup) + persistent log;
  re-render if cut off [from-repo].
- **Font not loaded:** ensure the font is ready before rendering
  (`delayRender` / `document.fonts.load`); do not use `loadFont`
  (absent in Remotion 4.0.548) [from-repo].
- **Cloud TTS fails:** cloud services using WebSocket can fail
  if your network blocks them — use offline TTS (Piper) as a
  fallback [from-repo].
- **Tool/model locations:** store TTS models + working files in the folder
  configured in `config.yaml` (see `../../config.example.yaml`,
  `paths` / `tts` sections) — do not hardcode absolute paths in code.
