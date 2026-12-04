---
name: yt-dlp-download
description: "Download sumber dan referensi video/audio dengan yt-dlp — pakai saat mengambil sumber klip, referensi, atau audio dari YouTube dan situs lain untuk pipeline klip."
version: 3.0.1
last_verified: 2026-12-04
expires: 2027-03-04
---

# yt-dlp Download — Download Sumber + Referensi

> Cara **mengunduh** sumber klip: satu alat (`yt-dlp`) untuk video, section,
> dan audio. Skill ini TIDAK memotong, TIDAK mentranskripsi, dan TIDAK
> me-render — potong lokal pakai `ffmpeg-cut-export`, transkripsi pakai
> `whisper-subtitles`. Label resep: `[teruji]` = dijalankan sendiri 4 Des
> 2026 (yt-dlp 2026.11.23, ffmpeg 8.1.2); `[dari-repo]` = dari pipeline repo;
> `[perlu-verifikasi]` = belum bisa dipastikan di mesin ini.

## 1. Tujuan

Mengunduh sumber video/audio ke file lokal dengan format yang benar
(H.264, tinggi ≤1080p), section yang tepat (bukan meleset 10 detik),
dan jalur fallback yang jelas bila YouTube menolak satu percobaan.
Aturan emas: **download dulu, olah belakangan** — ffmpeg tidak pernah membuka URL video langsung (lihat §7).

## 2. Kapan dipakai

**Pakai saat:** mengambil sumber klip dari YouTube (stream, podcast,
musik live); mengunduh referensi (contoh: klip IShowSpeed, Windah);
mengunduh audio saja untuk transkripsi; memeriksa format/metadata
video tanpa mengunduh. **Jangan pakai saat:** sumber sudah ada
sebagai file lokal; butuh subtitle saja (`--write-subs`, §6); butuh
potong/trim (itu kerja `ffmpeg-cut-export` setelah file ada).

## 3. Prasyarat + instalasi

| Tool | Versi | Keterangan |
|---|---|---|
| yt-dlp | **2026.11.23** | Pin versi ini; versi lama bisa gagal lawan perubahan YouTube `[dari-repo]` |
| ffmpeg / ffprobe | 8.1.2 | Verifikasi hasil + potong lokal `[teruji]` |
| Python | 3.12 | Hanya untuk hitung section (§5) |

**Instalasi:** pakai **binary standalone** yt-dlp (satu file, tanpa
`pip install`), letakkan di PATH. Bila binary tidak ada di PATH, set
`YT_DLP` ke lokasi binary-nya — perintah di skill ini ditulis sebagai
`yt-dlp`, ganti dengan `$YT_DLP` bila perlu `[perlu-verifikasi]`.
Cek versi sebelum mulai (perintah berikut `[teruji]`):

```bash
yt-dlp --version
```

Hasil yang diharapkan: `2026.11.23`. **Jangan menaruh token, cookie,
atau kata sandi** di perintah yt-dlp yang dibagikan.

## 4. Pemilihan format — H.264 dulu, cek daftar dulu

Format default yt-dlp bisa jatuh ke **SABR itag 616** (HLS yang ffmpeg-nya
jalan 0,001x = mustahil) atau ke **AV1** (macet) `[dari-repo]`. Paksa H.264
DASH dengan batas tinggi 1080p. Perintah berikut `[dari-repo]`:

```bash
yt-dlp -f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio" "<url>"
```

`bestvideo[height<=1080]` = video terbaik ≤1080p; `[vcodec^=avc1]` =
H.264 saja (bukan AV1/VP9); `+bestaudio` = gabung audio terbaik
(tanpanya, hasil video tanpa suara).

**Audio saja:** format **249** (Opus ~50 kbps, ringan — untuk
transkripsi) atau **251** (Opus ~107 kbps, kualitas lebih baik).
Perintah berikut `[dari-repo]`:

```bash
yt-dlp -f "249/bestaudio[ext=opus]/bestaudio" -o "audio.%(ext)s" "<url>"
```

