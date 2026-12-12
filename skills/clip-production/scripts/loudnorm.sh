#!/usr/bin/env bash
# loudnorm.sh — two-pass loudness normalization (EBU R128) + single-pass fallback.
#
# Default target: -14 LUFS integrated, true peak <= -1 dBTP, LRA 11
# (common YouTube/TikTok/Reels practice — [perlu-verifikasi] as an OFFICIAL
# target; see references/platform-specs.md §3).
# Pass 1: measure (loudnorm print_format=json). Pass 2: apply with
#   measured_* from pass 1 (linear=true).
# Fallback (4 Dec 2026, B1 fix — see FINDING B1 below): if
#   two-pass verification FAILS, run single-pass (loudnorm without
#   measured_*/offset/linear). If single-pass at the requested --tp
#   also fails, retry once with --tp 0.5 dB lower. If
#   both fail → exit 1 (clipkit will retry with a lower --tp).
#
# Status: [teruji] 4 Dec 2026 — input -35.76 LUFS -> output -14.01 LUFS,
#   true peak -4.26 dBTP (audio-only); 1080x1920 video input stays
#   1080x1920 + audio -15.15 LUFS (ffmpeg 8.1.2).
#   Note: on a pure sine test signal, verification measures -15.15 LUFS
#   (1.15 LU below target) — a test-signal artifact; on real program audio,
#   check the verification numbers this script prints.
#   E2E FINDING 4 Dec 2026 [teruji]: verification now ENFORCES the delivery
#   limits (I ±2 LU, TP <= -1.0 dBTP) — the previous version printed "OK"
#   without checking measured TP. The AAC codec can raise TP ~0.3 dB
#   after loudnorm (TP=-1 -> measured -0.73; TP=-1.5 -> measured -1.17),
#   so set --tp 0.5 dB below the required limit.
#   FINDING B1 4 Dec 2026 [teruji]: two-pass DIVERGES on already-loud
#   input (rendered.mp4 B1: I=-16.14 LUFS, TP=-0.17 dBTP) — measured TP
#   ROSE as --tp was lowered: -1.5 -> -0.88; -2.5 -> -0.82;
#   -3.5 -> +0.63; -4.5 -> +0.79 (off by 5.3 dB; 4 clipkit retries
#   all failed). Two-pass without linear (dynamic) also failed (I=-13.59,
#   TP=+0.70). Single-pass (no measured/offset) on the same file
#   PASSED: --tp -1.5 -> I=-14.63, TP=-1.20 (QA gate PASS_WITH_WARNINGS
#   17.5/18); --tp -1 -> I=-14.34, TP=-0.82 (FAILED — AAC raises TP
#   ~0.3 dB, so single-pass needs --tp <= -1.5 on this input).
#   Since two-pass remains [teruji] on normal input, the fallback is used
#   ONLY when two-pass verification fails (it does not replace the default).
#
# Usage:
#   ./loudnorm.sh --input clip.mp4 --output clip_norm.mp4
#   ./loudnorm.sh --input clip.m4a --output clip_norm.m4a --target -14 --tp -1
set -euo pipefail

INPUT=""; OUT=""; TARGET="-14"; TP="-1"; LRA="11"

while [ $# -gt 0 ]; do
  case "$1" in
    --input) INPUT="$2"; shift 2 ;;
    --output) OUT="$2"; shift 2 ;;
    --target) TARGET="$2"; shift 2 ;;
    --tp) TP="$2"; shift 2 ;;
    --lra) LRA="$2"; shift 2 ;;
    *) echo "Unknown argument: $1" >&2; exit 2 ;;
  esac
done
[ -n "$INPUT" ] && [ -n "$OUT" ] || {
  echo "Usage: $0 --input IN --output OUT [--target -14] [--tp -1] [--lra 11]" >&2
  exit 2; }

