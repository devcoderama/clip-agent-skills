# Campaign Rules — Cara Submit, Template, Referensi (§7–§9)

> Dipecah dari `campaign-rules.md` (12 Des 2026, file induk kepanjangan).
> Isi tidak diubah; nomor § sama seperti di file induk.

## 7. Cara Submit (Ringkasan)

Detail lengkap cara submit adalah satu sumber di **`SKILL.md` Langkah 5**
(clip picker → tempel URL bila klip tidak muncul → catat ID submission →
verifikasi di daftar Kiriman). **Syarat sebelum submit: aturan jendela
15 jam (§2.4) — klip harus sudah 1.500 views dalam 15 jam setelah
posting; bila belum, JANGAN submit, laporkan ke pemilik repo.** Ringkasan:

1. Buka campaign di https://contentrewards.com → **Kiriman / Submit**.
2. Pilih akun + klip lewat **pemilih klip bawaan form**.
3. **Kalau klip tidak muncul di pemilih (terutama YouTube):** batalkan pemilih, lalu **tempel URL publik klip langsung di kotak tautan**.
4. Kirim — dialog **"Klip terkirim"** menandakan berhasil.
5. **Catat ID submission** (UUID) di `references/submission-tracker.csv`.
6. Verifikasi di https://contentrewards.com/c/submissions — status harus **MENUNGGU REVIEW**.
7. Total akun di halaman Kiriman: **Klip, Menunggu, Disetujui, Ditolak, Dihapus**.

---

## 8. Template Aturan Campaign Baru

> Salin blok ini saat menambah campaign baru. Isi dari halaman publik
> Content Rewards (tanpa login) + brief setelah join. Yang belum diketahui
> tulis `[perlu-verifikasi]` — jangan ditebak. Setelah terisi, jalankan
> `python3 scripts/lint_skills.py` dari root repo: tiap blok campaign wajib
> lolos cek `status:` + `last_verified:`.

```yaml
status: aktif            # aktif | kandidat | (arsip -> pindah ke archive/)
last_verified: 2026-12-04
expires: [perlu-verifikasi]   # tanggal YYYY-MM-DD bila ada, atau [perlu-verifikasi]
rate: $X per 1.000 views
min_payout: $X
max_payout: $X
budget_total: $X
budget_terpakai: $X
budget_sisa: $X
creators: N
```

Checklist pengisian:

1. Rate, min/max payout, budget total/terpakai/sisa, creators — dari halaman publik campaign; cantumkan tanggal cek sebagai `last_verified`.
2. Deadline — hanya tulis tanggal bila tercantum di halaman campaign atau brief. Bila tidak ada tanggalnya, tulis `[perlu-verifikasi]` dan perlakukan sebagai "sampai anggaran habis". **Jangan memakai tanggal brief lama sebagai dasar arsip tanpa cek live** (lihat koreksi §0).
3. Lintas platform: BOLEH (1x per platform) / DILARANG (1 klip = 1 platform) / `[perlu-verifikasi]`.
4. Aturan DO/DON'T: audio (live/diganti), on-screen text (wajib/opsional + daftar teks), hashtag wajib + kata judul, durasi min + rentang, batas posting harian, format Overlays (wajib/opsional), watermark (dilarang/diizinkan), kapan kirim analitik, maks payout per clipper.
5. Tipe: join langsung / apply-only (+ syarat screening bila ada).
6. Bila campaign berakhir (cek live: tidak menerima klip + budget habis + deadline lewat), pindahkan bloknya ke `archive/` dengan catatan tanggal + bukti — jangan hapus diam-diam.
7. Perbarui tabel perbandingan (§1) dan preset `scripts/campaign_calc.py` bila campaign ini masuk preset.

---

## 9. Referensi

- The Clip Ship (Whop): https://whop.com/theclipship/exp_gELKSum0xoWk9l/app/?type=clipping
- Content Rewards (login langsung): https://contentrewards.com/login
- Content Rewards (daftar Kiriman): https://contentrewards.com/c/submissions
- Content Rewards (pengaturan akun): https://contentrewards.com/c/settings
- Whop (pengaturan akun eksternal): https://whop.com/@me/settings/external-accounts/
- Folder Overlays: https://drive.google.com/drive/folders/1tNb55mmteEYkZIs2GRyl-yI3pqQBEvYP
- Panduan lengkap workflow: lihat `SKILL.md` di folder skill ini.
- Campaign Mumford: https://contentrewards.com/c/campaigns/ab601e43-9404-4375-8e1e-2b49db1aef26
- Campaign Ella: https://contentrewards.com/c/campaigns/73994536-d25c-4577-b351-ddfee2e18586
- Arsip campaign berakhir: `archive/README.md`
