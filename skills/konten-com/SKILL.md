---
name: konten-com
description: Mengerjakan campaign clipping di konten.com (marketplace clipper Indonesia, dibayar Rupiah per 1.000 views) — pilih campaign, baca brief, buat klip Shorts dari materi resmi, posting di KlipIndo, submit, dan pantau review admin. Dipakai saat memilih atau mengerjakan campaign clipping konten.com, saat submit klip, atau saat troubleshooting login dan submission.
version: 1.3.0
last_verified: 2026-12-11
---

# konten-com

## 1. Tujuan

Mengubah satu campaign clipping aktif di konten.com menjadi satu klip YouTube
Shorts yang lolos review admin, tayang di channel KlipIndo, dan dibayar
Rupiah per 1.000 views.

- **Satu campaign = satu klip, satu platform.** Satu video hanya boleh
  di-submit ke SATU platform (YouTube Shorts) dan SATU campaign.
- **Brief di atas segalanya.** Narasi wajib, CTA akhir, durasi, materi, dan
  segmen terlarang ditentukan brief campaign — bukan selera produser.
- **Bayar pakai views, bukan janji.** Dibayar mulai 1.000 views (CPM Awal);
  CPM penuh mulai 10.000 views. Begitu ambang tercapai, SEMUA views sejak
  posting dihitung retroaktif `[teruji]`.
- **Bukan Whop.** Campaign Whop/Content Rewards (dolar, Content Rewards)
  pakai `whop-clip-ship`, bukan skill ini.

## 2. Kapan dipakai

**Dipakai saat:**

- Memilih campaign konten.com berikutnya dari rotasi (`campaign-rules.md`).
- Membaca brief campaign dan menyiapkan materi sebelum produksi.
- Membuat klip clipping dari materi resmi campaign (TikTok/Drive).
- Posting klip ke KlipIndo dan submit ke konten.com.
- Memantau status review (Pending → Approved/Rejected) dan menghitung payout.
- Troubleshooting login konten.com atau submission yang gagal.

**JANGAN dipakai saat:**

- Campaign Whop/Content Rewards → `whop-clip-ship`.
- Clipping umum tanpa campaign (Speed/MrBeast/Windah) → `youtube-clipping`
  + `clip-production`.
- Membuat konten sendiri (UGC) → skill ini HANYA untuk clipping (materi
  resmi campaign), bukan video buatan sendiri.
- Menghitung performa semua klip lintas platform → `clip-performance-loop`.

## 3. Input

| Input | Keterangan |
|---|---|
| Campaign target | Nama campaign + tarif + min views + max views (lihat `campaign-rules.md` §1) |
| Brief campaign | Halaman brief konten.com — dibaca SAMPAI HABIS sebelum produksi |
| Materi resmi | Klip TikTok / folder Drive dari brief (opsional bila brief bilang begitu) |
| Channel KlipIndo | YouTube Shorts @KlipIndo-u2r — akun konten.com terhubung via Google |
| Tanggal posting | Submit WAJIB dalam 24 jam setelah posting |
| `references/submission-tracker.csv` | Catatan submission (status, views, payout) |

## 4. Langkah

### Langkah 1 — Pilih campaign dari rotasi

1. Buka `campaign-rules.md` §1 (tabel rotasi, diurutkan tarif terbesar →
   terkecil, clipping-only, YouTube Shorts).
2. Ambil campaign berikutnya dalam rotasi — jangan mengulang campaign yang
   sama dua hari berturut-turut.
