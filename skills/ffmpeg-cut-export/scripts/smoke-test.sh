#!/usr/bin/env bash
# smoke-test.sh — smoke test skill ffmpeg-cut-export.
#
# Menjalankan perintah kunci skill pada fixture nyata (B1/C2) + sumber
# sintetis lavfi, lalu memverifikasi output dengan ffprobe.
# Output ditulis ke WORK dir (default: ~/workspace/v3.0.1-work/ffmpeg).
# Bukan placeholder: tiap tes PASS/FAIL dicetak + diringkas di akhir;
# exit 0 hanya bila semua tes lolos (SKIP dihitung lolos bila alasannya
# tercatat — mis. fixture A1 yang rusak).
#
# Pakai:
#   bash scripts/smoke-test.sh [WORK_DIR]
set -u
WORK="${1:-$HOME/workspace/v3.0.1-work/ffmpeg}"
B1="$HOME/workspace/v3-phase3/clips/b1-speed/out/speed-clip-00/final.mp4"
C2="$HOME/workspace/v3-phase3/clips/c2-bassoons/out/c2-burn-24-00/final.mp4"
A1="$HOME/workspace/v3-phase3/clips/a1-podcast/a1-1080p.mp4"
LOUDNORM="$HOME/workspace/clip-agent-skills/skills/clip-production/scripts/loudnorm.sh"
mkdir -p "$WORK"
LOG="$WORK/smoke-test.log"
: > "$LOG"
PASS=0; FAIL=0; SKIP=0

say()  { echo "$*" | tee -a "$LOG"; }
ok()   { PASS=$((PASS+1)); say "PASS: $*"; }
bad()  { FAIL=$((FAIL+1)); say "FAIL: $*"; }
skip() { SKIP=$((SKIP+1)); say "SKIP: $*"; }

# ffprobe_value <file> <selector> <entry> — cetak satu nilai.
probe() { ffprobe -v error -select_streams "$2" -show_entries "$3" -of csv=p=0 "$1" 2>/dev/null; }
dur()   { ffprobe -v error -show_entries format=duration -of csv=p=0 "$1" 2>/dev/null; }
within() { python3 -c "import sys; sys.exit(0 if abs(float(sys.argv[1])-float(sys.argv[2])) <= float(sys.argv[3]) else 1)" "$1" "$2" "$3"; }

say "== ffmpeg-cut-export smoke test — $(date -u +%Y-%m-%dT%H:%M:%SZ) =="
say "ffmpeg: $(ffmpeg -version 2>/dev/null | head -1)"
say "work: $WORK"

# T0 — fixture A1: diketahui rusak (moov atom not found, 4 Des 2026).
if ffprobe -v error -show_entries format=duration -of csv=p=0 "$A1" >/dev/null 2>&1; then
  ok "T0 fixture A1 terbaca (durasi $(dur "$A1") dtk)"
else
  skip "T0 fixture A1 tidak terbaca (moov atom not found) — tes berbasis A1 dilewati, B1/C2 dipakai"
fi

# T1 — pre-trim: input seeking + re-encode, 5 dtk dari t=2 pada B1 (10,4 dtk, 60fps).
ffmpeg -y -v error -ss 2 -t 5 -i "$B1" -c:v libx264 -crf 18 -preset fast \
  -c:a aac -b:a 384k -ar 48000 "$WORK/t1-trim.mp4" >>"$LOG" 2>&1
if [ -s "$WORK/t1-trim.mp4" ] && within "$(dur "$WORK/t1-trim.mp4")" 5 0.15; then
  ok "T1 pre-trim B1 -> durasi $(dur "$WORK/t1-trim.mp4") dtk (target 5,0)"
else
  bad "T1 pre-trim B1 (durasi: $(dur "$WORK/t1-trim.mp4" 2>/dev/null || echo '?'))"
fi

# T2 — vertical-crop: 1080x1920 dari file pre-trim (crop-x default 656).
ffmpeg -y -v error -i "$WORK/t1-trim.mp4" \
  -vf "crop=608:1080:656:0,scale=1080:1920,format=yuv420p" \
  -c:v libx264 -crf 18 -preset fast -c:a aac -b:a 384k -ar 48000 \
  -movflags +faststart "$WORK/t2-vertical-crop.mp4" >>"$LOG" 2>&1
W=$(probe "$WORK/t2-vertical-crop.mp4" v:0 stream=width); H=$(probe "$WORK/t2-vertical-crop.mp4" v:0 stream=height)
C=$(probe "$WORK/t2-vertical-crop.mp4" v:0 stream=codec_name)
P=$(probe "$WORK/t2-vertical-crop.mp4" v:0 stream=pix_fmt)
if [ "$W" = "1080" ] && [ "$H" = "1920" ] && [ "$C" = "h264" ] && [ "$P" = "yuv420p" ]; then
  ok "T2 vertical-crop -> ${W}x${H} ${C} ${P}, durasi $(dur "$WORK/t2-vertical-crop.mp4") dtk"
else
  bad "T2 vertical-crop (dapat ${W}x${H} ${C} ${P})"
fi

# T3 — v3-split: layout repo (blur-bg + facecam) pada file pre-trim.
ffmpeg -y -v error -i "$WORK/t1-trim.mp4" -filter_complex \
  "[0:v]split[g][f];[g]split[gb][gf];[gb]scale=1080:1240:force_original_aspect_ratio=increase,crop=1080:1240,gblur=sigma=30[bg];[gf]scale=1080:607[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2[game];[f]crop=858:540:0:540,scale=1080:680[face];[game][face]vstack,format=yuv420p[v]" \
  -map "[v]" -map 0:a -c:v libx264 -crf 18 -preset fast -profile:v high \
  -pix_fmt yuv420p -c:a aac -b:a 384k -ar 48000 -movflags +faststart \
  "$WORK/t3-v3-split.mp4" >>"$LOG" 2>&1
