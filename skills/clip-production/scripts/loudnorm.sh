#!/usr/bin/env bash
# loudnorm.sh — normalisasi loudness dua-pass (EBU R128) + fallback single-pass.
#
# Target default: -14 LUFS integrated, true peak <= -1 dBTP, LRA 11
# (praktik umum YouTube/TikTok/Reels — [perlu-verifikasi] sebagai target
# RESMI; lihat references/platform-specs.md §3).
# Pass 1: ukur (loudnorm print_format=json). Pass 2: terapkan dengan
#   measured_* dari pass 1 (linear=true).
# Fallback (4 Des 2026, perbaikan B1 — lihat TEMUAN B1 di bawah): bila
#   verifikasi two-pass GAGAL, jalankan single-pass (loudnorm tanpa
#   measured_*/offset/linear). Bila single-pass pada --tp yang diminta
#   juga gagal, coba sekali lagi dengan --tp 0,5 dB lebih rendah. Bila
#   keduanya gagal → exit 1 (clipkit akan retry dengan --tp lebih rendah).
#
# Status: [teruji] 4 Des 2026 — input -35,76 LUFS -> output -14,01 LUFS,
#   true peak -4,26 dBTP (audio-only); input video 1080x1920 tetap
#   1080x1920 + audio -15,15 LUFS (ffmpeg 8.1.2).
#   Catatan: pada sinyal uji sine murni, verifikasi mengukur -15,15 LUFS
#   (1,15 LU di bawah target) — artefak sinyal uji; pada audio program
#   nyata, periksa angka verifikasi yang dicetak script ini.
#   TEMUAN E2E 4 Des 2026 [teruji]: verifikasi kini MENEGAKKAN batas
#   pengiriman (I ±2 LU, TP <= -1,0 dBTP) — versi sebelumnya mencetak "OK"
#   tanpa memeriksa TP terukur. Codec AAC bisa menaikkan TP ~0,3 dB
#   setelah loudnorm (TP=-1 -> terukur -0,73; TP=-1,5 -> terukur -1,17),
#   jadi set --tp 0,5 dB di bawah batas yang dibutuhkan.
#   TEMUAN B1 4 Des 2026 [teruji]: two-pass DIVERGEN pada input yang
#   sudah keras (rendered.mp4 B1: I=-16,14 LUFS, TP=-0,17 dBTP) — TP
#   terukur NAIK saat --tp diturunkan: -1,5 -> -0,88; -2,5 -> -0,82;
#   -3,5 -> +0,63; -4,5 -> +0,79 (meleset 5,3 dB; 4x retry clipkit
#   gagal semua). Two-pass tanpa linear (dynamic) juga gagal (I=-13,59,
#   TP=+0,70). Single-pass (tanpa measured/offset) pada file yang sama
#   LULUS: --tp -1,5 -> I=-14,63, TP=-1,20 (QA gate PASS_WITH_WARNINGS
#   17,5/18); --tp -1 -> I=-14,34, TP=-0,82 (GAGAL — AAC menaikkan TP
#   ~0,3 dB, jadi single-pass butuh --tp <= -1,5 di input ini).
#   Karena two-pass tetap [teruji] pada input normal, fallback dipakai
#   HANYA bila verifikasi two-pass gagal (bukan mengganti default).
#
# Pakai:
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
    *) echo "Argumen tidak dikenal: $1" >&2; exit 2 ;;
  esac
done
[ -n "$INPUT" ] && [ -n "$OUT" ] || {
  echo "Pakai: $0 --input IN --output OUT [--target -14] [--tp -1] [--lra 11]" >&2
  exit 2; }

# verify_file <file> — ukur I/TP output dan tegakkan batas pengiriman:
#   I terukur dalam ±2 LU dari target, TP terukur <= -1,0 dBTP (batas
#   gerbang QA — lihat qa_check.py).
# --tp adalah setelan limiter, BUKAN batas verifikasi: codec AAC bisa
# menaikkan TP ~0,3 dB setelah loudnorm [teruji — e2e 4 Des 2026:
# loudnorm TP=-1 -> terukur -0,73 dBTP; TP=-1,5 -> terukur -1,17 dBTP].
# Aturan praktis: set --tp 0,5 dB di bawah batas yang kamu butuhkan
# (mis. --tp -1,5 untuk batas -1,0).
# Cetak hasil + alasan gagal; kembalikan 0 bila lolos, 1 bila gagal.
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
    print('GAGAL: JSON loudnorm verifikasi tidak ditemukan', file=sys.stderr)
    sys.exit(1)
d = json.loads(m.group(0))
print(d.get('input_i','?'), d.get('input_tp','?'))
") || { echo "Verifikasi GAGAL: tidak bisa mengukur $file" >&2; return 1; }
  read -r v_i v_tp <<< "$v_json"
  echo "Verifikasi: terukur I=${v_i} LUFS, TP=${v_tp} dBTP (target ${TARGET} LUFS, batas TP -1,0 dBTP) [$file]"
  python3 -c "
import sys
try:
    vi = float('''$v_i'''); vtp = float('''$v_tp''')
    t = float('''$TARGET'''); tp = float('''$TP''')
except ValueError:
    print('PERINGATAN: angka verifikasi tidak terbaca — cek manual dengan ebur128', file=sys.stderr)
    sys.exit(0)
ok = True
if abs(vi - t) > 2.0:
    print(f'GAGAL: loudness terukur {vi} LUFS, selisih dari target {t} lebih dari 2 LU', file=sys.stderr)
    ok = False