3. **Aturan ganti campaign** `[teruji]`: bila klip campaign berjalan
   TERJEBAK di bawah min views (mis. Teh Pucuk clip 3 < 1.000 views),
   campaign berikutnya diganti ke campaign selanjutnya dalam rotasi
   (keputusan 6 Des 2026: Teh Pucuk → Miranda). Vonis "TERJEBAK"
   di 48 jam, bukan 8 jam (riset Des 2026: distribusi Shorts jalan
   bergelombang 24–72 jam; lihat `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §2).
4. Cek status campaign masih **aktif** dan anggaran belum habis di halaman
   daftar campaign konten.com.

### Langkah 2 — Baca brief sampai habis

1. Buka halaman brief campaign dan baca SEMUA bagiannya: narasi wajib,
   CTA, big idea, durasi, hashtag, materi, larangan.
2. Catat yang WAJIB ada di klip:
   - **Narasi wajib** (kalimat persis, bila brief menentukannya).
   - **CTA akhir persis** (kalimat penutup, bila brief menentukannya).
   - **Opening/penutup wajib** (mis. Miranda: buka dengan ucapan terima
     kasih ke Mindie + sebut "Miranda Color Corner"; tutup dengan kalimat
     apresiasi).
   - **Angka wajib** (mis. Miranda: 4.500+ pengunjung, 250+ free hair
     coloring — pakai angka ASLI dari brief).
   - **Hashtag wajib** (bila ada; Teh Pucuk: TANPA hashtag).
3. Catat yang DILARANG: segmen materi yang terlarang (dengan timestamp),
   klaim yang dilarang (harga, ketersediaan di luar wilayah, testimoni
   palsu), kompetitor, dan apakah AI dilarang (Teh Pucuk: AI DILARANG —
   footage + audio asli saja).
4. Unduh materi resmi (TikTok/Drive) dan catat momen yang sudah dipakai di
   klip sebelumnya — **jangan pakai ulang momen yang sama** untuk klip
   berikutnya di campaign yang sama.

### Langkah 3 — Buat klip (standar KlipIndo)

Format dan kualitas yang dipakai semua klip KlipIndo `[teruji]` (Teh Pucuk
clip 1–3 + Miranda clip 1):

- **Format:** 1080×1920, 30 fps, vertikal 9:16.
- **Durasi target:** aturan durasi brief campaign SELALU menang. Bila brief
  TIDAK mencantumkan aturan durasi, pakai 11–25 detik (riset Des 2026:
  performa terbaik buat channel kecil `[perlu-verifikasi]`); hindari zona
  mati 31–90 detik bila memungkinkan. Contoh: Miranda 20–120 detik →
  ambil 20–25 detik, tetap di dalam rentang brief.
- **Hook di 1–2 detik pertama** — teks + visual paling menarik di awal.
- **Tanpa jeda sepi > 2 detik** — potong dead air, isi dengan SFX/musik.
- **SFX di setiap transisi.**
- **Karaoke: SATU event Dialogue per kata**, baris penuh, hanya kata aktif
  yang berwarna (kuning, via `\1c`) — **`\t` DILARANG** (sticky: warna
  menempel ke kata-kata sesudahnya — terbukti rusak di batch Windah +
  Teh Pucuk) dan **`\k` + `\2c` juga terbukti bermasalah**; jangan pakai
  keduanya. Verifikasi frame: tepat 1 kata kuning per frame karaoke.
- **Frame QA per segmen** sebelum render final — cek tiap segmen: tepat
  1 kata kuning per frame karaoke, teks terbaca, tidak ada glitch.
- **Loudness target −14 LUFS, TP ≤ −1,5 dBTP** `[teruji]` (Teh Pucuk clip 3:
  −14,27 LUFS / TP −1,37 dBTP; Miranda clip 1: −14,08 LUFS / TP −2,78 dBTP):

```bash
ffmpeg -i input.mp4 -af loudnorm=I=-14:TP=-1.5:LRA=11,alimiter=limit=-1.5dB:level=false,aresample=48000 -c:v copy output.mp4
```

  Pelajaran AAC `[teruji]` (Teh Pucuk clip 6 §7 + clip 7 §7, 8 Des 2026):
  encode AAC 192k menaikkan true peak ~+1,5 dB — untuk mix peaky,
  jinakkan transien sumber dulu (volume segmen), JANGAN paksa lewat cap
  TP yang makin rendah (merusak loudness + memperparah ringing AAC).
  Detail: `../clip-production/references/encoding.md` §2.

- **Caption + komentar pertanyaan** di setiap klip (pertanyaan yang
  mengundang balasan). **JANGAN di-pin** — pin butuh verifikasi nomor HP
  (keputusan pemilik channel).
- **Lapisan orisinal wajib (FAKTA RESMI YouTube 1 Okt 2026 — lihat
  `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §5 + `references/policies.md`
  §1):** narasi deskriptif yang hanya menjelaskan apa yang terlihat di
  layar TIDAK dihitung YouTube sebagai nilai tambah; caption +
  normalisasi audio juga tidak. Setiap klip harus punya minimal 2 lapisan
  orisinal: (a) klaim/pertanyaan pembuka dari kita (5–10 detik,
  berargumen/menjelaskan/membantah — bukan mendeskripsikan klip),
  (b) kesimpulan kita di akhir, dengan materi campaign sebagai bukti.
  Narasi wajib + CTA brief TETAP dipakai persis — lapisan orisinal
  dirancang di sekitarnya, bukan menggantikannya (aturan campaign menang).
