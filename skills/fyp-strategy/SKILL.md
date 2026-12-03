---
name: fyp-strategy
description: "Strategi distribusi short-form yang jujur dan terukur (TikTok FYP, Instagram Reels, YouTube Shorts): hook library, struktur retention, judul/caption/hashtag/cover per platform, dan desain eksperimen posting. Dipakai saat merencanakan klip baru, memilih hook, menulis metadata, atau menguji jam posting."
version: 1.0.0
last_verified: 2026-12-04
---

# FYP Strategy — Distribusi Short-Form yang Jujur dan Terukur

> **Kejujuran dulu:** tidak ada teknik yang menjamin FYP atau viral.
> Algoritma tidak dibuka ke publik. Skill ini memaksimalkan sinyal yang
> terukur (hook 1–3 detik, retention, completion, rewatch/loop, share,
> komentar), menjaga kualitas teknis dan kepatuhan, lalu menguji keputusan
> dengan data — bukan tebakan.
>
> **Label fakta:** `[teruji]` = dijalankan/diukur sendiri;
> `[dari-repo]` = klaim lama repo, belum diuji ulang;
> `[perlu-verifikasi]` = belum bisa dipastikan, butuh sumber/uji lanjutan.

## 1. Tujuan

- Mengubah satu momen (dari `youtube-clipping`) menjadi klip yang punya
  peluang distribusi sebesar mungkin — **tanpa** klaim jaminan viral.
- Memberi agent: pola hook per tipe konten, struktur retention, metadata
  per platform, dan **desain eksperimen** untuk jam posting dan varian klip.
- Menjaga setiap taktik growth tunduk pada kebijakan campaign dan platform.

## 2. Kapan dipakai

- **Dipakai:** sebelum render klip baru (pilih hook + struktur), saat
  menulis judul/caption/hashtag/cover, saat merencanakan jadwal posting,
  saat hasil klip lama dianalisis dan perlu keputusan "coba lagi / hentikan".
- **Tidak dipakai:** sebagai pengganti QA teknis (lihat
  [`clip-qa-gate`](../clip-qa-gate/SKILL.md)) atau pengganti pencatatan
  metrik (lihat [`clip-performance-loop`](../clip-performance-loop/SKILL.md)).
  Skill ini merencanakan; dua skill itu memeriksa dan mengukur hasilnya.
- **Alur end-to-end:** `youtube-clipping` (cari momen) → skill ini (hook +
  struktur + metadata + rencana eksperimen) → `clip-production` (render)
  → `clip-qa-gate` (gerbang sebelum upload) → posting →
  `clip-performance-loop` (baca hasil, putuskan langkah berikut).

## 3. Input yang dibutuhkan

| Input | Keterangan |
|---|---|
| Momen + skor | `moments.json` dari `youtube-clipping` (start, end, alasan, hook yang disarankan) |
| Tipe konten | Streamer viral / challenge / gaming Indonesia / fakta listicle / musik-live (lihat `references/hook-library.md`) |
| Target platform | TikTok, Reels, Shorts — atau ketiganya (cross-post). Menentukan preset caption + metadata |
| Aturan campaign | Bila klip campaign Whop: baca `campaign-rules.md` DULU — durasi minimum, audio live, teks wajib, hashtag wajib, larangan watermark. Campaign menang atas taktik di skill ini |
| Data lama (bila ada) | Hasil `clip-performance-loop`: hook/jam/durasi apa yang sudah teruji di kanal ini |

## 4. Larangan etika & kepatuhan (ringkas — sumber kebenaran: `references/policies.md`)

Kebijakan campaign dan platform **selalu menang** atas taktik growth.
Bila bertentangan, pakai kebijakan, bukan taktik.

- **Dilarang:** fake engagement / fake views; judul atau cover menyesatkan
  (isi tidak sesuai janji); repost video orang lain tanpa transformasi;
  musik berhak cipta tanpa izin; konten AI "slop" massal (template repetitif
  tanpa nilai tambah); klaim palsu di formulir campaign/pendaftaran;
  menyimpan, menebak, atau mengirim ulang kode login/OTP (login selalu oleh
  pemilik akun sendiri).
- **Hak cipta:** klip harus transformatif (potongan pendek + edit sendiri +
  atribusi sumber). Tidak ada jaminan lolos Content ID — klaim bisa muncul
  kapan saja; klaim ≠ strike. Detail: [`../../references/policies.md`](../../references/policies.md).
