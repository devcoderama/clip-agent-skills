#!/usr/bin/env bash
# Render satu komposisi HyperFrames + verifikasi ffprobe.
# Jalankan dari direktori proyek (yang berisi index.html).
# [teruji] 4 Des 2026 — hyperframes 0.10.11, Node 24.22.1, ffmpeg/ffprobe 8.1.2.
# Contoh: salin examples/burn-title ke direktori kerja, lalu jalankan skrip ini di sana.
set -euo pipefail

OUT="${1:-out/burn-title.mp4}"
TMPDIR_LOCAL="${TMPDIR_LOCAL:-./.tmp}"
FRAMES_CACHE="${FRAMES_CACHE:-./.frames-cache}"
mkdir -p "$TMPDIR_LOCAL" "$FRAMES_CACHE" "$(dirname "$OUT")"

export HYPERFRAMES_NO_UPDATE_CHECK=1
export HYPERFRAMES_SKIP_SKILLS=1
export TMPDIR="$PWD/$TMPDIR_LOCAL"

# Gate: lint + runtime + layout + motion + contrast. 0 error = lanjut.
npx --yes hyperframes@0.10.11 check

# Render: --quality looks = CRF 16 (default). 1 worker + low-memory-mode
# karena RAM VM ketat (7,7 GB). Render 6 detik 1080x1920 ~28 detik.
npx --yes hyperframes@0.10.11 render \
  --quality looks --workers 1 --low-memory-mode \
  --frames-cache-dir "$PWD/$FRAMES_CACHE" \
  -o "$OUT"

# Verifikasi: 1080x1920, 30 fps, H.264, durasi = data-duration root.
ffprobe -v error -select_streams v:0 \
  -show_entries stream=codec_name,width,height,avg_frame_rate,nb_frames \
  -show_entries format=duration -of default=noprint_wrappers=1 "$OUT"
echo "OK: $OUT"
