# Campaign Rules — §0 Koreksi Penting (cek live 4 Des 2026)

> Dipecah dari `campaign-rules.md` (12 Des 2026, file induk kepanjangan).
> Isi tidak diubah; nomor § sama seperti di file induk.

## 0. Koreksi penting — cek live 4 Desember 2026

**Catatan bertanggal 2026-12-04 (menarik rekomendasi AUDIT.md §12c):**

Audit 3 Des 2026 merekomendasikan campaign Mumford & Sons / Chris Stapleton
dipindah ke `archive/` karena deadline brief-nya (31 Mei 2026) sudah lewat.
**Rekomendasi itu SALAH dan ditarik.** Cek live halaman publik Content
Rewards pada 4 Des 2026 00:10 WIB (tanpa login) membuktikan:

- **Mumford & Sons / Chris Stapleton: AKTIF** — status "Menerima klip",
  diluncurkan 1 minggu lalu. Anggaran terpakai naik $2.693 → $2.782 dalam
  sehari, dan jumlah kreator naik 56 → 58. Campaign yang sudah mati tidak
  menerima klip dan anggarannya tidak bergerak.
- **Ella Langley x Kameron Marlowe: AKTIF** — diluncurkan 2 bulan lalu,
  kreator naik 29 → 30.
- **Slash: AKTIF** — diluncurkan 3 hari lalu, 5 kreator.

**Kesalahan audit:** tanggal 31 Mei 2026 di brief lama dipakai sebagai dasar
arsip, padahal halaman campaign TIDAK menampilkan tanggal deadline sama sekali
— dan campaign-nya live, menerima klip, dan budget-nya terus terpakai.
Pelajaran: **deadline brief lama TIDAK BISA dipakai sebagai dasar arsip
tanpa cek live halaman campaign.** Sejak koreksi ini, tiap blok campaign di
bawah memakai `status:` + `last_verified:` + `expires:` — dan `expires:`
ditulis `[perlu-verifikasi]` bila tanggalnya tidak tercantum di halaman
publik maupun brief. Sampai ada bukti lain, ketiga campaign diperlakukan
sebagai **"aktif sampai anggaran habis"**.

Yang TIDAK bisa dicek tanpa login (tetap `[perlu-verifikasi]`): status
join/submission akun sendiri, dan formulir aplikasi Slash. Jangan minta
OTP/login ke siapa pun untuk mengeceknya.

**Tidak ada campaign yang diarsip di ronde ini.** Folder `archive/` dibuat
siap pakai (lihat `archive/README.md`) untuk campaign yang benar-benar sudah
berakhir — dibuktikan cek live, bukan dari tanggal brief lama.

**Refresh 4 Des 2026 02:39 WIB (cek ulang halaman publik Content Rewards,
tanpa login — crawl langsung, bukan dari ingatan):**

- **Mumford: AKTIF, menerima klip** — terpakai $2.782 → **$2.785**, sisa
  **$9.646** (total $12.431, min $3, maks $600, rate $2/1K, 58 kreator).
  ClippingAlpha (cermin halaman yang sama, crawl 3 Des 19:17 UTC):
  sisa $9.645, laju bakar ~$58/hari → sisa budget ~52 hari (proyeksi,
  BUKAN deadline), $1.265 dibayar ke clipper dalam 7 hari.
- **Ella: AKTIF, menerima klip** — terpakai $1.666 → **$1.673**, sisa
  **$2.471** (total $4.144, min $4,50, maks $400, rate $3/1K, kreator
  30 → **31**). ClippingAlpha: sisa $2.477, laju bakar ~$46/hari → sisa
  budget ~38 hari (proyeksi, BUKAN deadline), $429 dibayar dalam 7 hari.
- **Slash: MASIH LIVE menurut ClippingAlpha** ("Slash · Press Circuit
  Clips", $3/1K) — TAPI budget diperkirakan habis **~2–3 hari** pada laju
  bakar saat ini. Angka repo (terpakai $1.060, sisa $765, 5 kreator)
  **[perlu-verifikasi]**: URL halaman Content Rewards Slash tidak ada di
  repo sehingga sisa budget/creator tidak bisa dicek ulang dari sumber
  primer. Jangan kerjakan Slash tanpa cek live dulu.
- **Fee platform 10% (baru dicatat):** payout di dokumen ini adalah BRUTO.
  Content Rewards memotong fee 10% — bersih: Mumford $1,80/1K (maks
  $540/klip), Ella/Slash $2,70/1K (maks Ella $360/klip, Slash $180/klip).
  Sumber: ClippingAlpha + dev.to + clipsdk (meringkas ketentuan Content
  Rewards), crawl 3 Des 2026.
- Deadline ketiga campaign tetap **[perlu-verifikasi]** — tidak tercantum
  di halaman campaign mana pun.

---
