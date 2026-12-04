#!/usr/bin/env bash
# Gabungkan segmen judul HyperFrames (tanpa audio) di depan footage ber-audio,
# lalu normalisasi loudness dua-pass ke -14 LUFS, true peak <= -1 dBTP.
# Pemakaian: assemble-with-title.sh <judul.mp4> <footage.mp4> <output.mp4>
# [teruji] 4 Des 2026 — ffmpeg 8.1.2; gabungan uji 12,0 dtk terukur -14,00 LUFS,
# true peak -12,8 dBTP (lolos target). Satu-pass loudnorm TIDAK cukup: pada uji
# yang sama hasilnya -20,22 LUFS (lihat SKILL.md §5.4).
set -euo pipefail

TITLE="$1"
FOOTAGE="$2"
OUT="$3"
WORK="$(mktemp -d)"
trap 'rm -rf "$WORK"' EXIT

# 1. Judul tanpa audio -> beri trek senyap agar concat v+a bisa jalan.
ffmpeg -v error -y -i "$TITLE" -f lavfi -i anullsrc=r=48000:cl=stereo \
  -shortest -c:v copy -c:a aac "$WORK/title-audio.mp4"

# 2. Concat judul + footage (keduanya harus 1080x1920, 30 fps, H.264 + AAC).
ffmpeg -v error -y -i "$WORK/title-audio.mp4" -i "$FOOTAGE" \
  -filter_complex "[0:v][0:a][1:v][1:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -pix_fmt yuv420p -c:a aac "$WORK/combined.mp4"

# 3. Loudnorm dua-pass. Pass 1 ukur, pass 2 terapkan dari hasil ukur.
MEASURED="$(ffmpeg -i "$WORK/combined.mp4" -af \
  "loudnorm=I=-14:TP=-1:LRA=11:print_format=json" -f null - 2>&1 \
  | python3 -c \
  "import json,sys,re; s=sys.stdin.read(); m=re.search(r'\{.*\}', s, re.S); d=json.loads(m.group(0)); print(d['input_i'], d['input_tp'], d['input_lra'], d['input_thresh'])")"
read -r MI MTP MLRA MTHRESH <<< "$MEASURED"

ffmpeg -v error -y -i "$WORK/combined.mp4" -af \
  "loudnorm=I=-14:TP=-1:LRA=11:measured_I=$MI:measured_TP=$MTP:measured_LRA=$MLRA:measured_thresh=$MTHRESH:offset=0.0:linear=true" \
  -c:v copy -c:a aac "$OUT"

# 4. Ukur ulang hasil akhir (input_i di sini = hasil ukur file output).
ffmpeg -i "$OUT" -af "loudnorm=I=-14:TP=-1:LRA=11:print_format=json" -f null - 2>&1 \
  | python3 -c \
  "import json,sys,re; s=sys.stdin.read(); m=re.search(r'\{.*\}', s, re.S); print(m.group(0))"
echo "OK: $OUT"
