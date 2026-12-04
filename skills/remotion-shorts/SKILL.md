---
name: remotion-shorts
description: Membuat YouTube Shorts fakta unik (Indonesia) dengan Remotion + TTS — pakai saat membuat Shorts narasi fakta, kutipan, ranking, cerita, atau reaksi berkomentar, karaoke word-level, dan render vertikal 1080x1920.
version: 3.0.0
last_verified: 2026-12-04
expires: 2027-03-04
---

# Remotion Shorts — Shorts Listicle Fakta Unik

> Workflow pembuatan YouTube Shorts niche fakta unik (Indonesia) dengan
> **Remotion + TTS**. Output target: vertikal **1080x1920, 30fps, H.264 +
> AAC**. Tidak ada teknik di skill ini yang menjamin FYP/viral — yang bisa
> dilakukan adalah memaksimalkan sinyal terukur (hook 1–3 detik, retention,
> completion, rewatch) dan menjaga kualitas teknis + kepatuhan. Detail
> kebijakan: lihat `../../references/policies.md`.

## 1. Tujuan

Menghasilkan Shorts listicle ("7...") yang: hook-nya terbaca dalam ≤3 detik,
setiap scene memakai gambar yang benar-benar berbeda, narasi tersinkron
kata-per-kata (karaoke), dan lolos verifikasi frame + review reviewer
sebelum tayang publik. Sejak v3.0.0 ada **5 komposisi** (§5.6):
`FactsShort`, `QuoteShort`, `RankingShort`, `StoryShort`, `ReactionOverlay` — semua berbasis props/JSON, dibuat dari naskah.

## 2. Kapan dipakai

**Pakai saat:** membuat Shorts narasi fakta/listicle berbahasa Indonesia (misteri,
tempat terlarang, penemuan, tempat angker, teknologi retro); kutipan, ranking top-N,
cerita 3 babak, atau reaksi berkomentar; butuh karaoke word-level dan progress bar.
**Jangan pakai saat:** klip bersumber dari stream/gameplay (pakai skill `clip-production`);
campaign Whop dengan aturan audio-live (pakai skill `whop-clip-ship` — kebijakan campaign
menang atas taktik di skill ini); konten yang butuh footage asli panjang, bukan gambar statis + narasi.

## 3. Input yang dibutuhkan

| Input | Keterangan |
|---|---|
| Topik + 3–7 fakta | Tiap fakta sudah diverifikasi dari sumber tepercaya |
| `naskah-<topik>.md` | Naskah final (lihat §5 rumus naskah) |
| `sources.md` | WAJIB per video — URL sumber tiap fakta, lisensi tiap gambar, atribusi bila diperlukan (lihat §6 + `references/sources-template.md`) |
| Gambar per scene | Foto ASLI (bukan AI), satu gambar berbeda per scene (lihat §6) |
| Voice TTS | Pilihan dari tabel §7 + lisensinya sudah dicek |
| Music bed (opsional) | Hanya dari sumber berlisensi aman (lihat §8) |
| Props/JSON format | Untuk §5.6: isi `template/src/data/formats.ts` (kutipan/ranking/cerita/reaksi) dari naskah — jangan tulis data pribadi |
| Konfigurasi | Isi `config.example.yaml` → `config.yaml` (channel, path kerja, voice, preset caption) — jangan tulis data pribadi di teks skill |

## 4. Prasyarat

| Tool | Versi | Keterangan |
|---|---|---|
| Remotion | **4.0.548** | `last_verified: 2026-12-03`, `expires: 2027-03-04` [dari-repo] |
| Node | 24.x | `last_verified: 2026-12-03` [dari-repo] |
| npm | 10.9.4 | `last_verified: 2026-12-03` [dari-repo] |
| ffmpeg | 8.1.2 | Untuk resample audio + pemeriksaan output [dari-repo] |
| Browser render | Playwright Chromium (headless shell) | Diunduh otomatis oleh Remotion; **tidak perlu download Chrome manual** [dari-repo] |

Template proyek siap-clone ada di `template/` (lihat §9). Versi tool di atas
basi cepat — cek rilis terbaru sebelum memulai proyek baru bila `expires`
sudah lewat `[perlu-verifikasi]`.

## 5. Langkah

### 5.1 Tulis naskah — rumus hook → taruhan → open loop → payoff → ending loop

