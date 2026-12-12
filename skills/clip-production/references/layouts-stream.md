# Layout — v3 Split + Vertical Crop (§1–§2)

> Split from `layouts.md` (12 Dec 2026, parent file too long).
> Content unchanged; § numbers same as in the parent file.

## 1. v3 Split — stream with facecam `[from-repo]`

For **stream clips WITH facecam**.

| Element | Specification `[from-repo]` |
|---|---|
| Gameplay (top) | **1080x1240 (~65%)** = full 1920x1080 frame scaled to 1080x607, vertically centered, over a blurred copy of the game. |
| Facecam (bottom) | **1080x680 (~35%)** = ~1,59 aspect crop centered on the face. |
| Subtitles | Shorts-only preset (bottom edge y1500–1560) or cross-post — see `caption-preset.md`. |

### 1.1 Automatic facecam detection (replaces manual crop values)

Manual per-video `crop` values are REPLACED by this procedure. Face
detection with YuNet (OpenCV) `[tested]` — tested 4 Dec 2026 on a 512x512
test photo (Lena): 1 face detected, box x=207,8 y=182,5 w=145,9
h=206,9, score 0,909. Model: `face_detection_yunet_2023mar.onnx`
(download from the `opencv/opencv_zoo` repo).

```python
# detect_facecam.py — usage: python3 detect_facecam.py frame.png
# Output: x, y, w, h face box (source frame coordinates) + score.
# Note: opencv-python-headless 5.1 has NO cv2.CascadeClassifier
# (Haar module absent) — use FaceDetectorYN (YuNet) below.
import cv2, sys
img = cv2.imread(sys.argv[1])
h, w = img.shape[:2]
det = cv2.FaceDetectorYN_create("face_detection_yunet_2023mar.onnx",
                                 "", (w, h), 0.9, 0.3, 5000)
_, faces = det.detect(img)
if faces is None:
    print("TIDAK ADA WAJAH — pakai fallback manual (§1.2)")
    raise SystemExit(1)
x, y, fw, fh = faces[0][:4]
print(f"FACE_X={int(x)} FACE_Y={int(y)} FACE_W={int(fw)} FACE_H={int(fh)} "
      f"score={faces[0][14]:.3f}")
# Facecam crop ~1,59 aspect centered on the face:
cx, cy = x + fw / 2, y + fh / 2
crop_w = int(fw * 2.2)            # face + shoulders, aspect kept below
crop_h = int(crop_w / 1.59)
crop_x = max(0, min(w - crop_w, int(cx - crop_w / 2)))
crop_y = max(0, min(h - crop_h, int(cy - crop_h / 2)))
print(f"CROP={crop_w}:{crop_h}:{crop_x}:{crop_y}")
```

Procedure:

1. Extract 3 frames (start, middle, end of the clip window).
2. Run detection on each frame. If the face box moves >100 px between
   frames, take the median position (facecam is static — if it moves far,
   detection is likely wrong).
3. Fill `$CROP` into the §1.3 template, render, check frames (§6).
4. If NO face is detected → manual fallback (§1.2).

### 1.2 Manual fallback (if detection fails)

These examples are only starting points — **always check frames first**
`[from-repo]`:

| Video (old examples) | Facecam position | Crop |
|---|---|---|
| Viral streamer — GTA 6 | bottom-left | `crop=858:540:0:540` |
| Indonesian gaming streamer — horror game | bottom-right | `crop=858:540:1062:540` |
| Indonesian gaming streamer — COD MW4 | bottom-left | `crop=858:540:0:540` |
| Indonesian gaming streamer — Among Us 3D | bottom-right | `crop=858:540:1062:540` |

### 1.3 ffmpeg v3 template

`status: tested` `[tested]` — tested 4 Dec 2026 on synthetic 1920x1080
5 s input → output **1080x1920, 5,015 s**; gameplay and facecam panels
filled with different content.

```bash
# $FACE_CROP = "858:540:$FACE_X:$FACE_Y" from §1.1 / §1.2
ffmpeg -y -i in.mp4 -filter_complex \
"[0:v]split[g][f];[g]split[gb][gf]; \
 [gb]scale=1080:1240:force_original_aspect_ratio=increase,crop=1080:1240,gblur=sigma=30[bg]; \
 [gf]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[game]; \
 [f]crop=$FACE_CROP,scale=1080:680[face]; \
 [game][face]vstack,format=yuv420p[v]" \
-map "[v]" -map 0:a -c:v libx264 -c:a aac v3.mp4
```

- Foreground `scale=1080:-2` (aspect preserved; 16:9 → 1080x608).
  Never force both dimensions — see `../layouts.md` General rules
  (display aspect from rotation decides the layout).
- `gblur=sigma=30` on the background (enlarged copy of the game).
  **v3 render optimization `[from-repo]`:** `fast` preset + blur at
  quarter resolution (540x620) then scale up; run render detached
  (`nohup`) — see `SKILL.md` §4 Step 6.
- **Expected result:** 1080x1920; gameplay 1080x1240 on top, facecam
  1080x680 below; face not cut off; no black side bars.
- **Verification:** `ffprobe` resolution; extract middle frame, check
  whole face + readable gameplay.

## 2. Vertical Crop — produced video without facecam

For **produced video without facecam** (e.g. viral challenge creators).
Vertical crop follows the subject — `x` chosen **per clip after checking
frames** `[from-repo]`.

### 2.1 Subject reframe (replaces one fixed `x`)

One `x` value for the whole clip is only right if the subject is still.
Reframe procedure `[needs-verification]` (not yet tested on real clips):

1. Extract 1 frame per second of the clip window.
2. Determine subject center per frame (face detection §1.1 if a person is
   present; if no face, determine manually from frames).
3. Smooth with a 3-frame moving average (smoothing — without this, `x`
   jumps around and the video shakes).
4. Cut the clip into 2–3 s segments with per-segment `x`, join with
   0,1 s `xfade` or hard cuts at segment boundaries.

### 2.2 ffmpeg template

`status: tested` `[tested]` — tested 4 Dec 2026: crop 608x1080 x=656 →
output **1080x1920**.

```bash
# $CROP_X = subject horizontal position (check frames first)
ffmpeg -y -i in.mp4 -vf \
"crop=608:1080:$CROP_X:0,scale=1080:1920,format=yuv420p" \
-c:v libx264 -c:a aac vcrop.mp4
```

- Subtitles at the **BOTTOM** (caption preset, not numbers here).
- **Expected result:** 1080x1920; subject horizontally centered; no black
  bars; no important parts cut off.
- **Verification:** extract start/middle/end frames — subject must stay
  in frame in all three.

### 2.3 Example x values (after checking frames) `[from-repo]`

| Clip (old examples) | x |
|---|---|
| Challenge clip — Grocery | 1200 |
| Challenge clip — Cheetah v2 | 656 |
| Challenge clip — Neymar setup | 656 |
| Challenge clip — Neymar finale | 750 |

The examples above are **manual fallbacks** — the §2.1 procedure is
primary when the subject moves.
