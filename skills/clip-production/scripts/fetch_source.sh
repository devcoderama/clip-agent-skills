#!/usr/bin/env bash
# fetch_source.sh — download sumber video YouTube untuk clip-production.
#
# Strategi (lihat skills/clip-production/SKILL.md §6 perangkap a-f):
#   1. Coba --download-sections (start diminta 10 dtk lebih awal — perangkap a)
#      + --downloader native + -c copy (perangkap b).
#   2. Bila gagal: download media penuh, lalu potong lokal dengan ffmpeg
#      (pre-trim; JANGAN output seeking — lihat SKILL.md Langkah 5).
#   3. Bila itu pun gagal: download audio penuh (format 249) dulu,
#      potong lokal (perangkap c).
#
# Status: [teruji] 4 Des 2026 (yt-dlp 2026.11.23, video uji 19 dtk):
#   percobaan 1 BERHASIL di run pertama (667 KB, section 0-19);
#   di run kedua percobaan 1 kena bot-check YouTube ("Sign in to confirm
#   you're not a bot") dan percobaan 2 BERHASIL (19,014 dtk, h264+opus).
#   Bot-check YouTube flaky per-request — fallback adalah jalurnya.
#   Percobaan 3 (audio penuh) belum terpicu di uji [perlu-verifikasi].
#
# Pakai:
#   YT_DLP=yt-dlp ./fetch_source.sh --url <URL> --start 798 --end 841 \
#       --out work/speed-avengers.mp4 [--audio-only]
#   YT_DLP: path/binary yt-dlp (default: yt-dlp di PATH).
#   --start/--end: detik (float boleh). --audio-only: hanya audio (format 249).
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
    *) echo "Argumen tidak dikenal: $1" >&2; exit 2 ;;
  esac
done
[ -n "$URL" ] && [ -n "$OUT" ] || { echo "Pakai: $0 --url URL --out FILE [--start S --end E] [--audio-only]" >&2; exit 2; }

# Format video: paksa H.264 DASH (hindari SABR itag 616 + AV1 — perangkap f).
# JANGAN --concurrent-fragments (me-reset .part ke 0 — perangkap g).
VIDEO_FMT="bestvideo[height<=1080][vcodec^=avc1]+bestaudio"
AUDIO_FMT="249/bestaudio[ext=opus]/bestaudio"
FMT="$VIDEO_FMT"; [ "$AUDIO_ONLY" -eq 1 ] && FMT="$AUDIO_FMT"

# Section diminta 10 dtk lebih awal (perangkap a). start 0 tetap 0.
SECTION_ARGS=()
if [ -n "$START" ] && [ -n "$END" ]; then
  REQ_START=$(python3 -c "print(max(0.0, float('$START') - 10.0))")
  SECTION_ARGS=(--download-sections "*${REQ_START}-${END}")
  echo "Section diminta: *${REQ_START}-${END} (start asli $START - 10 dtk pre-roll)"
fi

mkdir -p "$(dirname "$OUT")"
TMP_FULL="${OUT%.mp4}.full.%(ext)s"

# yt-dlp bisa mengubah ekstensi output (mis. .mp4 -> .mkv bila merge
# container tidak cocok). Normalisasi: bila file persis $OUT tidak ada
# tapi ada $OUT.<ext>, remux -c copy ke $OUT.
resolve_output() {
  if [ -f "$OUT" ]; then return 0; fi
  local produced
  produced=$(ls -t "${OUT}".* 2>/dev/null | grep -v '\.part$' | head -1)
  if [ -n "$produced" ] && [ -f "$produced" ]; then
    echo "yt-dlp menulis $produced — remux ke $OUT"
    ffmpeg -y -v error -i "$produced" -c copy "$OUT" && rm -f "$produced"
    return 0
  fi
  return 1
}

echo "== Percobaan 1: download sections =="
if [ ${#SECTION_ARGS[@]} -gt 0 ] && "$YT_DLP" -f "$FMT" --downloader native \
    "${SECTION_ARGS[@]}" -o "$OUT" "$URL" && resolve_output; then
  echo "OK: $OUT"
  ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
  echo "INGAT: verifikasi start sebenarnya via transkripsi sebelum render."
  exit 0
fi
echo "Percobaan 1 gagal — lanjut ke download penuh." >&2

echo "== Percobaan 2: download penuh + potong lokal =="
FULL_OUT=""
if "$YT_DLP" -f "$FMT" -o "$TMP_FULL" "$URL"; then
  FULL_OUT=$(ls -t "${OUT%.mp4}".full.* | head -1)
fi
if [ -n "$FULL_OUT" ] && [ -f "$FULL_OUT" ]; then
  if [ -n "$START" ] && [ -n "$END" ]; then
    DUR=$(python3 -c "print(float('$END') - float('$START'))")
    # Pre-trim: -ss SEBELUM -i (input seeking), tanpa filter subtitle.
    ffmpeg -y -v error -ss "$START" -t "$DUR" -i "$FULL_OUT" -c copy "$OUT"
  else
    mv "$FULL_OUT" "$OUT"
  fi
  echo "OK: $OUT (dari file penuh)"
  ffprobe -v error -show_entries format=duration -of csv=p=0 "$OUT"
  exit 0
fi
echo "Percobaan 2 gagal." >&2

echo "== Percobaan 3: audio penuh (format 249) ==" >&2
if [ "$AUDIO_ONLY" -eq 0 ]; then
  AUDIO_OUT="${OUT%.mp4}.audio.%(ext)s"
  if "$YT_DLP" -f "$AUDIO_FMT" -o "$AUDIO_OUT" "$URL"; then
    echo "Audio penuh terunduh: $AUDIO_OUT — potong lokal dengan ffmpeg, lalu render dari audio itu." >&2
    echo "File audio: $(ls -t "${OUT%.mp4}".audio.* | head -1)" >&2
    exit 3
  fi
fi
echo "GAGAL: semua percobaan download gagal untuk $URL" >&2
exit 1
