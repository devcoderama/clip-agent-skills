# Clip Production — Panduan Render Klip Video (Shorts / Reels)

Panduan lengkap untuk mengubah satu momen viral dari video/stream YouTube menjadi
klip vertikal 1080x1920 siap posting. Dipakai bersama `youtube-clipping/SKILL.md`
(riset momen), `layouts.md` (referensi layout), `transitions.md` (transisi gaya video AI),
dan `../editing-advanced/SKILL.md` (teknik editing visual lanjutan: kinetic typography,
B-roll takeover, mockup UI, freeze frame, grow effect, caption posisi dinamis, dan lain-lain
— dianalisis dari 4 video tutorial BEFORE/AFTER).

- **Output:** video vertikal 1080x1920, durasi 40–47 detik (Shorts), H.264 + AAC.
- **Akun:** email YouTube kamu (mis. `<your-email>`)
- **Channel:** channel klip Inggris kamu (konten streamer viral),
  channel klip Indonesia kamu (konten streamer gaming Indonesia),
  channel clipping kamu (campaign Whop Clip Ship).

> **Kalau transisi saja tidak cukup:** teknik editing visual lanjutan —
> kinetic typography (kata raksasa + font campuran), pill caption, B-roll
> takeover, overlay grafik, kartu 3D miring, cutout + background ilustrasi,
> mockup UI, matchcut split screen, freeze frame, grow effect, caption posisi
> dinamis + safe zone Shorts — ada di
> [`../editing-advanced/SKILL.md`](../editing-advanced/SKILL.md).
> Skill itu dianalisis dari 4 video tutorial BEFORE/AFTER (edit podcast,
> marksoy, Gaku Lange) dan tiap teknik dilengkapi cara buat di Remotion +
> ffmpeg. Pilih 2–3 teknik per video, jangan semua sekaligus.

---

## 1. Tooling

| Alat | Catatan |
|---|---|
| `yt-dlp` standalone | v2026.11.23. Dipakai untuk semua download. |
| `pip` | Butuh `--break-system-packages` + `PYTHONPATH=/home/hatch/.local/lib/python3.12/site-packages`. |
| `faster-whisper` | HANYA bisa diberi numpy array yang di-decode via modul `wave` Python. **PyAV rusak** — jangan pakai jalur PyAV. |
| `ffmpeg` | Render + potong + ekstrak audio. Lihat perangkap di bawah. |

### Aturan dasar download

- **ffmpeg TIDAK BISA langsung buka URL Google Video** (proxy gagal).
  Selalu download dulu dengan yt-dlp; kalau `--download-sections` gagal,
  download media penuh lalu potong lokal.
- Ekstrak segmen audio untuk transkripsi — decode, **JANGAN `-c copy`**:

```bash
ffmpeg -ss <start> -t <dur> -i <opus> -ac 1 -ar 16000 <out.wav>
```

- Model Whisper:
  - `"small"` = subtitle akurat (timing-nya yang jadi acuan).
  - `"base"` = cari momen.
  - **PERINGATAN:** timing model `base` bisa meleset ~4,5 detik (terbukti pada satu transkrip video challenge). Selalu verifikasi timing dengan model `small`
    sebelum render.

---

## 2. Download sumber

### 2.1 Video kreator challenge viral (contoh: MrBeast)

Video kreator challenge viral bisa 30fps — contoh: video MrBeast, **format 299 mungkin TIDAK ada**.
Format default bisa resolve ke SABR itag 616 (ffmpeg HLS jalan 0,001x =
mustahil — kill saja) atau macet di AV1.

Rute yang berhasil — paksa H.264 DASH:

```bash
yt-dlp -f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio" <url>
```

Hasil: 137+251, merge ke `.mkv`.

- **JANGAN `--concurrent-fragments`** — me-reset `.part` ke 0.
- Format audio punya sufiks bahasa, contoh: `249-22` / `251-22`, `249-24`.
  Periksa daftar format dulu sebelum memilih.

### 2.2 Perangkap `--download-sections`

| # | Perangkap | Perbaikan |
|---|---|---|
| (a) | Section download bisa mendarat **+10 detik TERLAMBAT** | Minta section 10 detik lebih awal + verifikasi start sebenarnya via transkripsi sebelum render. |
| (b) | `--download-sections` + `--force-keyframes-at-cuts` bisa hasilkan file **TERPOTONG** | Pakai `--downloader native` dengan `-c copy`, tanpa re-encode. **Utamakan `-c copy` untuk section download.** |
| (c) | `--download-sections` bisa **GAGAL total** untuk video tertentu | Download audio penuh (format 249) dulu, potong lokal. |
| (d) | File section punya **~5 detik pre-roll keyframe** | Jangan asumsikan file mulai di awal section. |
| (e) | Output seeking (`-ss` setelah `-i`) **TIDAK me-reset timestamp** untuk filter `subtitles` | **Dua langkah:** pre-trim sumber ke file bersih, render dari file itu **TANPA seeking**. |

---

## 3. Subtitle — standar subtitle

### 3.1 Font

- **Montserrat ExtraBold, ALL CAPS, putih, Outline=3, FontSize=13, MarginV=50.**
- `force_style` untuk filter `subtitles`:

```
FontName=Montserrat ExtraBold,FontSize=13,PrimaryColour=&HFFFFFF,OutlineColour=&H000000,BorderStyle=1,Outline=3,Bold=-1,Alignment=2,MarginV=50
```

- Alasan: Montserrat ExtraBold = font caption #1 paling dipakai
  (61% dari 2 juta video pendek; 34,8% export Submagic Okt–Nov 2026),
  standar gaya Hormozi: sans tebal, ALL CAPS, putih + outline hitam tebal.
