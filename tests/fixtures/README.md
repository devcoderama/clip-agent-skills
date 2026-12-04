# Fixtures — tests/fixtures/

Set uji nyata clip-agent-skills v3 (UPGRADE-PLAN.md §3). Rencana lengkap +
kandidat ada di `docs/UPGRADE-PLAN.md` §3; file di folder ini adalah
pelaksanaannya: video sudah diunduh + diverifikasi pada 2026-12-04.

## Isi folder

| File | Keterangan |
|---|---|
| `manifest.yaml` | SATU sumber kebenaran: id, category, title, source_url, download_url, license (+ versi yang dipin), license_proof_url, attribution, sha256, size_bytes, duration_sec, resolution, fps, expected, local_only (+ local_path bila lokal). Semua nilai sha256/ukuran/durasi DIUKUR dari file yang benar-benar diunduh. |
| `fetch-fixtures.sh` | Unduh (idempotent, resume) + verifikasi sha256 + ffprobe tiap file. |
| `verify-fixtures.sh` | Cek sha256 + ffprobe tanpa mengunduh ulang. |
| `ATTRIBUTION.md` | Teks atribusi CC BY per fixture. |
| `downloads/` | Hasil unduhan (gitignored) + subtitle A1. |
| `.gitignore` | Memastikan `downloads/` + video apa pun di sini tidak ter-commit. |

## Fixture (terverifikasi 2026-12-04)

| ID | Kategori | Judul | Durasi | Resolusi | Lisensi |
|---|---|---|---|---|---|
| A1 ⭐ | podcast | Interview: Ton Roosendaal introducing Project Gooseberry (Blender Foundation) | 11:41 (701,24 dtk) | 1280×720 @25 | CC BY 3.0 |
| A3 | podcast | Dr Robyn Grant — Five things you never knew about whiskers (The Royal Society) | 5:43 (342,95 dtk) | 1920×1080 @25 | CC BY 3.0 |
| C1 | musik | Daryl Braithwaite "Love Songs" live at MEMO Music Hall | 3:17 (197,06 dtk) | 1280×720 @25 | CC BY 3.0 |
| C2 ⭐ | musik | Burn — The Grand Concerto for 24 Bassoons | 5:33 (333,47 dtk) | 1920×1080 @29,97 | CC BY 3.0 |
| B1 ⭐ | stream | IShowSpeed GTA 6 + facecam (lokal saja) | 52 dtk | 1920×1080 @60 | — (lokal, bukan CC) |
| B2 ⭐ | stream | Windah CoD + facecam (lokal saja) | 48 dtk | 1920×1080 @60 | — (lokal, bukan CC) |

- **A1** adalah fixture utama (a): wawancara 2 orang, talking-head, Q&A
  panjang, ada jeda/filler; subtitle Inggris (TimedText Commons, 110 cue,
  `downloads/a1-ton-roosendaal-gooseberry.en.srt`) = ground truth transkrip.
- **A3** = smoke test (a) — format "5 hal", momen terstruktur, paling ringan.
- **C2** adalah fixture utama (c): ensemble 24 pemain, audio polifonik live
  — menguji deteksi momen NON-vokal, kelemahan pipeline berbasis speech.
- **C1** = smoke test (c) — live audio asli, vokalis + band, paling ringan.
- **B1/B2** = file lokal saja (`local_only: true`): TIDAK diunduh, TIDAK
  di-commit, TIDAK didistribusikan. Path lokalnya ada di manifest
  (`local_path`, relatif terhadap `$HOME`). B2: transkrip ADA sebagai
  sidecar lokal (`windah-cod-subs.srt` + `windah-cod-clip-transcript.txt`,
  faster-whisper small, Indonesia) — lihat manifest.
- Alternatif lokal yang belum masuk manifest: B3 Windah Among Us
  (`~/workspace/youtube/media-reactor/windah/windah-amongus-source2.mp4`,
  45 dtk, 1080p60) — tambahkan entri manifest bila dipakai.

## Cara pakai