1. **Hook ≤3 detik:** kalimat pertama = momen paling kuat / klaim paling aneh, bukan intro ("Halo guys..."). Visual + teks hook harus bermakna tanpa suara.
2. **Taruhan jelas:** kenapa penonton harus peduli ("kalau ini benar, semua yang kamu tahu soal X salah").
3. **Open loop:** tahan jawaban / fakta paling mengejutkan sampai akhir ("nomor 1 bakal bikin kamu...").
4. **Payoff per fakta:** tiap fakta = satu klaim + satu bukti singkat (angka, nama, tahun) — tanpa bukti, fakta tidak masuk naskah.
5. **Ending loop:** kalimat akhir menyambung ke awal (pancing rewatch) atau punchline cepat. Hindari outro panjang / "terima kasih sudah menonton".

**Template hook per niche** (pilih satu, isi dengan fakta spesifik — jangan pakai mentah tanpa fakta di baliknya):

| Niche | Template hook (≤3 detik) |
|---|---|
| Misteri | "X sudah [angka] tahun tidak terpecahkan — dan jawabannya ada di [tempat]." / "Tidak ada yang boleh masuk [tempat] ini sejak [tahun]." / "Para ilmuwan baru sadar: [klaim aneh] itu benar." |
| Tempat terlarang / angker | "Tempat ini dilarang masuk — bukan karena hantu, tapi karena [alasan nyata]." / "Yang masuk [tempat] ini [tahun] tidak pernah keluar — ini faktanya." / "Satu foto dari [tempat] ini cukup untuk [konsekuensi]." |
| Teknologi retro / penemuan | "Alat dari [tahun] ini masih mengalahkan teknologi sekarang." / "Penemuan ini [angka] tahun lebih dulu dari zamannya." / "Semua orang pikir X ditemukan [tahun] — salah [angka] tahun." |

**Panjang naskah vs durasi TTS** (perkiraan, ukur ulang di audio final):

| TTS | Perkiraan durasi | Keterangan |
|---|---|---|
| Piper `length-scale 1.0` | ~14 karakter/detik — naskah 580 karakter ≈ 41,9 detik [dari-repo] | `length-scale 0.80` ≈ 35,9 detik untuk naskah yang sama [dari-repo] |
| Piper `length-scale 0.80` | ~16 karakter/detik [dari-repo] | Lebih cepat, cocok untuk hook padat |
| ElevenLabs | Bervariasi per voice/model `[perlu-verifikasi]` | Selalu ukur durasi file audio hasil render, jangan tebak dari karakter |

Target durasi mengikuti isi, bukan angka tetap: potong sependek mungkin tanpa merusak busur cerita. Batas platform: Shorts maks 3 menit (lihat `../../references/platform-specs.md`).

### 5.2 Verifikasi fakta + tulis `sources.md` (WAJIB)

- Setiap fakta di naskah harus punya sumber tepercaya (contoh: museum,
  lembaga riset, jurnal, Wikipedia sebagai titik awal — bukan satu-satunya
  sumber).
- `sources.md` per video berisi: URL sumber tiap fakta; lisensi tiap gambar (Creative Commons / domain publik / stok berlisensi); atribusi bila lisensi memintanya. Template + contoh terisi: `references/sources-template.md`.
- **Foto asli ≠ bebas pakai.** Foto jurnalistik / museum / arsip tetap punya pemegang hak cipta — cek lisensi SEBELUM dipakai, simpan buktinya di `sources.md`. Gambar tanpa lisensi yang jelas = jangan dipakai.

### 5.3 Siapkan gambar — aturan scene (mutlak)

> **Saat scene BERGANTI, GAMBAR harus berganti juga — foto yang benar-benar
> berbeda, BUKAN hanya re-zoom / re-tint foto yang sama.** Berlaku untuk
> semua Shorts fakta unik (workflow Remotion) ke depan.

- Jangan memakai foto yang sama di dua scene berurutan walau dengan zoom atau perubahan warna berbeda. Jangan memakai gambar AI. Jangan memakai gambar ber-watermark sumber. Satu gambar per scene; siapkan semua gambar SEBELUM render.

### 5.4 Buat narasi TTS (pilih dari tabel §7)

1. Render audio TTS dari naskah final (bukan draft).
2. Ukur durasi audio sebenarnya (`ffprobe`) — durasi inilah yang menentukan
   `durationInFrames` komposisi, bukan perkiraan karakter.
