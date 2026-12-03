# Troubleshooting — Whop Clip Ship

> Dirapikan dari SKILL.md lama §6.1–§6.8. Semua perbaikan di sini
> `[dari-repo]` (pengamatan lapangan, belum diuji ulang) kecuali dinyatakan
> lain. Bila perbaikan tidak berhasil, laporkan apa adanya — jangan retry
> membabi buta di run yang sama bila kegagalan butuh tindakan pemilik akun
> (login, checkpoint, OTP).

---

## 6.1 Sesi Whop / Content Rewards kadaluarsa

**Gejala:** diminta login lagi, halaman kosong, atau tindakan gagal tanpa
pesan jelas.

**Perbaikan:**

1. Sign-in ulang **langsung di https://contentrewards.com/login** (bukan
   lewat iframe Whop).
2. Minta kode baru (kode lama kedaluwarsa dalam 5 menit).
3. Cek inbox pengirim yang benar (Whop: `no-reply@whop.com`; Content
   Rewards: `noreply@contentrewards.com` — keduanya alamat pengirim SISTEM,
   bukan pribadi).
4. Kalau login Whop juga terlempar, login ulang Whop dulu, baru Content
   Rewards.

Login dilakukan pemilik akun sendiri — lihat `accounts.md` §3.

---

## 6.2 Akun berstatus "Masuk lagi" di Content Rewards

**Gejala:** submission gagal, atau akun tidak bisa dipilih di form — padahal
di Whop akun terlihat terhubung.

**Penyebab:** daftar akun Whop dan Content Rewards **terpisah**
(lihat `accounts.md` §1).

**Perbaikan:**

1. Buka Content Rewards → Settings → Accounts.
2. Hubungkan ulang akun yang berstatus "Masuk lagi" **langsung di dalam
   Content Rewards**.
3. Pastikan status berubah jadi **"Terhubung"** (centang hijau) sebelum submit.
4. Jangan hanya memperbaiki di Whop — itu tidak menyinkronkan ke Content
   Rewards.

---

## 6.3 Kode verifikasi tidak masuk / kedaluwarsa

**Perbaikan:**

1. Pastikan kamu mengecek **pengirim yang benar** (lihat tabel di
   `accounts.md` §3 — Whop dan Content Rewards memakai pengirim berbeda).
2. Cek folder spam / promosi.
3. Kode hanya berlaku **5 menit** — kalau sudah lewat, minta kode baru.
4. Jangan memakai kode dari email yang sudah lama.
5. Agent TIDAK boleh menebak, menyimpan, atau mengirim ulang kode — pemilik
   akun yang meminta kode baru dan memasukkannya sendiri.

---

## 6.4 Klip tidak muncul di pemilih klip (clip picker)

**Gejala:** di form submission, klip yang sudah diposting tidak ada di daftar
pemilih — terutama sering terjadi untuk **YouTube**.

**Perbaikan (terbukti `[dari-repo]`):**

1. Batalkan pilihan pemilih klip.
2. **Tempel URL publik klip langsung di kotak tautan** form.
3. Kirim seperti biasa. Dialog "Klip terkirim" menandakan berhasil.
4. Verifikasi di daftar Kiriman (https://contentrewards.com/c/submissions) —
   submission harus muncul dengan status MENUNGGU REVIEW.

---

## 6.5 Submission gagal padahal akun terlihat terhubung

**Perbaikan:**

1. Periksa status akun di **Content Rewards → Settings → Accounts** (bukan
   hanya di Whop) — lihat 6.2.
2. Pastikan klip diposting di akun yang **sama** dengan akun yang dipilih di
   form.
3. Pastikan klip diposting **publik** (bukan privat / draf).
4. Coba lagi setelah akun dipastikan "Terhubung".

---

## 6.6 Klip kena klaim Content ID (YouTube)

**Gejala:** YouTube menampilkan "Konten yang diklaim ditemukan" (mis. klaim
melodi/lirik lagu).

**Yang perlu diketahui:**

- Klaim **bukan teguran hak cipta** (bukan strike).
- Umumnya **tidak ada dampak pada jangkauan/visibilitas** video dan tidak ada
  dampak pada channel — YouTube menulis "Video ini dapat dilihat sesuai
  dengan setelan Anda".
- Klaim **tidak menghalangi penerbitan** dan tidak menghalangi submission ke
  Whop.
- **Namun:** klaim berarti pendapatan iklan YouTube (bila ada) pergi ke
  pemegang hak — pembayaran Whop (per 1K views) tetap terpisah dan tidak
  terpengaruh.
- YouTube mengingatkan hasil pemeriksaan **tidak bersifat final** — masalah
  bisa muncul di masa mendatang. Catat klaimnya dan pantau.

---

## 6.7 Video ditolak / tidak dibayar

**Periksa dulu hal-hal ini (penyebab penolakan paling umum):**

- Apakah footage berasal dari folder yang disetujui? (Sumber di luar folder
  = ditolak.)
- Apakah audio live ditutup musik padahal brief melarang?
- Apakah ada watermark? (Kecuali yang diizinkan campaign.)
- Apakah on-screen text ada? (Bila wajib.)
- Apakah klip yang sama diposting lintas platform padahal campaign melarang?
- Apakah video diposting lebih dari 1x per platform (termasuk repost dengan
  edit berbeda)?
- Apakah ada konten AI / deepfake?
- Apakah judul menyesatkan / sama untuk semua klip?

Sebelum submit berikutnya, jalankan preflight agar penolakan yang bisa
dicek mesin tertangkap lebih awal:

```bash
python3 ../scripts/preflight.py clip.json
```

Kalau semua sudah benar tapi tetap ditolak, alasan penolakan spesifik
**perlu dicek di campaign** (detail rejection criteria terkunci sampai join —
dan alasan tiap penolakan biasanya tampil di daftar Kiriman).

---

## 6.8 Sesi media sosial terlempar saat posting

**Perbaikan:**

- Login ulang dilakukan oleh **pemilik akun sendiri** (terutama TikTok —
  login via QR scan; jangan memaksa alur email/password).
- Jangan mencoba melewati verifikasi telepon / checkpoint keamanan dengan
  cara lain — hanya pemilik akun yang bisa menyelesaikannya.
- Kalau sesi hilang di tengah upload, periksa dulu apakah draf / postingan
  sudah tersimpan sebelum mengunggah ulang (hindari duplikat).

---

## Referensi

- Akun & login: `accounts.md`
- Workflow lengkap: `../SKILL.md`
- Aturan per campaign: `../campaign-rules.md`
- Content Rewards (daftar Kiriman): https://contentrewards.com/c/submissions
