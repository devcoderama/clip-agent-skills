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
# Encoding (lihat references/encoding.md — preset profesional v3):
#   --encoding crf (default: CRF 18, preset fast) | bitrate (target
#   resmi YouTube: 8 Mbps @<=30fps / 12 Mbps @>30fps, AAC 384k).
#   --hwaccel auto (default): pakai h264_nvenc/vaapi/qsv bila ADA,
#   jatuh kembali ke libx264 bila tidak (VM ini CPU-only).
#
# Status: [teruji] 4 Des 2026 pada input sintetis 1920x1080 5 dtk
#   (semua layout -> 1080x1920, durasi 5,015 dtk).
#   Encoding bitrate [teruji] 4 Des 2026: input 30 fps -> -b:v 8M,
#   terukur ~7,9 Mbps; 60 fps -> 12M; colorspace bt709 tercatat di
#   stream; moov sebelum mdat (faststart) terverifikasi.
#
# Pakai:
#   ./render_clip.sh --input clip_trim.mp4 --layout v3-split \
#       --face-crop 858:540:0:540 --ass clip.ass --output clip_final.mp4
#   ./render_clip.sh --input clip_trim.mp4 --layout vertical-crop \
#       --crop-x 656 --ass clip.ass --encoding bitrate --output clip_final.mp4
set -euo pipefail

INPUT=""; LAYOUT=""; ASS=""; OUT=""; FACE_CROP="858:540:0:540"; CROP_X="656"
TOP_CROP="960:1080:0:0"; BOT_CROP="960:1080:960:0"
ENCODING="crf"; CRF="18"; HWACCEL="auto"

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
    --encoding) ENCODING="$2"; shift 2 ;;
    --crf) CRF="$2"; shift 2 ;;
    --hwaccel) HWACCEL="$2"; shift 2 ;;
    *) echo "Argumen tidak dikenal: $1" >&2; exit 2 ;;
  esac
done
[ -n "$INPUT" ] && [ -n "$LAYOUT" ] && [ -n "$OUT" ] || {
  echo "Pakai: $0 --input IN --layout LAYOUT --output OUT [--ass FILE] [--encoding crf|bitrate] [--hwaccel auto|none]" >&2
  exit 2; }
case "$ENCODING" in
  crf|bitrate) ;;
  *) echo "Encoding tidak dikenal: $ENCODING (crf|bitrate)" >&2; exit 2 ;;
esac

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

echo "Render: layout=$LAYOUT ass=${ASS:-tidak ada} encoding=$ENCODING -> $OUT"

# --- Encoder video: hwaccel bila ADA, fallback libx264 (tidak gagal) ---
VENC="libx264"; VENC_OPTS=(-preset fast)
if [ "$HWACCEL" = "auto" ]; then
  for CAND in h264_nvenc h264_vaapi h264_qsv; do
    if ffmpeg -hide_banner -encoders 2>/dev/null | grep -q " $CAND "; then
      VENC="$CAND"; VENC_OPTS=()
      echo "HWAccel: memakai $CAND"
      break
    fi
  done
  [ "$VENC" = "libx264" ] && echo "HWAccel: tidak ada encoder HW — fallback libx264" >&2
fi

# --- Rate control: crf (default) atau bitrate resmi YouTube ---
# bitrate: 8 Mbps bila fps sumber <=30, 12 Mbps bila >30 (RESEARCH §1.7 #4).
if [ "$ENCODING" = "bitrate" ]; then
  FPS=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate \
    -of csv=p=0 "$INPUT" | awk -F/ '{printf "%d", ($1/$2)+0.5}')
  if [ "${FPS:-30}" -gt 30 ]; then BR="12M"; else BR="8M"; fi
  BR_N=${BR%M}
  VENC_OPTS+=(-b:v "$BR" -maxrate "$BR" -bufsize "$((BR_N * 2))M")
  echo "Bitrate: fps=$FPS -> -b:v $BR (target resmi YouTube)"
else
  VENC_OPTS+=(-crf "$CRF")
fi

# --- Colorspace bt709: flag CLI -color_primaries/-color_trc DIABAIKAN
# ffmpeg 8.1.2 (teruji: stream tetap unknown) — untuk libx264 pakai
# -x264-params (teruji: ketiganya bt709). -colorspace tetap dipakai
# (berfungsi) + flag CLI dipertahankan untuk encoder HW.
if [ "$VENC" = "libx264" ]; then
  VENC_OPTS+=(-x264-params "colorprim=bt709:transfer=bt709:colormatrix=bt709")
fi

ffmpeg -y -v error -i "$INPUT" -filter_complex "$VF" \
  -map "[v]" -map 0:a \
  -c:v "$VENC" "${VENC_OPTS[@]}" -profile:v high -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  -c:a aac -b:a 384k -ar 48000 -movflags +faststart "$OUT"
echo "OK: $OUT"
ffprobe -v error -show_entries stream=width,height,codec_name \
  -show_entries format=duration -of default=nw=1 "$OUT"
