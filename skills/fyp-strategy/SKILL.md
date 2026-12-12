---
name: fyp-strategy
description: "Strategi distribusi short-form yang jujur dan terukur (TikTok FYP, Instagram Reels, YouTube Shorts): hook library, struktur retention, judul/caption/hashtag/cover per platform, dan desain eksperimen posting. Dipakai saat merencanakan klip baru, memilih hook, menulis metadata, atau menguji jam posting."
version: 2.3.0
last_verified: 2026-12-12
---

# FYP Strategy — Distribusi Short-Form yang Jujur dan Terukur

> **Kejujuran dulu:** tidak ada teknik yang menjamin FYP atau viral. Algoritma tidak dibuka ke publik. Skill ini memaksimalkan sinyal yang terukur (hook 1–3 detik, retention, completion, rewatch/loop, share, komentar), menjaga kualitas teknis dan kepatuhan, lalu menguji keputusan dengan data — bukan tebakan.
>
> **Label fakta:** `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim lama repo, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan, butuh sumber/uji lanjutan; `[hipotesis]` = dugaan yang harus diuji, bukan fakta.
>
> **Status D12 (keputusan pemilik repo, 4 Des 2026):** hook library Indonesia di skill ini berstatus `[menunggu-review-penutur-asli]` — ditulis natural, TETAPI klaim "natural" TIDAK BOLEH ditulis `[teruji]` sebelum ditinjau penutur asli (pemilik repo, review 5 Des 2026).

## 1. Tujuan

- Mengubah satu momen (dari `youtube-clipping`) menjadi klip yang punya peluang distribusi sebesar mungkin — **tanpa** klaim jaminan viral.
- Memberi agent: pola hook, struktur retention, metadata per platform, dan **desain eksperimen** — semua tunduk pada kebijakan campaign/platform.

## 2. Kapan dipakai

- **Dipakai:** sebelum render klip baru (pilih hook + struktur), saat menulis judul/caption/hashtag/cover, saat merencanakan jadwal posting, saat hasil klip lama dianalisis dan perlu keputusan "coba lagi / hentikan".
- **Tidak dipakai:** sebagai pengganti QA teknis (lihat [`clip-qa-gate`](../clip-qa-gate/SKILL.md)) atau pengganti pencatatan metrik (lihat [`clip-performance-loop`](../clip-performance-loop/SKILL.md)). Skill ini merencanakan; dua skill itu memeriksa dan mengukur hasilnya.
- **Alur end-to-end:** `youtube-clipping` (cari momen) → skill ini (hook + struktur + metadata + rencana eksperimen) → `clip-production` (render) → `clip-qa-gate` (gerbang sebelum upload) → posting → `clip-performance-loop` (baca hasil, putuskan langkah berikut).

## 3. Input yang dibutuhkan

| Input | Keterangan |
|---|---|
| Momen + skor | `moments.json` dari `youtube-clipping` (start, end, alasan, hook yang disarankan) |
| Tipe konten | Streamer viral / challenge / gaming Indonesia / fakta listicle / musik-live (lihat `references/hook-library.md`) |
| Target platform | TikTok, Reels, Shorts — atau ketiganya (cross-post). Menentukan preset caption + metadata |
| Aturan campaign | Bila klip campaign Whop: baca `campaign-rules.md` DULU — durasi minimum, audio live, teks wajib, hashtag wajib, larangan watermark. Campaign menang atas taktik di skill ini |
| Data lama (bila ada) | Hasil `clip-performance-loop`: hook/jam/durasi apa yang sudah teruji di kanal ini |

## 4. Larangan etika & kepatuhan (ringkas — sumber kebenaran: `references/policies.md`)

Kebijakan campaign dan platform **selalu menang** atas taktik growth. Bila bertentangan, pakai kebijakan, bukan taktik.

- **Dilarang:** fake engagement / fake views; judul atau cover menyesatkan (isi tidak sesuai janji); repost video orang lain tanpa transformasi; musik berhak cipta tanpa izin; konten AI "slop" massal (template repetitif tanpa nilai tambah); klaim palsu di formulir campaign/pendaftaran; menyimpan, menebak, atau mengirim ulang kode login/OTP (login selalu oleh pemilik akun sendiri).
- **Hak cipta:** klip harus transformatif (potongan pendek + edit sendiri + atribusi sumber). Tidak ada jaminan lolos Content ID — klaim bisa muncul kapan saja; klaim ≠ strike. Detail: [`../../references/policies.md`](../../references/policies.md).
- **Jangan menulis klaim jaminan distribusi/viral di mana pun** — di skill, di judul, di caption, di laporan. Tulis "meningkatkan peluang" + cara mengukurnya (§7).

## 5. Langkah

### 5.1 Pilih hook (detik 0–3)

Hook adalah 1–3 detik pertama. **Payoff dulu:** frame 1 menampilkan hasil/angka/kalimat paling mengejutkan (teks besar + diucapkan), lalu perubahan visual (cut/zoom/text pop) di **~1 detik** — tanpa perubahan itu retensi jatuh di detik ke-3 `[perlu-verifikasi]` (data vendor: Astryx, 800 Shorts >500 rb views — keputusan swipe rata-rata 0,8 dtk). Mulai dari momen paling kuat (cold open), bukan intro, bukan logo, bukan "halo guys". Visual dan audio hook harus bermakna **tanpa suara** — teks hook jelas di dalam safe zone [`[dari-repo]`; safe zone: `../../references/platform-specs.md` §2]. **Question hook underperform** (butuh diproses sebelum keputusan stay/swipe) `[perlu-verifikasi]` — pakai kalimat deklaratif <8 kata. Momen harus **self-contained**: klip yang dipotong dari tengah harus masuk akal untuk orang yang tidak pernah melihat sumbernya, atau tambah framing 1 detik (lihat `clip-production` §4 Langkah 2). Detail + sumber: `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §4.