- Gratis di Google Fonts, lisensi **SIL OFL = aman untuk video monetisasi**.
- Font lain yang sudah diunduh: Montserrat Black, Anton, Poppins ExtraBold.

### 3.2 Quirk libass — WAJIB diingat

> **FontSize DAN MarginV diskalakan ~6,67x di video 1920p.**
> **FontSize=13 itu BENAR; FontSize=40 = teks raksasa.**

Jangan "memperbaiki" angka 13 menjadi 40 — itu akan merusak subtitle.
Nilai MarginV di bawah ini sudah memperhitungkan skala tersebut:

| Layout | FontSize | MarginV |
|---|---|---|
| v3 split (facecam bawah) | 13 | 85 |
| Vertical crop (kreator challenge) | 13 | 50 |
| Standar subtitle (umum) | 13 | 50 |

---

## 4. Render

### 4.1 Keandalan

- **Jalankan render ffmpeg DETACHED (`nohup`)** — service restart bisa
  membunuh / merusak render yang sedang jalan.
- **Optimasi v3 (terbukti):** preset `fast` + blur di resolusi seperempat
  (540x620) lalu scale up.
- **JANGAN `pkill -f <pattern>`** bila pattern-nya ada di command line
  sendiri — itu membunuh shell sendiri. Kill by PID.

### 4.2 Aturan seeking (lihat juga §2.2e)

Jangan pakai output seeking (`-ss` setelah `-i`) saat render dengan
filter `subtitles` — timestamp tidak ter-reset dan subtitle akan bergeser.

**Prosedur yang benar (dua langkah):**

1. Pre-trim sumber ke file bersih (tanpa filter subtitle).
2. Render dari file bersih itu **TANPA seeking**.

### 4.3 Layout

Lihat `layouts.md` untuk spesifikasi lengkap (v3 split, vertical crop,
split bagi dua) beserta contoh crop coordinates. Transisi (zoom punch-in,
whip pan, flash, speed ramp, dll.) — lihat `transitions.md`.

---

## 5. Verifikasi frame

Sebelum upload, verifikasi hasil render dengan memeriksa frame kunci:

- Awal klip (hook terlihat, subtitle benar).
- Tengah klip (performer / subjek terlihat, tidak terpotong, tidak ada
  frame kosong / hitam).
- Akhir klip (penutup terlihat, subtitle terakhir benar).
- Momen penting lain sesuai isi klip (mis. punchline, reaksi).

**Jangan upload klip yang belum dicek frame-nya.** Kalau ada frame yang
gagal (performer tidak terlihat, teks terpotong, frame hitam), perbaiki
crop / window lalu render ulang.

Catatan: posisi facecam BERBEDA tiap video — selalu cek frame dulu
sebelum menentukan crop (lihat `layouts.md`).

---

## 6. Upload & jadwal posting

### 6.1 YouTube (YouTube Studio, via browser)

- **Studio HARUS GANTI AKUN dulu ke channel target** — Studio sering
  terbuka di channel yang salah. Verifikasi nama + ID channel sebelum
  mengunggah.
- Tugas upload browser butuh video lewat **field `files`** — path di teks
  saja memicu pertanyaan file-ID. Lampirkan file di awal.
- Isi judul, deskripsi, hashtag, playlist, kategori, bahasa sesuai
  instruksi per klip. Verifikasi di halaman publik Shorts setelah terbit
  (video muter normal, judul + deskripsi + hashtag tampil).

### 6.2 Instagram Reels (web IG)

- Scheduling Reels **BERHASIL di web IG** ("Jadwalkan konten").
  Verifikasi di https://www.instagram.com/scheduled_content/.
- **Matikan "Share to Facebook" per Reel.**
- Cover = frame hasil ekstrak atau via slider cover.

### 6.3 Jadwal posting

- **2x/hari (07:00 + 19:00 WIB) per channel** — dijadwalkan manual di
  YouTube Studio / IG (bukan cron posting).
- Setiap klip juga ke **Instagram Reels di jam yang sama**.

---

## 7. Copyright

- Edit transformatif, klip pendek, beri kredit sumber.
- Video kreator besar (contoh: MrBeast) sangat kena Content ID — klaim kemungkinan besar (bukan strike; monetisasi bisa ke pemilik).
- Klip yang dibuat dengan resep ini lolos copyright check ("Tidak ditemukan masalah") — klaim Content ID mungkin tetap muncul, tapi itu bukan strike.

---

## 8. Checklist perangkap (baca sebelum tiap render)

- [ ] Download pakai yt-dlp dulu (jangan ffmpeg langsung ke URL Google Video).
- [ ] Video produksi panjang (contoh: MrBeast): paksa H.264 DASH, jangan `--concurrent-fragments`, waspadai SABR 616 / AV1.
- [ ] Section download: minta 10 detik lebih awal; verifikasi start via transkripsi.
- [ ] Section download: utamakan `-c copy` + `--downloader native` (tanpa re-encode).
- [ ] Transkripsi: timing acuan = model `small`, bukan `base`.
- [ ] Subtitle: FontSize=13 (bukan 40), force_style standar subtitle.
- [ ] Render: dua langkah (pre-trim bersih, render tanpa seeking).
- [ ] Render: jalankan detached (`nohup`); kill by PID, bukan `pkill -f` pola sendiri.
- [ ] Verifikasi frame kunci sebelum upload.
- [ ] Upload YouTube: ganti akun ke channel target dulu; lampirkan video via field `files`.
- [ ] IG Reels: matikan "Share to Facebook"; verifikasi jadwal di `scheduled_content`.