```bash
cd tests/fixtures

# Unduh semua fixture CC + verifikasi (idempotent; aman diulang)
./fetch-fixtures.sh

# Hanya satu fixture, atau unduh ulang paksa
./fetch-fixtures.sh --only a1
./fetch-fixtures.sh --only c2 --force

# Cek saja, tanpa mengunduh ulang (bukti akhir sebelum uji)
./verify-fixtures.sh
```

Skrip keluar 0 bila semua fixture yang diminta OK, 1 bila ada yang FAIL.
File yang FAIL jangan dipakai untuk uji. Detail tiap file (codec, sha256,
`expected`) ada di `manifest.yaml`.

Catatan lingkungan: RAM VM ketat — jalankan unduhan SATU PER SATU, jangan
paralel dengan render / Whisper / QA. Disk lapang (total fixture CC
±322 MB).

## Lisensi & atribusi

- Semua fixture CC di atas berlisensi **CC BY 3.0** (dipin per file di
  manifest; dirilis sebelum 1 Agu 2025 — YouTube baru beralih ke CC BY 4.0
  pada tanggal itu, tidak retroaktif). Bukti lisensi per file:
  `license_proof_url` di manifest (halaman Wikimedia Commons).
- Teks atribusi tiap fixture: `ATTRIBUTION.md`. Cantumkan atribusi bila
  memakai fixture ini dalam klip uji / laporan / video turunan.
- **B1/B2 bukan CC**: materi stream komersial, input uji lokal saja.
  Jangan commit, jangan distribusikan, jangan pakai di klip uji yang
  diunggah ke mana pun tanpa izin eksplisit pemilik repo.
- Video TIDAK PERNAH di-commit ke repo (ukuran besar + lisensi tiap file
  harus jelas). Yang di-commit: manifest + skrip + README + ATTRIBUTION.md.

## Cara re-download (mesin lain / file hilang)

```bash
cd tests/fixtures
rm -rf downloads/          # atau hapus file yang rusak saja
./fetch-fixtures.sh        # unduh ulang semua + verifikasi
./verify-fixtures.sh       # bukti akhir
```

Bila Commons mengganti file sumber (ukuran/sha berubah), fetch akan FAIL
verifikasi — itu disengaja. Perbarui entri di `manifest.yaml` secara
eksplisit (ukuran + sha256 + durasi baru dari file yang diunduh), jangan
longgarkan pengecekan di skrip. Fixture `local_only` harus disediakan
manual di `local_path`-nya; skrip hanya memverifikasi, tidak mengunduhnya.

## Batasan jujur

- **Tanpa podcast 2-orang-dalam-1-frame.** Semua fixture (a) adalah
  wawancara talking-head (pewawancara sering off-camera), bukan format
  podcast modern 2 orang dalam 1 frame. Uji `split-bagi-dua` pada A1
  tetap valid sebagai uji layout, tapi bukan uji speaker-switch visual
  yang sesungguhnya. Rekaman sendiri tetap opsi bila dibutuhkan
  (keputusan D1 di UPGRADE-PLAN.md §7).
- **Tanpa pop/rock modern berlisensi bebas.** Semua fixture (c) adalah
  klasik / live akustik (C2 klasik, C1 live akustik). Tidak ditemukan
  kandidat pop/rock modern yang CC-nya jelas. Klip pop komersial tetap
  hanya boleh jadi input uji lokal, tidak di-commit (keputusan D2).
- **C2 tanpa vokal/lirik** — sengaja sebagai uji ketahanan momen
  non-vokal; jangan jadikan satu-satunya fixture (c).
- **A1 pewawancara sering off-camera** — uji speaker-switch visual
  lebih lemah dibanding podcast 2 kamera.
- Klaim CC di Commons bersandar pada opsi lisensi CC di YouTube +
  review bot/manusia; template Commons memperingatkan human review
  masih diperlukan untuk video turunan. Lisensi per file dipin di
  manifest + dibuktikan tautan halamannya; bila ragu, cek ulang
  `license_proof_url` sebelum memakai fixture di publikasi.