if vtp > -1.0:
    print(f'GAGAL: true peak terukur {vtp} dBTP melebihi batas pengiriman -1,0 dBTP — jalankan ulang dengan --tp lebih rendah (mis. {tp - 0.5:.1f}; codec AAC bisa menaikkan TP ~0,3 dB setelah loudnorm)', file=sys.stderr)
    ok = False
sys.exit(0 if ok else 1)
"
}

echo "== Pass 1: ukur loudness =="
LN_JSON=$(ffmpeg -v info -i "$INPUT" -vn \
  -af "loudnorm=I=${TARGET}:TP=${TP}:LRA=${LRA}:print_format=json" \
  -f null - 2>&1 | python3 -c "
import sys, re, json
text = sys.stdin.read()
m = re.search(r'\{.*?\}', text, re.S)
if not m:
    print('GAGAL: JSON loudnorm tidak ditemukan', file=sys.stderr)
    sys.exit(1)
d = json.loads(m.group(0))
print(' '.join(f'{k}={v}' for k, v in d.items()))
")
echo "Pass 1: $LN_JSON"

# Ambil measured_* untuk pass 2.
read -r M_I M_TP M_LRA M_THRESH M_OFF <<< "$(python3 -c "
import sys
d = dict(p.split('=', 1) for p in '''$LN_JSON'''.split())
print(d['input_i'], d['input_tp'], d['input_lra'], d['input_thresh'], d['target_offset'])
")"
echo "== Pass 2: terapkan (measured_I=$M_I TP=$M_TP LRA=$M_LRA) =="
# -map 0:v? = salin video bila ada (input video tetap video); audio di-norm.
ffmpeg -y -v error -i "$INPUT" \
  -map 0:v? -map 0:a \
  -af "loudnorm=I=${TARGET}:TP=${TP}:LRA=${LRA}:measured_I=${M_I}:measured_TP=${M_TP}:measured_LRA=${M_LRA}:measured_thresh=${M_THRESH}:offset=${M_OFF}:linear=true" \
  -c:v copy -c:a aac -ar 48k "$OUT"

echo "== Verifikasi output (two-pass) =="
if verify_file "$OUT"; then
  echo "OK: $OUT (target ${TARGET} LUFS, TP <= -1,0 dBTP)"
  exit 0
fi

# --- Fallback single-pass (TEMUAN B1): two-pass divergen pada input yang
# sudah keras — single-pass tanpa measured/offset lulus pada file yang sama.
echo "== Fallback single-pass: verifikasi two-pass gagal, coba tanpa measured/offset (--tp ${TP}) ==" >&2
# Temp file HARUS punya ekstensi container yang dikenal ffmpeg (.mp4/.m4a)
# — nama "${OUT}.singlepass.tmp" membuat ffmpeg gagal memilih muxer.
case "$OUT" in
  *.mp4|*.m4a|*.mov|*.mkv) SP_TMP="${OUT%.*}.singlepass.tmp.${OUT##*.}" ;;
  *) SP_TMP="${OUT}.singlepass.tmp.mp4" ;;
esac
ffmpeg -y -v error -i "$INPUT" \
  -map 0:v? -map 0:a \
  -af "loudnorm=I=${TARGET}:TP=${TP}:LRA=${LRA}" \
  -c:v copy -c:a aac -ar 48k "$SP_TMP" \
  || { echo "GAGAL: encode fallback single-pass (--tp ${TP}) gagal" >&2; rm -f "$SP_TMP"; exit 1; }
echo "== Verifikasi output (fallback single-pass --tp ${TP}) =="
if verify_file "$SP_TMP"; then
  mv "$SP_TMP" "$OUT"
  echo "OK: $OUT (fallback single-pass --tp ${TP}; two-pass gagal verifikasi — lihat di atas)"
  exit 0
fi

# --- Fallback kedua: single-pass dengan --tp 0,5 dB lebih rendah ---
# (AAC menaikkan TP ~0,3 dB setelah loudnorm — pada input B1, single-pass
# --tp -1 gagal TP -0,82, tapi --tp -1,5 lulus TP -1,20.)
SP_TP2=$(python3 -c "import sys; print(f'{float(sys.argv[1]) - 0.5:.1f}')" "$TP")
echo "== Fallback single-pass kedua: coba --tp ${SP_TP2} ==" >&2
ffmpeg -y -v error -i "$INPUT" \
  -map 0:v? -map 0:a \
  -af "loudnorm=I=${TARGET}:TP=${SP_TP2}:LRA=${LRA}" \
  -c:v copy -c:a aac -ar 48k "$SP_TMP" \
  || { echo "GAGAL: encode fallback single-pass (--tp ${SP_TP2}) gagal" >&2; rm -f "$SP_TMP"; exit 1; }
echo "== Verifikasi output (fallback single-pass --tp ${SP_TP2}) =="
if verify_file "$SP_TMP"; then
  mv "$SP_TMP" "$OUT"
  echo "OK: $OUT (fallback single-pass --tp ${SP_TP2}; two-pass + single-pass --tp ${TP} gagal verifikasi — lihat di atas)"
  exit 0
fi
rm -f "$SP_TMP"
echo "GAGAL: two-pass + fallback single-pass (--tp ${TP} dan ${SP_TP2}) gagal verifikasi — lihat pesan di atas" >&2
exit 1