3. Lanjutkan ke §5.5 untuk sinkronisasi kata.

### 5.5 Sinkronisasi timing kata — `scripts/sync_words.py`

Alur wajib (jangan dilewati): resample audio ke **16 kHz mono** → `faster-whisper` word timestamps → teks tampilan diambil dari **naskah asli**, bukan dari hasil transkripsi mentah (agar ejaan benar) [dari-repo].

```bash
# [teruji] — resample dulu (lihat perangkap Whisper 16 kHz di §10); model small untuk timing final
python3 scripts/sync_words.py --audio narasi.wav --script naskah-<topik>.md --output words.json --model small --resample
```

Output `words.json` dipakai komponen karaoke di template (`template/`).
Detail pemakaian + cara uji: lihat `scripts/sync_words.py`.
**Bukti [teruji, 4 Des 2026]:** model `small` di audio TTS nyata — Piper 97 kata (35,9 dtk,
0 warning) + ElevenLabs Senandika 98 kata (42,19 dtk, 0 warning); 67 kata sejajar cocok
start-nya dalam 0,3 dtk (100%). Detail: `references/tts-id.md`; item G11 kini **tertutup**.

### 5.6 Susun komposisi (template `template/`)

- Clone `template/` (Remotion 4.0.x, komposisi 1080x1920 30fps):
  hook → kartu intro fakta → fakta → CTA.
- Struktur scene contoh: 8 scene (hook → f1a → f1b → f2a → f2b → f3a → f3b → CTA) — sesuaikan jumlah fakta, jangan dipaksakan 8 bila fakta hanya 5.
- Transisi slide **0,3 detik** antar scene (tanpa jeda hitam).
- Ken Burns (zoom/pan halus) + color grading per fakta.
- **Karaoke kata-per-kata:** maksimal **5 kata per chunk**. Kata aktif:
  kuning + diperbesar. Kata lewat: putih. Kata akan datang: abu-abu.
- **Overlay:** badge pill (nama channel dari config), pill per fakta (mis. "FAKTA 1 • UBUR-UBUR ABADI"), kartu intro fakta **0,7 detik**, progress bar (gradien + thumb), overlay angka besar (mis. "400 TAHUN").
- **Font:** Montserrat ExtraBold (judul/caption) via `@font-face` dengan file TTF lokal; muat font dengan `delayRender` / `document.fonts.load` sebelum render. **Catatan:** `loadFont` dan `Config.setChromiumOpenGl` **TIDAK ADA** di Remotion 4.0.548 — jangan pakai [dari-repo].
- **Caption di dalam safe zone:** pakai preset caption di `../../config.example.yaml` (Shorts-only tepi bawah y1500–1560; cross-post y≤1248). Detail angka + sumber: `../../references/platform-specs.md`.

**Komposisi baru v3.0.0 [teruji — render penuh 540p, 4 Des 2026]:** `QuoteShort`
(300f), `RankingShort` (60 + N×120 + 60f), `StoryShort` (N×150 + 60f),
`ReactionOverlay` (300f) — berbasis props/JSON dari `template/src/data/formats.ts`,
terdaftar di `template/src/Root.tsx`, memakai komponen Wave-A (jangan ubah).
Detail tabel + aturan komponen + frame kunci per format: `references/formats.md`.

### 5.7 Render — optimasi (RAM ketat, CPU-only)

```bash
# [teruji] — render uji 540p dulu (cepat), baru render penuh 1080p
npx remotion render src/index.ts FactsShort out/test-540.mp4 --scale=0.5 --concurrency=1 --frames=0-89 && npx remotion render src/index.ts FactsShort out/final.mp4 --concurrency=1
```

- **Concurrency 1 + `--scale=0.5` untuk uji.** RAM VM ketat (sisa ~600 MB–1,7 GB bebas); jangan jalankan render + Whisper + QA bersamaan. Cek `free -m` sebelum render.
- Waktu render uji 540p [teruji, 4 Des 2026, concurrency 1]: QuoteShort ~45 dtk, RankingShort
  ~69 dtk, StoryShort ~80 dtk, ReactionOverlay ~75 dtk. Render 1080p lebih lama — detached (nohup) + log; render ulang bila terpotong.