- Produksi render via `clip-production` (skill ini mengatur campaign, bukan
  render).

### Langkah 4 — Posting ke KlipIndo (YouTube Shorts)

1. **Verifikasi channel aktif di YouTube Studio SEBELUM upload** — Studio
   sering default ke channel yang salah. Channel yang benar: **KlipIndo**
   (@KlipIndo-u2r).
2. **1 channel YouTube = 1 profile browser — ATURAN TETAP `[teruji]`
   (keputusan pemilik repo 10 Des 2026).** Setiap channel clipping punya
   SATU profile browser khusus (ID profile dicatat di `config.yaml` →
   `browser_profiles`, bukan di skill). JANGAN pakai profile `default` /
   bersama dan JANGAN pakai "Ganti akun" untuk pindah channel di dalam
   satu window/profile — YouTube menganggap gonta-ganti channel dalam 1
   profile sebagai spam dan menekan trafik views `[perlu-verifikasi]`
   (klaim komunitas YouTuber, belum terverifikasi independen — aturannya
   tetap berlaku). Berlaku untuk SEMUA kerja YouTube: upload, hapus
   video, balas komentar, branding, dan semua manajemen YouTube Studio.
   Upload tetap berurutan (satu per satu), bukan paralel. Bila profile
   dibuka dan channel utama akun Google yang aktif (bukan channel
   target), pilih SATU KALI channel target di awal sesi, verifikasi,
   lalu kerja hanya sebagai channel itu.
3. Judul + deskripsi + tag mengikuti brief (nama produk persis, hashtag
   bila brief mewajibkan, TANPA hashtag bila brief melarang).
4. **Jarak upload:** jangan upload berdekatan dengan upload sebelumnya di
   channel yang sama (risiko spam) — beri jarak beberapa jam, kecuali
   pemilik channel bilang langsung rilis.
5. Setelah tayang, catat URL + jam posting — jam ini menentukan batas
   24 jam submit (platform) DAN jendela 15 jam (aturan submit §4
   Langkah 5).

### Langkah 5 — Submit ke konten.com (DALAM 24 JAM, SETELAH MIN VIEWS DALAM 15 JAM)

**Aturan submit universal 15 jam `[teruji]` (keputusan pemilik repo
7 Des 2026, diperkuat 16:35 — berlaku untuk konten.com DAN Whop):**
submit HANYA setelah video mencapai **min views campaign DALAM 15 jam
setelah posting** (Teh Pucuk 1.000, Miranda 500, King Cello 1.000,
Milkow 1.000). Bila tidak nyentuh min views dalam 15 jam → **JANGAN
submit otomatis** — laporkan angkanya ke pemilik repo dan tunggu
keputusannya. Batas keras platform tetap 24 jam setelah posting; aturan
15 jam ini LEBIH KETAT dan yang dipakai agen.

