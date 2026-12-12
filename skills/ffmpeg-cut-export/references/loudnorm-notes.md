# Loudnorm Notes — two-pass, fallback, and the --tp ladder

> Summary of `clip-production/scripts/loudnorm.sh` behavior (repo
> clip-agent-skills, v3.0.0) + tested findings from 4 Dec 2026. Repo working
> target: **-14 LUFS integrated, true peak <= -1 dBTP, LRA 11** — this is
> a common-practice working target (YouTube "preferred loudness"), NOT an official
> TikTok/IG spec (no public spec exists). Verification limits
> enforced by the script: measured I within **±2 LU** of target, measured TP
> **<= -1,0 dBTP**.

## 1. Normal flow — two-pass

1. **Pass 1 measure:** `loudnorm` with `print_format=json`, without
   `measured_*` — take `input_i`, `input_tp`, `input_lra`,
   `input_thresh`, `target_offset`.
2. **Pass 2 apply:** the same `loudnorm` + `measured_I`,
   `measured_TP`, `measured_LRA`, `measured_thresh`, `offset`,
   `linear=true`. Video is copied (`-c:v copy`), audio encoded to AAC.
3. **Verify:** re-measure the output; it passes only if I ±2 LU and
   TP <= -1,0 dBTP. The old version only printed "OK" without checking TP
   — do not use that approach.

## 2. AAC raises true peak by ~0,3 dB

`[tested]` e2e 4 Dec 2026: loudnorm `--tp -1` -> measured TP -0,73 dBTP;
`--tp -1,5` -> measured TP -1,17 dBTP. Practical rule: **set `--tp`
0,5 dB below the required limit** (e.g. `--tp -1,5` for a
-1,0 dBTP limit). `--tp` is a limiter setting, NOT the verification
limit.

## 3. Finding B1 — two-pass DIVERGES on already-loud input

`[tested]` 4 Dec 2026, file `rendered.mp4` B1: input I=-16,14 LUFS,
TP=-0,17 dBTP. Measured TP ROSE as `--tp` was lowered:

| two-pass --tp | Measured TP |
|---|---|
| -1,5 | -0,88 |
| -2,5 | -0,82 |
| -3,5 | +0,63 |
| -4,5 | +0,79 (missed by 5,3 dB) |

All four retries failed. Two-pass without `linear` (dynamic) also
failed (I=-13,59, TP=+0,70).

## 4. Single-pass fallback — and why it is not monotonic

On the same B1 file, single-pass (without `measured_*`/`offset`)
**passed**: `--tp -1,5` -> I=-14,63, TP=-1,20. But `--tp -1`
**failed**: I=-14,34, TP=-0,82 — so single-pass is NOT monotonic
in `--tp`: lowering `--tp` does not always lower measured TP.
The reliable fallback ladder is therefore:

1. Two-pass at the requested `--tp`.
2. If verification fails -> single-pass at the same `--tp`.
3. If it still fails -> single-pass once more at `--tp - 0,5 dB`.
4. If all three fail -> exit 1; call again with a lower `--tp`
   (do not retry without limit).

The fallback is used ONLY if two-pass verification fails — two-pass
stays the default because `[tested]` on normal input (input -35,76 LUFS
-> output -14,01 LUFS, TP -4,26 dBTP, audio-only).

## 5. Temp file name pitfall

The fallback temp name MUST have a container extension ffmpeg recognizes:
`${OUT%.*}.singlepass.tmp.${OUT##*.}`. The name
`${OUT}.singlepass.tmp` (no extension) makes ffmpeg fail to choose a
muxer. `[tested]` — a fix from a real failure.

## 6. Test-signal artifact

On a pure sine test signal, verification measures -15,15 LUFS (1,15 LU
below target) — a test-signal artifact, not a script error. On
real program audio, read the verification numbers the script prints.
