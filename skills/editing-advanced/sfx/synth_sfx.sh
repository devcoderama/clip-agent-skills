#!/usr/bin/env bash
# synth_sfx.sh — sintesis SFX kit editing-advanced dengan ffmpeg (tanpa file eksternal).
#
# Menghasilkan 7 WAV 48 kHz mono di OUT_DIR (default ./kit):
#   whoosh, swoosh, pop, thump, riser, ding, error-sting
# Lima pertama = resep teknik-o.md [teruji 4 Des 2026, ffmpeg 8.1.2].
# ding + error-sting = resep baru, diuji skrip ini (lihat VERIFIKASI di bawah).
# Kualitas sintesis cukup untuk transisi; whoosh dengan sweep frekuensi
# beneran tetap butuh file SFX asli (bandpass/lowpass ffmpeg tidak
# menerima sweep frekuensi — `t` bukan variabel valid di opsi `f`).
#
# Pemakaian:
#   ./synth_sfx.sh [OUT_DIR]     # default: ./kit
#   ./synth_sfx.sh /tmp/sfx-kit
# Keluar 1 bila ada file yang gagal dibuat / durasi menyimpang >0.05 dtk.
set -euo pipefail

OUT_DIR="${1:-./kit}"
mkdir -p "$OUT_DIR"

# whoosh — noise + bandpass tetap + fade masuk/keluar (0,5 dtk) [teruji]
ffmpeg -y -v error -f lavfi -i "anoisesrc=color=white:duration=0.5" \
  -af "bandpass=f=1200:width_type=h:width=300,afade=t=in:st=0:d=0.08,afade=t=out:st=0.3:d=0.2,volume=0.4" \
  "$OUT_DIR/whoosh.wav"
# pop — burst sine pendek + fade keluar cepat (0,12 dtk) [teruji]
ffmpeg -y -v error -f lavfi -i "sine=frequency=700:duration=0.12" \
  -af "afade=t=out:st=0.04:d=0.08,volume=0.5" \
  "$OUT_DIR/pop.wav"
# swoosh — noise + bandpass rendah, lebih panjang + lembut (0,8 dtk) [teruji]
ffmpeg -y -v error -f lavfi -i "anoisesrc=color=white:duration=0.8" \
  -af "bandpass=f=900:width_type=h:width=400,afade=t=in:st=0:d=0.2,afade=t=out:st=0.5:d=0.3,volume=0.3" \
  "$OUT_DIR/swoosh.wav"
# thump — sine rendah 120 Hz + fade (0,25 dtk) [teruji]
ffmpeg -y -v error -f lavfi -i "sine=frequency=120:duration=0.25" \
  -af "afade=t=in:st=0:d=0.02,afade=t=out:st=0.12:d=0.13,volume=0.6" \
  "$OUT_DIR/thump.wav"
# riser — chirp naik 300 Hz -> ~2700 Hz via aevalsrc (0,6 dtk) [teruji]
ffmpeg -y -v error -f lavfi -i "aevalsrc=sin(2*PI*(300*t+2000*t*t)):s=48000:d=0.6" \
  -af "afade=t=in:st=0:d=0.1,afade=t=out:st=0.35:d=0.25,volume=0.35" \
  "$OUT_DIR/riser.wav"
# ding — sine 1320 Hz + fade keluar (0,3 dtk); untuk angka/fakta baru
ffmpeg -y -v error -f lavfi -i "sine=frequency=1320:duration=0.3" \
  -af "afade=t=in:st=0:d=0.01,afade=t=out:st=0.1:d=0.2,volume=0.45" \
  "$OUT_DIR/ding.wav"
# error-sting — dua nada disonan (220 Hz + 233 Hz, ~semitone) + fade (0,35 dtk);
# bunyi "salah" untuk momen seram/ejekan (teknik (p))
ffmpeg -y -v error -f lavfi -i "aevalsrc=sin(2*PI*220*t)+0.8*sin(2*PI*233*t):s=48000:d=0.35" \
  -af "afade=t=in:st=0:d=0.01,afade=t=out:st=0.12:d=0.23,volume=0.5" \
  "$OUT_DIR/error-sting.wav"

# VERIFIKASI: tiap file harus ada + durasi sesuai (±0.05 dtk) + peak < 0 dB.
declare -A EXPECTED=( [whoosh]=0.5 [pop]=0.12 [swoosh]=0.8 [thump]=0.25 [riser]=0.6 [ding]=0.3 [error-sting]=0.35 )
fail=0
for name in "${!EXPECTED[@]}"; do
  f="$OUT_DIR/$name.wav"
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  peak=$(ffmpeg -v info -i "$f" -af volumedetect -f null - 2>&1 | grep -o "max_volume: [^ ]*" | awk '{print $2}')
  ok=$(python3 -c "print(abs(float('$dur') - float('${EXPECTED[$name]}')) <= 0.05 and float('$peak') < 0)")
  printf "%-11s dur=%s (harap %s)  max_volume=%s dB  %s\n" "$name" "$dur" "${EXPECTED[$name]}" "$peak" "$([ "$ok" = "True" ] && echo LULUS || echo GAGAL)"
  [ "$ok" = "True" ] || fail=1
done
[ "$fail" = 0 ] && echo "SFX kit lengkap: $OUT_DIR" || { echo "SFX kit GAGAL verifikasi"; exit 1; }
