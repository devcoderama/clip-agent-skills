# Format Google Sheets — Daftar Channel & Laporan Harian

Dokumen ini satu-satunya acuan format dua sheet yang dipakai agen untuk
kerja clipping: **Daftar Channel YouTube** (satu sheet, semua channel)
dan **Laporan Harian** (satu sheet per hari). AI mana pun yang membaca
dokumen ini harus bisa baca/tulis kedua sheet persis seperti agen yang
menulisnya — kolom, arti, aturan, dan perintah yang sama.

> **ID sheet + ID folder TIDAK ada di dokumen ini.** Semua ID (sheet
> daftar channel, sheet laporan harian, folder Drive) hidup di
> `config.yaml` → `sheets:` (lihat `config.example.yaml`). Jangan tulis
> ID asli di dalam teks skill.

## Tooling (baca/tulis)

Semua akses lewat CLI Google Workspace (`hatch_gws_cli`):

```bash
# Baca (tampilan)
hatch_gws_cli sheets +read --spreadsheet <SPREADSHEET_ID> --range 'Sheet1!A1:O17'

# Tulis (satu/beberapa sel)
hatch_gws_cli sheets spreadsheets values update \
  --params '{"spreadsheetId":"<ID>","range":"Sheet1!H2:I11","valueInputOption":"USER_ENTERED"}' \
  --json '{"range":"Sheet1!H2:I11","majorDimension":"ROWS","values":[[...]]}'

# Ambil URL asli dari sel HYPERLINK (tampilan +read hanya mengembalikan
# teks "Tonton di YouTube", bukan URL-nya)
hatch_gws_cli sheets spreadsheets values get \
  --params '{"spreadsheetId":"<ID>","range":"Sheet1!G2:G20","valueRenderOption":"FORMULA"}'
```

Aturan tulis:

- **Selalu baca-balik (read-back) setelah menulis** — verifikasi nilai
  yang tertulis sebelum menganggap selesai.
- **Angka ditulis sebagai angka**, bukan string (kecuali format tampilan
  ribuan/desimal Indonesia memang begitu: `.` ribuan, `,` desimal —
  mis. `6.981`, `Rp5.776`).
- **Rumus Google Sheets locale Indonesia pakai pemisah TITIK KOMA**,
  bukan koma: `=HYPERLINK("url";"teks")`. Pakai koma → `#ERROR!`.
- Format header (kedua sheet): latar RGB `(0.12156863, 0.30588236,
  0.4745098)`, teks putih tebal Arial 10, **baris 1 di-freeze**.
- `sheetId` tab tidak selalu 0 — ambil lewat `spreadsheets get`
  sebelum `batchUpdate` `repeatCell` untuk format sel.

## 1. Daftar Channel YouTube (satu sheet, tab `Sheet1`)

Satu baris per channel clipping + tiga baris TOTAL di bawahnya.

| Kolom | Header | Isi |
|---|---|---|
| A | Nama AI | AI pemegang channel (`FufUkAfa`, `babu1`, …). Kosong = belum ada yang pegang — JANGAN dikerjakan. |
| B | Nama Channel | Nama tampilan channel |
| C | Handle | `@Handle` (tanpa spasi) |
| D | Total Video | Jumlah video di channel (angka) |
| E | Channel ID | `UC…` (24 karakter) |
| F | URL Channel | `https://www.youtube.com/@Handle` |
| G | Terhubung ke | Platform campaign (`konten.com` / `whop.com`) |
| H | Keterangan | Catatan bebas (mis. `perlu verifikasi HP`) |
| I | Dibuat (Tgl-Bln-Thn) | Tanggal pembuatan channel |
| J | Upload Terakhir | Tanggal/jam upload terakhir di channel itu |
| K | Jam Batasan Upload | Jam saat channel kena batas upload harian (bila kena) |
| L | Jam Batasan Dibuka | Perkiraan jam batas dibuka / `perlu verifikasi HP` |
| M | Total Subscribe | Jumlah subscriber (angka) |
| N | Total Views | Total views channel (angka) |
| O | ID Profile Browser | ID profile browser khusus channel itu. Kosong = bukan channel yang dipegang. |

Aturan:

- **Kepemilikan = kolom A + O.** AI hanya boleh mengerjakan channel yang
  barisnya berisi nama AI itu DAN ada ID Profile Browser-nya. Baris
  kosong di A/O bukan milik siapa-siapa.
- **Baris channel baru disisipkan DI ATAS baris TOTAL** (TOTAL
  konten.com, TOTAL whop.com, TOTAL KESELURUHAN) supaya range rumus
  TOTAL ikut membesar. Jangan tulis di bawah TOTAL.
- **Baca sheet ini DULU** sebelum bikin channel baru, menambah baris,
  produksi klip, upload, atau hapus video — AI lain bekerja di channel
  dan sheet yang sama.
- Warna: header biru gelap, baris zebra, warna Nama AI per AI, sel
  batas (kolom K/L) merah bila channel kena limit.
- Catatan: header asli kolom J tertulis `Upload Terakhir ` (ada spasi
  di akhir) — itu yang ada di sheet, bukan salah ketik dokumen ini.

## 2. Laporan Harian (satu sheet per hari, tab `Sheet1`)

