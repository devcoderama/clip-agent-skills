# Remotion Shorts — Workflow Shorts Listicle (niche fakta unik)

> Workflow pembuatan YouTube Shorts niche fakta unik (Indonesia) dengan
> **Remotion + Piper TTS**. Terbukti menghasilkan video yang lolos review
> pemilik (v2 Remotion, 3 Des 2026) setelah v1 ffmpeg/gTTS ditolak.
> Output target: vertikal **1080x1920, 30fps, H.264 + AAC**.

## Channel & niche

| Item | Detail |
|---|---|
| Channel | Channel fakta unik kamu (isi dengan nama + handle channel kamu) |
| Niche | Video listicle Indonesia format **"7..."** — misteri, tempat terlarang, penemuan, tempat angker, teknologi retro |
| Nada | Kasual Indonesia ("sobat fakta unik", "Lu") — target Gen Z |
| Upload | **PRIVATE dulu**; pemilik review, baru approve ke Public |

## Prasyarat

| Tool | Versi teruji | Keterangan |
|---|---|---|
| Remotion | **4.0.548** | Bekerja di VM |
| Node | v24.22.1 | |
| npm | 10.9.4 | |
| ffmpeg | 8.1.2 | |
| Browser render | Playwright `chromium_headless_shell-1255` di `~/.cache/ms-playwright/` | **Tidak perlu download Chrome** |

## Fakta & gambar

- **Fakta HARUS diverifikasi** dari sumber tepercaya sebelum masuk naskah
  (contoh sumber: NHM London, AMNH, Smithsonian, Wikipedia).
- **Gambar: foto ASLI, bukan AI.** Cari foto nyata dari sumber yang
  dapat dipertanggungjawabkan (mis. foto jurnalistik / museum / arsip).
- Tulis naskah dulu (mis. `naskah-<topik>.md`), lalu siapkan gambar per
  scene sebelum render.

## Aturan scene (mutlak — pemilik, 18:52)

> **Saat scene BERGANTI, GAMBAR harus berganti juga — foto yang
> benar-benar berbeda, BUKAN hanya re-zoom / re-tint foto yang sama.**
> Berlaku untuk semua Shorts fakta unik (workflow Remotion) ke depan.

Jangan memakai foto yang sama di dua scene berurutan walau dengan zoom
atau perubahan warna berbeda.

## Desain video

### Karaoke kata-per-kata

- Caption mengikuti kata yang sedang diucapkan (word-by-word).
- Maksimal **5 kata per chunk**.
- **Kata aktif:** kuning + diperbesar.
- Kata yang sudah lewat: putih.
- Kata yang akan datang: abu-abu.

### Overlay

| Elemen | Detail |
|---|---|
| Badge | Pill kuning "⚡ [NAMA CHANNEL]" (teks badge — isi dengan nama channel kamu) |
| Pill per fakta | Satu pill per fakta (mis. 🪼 FAKTA 1 • UBUR-UBUR ABADI) |
| Kartu intro fakta | **0,7 detik** per fakta |
| Progress bar | Gradien + thumb |
| Emoji melayang | Emoji relevan per fakta (🪼🔬🦈💬) |
| Overlay angka besar | Mis. "400 TAHUN", "BALIK JADI BAYI", "10 HARI" |

### Scene & gerak

- **8 scene** (contoh v2: hook → f1a → f1b → f2a → f2b → f3a → f3b → CTA).
- Transisi slide **0,3 detik** antar scene (tanpa jeda hitam).
- Ken Burns (zoom/pan halus) + color grading per fakta.

### Font

- **Montserrat ExtraBold** (judul/caption) via `@font-face` dengan file
  TTF lokal.
- Muat font dengan `delayRender` / `document.fonts.load` sebelum render.
- **Catatan:** `loadFont` dan `Config.setChromiumOpenGl` **TIDAK ADA**
  di Remotion 4.0.548 — jangan pakai.

## Piper TTS — narasi Indonesia

| Item | Detail |
|---|---|
| Engine | **Piper TTS** (`rhasspy/piper`, lisensi MIT) — offline, CPU-only |
| Voice | `id_ID-news_tts-medium` — pria, gaya news-reader, 63 MB |
| Lokasi | venv + model di `~/tts/` (`id.onnx` + `id.onnx.json`) |

