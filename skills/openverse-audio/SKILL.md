---
name: openverse-audio
description: "Cari + unduh audio berlisensi terbuka (SFX & musik latar) via API Openverse — pakai saat butuh SFX asli pengganti sintesis, atau musik latar aman Content ID untuk Shorts dan klip."
version: 3.0.2
last_verified: 2026-12-09
expires: 2027-03-04
---

# Openverse Audio — SFX & Musik Latar Berlisensi Terbuka

> Cari + unduh audio berlisensi terbuka dari **Openverse**
> (openverse.org, WordPress Foundation) — mesin pencari media berlisensi
> terbuka. Katalog audio ~5,2 juta file: Wikimedia Commons ~4,01 juta,
> Jamendo ~645 ribu, Freesound ~592 ribu [teruji — `GET /v1/audio/stats/`,
> 4 Des 2026]. Tidak ada teknik di skill ini yang menjamin FYP/viral —
> yang dijaga adalah kepatuhan lisensi + kualitas teknis audio.

## 1. Tujuan

Mengganti SFX hasil sintesis (`synth_fallback` di skill `editing-advanced`)
dengan SFX ASLI dari Freesound, dan menyediakan musik latar (bed) yang aman
untuk konten monetisasi — semuanya dicari lewat satu API publik, tanpa API
key, tanpa menyimpan kredensial apa pun.

## 2. Kapan dipakai

**Pakai saat:** butuh SFX nyata (whoosh, thump, riser, ding, dan lain-lain)
untuk transisi/momen di Shorts atau klip; butuh bed musik untuk narasi;
mengganti satu peran `synth_fallback` dengan file unduhan berlisensi.
**Jangan pakai saat:** butuh musik/efek dari lagu komersial atau rekaman
berhak cipta (Openverse TIDAK menyediakan itu); butuh suara yang direkam
khusus (pakai TTS/sintesis/foley sendiri); butuh gambar (endpoint gambar
`/v1/images/` di luar cakupan skill ini).

## 3. Aturan lisensi — baca dulu, tanpa kecuali

Aturan lengkap + matriks lisensi + template atribusi: `references/licenses.md`.
Ringkasnya:

1. **Filter utama: `license=cc0`** (tanpa atribusi, bebas pakai) — bila
   hasilnya tipis, longgarkan ke `license_type=commercial` (buang NC).
2. **SKIP hasil yang lisensinya mengandung `nd`** (no derivatives) —
   trimming, fade, mixing, dan ducking adalah perubahan, jadi ND tidak
   boleh dipakai. **SKIP juga yang mengandung `nc`** — monetisasi YouTube
   = penggunaan komersial.
3. **BY / BY-SA: WAJIB tulis string `attribution`** (dari API, siap tempel)
   ke deskripsi video atau `CREDITS.md`. CC0/PDM tidak wajib atribusi,
   tapi tetap simpan jejaknya.
4. **Openverse TIDAK memverifikasi lisensi** — selalu buka halaman sumber
   (`foreign_landing_url`) dan pastikan lisensinya sama dengan yang
   dikembalikan API sebelum memakai file itu.
5. **Musik latar harus aman Content ID:** pilih CC0/CC-BY + atribusi, bukan
   sekadar label "bebas royalti". Sebagian trek terdaftar di Content ID —
   simpan `license_url` + `foreign_landing_url` + tanggal unduh sebagai
   bukti sengketa.

## 4. API — endpoint, parameter, batas

| Item | Nilai |
|---|---|
| Endpoint | `GET https://api.openverse.org/v1/audio/?q=...` |
| Auth | **Tanpa API key (anonim)**. Registrasi gratis opsional untuk limit lebih tinggi — registrasi dilakukan pengguna sendiri bila mau; skill ini TIDAK menyimpan kredensial apa pun |
| Rate limit anonim | ~20 req/menit, ~200 req/hari; lewat → HTTP 429 |
| `page_size` | Maks **20** untuk anonim |
| Hasil per item | `title`, `creator`, `creator_url`, `license`, `license_url`, `url` (file langsung), `foreign_landing_url`, `attribution`, `duration` (ms), `filetype`, `source`, `tags` |

Parameter yang dipakai skill ini: `q`, `license`, `license_type`,
`source`, `length`, `page_size` (detail + nilai valid:
`references/queries.md` §1).

**Dua perangkap API [teruji, 4 Des 2026] — jangan ulangi:**

