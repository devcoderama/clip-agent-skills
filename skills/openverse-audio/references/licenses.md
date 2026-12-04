# Lisensi — aturan keras skill openverse-audio

> Ringkasan aturan lisensi untuk audio Openverse. Bukan nasihat hukum —
> bila ragu soal satu file, jangan pakai file itu.

## 1. Matriks lisensi (yang muncul di API)

| Lisensi | Komersial (monetisasi YouTube) | Boleh trim/mix | Atribusi wajib |
|---|---|---|---|
| `cc0` (CC0 1.0) | Ya | Ya | Tidak |
| `pdm` (Public Domain Mark) | Ya | Ya | Tidak |
| `by` (CC BY) | Ya | Ya | **Ya** |
| `by-sa` (CC BY-SA) | Ya | Ya | **Ya** |
| `by-nc` / `by-nc-sa` | **Tidak** | Ya | Ya |
| `by-nd` / `by-nc-nd` | **Tidak** (nd) / Ya-bukan-komersial | **Tidak** | Ya |

Aturan saring (diterapkan `scripts/smoke_test.py` fungsi `is_usable_commercial`):

1. **Tolak apa pun yang mengandung `nc`** — monetisasi YouTube = penggunaan
   komersial. NC tidak boleh dipakai di konten monetisasi, walau atribusi ditulis.
2. **Tolak apa pun yang mengandung `nd`** — trimming, fade, mixing, dan
   ducking adalah perubahan (derivative). ND melarang perubahan.
3. **Pilihan utama: `cc0`** — tanpa atribusi, tanpa syarat turunan.
   Pilihan kedua: `by` / `by-sa` **dengan atribusi tertulis**.
4. **BY-SA:** karya turunan (video yang memakai audio itu) harus dibagikan
   dengan lisensi yang sama/kompatibel bila didistribusikan sebagai karya
   turunan — untuk Shorts/klip, cukup tulis atribusi; bila mempublikasikan
   ulang file audio-nya sendiri, cek ketentuan ShareAlike dulu.

## 2. Atribusi — tempel string API apa adanya

Tiap hasil API membawa field `attribution` (string siap tempel). Contoh nyata
[teruji, 4 Des 2026]:

> "Deep Whoosh #1" by Kinoton is marked with CC0 1.0. To view the terms,
> visit https://creativecommons.org/publicdomain/zero/1.0/.

Ke mana ditempel:

- **BY / BY-SA:** WAJIB — deskripsi video (YouTube/IG/TikTok) atau file
  `CREDITS.md` per proyek. Satu baris per file audio.
- **CC0 / PDM:** tidak wajib, tapi tetap simpan di `CREDITS.md` sebagai
  jejak (berguna bila kena klaim).
- Template baris `CREDITS.md` (lihat juga `references/queries.md` §4):

```text
- whoosh.wav — "Deep Whoosh #1" by Kinoton, CC0 1.0,
  sumber: https://freesound.org/people/Kinoton/sounds/351256,
  diunduh: 2026-12-04, via Openverse
```

## 3. Openverse TIDAK memverifikasi lisensi

Ketentuan Openverse: platform ini mesin pencari metadata — lisensi yang
tercantum berasal dari sumber (Freesound/Jamendo/Wikimedia) dan **tidak
diverifikasi** oleh Openverse. Sebelum pakai satu file:

1. Buka `foreign_landing_url` (halaman sumber) — pastikan lisensi di sana
   sama dengan yang dikembalikan API.
2. Bila halaman sumber tidak bisa dibuka / lisensinya berbeda / tidak jelas:
   **jangan pakai file itu**, cari hasil lain.
3. Simpan `foreign_landing_url` + `license_url` + tanggal unduh di
   `CREDITS.md` / `assets.yaml` sebagai bukti.

## 4. Musik latar vs Content ID

- "Bebas royalti" ≠ aman Content ID. Pilih **CC0 / CC-BY + atribusi**,
  bukan sekadar label "royalty-free" dari situs lain.
- Sebagian trek (terutama dari Jamendo) terdaftar di Content ID oleh
  pemegang haknya — klaim bisa muncul walau lisensinya CC-BY. Bila kena
  klaim: ajukan sengketa dengan tautan `license_url` + `foreign_landing_url`
  + tanggal unduh sebagai bukti.
- Jangan pernah mendaftarkan audio Openverse ke Content ID atas nama sendiri,
  dan jangan mengunggah ulang file audio standalone sebagai "milik" channel.
- Untuk bed musik, preferensi: CC0 dulu; BY bila tidak ada CC0 yang cocok
  (atribusi wajib). Detail pemilihan: `references/music-bed.md`.
