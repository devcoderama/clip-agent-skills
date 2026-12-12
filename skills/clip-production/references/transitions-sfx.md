# Transitions — SFX Kit (Synthesis + Mixing)

> Split from `transitions.md` (12 Dec 2026, parent file too long).
> Content unchanged; § numbers same as in the parent file.

## SFX kit — synthesis + mixing

### Synthesizing SFX with ffmpeg (reproducible, no external files)

`status: tested` `[tested]` — all files below were made and measured
4 Dec 2026 (`volumedetect`: mean/max dB). License-free SFX sources
remain allowed (YouTube Audio Library, Pixabay, Freesound — check
license per file); synthesis here is for when no SFX file exists.

```bash
# Riser (rising whoosh, 0,5 s) — sine sweep 300 -> 2300 Hz
ffmpeg -y -v error -f lavfi -i "aevalsrc=sin(2*PI*(300+2000*t)*t):d=0.5" \
  -af "volume=0.5,afade=t=in:st=0:d=0.4,afade=t=out:st=0.35:d=0.15" riser.wav
# Measured: duration 0,500 s, mean -14,7 dB, max -7,2 dB
```

status: tested `[tested]`
```bash
# Whoosh (0,3 s) — white noise + bandpass + fade in/out
ffmpeg -y -v error -f lavfi -i "anoisesrc=color=white:d=0.3" \
  -af "bandpass=f=1000:width_type=h:width=4,volume=8.0,afade=t=in:st=0:d=0.12,afade=t=out:st=0.18:d=0.12" whoosh.wav
# Measured: duration 0,300 s, mean -24,9 dB, max -16,2 dB
# WARNING: whoosh is VERY gain-sensitive — the volume=0.6 version
# measured max -42,4 dB (nearly inaudible). Always check volumedetect
# and raise volume= if max < -20 dB.
```

status: tested `[tested]`
```bash
# Hit / thump (0,3 s) — 90 Hz sine, fast decay
ffmpeg -y -v error -f lavfi -i "sine=frequency=90:duration=0.3" \
  -af "volume=0.9,afade=t=out:st=0:d=0.3" hit.wav
# Measured: duration 0,300 s, mean -26,8 dB, max -19,1 dB
```

status: tested `[tested]`
```bash
# Pop (0,08 s) — very short 800 Hz sine
ffmpeg -y -v error -f lavfi -i "sine=frequency=800:duration=0.08" \
  -af "volume=0.7,afade=t=out:st=0:d=0.08" pop.wav
# Measured: duration 0,080 s, mean -28,9 dB, max -21,2 dB
```

| Transition | SFX | Synthesis file | Duration |
|---|---|---|---|
| Whip pan / slide | Whoosh | `whoosh.wav` | 0,2–0,3 s |
| Zoom punch-in | Rising whoosh / short riser | `riser.wav` | 0,2 s |
| Flash | Hit / impact | `hit.wav` | 0,1 s |
| Dip to black | Falling sound / low thud | `hit.wav` (lower volume) | 0,3 s |
| Speed ramp | Riser + hit at the slow-mo point | `riser.wav` + `hit.wav` | 0,5 s |
| Glitch | Glitch zap | `pop.wav` | 0,15 s |

### Mixing: SFX under dialogue (ducking) + clipping check

**Main recipe — volume envelope (deterministic)** `status: tested`
`[tested]`. SFX placed at a known second (e.g. t=2,0–2,3),
dialogue lowered to 0,35x (−9,1 dB) only during the SFX:

```bash
# Dialogue ducked 0.35x during SFX (t=2.0-2.3) + whoosh at t=2.0
ffmpeg -y -v error -i video.mp4 -i whoosh.wav -filter_complex \
"[0:a]volume='if(between(t,2,2.3),0.35,1)':eval=frame[duck]; \
 [1:a]adelay=2000|2000,apad[fx]; \
 [duck][fx]amix=inputs=2:duration=first:normalize=0[a]" \
-map 0:v -map "[a]" -c:v copy -c:a aac out.mp4
```

- `eval=frame` = expression evaluated per audio frame; `between(t,2,2.3)`
  = SFX window. Replace 2 / 2.3 with the transition time and 0.35
  with the ducking depth (0,35 = dialogue −9,1 dB under the SFX).
- `adelay=2000|2000` = delay SFX by 2000 ms (stereo: one value per
  channel — match input channels first if the source is mono, see
  note below). `apad` prevents `sidechaincompress`/`amix`
  truncating at the SFX end.
- **Expected result (measured 4 Dec 2026):** output duration
  5,000 s (same as source); dialogue −21,1 dB outside the window →
  **−30,2 dB inside the window** (measured via PCM decode + RMS per
  0,1 s window); mix max −11,0 dB (no clipping).
- **Verifying ducking — DON'T use `volumedetect` + `-ss`/`-to`**
  (measured to give misleading numbers, e.g. −23,6 dB for a segment
  actually at −30,2 dB). Decode to PCM then compute RMS per window
  (Python + numpy) or use `astats` per segment.

**Alternative — `sidechaincompress` (automatic, but slow)**
`status: tested` (with caveat) `[tested]`:

```bash
ffmpeg -y -v error -i video.mp4 -i whoosh.wav -filter_complex \
"[1:a]adelay=2000|2000,apad[fx]; \
 [0:a][fx]sidechaincompress=threshold=0.02:ratio=10:attack=5:release=100[duck]; \
 [duck][fx]amix=inputs=2:duration=first:normalize=0[a]" \
-map 0:v -map "[a]" -c:v copy -c:a aac out.mp4
```

- **Caveat [tested]:** `sidechaincompress` RMS detection reacts
  SLOWLY — a 1 s sidechain delayed to t=2 only lowers
  dialogue ~1,5 dB (from −24,1 to −25,6 dB), while a sidechain
  active from t=0 lowers it 13,7 dB. For short SFX (0,2–0,3 s)
  the ducking is barely noticeable. Use the volume-envelope recipe
  above for short SFX; `sidechaincompress` only for long,
  continuous background music.
- **`adelay` trap on mono [tested]:** `adelay=2000|2000`
  on a MONO input behaves oddly (signal leaks before the delay,
  level changes). Match channels first
  (`aformat=channel_layouts=stereo`) or use a single value
  `adelay=2000` for mono. Final clips are usually stereo — check
  `ffprobe` channels before mixing.

**Clipping check (mandatory after mixing)** `status: tested`
`[tested]`:

```bash
ffmpeg -v info -i out.mp4 -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
```

- `max_volume` must be ≤ −1 dB (true peak target ≤ −1 dBTP after
  `loudnorm`). If max approaches 0 dB, lower the SFX `volume=` or
  run `scripts/loudnorm.sh`.
- **For Whop campaigns:** SFX may be added PROVIDED live audio
  is not covered — SFX only at transition points (0,2 s), volume
  below live audio. Never replace live audio with music.
