# Loudnorm Notes — dua-pass, fallback, dan tangga --tp

> Ringkasan perilaku `clip-production/scripts/loudnorm.sh` (repo
> clip-agent-skills, v3.0.0) + temuan teruji 4 Des 2026. Target kerja
> repo: **-14 LUFS integrated, true peak <= -1 dBTP, LRA 11** — ini
> target kerja praktik umum (YouTube "preferred loudness"), BUKAN spek
> resmi TikTok/IG (tidak ada spek publik). Batas verifikasi yang
> ditegakkan script: I terukur dalam **±2 LU** dari target, TP terukur
> **<= -1,0 dBTP**.

## 1. Alur normal — two-pass

1. **Pass 1 ukur:** `loudnorm` dengan `print_format=json`, tanpa
   `measured_*` — ambil `input_i`, `input_tp`, `input_lra`,
   `input_thresh`, `target_offset`.
2. **Pass 2 terapkan:** `loudnorm` yang sama + `measured_I`,
   `measured_TP`, `measured_LRA`, `measured_thresh`, `offset`,
   `linear=true`. Video disalin (`-c:v copy`), audio di-encode AAC.
3. **Verifikasi:** ukur ulang output; lolos hanya bila I ±2 LU dan
   TP <= -1,0 dBTP. Versi lama hanya mencetak "OK" tanpa memeriksa TP
   — jangan pakai cara itu.

## 2. AAC menaikkan true peak ~0,3 dB

`[teruji]` e2e 4 Des 2026: loudnorm `--tp -1` -> TP terukur -0,73 dBTP;
`--tp -1,5` -> TP terukur -1,17 dBTP. Aturan praktis: **set `--tp`
0,5 dB di bawah batas yang dibutuhkan** (mis. `--tp -1,5` untuk
batas -1,0 dBTP). `--tp` adalah setelan limiter, BUKAN batas
verifikasi.

## 3. Temuan B1 — two-pass DIVERGEN pada input yang sudah keras

`[teruji]` 4 Des 2026, file `rendered.mp4` B1: input I=-16,14 LUFS,
TP=-0,17 dBTP. TP terukur NAIK saat `--tp` diturunkan:

| --tp two-pass | TP terukur |
|---|---|
| -1,5 | -0,88 |
| -2,5 | -0,82 |
| -3,5 | +0,63 |
| -4,5 | +0,79 (meleset 5,3 dB) |

Empat retry gagal semua. Two-pass tanpa `linear` (dynamic) juga
gagal (I=-13,59, TP=+0,70).

## 4. Fallback single-pass — dan kenapa tidak monotonik

Pada file B1 yang sama, single-pass (tanpa `measured_*`/`offset`)
**lulus**: `--tp -1,5` -> I=-14,63, TP=-1,20. Tapi `--tp -1`
**gagal**: I=-14,34, TP=-0,82 — jadi single-pass TIDAK monotonik
terhadap `--tp`: menurunkan `--tp` tidak selalu menurunkan TP
terukur. Karena itu tangga fallback yang andal adalah:

1. Two-pass pada `--tp` yang diminta.
2. Bila verifikasi gagal -> single-pass pada `--tp` yang sama.
3. Bila masih gagal -> single-pass sekali lagi pada `--tp - 0,5 dB`.
4. Bila ketiganya gagal -> exit 1; panggil ulang dengan `--tp` lebih
   rendah (jangan retry tanpa batas).

Fallback dipakai HANYA bila verifikasi two-pass gagal — two-pass
tetap default karena `[teruji]` pada input normal (input -35,76 LUFS
-> output -14,01 LUFS, TP -4,26 dBTP, audio-only).

## 5. Perangkap nama file temp

Nama temp fallback HARUS punya ekstensi container yang dikenal
ffmpeg: `${OUT%.*}.singlepass.tmp.${OUT##*.}`. Nama
`${OUT}.singlepass.tmp` (tanpa ekstensi) membuat ffmpeg gagal memilih
muxer. `[teruji]` — perbaikan dari kegagalan nyata.

## 6. Artefak sinyal uji

Pada sinyal uji sine murni, verifikasi mengukur -15,15 LUFS (1,15 LU
di bawah target) — artefak sinyal uji, bukan kesalahan script. Pada
audio program nyata, baca angka verifikasi yang dicetak script.
