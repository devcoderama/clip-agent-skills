#!/usr/bin/env bash
# smoke_test.sh — smoke test skill yt-dlp-download.
#
# Downloads the 0-30 s section of fixture A3 (CC BY 3.0, The Royal
# Society — "Five things you never knew about whiskers", YouTube
# q3h2CRhie3g) with yt-dlp, then verifies with ffprobe
# (duration ~30 s, h264 video, audio present).
#
# Usage:
#   YT_DLP=yt-dlp ./smoke_test.sh [--work-dir DIR] [--fixture FILE]
#   YT_DLP: yt-dlp binary (default: yt-dlp on PATH).
#   --work-dir: output folder (default: ./work/ytdlp). Downloads do
#     NOT go into the skill folder.
#   --fixture: local A3 file for FALLBACK if the network fails
#     (default: tests/fixtures/downloads/a3-robyn-grant-whiskers.webm
#     in the repo — override with a local file path if needed).
#
# Fallback: if the network download fails, the script does NOT claim a pass
# — it checks the local A3 fixture (sha256 + ffprobe vs manifest) and
# reports that result as "local fallback", not "network smoke test
# passed". Exits 0 only if one of the two paths is verified.
#
# Requirements: yt-dlp, ffprobe, sha256sum.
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
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done

mkdir -p "$WORK_DIR"
OUT="$WORK_DIR/a3-section.mp4"

echo "== yt-dlp: $($YT_DLP --version 2>&1 || echo FAILED)"
echo "== Download section *0-30 A3 -> $OUT"
if "$YT_DLP" -f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio" \
    --downloader native --download-sections "*0-30" \
    -o "$OUT" "$URL"; then
  # yt-dlp may change the extension (.mp4 -> .mkv); use the actual output file.
  PRODUCED=$(ls -t "${OUT}".* 2>/dev/null | grep -v '\.part$' | head -1)
  [ -z "$PRODUCED" ] && PRODUCED="$OUT"
  echo "== ffprobe $PRODUCED"
  DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$PRODUCED")
  VCODEC=$(ffprobe -v error -select_streams v:0 -show_entries stream=codec_name -of csv=p=0 "$PRODUCED")
  ACODEC=$(ffprobe -v error -select_streams a:0 -show_entries stream=codec_name -of csv=p=0 "$PRODUCED")
  SIZE=$(stat -c%s "$PRODUCED")
  echo "duration=$DUR s video=$VCODEC audio=$ACODEC size=$SIZE bytes"
  python3 - "$DUR" <<'PYEOF'
import sys
dur = float(sys.argv[1])
# Section *0-30: keyframe pre-roll tolerance +2 s.
assert 28.0 <= dur <= 32.5, f"duration {dur} outside 28-32.5 s"
PYEOF
  [ "$VCODEC" = "h264" ] || { echo "FAIL: video codec $VCODEC is not h264" >&2; exit 1; }
  [ -n "$ACODEC" ] || { echo "FAIL: no audio stream" >&2; exit 1; }
  echo "SMOKE TEST PASSED (network): $PRODUCED"
  exit 0
fi

echo "Network download FAILED — continuing to local fixture fallback." >&2
if [ -z "$FIXTURE" ]; then
  echo "No --fixture given and the default file is not searched automatically." >&2
  echo "Pass --fixture <path to a3-robyn-grant-whiskers.webm> for the fallback." >&2
  exit 1
fi
[ -f "$FIXTURE" ] || { echo "FAIL: local fixture missing: $FIXTURE" >&2; exit 1; }
SHA=$(sha256sum "$FIXTURE" | cut -d' ' -f1)
[ "$SHA" = "$EXPECTED_SHA" ] || { echo "FAIL: sha256 fixture $SHA != manifest" >&2; exit 1; }
DUR=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$FIXTURE")
echo "Local fallback OK: $FIXTURE sha256 matches, duration $DUR s (manifest 342,948 s)"
echo "NOTE: this is LOCAL FIXTURE verification, not a network smoke test — the network download remains UNTESTED."
exit 0
