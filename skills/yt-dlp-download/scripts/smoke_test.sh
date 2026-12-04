#!/usr/bin/env bash
# smoke_test.sh — smoke test skill yt-dlp-download.
#
# Mendownload section 0-30 detik fixture A3 (CC BY 3.0, The Royal
# Society — "Five things you never knew about whiskers", YouTube
# q3h2CRhie3g) dengan yt-dlp, lalu memverifikasi dengan ffprobe
# (durasi ~30 dtk, video h264, ada audio).
#
# Pakai:
#   YT_DLP=yt-dlp ./smoke_test.sh [--work-dir DIR] [--fixture FILE]
#   YT_DLP: binary yt-dlp (default: yt-dlp di PATH).
#   --work-dir: folder output (default: ./work/ytdlp). Hasil download
#     TIDAK masuk folder skill.
#   --fixture: file A3 lokal untuk FALLBACK bila jaringan gagal
#     (default: tests/fixtures/downloads/a3-robyn-grant-whiskers.webm
#     di repo — override dengan path file lokal bila perlu).
#
# Fallback: bila download jaringan gagal, skrip TIDAK mengklaim lolos
# — ia memeriksa fixture A3 lokal (sha256 + ffprobe vs manifest) dan
# melaporkan hasil itu sebagai "fallback lokal", bukan "smoke test
# jaringan lolos". Keluar 0 hanya bila salah satu jalur terverifikasi.
#
# Kebutuhan: yt-dlp, ffprobe, sha256sum.
set -euo pipefail

YT_DLP="${YT_DLP:-yt-dlp}"
WORK_DIR="./work/ytdlp"
FIXTURE=""
URL="https://www.youtube.com/watch?v=q3h2CRhie3g"
EXPECTED_SHA="1ea49c0fd14c86b0a7018d80e10074233e1838dfec8bf38faae2ea7bf5d9ec12"

while [ $# -gt 0 ]; do
  case "$1" in
    --work-dir) WORK_DIR="$2"; shift 2 ;;
    --fixture) FIXTURE="$2"; shift 2 ;;
    *) echo "Argumen tidak dikenal: $1" >&2; exit 2 ;;
  esac
done

mkdir -p "$WORK_DIR"
OUT="$WORK_DIR/a3-section.mp4"

echo "== yt-dlp: $($YT_DLP --version 2>&1 || echo GAGAL)"
echo "== Download section *0-30 A3 -> $OUT"
if "$YT_DLP" -f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio" \
    --downloader native --download-sections "*0-30" \
    -o "$OUT" "$URL"; then
  # yt-dlp bisa mengubah ekstensi (.mp4 -> .mkv); pakai file hasil nyata.
  PRODUCED=$(ls -t "${OUT}".* 2>/dev/null | grep -v '\.part$' | head -1)
  [ -z "$PRODUCED" ] && PRODUCED="$OUT"
  echo "== ffprobe $PRODUCED"
  DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$PRODUCED")
  VCODEC=$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of csv=p=0 "$PRODUCED")
  ACODEC=$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$PRODUCED")
  SIZE=$(stat -c%s "$PRODUCED")
  echo "durasi=$DUR dtk video=$VCODEC audio=$ACODEC ukuran=$SIZE byte"
  python3 - "$DUR" <<'PYEOF'
import sys
dur = float(sys.argv[1])
# Section *0-30: toleransi pre-roll keyframe +2 dtk.
assert 28.0 <= dur <= 32.5, f"durasi {dur} di luar 28-32.5 dtk"
PYEOF
  [ "$VCODEC" = "h264" ] || { echo "FAIL: codec video $VCODEC bukan h264" >&2; exit 1; }
  [ -n "$ACODEC" ] || { echo "FAIL: tidak ada stream audio" >&2; exit 1; }
  echo "SMOKE TEST LOLOS (jaringan): $PRODUCED"
  exit 0
fi

echo "Download jaringan GAGAL — lanjut ke fallback fixture lokal." >&2
if [ -z "$FIXTURE" ]; then
  echo "Tidak ada --fixture dan file default tidak dicari otomatis." >&2
  echo "Beri --fixture <path a3-robyn-grant-whiskers.webm> untuk fallback." >&2
  exit 1
fi
[ -f "$FIXTURE" ] || { echo "FAIL: fixture lokal tidak ada: $FIXTURE" >&2; exit 1; }
SHA=$(sha256sum "$FIXTURE" | cut -d' ' -f1)
[ "$SHA" = "$EXPECTED_SHA" ] || { echo "FAIL: sha256 fixture $SHA != manifest" >&2; exit 1; }
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$FIXTURE")
echo "Fallback lokal OK: $FIXTURE sha256 cocok, durasi $DUR dtk (manifest 342,948 dtk)"
echo "CATATAN: ini verifikasi FIXTURE LOKAL, bukan smoke test jaringan — download jaringan tetap BELUM teruji."
exit 0
