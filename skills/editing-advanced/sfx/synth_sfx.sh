#!/usr/bin/env bash
# synth_sfx.sh — synthesize the editing-advanced SFX kit with ffmpeg (no external files).
#
# Produces 7 mono 48 kHz WAVs in OUT_DIR (default ./kit):
#   whoosh, swoosh, pop, thump, riser, ding, error-sting
# The first five = teknik-o.md recipes [tested 4 Dec 2026, ffmpeg 8.1.2].
# ding + error-sting = new recipes, tested by this script (see VERIFICATION below).
# Synthesis quality is enough for transitions; a whoosh with a real frequency
# sweep still needs a real SFX file (ffmpeg bandpass/lowpass do not
# accept a frequency sweep — `t` is not a valid variable in the `f` option).
#
# Usage:
#   ./synth_sfx.sh [OUT_DIR]     # default: ./kit
#   ./synth_sfx.sh /tmp/sfx-kit
# Exits 1 if any file fails to render / duration deviates by >0.05 s.
set -euo pipefail

OUT_DIR="${1:-./kit}"
mkdir -p "$OUT_DIR"

# whoosh — noise + fixed bandpass + fade in/out (0,5 s) [tested]
ffmpeg -y -v error -f lavfi -i "anoisesrc=color=white:duration=0.5" \
  -af "bandpass=f=1200:width_type=h:width=300,afade=t=in:st=0:d=0.08,afade=t=out:st=0.3:d=0.2,volume=0.4" \
  "$OUT_DIR/whoosh.wav"
# pop — short sine burst + fast fade-out (0,12 s) [tested]
ffmpeg -y -v error -f lavfi -i "sine=frequency=700:duration=0.12" \
  -af "afade=t=out:st=0.04:d=0.08,volume=0.5" \
  "$OUT_DIR/pop.wav"
# swoosh — noise + low bandpass, longer + softer (0,8 s) [tested]
ffmpeg -y -v error -f lavfi -i "anoisesrc=color=white:duration=0.8" \
  -af "bandpass=f=900:width_type=h:width=400,afade=t=in:st=0:d=0.2,afade=t=out:st=0.5:d=0.3,volume=0.3" \
  "$OUT_DIR/swoosh.wav"
# thump — low 120 Hz sine + fade (0,25 s) [tested]
ffmpeg -y -v error -f lavfi -i "sine=frequency=120:duration=0.25" \
  -af "afade=t=in:st=0:d=0.02,afade=t=out:st=0.12:d=0.13,volume=0.6" \
  "$OUT_DIR/thump.wav"
# riser — rising chirp 300 Hz -> ~2700 Hz via aevalsrc (0,6 s) [tested]
ffmpeg -y -v error -f lavfi -i "aevalsrc=sin(2*PI*(300*t+2000*t*t)):s=48000:d=0.6" \
  -af "afade=t=in:st=0:d=0.1,afade=t=out:st=0.35:d=0.25,volume=0.35" \
  "$OUT_DIR/riser.wav"
# ding — 1320 Hz sine + fade-out (0,3 s); for new numbers/facts
ffmpeg -y -v error -f lavfi -i "sine=frequency=1320:duration=0.3" \
  -af "afade=t=in:st=0:d=0.01,afade=t=out:st=0.1:d=0.2,volume=0.45" \
  "$OUT_DIR/ding.wav"
# error-sting — two dissonant tones (220 Hz + 233 Hz, ~semitone) + fade (0,35 s);
# "wrong" sound for scary/mockery moments (technique (p))
ffmpeg -y -v error -f lavfi -i "aevalsrc=sin(2*PI*220*t)+0.8*sin(2*PI*233*t):s=48000:d=0.35" \
  -af "afade=t=in:st=0:d=0.01,afade=t=out:st=0.12:d=0.23,volume=0.5" \
  "$OUT_DIR/error-sting.wav"

# VERIFICATION: each file must exist + duration must match (±0.05 s) + peak < 0 dB.
declare -A EXPECTED=( [whoosh]=0.5 [pop]=0.12 [swoosh]=0.8 [thump]=0.25 [riser]=0.6 [ding]=0.3 [error-sting]=0.35 )
fail=0
for name in "${!EXPECTED[@]}"; do
  f="$OUT_DIR/$name.wav"
  dur=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  peak=$(ffmpeg -v info -i "$f" -af volumedetect -f null - 2>&1 | grep -o "max_volume: [^ ]*" | awk '{print $2}')
  ok=$(python3 -c "print(abs(float('$dur') - float('${EXPECTED[$name]}')) <= 0.05 and float('$peak') < 0)")
  printf "%-11s dur=%s (expected %s)  max_volume=%s dB  %s\n" "$name" "$dur" "${EXPECTED[$name]}" "$peak" "$([ "$ok" = "True" ] && echo PASS || echo FAIL)"
  [ "$ok" = "True" ] || fail=1
done
[ "$fail" = 0 ] && echo "SFX kit complete: $OUT_DIR" || { echo "SFX kit FAILED verification"; exit 1; }
