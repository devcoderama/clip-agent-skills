# YouTube Clipping — Riset Momen Viral

Panduan riset untuk menemukan momen viral dari video / stream YouTube dan
menentukannya menjadi klip Shorts 40–47 detik. Dipakai bersama
`clip-production/SKILL.md` (render) dan `clip-production/layouts.md`
(layout).

- **Akun:** akun YouTube kamu (email yang terhubung ke channel kamu)
- **Channel:** your English clips channel (Inggris, IShowSpeed + MrBeast),
  your Indonesian clips channel (Indonesia, Windah Basudara),
  your clipping channel (Whop Clip Ship).

---

## 1. Alur riset (langkah-langkah)

1. **Cari video / stream viral** dari channel besar (lihat §4 untuk
   sumber contoh).
2. **Baca heatmap** video — puncak heatmap = momen viral (lihat §2).
3. **Unduh audio penuh** dengan yt-dlp (lihat `clip-production/SKILL.md`
   §1–§2 untuk aturan download).
4. **Transkripsi dengan Whisper** untuk mencari momen (lihat §3).
5. **Tentukan window 40–47 detik** (Shorts) di sekitar momen terbaik.
6. **Serahkan ke produksi** (`clip-production/SKILL.md`): render, subtitle,
   verifikasi frame, upload.

---

## 2. Heatmap

- Puncak heatmap = momen yang paling banyak ditonton / diulang penonton =
  kandidat momen viral.
- Baca puncak-puncak heatmap dulu sebelum mengunduh apa pun — ini
  mempersempit pencarian dari video berjam-jam menjadi beberapa kandidat
  window.
- Metode pengambilan data heatmap yang tepat: **perlu dicek**.

### Contoh

IShowSpeed — stream GTA 6 (lihat §4.1): puncak heatmap
**11759–11935 (1,000)** — momen "he died" (Speed mati dan kehilangan
semua uangnya di balapan $1M).

---

## 3. Transkripsi & pilih window

- Ekstrak segmen audio untuk transkripsi (decode, JANGAN `-c copy`):

```bash
ffmpeg -ss <start> -t <dur> -i <opus> -ac 1 -ar 16000 <out.wav>
```

- Model Whisper:
  - `"base"` = **cari momen** (cepat, cukup untuk berburu momen).
  - `"small"` = **subtitle akurat** — timing-nya yang jadi acuan.
  - **PERINGATAN:** timing model `base` bisa meleset ~4,5 detik
    (terbukti pada transkrip Cheetah). Jangan tentukan window final dari
    timing `base` saja — verifikasi dengan `small`.
- **Window: 40–47 detik** (Shorts).
- Window harus memuat satu busur lengkap: hook di awal, isi, dan penutup
  yang memuaskan (punchline / reaksi / hasil). Jangan potong di tengah
  kalimat atau di tengah momen.
- Kalau `--download-sections` gagal atau section mendarat tidak tepat,
  lihat perangkap di `clip-production/SKILL.md` §2.2
  (minta 10 detik lebih awal, pre-roll keyframe ~5 detik, dst).

---

## 4. Sumber contoh (terverifikasi 3 Des 2026)

### 4.1 IShowSpeed — GTA 6 stream

- Video: **"🔴FIRST TO MAKE $1 MILLION IN GTA 6 WINS! ft. Kai Cenat 💰"**
- ID: `91c96JtcIFg`
- Durasi: **17.550 detik**
- Views: **6,62 juta**
- Heatmap puncak: **11759–11935 (1,000)**.

### 4.2 MrBeast — top 3

| # | Video | ID | Views |
|---|---|---|---|
| 1 | Grocery | `plN7JMbadRg` | 371,1 juta |
| 2 | Cheetah | `FWAdfuPpLOc` | 295,1 juta |
| 3 | Neymar | `DZIASl9q90s` | 220,3 juta |

Catatan download MrBeast: video bisa 30fps (format 299 mungkin TIDAK ada),
waspadai SABR itag 616 dan AV1 — paksa H.264 DASH, lihat
`clip-production/SKILL.md` §2.1.

### 4.3 Windah Basudara — top 3

| # | Video | ID | Views |
|---|---|---|---|
| 1 | COD MW4 | `dkKPyVpGA6Q` | 6.187.508 |
| 2 | Among Us 3D | `4bs4NAGW00s` | 3.010.322 |
| 3 | Junji Ito | `zAbegI3c4a8` | 2.306.962 |

---

## 5. Copyright

- Edit transformatif, klip pendek, beri kredit sumber.
- **MrBeast sangat kena Content ID** — klaim kemungkinan besar
  (bukan strike; monetisasi bisa ke pemilik).
- Semua 10 Shorts yang di-upload 3 Des lolos copyright check
  ("Tidak ditemukan masalah").

---

## 6. Jadwal posting & channel

- **2x/hari (07:00 + 19:00 WIB) per channel** — dijadwalkan manual di
  YouTube Studio / IG (bukan cron posting).
- Setiap klip juga ke **Instagram Reels di jam yang sama**.
- Pembagian channel:
  - **your English clips channel** — Inggris, klip IShowSpeed + MrBeast.
  - **your Indonesian clips channel** — Indonesia, klip Windah Basudara.
  - **your clipping channel** — klip Whop Clip Ship.

---

## 7. Serah terima ke produksi

Setelah window ditentukan, serahkan ke `clip-production/SKILL.md`:

- Video sumber + window (start–end, dalam detik).
- Transkrip (model `small`) untuk subtitle.
- Layout yang dipakai (lihat `clip-production/layouts.md`):
  v3 split untuk stream ber-facecam, vertical crop untuk video produksi
  tanpa facecam, split bagi dua untuk konten bicara / podcast.
- Judul, deskripsi, hashtag, playlist, dan channel tujuan.