### Menjalankan

```bash
env -u PYTHONPATH ~/tts/venv/bin/python -m piper \
  -m ~/tts/models/id.onnx \
  -f out.wav \
  --length-scale <x> \
  -i script.txt
```

| `--length-scale` | Hasil |
|---|---|
| `1.0` | Natural — ~41,85 detik untuk naskah 580 karakter |
| `0.80` | Lebih cepat — ~35,9 detik untuk naskah yang sama |

### Lisensi — baca dulu

Engine Piper berlisensi MIT, **tetapi rekaman voice `news_tts` umumnya
non-komersial** — **cek sebelum dipakai di channel monetisasi.**

### Perangkap timing kata (penting)

- `faster-whisper` model `"small"` **mengasumsikan audio 16 kHz**,
  sedangkan audio Piper adalah **22,05 kHz** → timing kata **melar
  1,378x** (terlalu lambat).
- **Perbaikan:** resample audio ke **16 kHz mono** SEBELUM transkripsi:

  ```bash
  ffmpeg -i narasi.wav -ar 16000 -ac 1 narasi-16k.wav
  ```

- Ambil teks tampilan dari naskah asli (bukan dari hasil transkripsi
  mentah) agar ejaan benar (mis. "TARDIGRADA", "SEPULUH", "POLIP",
  "GREENLAND").

### Alternatif bila Piper kurang natural

| Tool | Keterangan |
|---|---|
| **Libra-TTS** | 16 bahasa termasuk Indonesia, 8 suara, 12 gaya akting termasuk "documentary", backend ONNX CPU, Apache 2.0 |
| **pocket-tts-indonesian** | Voice cloning, dilatih pada 502 jam LEMAS Indonesia, CPU-friendly, 4 suara CC0 |
| **F5-TTS** | Zero-shot voice cloning, sangat natural, komputasi lebih berat |
| **edge-tts** | **DIBLOKIR proxy VM — jangan pakai** (WebSocket ke `speech.platform.bing.com` gagal) |

## Render

- Render penuh (contoh v2: **1256/1256 frame, ~11 menit, concurrency 2**).
- Render bisa mati bila VM restart — jalankan detached (nohup) dengan log
  persisten, dan render ulang bila terpotong di tengah jalan.
- Output: periksa dengan `ffprobe` (durasi, resolusi 1080x1920, 30fps,
  H.264 + AAC) dan cek level audio (contoh v2: mean -18,5 dB, max -2,9 dB).

## Verifikasi frame (wajib sebelum upload)

Periksa frame kunci dan pastikan **SEMUA lolos** sebelum upload:

- Frame hook (detik pertama) — badge + judul hook terbaca.
- Tiap kartu intro fakta (0,7 detik) — teks tidak terpotong.
- Tiap transisi antar scene — tidak ada jeda hitam, gambar sudah
  berganti (aturan scene di atas).
- Tiap overlay angka besar — terbaca penuh, tidak overflow.
- Frame CTA (akhir) — teks + ajakan tampil jelas.

**Tidak boleh ada:** frame hitam/kosong, teks terpotong/overflow,
gambar AI, watermark sumber, atau gambar yang sama dipakai di dua scene
berurutan.

## Upload

1. Upload sebagai **PRIVATE** ke channel fakta unik kamu.
2. Judul + deskripsi + tag sesuai naskah; kategori **Pendidikan
   (Education)**, bahasa **Indonesia**.
3. Pemilik review. Bila ditolak, hapus dan buat ulang (jangan
   mempublikasikan versi yang ditolak).
4. Bila disetujui ("mantap"), ubah visibilitas ke **Public** dan
   verifikasi di halaman publik (video muter normal, bukan "Video pribadi").

## Yang tidak boleh dilakukan

- Jangan memakai gambar AI.
- Jangan memakai foto yang sama di dua scene berurutan (re-zoom/re-tint).
- Jangan memakai edge-tts (diblokir proxy VM).
- Jangan memakai voice Piper `news_tts` di channel monetisasi sebelum
  lisensinya dicek.
- Jangan melewati verifikasi frame — video yang belum dicek frame-nya
  tidak boleh di-upload.
- Jangan mempublikasikan sebelum pemilik approve (upload pertama selalu
  PRIVATE).
