# Transisi — SFX Kit (Sintesis + Mixing)

> Dipecah dari `transitions.md` (12 Des 2026, file induk kepanjangan).
> Isi tidak diubah; nomor § sama seperti di file induk.

## SFX kit — sintesis + mixing

### Sintesis SFX dengan ffmpeg (bisa dibuat ulang, tanpa file eksternal)

`status: teruji` `[teruji]` — semua file di bawah dibuat dan diukur
4 Des 2026 (`volumedetect`: mean/max dB). Sumber SFX bebas lisensi
tetap boleh dipakai (YouTube Audio Library, Pixabay, Freesound — cek
lisensi per file); sintesis di sini untuk saat tidak ada file SFX.

```bash
# Riser (whoosh naik, 0,5 dtk) — sweep sine 300 -> 2300 Hz
ffmpeg -y -v error -f lavfi -i "aevalsrc=sin(2*PI*(300+2000*t)*t):d=0.5" \
  -af "volume=0.5,afade=t=in:st=0:d=0.4,afade=t=out:st=0.35:d=0.15" riser.wav
# Terukur: durasi 0,500 dtk, mean -14,7 dB, max -7,2 dB
```

status: teruji `[teruji]`
```bash
# Whoosh (0,3 dtk) — white noise + bandpass + fade in/out
ffmpeg -y -v error -f lavfi -i "anoisesrc=color=white:d=0.3" \
  -af "bandpass=f=1000:width_type=h:width=4,volume=8.0,afade=t=in:st=0:d=0.12,afade=t=out:st=0.18:d=0.12" whoosh.wav
# Terukur: durasi 0,300 dtk, mean -24,9 dB, max -16,2 dB
# PERINGATAN: whoosh SANGAT sensitif terhadap gain — versi volume=0.6
# terukur max -42,4 dB (nyaris tak terdengar). Selalu cek volumedetect
# dan naikkan volume= bila max < -20 dB.
```

status: teruji `[teruji]`
```bash
# Hit / thump (0,3 dtk) — sine 90 Hz decay cepat
ffmpeg -y -v error -f lavfi -i "sine=frequency=90:duration=0.3" \
  -af "volume=0.9,afade=t=out:st=0:d=0.3" hit.wav
# Terukur: durasi 0,300 dtk, mean -26,8 dB, max -19,1 dB
```

status: teruji `[teruji]`
```bash
# Pop (0,08 dtk) — sine 800 Hz sangat pendek
ffmpeg -y -v error -f lavfi -i "sine=frequency=800:duration=0.08" \
  -af "volume=0.7,afade=t=out:st=0:d=0.08" pop.wav
# Terukur: durasi 0,080 dtk, mean -28,9 dB, max -21,2 dB
```

| Transisi | SFX | File sintesis | Durasi |
|---|---|---|---|
| Whip pan / slide | Whoosh | `whoosh.wav` | 0,2–0,3 dtk |
| Zoom punch-in | Whoosh naik / riser pendek | `riser.wav` | 0,2 dtk |
| Flash | Hit / impact | `hit.wav` | 0,1 dtk |
| Dip to black | Suara turun / low thud | `hit.wav` (volume lebih kecil) | 0,3 dtk |
| Speed ramp | Riser + hit di titik slow-mo | `riser.wav` + `hit.wav` | 0,5 dtk |
| Glitch | Glitch zap | `pop.wav` | 0,15 dtk |

### Mixing: SFX di bawah dialog (ducking) + cek clipping

**Resep utama — volume envelope (deterministis)** `status: teruji`
`[teruji]`. SFX ditaruh di detik yang diketahui (mis. t=2,0–2,3),
dialog diturunkan ke 0,35x (−9,1 dB) hanya selama SFX:

```bash
# Dialog ducked 0.35x selama SFX (t=2.0-2.3) + whoosh di t=2.0
ffmpeg -y -v error -i video.mp4 -i whoosh.wav -filter_complex \
"[0:a]volume='if(between(t,2,2.3),0.35,1)':eval=frame[duck]; \
 [1:a]adelay=2000|2000,apad[fx]; \
 [duck][fx]amix=inputs=2:duration=first:normalize=0[a]" \
-map 0:v -map "[a]" -c:v copy -c:a aac out.mp4
```

- `eval=frame` = ekspresi dievaluasi per frame audio; `between(t,2,2.3)`
  = jendela SFX. Ganti angka 2 / 2.3 dengan waktu transisi dan 0.35
  dengan kedalaman ducking (0,35 = dialog −9,1 dB di bawah SFX).
- `adelay=2000|2000` = tunda SFX 2000 ms (stereo: satu nilai per
  channel — samakan channel input dulu bila sumber mono, lihat
  catatan di bawah). `apad` mencegah `sidechaincompress`/`amix`
  terpotong di akhir SFX.
- **Hasil yang diharapkan (terukur 4 Des 2026):** durasi output
  5,000 dtk (sama dengan sumber); dialog −21,1 dB di luar jendela →
  **−30,2 dB di dalam jendela** (diukur via decode PCM + RMS per
  jendela 0,1 dtk); max campuran −11,0 dB (tanpa clipping).
- **Verifikasi ducking — JANGAN pakai `volumedetect` + `-ss`/`-to`**
  (terukur memberi angka menyesatkan, mis. −23,6 dB untuk segmen yang
  sebenarnya −30,2 dB). Decode ke PCM lalu hitung RMS per jendela
  (Python + numpy) atau pakai `astats` per segmen.

**Alternatif — `sidechaincompress` (otomatis, tapi lambat)**
`status: teruji` (dengan caveat) `[teruji]`:

```bash
ffmpeg -y -v error -i video.mp4 -i whoosh.wav -filter_complex \
"[1:a]adelay=2000|2000,apad[fx]; \
 [0:a][fx]sidechaincompress=threshold=0.02:ratio=10:attack=5:release=100[duck]; \
 [duck][fx]amix=inputs=2:duration=first:normalize=0[a]" \
-map 0:v -map "[a]" -c:v copy -c:a aac out.mp4
```

- **Caveat [teruji]:** deteksi RMS `sidechaincompress` bereaksi
  LAMBAT — sidechain 1 dtk yang di-delay ke t=2 hanya menurunkan
  dialog ~1,5 dB (dari −24,1 ke −25,6 dB), sementara sidechain yang
  aktif sejak t=0 menurunkan 13,7 dB. Untuk SFX pendek (0,2–0,3 dtk)
  ducking-nya nyaris tidak terasa. Pakai resep volume-envelope di
  atas untuk SFX pendek; `sidechaincompress` hanya untuk musik latar
  panjang yang terus-menerus.
- **Perangkap `adelay` pada mono [teruji]:** `adelay=2000|2000`
  pada input MONO berperilaku aneh (sinyal bocor sebelum tunda,
  level berubah). Samakan channel dulu
  (`aformat=channel_layouts=stereo`) atau pakai satu nilai
  `adelay=2000` untuk mono. Klip final umumnya stereo — cek
  `ffprobe` channel sebelum mixing.

**Pemeriksaan clipping (wajib setelah mixing)** `status: teruji`
`[teruji]`:

```bash
ffmpeg -v info -i out.mp4 -af volumedetect -f null - 2>&1 | grep -E "mean_volume|max_volume"
```

- `max_volume` harus ≤ −1 dB (target true peak ≤ −1 dBTP setelah
  `loudnorm`). Bila max mendekati 0 dB, turunkan `volume=` SFX atau
  jalankan `scripts/loudnorm.sh`.
- **Untuk campaign Whop:** SFX boleh ditambahkan ASALKAN audio live
  tidak ditutupi — SFX hanya di titik transisi (0,2 dtk), volume di
  bawah audio live. Jangan pernah ganti audio live dengan musik.
