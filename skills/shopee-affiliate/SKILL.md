# Shopee Affiliate — Pipeline Posting Otomatis

> Panduan lengkap pipeline posting otomatis Shopee Affiliate untuk akun
> Instagram + Threads kamu (`@your-account`). Satu postingan per run, rotasi 1:1
> produk ↔ konten, dengan rekonsiliasi sebelum posting agar tidak ada
> duplikat.

## Prasyarat

### Aturan sumber link (mutlak)

- **SEMUA link affiliate berasal dari Facebook "Kemitraan afiliasi" milik
  partner affiliate kamu.** Tidak ada sumber link lain.
- **ID affiliate partner kamu: `an_XXXXXXXXXXX`** (contoh format — ganti
  dengan ID affiliate kamu sendiri).
- Verifikasi sebuah link affiliate sebelum dipakai:

  ```bash
  curl -s "<URL s.shopee.co.id>" | grep -o 'utm_source=an_[0-9]*'
  # harus keluar: utm_source=an_XXXXXXXXXXX (ID affiliate kamu sendiri)
  ```

- **Login Shopee Affiliate dalam keadaan LOGGED OUT atas perintah pemilik
  akun.** Produk hanya berasal dari pemilik akun / partner affiliate kamu.
  **JANGAN login ulang Shopee tanpa instruksi pemilik akun.**

### Akun

| Platform | Akun | Keterangan |
|---|---|---|
| Instagram | `@your-account` | Login di cloud browser |
| Threads | `@your-account` | Login di cloud browser (sign-in via Instagram) |
| Linktree | https://linktr.ee/your-username | Ganti dengan halaman Linktree kamu |

### Diversifikasi konten

Pemilik akun menyetujui: konten tidak harus selalu affiliate —
boleh posting poster anime yang sedang viral, atau membahas alur anime,
film, ataupun donghua. Inilah alasan antrean dibagi dua: **produk** dan
**konten**.

## Struktur antrean

Semua file antrean berada di `~/workspace/shopee-affiliate/`:

| File | Isi |
|---|---|
| `queue.json` | Antrean produk + state global (`last_posted_type`, `last_posted_at`, `last_posted_slug`) |
| `content-queue.json` | Antrean konten (poster anime / pembahasan alur) |
| `products/<slug>/captions.md` | Per produk: affiliate link, path gambar, judul Linktree, caption IG persis, teks Threads persis, teks reply persis |
| `content/<slug>/captions.md` | Per konten: path gambar poster, caption IG persis, teks Threads persis |

### `queue.json` — field penting

| Field | Arti |
|---|---|
| `last_posted_type` | `"product"` atau `"content"` — tipe postingan terakhir |
| `last_posted_at` | Waktu posting terakhir (WIB, format ISO) |
| `last_posted_slug` | Slug item terakhir yang diposting |
| Per produk: `status` | `"pending"` atau `"posted"` |
| Per produk: `ig_url`, `threads_url`, `reply_url` | URL hasil posting (diisi setelah terbit) |
| Per produk: `linktree` | `true` bila link sudah ada di Linktree |

## Rotasi 1:1

Cron berjalan **tiap 3 jam, SATU postingan per run**.

- `last_posted_type == "product"` → run ini posting **KONTEN**.
- `last_posted_type == "content"` → run ini posting **PRODUK**.
- Kalau satu antrean habis, posting dari antrean satunya sampai
  dua-duanya habis.
- Kalau dua-duanya habis: **jangan posting apa pun**, laporkan
  "antrean kosong, produk dan konten sudah habis" supaya job bisa
  dihapus/diperbarui.

## Langkah per run — PRODUK

Ambil produk **PERTAMA** yang `status`-nya bukan `"posted"`.

### 1. Baca captions

Baca `products/<slug>/captions.md`. Di sana ada:

- affiliate link (`s.shopee.co.id/...`)
- path gambar produk
- judul Linktree
- caption IG persis
- teks Threads persis
- teks reply persis (berisi link affiliate)

**Pakai teks itu VERBATIM, jangan diubah.**

### 2. Rekonsiliasi — WAJIB sebelum posting

Jangan posting ulang bagian yang sudah ada. Duplikat lebih buruk
daripada telat.

