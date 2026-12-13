#!/usr/bin/env bash
# render_clip.sh — render a 1080x1920 vertical clip from a pre-trimmed file.
#
# Pipeline: input (ALREADY pre-trimmed, no seeking) -> layout -> ASS caption
#   -> H.264 High yuv420p + AAC + faststart.
# REQUIRED: render from a clean file WITHOUT seeking (see SKILL.md Step 5 —
#   output seeking shifts subtitles). Run detached if rendering is slow:
#   nohup ./render_clip.sh ... > render.log 2>&1 &
#
# Layouts (see layouts.md — templates + expected results):
#   v3-split | vertical-crop | split-bagi-dua | blur-bg | pip
# Caption presets: shorts-only | cross-post (see references/caption-preset.md).
# Encoding (see references/encoding.md — professional v3 preset):
#   --encoding crf (default: CRF 18, preset veryfast) | bitrate (official
#   YouTube target: 8 Mbps @<=30fps / 12 Mbps @>30fps, AAC 384k).
#   --hwaccel auto (default): use h264_nvenc/vaapi/qsv if PRESENT,
#   fall back to libx264 if not (this VM is CPU-only).
#
# Status: [teruji] 4 Dec 2026 on synthetic 1920x1080 5 s input
#   (all layouts -> 1080x1920, duration 5.015 s).
#   Bitrate encoding [teruji] 4 Dec 2026: 30 fps input -> -b:v 8M,
#   measured ~7.9 Mbps; 60 fps -> 12M; bt709 colorspace recorded in the
#   stream; moov before mdat (faststart) verified.
#
# Usage:
#   ./render_clip.sh --input clip_trim.mp4 --layout v3-split \
#       --face-crop 858:540:0:540 --ass clip.ass --output clip_final.mp4
#   ./render_clip.sh --input clip_trim.mp4 --layout vertical-crop \
#       --crop-x 656 --ass clip.ass --encoding bitrate --output clip_final.mp4
set -euo pipefail

INPUT=""; LAYOUT=""; ASS=""; OUT=""; FACE_CROP="858:540:0:540"; CROP_X="656"
TOP_CROP="960:1080:0:0"; BOT_CROP="960:1080:960:0"
ENCODING="crf"; CRF="18"; HWACCEL="auto"; PRESET="veryfast"; AUDIO_CODEC="aac"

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
    --preset) PRESET="$2"; shift 2 ;;
    --hwaccel) HWACCEL="$2"; shift 2 ;;
    --audio-codec) AUDIO_CODEC="$2"; shift 2 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
[ -n "$INPUT" ] && [ -n "$LAYOUT" ] && [ -n "$OUT" ] || {
  echo "Usage: $0 --input IN --layout LAYOUT --output OUT [--ass FILE] [--encoding crf|bitrate] [--hwaccel auto|none]" >&2
  exit 2; }
case "$ENCODING" in
  crf|bitrate) ;;
  *) echo "Unknown encoding: $ENCODING (crf|bitrate)" >&2; exit 2 ;;
esac
case "$AUDIO_CODEC" in
  aac) AUDIO_OPTS=(-c:a aac -b:a 384k -ar 48000) ;;
  pcm) AUDIO_OPTS=(-c:a pcm_s16le -ar 48000) ;;
  *) echo "Unknown audio codec: $AUDIO_CODEC (aac|pcm)" >&2; exit 2 ;;
esac
# faststart only applies to MP4/MOV; PCM intermediates are .mkv.
MOVFLAGS=()
case "$OUT" in *.mp4|*.mov) MOVFLAGS=(-movflags +faststart) ;; esac