Fallback berantai: coba 249 dulu, lalu audio Opus terbaik, lalu audio
apa pun. **Periksa daftar format dulu** bila ragu — format audio
punya sufiks bahasa (contoh: `249-22` / `251-22`) `[dari-repo]`.
Perintah berikut `[teruji]`:

```bash
yt-dlp -F --no-download "https://www.youtube.com/watch?v=q3h2CRhie3g"
```

Hasil uji 4 Des 2026 (A3): `249` Opus 48k, `251` Opus 107k, `137`
avc1 1920x1080, `136` avc1 1280x720 — sesuai manifest fixture.
Detail tabel format: `references/formats.md`.

**Metadata tanpa download:** cek judul/durasi/resolusi dulu sebelum
mengunduh file besar. Perintah berikut `[teruji]`:

```bash
yt-dlp --print "%(title)s | %(duration)s dtk | %(height)s" --no-download "https://www.youtube.com/watch?v=q3h2CRhie3g"
```

Hasil uji: `Five things you never knew about whiskers | The Royal Society | 343 dtk | 1080`.

## 5. Section download — potong di server, verifikasi start-nya

### 5.1 Cara utama: `--download-sections`

Unduh hanya rentang detik yang dibutuhkan (hemat bandwidth). Perintah berikut `[dari-repo]`:

```bash
yt-dlp -f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio" \
  --downloader native --download-sections "*798-841" \
  -o "speed-avengers.mp4" "<url>"
```

`*798-841` = section 798–841 detik pada semua stream (`*`).
`--downloader native` + `-c copy` (implisit, tanpa re-encode) adalah
perbaikan file section yang terpotong — perangkap (b) §7. **Jangan
tambahkan `--force-keyframes-at-cuts`**: flag itu memaksa re-encode
di titik potong dan justru bikin file section terpotong `[dari-repo]`.

### 5.2 Jebakan section (+10 detik meleset)

`--download-sections` mulai dari **keyframe** terdekat, jadi hasil
bisa mendarat **~10 detik lebih lambat** dari start yang diminta
(perangkap (a)) `[dari-repo]`. Perbaikannya: **minta section 10 detik
lebih awal** (start asli − 10, minimal 0), lalu potong kelebihan itu
secara lokal. Contoh: klip 798–841 → minta `*788-841`. Hitung manual
dengan perintah berikut `[dari-repo]`:

```bash
python3 -c "print(max(0.0, float('798') - 10.0))"
```

File section biasanya juga membawa **~5 detik pre-roll keyframe**
(perangkap (d)) `[dari-repo]` — jangan mengasumsikan file mulai persis
di awal section. **Verifikasi start sebenarnya via transkripsi**
sebelum render (skill `whisper-subtitles`), jangan dari nama file.

### 5.3 Bila section GAGAL — fallback berurutan

