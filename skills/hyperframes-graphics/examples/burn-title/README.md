# Example: burn-title — Animated Title + Lower Third

6-second segment, 1080x1920, 30 fps: title "BURN / 24 BASSOONS" with
a 24-bar equalizer (one bar per bassoon) + lower third
"Satu panggung, 24 fagot — dengarkan sampai akhir."
Made for static music clips (still performance visuals need motion).

## Contents

- `index.html` — composition (root `burn-title`, `data-duration="6"`)
- `assets/gsap.min.js` — local GSAP 3.15.0 (vendored from the
  hyperframes package; no CDN, so rendering works offline)

## Usage

```bash
# [tested] — copy to a working directory (do NOT render inside the skill repo),
# then run the render script from there
cp -r examples/burn-title ~/kerja-hyperframes/burn-title
cd ~/kerja-hyperframes/burn-title
bash <path-ke-skill>/scripts/render-example.sh out/burn-title.mp4
```

The script runs `hyperframes check`, then renders, then verifies with
ffprobe. Requires: Node ≥ 22, ffmpeg/ffprobe, Chrome Headless Shell
(`hyperframes browser ensure`).

## Tested results (4 Dec 2026)

- `hyperframes check`: **0 errors**; 3 warnings
  `nested_structure_needs_subcomposition` (accepted — single-file example);
  layout + craft 0 warnings; contrast 18/18 passes WCAG AA.
- Render: 704,7 KB, 6,0 s, ~23–28 seconds (1 worker, software GL).
- `ffprobe`: H.264, 1080x1920, 30 fps, 180 frames, duration 6,000000.
  No audio track (intentional — audio is added at assembly, see
  `scripts/assemble-with-title.sh`).
- Key frames: frame 0 = kicker + flat bars; 1 s = title mid-fade;
  3–6 s = full title + lower third; bar heights differ every frame.

## Timeline (6 seconds)

| Time | What happens |
|---|---|
| 0,0 s | Kicker "PERTUNJUKAN LIVE" already shown (frame 0 is not empty); title starts fading+rising; equalizer starts |
| 0,8 s | Gold line grows (scaleX 0 → 1) |
| 1,0 s | Subtitle "24 BASSOONS" enters |
| 2,5 s | Lower third rises + LIVE dot pulses |
| 6,0 s | End; last frame held |

## Changed during testing (safe-zone lessons)

- Title 240 px → 220 px; subtitle 56 px + letter-spacing 10 px →
  52 px + 4 px (both had touched the right edge).
- Lower-third bottom margin 140 → 320 → 480 px still touched the bottom
  edge; passed at 700 px (`y≈1010–1220`); text `x=60` touched the left
  edge, passed at `x=134`.