- **Jangan menulis klaim jaminan distribusi/viral di mana pun** — di skill,
  di judul, di caption, di laporan. Tulis "meningkatkan peluang" + cara
  mengukurnya (§7).

## 5. Langkah

### 5.1 Pilih hook (detik 0–3)

Hook adalah 1–3 detik pertama. Mulai dari momen paling kuat (cold open),
bukan intro, bukan logo, bukan "halo guys". Visual dan audio hook harus
bermakna **tanpa suara** — teks hook jelas di dalam safe zone
[`[dari-repo]`; safe zone: `../../references/platform-specs.md` §2].

- Pilih 1 pola dari [`references/hook-library.md`](references/hook-library.md)
  sesuai tipe konten. Tiap pola berisi contoh SEBELUM/SESUDAH, alasan
  mengapa bekerja, kapan TIDAK dipakai, dan cara ukur (retention 3 detik).
- Buat **3 varian teks hook** per klip bila diminta (untuk uji A/B, §5.4).
  Varian mengubah SATU hal saja (kata pembuka, atau sudut pandang, atau
  urutan visual) — bukan tiga klip yang berbeda total.
- **Ukur:** % penonton yang bertahan melewati detik ke-3. Ambang awal yang
  dipakai repo: catat angkanya per klip di `clip-performance-loop`; jangan
  menilai dari views (views dipengaruhi distribusi, bukan hanya kualitas
  hook) `[perlu-verifikasi]` — ambang "bagus" per kanal belum ditetapkan
  dari data sendiri, tetapkan setelah ≥10 klip tercatat.

### 5.2 Struktur retention: hook → konflik → payoff → loop ending

| Bagian | Fungsi | Aturan |
|---|---|---|
| Hook (0–3 dtk) | Berhentikan scroll | Momen terkuat + teks hook; tanpa intro |
| Konflik / penasaran (3 dtk – ¾ klip) | Tahan penonton | Open loop: pertanyaan/taruhan/masalah yang jawabannya ditahan; pattern interrupt tiap ±2–4 detik (potongan, zoom, teks, B-roll) — **mengikuti isi**, bukan efek demi efek `[dari-repo]` |
| Payoff | Bayar janji hook | Jawaban/puncak/momen lucu terjadi JELAS, bukan tersirat. Bila payoff lemah, momennya salah — ganti momen, jangan tambah efek |
| Loop ending | Dorong replay / tonton ulang | Akhir menyambung ke awal (kalimat/visual yang sama) atau punchline cepat. Hindari outro panjang dan kalimat penutup generik |

- **Buang dead air:** potong jeda dan filler; pertahankan jeda dramatis
  yang disengaja `[dari-repo]`.
- **Kapan boleh panjang vs pendek** — durasi mengikuti isi, bukan angka
  tetap `[dari-repo]`:
  - **Pendek** (di bawah ~30 detik): momen tunggal — punchline, reaksi,
    satu fakta mengejutkan. Potong segera setelah payoff.
  - **Menengah** (default awal klip stream/challenge: 40–47 detik
    `[dari-repo]`): busur lengkap hook–isi–penutup dengan 1–2 beat.
  - **Panjang** (sampai batas platform): storytelling, live music dengan
    payoff di akhir, atau konten yang butuh konteks. Boleh, asal tiap
    ±2–4 detik ada alasan untuk tetap menonton.
  - **Batas keras:** patuhi minimum campaign (Whop min 8 detik
    `[dari-repo]`) dan maksimum platform — Shorts 3 menit, TikTok upload
    file 60 menit (tergantung akun), Reels 20 menit di app tapi
    direkomendasikan ≤3 menit untuk non-follower
    [`[dari-repo]` — terverifikasi 3 Des 2026; `../../references/platform-specs.md` §1].
  - **Jangan** memanjangkan klip demi durasi, dan jangan memotong payoff
    demi klip pendek. Bila ragu, potong sependek mungkin tanpa merusak
    busur cerita.

### 5.3 Judul, caption, hashtag, cover, CTA

Detail per platform (jumlah hashtag, penempatan, kata kunci, teks cover)
ada di [`references/metadata-playbook.md`](references/metadata-playbook.md).
Ringkasan aturan yang berlaku untuk semua platform:

- **Judul:** 1 janji yang sama dengan isi klip (bukan janji yang lebih
  besar dari isi). Sertakan 1–2 kata kunci utama di awal judul/caption
  agar topik terbaca tanpa suara. Jangan keyword stuffing.