- Pilih 1 pola dari [`references/hook-library.md`](references/hook-library.md) sesuai tipe konten. Tiap pola berisi contoh SEBELUM/SESUDAH, alasan mengapa bekerja, kapan TIDAK dipakai, dan cara ukur (retention 3 detik). Library v3: **34 pola** (streamer 4, challenge 3, gaming 4, fakta 3, musik 3, podcast 4, edukasi 4, review 4, motivasi 3, storytelling 1, umum 1) — status `[menunggu-review-penutur-asli]` (lihat §1, D12).
- **Nilai teks hook sebelum render** dengan `scripts/score_hook.py --hook "..." --payoff` (checklist terukur: durasi ≤3 dtk, pemicu, terbaca tanpa suara, jumlah kata ≤10, payoff di klip, spesifik; skor 0–100 + 3 varian A/B). Skor <60 = tulis ulang; skor adalah penilaian TEKS, bukan janji performa — yang memutuskan adalah retention 3 detik dari data kanal sendiri.
- Buat **3 varian teks hook** per klip bila diminta (untuk uji A/B, §5.4). Varian mengubah SATU hal saja (kata pembuka, atau sudut pandang, atau urutan visual) — bukan tiga klip yang berbeda total.
- **Ukur:** % penonton yang bertahan melewati detik ke-3; catat per klip di `clip-performance-loop` — jangan menilai dari views. Ambang "bagus" per kanal belum ditetapkan dari data sendiri; tetapkan setelah ≥10 klip tercatat `[perlu-verifikasi]`.

### 5.2 Struktur retention: hook → konflik → payoff → loop ending