1. Login konten.com (Google — akun pemilik channel KlipIndo).
2. Buka halaman campaign → submit video dengan URL YouTube Shorts.
3. Konfirmasi muncul "Selamat video kamu telah berhasil tersubmit".
4. Cek tab "Video Kamu": status **Pending**, "Min. Views Approve" terisi
   (mis. 1/1K), views mulai terhitung.
5. Catat submission di `references/submission-tracker.csv` (campaign,
   platform, judul, URL, posted_at, submitted_at, status Pending).
6. **JANGAN edit/hapus video setelah submit** — dan jangan hapus sebelum
   campaign selesai.

### Langkah 6 — Pantau review + payout

1. **Review admin dimulai setelah video mencapai min views** — sebelum itu
   status tetap Pending meski sudah disubmit.
2. Review admin ~1 hari kerja setelah min views tercapai `[teruji]`
   (Teh Pucuk clip 1+2: review jatuh tempo Senin 7 Des 2026).
3. **Angka views di konten.com TERTINGGAL dari YouTube** (sinkronisasi
   berkala; Teh Pucuk clip 1: YouTube ~29,7 rb vs konten.com 18.243 pada
   6 Des 2026) — patokan bayar adalah views konten.com, bukan angka
   YouTube sesaat.
4. Setelah keputusan (Approved/Rejected), perbarui tracker: status,
   views, payout aktual.
5. **Hitung payout:** views ÷ 1.000 × tarif NET (tarif × 80%). Contoh
   `[teruji]`: Teh Pucuk clip 1, 29.872 views × Rp6.400/1K = Rp191.181.
6. **Penarikan:** saldo bisa ditarik bila ≥ Rp50.000; fee Rp10.000 flat;
   maks Rp10.000.000/hari, Rp50.000.000/bulan.

## 5. Output & kriteria lulus

| Output | Kriteria lulus |
|---|---|
| Campaign terpilih | Ada di rotasi, status aktif, bukan pengulangan kemarin |
| Klip final | 1080×1920 30fps, durasi ikut brief (utamakan 11–25 dtk bila rentang mengizinkan), hook 1–2 dtk, lapisan orisinal (klaim + kesimpulan), tanpa jeda sepi > 2 dtk, loudness −14 LUFS, frame QA lolos |
| Brief terpenuhi | Narasi wajib + CTA akhir persis + opening/penutup wajib + angka asli + hashtag sesuai brief; TANPA segmen terlarang |
| Postingan | Tayang di KlipIndo (bukan channel lain), judul/deskripsi/tag sesuai brief |
| Submission | Tersubmit dalam 24 jam DAN setelah min views tercapai dalam 15 jam (aturan 15 jam §4 Langkah 5), status Pending di konten.com, tercatat di tracker |
| Review | Keputusan Approved/Rejected tercatat di tracker beserta payout |

## 6. Perangkap

