#!/usr/bin/env bash
# Prepend a HyperFrames title segment (no audio) to footage with audio,
# then two-pass loudness-normalize to -14 LUFS, true peak <= -1 dBTP.
# Usage: assemble-with-title.sh <title.mp4> <footage.mp4> <output.mp4>
# [tested] 4 Dec 2026 — ffmpeg 8.1.2; 12,0 s test join measured -14,00 LUFS,
# true peak -12,8 dBTP (meets target). One-pass loudnorm is NOT enough: on the
# same test it gave -20,22 LUFS (see SKILL.md §5.4).
set -euo pipefail

TITLE="$1"
FOOTAGE="$2"
OUT="$3"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

# 1. Title has no audio -> add a silent track so v+a concat works.
ffmpeg -v error -y -i "$TITLE" -f lavfi -i anullsrc=r=48000:cl=stereo \
  -shortest -c:v copy -c:a aac "$WORK/title-audio.mp4"

# 2. Concat title + footage (both must be 1080x1920, 30 fps, H.264 + AAC).
ffmpeg -v error -y -i "$WORK/title-audio.mp4" -i "$FOOTAGE" \
  -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -pix_fmt yuv420p -c:a aac "$WORK/combined.mp4"

# 3. Two-pass loudnorm. Pass 1 measures, pass 2 applies the measured values.
MEASURED="$(ffmpeg -i "$WORK/combined.mp4" -af \
  "loudnorm=I=-14:TP=-1:LRA=11:print_format=json" -f null - 2>&1 \
  | python3 -c \
  "import json,sys,re; s=sys.stdin.read(); m=re.search(r'\{.*\}', s, re.S); d=json.loads(m.group(0)); print(d['input_i'], d['input_tp'], d['input_lra'], d['input_thresh'])")"
read -r MI MTP MLRA MTHRESH <<< "$MEASURED"

ffmpeg -v error -y -i "$WORK/combined.mp4" -af \
  "loudnorm=I=-14:TP=-1:LRA=11:measured_I=$MI:measured_TP=$MTP:measured_LRA=$MLRA:measured_thresh=$MTHRESH:offset=0.0:linear=true" \
  -c:v copy -c:a aac "$OUT"

# 4. Re-measure the final result (input_i here = measured output file).
ffmpeg -i "$OUT" -af "loudnorm=I=-14:TP=-1:LRA=11:print_format=json" -f null - 2>&1 \
  | python3 -c \
  "import json,sys,re; s=sys.stdin.read(); m=re.search(r'\{.*\}', s, re.S); print(m.group(0))"
echo "OK: $OUT"