| Bagian | Fungsi | Aturan |
|---|---|---|
| Hook (0–3 dtk) | Berhentikan scroll | Momen terkuat + teks hook; tanpa intro |
| Konflik / penasaran (3 dtk – ¾ klip) | Tahan penonton | Open loop: pertanyaan/taruhan/masalah yang jawabannya ditahan; pattern interrupt tiap ±2–4 detik (potongan, zoom, teks, B-roll) — **mengikuti isi**, bukan efek demi efek `[dari-repo]` |
| Payoff | Bayar janji hook | Jawaban/puncak/momen lucu terjadi JELAS, bukan tersirat. Bila payoff lemah, momennya salah — ganti momen, jangan tambah efek |
| Loop ending | Dorong replay / tonton ulang | Akhir menyambung ke awal (kalimat/visual yang sama) atau punchline cepat. Hindari outro panjang dan kalimat penutup generik. Teknik lengkap + durasi ideal per niche (sebagai `[hipotesis]`, bukan fakta): [`references/series-playbook.md`](references/series-playbook.md) §3 dan §5 |

- **Buang dead air:** potong jeda dan filler; pertahankan jeda dramatis yang disengaja `[dari-repo]`.
- **Durasi Shorts — aturan campaign/brief selalu menang; bila campaign TIDAK mencantumkan aturan durasi, target 11–25 dtk + loop mulus** `[perlu-verifikasi]` (data vendor korelasional: Returbe 48.804 Shorts — median views 21–30 dtk 25,0 rb vs 31–45 dtk 10,4 rb; TrendReport 3,47 jt video — <15 dtk +13%, 15–30 dtk +8%, 30–60 dtk −1% vs median kanal sendiri): **31–90 dtk adalah zona mati**. Akhiri klip supaya menyambung ke awal (loop). Default lama 40–47 dtk `[dari-repo]` untuk stream/challenge TIDAK LAGI dipakai untuk Shorts — hanya bila brief/campaign menuntut busur lebih panjang. Patuhi rentang durasi brief bila ada (mis. Nada Doaku 30–60 dtk; Whop min 8 dtk) dan maksimum platform (Shorts 3 mnt, TikTok 60 mnt, Reels 20 mnt, ≤3 mnt untuk non-follower) `[dari-repo]`. Jangan memanjangkan demi durasi, jangan memotong payoff demi klip pendek.

### 5.3 Judul, caption, hashtag, cover, CTA

Detail per platform (jumlah hashtag, penempatan, kata kunci, teks cover) ada di [`references/metadata-playbook.md`](references/metadata-playbook.md). Ringkasan aturan yang berlaku untuk semua platform. Playbook v3 diperbarui dari riset resmi (RESEARCH §1–§2): kata kunci pencarian (SEO TikTok/YouTube/IG), deskripsi, playlist/seri per platform, dan daftar engagement bait yang dilarang (§6 playbook).

- **Judul (Shorts: untuk PENCARIAN, bukan feed — judul tidak tampil di feed Shorts):** frasa pencarian dulu (kata polos yang orang ketik + nama kreator/topik), <60 karakter, akurat, branding terakhir. 1 janji yang sama dengan isi klip, bukan janji yang lebih besar. Kata kunci utama diucapkan di detik pertama + tampil di layar (kata yang diucapkan ikut jadi SEO). Jangan keyword stuffing.
- **Caption:** kalimat pertama = hook tertulis (banyak penonton membaca caption sebelum menonton). Informasi penting di awal; hashtag dan tautan di akhir.
- **Hashtag = sinyal ringan, bukan hack:** 2–3 hashtag topik di deskripsi (+ hashtag format/kampanye bila diwajibkan); >60 hashtag = semua diabaikan; **#Shorts tidak perlu**; sampel Metricool: hashtag <1% views. Jangan memakai hashtag populer yang tidak berhubungan dengan isi demi jangkauan. Detail + sumber: `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §5.
- **Cover / thumbnail:** pakai frame momen puncak (ekspresi/aksi terkuat), bukan frame pertama bila frame pertama datar. Teks cover ≤5 kata, kontras tinggi, di dalam safe zone cross-post (x120–888, y288–1248 `[dari-repo]`). Teks cover harus benar — bukan janji yang tidak ada di video.
- **CTA (maks 1, di akhir, bukan di hook):** boleh — pertanyaan terbuka ("menurutmu siapa yang menang?"), ajakan tonton klip lanjutan, follow bila ada alasan nyata. Dilarang (engagement bait, RESEARCH §1.3): "komen X", "like kalau kamu ...", "tag 3 teman", "komen biar FYP" — komentar jadi spam kata yang sama, bukan diskusi.