- **Caption:** kalimat pertama = hook tertulis (banyak penonton membaca
  caption sebelum menonton). Informasi penting di awal; hashtag dan
  tautan di akhir.
- **Hashtag:** sedikit dan relevan (angka pasti per platform di
  metadata-playbook, semua `[perlu-verifikasi]` — praktik terbaru belum
  ada sumber resminya). Campur hashtag topik + hashtag format/kampanye
  bila campaign mewajibkannya. Jangan memakai hashtag populer yang tidak
  berhubungan dengan isi demi jangkauan.
- **Cover / thumbnail:** pakai frame momen puncak (ekspresi/aksi terkuat),
  bukan frame pertama bila frame pertama datar. Teks cover ≤5 kata,
  kontras tinggi, di dalam safe zone cross-post (x120–888, y288–1248
  `[dari-repo]`). Teks cover harus benar — bukan janji yang tidak ada di
  video.
- **CTA yang tidak memancing spam / engagement bait:**
  - **Boleh:** satu CTA di akhir, relevan isi — pertanyaan terbuka yang
    jawabannya beragam ("menurutmu siapa yang menang?"), ajakan tonton
    klip lanjutan, ajakan follow bila ada alasan nyata.
  - **Dilarang:** "komen X biar ...", "like kalau kamu ...", "tag 3 teman",
    "komen biar FYP", dan segala ajakan yang hadiahnya adalah engagement
    itu sendiri. CTA seperti itu berisiko dinilai engagement bait oleh
    platform `[perlu-verifikasi]` dan merusak komentar (isi komentar jadi
    spam kata yang sama, bukan diskusi).
  - **Maksimal 1 CTA per klip**, di payoff/akhir — jangan di hook.

### 5.4 Posting sebagai eksperimen (bukan jadwal tetap)

Jadwal **07:00 + 19:00 WIB, 2x/hari per channel** adalah DEFAULT
operasional (keputusan pemilik repo, 4 Des 2026 — lihat
`config.example.yaml` `posting:`) `[dari-repo]`. Default BUKAN bukti jam
tersebut optimal — ia adalah titik awal yang **ikut diuji** sebagai
variabel eksperimen. Jangan mengganti jam secara buta, dan jangan
mempertahankan jam tanpa data.

**Desain eksperimen — variabel tunggal:**

1. **Pilih 1 variabel** per eksperimen: hook, jam posting, durasi, cover,
   atau judul. Variabel lain dibuat sama (klip sejenis, platform sama,
   kanal sama).
2. **Tentukan 2 kondisi** (A = default saat ini, B = varian baru).
   Contoh: A jam 19:00 vs B jam 21:00; A hook pertanyaan vs B hook reaksi.
3. **Acak/urutan selang-seling:** jangan jalankan semua A dulu lalu semua
   B — tren harian/mingguan akan mengacaukan hasil. Selingi A/B/A/B
   `[perlu-verifikasi]` (praktik desain eksperimen umum, belum ada data
   repo sendiri).
4. **Ukuran sampel minimum:** **≥5 klip per kondisi** sebelum menarik
   kesimpulan; **≥10 per kondisi lebih baik** bila kanal memproduksi cukup
   klip `[perlu-verifikasi]` (angka praktis, bukan hasil uji statistik
   formal — views short-form sangat bervariasi antar klip).
5. **Metrik keputusan (urutan penting):** retention 3 detik → completion %
   → avg watch time → shares/saves → komentar bermakna → views. Views
   PALING AKHIR, karena views paling dipengaruhi lotre distribusi, bukan
   kualitas klip.
6. **Aturan keputusan:** adopsi varian B hanya bila **median** (bukan
   rata-rata — 1 klip viral merusak rata-rata) retention 3 detik ATAU
   completion naik **≥5 poin persentase** pada sampel minimum, dan tidak
   ada pelanggaran kepatuhan. Bila selisih <5 poin atau sampel belum
   cukup: **"belum bisa diputuskan — lanjutkan sampel"**, bukan "B lebih
   bagus".
7. **Catat semuanya** di `clip-performance-loop` (template metrik per klip
   + per variabel): tanggal, jam, varian, metrik di 24 jam / 48 jam /
   7 hari. Tanpa catatan, eksperimen = tebakan.

