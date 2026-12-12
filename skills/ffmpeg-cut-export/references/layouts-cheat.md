# Layout Cheat Sheet — filtergraphs from render_clip.sh

> Summary of layout filtergraphs from `clip-production/scripts/render_clip.sh`
> (clip-agent-skills repo, v3.0.0). Every layout ends with
> `format=yuv420p` and target output **1080x1920**. With an ASS filter, the
> `ass=` filter goes AFTER the layout, on a pre-trimmed file WITHOUT seeking.
> Status of each layout: `[from-repo]` — tested in the repo on synthetic
> 1920x1080 5 sec input (all layouts -> 1080x1920, duration 5,015 sec), except
> `split-bagi-dua`, still labeled draft in the repo (needs a real podcast clip
> test). In this skill, `v3-split` and `vertical-crop` are already
> `[tested]` again via `scripts/smoke-test.sh` (T2/T3).

## v3-split — gameplay + facecam (pipeline default)

```
[0:v]split[g][f];
[g]split[gb][gf];
[gb]scale=1080:1240:force_original_aspect_ratio=increase,crop=1080:1240,gblur=sigma=30[bg];
[gf]scale=1080:607[fg];
[bg][fg]overlay=(W-w)/2:(H-h)/2[game];
[f]crop=858:540:0:540,scale=1080:680[face];
[game][face]vstack,format=yuv420p
```

- `FACE_CROP` default `858:540:0:540` (w:h:x:y face area).
- Background = gameplay scaled 1080:1240 + blur sigma 30; gameplay foreground
  1080:607 centered; facecam 1080:680 below.
- Layout lesson (assessment 4 Dec 2026): split-bagi-dua ONLY for
  2 people side by side; 1 speaker -> vertical-crop.

## vertical-crop — 1 speaker / static music clip

```
[0:v]crop=608:1080:656:0,scale=1080:1920,format=yuv420p
```

- `CROP_X` default `656` — shift to follow the speaker.
- Non-vocal music clips with static visuals need movement (zoom/pan/
  cut) — vertical-crop alone is not enough (assessment C2, 4 Dec 2026).

## split-bagi-dua — 2 people side by side (top/bottom)

```
[0:v]split[a][b];
[a]crop=960:1080:0:0,scale=1080:960[top];
[b]crop=960:1080:960:0,scale=1080:960[bot];
[top][bot]vstack,drawbox=x=0:y=958:w=1080:h=4:color=black@0.5:t=fill,format=yuv420p
```

- `TOP_CROP` default `960:1080:0:0`, `BOT_CROP` default `960:1080:960:0`.
- `drawbox` divider line 4 px at y=958. Repo status: draft.

## blur-bg — single source, blurred background

```
[0:v]split[bg][fg];
[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40[bg2];
[fg]scale=1080:607[fg2];
[bg2][fg2]overlay=(W-w)/2:(H-h)/2,format=yuv420p
```

## pip — small facecam in the bottom-right corner

```
[0:v]split[g][f];
[g]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[game];
[f]crop=858:540:0:540,scale=480:270[face];
[game][face]overlay=W-w-40:H-h-40,format=yuv420p
```

## General scale/crop pattern

```
scale=W:H:force_original_aspect_ratio=increase,crop=W:H
```

- `increase` = scale until the SMALLEST side meets the target, then crop
  the rest — no aspect distortion, no black bars.
- Always end the video chain with `format=yuv420p` (player +
  H.264 encoder compatibility).