### 5.4 Posting sebagai eksperimen (bukan jadwal tetap)

Jadwal **07:00 + 19:00 WIB, 2x/hari per channel** adalah DEFAULT operasional (keputusan pemilik repo D7, 4 Des 2026 — lihat `config.example.yaml` `posting:`) `[dari-repo]`. Default BUKAN bukti jam tersebut optimal — ia adalah titik awal yang **ikut diuji** sebagai variabel eksperimen. Jangan mengganti jam secara buta, dan jangan mempertahankan jam tanpa data.

**Desain eksperimen — variabel tunggal** (template siap isi + kalender uji 4 minggu: [`references/experiment-playbook.md`](references/experiment-playbook.md)):

1. **Pilih 1 variabel** per eksperimen: hook, jam posting, durasi, cover, atau judul. Variabel lain dibuat sama (klip sejenis, platform sama, kanal sama).
2. **Tentukan 2 kondisi** (A = default, B = varian baru) dan **selingi A/B/A/B** — jangan semua A dulu lalu semua B (tren harian/mingguan mengacaukan hasil) `[perlu-verifikasi]`.
3. **Sampel minimum ≥5 klip per kondisi** (≥10 lebih baik) `[perlu-verifikasi]` (angka praktis, bukan uji statistik formal).
4. **Metrik keputusan (urutan penting):** retention 3 detik → completion % → avg watch time → shares/saves → komentar bermakna → views (PALING AKHIR — views paling dipengaruhi lotre distribusi).
5. **Aturan keputusan:** adopsi B hanya bila **median** retention 3 detik ATAU completion naik **≥5 poin persentase** pada sampel minimum, tanpa pelanggaran kepatuhan. Selisih <5 poin / sampel belum cukup = **"belum bisa diputuskan — lanjutkan sampel"**.
6. **Catat semuanya** di `clip-performance-loop` (tanggal, jam, varian, metrik 24 jam / 48 jam / 7 hari). Tanpa catatan, eksperimen = tebakan.

**BOLEH diuji:** hook, jam, durasi, cover, judul. **TIDAK BOLEH diuji dengan melanggar aturan:** apa pun yang melanggar campaign brief, kebijakan platform, atau larangan etika §4 (mis. menguji judul menyesatkan "demi data" tetap dilarang).

**Aturan posting Shorts (riset Des 2026 — `../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md` §6):** vonis di **48 jam** (bukan 8 jam — tes distribusi bergelombang 24–72 jam, lonjakan telat hari 5–10 / 25–30) vs **median kanal sendiri**; **jangan hapus + upload ulang** file yang sama (risiko dianggap spam — FAKTA RESMI, Sherman; buat versi baru dengan opening berbeda); **1 klip = 1 channel** (file identik memecah sinyal + risiko reused-content); 1/hari/channel sudah di ceiling — bila kualitas hook/komentar tidak terjaga, turun ke 3–4/minggu di channel terbaik.

### 5.5 Seri & format berulang — tanpa jadi "mass-produced"

Detail: [`references/series-playbook.md`](references/series-playbook.md). Satu seri = nama seri + pola hook + template visual yang SAMA, isi tiap episode BERDIRI SENDIRI (payload selesai di episode itu; cliffhanger spesifik dijawab episode berikut dalam 5 detik pertama). Template episode 30–45 dtk: recap hook 2–3 dtk → eskalasi 15–25 dtk → cliffhanger 3–5 dtk (RESEARCH §3.3). Vital sign seri: konversi Episode 1 → 2.

