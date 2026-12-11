---
name: youtube-clipping
description: Riset momen viral dari video/stream YouTube lewat heatmap, transkrip Whisper, dan rubrik skor — menemukan 5–10 kandidat klip Shorts terurut sebelum render. Dipakai saat memilih momen dari video panjang/stream, sebelum serah terima ke clip-production.
version: 2.2.0
last_verified: 2026-12-11
---

# YouTube Clipping — Riset Momen

> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan. Tidak ada teknik di skill ini yang menjamin FYP/viral — yang diukur adalah sinyal momen (hook, emosi, payoff) dan hasilnya dicatat di loop performa.

## 1. Tujuan

Menemukan momen dari video/stream YouTube panjang yang layak jadi klip short-form, lalu menyerahkannya ke produksi sebagai `moments.json`: 5–10 kandidat TERURUT dengan skor + alasan — bukan satu pilihan.

Skill ini HANYA riset (pilih momen + window). Render, caption, dan upload ada di `clip-production` — lihat [clip-production/SKILL.md](../clip-production/SKILL.md).

## 2. Kapan dipakai

- Ada video/stream panjang (contoh generik: stream game kreator publik seperti IShowSpeed, video challenge seperti MrBeast, gameplay seperti Windah Basudara) dan perlu dicari momen terbaiknya.
- Ada video baru tanpa heatmap — pakai sinyal fallback (§4.4).
- JANGAN dipakai untuk: memilih musik, menulis naskah fakta, atau menilai kelayakan campaign Whop (lihat `whop-clip-ship`).

## 3. Input yang dibutuhkan

- URL atau ID video/stream YouTube sumber.
- Jenis konten: stream ber-facecam / video produksi tanpa facecam / konten bicara/podcast (menentukan layout yang disarankan).
- Channel tujuan + aturan campaign yang berlaku (bila klip untuk campaign) — identitas channel/akun ada di [config.example.yaml](../../config.example.yaml).
- Bila ada: brief campaign (durasi minimum, teks wajib, larangan) — kebijakan campaign/platform SELALU menang atas taktik growth.

## 4. Langkah

### 4.1 Alur riset 6 langkah `[dari-repo]`

1. **Cari video/stream viral** dari channel besar (sumber contoh generik di `references/examples-2026-12-03.md` — lampiran bertanggal).
2. **Baca heatmap** video — puncak heatmap = momen viral (§4.2). Bila mau otomatis, jalankan `find_moments.py` (§4.7) yang menggabungkan heatmap + 5 sinyal lain.
3. **Unduh audio penuh** dengan yt-dlp (aturan download di `clip-production/SKILL.md` §1–§2).
4. **Transkripsi dengan Whisper** untuk mencari momen (§4.3) — atau beri transkrip yang sudah ada ke `find_moments.py` (§4.7).
5. **Tentukan window adaptif** di sekitar momen terbaik (§4.5).
6. **Serahkan ke produksi** (§6): `moments.json` + transkrip + layout.

### 4.2 Prosedur heatmap `[teruji]`

Baca puncak heatmap DULU sebelum mengunduh apa pun — ini mempersempit pencarian dari video berjam-jam menjadi beberapa kandidat window. Puncak heatmap = momen yang paling banyak ditonton/diulang penonton.

Perintah berikut `[teruji]` (yt-dlp 2026.11.23, diverifikasi 2026-12-04):

```bash
yt-dlp --dump-json --no-download "https://www.youtube.com/watch?v=<VIDEO_ID>"
```

Hasil yang diharapkan `[teruji]`: output JSON berisi field `heatmap` — list segmen `{start_time, end_time, value}` (0–1); pada uji 2026-12-04: 100 segmen, puncak tertinggi `value=1.0`. Urutkan puncak dari `value` tertinggi, ambil 5–10 puncak teratas — `find_moments.py` (§4.7) melakukan ini otomatis beserta 5 sinyal lain. Angka puncak tiap video berbeda — contoh angka nyata yang bertanggal ada di [references/examples-2026-12-03.md](references/examples-2026-12-03.md), JANGAN pakai angka itu sebagai aturan.

Catatan: `value` itu intensitas relatif (0–1) di video itu, BUKAN jumlah penonton absolut. Bila field `heatmap` tidak ada, lanjut ke sinyal fallback (§4.4). Heatmap hanya menunjukkan "banyak ditonton ulang", bukan "layak klip": tiap puncak tetap dinilai dengan rubrik §4.6.

### 4.3 Transkripsi & cari momen `[dari-repo]`

Ekstrak segmen audio untuk transkripsi (decode, JANGAN `-c copy`). Perintah berikut `[dari-repo]`:

