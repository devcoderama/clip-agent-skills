# Kalibrasi Bobot & Rubrik `find_moments.py` — Prosedur

> **Dokumen ini HANYA prosedur. Tidak ada bobot baru di sini.**
> Bobot default `find_moments.py` adalah titik awal yang belum
> dikalibrasi (alasan proseduralnya di
> [find-moments.md](find-moments.md) §1). Bobot baru HANYA boleh
> ditetapkan lewat prosedur di bawah — mengarang angka dari dugaan
> dilarang (UPGRADE-PLAN.md risiko R8).
>
> `last_verified: 2026-12-04`.

## 1. Prinsip

- Kalibrasi = membandingkan skor momen asal (dari `moments.json`) dengan
  hasil nyata klip itu (retensi, completion, shares) di
  `clip-performance-loop`, lalu mengusulkan perubahan bobot.
- Satu klip viral ≠ pola. Jangan ubah apa pun dari 1 klip.
- **Kriteria risiko hak cipta tidak pernah diturunkan bobotnya demi
  performa** — kebijakan menang atas taktik growth
  ([policies.md](../../../references/policies.md)).
- Perubahan rubrik diputuskan dan dilakukan di skill `youtube-clipping`,
  bukan di `clip-performance-loop` (yang hanya mengusulkan).

## 2. Syarat sampel minimum (sebelum usulan apa pun valid)

1. **≥ 5 klip** dengan skor momen lengkap (ketujuh kriteria tercatat di
   `notes` metrics-log, mis. `skor-hook:16, skor-emosi:14, ...`) DAN
   metrik 7 hari (retention, completion, shares, views).
2. Klip-klip itu berasal dari **≥ 2 platform** ATAU, bila satu platform
   saja, usulan hanya berlaku untuk platform itu (jangan generalisasi).
3. Klip yang dibandingkan **sejenis** (jenis konten + campaign yang sama
   atau dicatat perbedaannya). Klip beda campaign / beda jenis konten /
   beda durasi jauh tidak dibandingkan langsung tanpa mencatat
   perbedaannya.
4. Klip gagal QA (tidak tayang, tanpa metrik) TETAP dicatat alasannya —
   jangan hanya belajar dari klip yang lolos (survivorship bias).

## 3. Langkah kalibrasi (dilakukan di review mingguan performance-loop)

1. **Kumpulkan:** untuk tiap klip, skor 7 kriteria asal + metrik 7 hari
   (retention %, completion %, shares, views). Tulis n klip + angka
   rata-rata per kriteria, dipisah kelompok atas (retention tertinggi)
   vs bawah.
2. **Bandingkan:** kriteria mana yang skornya tinggi pada klip
   ber-retention tinggi DAN rendah pada klip ber-retention rendah
   (membedakan)? Kriteria mana yang tidak membedakan (skornya sama di
   kedua kelompok)?
3. **Usulkan (tertulis sebagai USULAN — belum diterapkan):** tiap usulan
   menyebut kriteria, arah perubahan bobot (naik/turun), data pendukung
   (n klip + angka rata-rata kedua kelompok), dan contoh klipnya.
   Contoh format (angka CONTOH, bukan data):
   > "USULAN — 5 klip: kriteria 'bisa dikutip' skor 9–10 pada 3 klip
   > teratas (retention 62–71%) dan 4–5 pada 2 klip terbawah (retention
   > 38–44%) → usulkan bobot 'bisa dikutip' naik; contoh klip teratas
   > ... , terbawah ..."
4. **Terapkan HANYA bila:** usulan memenuhi §2 + disetujui pemilik repo
   (atau reviewer yang ditunjuk). Perubahan ditulis di `find_moments.py`
   (`DEFAULT_WEIGHTS` / pemetaan rubrik) + `config.example.yaml` bila
   relevan + dicatat tanggal + n sampel di `CHANGELOG.md` (oleh
   koordinator) dan di `find-moments.md` §1.
5. **Uji ulang:** setelah perubahan, jalankan `tests/test_find_moments.py`
   + 1 video nyata; pastikan tidak ada regresi (skor kandidat yang
   sudah terbukti bagus tidak jatuh drastis tanpa alasan).

## 4. Yang TIDAK valid sebagai dasar kalibrasi

- n < 5 klip.
- Satu platform lalu digeneralisasi ke semua platform.
- Tanpa angka (hanya "terasa lebih bagus").
- Dari views saja tanpa retention/completion/shares (metrik vanity:
  views tinggi + retention rendah = orang klik lalu pergi).
- Dari klip yang hook-nya menyesatkan (klik tinggi, completion rusak) —
  hook seperti itu jangan diulangi walau views-nya tinggi
  (larangan clickbait: [policies.md](../../../references/policies.md) §5).

## 5. Status saat ini

- **Belum ada kalibrasi.** n = 0 klip dengan skor lengkap + metrik 7 hari
  pada 2026-12-04. Bobot default tetap dipakai sampai §2 terpenuhi.
- Bila `clip-performance-loop` sudah punya ≥ 5 klip, mulai dari §3
  langkah 1 di review mingguan berikutnya.