**Batas aman (FAKTA RESMI, RESEARCH §1.3):** YouTube "inauthentic content" (15 Jul 2025), TikTok CG (24 Sep 2026), IG (30 Apr 2026) — template repetitif tanpa variasi substansi per video = tidak bisa dimonetisasi / FYF-ineligible / tidak direkomendasikan. Uji IG: bila kontribusimu dihapus dan postingan praktis tetap sama, itu butuh lebih banyak dirimu di dalamnya. Variasikan hook, pacing, dan sudut pandang tiap episode; tiap scene memakai gambar yang benar-benar berbeda.

### 5.6 Riset tren terukur

Detail: [`references/trend-research.md`](references/trend-research.md). Prosedur 6 langkah (30 menit/minggu): tetapkan niche → cek 3 sumber resmi/publik (TikTok Creative Center filter Indonesia, autocomplete pencarian TikTok, Google Trends) → saring relevansi (3× "ya") → **cek hak cipta audio** (library in-app / komersial; JANGAN tempel lagu komersial dari editor luar; JANGAN ganti audio live campaign) → uji 1 klip → putuskan dari retention vs median kanal. Tren di luar niche atau tanpa lisensi audio = DITOLAK dan dicatat alasannya.

## 6. Output & kriteria lulus

Untuk tiap klip, skill ini menghasilkan:

| Output | Kriteria lulus |
|---|---|
| Hook terpilih + 3 varian teks (bila diminta) | Varian dari pola di hook-library; hook ≤3 detik; terbaca tanpa suara; bukan clickbait; skor `score_hook.py` ≥60 (tulis ulang bila <60) |
| Struktur retention (beat sheet) | Hook → konflik/open loop → payoff jelas → loop ending; tiap beat ada alasan bertahan |
| Seri / format berulang (bila ada) | Nama seri + pola hook + template visual sama; tiap episode berdiri sendiri + cliffhanger spesifik; lolos checklist batas aman series-playbook §4 |
| Riset tren (bila ikut tren) | Topik/audio dari sumber §5.6; relevansi niche 3× "ya"; audio lolos checklist hak cipta |
| Metadata per platform | Judul + caption + hashtag + teks cover sesuai metadata-playbook; CTA ≤1 dan bukan engagement bait; tidak ada klaim jaminan viral |
| Rencana eksperimen | 1 variabel, 2 kondisi, sampel minimum ≥5/ kondisi, metrik + aturan keputusan tertulis sebelum posting |
| Kepatuhan | Lolos cek campaign (bila ada) + kebijakan `policies.md`; tidak ada item larangan §4 |

**Lulus keseluruhan:** semua baris di atas terpenuhi, dan klip diteruskan ke `clip-qa-gate` sebelum upload. **Gagal:** hook tidak terukur, metadata menjanjikan lebih dari isi, atau eksperimen tanpa sampel minimum — kembali ke §5, jangan upload dulu.

## 7. Perangkap

