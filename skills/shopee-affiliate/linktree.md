# Linktree — Panduan

> Linktree akun kamu (`@your-account`): https://linktr.ee/your-username
> Dipakai HANYA untuk produk affiliate — konten (poster anime /
> pembahasan alur) TIDAK memakai Linktree.

## Kapan Linktree dipakai

- **Produk:** setiap produk yang diposting mendapat satu link di Linktree
  (judul + URL affiliate `s.shopee.co.id/...`).
- **Konten:** tidak ada Linktree, tidak ada affiliate link.

## Menambah link baru

1. Buka Linktree (akun kamu, sudah login di cloud browser).
2. Tambahkan link baru: **judul** sesuai `judul Linktree` di
   `products/<slug>/captions.md`, **URL** = affiliate link produk itu.
3. **JANGAN hapus link yang sudah ada.** Link lama tetap tampil.
4. Simpan.

## Verifikasi

- Buka halaman publik Linktree kamu (https://linktr.ee/your-username, tanpa login).
- Pastikan judul link produk baru **tampil** dan mengarah ke URL affiliate
  yang benar.
- Bila judul sudah tampil sebelum ditambah (misalnya dari run sebelumnya
  yang sebagian berhasil), **LEWATI penambahan** — jangan buat duplikat.
  Tandai `linktree=true` di `queue.json`.

## Verifikasi link affiliate (sebelum dipakai)

Semua link affiliate harus berasal dari Facebook "Kemitraan afiliasi"
milik partner affiliate kamu (ID `an_XXXXXXXXXXX` — contoh, ganti dengan
ID affiliate kamu sendiri). Verifikasi dengan curl:

```bash
curl -s "<URL s.shopee.co.id>" | grep -o 'utm_source=an_[0-9]*'
# harus keluar: utm_source=an_XXXXXXXXXXX (ID affiliate kamu sendiri)
```

Bila `utm_source`-nya bukan ID affiliate kamu, **jangan pakai link itu**.

## Yang tidak boleh dilakukan

- Jangan hapus link yang sudah ada.
- Jangan ubah urutan link tanpa instruksi pemilik akun.
- Jangan ubah bio/deskripsi Linktree.
- Jangan menambah link di luar antrean produk.

## Troubleshooting

| Masalah | Penanganan |
|---|---|
| Linktree minta login / sesi habis | BERHENTI dan laporkan. Jangan minta login atau kode baru. |
| Judul link sudah ada tapi URL-nya berbeda | Jangan tambah duplikat. Laporkan — pemilik akun yang memutuskan mana yang benar. |
| Halaman publik tidak menampilkan link baru setelah ditambah | Tunggu sebentar lalu muat ulang. Bila tetap tidak tampil, laporkan (jangan tambah dua kali). |