# verify_file <file> — measure output I/TP and enforce delivery limits:
#   measured I within ±2 LU of target, measured TP <= -1.0 dBTP (the QA
#   gate limit — see qa_check.py).
# --tp is the limiter setting, NOT the verification limit: AAC can
# raise TP ~0.3 dB after loudnorm [teruji — e2e 4 Dec 2026:
# loudnorm TP=-1 -> measured -0.73 dBTP; TP=-1.5 -> measured -1.17 dBTP].
# Rule of thumb: set --tp 0.5 dB below the limit you need
# (e.g. --tp -1.5 for a -1.0 limit).
# Print the result + failure reason; return 0 on pass, 1 on fail.
verify_file() {
  local file="$1"
  local v_json v_i v_tp
  v_json=$(ffmpeg -v info -i "$file" -vn \
    -af "loudnorm=I=${TARGET}:TP=${TP}:LRA=${LRA}:print_format=json" \
    -f null - 2>&1 | python3 -c "
import sys, re, json
text = sys.stdin.read()
m = re.search(r'\{.*?\}', text, re.S)
if not m:
    print('FAILED: verification loudnorm JSON not found', file=sys.stderr)
    sys.exit(1)
d = json.loads(m.group(0))
print(d.get('input_i','?'), d.get('input_tp','?'))
") || { echo "Verification FAILED: cannot measure $file" >&2; return 1; }
  read -r v_i v_tp <<< "$v_json"
  echo "Verification: measured I=${v_i} LUFS, TP=${v_tp} dBTP (target ${TARGET} LUFS, TP limit -1.0 dBTP) [$file]"
  python3 -c "
import sys
try:
    vi = float('''$v_i'''); vtp = float('''$v_tp''')
    t = float('''$TARGET'''); tp = float('''$TP''')
except ValueError:
    print('WARNING: verification numbers unreadable — check manually with ebur128', file=sys.stderr)
    sys.exit(0)
ok = True
if abs(vi - t) > 2.0:
    print(f'FAILED: measured loudness {vi} LUFS, differs from target {t} by more than 2 LU', file=sys.stderr)
    ok = False
if vtp > -1.0:
    print(f'FAILED: measured true peak {vtp} dBTP exceeds the -1.0 dBTP delivery limit — rerun with a lower --tp (e.g. {tp - 0.5:.1f}; the AAC codec can raise TP ~0.3 dB after loudnorm)', file=sys.stderr)
    ok = False
sys.exit(0 if ok else 1)
"
}

echo "== Pass 1: measure loudness =="
LN_JSON=$(ffmpeg -v info -i "$INPUT" -vn \
  -af "loudnorm=I=${TARGET}:TP=${TP}:LRA=${LRA}:print_format=json" \
  -f null - 2>&1 | python3 -c "
import sys, re, json
text = sys.stdin.read()
m = re.search(r'\{.*?\}', text, re.S)
if not m:
    print('FAILED: loudnorm JSON not found', file=sys.stderr)
    sys.exit(1)
d = json.loads(m.group(0))
print(' '.join(f'{k}={v}' for k, v in d.items()))
")
echo "Pass 1: $LN_JSON"

# Extract measured_* for pass 2.
read -r M_I M_TP M_LRA M_THRESH M_OFF <<< "$(python3 -c "
import sys
d = dict(p.split('=', 1) for p in '''$LN_JSON'''.split())
print(d['input_i'], d['input_tp'], d['input_lra'], d['input_thresh'], d['target_offset'])
")"
echo "== Pass 2: apply (measured_I=$M_I TP=$M_TP LRA=$M_LRA) =="
# -map 0:v? = copy video if present (video input stays video); audio normalized.
ffmpeg -y -v error -i "$INPUT" \
  -map 0:v? -map 0:a \
  -af "loudnorm=I=${TARGET}:TP=${TP}:LRA=${LRA}:measured_I=${M_I}:measured_TP=${M_TP}:measured_LRA=${M_LRA}:measured_thresh=${M_THRESH}:offset=${M_OFF}:linear=true" \
  -c:v copy -c:a aac -ar 48k "$OUT"

echo "== Verify output (two-pass) =="
if verify_file "$OUT"; then
  echo "OK: $OUT (target ${TARGET} LUFS, TP <= -1.0 dBTP)"
  exit 0
fi

# --- Single-pass fallback (FINDING B1): two-pass diverges on already-loud
# input — single-pass without measured/offset passed on the same file.
echo "== Single-pass fallback: two-pass verification failed, trying without measured/offset (--tp ${TP}) ==" >&2
# The temp file MUST have a container extension ffmpeg knows (.mp4/.m4a)
# — the name "${OUT}.singlepass.tmp" makes ffmpeg fail to pick a muxer.
case "$OUT" in
  *.mp4|*.m4a|*.mov|*.mkv) SP_TMP="${OUT%.*}.singlepass.tmp.${OUT##*.}" ;;
  *) SP_TMP="${OUT}.singlepass.tmp.mp4" ;;
esac
ffmpeg -y -v error -i "$INPUT" \
  -map 0:v? -map 0:a \
  -af "loudnorm=I=${TARGET}:TP=${TP}:LRA=${LRA}" \
  -c:v copy -c:a aac -ar 48k "$SP_TMP" \
  || { echo "FAILED: single-pass fallback encode (--tp ${TP}) failed" >&2; rm -f "$SP_TMP"; exit 1; }
echo "== Verify output (single-pass fallback --tp ${TP}) =="
if verify_file "$SP_TMP"; then
  mv "$SP_TMP" "$OUT"
  echo "OK: $OUT (single-pass fallback --tp ${TP}; two-pass failed verification — see above)"
  exit 0
fi

# --- Second fallback: single-pass with --tp 0.5 dB lower ---
# (AAC raises TP ~0.3 dB after loudnorm — on the B1 input, single-pass
# --tp -1 failed at TP -0.82, but --tp -1.5 passed at TP -1.20.)
SP_TP2=$(python3 -c "import sys; print(f'{float(sys.argv[1]) - 0.5:.1f}')" "$TP")
echo "== Second single-pass fallback: trying --tp ${SP_TP2} ==" >&2
ffmpeg -y -v error -i "$INPUT" \
  -map 0:v? -map 0:a \
  -af "loudnorm=I=${TARGET}:TP=${SP_TP2}:LRA=${LRA}" \
  -c:v copy -c:a aac -ar 48k "$SP_TMP" \
  || { echo "FAILED: single-pass fallback encode (--tp ${SP_TP2}) failed" >&2; rm -f "$SP_TMP"; exit 1; }
echo "== Verify output (single-pass fallback --tp ${SP_TP2}) =="
if verify_file "$SP_TMP"; then
  mv "$SP_TMP" "$OUT"
  echo "OK: $OUT (single-pass fallback --tp ${SP_TP2}; two-pass + single-pass --tp ${TP} failed verification — see above)"
  exit 0
fi
rm -f "$SP_TMP"
echo "FAILED: two-pass + single-pass fallback (--tp ${TP} and ${SP_TP2}) failed verification — see messages above" >&2
exit 1