| Perangkap | Kenapa berbahaya | Perbaikan |
|---|---|---|
| Menilai hook dari views klip | Views dipengaruhi distribusi, bukan hanya hook | Nilai dari retention 3 detik + completion |
| Menilai klip di bawah 48 jam / dari headline views | Tes distribusi bergelombang 24–72 jam; angka publik lag; headline views ≠ engaged views | Vonis di 48 jam vs median kanal sendiri (`clip-performance-loop` §4.1) |
| Hapus + upload ulang klip sepi | Risiko dianggap spam (Sherman); membuang data retensi; Short yang dihapus tidak bisa naik telat | Buat versi baru dengan opening berbeda, jangan file yang sama |
| Posting klip yang sama ke banyak channel | Memecah sinyal engagement + risiko reused-content | 1 klip = 1 channel; momen yang layak di channel lain diedit ulang nyata berbeda |
| Mengganti jam posting setelah 1 klip sepi | 1 klip = noise, bukan sinyal | Tunggu sampel minimum (§5.4); selingi A/B |
| Mengubah 2 hal sekaligus (hook + jam) lalu mengklaim "jam baru lebih bagus" | Tidak tahu penyebab perubahan | Variabel tunggal; yang lain dibuat sama |
| Hook menjanjikan yang tidak ada di klip | Clickbait → penonton keluar cepat, retention jatuh, dan melanggar §4 | Hook = momen terkuat yang BENAR-BENAR ada di klip |
| Pattern interrupt tiap detik | Efek demi efek melelahkan; penonton keluar | Interrupt mengikuti isi, maks ~1 transisi gaya per ±5 detik `[dari-repo]` |
| CTA "komen X" di semua klip | Komentar jadi spam kata sama; risiko engagement bait | 1 CTA relevan isi, di akhir; pertanyaan terbuka |
| Hashtag populer tak berhubungan | Menarik penonton yang salah → retention jatuh | Hashtag topik + campaign saja |
| Menganggap default 07:00/19:00 sudah optimal | Default = keputusan operasional, bukan hasil uji | Uji jam lain dengan sampel minimum |
| Membaca rata-rata views, bukan median | 1 klip viral menutupi 9 klip sepi | Pakai median untuk keputusan adopsi |

## 8. Referensi

- [`references/hook-library.md`](references/hook-library.md) — 34 pola hook per tipe konten (indeks; isi dipecah ke hook-library-streamer-gaming/fakta-musik-podcast/edukasi-review). Status `[menunggu-review-penutur-asli]` (D12).
- [`references/hook-campaign.md`](references/hook-campaign.md) — contoh hook per kategori campaign (jualan viral, musik, event, kecantikan, berhadiah) + aturan reorder tanpa clickbait.
- [`references/youtube-algorithm.md`](references/youtube-algorithm.md) — sinyal Shorts, diagnosis klip stuck via Studio, engagement (komentar unpinned, balas komentar), strategi channel campaign, eksperimen murah.
- [`references/metadata-playbook.md`](references/metadata-playbook.md) — judul/caption/hashtag/cover per platform + kata kunci pencarian, deskripsi, playlist/seri, daftar engagement bait.
- [`references/series-playbook.md`](references/series-playbook.md) — format seri + loop ending + durasi ideal per niche (`[hipotesis]`) + batas aman "inauthentic/unoriginal" (YouTube 15 Jul 2025, TikTok 24 Sep 2026, IG 30 Apr 2026).
- [`references/trend-research.md`](references/trend-research.md) — prosedur riset tren 6 langkah + cek hak cipta audio + uji relevansi.
- [`references/experiment-playbook.md`](references/experiment-playbook.md) — template eksperimen siap isi + kalender uji 4 minggu.
- [`scripts/score_hook.py`](scripts/score_hook.py) — penilai hook checklist terukur (skor 0–100 + saran + 3 varian A/B).
- [`../../references/platform-specs.md`](../../references/platform-specs.md) — durasi maks, safe zone, loudness (terverifikasi 3 Des 2026).
- [`../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md`](../../docs/RESEARCH-SHORTS-VIEWS-2026-12.md) — riset Des 2026: kenapa Shorts stuck (aturan orisinalitas 1 Okt 2026, zona mati durasi 31–90 dtk, vonis 48 jam) + hook, caption, SEO, posting.
- [`../../references/policies.md`](../../references/policies.md) — hak cipta, orisinalitas, larangan etika, kejujuran growth.
- [`../whop-clip-ship/campaign-rules.md`](../whop-clip-ship/campaign-rules.md) — aturan campaign (menang atas taktik skill ini).
- [`../clip-qa-gate/SKILL.md`](../clip-qa-gate/SKILL.md) — gerbang QA sebelum upload.
- [`../clip-performance-loop/SKILL.md`](../clip-performance-loop/SKILL.md) — pencatatan metrik + analisis mingguan.
- `config.example.yaml` (`posting:`) — jadwal default 07:00 + 19:00 WIB.