```bash
ffmpeg -ss <start> -t <dur> -i <input.opus> -ac 1 -ar 16000 <out.wav>
```

Model Whisper `[dari-repo]`: `"base"` = **cari momen** (cepat, cukup untuk berburu momen); `"small"` = **timing final** — subtitle akurat, timing-nya yang jadi acuan. **PERINGATAN:** timing model `base` bisa meleset ~4,5 detik (terbukti pada transkrip Cheetah). Jangan tentukan window final dari timing `base` saja — verifikasi dengan `small`.

Cari di transkrip: kalimat dengan emosi tinggi, punchline, reaksi, angka/taruhan ("$1M", "kalah", "menang"), dan momen yang bisa dikutip.

### 4.4 Sinyal fallback bila heatmap tidak ada

Pakai bila field `heatmap` tidak tersedia, dikombinasikan (bukan satu sinyal saja). Semua sinyal di bawah ini `[perlu-verifikasi]` sebagai prediktor momen — catat mana yang dipakai per kandidat di field `alasan`:

1. **Lonjakan energi audio** — bagian audio yang jelas lebih keras/ramai dari sekitarnya (teriakan, sorakan, tawa penonton).
2. **Tawa / teriakan** — deteksi dari transkrip (penanda `[tawa]`, `[teriakan]`) atau dari lonjakan energi audio.
3. **Kata kunci emosional di transkrip** — kata seru, makian, nama orang, angka taruhan, "tidak mungkin", "gila", dan sejenisnya.
4. **Chat replay bila ada** — lonjakan pesan/donasi pada stream (bila tersedia); chat ramai ≠ momen bagus bila isinya spam — baca isinya.

### 4.5 Window adaptif

