#!/usr/bin/env bash
# fetch_source.sh — download a YouTube source video for clip-production.
#
# Strategy (see skills/clip-production/SKILL.md §6 traps a-f):
#   1. Try --download-sections (start requested 10 s early — trap a)
#      + --downloader native + -c copy (trap b).
#   2. If that fails: download the full media, then cut locally with ffmpeg
#      (pre-trim; NO output seeking — see SKILL.md Step 5).
#   3. If that also fails: download full audio (format 249) first,
#      cut locally (trap c).
#
# Status: [teruji] 4 Dec 2026 (yt-dlp 2026.11.23, 19 s test video):
#   attempt 1 SUCCEEDED on the first run (667 KB, section 0-19);
#   on the second run attempt 1 hit the YouTube bot-check ("Sign in to confirm
#   you're not a bot") and attempt 2 SUCCEEDED (19.014 s, h264+opus).
#   The YouTube bot-check is flaky per-request — fallback is the way.
#   Attempt 3 (full audio) not yet triggered in tests [perlu-verifikasi].
#
# Usage:
#   YT_DLP=yt-dlp ./fetch_source.sh --url <URL> --start 798 --end 841 \
#       --out work/speed-avengers.mp4 [--audio-only]
#   YT_DLP: yt-dlp path/binary (default: yt-dlp on PATH).
#   --start/--end: seconds (float OK). --audio-only: audio only (format 249).
set -euo pipefail

YT_DLP="${YT_DLP:-yt-dlp}"
URL=""; START=""; END=""; OUT=""; AUDIO_ONLY=0

while [ $# -gt 0 ]; do
  case "$1" in
    --url) URL="$2"; shift 2 ;;
    --start) START="$2"; shift 2 ;;
    --end) END="$2"; shift 2 ;;
    --out) OUT="$2"; shift 2 ;;
    --audio-only) AUDIO_ONLY=1; shift ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
[ -n "$URL" ] && [ -n "$OUT" ] || { echo "Usage: $0 --url URL --out FILE [--start S --end E] [--audio-only]" >&2; exit 2; }

# Video format: force H.264 DASH (avoid SABR itag 616 + AV1 — trap f).
# NO --concurrent-fragments (resets .part to 0 — trap g).
VIDEO_FMT="bestvideo[height<=1080][vcodec^=avc1]+bestaudio"
AUDIO_FMT="249/bestaudio[ext=opus]/bestaudio"
FMT="$VIDEO_FMT"; [ "$AUDIO_ONLY" -eq 1 ] && FMT="$AUDIO_FMT"

# Section requested 10 s early (trap a). start 0 stays 0.
SECTION_ARGS=()
if [ -n "$START" ] && [ -n "$END" ]; then
  REQ_START=$(python3 -c "print(max(0.0, float('$START') - 10.0))")
  SECTION_ARGS=(--download-sections "*${REQ_START}-${END}")
  echo "Requested section: *${REQ_START}-${END} (original start $START - 10 s pre-roll)"
fi

mkdir -p "$(dirname "$OUT")"
TMP_FULL="${OUT%.mp4}.full.%(ext)s"

# yt-dlp may change the output extension (e.g. .mp4 -> .mkv if the merge
# container does not match). Normalize: if the exact $OUT file is absent
# but $OUT.<ext> exists, remux -c copy to $OUT.
resolve_output() {
  if [ -f "$OUT" ]; then return 0; fi
  local produced
  produced=$(ls -t "${OUT}".* 2>/dev/null | grep -v '\.part$' | head -1)
  if [ -n "$produced" ] && [ -f "$produced" ]; then
    echo "yt-dlp wrote $produced — remuxing to $OUT"
    ffmpeg -y -v error -i "$produced" -c copy "$OUT" && rm -f "$produced"
    return 0
  fi
  return 1
}

echo "== Attempt 1: download sections =="
if [ ${#SECTION_ARGS[@]} -gt 0 ] && "$YT_DLP" -f "$FMT" --downloader native \
    "${SECTION_ARGS[@]}" -o "$OUT" "$URL" && resolve_output; then
  echo "OK: $OUT"
  ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
  echo "REMEMBER: verify the actual start via transcription before rendering."
  exit 0
fi
echo "Attempt 1 failed — continuing to full download." >&2

echo "== Attempt 2: full download + local cut =="
FULL_OUT=""
if "$YT_DLP" -f "$FMT" -o "$TMP_FULL" "$URL"; then
  FULL_OUT=$(ls -t "${OUT%.mp4}".full.* | head -1)
fi
if [ -n "$FULL_OUT" ] && [ -f "$FULL_OUT" ]; then
  if [ -n "$START" ] && [ -n "$END" ]; then
    DUR=$(python3 -c "print(float('$END') - float('$START'))")
    # Pre-trim: -ss BEFORE -i (input seeking), no subtitle filter.
    ffmpeg -y -v error -ss "$START" -t "$DUR" -i "$FULL_OUT" -c copy "$OUT"
  else
    mv "$FULL_OUT" "$OUT"
  fi
  echo "OK: $OUT (from full file)"
  ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
  exit 0
fi
echo "Attempt 2 failed." >&2

echo "== Attempt 3: full audio (format 249) ==" >&2
if [ "$AUDIO_ONLY" -eq 0 ]; then
  AUDIO_OUT="${OUT%.mp4}.audio.%(ext)s"
  if "$YT_DLP" -f "$AUDIO_FMT" -o "$AUDIO_OUT" "$URL"; then
    echo "Full audio downloaded: $AUDIO_OUT — cut locally with ffmpeg, then render from that audio." >&2
    echo "Audio file: $(ls -t "${OUT%.mp4}".audio.* | head -1)" >&2
    exit 3
  fi
fi
echo "FAILED: all download attempts failed for $URL" >&2
exit 1
