#!/usr/bin/env bash
# Render one HyperFrames composition + verify with ffprobe.
# Run from the project directory (the one containing index.html).
# [tested] 4 Dec 2026 — hyperframes 0.10.11, Node 24.22.1, ffmpeg/ffprobe 8.1.2.
# Example: copy examples/burn-title to a work directory, then run this script there.
set -euo pipefail

OUT="${1:-out/burn-title.mp4}"
TMPDIR_LOCAL="${TMPDIR_LOCAL:-./.tmp}"
FRAMES_CACHE="${FRAMES_CACHE:-./.frames-cache}"
mkdir -p "$TMPDIR_LOCAL" "$FRAMES_CACHE" "$(dirname "$OUT")"

export HYPERFRAMES_NO_UPDATE_CHECK=1
export HYPERFRAMES_SKIP_SKILLS=1
export TMPDIR="$PWD/$TMPDIR_LOCAL"

# Gate: lint + runtime + layout + motion + contrast. 0 errors = proceed.
npx --yes hyperframes@0.10.11 check

# Render: --quality looks = CRF 16 (default). 1 worker + low-memory-mode
# because VM RAM is tight (7,7 GB). Rendering 6 s at 1080x1920 takes ~28 s.
npx --yes hyperframes@0.10.11 render \
  --quality looks --workers 1 --low-memory-mode \
  --frames-cache-dir "$PWD/$FRAMES_CACHE" \
  -o "$OUT"

# Verify: 1080x1920, 30 fps, H.264, duration = root data-duration.
ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames \
  -show_entries format=duration -of default=noprint_wrappers=1 "$OUT"
echo "OK: $OUT"