| Bagian | Cara cek |
|---|---|
| IG | Kalau `queue.json` sudah punya `ig_url`, cek apakah postingan IG itu masih ada. Masih ada → **LEWATI posting IG**. Sudah tidak ada (dihapus) → posting IG. |
| Threads | Sama: kalau `threads_url` ada dan postingan masih ada → **LEWATI**. Kalau sudah tidak ada → posting. |
| Linktree | Cek halaman publik Linktree kamu (https://linktr.ee/your-username) sudah menampilkan judul link produk ini. Sudah ada → **LEWATI**. Belum ada → tambahkan. |

**Posting HANYA bagian yang masih hilang.**

### 3. Posting

| Tujuan | Cara |
|---|---|
| Instagram | Postingan foto baru dengan gambar produk + caption persis |
| Threads | Postingan baru dengan gambar produk + teks persis, lalu **REPLY PERTAMA** dengan teks reply persis (berisi link affiliate) |
| Linktree | Tambahkan link baru (judul + URL affiliate). **JANGAN hapus link yang sudah ada.** Verifikasi halaman publik. Detail: lihat `linktree.md` |

### 4. Verifikasi + update queue

- Verifikasi **tiap URL** hasil posting (buka halaman publiknya).
- Update `queue.json`: status produk jadi `"posted"`, isi `ig_url` /
  `threads_url` / `reply_url` / `linktree=true`, update
  `last_posted_at` (WIB, format ISO), `last_posted_slug`, dan
  `last_posted_type="product"`.
- **Tulis file secara atomik** (tulis ke file temp lalu pindah).

## Langkah per run — KONTEN

Ambil konten **PERTAMA** yang `status`-nya bukan `"posted"`.

### 1. Baca captions

Baca `content/<slug>/captions.md`. Di sana ada:

- path gambar poster
- caption IG persis
- teks Threads persis

**Pakai VERBATIM.**

### 2. Posting

| Tujuan | Cara |
|---|---|
| Instagram | Postingan foto baru dengan gambar poster + caption persis |
| Threads | Postingan baru dengan gambar poster + teks persis |

**TIDAK ADA affiliate link, TIDAK ADA Linktree, TIDAK ADA reply
berisi link.**

### 3. Verifikasi + update queue

- Verifikasi kedua URL.
- Update `content-queue.json`: status konten jadi `"posted"`, isi
  `ig_url` + `threads_url`.
- Update `queue.json`: `last_posted_at` (WIB ISO), `last_posted_slug`
  (slug konten), `last_posted_type="content"`.
- Tulis atomik.

## Aturan penting

- **SATU postingan per run.** Jangan pernah posting dua item dalam satu run.
- **Jangan pernah posting ulang bagian yang sudah ada** (cek dulu —
  duplikat lebih buruk daripada telat).
- Kalau satu langkah gagal, laporkan **LANGKAH mana yang gagal dan
  STATE saat itu** (apa yang sudah terbit, apa yang belum).
- **JANGAN retry posting yang sama di run yang sama** — biarkan run
  berikutnya yang menangani, supaya tidak duplikat.
- Jangan edit `MEMORY.md`.
- Jangan ubah bio Instagram, jangan hapus postingan lain, jangan posting
  item di luar antrean.

## Laporan akhir run

Setiap run melaporkan:

- Tipe (produk/konten) + judul
- URL IG
- URL Threads
- Untuk produk: URL reply + status Linktree
- Berapa item tersisa di tiap antrean
- Kalau dua antrean sudah kosong, katakan dengan jelas

## Troubleshooting

| Masalah | Penanganan |
|---|---|
| Threads dialihkan ke `threads.com/accounts/suspended/` dan minta verifikasi nomor HP (kode SMS/WhatsApp) | **HANYA pemilik akun yang bisa mengisi.** Jangan lakukan upaya verifikasi. Biarkan item tetap `pending` untuk bagian Threads; run berikutnya hanya memposting bagian Threads (IG tidak diulang). Cron tetap jalan tiap 3 jam dan mencoba lagi. |
| Browser minta login / 2FA baru saat posting | **BERHENTI dan laporkan.** Jangan minta login atau kode baru. |
| IG/Threads memblokir komentar | Itu masalah engagement, bukan posting — lihat `../social-engagement/SKILL.md`. Posting foto/Threads biasanya tetap jalan; laporkan bila posting ikut terblokir. |
| Antrean kosong | Laporkan "antrean kosong" — jangan posting apa pun. Isi ulang antrean hanya atas persetujuan pemilik akun (produk baru harus berasal dari partner affiliate kamu). |
| Link affiliate tidak lolos verifikasi `utm_source` | Jangan pakai link itu. Minta link baru dari partner affiliate kamu. |

## Referensi terkait

- `linktree.md` — panduan Linktree (tambah link, verifikasi halaman publik).
- `../social-engagement/SKILL.md` — engagement (komentar/balasan), blokir komentar IG, verifikasi HP Threads, Facebook (dijeda).