| Perangkap | Penjelasan |
|---|---|
| Satu video = SATU platform saja | Video yang sama di-submit ke 2 platform (mis. YouTube + TikTok) = pelanggaran keras, risiko banned |
| Hapus video sebelum campaign selesai | DILARANG — video harus tetap tayang sampai campaign berakhir |
| Watermark platform lain | DILARANG — video tidak boleh membawa watermark TikTok/platform lain |
| Akun bukan milik sendiri | DILARANG — akun konten.com + channel harus milik pemilik yang sama |
| Edit/hapus setelah review | DILARANG — setelah review, video tidak boleh diedit atau dihapus |
| Re-upload konten yang sudah didistribusikan di konten.com | DILARANG — konten yang sudah pernah didistribusikan di konten.com tidak boleh di-upload ulang |
| Submit > 24 jam setelah posting | Submission terlambat — submit SELALU dalam 24 jam setelah posting |
| Submit sebelum min views tercapai dalam 15 jam | DILARANG submit otomatis — aturan universal 15 jam (§4 Langkah 5): video di bawah min views dalam 15 jam = laporkan angkanya ke pemilik repo, tunggu keputusan. Submit prematur = review tidak jalan + slot submit terbuang |
| AI di campaign yang melarang | Teh Pucuk: AI DILARANG (footage + audio asli saja; text overlay boleh). Cek brief tiap campaign — aturannya per campaign |
| Narasi deskriptif saja | YouTube 1 Okt 2026: voice-over yang hanya mendeskripsikan isi layar TIDAK dihitung sebagai nilai tambah — klip butuh lapisan komentar orisinal (klaim + kesimpulan); lihat Langkah 3 |
| Pakai segmen terlarang | Teh Pucuk: anakmamii_7 t=27–31 ("Bandung"), ninoniagaragara t=29,4–46,2 (harga "7.000/jam"), adityadarmawan33 t=37–41,6 ("gratis om") — pakai segmen ini = melanggar brief |
| Pakai ulang momen klip sebelumnya | Momen yang sama dipakai 2 klip dalam satu campaign = klip terasa duplikat; catat momen terpakai di laporan klip |
| Pin komentar | Pin butuh verifikasi nomor HP — jangan coba pin; komentar pertanyaan tetap diposting tanpa pin |
| Angka views konten.com vs YouTube beda | Normal — konten.com sinkron berkala dan tertinggal; patokan bayar = views konten.com |
| Klaim ketersediaan di luar wilayah brief | Teh Pucuk: hanya Jabodetabek — jangan klaim tersedia di luar itu |
| `\t` di karaoke | Sticky — warna menempel ke kata sesudahnya; pakai SATU event Dialogue per kata |

## 7. Aturan Emas

1. **Brief dibaca sampai habis SEBELUM produksi** — narasi wajib, CTA,
   segmen terlarang, dan aturan AI semuanya ada di brief.
2. **Satu video, satu platform, satu campaign** — tidak ada pengecualian.
3. **Submit dalam 24 jam, TAPI hanya setelah min views tercapai dalam
   15 jam** — aturan universal 15 jam (§4 Langkah 5): posting tanpa
   min views = jangan submit otomatis, laporkan dulu.
4. **Jangan hapus, jangan edit setelah submit** — sampai campaign selesai.
5. **Net = 80% dari tarif** — hitung payout pakai tarif NET, bukan tarif
   kotor.
6. **Review butuh min views dulu** — klip di bawah min views tidak
   direview, berapa pun lamanya menunggu.
7. **Momen baru untuk tiap klip** — stok momen menipis; catat yang sudah
   terpakai dan jangan ulangi.
8. **Channel aktif diverifikasi sebelum upload** — KlipIndo, bukan channel
   lain.
9. **Klip harus punya lapisan orisinal** — klaim/pertanyaan pembuka +
   kesimpulan kita; narasi deskriptif saja tidak cukup (YouTube
   1 Okt 2026). Brief tetap menang: lapisan orisinal dirancang di
   sekitar narasi wajib, bukan menggantikannya.

## 8. Referensi

- `campaign-rules.md` — rotasi campaign, tarif, brief per campaign
  (Teh Pucuk, Miranda), aturan umum konten.com.
- `references/teh-pucuk-brief.md` — ringkasan brief Teh Pucuk Harum
  Lychee Bliss (narasi wajib, CTA, materi, segmen terlarang).
- `references/miranda-brief.md` — ringkasan brief MIRANDA HAIR COLOR —
  THANK YOU, MINDIE! (opening/penutup wajib, angka, hashtag).
- `references/submission-tracker.csv` — catatan semua submission KlipIndo
  (status, views, payout).
- Daftar campaign: https://konten.com/clipper-campaigns
- Channel KlipIndo: https://www.youtube.com/@KlipIndo-u2r
- Login konten.com: Google (akun pemilik channel KlipIndo).