YouTube kadang menolak section (bot-check "Sign in to confirm you're
not a bot" yang flaky per-request) atau video tertentu tidak
mendukung section `[dari-repo]`. Jalur fallback (jangan loncat):

1. **Download penuh, potong lokal.** Perintah berikut `[dari-repo]`:

```bash
yt-dlp -f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio" -o "sumber.full.%(ext)s" "<url>"
ffmpeg -y -v error -ss 798 -t 43 -i sumber.full.mp4 -c copy klip.mp4
```

`-ss` SEBELUM `-i` (input seeking / pre-trim) + `-c copy` (tanpa
re-encode). Jangan pakai output seeking (`-ss` setelah `-i`) saat render
dengan subtitle — timestamp tidak ter-reset, subtitle bergeser (e) `[dari-repo]`.

2. **Download audio penuh (format 249), potong lokal.** Bila video
penuh pun gagal, ambil audionya saja — cukup untuk transkripsi +
cari momen. Perintah berikut `[dari-repo]`:

```bash
yt-dlp -f "249/bestaudio[ext=opus]/bestaudio" -o "sumber.audio.%(ext)s" "<url>"
```

Percobaan ini belum pernah terpicu di uji repo `[perlu-verifikasi]`.
Bila semua percobaan gagal: unduh manual (browser), lalu lanjutkan
pipeline dari file lokal — jangan memaksa retry tanpa jeda.

## 6. Output template (`-o`), penamaan, anti-gagal

Selalu beri `-o` eksplisit — tanpa itu yt-dlp memakai judul video
sebagai nama file (spasi, karakter aneh, sulit di-skrip). Perintah
berikut `[teruji]`:

```bash
yt-dlp -f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio" \
  --download-sections "*0-30" -o "a3-section.mp4" \
  "https://www.youtube.com/watch?v=q3h2CRhie3g"
```

Hasil uji 4 Des 2026: file jadi `a3-section.mp4.mkv` (bukan `.mp4`!) — yt-dlp
**mengubah ekstensi** bila container hasil merge tidak cocok `[teruji]`. Ini
normal, bukan gagal: remux ke `.mp4` dengan perintah berikut `[dari-repo]`:

```bash
ffmpeg -y -v error -i "a3-section.mp4.mkv" -c copy "a3-section.mp4"
```

Aturan penamaan: nama file = `slug-sumber` + `slug-klip` (contoh:
`speed-avengers.mp4`, `a3-section.mp4`); simpan hasil download di
folder kerja (`work/`), **jangan** di folder skill; video TIDAK
PERNAH di-commit ke repo. Template `-o` yang berguna:
`%(title)s.%(ext)s`, `%(id)s.%(ext)s`,
`%(upload_date)s-%(title)s.%(ext)s` `[perlu-verifikasi]`.

**Anti-gagal:** **JANGAN `--concurrent-fragments`** — me-reset file
`.part` ke 0, download mengulang dari nol `[dari-repo]`; biarkan
fragment berurutan (default). **Resume:** jalankan perintah yang SAMA
lagi — yt-dlp melanjutkan `.part` yang ada `[perlu-verifikasi]`
(jangan hapus `.part` kecuali ukuran sudah ≥ harapan tapi sha salah).
**Bot-check YouTube flaky:** section bisa kena bot-check di satu
request lalu berhasil di request berikutnya `[dari-repo]` — tunggu
sebentar, coba lagi, lalu turun ke fallback §5.3; jangan spam retry.
**Satu download per satu waktu** (RAM VM ketat) `[dari-repo]`.
**Subtitle (opsional):** `--write-subs --sub-lang en` bila butuh
subtitle bawaan sebagai pembanding transkripsi `[perlu-verifikasi]`.

## 7. Perangkap — gejala → penyebab → perbaikan

| # | Gejala | Penyebab | Perbaikan | Status |
|---|---|---|---|---|
| (a) | Section mendarat +10 dtk terlambat | Mulai dari keyframe | Minta 10 dtk lebih awal (§5.2) | `[dari-repo]` |
| (b) | File section terpotong | `--force-keyframes-at-cuts` + re-encode | `--downloader native` + `-c copy`, tanpa re-encode | `[dari-repo]` |
| (c) | `--download-sections` gagal total | Video tidak mendukung section | Download penuh / audio penuh, potong lokal (§5.3) | `[dari-repo]` |
| (d) | ~5 dtk pre-roll keyframe ikut terunduh | Keyframe sebelum start ikut | Jangan asumsikan file mulai di awal section | `[dari-repo]` |
| (e) | Subtitle bergeser setelah render | Output seeking tidak me-reset timestamp | Pre-trim (§5.3 langkah 1), render tanpa seeking | `[dari-repo]` |
| (f) | HLS jalan 0,001x / macet AV1; `.part` ke-reset 0 | SABR itag 616 / AV1; `--concurrent-fragments` | Paksa H.264 DASH (§4); jangan pakai flag itu | `[dari-repo]` |
| (g) | ffmpeg gagal buka URL video | URL Google Video diblokir proxy | Download dulu dengan yt-dlp, jangan beri URL ke ffmpeg | `[dari-repo]` |
| (h) | Ekstraksi audio gagal / timing melar | Audio di-copy mentah (`-c copy`) atau sample rate salah | Decode ke WAV 16 kHz mono (§8) | `[dari-repo]` |

Perangkap (g): **ffmpeg TIDAK BISA download langsung dari URL Google
Video** (proxy gagal) `[dari-repo]` — `ffmpeg -i "https://rr<...>.googlevideo.com/<...>"`
akan gagal. Selalu download dulu dengan yt-dlp, lalu beri ffmpeg **file lokal**.

## 8. Ekstraksi audio untuk transkripsi — decode, JANGAN `-c copy`

Audio untuk Whisper harus WAV **16 kHz mono** (model Whisper mengasumsikan
16 kHz; audio 22,05 kHz bikin timing melar ~1,378x) `[dari-repo]`. Ekstrak
dari file lokal dengan **decode**, bukan copy — perintah berikut `[teruji]`:

```bash
ffmpeg -y -v error -ss 0 -t 5 -i a3-section.mp4.mkv -ac 1 -ar 16000 a3-16k.wav
```

Hasil uji 4 Des 2026: `pcm_s16le`, 16000 Hz, 1 channel, durasi 4,979
dtk (dari 5 dtk yang diminta). `-ac 1` = mono, `-ar 16000` = 16 kHz.
JANGAN `-c copy` untuk audio: copy mentah tidak mengubah sample
rate/channel; faster-whisper sensitif jalur PyAV — beri numpy via
modul `wave`, bukan path file `[dari-repo]`.

## 9. Verifikasi hasil (WAJIB sebelum lanjut pipeline)

Setiap file hasil download dicek dengan `ffprobe` sebelum dipakai.
Perintah berikut `[teruji]`:

```bash
ffprobe -v error -show_entries format=duration,size -show_entries stream=codec_type,codec_name,width,height,r_frame_rate -of default=noprint_wrappers=1 a3-section.mp4.mkv
```

Hasil uji 4 Des 2026 (section A3 *0-30): durasi `30.120000` dtk,
ukuran `8157580` byte, video `h264` 1920x1080 25 fps, audio `opus`.
Cek yang harus lolos: file ada + ukuran > 0; durasi ≈ durasi section
(±2 dtk, toleransi pre-roll); codec `h264` (bukan `av1`/`vp9` — kecuali
sumber memang VP9 seperti fixture Wikimedia); ada stream audio. Bila
durasi meleset jauh atau codec salah → kembali ke §4/§5.

## 10. Smoke test — `scripts/smoke_test.sh`

Skrip smoke test mendownload section 0–30 detik fixture A3 ("Five things
you never knew about whiskers" — The Royal Society, CC BY 3.0, YouTube
`q3h2CRhie3g`) lalu memverifikasi dengan `ffprobe` (durasi ≈30 dtk,
h264+opus). Hasil download TIDAK masuk folder skill. Perintah berikut `[teruji]`:

```bash
YT_DLP=yt-dlp ./scripts/smoke_test.sh --work-dir ./work/ytdlp
```

**Bukti [teruji, 4 Des 2026]:** section `*0-30` berhasil (8.157.580
byte, 30,12 dtk, h264 1920x1080 25fps + opus); audio-only 249 section
`*0-10` berhasil (62.843 byte, 10,02 dtk, opus); `-F` menampilkan
249/251/136/137 sesuai manifest; `--print` menampilkan judul + 343
dtk + 1080. **Fallback bila jaringan gagal:** skrip memeriksa fixture
A3 lokal — sha256 cocok dengan manifest repo + `ffprobe` (342,948
dtk, 1920x1080, vp9+opus). Jaringan gagal = laporkan error pastinya,
jangan klaim smoke test lolos.

## 11. Yang tidak boleh dilakukan

- Jangan memberi URL Google Video langsung ke ffmpeg (selalu download dulu dengan yt-dlp).
- Jangan pakai `--concurrent-fragments`; jangan pakai `--force-keyframes-at-cuts` tanpa paham risikonya.
- Jangan memakai format default tanpa `-f` H.264 (risiko SABR/AV1).
- Jangan memakai `-c copy` untuk ekstraksi audio transkripsi.
- Jangan mengasumsikan file section mulai persis di detik yang diminta — verifikasi via transkripsi sebelum render.
- Jangan mengunduh materi berhak cipta tanpa dasar yang sah; simpan URL sumber + lisensi tiap file (atribusi A3: CC BY 3.0, The Royal Society — §10).
- Jangan menaruh token, cookie, atau kata sandi di perintah yt-dlp.