case "$LAYOUT" in
  v3-split)
    VF="[0:v]split[g][f];[g]split[gb][gf];[gb]scale=1080:1240:force_original_aspect_ratio=increase,crop=1080:1240,gblur=sigma=30[bg];[gf]scale=1080:607[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[game];[f]crop=${FACE_CROP},scale=1080:680[face];[game][face]vstack,format=yuv420p" ;;
  vertical-crop)
    VF="[0:v]crop=608:1080:${CROP_X}:0,scale=1080:1920,format=yuv420p" ;;
  split-bagi-dua)
    # [draft — needs a real podcast clip test] — see layouts.md §3.
    VF="[0:v]split[a][b];[a]crop=${TOP_CROP},scale=1080:960[top];[b]crop=${BOT_CROP},scale=1080:960[bot];[top][bot]vstack,drawbox=x=0:y=958:w=1080:h=4:color=black@0.5:t=fill,format=yuv420p" ;;
  blur-bg)
    VF="[0:v]split[bg][fg];[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40[bg2];[fg]scale=1080:607[fg2];[bg2][fg2]overlay=(W-w)/2:(H-h)/2,format=yuv420p" ;;
  pip)
    VF="[0:v]split[g][f];[g]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[game];[f]crop=${FACE_CROP},scale=480:270[face];[game][face]overlay=W-w-40:H-h-40,format=yuv420p" ;;
  *) echo "Unknown layout: $LAYOUT (v3-split|vertical-crop|split-bagi-dua|blur-bg|pip)" >&2; exit 2 ;;
esac

# ASS caption (if present): ass filter AFTER layout, WITHOUT seeking.
# The output filtergraph must end with the [v] label for -map "[v]".
if [ -n "$ASS" ]; then
  # Escape special characters in the ASS path for the filtergraph.
  ASS_ESC=$(printf '%s' "$ASS" | sed "s/:/\\\\:/g; s/'/\\\\'/g")
  VF="${VF},ass=${ASS_ESC}[v]"
else
  VF="${VF}[v]"
fi

echo "Render: layout=$LAYOUT ass=${ASS:-none} encoding=$ENCODING -> $OUT"

# --- Video encoder: hwaccel if PRESENT, else libx264 (never fails) ---
VENC="libx264"; VENC_OPTS=(-preset "$PRESET")
if [ "$HWACCEL" = "auto" ]; then
  for CAND in h264_nvenc h264_vaapi h264_qsv; do
    # Encoder listed != device present (nvenc without libcuda fails at
    # encode time) — require the device node too.
    case "$CAND" in
      h264_nvenc) [ -e /dev/nvidia0 ] || continue ;;
      h264_vaapi) [ -e /dev/dri/renderD128 ] || continue ;;
      h264_qsv) [ -e /dev/dri/renderD128 ] || continue ;;
    esac
    if ffmpeg -hide_banner -encoders 2>/dev/null | grep -q " $CAND "; then
      VENC="$CAND"; VENC_OPTS=()
      echo "HWAccel: using $CAND"
      break
    fi
  done
  [ "$VENC" = "libx264" ] && echo "HWAccel: no HW encoder — falling back to libx264" >&2
fi

# --- Rate control: crf (default) or official YouTube bitrate ---
# bitrate: 8 Mbps if source fps <=30, 12 Mbps if >30 (RESEARCH §1.7 #4).
if [ "$ENCODING" = "bitrate" ]; then
  FPS=$(ffprobe -v error -select_streams v:0 -show_entries stream=r_frame_rate \
    -of csv=p=0 "$INPUT" | awk -F/ '{printf "%d", ($1/$2)+0.5}')
  if [ "${FPS:-30}" -gt 30 ]; then BR="12M"; else BR="8M"; fi
  BR_N=${BR%M}
  VENC_OPTS+=(-b:v "$BR" -maxrate "$BR" -bufsize "$((BR_N * 2))M")
  echo "Bitrate: fps=$FPS -> -b:v $BR (official YouTube target)"
else
  VENC_OPTS+=(-crf "$CRF")
fi

# --- bt709 colorspace: CLI flags -color_primaries/-color_trc are IGNORED by
# ffmpeg 8.1.2 (tested: stream stays unknown) — for libx264 use
# -x264-params (tested: all three bt709). -colorspace is still used
# (it works) + CLI flags kept for HW encoders.
if [ "$VENC" = "libx264" ]; then
  VENC_OPTS+=(-x264-params "colorprim=bt709:transfer=bt709:colormatrix=bt709")
fi

ffmpeg -y -v error -i "$INPUT" -filter_complex "$VF" \
  -map "[v]" -map 0:a \
  -c:v "$VENC" "${VENC_OPTS[@]}" -profile:v high -pix_fmt yuv420p \
  -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
  "${AUDIO_OPTS[@]}" "${MOVFLAGS[@]}" "$OUT"
echo "OK: $OUT"
ffprobe -v error -show_entries stream=width,height,codec_name \
  -show_entries format=duration -of default=nw=1 "$OUT"
