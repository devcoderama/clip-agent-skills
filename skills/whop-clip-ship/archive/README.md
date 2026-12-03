# Arsip Campaign — The Clip Ship

> Folder ini menampung aturan campaign yang **sudah berakhir** — bukan
> campaign aktif. Aturan arsip TIDAK BOLEH dipakai sebagai aturan aktif.

---

## Status saat ini (2026-12-04): TIDAK ADA campaign yang diarsip

**Tidak ada campaign yang diarsip di ronde ini.** Ketiga campaign
(Mumford & Sons / Chris Stapleton, Ella Langley x Kameron Marlowe, Slash)
terbukti **AKTIF** dari cek live halaman publik Content Rewards pada
4 Des 2026 00:10 WIB — ketiganya menerima klip dan budget-nya terus
terpakai. Rekomendasi audit 3 Des 2026 untuk mengarsipkan Mumford (berdasar
deadline brief lama 31 Mei 2026) terbukti salah dan sudah ditarik; lihat
koreksi bertanggal di `../campaign-rules.md` §0.

Folder ini dibuat siap pakai untuk masa depan — bukan karena ada isinya
sekarang.

---

## Kapan sebuah campaign dipindah ke sini

Pindahkan blok campaign dari `../campaign-rules.md` ke file arsip di folder
ini bila **SEMUANYA** terpenuhi (dibuktikan cek live, bukan dari tanggal
brief lama):

1. Halaman campaign tidak lagi menerima klip (status bukan "Menerima klip"),
   ATAU budget sudah habis dan tidak ada sisa yang bisa dibayar, ATAU
   deadline yang tercantum di halaman campaign sudah lewat.
2. Cek live dilakukan langsung di halaman publik Content Rewards dan
   dicatat tanggalnya (`last_verified`).
3. Tidak ada submission yang masih menunggu review untuk campaign itu
   (cek daftar Kiriman) — atau, bila masih ada, dicatat di file arsip.

**Jangan mengarsipkan hanya karena tanggal di brief lama sudah lewat.**
Pelajaran 4 Des 2026: brief lama Mumford menyebut 31 Mei 2026, tapi
campaign-nya tetap live, menerima klip, dan budget-nya bergerak. Tanggal
brief lama tanpa cek live BUKAN bukti berakhir.

---

## Format file arsip

Satu file per campaign: `archive/<nama-campaign>.md` (huruf kecil, strip
tanda hubung). Isi minimal:

```yaml
status: diarsipkan
last_verified: YYYY-MM-DD        # tanggal cek live terakhir
archived_on: YYYY-MM-DD          # tanggal pemindahan ke arsip
archived_reason: ...             # bukti berakhir (bukan tebakan)
rate: $X per 1.000 views
min_payout: $X
max_payout: $X
budget_total: $X
budget_terpakai: $X
budget_sisa: $X
creators: N
```

Di bawah blok metadata, salin aturan DO/DON'T campaign itu apa adanya
(supaya riwayatnya tidak hilang), lalu tambahkan catatan: submission terakhir
yang masih berjalan (bila ada) dan tanggal pengarsipan.

Setelah memindahkan, perbarui:

- Tabel perbandingan di `../campaign-rules.md` §1 (hapus baris campaign itu).
- Preset `../scripts/campaign_calc.py` (hapus preset campaign itu bila ada).
- Tracker `../references/submission-tracker.csv` TIDAK diubah — riwayat
  submission tetap di sana.

---

## Referensi

- Aturan campaign aktif: `../campaign-rules.md`
- Koreksi arsip Mumford (4 Des 2026): `../campaign-rules.md` §0