- **JANGAN pakai `category=sound_effect`** — filter itu mengembalikan
  **0 hasil untuk semua query** (`q=whoosh&category=sound_effect` → 0,
  tanpa filter → 240). Sebagian besar item Freesound tidak punya kategori.
  Gantinya: `source=freesound` + `length=shortest`.
- **`license_type` hanya menerima `all` / `commercial` / `non-commercial`**
  — nilai `all-commercial` mengembalikan **HTTP 400**.

## 5. Langkah — cari → saring → cek sumber → unduh → verifikasi

### 5.1 Cari SFX

Perintah berikut [teruji] — HTTP 200, `result_count` 240, 4 Des 2026:

```bash
# [teruji] — query SFX whoosh CC0, durasi < 30 dtk, 5 hasil
curl -s --max-time 30 "https://api.openverse.org/v1/audio/?q=whoosh&license=cc0&length=shortest&page_size=5" -o whoosh.json
python3 -c "import json; d=json.load(open('whoosh.json')); print(d['result_count']); [print(r['title'],'|',r['license'],'|',r['duration'],'ms') for r in d['results']]"
```

Hasil pertama saat itu: "Deep Whoosh #1" oleh Kinoton, CC0, 3.155 dtk,
Freesound. Bila hasil tipis, ganti kata kunci dengan sinonim
(`whoosh` → `swoosh`, `swish`, `air pass`) sebelum melonggarkan filter
lisensi — jangan melonggarkan lisensi dulu.

### 5.2 Saring hasil

- Buang hasil yang `license`-nya mengandung `nc` atau `nd` — walau
  `license_type=commercial` sudah dipakai, periksa lagi per hasil
  (filter API + saringan manual = dua lapis).
- Untuk SFX: pilih durasi yang dekat dengan peran (whoosh transisi ideal
  0,3–1 dtk; riser ~0,6 dtk; thump < 0,5 dtk). Bila hasil pertama terlalu
  panjang, ambil hasil lain di halaman yang sama.
- Untuk musik: cek `license` tiap hasil — musik Jamendo umumnya `by`
  (atribusi wajib), bukan CC0. Detail: `references/queries.md` §3.

### 5.3 Cek halaman sumber (wajib)

Buka `foreign_landing_url` tiap file yang akan dipakai. Pastikan lisensi
di halaman sumber sama dengan lisensi API. Bila halaman tidak bisa dibuka
atau lisensinya berbeda/tidak jelas — **jangan pakai file itu**, ambil
hasil lain.

### 5.4 Unduh + verifikasi file

Perintah berikut [teruji] — unduh 69.196 byte, ffprobe 3,156 dtk, 4 Des 2026:

```bash
# [teruji] — unduh hasil pertama + verifikasi codec/durasi
curl -sL --max-time 60 "https://cdn.freesound.org/previews/351/351256_2247456-hq.mp3" -o whoosh.mp3
file whoosh.mp3
ffprobe -v error -show_entries stream=codec_name,codec_type,sample_rate,channels -show_entries format=duration -of default=noprint_wrappers=1 whoosh.mp3
```

Hasil yang diharapkan: `file` = MPEG layer III 44,1 kHz; `ffprobe` =
`codec_name=mp3`, `codec_type=audio`, `duration` > 0 dan cocok dengan
`duration` API (±0,1 dtk). Bila durasi 0 / codec bukan audio / unduhan
gagal — hapus file, ambil hasil lain, jangan pakai file rusak.

Catatan: field `url` adalah **preview** (Freesound: MP3 128 kbps) — cukup
untuk SFX dan bed Shorts. `alt_files` kadang berisi WAV kualitas penuh
via URL unduh Freesound [perlu-verifikasi — belum diuji karena butuh akun
Freesound].

### 5.5 Konversi ke format kerja pipeline

Perintah berikut [teruji] — WAV 48 kHz mono, 3,156 dtk, 4 Des 2026:

```bash
# [teruji] — MP3 preview -> WAV 48 kHz mono (format kerja pipeline)
ffmpeg -y -v error -i whoosh.mp3 -ar 48000 -ac 1 -c:a pcm_s16le whoosh-48k.wav
ffprobe -v error -show_entries stream=codec_name,sample_rate,channels -show_entries format=duration -of default=noprint_wrappers=1 whoosh-48k.wav
```

SFX di-mix di bawah narasi (volume 0,2–0,3; target SFX -18 s.d. -12 dB di
bawah narasi) — aturan mixing + ducking lengkap tetap di skill
`editing-advanced` (`sfx/README.md` §3), bukan di sini.