- Periksa output dengan `ffprobe` (durasi, 1080x1920, 30fps, H.264 + AAC) [dari-repo]; target loudness kerja -14 LUFS, true peak ≤ -1 dBTP `[perlu-verifikasi]` (lihat `../../references/platform-specs.md`).

### 5.8 Verifikasi frame (WAJIB sebelum upload)

Periksa frame kunci dan pastikan **SEMUA lolos** sebelum upload:

- Frame hook (detik pertama) — badge + judul hook terbaca tanpa suara.
- Tiap kartu intro fakta (0,7 detik) — teks tidak terpotong.
- Tiap transisi antar scene — tidak ada jeda hitam, gambar sudah berganti
  (aturan scene §5.3).
- Tiap overlay angka besar — terbaca penuh, tidak overflow.
- Frame CTA (akhir) — teks + ajakan tampil jelas.
- Format baru: Quote — kata kunci + penulis + sumber terbaca; Ranking — tiap peringkat
  (#N → #1) + CTA; Story — headline + kata kunci + karaoke (tanpa duplikasi); Reaction — panel sumber + karaoke komentar tampil.

**Tidak boleh ada:** frame hitam/kosong, teks terpotong/overflow, gambar AI, watermark sumber, atau gambar yang sama dipakai di dua scene berurutan.

**Batasan jujur `clip-qa-gate` [teruji]:** gate itu dirancang untuk klip footage — pada render
Remotion, `audio_stream` FAIL (tanpa audio TTS), `resolusi` FAIL (uji 540p), `freezedetect` FAIL
(gradien statis = "beku"). Yang harus PASS: `codec_pixfmt`, `fps`, `blackdetect`; final 1080p +
audio TTS menutup dua FAIL pertama; `freezedetect` tidak berlaku untuk motion-graphics.

### 5.9 Upload

1. Upload sebagai **PRIVATE** dulu.
2. Judul + deskripsi + tag sesuai naskah; kategori **Pendidikan (Education)**, bahasa **Indonesia**.
3. Reviewer review. Bila ditolak, hapus dan buat ulang (jangan mempublikasikan versi yang ditolak).
4. Bila disetujui, ubah visibilitas ke **Public** dan verifikasi di halaman publik (video muter normal, bukan "Video pribadi").

## 6. Output & kriteria lulus

| Output | Kriteria lulus |
|---|---|
| `naskah-<topik>.md` | Hook ≤3 dtk, taruhan jelas, open loop, payoff per fakta, ending loop |
| `sources.md` | Semua fakta + semua gambar punya URL sumber + lisensi |
| `words.json` | Timing kata dari audio 16 kHz; teks tampilan = naskah asli |
| Video final 1080x1920 30fps | `ffprobe` lolos; semua frame kunci lolos §5.8; tanpa frame hitam/teks terpotong |
| Komposisi baru §5.6 | Render penuh (frame count sesuai); frame kunci diperiksa; `tests/test_remotion.py` hijau; `mix.wav` ducking dalam ±2 dB dari target |
| Upload | PRIVATE dulu → review reviewer → baru Public; halaman publik terverifikasi muter |

**Cara mengukur (bukan klaim):** retention per detik di YouTube Studio (di mana penonton cabut), completion rate, rewatch/loop, share, komentar. Bandingkan antar video dengan SATU variabel yang diubah (mis. hook) — bukan semuanya sekaligus.

## 7. Tabel TTS — pilih voice + cek lisensinya

> Keputusan 4 Des 2026: **ElevenLabs adalah opsi TTS utama** (voice Senandika
> dipakai produksi Gen Z v3, 3 Des 2026). Perbandingan lengkap + bukti uji:
> `references/tts-id.md`. **Tidak ada TTS open-weight berlisensi permisif
> berbahasa Indonesia** (Kokoro & Qwen3-TTS tidak mencakup ID) [teruji — riset].

| Tool | Biaya | Kualitas (Indonesia) | Batasan / lisensi |
|---|---|---|---|
| **ElevenLabs** (cloud) | Berbayar / kuota akun — cek harga + kuota terbaru sebelum pakai `[perlu-verifikasi]` | Sangat natural; voice Senandika dipakai produksi [teruji] | **Periksa ketentuan lisensi voice yang dipakai** (voice kloning vs voice bawaan) sebelum dipakai di konten komersial `[perlu-verifikasi]`; jangan meniru suara orang nyata tanpa izin |
| **Piper TTS** (`rhasspy/piper`, MIT) | Gratis, offline, CPU-only | News-reader, cukup natural; `length-scale` mengatur kecepatan | Voice `id_ID-news_tts-medium` **NON-KOMERSIAL** — JANGAN pakai untuk konten monetisasi; boleh untuk draf internal / uji timing [teruji — riset] |
| **Google Cloud TTS (id-ID)** | Standard/WaveNet $4/1 jt karakter (4 jt gratis/bln); Neural2 $16/1 jt | Baik (Neural2/WaveNet); tanpa kloning suara | Ketentuan Google Cloud (komersial, bayar per pakai); daftar suara id-ID persisnya `[perlu-verifikasi]` |
| Lainnya — Libra-TTS, pocket-tts-indonesian, edge-tts | Gratis | Lihat `references/tts-id.md` | F5-TTS + Coqui XTTS v2 = NON-KOMERSIAL, JANGAN PAKAI; edge-tts gagal bila WebSocket diblokir [dari-repo] |

Aturan lisensi voice (detail: `../../references/policies.md` §3): engine boleh gratis (MIT/Apache) tapi **voice-nya bisa punya lisensi terpisah** — selalu cek lisensi voice, bukan hanya lisensi engine.

## 8. Music bed + ducking

- Hanya musik berlisensi aman (YouTube Audio Library, Pixabay, Mixkit,
  Freesound-CC0 — detail + template atribusi: `references/music-bed.md`).
  Cek lisensi PER FILE sebelum dipakai; atribusi bila lisensi memintanya.
  Jangan pernah memakai musik berhak cipta tanpa izin. Freesound CC BY-NC /
  Sampling+ DILARANG untuk komersial.
- Music bed = latar, bukan pemeran utama: volume musik **-18 s.d. -24 dB di bawah narasi** (ducking) — narasi harus tetap jelas di atas musik.
- **Ducking = volume envelope via `scripts/duck_music.py`, BUKAN `sidechaincompress`** [teruji]:
  sidechain bereaksi lambat (sidechain 1 dtk yang di-delay hanya menurunkan dialog ~1,5 dB).
  Skrip mendeteksi segmen bicara, menurunkan musik dengan faktor tetap, lalu mengukur ulang RMS
  bicara vs jeda: segmen 2 dtk → -11,5 dB (target -12 dB); segmen 1 dtk → -10,2 dB.
- Jangan menaruh musik di atas hook 3 detik pertama bila mengganggu keterbacaan hook — hook harus bekerja tanpa suara.
- Target loudness akhir: -14 LUFS, true peak ≤ -1 dBTP sebagai **target kerja** (bukan spek resmi TikTok/IG — RESEARCH §1.7 #10).

## 9. Referensi

- Spesifikasi platform (durasi, safe zone, loudness): `../../references/platform-specs.md`
- Kebijakan (hak cipta, orisinalitas, lisensi, larangan etika): `../../references/policies.md`
- Konfigurasi (channel, path, voice, preset caption): `../../config.example.yaml`
- Template proyek Remotion (bisa di-clone + di-render): `template/README.md`
- Alat sinkronisasi timing kata: `scripts/sync_words.py`; ducking musik: `scripts/duck_music.py`
- Perbandingan TTS Indonesia + bukti uji: `references/tts-id.md`
- Detail komposisi §5.6 (tabel + aturan komponen + frame kunci): `references/formats.md`
- Musik latar + template atribusi: `references/music-bed.md`
- Template + contoh `sources.md`: `references/sources-template.md`
- Test (render komposisi + sync_words nyata + ducking): `../../tests/test_remotion.py`
- Contoh komponen transisi Remotion (skill `clip-production`):
  [`../clip-production/examples/Transitions.tsx`](../clip-production/examples/Transitions.tsx).

## 10. Perangkap

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| Timing karaoke melar ~1,378x (kata terlambat) | `faster-whisper` model `"small"` mengasumsikan audio 16 kHz, sedangkan audio TTS 22,05 kHz [dari-repo] | Resample ke **16 kHz mono** SEBELUM transkripsi (`ffmpeg -i narasi.wav -ar 16000 -ac 1 narasi-16k.wav`) [dari-repo]; jalankan `scripts/sync_words.py` |
| Ejaan karaoke salah ("TARDIGRADA" jadi lain) | Teks tampilan diambil dari hasil Whisper mentah | Ambil teks tampilan dari **naskah asli**, Whisper hanya untuk timing (sudah diterapkan `sync_words.py`) |
| Render mati di tengah jalan | Mesin restart / proses terputus | Jalankan detached (nohup) + log persisten; render ulang bila terpotong [dari-repo] |
| Font tidak termuat / fallback | Font belum siap saat render | Muat dengan `delayRender` / `document.fonts.load`; jangan pakai `loadFont` (tidak ada di Remotion 4.0.548) [dari-repo] |
| TTS cloud gagal total | Layanan memakai WebSocket yang diblokir jaringanmu [dari-repo] | Pakai TTS offline (Piper) sebagai fallback; jangan mengandalkan satu layanan cloud |
| Musik menenggelamkan narasi | Music bed terlalu keras / tanpa ducking | Ducking §8 (`duck_music.py`); ukur level akhir sebelum upload |
| Karaoke / teks hilang dari frame | Elemen absolut di DALAM panel: `top` dihitung dari panel, bukan frame [teruji — ReactionOverlay] | Letakkan overlay absolut sebagai sibling panel (top dari frame), atau hitung top relatif panel |
| Teks tampil dua kali (headline + karaoke) | `StoryShort`: `scene.text` = kalimat narasi penuh [teruji] | `text` = headline pendek; narasi lengkap hanya di `words` karaoke |
| Video ditolak reviewer | Gambar sama di dua scene / teks terpotong / frame hitam | Kembali ke §5.3 + §5.8 — jangan upload versi yang ditolak |

## 11. Yang tidak boleh dilakukan

- Jangan memakai gambar AI; jangan memakai foto yang sama di dua scene berurutan (re-zoom/re-tint); jangan memakai gambar tanpa lisensi jelas.
- Jangan memakai voice Piper `news_tts` di channel monetisasi (non-komersial); jangan meniru suara orang nyata tanpa izin.
- Jangan memakai TTS cloud bila jaringannya memblokir layanannya (tanpa fallback offline).
- Jangan melewati verifikasi frame — video yang belum dicek frame-nya tidak boleh di-upload.
- Jangan mempublikasikan sebelum reviewer approve (upload pertama selalu PRIVATE).
- **Larangan etika (berlaku penuh, detail di `../../references/policies.md` §5):** tidak ada fake engagement/views; tidak ada judul menyesatkan; tidak ada repost video orang lain tanpa transformasi; tidak ada musik berhak cipta tanpa izin; tidak ada konten AI "slop" massal; tidak ada klaim palsu di formulir; tidak ada penyimpanan/penebakan/pengiriman ulang kode login/OTP — login selalu dilakukan pemegang akun sendiri.

## 12. Peringatan produksi massal — risiko tidak orisinal

Konten fakta dengan template yang repetitif (hook sama, struktur sama, visual sama, hanya fakta diganti) berisiko dinilai **tidak orisinal** oleh platform. YouTube (Channel monetization policies, dibaca 4 Des 2026 — RESEARCH §1.3): sejak 15 Jul 2025 kebijakan "repetitious content" bernama **"inauthentic content"** — konten yang "looks like it's made with a template" = tidak bisa dimonetisasi. TikTok (CG 24 Sep 2026) dan Instagram (30 Apr 2026) punya aturan setara. Checklist variasi — WAJIB sebelum render video ke-N dalam satu niche:

- [ ] Hook memakai pola berbeda dari 2 video terakhir (lihat tabel §5.1).
- [ ] Urutan fakta / sudut pandang berbeda (bukan sekadar ganti topik).
- [ ] Minimal 1 fakta dengan bukti yang kamu verifikasi sendiri dari sumber primer (bukan salin dari video/artikel lain).
- [ ] Visual: gaya grading / komposisi kartu berbeda dari video sebelumnya.
- [ ] **Format berbeda dari video sebelumnya** (ganti komposisi §5.6: Facts → Quote → Ranking → Story → Reaction) — jangan render 3 video berurutan dengan komposisi yang sama.
- [ ] Nilai tambah nyata: konteks, perbandingan angka, atau koreksi miskonsepsi — bukan sekadar membacakan daftar.
- [ ] Naskah ditulis ulang dengan kalimat sendiri, bukan template copy-paste dengan kata diganti.

Bila 3+ kotak tidak tercentang: hentikan produksi massal, variasikan dulu.
