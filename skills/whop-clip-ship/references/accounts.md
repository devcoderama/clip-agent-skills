# Akun — Whop vs Content Rewards

> Referensi akun untuk skill `whop-clip-ship`. Semua akun sosial di sini
> adalah placeholder generik — data akun asli TIDAK BOLEH masuk repo (lihat
> `../../config.example.yaml` untuk format placeholder).
>
> **Aturan login (wajib):** login selalu dilakukan **pemilik akun sendiri**,
> bukan agent. Agent TIDAK menyimpan, menebak, atau mengirim ulang kode
> login/OTP apa pun. Bila sebuah langkah butuh login, agent memberi tahu
> langkahnya dan berhenti sampai pemilik akun menyelesaikannya.

---

## 1. Dua sistem, dua daftar akun — JEBAKAN #1

Whop dan Content Rewards menyimpan **daftar akun sosial masing-masing secara
terpisah**. Refresh TIDAK menyinkronkan keduanya.

Contoh nyata `[dari-repo]`: Whop sudah menampilkan akun TikTok / YouTube
sebagai terhubung, tapi Content Rewards masih menampilkan daftar lama dengan
status **"Masuk lagi"** untuk semua akun. Submission akan **gagal** sampai akun
dihubungkan langsung di Content Rewards.

**Selalu periksa KEDUA sisi sebelum submit:**

| Sisi | Lokasi |
|---|---|
| Content Rewards | Settings → Accounts — https://contentrewards.com/c/settings, tab Accounts |
| Whop | Settings → External Accounts — https://whop.com/@me/settings/external-accounts/ |

Akun yang mau dipakai submit harus berstatus **"Terhubung"** (centang hijau)
di **kedua** sisi. Jangan menganggap akun sudah terhubung hanya karena terlihat
terhubung di satu sisi.

### Cara memperbaiki akun "Masuk lagi" di Content Rewards

1. Buka **Content Rewards → Settings → Accounts**.
2. Hubungkan ulang akun yang berstatus "Masuk lagi" **langsung di dalam
   Content Rewards** (bukan di Whop).
3. Pastikan status berubah jadi **"Terhubung"** (centang hijau) sebelum submit.
4. Jangan hanya memperbaiki di Whop — itu tidak menyinkronkan ke Content
   Rewards.

---

## 2. Akun Whop

- Daftar / login Whop dengan akun sendiri.
- Gabung komunitas **The Clip Ship** (gratis).
- Di dalam Whop, buka app **Content Rewards**.

---

## 3. Sign-in Content Rewards — PENTING

Content Rewards adalah app **terpisah** di dalam Whop dan butuh **sign-in
email-code sendiri**.

| Hal | Fakta |
|---|---|
| Kode login Whop | Dikirim dari **no-reply@whop.com** (alamat pengirim SISTEM, bukan pribadi) |
| Kode login Content Rewards | Dikirim dari **noreply@contentrewards.com** (alamat pengirim SISTEM, bukan pribadi) |
| Masa berlaku kode | **5 menit** (kedaluwarsa cepat — segera pakai) |
| Cara sign-in paling aman | **Langsung di https://contentrewards.com/login** |

**JANGAN sign-in lewat iframe Whop.** Automated code entry ke iframe Content
Rewards di dalam Whop **TIDAK BISA** karena cross-origin (halaman Verify ada
di iframe beda origin dari tab Whop). Kalau diarahkan ke iframe, tutup dan
buka langsung `https://contentrewards.com/login`.

**Cara kerja kode yang benar:**

1. Minta kode (dari halaman login Content Rewards atau Whop).
2. Cek inbox email pengirim yang sesuai (lihat tabel di atas — cek **kedua**
   pengirim bila ragu; cek juga folder spam/promosi).
3. Masukkan 6 digit kode **sebelum 5 menit**.
4. Kalau kode kedaluwarsa, minta kode baru (jangan pakai kode lama).

**Keamanan OTP (eksplisit):**

- Agent TIDAK menyimpan kode login/OTP di file, memori, atau chat.
- Agent TIDAK menebak atau "memulihkan" digit kode dari placeholder.
- Agent TIDAK mengirim ulang kode atas nama pemilik akun.
- Kode hanya dimasukkan oleh pemilik akun sendiri, lewat mekanisme yang
  didukung (input langsung / protected reference).
- Bila pemilik akun mengirim kode ke agent (mis. ditempel di chat), agent
  TIDAK menggunakannya dan TIDAK menyimpannya — minta pemilik akun
  memasukkan sendiri, atau minta kode baru bila yang lama sudah terpapar.

---

## 4. Akun sosial yang harus terhubung

Akun sosial berikut harus terhubung ke Whop **DAN** ke Content Rewards:

- **TikTok**
- **Instagram**
- **YouTube**

Periksa statusnya di kedua sisi (lihat §1) sebelum submit pertama tiap
campaign.

---

## 5. Verifikasi Instagram via kode bio

Untuk menghubungkan Instagram ke Whop:

1. Di Whop, pilih hubungkan Instagram — Whop memberi **kode verifikasi**.
2. Tambahkan kode itu ke **bio Instagram** akun yang mau dihubungkan.
3. Kembali ke Whop, klik **Verifikasi** — Whop membaca bio dan mengonfirmasi.
4. **SETELAH terverifikasi, HAPUS kode dari bio** (bio dikembalikan seperti
   semula).

Jangan biarkan kode verifikasi tertinggal di bio — itu kode sekali pakai yang
tidak perlu dipajang.

### Mengganti akun Instagram yang terhubung

Bisa dilakukan dari Whop → Settings → External Accounts: **Disconnect** akun
lama, lalu **Connect** akun baru dan verifikasi dengan kode bio seperti di
atas. Pastikan akun baru juga dihubungkan di Content Rewards (lihat §1).

---

## 6. Sesi media sosial terlempar (login ulang)

- Login ulang dilakukan oleh **pemilik akun sendiri** — terutama TikTok
  (login via QR scan; jangan memaksa alur email/password).
- Jangan mencoba melewati verifikasi telepon / checkpoint keamanan dengan
  cara lain — hanya pemilik akun yang bisa menyelesaikannya.
- Kalau sesi hilang di tengah upload, periksa dulu apakah draf / postingan
  sudah tersimpan sebelum mengunggah ulang (hindari duplikat).

---

## 7. Referensi

- The Clip Ship (Whop): https://whop.com/theclipship/exp_gELKSum0xoWk9l/app/?type=clipping
- Content Rewards (login langsung): https://contentrewards.com/login
- Content Rewards (pengaturan akun): https://contentrewards.com/c/settings
- Whop (pengaturan akun eksternal): https://whop.com/@me/settings/external-accounts/
- Troubleshooting login/submission: `troubleshooting.md`
- Workflow lengkap: `../SKILL.md`