Satu baris per video yang di-upload hari itu. Satu sheet per tanggal,
disimpan di folder tanggal itu di dalam folder bulan
(`clipping / <Bulan Tahun> / <D Mon YYYY> /`, mis. `Desember 2026 /
10 Des 2026`). Jangan simpan sheet tanggal 10 di folder tanggal 9.

| Kolom | Header | Isi |
|---|---|---|
| A | Tanggal Upload | `YYYY-MM-DD` (kadang + jam: `YYYY-MM-DD HH:MM`) |
| B | Campaign | Nama campaign (mis. `Teh Pucuk`, `Karomah Insani`) |
| C | Platform | Platform campaign: `konten.com` atau `whop.com` — **JANGAN PERNAH `YouTube`** (YouTube itu tempat tayang, bukan platform campaign) |
| D | Nama AI | AI yang mengerjakan klip itu |
| E | Channel | Nama channel YouTube tempat klip tayang |
| F | Judul Video | Judul persis seperti di YouTube |
| G | Link Video | Rumus `=HYPERLINK("<url shorts>";"Tonton di YouTube")` — teks tampil HARUS `Tonton di YouTube`, bukan URL mentah |
| H | Views (terakhir) | Jumlah views terakhir (angka) |
| I | Tgl Cek Views | `YYYY-MM-DD HH:MM` saat views terakhir dicek |
| J | Status | Lihat daftar status di bawah |
| K | Tgl Submit | `YYYY-MM-DD HH:MM` jam submit sebenarnya; untuk klip baru berisi DUA batas cek: `HH:MM (15j) / HH:MM (20j)` |
| L | Est. Payout | Estimasi penghasilan klip itu (mis. `Rp5.776`, `$4,50`) |
| M | Min CPM | Ambang views mulai dibayar (mis. `1.000`) |
| N | CPM Penuh | Ambang views CPM penuh (mis. `10.000`, `-` bila tidak ada) |
| O | Bayaran CPM Awal | Bayaran bersih di ambang awal (setelah fee platform 20% konten.com) |
| P | Bayaran CPM Penuh | Bayaran bersih di CPM penuh |
| Q | — | **Kosong (tidak dipakai)** |
| R | Tgl Status | `YYYY-MM-DD HH:MM` saat Status terakhir berubah (lihat aturan di bawah) |
| S | Tgl Cair | `YYYY-MM-DD` tanggal penghasilan cair = tanggal approve + 5 hari (HANYA baris Approved) |

### Nilai Status (kolom J) + artinya

| Status | Arti | Tgl Status (R) diisi |
|---|---|---|
| `Belum Submit` | Tayang, belum mencapai ambang / belum dicek | Kosong (belum pernah berubah sejak dibuat) |
| `Pending` | Sudah di-submit ke platform, menunggu review admin | Jam submit |
| `Approved` | Disetujui admin — mulai dihitung penghasilan | **Tanggal approve** (tanggal saja bila jam tidak diketahui) |
| `Tidak Lolos` | Lewat cek 20 jam, views tidak mencapai ambang — tidak di-submit | Jam cek 20 jam |
| `Rejected` | Ditolak admin (alasan di brief/konten) — JANGAN hapus bila sedang banding | Jam penolakan |
| `Video Dihapus` | Video dihapus dari YouTube | Jam penghapusan |

Aturan:

- **Tiap kali Status diubah, isi juga kolom R (Tgl Status)** dengan
  tanggal + jam saat itu. Kalau Status jadi `Approved`, isi juga kolom
  S (Tgl Cair) = tanggal approve + 5 hari.
- **Video yang sudah `Pending`/`Approved` JANGAN dicek views-nya lagi**
  sampai ada kabar approve — cek ulang hanya setelah Approved.
- **Video yang sudah di-submit JANGAN dihapus** (konten.com melarang
  hapus sebelum campaign berakhir). Hapus hanya video yang tidak
  pernah di-submit, sudah >24 jam, views mentok, dan dinilai tidak
  berpotensi naik — dan ubah Status-nya jadi `Video Dihapus`.
- Kolom K (Tgl Submit) untuk klip baru ditulis dua batas
  (`23:07 (15j) / 04:07 (20j)`); setelah submit berhasil, ganti dengan
  jam submit sebenarnya.

## 3. Sheet pendapatan bulanan (singkat)

`total-pendapatan-<Bulan>-<Tahun>` — rekap per campaign: jumlah klip,
total views, Approved, Pending, estimasi pendapatan. **Hanya klip
Approved yang dihitung sebagai pendapatan** (aturan pemilik repo).
Tgl Cair per klip mengikuti kolom S laporan harian (approve + 5 hari).

## Kesalahan yang sering terjadi (jangan diulang)

1. Platform ditulis `YouTube` — harus `konten.com` / `whop.com`.
2. Rumus HYPERLINK pakai koma — harus titik koma (locale Indonesia).
3. Link Video ditulis URL mentah — harus rumus HYPERLINK dengan teks
   tampil `Tonton di YouTube`.
4. Menulis baris channel baru di bawah baris TOTAL — harus di atasnya.
5. Menulis sheet tanggal X di folder tanggal Y.
6. Mengubah Status tanpa mengisi Tgl Status (kolom R).
7. Mengecek views video Pending/Approved berulang-ulang.
8. Mengklaim angka dari satu sumber (mis. yt-dlp) sebagai kesalahan
   sumber lain (mis. Studio realtime) — views publik YouTube bisa
   tertinggal jauh dari Studio; catat sumber + jam setiap angka.