**Variabel yang BOLEH diuji:** hook (teks/sudut), jam posting, durasi
(panjang vs pendek untuk momen sejenis), cover (frame/teks), judul.
**Variabel yang TIDAK BOLEH diuji dengan melanggar aturan:** apa pun yang
melanggar campaign brief, kebijakan platform, atau larangan etika §4
(mis. menguji judul menyesatkan "demi data" tetap dilarang).

## 6. Output & kriteria lulus

Untuk tiap klip, skill ini menghasilkan:

| Output | Kriteria lulus |
|---|---|
| Hook terpilih + 3 varian teks (bila diminta) | Varian dari pola di hook-library; hook ≤3 detik; terbaca tanpa suara; bukan clickbait |
| Struktur retention (beat sheet) | Hook → konflik/open loop → payoff jelas → loop ending; tiap beat ada alasan bertahan |
| Metadata per platform | Judul + caption + hashtag + teks cover sesuai metadata-playbook; CTA ≤1 dan bukan engagement bait; tidak ada klaim jaminan viral |
| Rencana eksperimen | 1 variabel, 2 kondisi, sampel minimum ≥5/ kondisi, metrik + aturan keputusan tertulis sebelum posting |
| Kepatuhan | Lolos cek campaign (bila ada) + kebijakan `policies.md`; tidak ada item larangan §4 |

**Lulus keseluruhan:** semua baris di atas terpenuhi, dan klip diteruskan
ke `clip-qa-gate` sebelum upload. **Gagal:** hook tidak terukur, metadata
menjanjikan lebih dari isi, atau eksperimen tanpa sampel minimum — kembali
ke §5, jangan upload dulu.

## 7. Perangkap

| Perangkap | Kenapa berbahaya | Perbaikan |
|---|---|---|
| Menilai hook dari views klip | Views dipengaruhi distribusi, bukan hanya hook | Nilai dari retention 3 detik + completion |
| Mengganti jam posting setelah 1 klip sepi | 1 klip = noise, bukan sinyal | Tunggu sampel minimum (§5.4); selingi A/B |
| Mengubah 2 hal sekaligus (hook + jam) lalu mengklaim "jam baru lebih bagus" | Tidak tahu penyebab perubahan | Variabel tunggal; yang lain dibuat sama |
| Hook menjanjikan yang tidak ada di klip | Clickbait → penonton keluar cepat, retention jatuh, dan melanggar §4 | Hook = momen terkuat yang BENAR-BENAR ada di klip |
| Pattern interrupt tiap detik | Efek demi efek melelahkan; penonton keluar | Interrupt mengikuti isi, maks ~1 transisi gaya per ±5 detik `[dari-repo]` |
| CTA "komen X" di semua klip | Komentar jadi spam kata sama; risiko engagement bait | 1 CTA relevan isi, di akhir; pertanyaan terbuka |
| Hashtag populer tak berhubungan | Menarik penonton yang salah → retention jatuh | Hashtag topik + campaign saja |
| Menganggap default 07:00/19:00 sudah optimal | Default = keputusan operasional, bukan hasil uji | Uji jam lain dengan sampel minimum |
| Membaca rata-rata views, bukan median | 1 klip viral menutupi 9 klip sepi | Pakai median untuk keputusan adopsi |

## 8. Referensi

- [`references/hook-library.md`](references/hook-library.md) — pola hook
  per tipe konten (contoh SEBELUM/SESUDAH + alasan + kapan tidak dipakai
  + cara ukur).
- [`references/metadata-playbook.md`](references/metadata-playbook.md) —
  judul/caption/hashtag/cover per platform (TikTok, Reels, Shorts).
- [`../../references/platform-specs.md`](../../references/platform-specs.md) —
  durasi maks, safe zone, loudness (terverifikasi 3 Des 2026).
- [`../../references/policies.md`](../../references/policies.md) — hak
  cipta, orisinalitas, larangan etika, kejujuran growth.
- [`../whop-clip-ship/campaign-rules.md`](../whop-clip-ship/campaign-rules.md) —
  aturan campaign (menang atas taktik skill ini).
- [`../clip-qa-gate/SKILL.md`](../clip-qa-gate/SKILL.md) — gerbang QA
  sebelum upload.
- [`../clip-performance-loop/SKILL.md`](../clip-performance-loop/SKILL.md) —
  pencatatan metrik + analisis mingguan.
- `config.example.yaml` (`posting:`) — jadwal default 07:00 + 19:00 WIB.
