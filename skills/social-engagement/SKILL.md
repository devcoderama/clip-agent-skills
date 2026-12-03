# Social Engagement — Panduan

> Engagement otomatis untuk akun kamu (`@your-account`, Instagram + Threads).
> Cron berjalan **tiap 6 jam**. Tujuannya: membalas komentar / menjawab
> pertanyaan dan mengarahkan pembeli ke link affiliate lewat self-reply.

## Aturan engagement

| Aturan | Detail |
|---|---|
| Jumlah | **Tanpa batas** — sekitar 15–20 komentar/balasan per platform per sesi |
| Self-reply link affiliate | **UNLIMITED** (balas komentar sendiri dengan link affiliate bila ada yang bertanya di mana beli) |
| Akun target | **Akun Indonesia SAJA** |
| Prioritas | **Reply-back DIDAHULUKAN** (balas dulu orang yang membalas / mengomentari kita) |
| Gaya | **ID Gen Z** / **EN casual** |
| Log | Setiap sesi dicatat di `engagement-log.md` (di `~/workspace/shopee-affiliate/`) |

## Alur sesi

1. Buka Instagram + Threads (`@your-account`, sudah login di cloud browser).
2. **Reply-back dulu:** balas komentar/balasan yang masuk ke postingan kita.
3. Cari postingan akun Indonesia yang relevan (niche produk/anime),
   beri komentar yang natural (bukan spam), dan bila ada yang bertanya
   di mana membeli, balas dengan link affiliate (self-reply).
4. Catat hasil sesi di `engagement-log.md`: jumlah reply, follow baru,
   repost, link affiliate yang dibagikan, dan masalah yang ditemui.

## Masalah umum

### Instagram memblokir komentar

- **Gejala:** setelah 1 balasan berhasil, semua komentar berikutnya gagal
  dengan pesan `"Couldn't post comment"` (pernah terjadi 3x berturut-turut
  dalam satu sesi).
- **Penanganan:** **hentikan engagement IG** sampai blokir terangkat.
  Jangan memaksa komentar berulang (memperparah blokir). Cron tetap jalan
  tiap 6 jam dan mencoba lagi; bila masih terblokir, catat di log dan
  lanjutkan ke Threads saja.
- **Yang tidak boleh:** membuat akun baru untuk menghindari blokir, atau
  memakai tool otomatis lain tanpa persetujuan pemilik akun.

### Threads — verifikasi nomor HP

- **Gejala:** setelah CAPTCHA lolos, Threads menampilkan
  `"Enter your mobile number"` lalu meminta kode SMS/WhatsApp.
  Akun juga bisa dialihkan ke `threads.com/accounts/suspended/`.
- **Penanganan:** **HANYA pemilik akun yang bisa mengisi nomor HP +
  kode.** Jangan lakukan upaya verifikasi. Cron tetap jalan tiap 6 jam
  dan mencoba lagi. Catat di log.
- **Catatan:** Threads sign-in via Instagram — **tidak ada password
  `threads.com` terpisah**. Jangan meminta password Threads.

### Facebook — SAAT INI DIJEDA

> **Status: DIJEDA.** Jangan menjalankan engagement
> atau posting Facebook sampai pemilik akun menyatakan lanjut.

- Page: **Page Facebook kamu** — dikelola partner affiliate kamu.
- **Penyebab jeda:** Meta security checkpoint ("amankan akun Anda",
  meminta security check + password baru). **HANYA pemilik akun yang bisa
  menyelesaikan** checkpoint ini.
- **Workflow posting yang TERBUKTI (untuk saat dilanjutkan nanti):**
  tempel link `s.shopee.co.id` **LANGSUNG di caption**; **JANGAN**
  pakai dialog "Tambahkan tautan produk"/Monetisasi (rusak 2/2);
  tutup kartu otomatis "Membagikan tautan afiliasi?".
- Group share ke grup-grup Facebook untuk berbagi link affiliate (contoh:
  grup berbagi affiliate Shopee) — status share bisa **"Menunggu
  persetujuan"** bila grup memoderasi postingan anggota.
- **Jangan kirim join request grup tanpa go-ahead pemilik akun.**
- Login Facebook HANYA lewat takeover pemilik akun sendiri (tanpa kartu vault).

## Yang tidak boleh dilakukan

- Jangan membalas/mengomentari dengan bahasa yang bukan ID Gen Z / EN casual.
- Jangan memposting item di luar antrean saat engagement.
- Jangan mengubah bio, jangan hapus postingan/komentar orang lain.
- Jangan meminta pemilik akun memasukkan kode/OTP ke chat.
- Jangan mengulang aksi yang sudah gagal di sesi yang sama (tunggu sesi berikutnya).

## Referensi terkait

- `../shopee-affiliate/SKILL.md` — pipeline posting otomatis (produk/konten).
- `../shopee-affiliate/linktree.md` — Linktree.