- **Target durasi Shorts 11–25 detik + loop mulus — HANYA bila campaign TIDAK mencantumkan aturan durasi** `[perlu-verifikasi]` (data vendor korelasional: Returbe 48.804 Shorts, TrendReport 3,47 jt video — **31–90 dtk adalah zona mati**; detail + sumber: `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §1.2). Aturan durasi campaign/brief selalu menang (mis. Nada Doaku 30–60 dtk). Default lama 40–47 dtk `[dari-repo]` TIDAK LAGI dipakai untuk Shorts.
- **Momen harus self-contained atau ditandai `butuh-framing-1dtk`:** window harus masuk akal untuk orang yang tidak pernah melihat sumbernya. Bila momen butuh konteks yang tidak ada di dalam window (kriteria 3 rubrik rendah), tulis `butuh-framing-1dtk` di field `alasan` kandidat — produksi menambahkan kalimat framing 1 detik sebelum klip berjalan (`clip-production` §4 Langkah 2); bila framing tidak bisa menutup konteksnya, kandidat DITOLAK. Detail: `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §4.1.
- **Batas minimum campaign & maksimum platform:** patuhi minimum campaign (contoh: Whop min 8 detik) dan maks Shorts 3 menit — lihat [platform-specs.md](../../references/platform-specs.md).
- **Cari batas kalimat/beat:** window dimulai tepat sebelum kalimat/beat hook dan berakhir tepat sesudah payoff (tambah pre-roll 1–3 detik agar hook tidak terpotong, lalu trim kelebihan di ujung). Window HARUS memuat satu busur lengkap (hook–isi–penutup); jangan potong di tengah kalimat/momen.
- Kalau `--download-sections` gagal atau section mendarat tidak tepat, lihat perangkap di `clip-production/SKILL.md` §2.2 (minta 10 detik lebih awal, pre-roll keyframe ~5 detik, dst.) `[dari-repo]`.

### 4.6 Rubrik skor kandidat momen

Nilai SETIAP kandidat pada 7 kriteria di bawah (total 0–100) dan hasilkan **5–10 kandidat TERURUT** (skor tertinggi dulu), masing-masing dengan skor + alasan — bukan satu pilihan. Detail cara menilai tiap kriteria + pemetaan dari rubrik transkrip 6 dimensi ada di [references/find-moments.md](references/find-moments.md) §3.

| # | Kriteria | Bobot |
|---|---|---|
| 1 | Hook kuat | 0–20 |
| 2 | Puncak emosi | 0–20 |
| 3 | Berdiri sendiri tanpa konteks | 0–15 |
| 4 | Payoff jelas | 0–15 |
| 5 | Bisa dikutip | 0–10 |
| 6 | Dinamika visual | 0–10 |
| 7 | Risiko hak cipta (rendah = 10, sedang = 5, tinggi = 0) | 0–10 |

Aturan skor:

- Skor total = jumlah ketujuh kriteria (maks 100).
- Kandidat dengan kriteria 7 = 0 (risiko tinggi) tetap dicantumkan dengan peringatan — JANGAN disembunyikan, supaya reviewer bisa memutuskan.
- Kandidat yang tidak berdiri sendiri (kriteria 3 rendah) WAJIB ditandai `butuh-framing-1dtk` di `alasan` (§4.5) — tanpa tanda itu, produksi tidak tahu framing 1 detik harus ditambahkan; kandidat yang konteksnya tidak bisa ditutup framing 1 detik DITOLAK.
- Bila dua kandidat berdekatan skornya (±5), utamakan yang hook-nya lebih kuat (kriteria 1) — hook menentukan 1–3 detik pertama.
- Tulis alasan per kandidat dalam 1–2 kalimat: momen apa, mengapa skornya begitu, dan apa risikonya. Alasan kosong = kandidat belum dinilai.

### 4.7 `find_moments.py` — riset otomatis multi-sinyal `[teruji]`

Skrip `scripts/find_moments.py` (v1.0.0) menghasilkan `moments.json` dari gabungan 6 sinyal: heatmap yt-dlp, energi audio, transkrip (kepadatan kata + intonasi), tawa/teriakan/jeda-lalu-ledakan, scene change (scenedetect), dan komentar bertimestamp. Bobot tiap sinyal diatur di `config.yaml` bagian `find_moments` — bobot default adalah titik awal yang BELUM dikalibrasi (prosedur: [references/calibration.md](references/calibration.md)). Detail lengkap ada di [references/find-moments.md](references/find-moments.md).

Perintah berikut `[teruji]` (2026-12-04, 3 video lokal + 1 heatmap live):

```bash
python3 scripts/find_moments.py --url "https://www.youtube.com/watch?v=<ID>" \
    --layout v3-split --out moments.json
python3 scripts/find_moments.py --input clip.mp4 --transcript clip.srt \
    --layout v3-split --out moments.json
```

Hasil yang diharapkan `[teruji]`: `moments.json` valid + ringkasan kandidat di stdout. Uji 2026-12-04: Speed GTA 6 (17.550 dtk, heatmap saja) → 8 kandidat, puncak 1,0 jadi #1; klip lokal 46–49 dtk (SRT + audio + scene) → 2–3 kandidat valid tiap video; `--transcribe tiny` pada audio 43,5 dtk → momen puncak `He died!` jadi kandidat #1. Penilaian reviewer (agen, bukan Rams): 7/10 kandidat teratas layak klip (70%, ambang 60%) — rincian di `references/find-moments.md` §8. Video pendek (< 60 dtk) umumnya menghasilkan 2–4 kandidat, bukan 5–10 — itu sah; aturan 5–10 berlaku untuk video panjang.

## 5. Output & kriteria lulus

### 5.1 Output standar: `moments.json`

Satu file JSON per video sumber. Skema dimiliki skill ini — definisi lengkap + contoh + cara validasi ada di [references/moments-schema.md](references/moments-schema.md). Ringkasnya: `video_id`, `video_title`, `generated_at`, dan list `moments` (`start`, `end`, `score`, `alasan`, `hook`, `layout`, `risiko_hak_cipta`). Field/nama tidak boleh diubah sepihak — skema ini disepakati dengan `clip-production` yang mengonsumsinya. `find_moments.py` boleh menambah field OPSIONAL (sinyal, rubrik, potong, risiko — lihat skema §2.4); field wajib tidak berubah.

### 5.2 Serah terima ke produksi

Serahkan ke [clip-production/SKILL.md](../clip-production/SKILL.md):

- `moments.json` (5–10 kandidat terurut).
- Transkrip model `small` untuk subtitle.
- Layout yang disarankan per momen ([layouts.md](../clip-production/layouts.md)): `v3-split` (stream facecam), `vertical-crop` (produksi), `split-bagi-dua` (bicara/podcast), `blur-bg` (16:9).
- Judul, deskripsi, hashtag, playlist, dan channel tujuan (dari config).

### 5.3 Kriteria lulus (riset selesai bila semua terpenuhi)

- [ ] `moments.json` valid (lolos `python3 -m json.tool`, lihat [moments-schema.md](references/moments-schema.md)).
- [ ] 5–10 kandidat, terurut skor tertinggi dulu, tiap kandidat punya skor + alasan + hook yang disarankan + layout + risiko hak cipta.
- [ ] Tiap window memuat busur lengkap (hook–isi–penutup), tidak memotong tengah kalimat/momen.
- [ ] Tiap window self-contained atau ditandai `butuh-framing-1dtk` di `alasan` (§4.5–§4.6) — tidak ada window yang menggantung konteks.
- [ ] Durasi tiap window mematuhi minimum campaign dan maksimum platform.
- [ ] Tidak ada kandidat yang disembunyikan karena risiko hak cipta — risiko tinggi dicantumkan dengan peringatan.

## 6. Hak cipta & kebijakan

Satu sumber kebenaran: [references/policies.md](../../references/policies.md). Ringkasan yang berlaku untuk riset momen (bukan pengganti file itu):

- **Transformatif atau tidak sama sekali.** Klip harus transformatif: potongan pendek + edit sendiri (caption, reframing, pacing, konteks baru) + atribusi sumber. Repost tanpa transformasi DILARANG.
- **JANGAN menjanjikan "lolos copyright".** Content ID claim bisa muncul kapan saja; klaim ≠ strike. Klip musik live sangat rawan kena klaim melodi/lirik `[dari-repo]`. Baca notifikasi platform sebelum panik.
- **Risiko monetisasi reused/unoriginal content** (YouTube): konten template repetitif tanpa nilai tambah berisiko dinilai tidak orisinal `[perlu-verifikasi]` — variasikan hook, pacing, dan sudut pandang.
- **Musik berhak cipta tanpa izin DILARANG.** Jangan ganti audio live (campaign Whop) dengan musik. Hanya musik/SFX bebas lisensi.
- **Larangan etika (eksplisit):** tidak ada fake engagement/views; tidak ada judul/thumbnail menyesatkan; tidak ada repost tanpa transformasi; tidak ada konten AI "slop" massal; tidak ada klaim palsu di formulir; tidak ada penyimpanan/penebakan/pengiriman ulang kode login/OTP — login selalu dilakukan pemilik akun sendiri.
- **Kebijakan campaign/platform menang atas taktik growth.** Bila aturan campaign (audio live, teks wajib, durasi minimum, larangan watermark) bertentangan dengan taktik memilih momen, aturan campaign yang dipakai.

## 7. Perangkap

- **"Metode heatmap perlu dicek" — SUDAH TERTUTUP `[teruji]`.** Prosedur §4.2 terverifikasi 2026-12-04 (yt-dlp 2026.11.23): field `heatmap` ada, 100 segmen, kunci `start_time`/`end_time`/`value`.
- **Timing `base` meleset ~4,5 detik `[dari-repo]`** — window final selalu dari timing `small`, bukan `base`.
- **"40–47 detik" SUDAH TIDAK DIPAKAI untuk Shorts** — target baru 11–25 dtk + loop mulus `[perlu-verifikasi]` (data vendor; zona mati 31–90 dtk — §4.5), TAPI hanya bila campaign TIDAK mencantumkan aturan durasi — aturan durasi brief selalu menang; patuhi rentang durasi brief dan maksimum platform.
- **Views dan puncak heatmap berubah.** Contoh angka spesifik cepat basi — semuanya di lampiran bertanggal [references/examples-2026-12-03.md](references/examples-2026-12-03.md); jangan salin angka dari lampiran ke badan skill.
- **Video MrBeast: waspadai SABR itag 616 dan AV1 `[dari-repo]`** — paksa H.264 DASH; video bisa 30fps (format 299 mungkin TIDAK ada). Detail di `clip-production/SKILL.md` §2.1.
- **Puncak heatmap ≠ momen layak klip otomatis.** Puncak dari momen kontroversial/menyesatkan tetap harus lolos rubrik §4.6 dan kebijakan §6.

## 8. Referensi

- [references/moments-schema.md](references/moments-schema.md) — skema `moments.json` (pemilik: skill ini) + contoh + validasi.
- [references/find-moments.md](references/find-moments.md) — prosedur `find_moments.py`: 6 sinyal, format config, rubrik transkrip, titik potong, risiko, bukti uji `[teruji]`.
- [references/calibration.md](references/calibration.md) — prosedur kalibrasi bobot/rubrik dari `clip-performance-loop` (tanpa angka karangan).
- [references/examples-2026-12-03.md](references/examples-2026-12-03.md) — lampiran bertanggal: contoh spesifik (ID, views, puncak heatmap).
- [references/platform-specs.md](../../references/platform-specs.md) — durasi maksimum, safe zone, loudness (sumber + tanggal verifikasi).
- [references/policies.md](../../references/policies.md) — hak cipta, orisinalitas, larangan etika (satu sumber kebenaran).
- [config.example.yaml](../../config.example.yaml) — channel/akun/path (placeholder generik, bukan data asli).
- [clip-production/SKILL.md](../clip-production/SKILL.md) — pipeline render + perangkap download.
- [clip-production/layouts.md](../clip-production/layouts.md) — definisi layout (`v3-split`, `vertical-crop`, `split-bagi-dua`, `blur-bg`).