### 5.6 Simpan + catat atribusi

- Simpan file di folder kerja proyek (`sfx/kit/whoosh.wav`,
  `music/bed-ambient.wav`).
- Tulis satu baris per file di `CREDITS.md` (judul, kreator, lisensi,
  `foreign_landing_url`, tanggal unduh) — template:
  `references/queries.md` §4. Untuk BY/BY-SA, salin juga string
  `attribution` ke deskripsi video.
- Bila file masuk kit tetap: isi `file_url` (halaman sumber, BUKAN `url`
  file langsung), `sha256`, `downloaded_at`, `status: terverifikasi` di
  `assets.yaml`. Jangan isi `file_url` dengan tebakan.

## 6. SFX — mengganti `synth_fallback` di `assets.yaml`

File `sfx/assets.yaml` di skill `editing-advanced` mendaftarkan 9 peran
(whoosh, swoosh, pop, thump, hit, riser, ding, error-sting, cash-register),
semua masih `status: perlu-verifikasi` dengan `synth_fallback` dari
`synth_sfx.sh`. Pemetaan tiap peran ke query Openverse + sinonim +
contoh hasil nyata: `references/queries.md` §2.

Aturan penggantian:

1. Satu peran = satu file unduhan. `hit` memakai file `thump` yang sama —
   jangan unduh file kedua untuk `hit`.
2. `synth_fallback` tetap dipertahankan sebagai fallback (jangan hapus
   kolomnya) sampai file unduhan terverifikasi; setelah itu entri boleh
   menunjuk file unduhan sebagai sumber utama.
3. Validasi pemakaian peran oleh `clipkit.py` (`load_sfx_roles`) tidak
   berubah — nama peran tetap sama, hanya isi filenya yang kini asli.
4. Jangan ganti SEMUA peran sekaligus tanpa mendengar tiap file — satu
   peran per giliran, dengarkan preview-nya, cocokkan dengan momennya.

**SFX untuk video yang diedit AI agent (sfx-sync):** Openverse adalah
sumber SFX tambahan saat agent mengedit video — agent jago motion
graphic tapi SFX-nya sering telat/kekencangan/numpuk (Reel @dikawbo,
Des 2026). Alurnya: cari + unduh via API di skill ini, lalu tempatkan
**frame-exact** — satu suara tepat di frame kejadian, volume pas —
lihat `editing-advanced/references/teknik-o.md` § "Penempatan
frame-exact (sfx-sync)". **Peringatan lisensi untuk proyek monetisasi:**
aturan §3 WAJIB dipatuhi — lisensi tiap file beda-beda (ada yang wajib
atribusi, ada yang tidak boleh komersial); cek tiap file sebelum dipakai,
jangan pakai file NC/ND untuk video yang dimonetisasi.

## 7. Musik latar (bed)

- Cari lewat `source=jamendo` + `license_type=commercial`, panjang
  `short`/`medium` (≥ durasi video). Query awal per suasana:
  `references/queries.md` §3.
- Pilih CC0 bila ada; bila hanya ada BY, tulis atribusi. Jangan pakai
  trek yang lisensinya tidak jelas walau suaranya paling cocok.
- Level bed -18 s.d. -24 dB di bawah narasi; ducking via volume envelope
  (bukan `sidechaincompress`); target loudness akhir -14 LUFS, true peak
  ≤ -1 dBTP sebagai target kerja [perlu-verifikasi]. Detail pemilihan
  trek + fallback bila tidak ada yang cocok: `references/music-bed.md`.
- Jangan taruh musik di atas hook 3 detik pertama bila mengganggu
  keterbacaan hook.

## 8. Smoke test (wajib jalan sebelum klaim skill ini siap)

Skrip `scripts/smoke_test.py` (stdlib saja, tanpa API key) mengetes tiga
hal: (1) query live `q=whoosh&license=cc0&length=shortest&page_size=5` →
HTTP 200 + `result_count` > 0 + tiap hasil punya `url` dan `license`;
(2) aturan filter lisensi offline (9 kasus: cc0/by/by-sa/pdm lolos,
nc/nd ditolak); (3) unduh hasil pertama + verifikasi `file` + `ffprobe`
(codec audio, durasi > 0). API kadang 504 — skrip retry 3x (jeda 5/10/20
dtk); bila API tetap down, exit code 2 = network-dependent, laporkan
status HTTP pastinya, JANGAN klaim lolos.

Perintah berikut [teruji] — exit 0, 4 Des 2026:

```bash
# [teruji] — jalankan dari folder skill; --keep menyimpan file unduhan
python3 scripts/smoke_test.py --out-dir ./smoke-out --keep
```

Bukti jalan [teruji, 4 Des 2026]: HTTP 200, `result_count` 240, 5 hasil,
pertama "Deep Whoosh #1" (Kinoton, CC0, 3.155 dtk); 9/9 kasus lisensi OK;
unduh 69.196 byte; `file` = MPEG ADTS layer III 128 kbps 44,1 kHz;
`ffprobe` = mp3/audio, durasi 3,156 dtk; exit 0.

## 9. Output & kriteria lulus

| Output | Kriteria lulus |
|---|---|
| File SFX/musik di folder proyek | `ffprobe` lolos (codec audio, durasi > 0, cocok dengan API ±0,1 dtk) |
| `CREDITS.md` per proyek | Tiap file: judul, kreator, lisensi, `foreign_landing_url`, tanggal unduh; BY/BY-SA + string `attribution` di deskripsi video |
| Entri `assets.yaml` (bila masuk kit) | `file_url` = halaman sumber yang dibuka, `sha256` terisi, `status: terverifikasi` |
| Smoke test | `scripts/smoke_test.py` exit 0 (atau exit 2 dengan status HTTP dilaporkan, bukan diklaim lolos) |

## 10. Referensi

- Aturan lisensi + matriks + template atribusi: `references/licenses.md`
- Pemetaan peran SFX → query + query musik + cara simpan: `references/queries.md`
- Memilih trek bed + level + fallback: `references/music-bed.md`
- Smoke test (query live + filter lisensi + unduh + ffprobe): `scripts/smoke_test.py`
- API Openverse: https://api.openverse.org/v1/audio/ — katalog: https://openverse.org
- Aturan mixing + ducking SFX: skill `editing-advanced` (`sfx/README.md` §3);
  ducking musik bed: skill `remotion-shorts` §8

## 11. Perangkap

| Gejala | Penyebab | Perbaikan |
|---|---|---|
| Query mengembalikan 0 hasil padahal katalog jutaan file | `category=sound_effect` dipakai [teruji] | Hapus `category`; pakai `source=freesound` + `length=shortest` (§4) |
| HTTP 400 dari API | `license_type=all-commercial` bukan nilai valid [teruji] | Pakai `all`, `commercial`, atau `non-commercial` |
| HTTP 429 | Rate limit anonim terlampaui (~20/menit, ~200/hari) | Berhenti, tunggu; jangan loop query. Registrasi gratis (pengguna sendiri) menaikkan limit |
| HTTP 504 sesekali | API Openverse kadang timeout | Retry 3x dengan jeda (sudah di `smoke_test.py`); bila tetap down, laporkan statusnya |
| `result_count` selalu 240 | Nilai yang dikembalikan API tampak dibatasi [teruji — beberapa query berbeda sama-sama 240] | Jangan andalkan `result_count` sebagai total katalog; telusuri via `page` |
| Hasil musik `category=music` berlisensi `by-nc-nd` | Filter kategori tidak menyaring lisensi [teruji] | Selalu saring `license` per hasil (§5.2) — jangan percaya kategori |
| File unduhan bunyinya "berbeda" dari preview | `url` = preview MP3 128 kbps, bukan master | Untuk kualitas penuh cek `alt_files` / halaman sumber [perlu-verifikasi] |
| Klaim Content ID muncul | Trek terdaftar di Content ID walau CC-BY | Ajukan sengketa dengan `license_url` + `foreign_landing_url` + tanggal unduh |

## 12. Yang tidak boleh dilakukan

- Jangan memakai hasil berlisensi NC atau ND di konten monetisasi — walau
  atribusi ditulis, walau hanya dipakai 1 detik.
- Jangan memakai file tanpa membuka `foreign_landing_url`-nya dulu.
- Jangan mendaftarkan audio Openverse ke Content ID atas nama sendiri, dan
  jangan mengunggah ulang file audio standalone sebagai milik channel.
- Jangan menyimpan API key / token / kredensial apa pun di skill ini —
  API dipakai anonim; registrasi (bila mau) dilakukan pengguna sendiri.
- Jangan mengklaim file "aman" hanya karena ketemu di Openverse — yang
  menentukan adalah lisensi di halaman sumber + atribusi yang ditulis.
- Jangan menghapus `synth_fallback` dari `assets.yaml` sebelum file
  penggantinya terverifikasi (§6).
