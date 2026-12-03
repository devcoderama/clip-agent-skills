#!/usr/bin/env bash
# render_clip.sh — render klip vertikal 1080x1920 dari file pre-trim.
#
# Pipeline: input (SUDAH di-pre-trim, tanpa seeking) -> layout -> caption ASS
#   -> H.264 High yuv420p + AAC + faststart.
# WAJIB: render dari file bersih TANPA seeking (lihat SKILL.md Langkah 5 —
#   output seeking menggeser subtitle). Jalankan detached bila render lama:
#   nohup ./render_clip.sh ... > render.log 2>&1 &
#
# Layout (lihat layouts.md — template + hasil yang diharapkan):
#   v3-split | vertical-crop | split-bagi-dua | blur-bg | pip
# Preset caption: shorts-only | cross-post (lihat references/caption-preset.md).
#
# Status: [teruji] 4 Des 2026 pada input sintetis 1920x1080 5 dtk
#   (semua layout -> 1080x1920, durasi 5,015 dtk).
#
# Pakai:
#   ./render_clip.sh --input clip_trim.mp4 --layout v3-split \
#       --face-crop 858:540:0:540 --ass clip.ass --output clip_final.mp4
#   ./render_clip.sh --input clip_trim.mp4 --layout vertical-crop \
#       --crop-x 656 --ass clip.ass --output clip_final.mp4
set -euo pipefail

INPUT=""; LAYOUT=""; ASS=""; OUT=""; FACE_CROP="858:540:0:540"; CROP_X="656"
TOP_CROP="960:1080:0:0"; BOT_CROP="960:1080:960:0"

while [ $# -gt 0 ]; do
  case "$1" in
    --input) INPUT="$2"; shift 2 ;;
    --layout) LAYOUT="$2"; shift 2 ;;
    --ass) ASS="$2"; shift 2 ;;
    --output) OUT="$2"; shift 2 ;;
    --face-crop) FACE_CROP="$2"; shift 2 ;;
    --crop-x) CROP_X="$2"; shift 2 ;;
    --top-crop) TOP_CROP="$2"; shift 2 ;;
    --bot-crop) BOT_CROP="$2"; shift 2 ;;
    *) echo "Argumen tidak dikenal: $1" >&2; exit 2 ;;
  esac
done
[ -n "$INPUT" ] && [ -n "$LAYOUT" ] && [ -n "$OUT" ] || {
  echo "Pakai: $0 --input IN --layout LAYOUT --output OUT [--ass FILE]" >&2
  exit 2; }

case "$LAYOUT" in
  v3-split)
    VF="[0:v]split[g][f];[g]split[gb][gf];[gb]scale=1080:1240:force_original_aspect_ratio=increase,crop=1080:1240,gblur=sigma=30[bg];[gf]scale=1080:607[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[game];[f]crop=${FACE_CROP},scale=1080:680[face];[game][face]vstack,format=yuv420p" ;;
  vertical-crop)
    VF="[0:v]crop=608:1080:${CROP_X}:0,scale=1080:1920,format=yuv420p" ;;
  split-bagi-dua)
    # [draft — perlu uji klip podcast nyata] — lihat layouts.md §3.
    VF="[0:v]split[a][b];[a]crop=${TOP_CROP},scale=1080:960[top];[b]crop=${BOT_CROP},scale=1080:960[bot];[top][bot]vstack,drawbox=x=0:y=958:w=1080:h=4:color=black@0.5:t=fill,format=yuv420p" ;;
  blur-bg)
    VF="[0:v]split[bg][fg];[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40[bg2];[fg]scale=1080:607[fg2];[bg2][fg2]overlay=(W-w)/2:(H-h)/2,format=yuv420p" ;;
  pip)
    VF="[0:v]split[g][f];[g]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[game];[f]crop=${FACE_CROP},scale=480:270[face];[game][face]overlay=W-w-40:H-h-40,format=yuv420p" ;;
  *) echo "Layout tidak dikenal: $LAYOUT (v3-split|vertical-crop|split-bagi-dua|blur-bg|pip)" >&2; exit 2 ;;
esac

# Caption ASS (bila ada): filter ass SETELAH layout, TANPA seeking.
# Output filtergraph harus berakhir dengan label [v] untuk -map "[v]".
if [ -n "$ASS" ]; then
  # Escape karakter khusus path ASS untuk filtergraph.
  ASS_ESC=$(printf '%s' "$ASS" | sed "s/:/\\\\:/g; s/'/\\\\'/g")
  VF="${VF},ass=${ASS_ESC}[v]"
else
  VF="${VF}[v]"
fi

echo "Render: layout=$LAYOUT ass=${ASS:-tidak ada} -> $OUT"
ffmpeg -y -v error -i "$INPUT" -filter_complex "$VF" \
  -map "[v]" -map 0:a \
  -c:v libx264 -preset fast -profile:v high -pix_fmt yuv420p \
  -c:a aac -movflags +faststart "$OUT"
echo "OK: $OUT"
ffprobe -v error -show_entries stream=width,height,codec_name \
  -show_entries format=duration -of default=nw=1 "$OUT"