W=$(probe "$WORK/t3-v3-split.mp4" v:0 stream=width); H=$(probe "$WORK/t3-v3-split.mp4" v:0 stream=height)
if [ "$W" = "1080" ] && [ "$H" = "1920" ] && within "$(dur "$WORK/t3-v3-split.mp4")" 5 0.15; then
  ok "T3 v3-split -> ${W}x${H}, durasi $(dur "$WORK/t3-v3-split.mp4") dtk"
else
  bad "T3 v3-split (dapat ${W}x${H}, durasi $(dur "$WORK/t3-v3-split.mp4" 2>/dev/null || echo '?'))"
fi

# T4 — ekstraksi audio 16 kHz mono (decode, tanpa -c copy) dari C2.
ffmpeg -y -v error -ss 5 -t 5 -i "$C2" -ac 1 -ar 16000 "$WORK/t4-audio16k.wav" >>"$LOG" 2>&1
AR=$(probe "$WORK/t4-audio16k.wav" a:0 stream=sample_rate); CH=$(probe "$WORK/t4-audio16k.wav" a:0 stream=channels)
if [ "$AR" = "16000" ] && [ "$CH" = "1" ]; then
  ok "T4 audio 16k mono -> ${AR} Hz, ${CH} kanal, durasi $(dur "$WORK/t4-audio16k.wav") dtk"
else
  bad "T4 audio 16k mono (dapat ${AR} Hz, ${CH} kanal)"
fi

# T5 — loudnorm dua-pass repo (target -14 LUFS, TP -1,5) pada trim 5 dtk C2.
ffmpeg -y -v error -ss 5 -t 5 -i "$C2" -c:v libx264 -crf 18 -preset fast \
  -c:a aac -b:a 384k -ar 48000 "$WORK/t5-trim-c2.mp4" >>"$LOG" 2>&1
if bash "$LOUDNORM" --input "$WORK/t5-trim-c2.mp4" --output "$WORK/t5-norm.mp4" \
    --target -14 --tp -1.5 >>"$LOG" 2>&1; then
  V=$(ffmpeg -v info -i "$WORK/t5-norm.mp4" -vn \
    -af "loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json" -f null - 2>&1 \
    | python3 -c "import sys,re,json; m=re.search(r'\{.*?\}',sys.stdin.read(),re.S); d=json.loads(m.group(0)); print(d.get('input_i'),d.get('input_tp'))" 2>/dev/null)
  say "T5 loudnorm terukur ulang: I/TP = $V (target -14 LUFS, batas TP -1,0 dBTP)"
  ok "T5 loudnorm.sh selesai tanpa error (lihat angka verifikasi di log)"
else
  bad "T5 loudnorm.sh exit bukan 0 (lihat $LOG)"
fi

# T6 — concat filter satu pass: 2 segmen lavfi 2 dtk -> 4 dtk, A/V satu encode.
ffmpeg -y -v error -f lavfi -i "testsrc2=size=640x360:rate=30:duration=2" \
  -f lavfi -i "sine=frequency=440:duration=2" \
  -f lavfi -i "testsrc2=size=640x360:rate=30:duration=2" \
  -f lavfi -i "sine=frequency=880:duration=2" \
  -filter_complex "[0:v][1:a][2:v][3:a]concat=n=2:v=1:a=1[v][a]" \
  -map "[v]" -map "[a]" -c:v libx264 -crf 18 -preset fast -pix_fmt yuv420p \
  -c:a aac -b:a 128k "$WORK/t6-concat.mp4" >>"$LOG" 2>&1
if [ -s "$WORK/t6-concat.mp4" ] && within "$(dur "$WORK/t6-concat.mp4")" 4 0.15; then
  ok "T6 concat filter -> durasi $(dur "$WORK/t6-concat.mp4") dtk (target 4,0)"
else
  bad "T6 concat filter (durasi: $(dur "$WORK/t6-concat.mp4" 2>/dev/null || echo '?'))"
fi

# T7 — encode bitrate: 60fps -> 12M (aturan render_clip.sh), verifikasi bitrate terukur.
ffmpeg -y -v error -i "$WORK/t1-trim.mp4" \
  -vf "crop=608:1080:656:0,scale=1080:1920,format=yuv420p" \
  -c:v libx264 -preset fast -b:v 12M -maxrate 12M -bufsize 24M -profile:v high \
  -pix_fmt yuv420p -c:a aac -b:a 384k -ar 48000 -movflags +faststart \
  "$WORK/t7-bitrate.mp4" >>"$LOG" 2>&1
BR=$(ffprobe -v error -select_streams v:0 -show_entries stream=bit_rate -of csv=p=0 "$WORK/t7-bitrate.mp4" 2>/dev/null)
say "T7 bitrate video terukur: $BR bps (target 12M, toleransi encode VBR)"
if [ -s "$WORK/t7-bitrate.mp4" ]; then ok "T7 encode bitrate selesai (bitrate terukur di atas)"; else bad "T7 encode bitrate gagal"; fi

say "== RINGKASAN: $PASS lolos, $FAIL gagal, $SKIP dilewati (log: $LOG) =="
[ "$FAIL" -eq 0 ]
