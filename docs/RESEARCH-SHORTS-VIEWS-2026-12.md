# Riset — Kenapa Shorts Stuck di Views Rendah & Cara Bikin Meledak (11 Des 2026)

> **Sumber:** riset web mendalam 11 Des 2026 (`research_notes/shorts-views-explode-research-20261211-1317/report.md`
> — baca file itu untuk kutipan lengkap + daftar sumber). Dokumen ini ringkasan
> operasionalnya untuk repo ini; **jangan duplikasi isinya ke skill lain —
> tautkan ke sini.**
>
> **Konteks lapangan (Des 2026):** 10 channel clipping kecil (0–30 subscriber),
> klip vertikal 20–35 detik dari materi kreator (podcast, MV, campaign),
> caption karaoke + narasi, loudnorm −14 LUFS. Hasil tipikal: **4–27 views
> publik setelah 8+ jam**, nyaris tidak bergerak sesudahnya. Satu channel
> (30 subs) konsisten paling bagus.
>
> **Label yang dipakai di dokumen ini:**
> - `FAKTA RESMI` = dinyatakan YouTube (Help, blog, Creator Insider) + URL sumber.
> - `DATA VENDOR` = dataset bernama, **korelasional** (bukan sebab-akibat), sumber +
>   ukuran sampel dicantumkan; belum diuji di kanal sendiri.
> - `FOLKLORE` = banyak diulang kreator, **tanpa sumber YouTube dan tanpa dataset**
>   — bukan aturan, jangan dipakai sebagai aturan.
> - Angka threshold vendor (mis. "viewed ≥75%") **bukan aturan** — lihat §2.
>
> **Jangan duplikasi §1.3:** sisi kebijakan *monetisasi* (YouTube "inauthentic
> content" 15 Jul 2025, TikTok CG 24 Sep 2026, IG 30 Apr 2026) sudah lengkap di
> [`RESEARCH-2026-12.md`](RESEARCH-2026-12.md) §1.3. Dokumen ini membahas
> perubahan *distribusi/rekomendasi* 1 Okt 2026 + taktik Shorts — mekanisme
> yang berbeda.

## 1. Vonis — 3 penyebab klip stuck (berurutan dari yang paling struktural)

### 1.1 Aturan orisinalitas 1 Okt 2026 — `FAKTA RESMI`, penyebab paling besar

- 1 Okt 2026 TeamYouTube: sistem rekomendasi diubah untuk **"further prioritize
  original content and reduce the reach of content re-uploaded from other
  creators without adding anything of your own."** Channel yang "identified as
  primarily aggregating or re-uploading other creators' videos without
  significant changes will likely see less distribution within the Shorts feed."
  Sumber: https://pacinghouse.com/guides/youtube-shorts-original-content/
  (dibaca langsung, terverifikasi 11 Des 2026);
  https://outlierkit.com/resources/youtube-shorts-original-content-update/
  (index).
- **Yang TIDAK dihitung** sebagai nilai tambah (Rene Ritchie, Creator Liaison,
  Creator Insider 1 Okt 2026, via Pacing House — terverifikasi): voice-over
  yang **hanya mendeskripsikan apa yang ada di layar**; flip, crop, perubahan
  kecepatan, filter, border, dan perubahan template massal. "Minor technical
  edits or template-based changes" tidak dihitung (TeamYouTube).
- **Dampak langsung ke operasi ini:** caption karaoke + narasi deskriptif +
  normalisasi loudness adalah persis edit teknis/template yang YouTube bilang
  tidak dihitung. Bila narasi hanya menjelaskan aksi di layar, channel masuk
  kategori yang jangkauannya dikurangi.
- **Yang DIHITUNG** (Pacing House, terverifikasi): komentar orisinal,
  nilai edukasi, editing unik; suara sendiri, storytelling, sudut pandang
  khas; klip untuk critical review; reaction DENGAN komentar; edited footage
  + storyline dan komentar. Uji Pacing House: *"if the borrowed clip were
  removed, would anything of yours be left? If not, it's a re-upload with
  extras."*
- **Dinilai per CHANNEL ("primarily"), bukan per video.** Jangkauan dievaluasi
  ulang bila channel berubah ke konten orisinal — **tanpa jadwal yang
  dipublikasikan** YouTube. Izin kreator asli adalah soal terpisah dan tidak
  menggantikan nilai tambah.
- Perubahan ini **tidak menghapus video dan tidak melarang clipping** — ia
  mengurangi jangkauan. Channel clipping yang menambah komentar/cerita nyata
  masih bisa jalan; channel yang mayoritas re-upload mentah tidak bisa
  berharap jangkauan lama kembali.

### 1.2 Durasi 20–35 detik nyangkut di zona mati 31–90 detik — `DATA VENDOR`

- Returbe (48.804 Shorts, channel 1 rb–200 rb subs): median views 21–30 dtk
  **25,0 rb** vs 31–45 dtk **10,4 rb** vs 46–60 dtk **6,1 rb**; "31 to 90
  seconds is the dead zone" — https://returbe.com/blog/how-long-should-a-youtube-short-be/
  (index, korelasional).
- TrendReport (3,47 jt video): <15 dtk **+13%**, 15–30 dtk **+8%**, 30–60 dtk
  **−1%** vs median kanal sendiri —
  https://trendreport.com/intelligence/how-long-should-a-youtube-short-be/
  (index, korelasional).
- Virlo: kanal <1 rb subs, <15 dtk **1,04×**; kanal 1–10 rb subs, <15 dtk
  **1,66×** — https://virlo.ai/data/how-long-should-a-youtube-short-be/
  (index, korelasional).
- **Target kerja: 11–25 detik + loop mulus** (akhir menyambung ke awal).
  Klaim sebaliknya ("30–45 dtk sweet spot") beredar di panduan vendor
  **tanpa dataset** di belakangnya — jangan dipakai.
- Catatan: **aturan durasi campaign/brief selalu menang** — target 11–25 dtk
  ini HANYA dipakai bila campaign TIDAK mencantumkan aturan durasi (Whop
  min 8 dtk tetap dipatuhi; Nada Doaku 30–60 dtk tetap dipatuhi). Potong
  sependek mungkin tanpa merusak busur cerita.

### 1.3 Vonis di 8 jam memakai metrik yang salah — `FAKTA RESMI` + `DATA VENDOR`

- Sejak **31 Mar 2025** satu view dihitung begitu Short mulai diputar atau
  di-replay, **tanpa minimum waktu tonton**; metrik ketat lama bertahan
  sebagai "engaged views" (penonton bertahan melewati detik awal, loop
  tidak dihitung) dan itulah yang dihitung untuk earnings/Partner Program
  — https://outlierkit.com/resources/youtube-shorts-algorithm/ dan
  https://superdirector.app/how-to/youtube-shorts-algorithm-explained
  (keduanya dibaca langsung, terverifikasi 11 Des 2026). **Vonis Short dari
  headline views saja = salah baca; pakai engaged views + APV +
  "chose to view".**
- Angka views publik **telat/lag** — YouTube sendiri bilang hitungan bisa
  butuh waktu dan diverifikasi, kadang beberapa hari. Flat setelah 8 jam
  ≠ mati.
- Tes distribusi berjalan **bergelombang 24–72 jam**; lonjakan telat itu
  normal (lihat §3). **Vonis di 48 jam**, bukan 8 jam.

## 2. Sinyal algoritma Shorts — apa yang dihargai, apa yang tidak

### 2.1 Mekanisme — `FAKTA RESMI`

- Setiap Short ditayangkan ke **seed audience** kecil (orang yang mungkin
  menyukainya); jangkauan melebar atau mengecil tergantung respons mereka.
  Todd Sherman (Shorts product lead), Creator Insider Q&A 23 Agu 2023:
  *"Find a set of people that may enjoy your video and depending on how
  that goes, it may get a lot more traffic or it may kind of taper off"*;
  *"The audience is the algorithm."* —
  https://outlierkit.com/resources/youtube-shorts-algorithm/ (terverifikasi).
  Halaman yang sama menegaskan: **"YouTube has not published the signals
  or any weights for Shorts."**
- Tiga kelompok sinyal resmi (YouTube Help, via Superdirector —
  terverifikasi): **appeal** (penonton memilih menonton, mengabaikan, atau
  tap "Not interested" — terlihat di Studio sebagai `Shown in feed` dan
  `How many chose to view`); **engagement** (bertahan menonton: % yang
  memilih menonton, average view duration, average percentage viewed);
  **satisfaction** (suka atau tidak: likes + hasil survei pasca-tonton).
- Personalisasi memakai watch history, search history, likes/dislikes,
  "Not interested", dan survei kepuasan (YouTube Help, "How YouTube
  recommendations work"). Shorts dan long-form punya watch history
  terpisah. **Topik yang jelas** (judul, kata yang diucapkan, caption,
  teks on-screen) yang menemukan seed audience yang tepat — bukan jumlah
  subscriber channel.

### 2.2 TIDAK ADA threshold resmi — semua angka % online adalah hipotesis vendor

- YouTube **tidak mempublikasikan** nilai bagus/buruk untuk viewed-vs-swiped-away,
  APV, atau ukuran seed audience. Perbandingan yang benar: tiap Short vs
  **median Shorts kanal sendiri**.
- Angka yang beredar (saling bertentangan, tanpa sumber YouTube):
  Autora (Nov 2026): viewed ≥75% + APV ≥90% untuk melebar; <65% viewed /
  <75% APV = plateau; tier viral 76–85%+ viewed, 98–125%+ APV —
  https://www.autora.live/blog/youtube-shorts-explore-exploit-algorithm-retention-cohort-hack-2026
  (index). Socialync (2026): gate ≈65% retention untuk Shorts <30 dtk,
  50% untuk 30–60 dtk; seed 50–500 penonton, ~70% non-subscriber —
  https://www.socialync.io/blog/youtube-shorts-algorithm-2026 (index;
  halaman itu sendiri mengakui threshold-nya "general guidance…
  not platform confirmed absolutes"). ContentMatch (Nov 2026): 70%+ viewed
  dibutuhkan, 80%+ viral, APV >100% via loop; <70% berhenti ditayangkan —
  https://contentmatch.io/youtube-shorts-algorithm-viewed-vs-swiped-ratio-2026/
  (index). Ukuran seed batch menurut vendor: 50–500, 500–1.500, atau
  500–2.000 — semuanya tebakan.
- **Loops/replays adalah sinyal positif kuat** (vendor): Short yang ditonton
  1,5× lebih berharga dari yang ditonton 0,9×; APV bisa >100% karena Shorts
  auto-repeat.
- **Likes** = "one of hundreds of signals" (`FAKTA RESMI`). Hierarki
  shares > comments > remixes > likes adalah **konsensus vendor, bukan
  fakta resmi** — https://blitzcutai.com/blog/youtube-shorts-algorithm-2026,
  https://ytshark.com/youtube-shorts-algorithm/,
  https://audience.my/youtube/youtube-shorts-algorithm/ (semua index).
- **"First-hour velocity" = `FOLKLORE`.** Tidak ada dukungan resmi; YouTube
  justru menjelaskan distribusi melebar bergelombang selagi tiap audiens
  baru merespons baik, dan Shorts bisa naik di hari ke-2–3 atau berminggu
  kemudian.

## 3. Diagnosis Shorts stuck — pakai Studio, bukan angka publik

- **"View jail" / "shadowban" = istilah kreator, bukan fitur YouTube**
  (`FAKTA RESMI` secara negatif): "Shorts view jail is creators' name for
  Shorts that stay stuck at 0, or close to it… You will not find the phrase
  in YouTube's help pages, and there is no switch or penalty by that name."
  — https://hookcompass.com/blog/youtube-shorts-0-views/ (terverifikasi).
  Short di 0 setelah sehari = nyaris tidak ditayangkan ke siapa pun.
- **Dua macet yang berbeda — diagnosis dulu, baru perbaiki**
  (https://www.ryxa.io/blog/why-are-my-youtube-shorts-not-getting-views —
  terverifikasi):
  - `Shown in feed` **rendah** = YouTube nyaris tidak mengujinya. Penyebab:
    topik/kompetisi/musim, restriksi (klaim hak cipta, batas usia, Made for
    Kids), demosi reused-content, atau antrean tes belum sampai. Cek kolom
    **Restrictions** di halaman Content.
  - `Shown in feed` OK tapi **sedikit yang memilih menonton** = orang
    melihat lalu swipe. Masalahnya di **opening** (§4).
- **Aturan 48 jam:** "Give a new Short a day before you judge it" (HookCompass,
  terverifikasi); Trendo (12.076 Shorts): "At 24 hours, note views vs channel
  median and APV. At 48 hours, check again." —
  https://www.trendo.studio/blog/why-your-shorts-stopped-getting-views/
  (index).
- **Lonjakan telat itu normal (data agregat)** — Socialinsider, 3 jt Shorts
  dari 56 rb akun Jan–Des 2025: rata-rata views 1–5 hari **833**; 5–10 hari
  **1.786**; 10–15 hari **150**; 15–20 hari **555**; 20–25 hari **500**;
  **25–30 hari 3.310** — lonjakan terbesar sering datang hampir sebulan
  setelah terbit — https://www.socialinsider.io/blog/how-long-does-it-take-for-yt-shorts-to-get-views/
  (terverifikasi). **Caveat:** sampelnya brand dengan 1 rb+ followers,
  bukan kanal 0–30 subs — jangan asumsikan Short 4 views akan meledak ke
  3.000. Yang dibuktikan: "flat setelah 8 jam" ≠ mati.
- **Studi kecil pemulihan 0-view** — AdaptiveMarketers (5 Des 2026), 2.224
  Shorts dari 316 channel, Okt 2026, median 27,1 jam antar cek: dari 22
  Shorts yang pertama terlihat di 0 views, 20 punya views di cek berikut,
  14 mencapai 100+, 6 mencapai 1.000+; dari 232 di bawah 100 views, 155
  mencapai 100+, 48 mencapai 1.000+ —
  https://blog.adaptivemarketers.com/youtube-shorts-stuck-at-0-views.html
  (index; grup nol kecil dan tidak acak — "20 of 22 is not the chance that
  your Short recovers").
- **Subscriber count / umur channel BUKAN penyebab** (`FAKTA RESMI`):
  dokumentasi publik YouTube tidak menyebut umur channel sebagai penghalang;
  Sherman menjelaskan sistem mencoba mencocokkan tiap unggahan dengan seed
  audience, bukan menahan video berdasarkan umur channel (HookCompass,
  terverifikasi). Data Metricool via Superdirector (terverifikasi): akun
  di bawah 2.000 subscriber rata-rata 482→1.290 views per Short (+168%
  year over year) — "Small accounts can reach strangers because the feed
  ranks the Short, not the channel."
- **Yang membuat Short keluar dari stuck:** tidak ada yang "menyelamatkan"
  satu Short setelah tes seed-nya gagal — Sherman: "If that didn't go how
  you wanted to go, learn from it and move forward and try again" (via
  OutlierKit, terverifikasi). Breakout terjadi di **Short BERIKUTNYA** bila:
  seed audience bertahan melewati detik awal (chose-to-view tinggi), APV
  tinggi (ideal lewat loop), dan topik cocok dengan klaster audiens nyata
  — lalu distribusi melebar bergelombang ke audiens yang makin besar.

## 4. Hook + caption

### 4.1 Hook — keputusan swipe di bawah 1 detik — `DATA VENDOR` + mekanisme `FAKTA RESMI`

- Astryx, analisis 800 Shorts yang melewati 500 rb views: keputusan swipe
  rata-rata **0,8 detik**; hook yang bertahan punya tiga ciri — wajah
  ≥60% frame, kalimat deklaratif **<8 kata** (tanpa pembuka, tanpa greeting,
  tanpa "hey guys"), dan **perubahan visual** (cut, zoom, text pop, pergeseran
  warna) tepat di **0,8–1,2 dtk**; tanpa perubahan itu, retensi turun 41%
  di detik ke-3. **Question hook underperform** karena butuh pemrosesan
  sebelum keputusan stay/swipe —
  https://www.astryxlab.net/youtube-short-script-guide (index; live open
  gagal 11 Des 2026 — perlakukan sebagai index-only).
- TalvexAI: "you really only get 1.5 seconds of visual permission";
  pattern interrupt 0,0–0,5 dtk → janji payoff 0,5–1,5 dtk (hasil spesifik)
  → bukti langsung dari 1,5 dtk; jangan buka dengan logo, fade lambat, atau
  talking head statis —
  https://talvexai.com/blog/youtube-shorts-automation-how-to-fix-low-views-and-retention-with-ai-in-2026
  (index).
- Vidgly: hook terjadi di frame 1–3; setelah frame 5, 40% scroller kasual
  sudah hilang — https://www.vidgly.com/blog/how-to-write-a-hook-that-stops-scrolls-in-05-seconds
  (index).
- **Pola yang bekerja untuk klip hasil potongan** (konsensus vendor):
  (1) **payoff dulu** — tunjukkan hasil/angka/before-after/kalimat paling
  mengejutkan di awal, baru jelaskan konteks ("hook harus menyatakan
  payoff, bukan mendeskripsikan topik"); (2) **pattern interrupt** —
  kontradiksi ("[ekspektasi] tapi [kenyataan berlawanan]"), klaim berani,
  atau jolt visual; (3) **curiosity gap** — beri petunjuk, tahan infonya,
  ungkap di 0:20–0:30 (lebih lemah dari payoff-first untuk audiens dingin);
  (4) **mulai di tengah aksi/kalimat** — buka dari frame paling menarik
  dari momen itu, bukan dari awal kronologis klip sumber; (5) **stakes** —
  biaya konkret, bukan janji samar.
- **Momen harus self-contained.** Klip podcast/musik/campaign yang dipotong
  dari tengah "often depends on something viewers never saw. Each Short
  needs to make sense on its own, to someone who has never heard of you."
  — https://www.ryxa.io/blog/why-are-my-youtube-shorts-not-getting-views
  (terverifikasi). Tambah **kalimat framing 1 detik** (teks on-screen +
  suara) yang memberi konteks yang hilang SEBELUM klip berjalan, atau pilih
  momen yang berdiri sendiri.
- **Pacing sesudah hook:** perubahan visual tiap 2–3 detik (TalvexAI;
  Socialync: "If a viewer sees the same frame for more than 4 seconds,
  they swipe" — index). Struktur yang berulang: Hook 0–2 dtk → Konteks
  2–5 dtk → Eskalasi (tiap beat makin cepat) → Punch/payoff → Loop close.
  **Potong video TEPAT di payoff**, jangan sesudahnya.

### 4.2 Caption — format lebih penting dari sekadar ada — `DATA VENDOR`

- **Word-by-word / karaoke hybrid adalah format yang paling didukung
  datanya.** KreateFlo A/B test 40 Shorts: caption animasi word-by-word
  menaikkan rata-rata watch time **48% → 79%**, dan swipe-away di 3 detik
  pertama **41% → 19%**; "hybrid sweet spot" = **2–4 kata terlihat
  bersamaan dengan highlight karaoke** pada kata aktif — mengalahkan
  flash satu kata yang terisolasi —
  https://kreateflo.com/blog/when-to-use-one-word-captions-vs-multi-line-captions
  (index; sampel vendor kecil — perlakukan sebagai arah, bukan hukum).
- **Chunking:** 1–3 kata per klaster, kata aktif warna kontras tinggi
  (kuning/hijau/cyan), kata non-aktif putih/abu; sans-serif bold tebal
  (Montserrat Extra Bold, Roboto, Inter) dengan shadow/stroke —
  https://scribestamp.com/blog/how-to-create-word-by-word-animated-subtitles-tiktok-reels-shorts/
  (index). RenderCut: chunk 3–5 kata, highlight satu keyword per chunk;
  caption statis kalimat penuh terasa kuno —
  https://rendercut.io/how-to-add-captions-to-youtube-shorts (index).
- **Posisi/ukuran:** tengah atau bawah-tengah, di sepertiga bawah "safe
  zone" supaya tidak tertutup UI YouTube; teks besar tebal (44–56 px,
  weight 700–900) — https://capsai.co/blog/how-to-add-subtitles-to-youtube-shorts
  (index). Klaim CapsAI "captioned videos see 12–25% higher AVD"
  tidak bersumber — `FOLKLORE`.
- **Baris pertama caption = hook**, bukan transkrip verbatim dari
  pembukaan yang bertele-tele (RenderCut).
- **Caption statis kalimat penuh merugikan:** penonton membaca duluan
  dalam 1,5 dtk, menebak punchline, lalu swipe (ScribeStamp).
- **Kenapa caption membantu di luar retensi:** YouTube mengindeks teks
  caption dan memakainya untuk mencocokkan Shorts ke query pencarian;
  sebagian besar Shorts ditonton tanpa suara (RenderCut, index).
  **Tambah track subtitle SRT di Studio** juga, supaya teks tetap
  terindeks untuk pencarian sementara burned-in caption menangani styling.
- **Caption transkrip polos tidak dihitung sebagai orisinalitas** (Vyro —
  index): caption harus menambah konteks/hook/sudut pandang, bukan sekadar
  transkripsi.

## 5. Judul, deskripsi, hashtag, SEO Shorts

- **Judul TIDAK tampil di feed Shorts** (`FAKTA RESMI` secara mekanisme):
  di feed, video auto-play; penonton tidak memilih berdasarkan judul/
  thumbnail. OutlierKit: "What the viewer sees first: Title and thumbnail
  [long-form] vs The first seconds of the video [Shorts]"; "Most thumbnails
  are never seen because people are in the feed" (Sherman) —
  https://outlierkit.com/resources/youtube-shorts-algorithm/ (terverifikasi).
  Captson: "For viewers scrolling the Shorts feed, the video's opening
  matters more [than the title]" —
  https://captson.com/guides/youtube-shorts-seo (terverifikasi).
  **Tugas judul adalah pencarian** — bukan menghentikan swipe.
- **Judul (untuk pencarian)** — YouTube Search menimbang relevansi ("how
  well the title, tags, description and video content match your search
  query"), engagement (watch time untuk query itu), dan kualitas (via
  Captson, terverifikasi). Aturan YouTube sendiri: "Be accurate" (judul
  yang tidak cocok membuat penonton berhenti menonton, "which can impact
  discoverability"), "Be succinct" (kata terpenting di awal, branding di
  akhir), batasi ALL CAPS dan emoji. Maks 100 karakter; pakai **judul yang
  bisa dicari** (kata polos yang orang ketik: benda, tempat, masalah)
  daripada clickbait; di bawah ~60 karakter supaya tidak terpotong di
  player (Revid, index).
- **Kata yang diucapkan + teks on-screen + caption adalah SEO** — "the
  words you say and display are part of your SEO" —
  https://domer.io/blog/youtube-shorts-seo-analytics-and-audience-growth
  (index). Ucapkan frasa kunci judul di detik pertama dan tampilkan di layar.
- **Deskripsi (pendek, untuk pencarian)** — `FAKTA RESMI`: deskripsi "tell
  the YouTube algorithm and your viewers what the video is about" dan
  "search terms are matched with the video and the text in the description";
  maks 5.000 karakter (via Captson, terverifikasi). Baris pertama:
  deskripsikan video, ulang 1–2 kata utama di judul + deskripsi, unik per
  video. Lalu 3–5 hashtag.
- **Hashtag = sinyal ringan, bukan hack** (`FAKTA RESMI` + `DATA VENDOR`):
  >60 hashtag = semua diabaikan; jangan tambah hashtag yang tidak
  berhubungan; "the more tags you add, the less relevant they become".
  Maks 3 hashtag dari deskripsi yang YouTube anggap paling engaging muncul
  di dekat judul — **YouTube yang memilih, bukan tiga pertama** (klaim
  "tiga pertama" yang banyak diulang adalah salah). **#Shorts tidak
  diperlukan** — Short diklasifikasikan dari bentuk/durasi (via Captson,
  terverifikasi). Sampel Metricool: hashtag mendorong **<1% views** (via
  Superdirector, terverifikasi). Pakai 2–3 (atau 3–5) hashtag topik di
  deskripsi; jangan buang karakter judul untuk hashtag kecuali hashtag-nya
  memang topiknya.
- **Pinned comment:** URL di komentar dan deskripsi Shorts **tidak bisa
  diklik** (aturan anti-spam YouTube) — pinned comment berisi link hanya
  jadi penunjuk, bukan tautan; satu-satunya jalan keluar yang bisa diklik
  dari Short adalah tautan **Related Video** di bawah handle channel —
  https://everpop.app/blog/how-to-send-shorts-viewers-to-your-long-video
  (index). Pinned comment **tidak menaikkan distribusi** Shorts (tidak ada
  sumber YouTube yang bilang begitu); nilainya mengarahkan sedikit penonton
  yang tertarik + memancing diskusi. OutlierKit: Short 100 rb views biasanya
  hanya mengirim beberapa ratus orang ke video panjang yang ditautkan —
  https://outlierkit.com/resources/youtube-shorts-to-long-form/ (index).
  Pin pertanyaan untuk mengundang balasan, bukan tautan telanjang.
- **Tag video:** `FAKTA RESMI` — "Tags can be useful if the content of your
  video is commonly misspelled. Otherwise, tags play a minimal role in your
  video's discovery." Judul, thumbnail, dan deskripsi lebih penting (via
  Captson, terverifikasi).
- **Buang-buang waktu:** tembok hashtag; deskripsi keyword-stuffing
  (dilarang — "adding ordinary descriptive tags or repetitive sentences in
  the description is (still) prohibited", video "may be removed or
  penalised" — Captson, terverifikasi); menumpuk tag; A/B-testing judul
  Shorts (tidak bisa — Revid, index); terobsesi judul untuk performa feed
  (feed tidak menampilkannya); tautan di deskripsi (tidak bisa diklik di
  Shorts — Revid).
- Sejak **Jan 2026 pencarian YouTube punya filter Shorts** (menu Type) —
  Short yang judulnya bagus bisa terus mengumpulkan traffic pencarian
  berbulan-bulan, tidak seperti traffic feed —
  https://www.clyper.io/guides/youtube-shorts-seo (index). Ini alasan
  utama judul layak dikerjakan 2 menit per Short.

## 6. Posting — frekuensi, jam, hapus+upload ulang, multi-channel

### 6.1 Frekuensi — `FAKTA RESMI` + `DATA VENDOR`

- YouTube Help: "There is no minimum posting cadence required for your
  videos to perform well." Sherman (2023): "There is nothing in our systems
  that's like when you hit the five video or 10 Short threshold per day that
  you somehow unlock a secret" — via OutlierKit (terverifikasi) dan
  Superdirector (index).
- Metricool YouTube Trends 2026 (799.718 video, 71.177 akun): **hasil per
  Short terbaik di 2–4 unggahan/minggu** (5.872 views/Short di 2–4/minggu
  vs 5.087 di 4–7/minggu vs 3.535 di ≤0,5/minggu; total bulanan tetap naik
  dengan volume) — via https://abondy.com/blog/how-often-to-post-youtube-shorts
  (index, korelasional); dikuatkan tabel Superdirector.
- Praktisi sepakat **1/hari sebagai default channel baru** (pengujian, 30
  titik data cepat) dan 1–2/hari sebagai ceiling; 3/hari ceiling praktis
  untuk tim — https://slushybros.com/how-often-should-you-post-youtube-shorts/
  (index). **Untuk operasi ini: 1/hari/channel sudah di ceiling —
  masalahnya bukan volume. Jangan tambah volume; tambah kualitas per
  Short. Bila kualitas per Short tidak bisa dipertahankan di 1/hari, turun
  ke 3–4/minggu di channel terbaik dan pakai waktu yang hemat untuk
  hook/komentar.**
- **Jeda:** Shorts yang diposting **dalam 6 jam dari sebelumnya terukur
  lebih buruk** — beri jeda ≥6 jam (Trendo, index). Operasi yang posting
  1/hari/channel sudah aman di dalam channel; masalah hanya muncul bila
  beberapa channel memposting klip yang sama di jam yang sama (lihat §6.3).

### 6.2 Jam posting untuk audiens Indonesia — `DATA VENDOR` vs `FAKTA RESMI` "jam tidak penting"

- TrendReport, diperbarui 9 Des 2026, 50.220 unggahan oleh 162 channel,
  52 minggu terakhir: **Shorts di Indonesia terbaik 11:00–14:00 WIB (+6%
  vs rata-rata jam upload); hari terbaik Selasa (+5%)**. Jam tunggal
  terbaik: Sel 00:00 +49% (hanya 20 channel, 70 unggahan — noisy),
  Jum 23:00 +30%, Sel 22:00 +30%. Halaman itu sendiri memperingatkan:
  "Less than most advice suggests. The best three hours beat an average
  upload time by 19% [long-form], while… the title, the thumbnail and the
  topic move views far more than the clock." —
  https://trendreport.com/channels/best-time-to-upload/in-indonesia/
  (terverifikasi).
- Panduan generik (bertentangan satu sama lain): SocialPilot Indonesia
  (WIB) 09:00–10:00, 12:00–14:00, 19:00–21:00, hari terbaik Jum/Sab/Kam —
  https://www.socialpilot.co/insights/best-time-to-post-on-youtube (index);
  Flonnect: Indonesia 19:00–22:00 WIB, jendela setelah makan malam —
  https://flonnect.com/blog/best-time-to-upload-youtube-shorts/ (index);
  YouSEO: puncak tontonan 19:00–22:00 WIB hari kerja, puncak kedua Minggu
  siang; "the Best Time to Post tool reads your own channel's viewer
  activity… which beats any general rule once you have a few weeks of data"
  — https://youseo.app/youtube-monetization-indonesia (index).
- Sherman (`FAKTA RESMI`): jam tayang adalah "not something that we think
  about optimizing for" (kecuali berita, di mana kecepatan penting) — via
  OutlierKit (terverifikasi). Superdirector: "Publish time is not known to
  affect long-term performance. Posting when your audience is active can
  help early viewership."
- **Vonis untuk operasi ini:** slot 18:00–20:00 WIB saat ini **bisa
  dipertahankan** (di dalam puncak malam 19:00–22:00 menurut panduan
  generik) dan **bukan** penyebab 4–27 views. Satu-satunya tes murah yang
  layak: pindah **satu** channel ke 11:00–14:00 WIB selama 2 minggu dan
  bandingkan "chose to view" + views di 48 jam dengan channel malam.
  Jangan pindah 10 channel sekaligus — perbandingannya hilang. Begitu
  channel punya data beberapa minggu, pakai laporan Studio "When your
  viewers are on YouTube", bukan tabel generik apa pun. Efek yang
  diharapkan kecil (±6%) — jangan harap ini memperbaiki 4–27 views.

### 6.3 Hapus + upload ulang: JANGAN — `FAKTA RESMI` + praktisi

- Sherman: "There is a risk there that that gets seen as spam in our
  systems" — via OutlierKit (terverifikasi); HookCompass: "Sherman advised
  against it in the same Q&A, because it can be seen as spam. Make a new
  Short with a new opening instead" (terverifikasi).
- Kestroll (praktisi): file yang sama performanya kira-kira sama kedua
  kalinya karena tidak ada yang berubah dari sisi penonton; menghapus
  membuang data retensi yang dibutuhkan untuk belajar; tunggu 24–48 jam;
  bila ditayangkan tapi orang swipe, potong ulang opening-nya dan posting
  versi yang benar-benar baru; bila nyaris tidak ditayangkan, cek
  topik/cover/caption dan coba versi atau jam baru; **hanya repost bila
  ada yang rusak** (audio salah, ekspor buruk, caption keluar layar, typo)
  — https://www.kestroll.com/blog/delete-and-repost-flopped-video (index).
- Trendo: "A deleted Short cannot pick up later" (lonjakan telat, §3).
- Klaim jawaban komunitas YouTube bahwa fingerprinting membatasi beberapa
  unggahan berikut setelah hapus/upload ulang + resep "cooling-off 48 jam"
  adalah **konten komunitas, bukan YouTube** —
  https://support.google.com/youtube/thread/435016162/youtube-shorts-suddenly-not-getting-views?hl=en
  (index) — perlakukan sebagai `FOLKLORE`.

### 6.4 Satu klip, satu channel — dan konsolidasi 10 → 2–3 channel

- **File identik di banyak channel merugikan:** memecah watch time/CTR/
  komentar ke banyak URL alih-alih menggabungkannya di satu URL, risiko
  flag reused-content/spam via fingerprinting, dan friksi Copyright Match
  (uploader pertama menetapkan kepemilikan) —
  https://medium.com/@md.abir1203/why-you-shouldnt-upload-the-same-video-twice-on-youtube-and-how-to-distribute-without-splitting-18693058c3a0
  (index, klaim praktisi beralasan, bukan resmi). Digabung dengan tes
  "primarily aggregating" level channel (1 Okt 2026, §1.1), memposting
  klip yang sama ke 10 channel melipatgandakan jejak reused-content
  sambil membagi sinyal engagement. **Aturan: 1 klip, 1 channel, 1 upload.
  Bila satu momen layak di channel kedua, edit ulang secara nyata
  berbeda** (hook berbeda, sudut komentar berbeda, potongan berbeda) —
  atau jangan posting di sana.
- **Banyak channel di satu akun Google TIDAK dengan sendirinya dihukum:**
  satu akun Google bisa memegang beberapa channel YouTube via Brand
  Accounts; "YouTube does not penalize you for sharing a login across your
  own channels… Policy strikes land on the channel that broke the rule" —
  https://maqtai.com/blog/start-multiple-youtube-channels-one-email/
  (index). **Yang merugikan adalah perilaku yang biasanya menyertainya:**
  "posting the same file everywhere, or starting more channels than you can
  feed" (sumber sama); "uploading the same file to several channels, or
  posting near-identical videos over and over… reads as a spam pattern
  regardless of how it was made."
- Klaim bahwa YouTube menerapkan penalti level akun Google, atau bahwa
  device/proxy terpisah wajib dipakai, berasal dari marketing operator
  skala besar (mis. https://www.conbersa.ai/learn/youtube-channel-creation-at-scale,
  index) **tanpa sumber YouTube** — `FOLKLORE`; risiko kolateral level
  akun yang tersirat darinya **belum terkonfirmasi**.
- **Konsolidasi:** beri tiap channel yang tersisa **satu topik/vertikal
  kreator yang berbeda** supaya kecocokan seed audience bersih, dengan
  branding dan judul yang berbeda. Pertahankan channel 30 subs sebagai lead
  (satu-satunya yang punya riwayat seed terbukti); jeda channel terlemah
  daripada memberi mereka klip identik.

## 7. Growth lever di luar video — semuanya orde kedua

**Ringkasan jujur: tidak satu pun di bawah ini punya kekuatan yang
didokumentasikan YouTube untuk menaikkan *distribusi* Shorts. Mereka
membantu retensi, konversi, dan compounding — nyata, tapi orde kedua
dibanding hook + orisinalitas + topik.**

- **Membalas komentar.** Tidak ada pernyataan YouTube bahwa kecepatan
  membalas menaikkan ranking Shorts. Yang didokumentasikan: blog Insider
  YouTube (7 Jul 2026) mempromosikan **video replies** ke komentar (tap
  Reply → ikon kamera; pemberi komentar dapat notifikasi dan balasan Short
  muncul di dalam feed komentar) dan stiker Poll/Quiz/Q&A sebagai cara
  "turn views into fans" — https://blog.youtube/creator-and-artist-stories/grow-youtube-channel-interactive-shorts/
  (index). Klaim praktisi "balas tiap komentar di jam pertama — comment
  reply velocity is an engagement signal" (https://www.youtool.io/blog/youtube-growth-hacks,
  index) adalah `FOLKLORE`. Tetap balas — membangun penonton yang kembali
  dan memberi topik Short berikutnya (reply-as-Short) — tapi jangan harap
  itu menyelamatkan distribusi feed sebuah Short.
- **Community post.** Postingan gambar bisa muncul di feed Shorts; postingan
  muncul di Home/Subscriptions dan bisa menggoda peluncuran (ringkasan di
  https://agricidaniel.github.io/youtuber/concepts/Community-and-Engagement,
  index). Di 0–30 subs, audiens postingan nyaris nol, dan beberapa channel
  ini mungkin belum membuka tab Community (butuh 500 subs di kebanyakan
  channel — **belum terverifikasi** dalam riset ini; tandai sebagai
  pertanyaan terbuka). **Prioritas rendah sampai channel punya audiens.**
- **Konten long-form pendamping.** `DATA VENDOR`: Metricool via Add
  Magazine — channel yang posting ~5 Shorts/bulan rata-rata ~46% lebih
  tinggi views long-form per video dibanding channel yang tidak posting
  Shorts — https://addmagazine.co.uk/youtube-views-how-to-grow-your-youtube-channel-fast-and-safely-in-2026/
  (index, korelasional). OutlierKit: Short 100 rb views biasanya hanya
  mengirim beberapa ratus orang ke video panjang yang ditautkan —
  https://outlierkit.com/resources/youtube-shorts-to-long-form/ (index).
  Penggunaan Shorts yang lebih baik: **uji topik, lalu buat video panjang
  tentang pemenangnya**. Untuk operasi clipping tanpa library long-form,
  versi praktisnya: "long-form" adalah konten sumber kreator — tautkan via
  Related Video hanya bila itu video channel sendiri; bila bukan, pakai
  pinned comment sebagai penunjuk (tidak bisa diklik) yang menyebut di mana
  momen lengkapnya berada. Jangan harap funnel memperbaiki distribusi feed.
- **Playlist.** Mengelompokkan Shorts terkait ke playlist bertema membantu
  bingeing/session time; playlist berjudul klaster keyword adalah aset SEO
  untuk long-form (YouTool, index). **Tidak ada bukti playlist menaikkan
  distribusi feed sebuah Short.** Murah dilakukan; lakukan untuk channel
  terbaik saja.
- **Branding channel.** Nama, avatar, banner, About, dan gaya caption yang
  konsisten membantu penonton yang mendarat di channel untuk subscribe —
  dan branding yang berbeda per channel membantu agar tidak terlihat seperti
  jaringan terkoordinasi (Maqtai/Conbersa, index). **Tidak ada bukti branding
  mengubah ranking feed.** Layak satu kali per channel; bukan growth lever
  dengan sendirinya.
- **Remix Shorts (orang lain me-remix kamu; kamu me-remix orang lain).**
  Tool Remix (Sound, Green Screen, Cut, Collab, plus AI "Reimagine" — klip
  Veo 8 dtk dari satu frame, rilis Mar 2026) memungkinkan membangun Short
  dari bagian video lain; aslinya dikredit dan ditautkan otomatis. Trendo:
  "Remixes can help a channel grow, because they attach your Short to a
  topic people already watch. But each remix competes in the Shorts feed on
  its own merits" dan hanya membantu "when you add something real, such as
  an explanation, a correction or a reaction with substance" —
  https://www.trendo.studio/blog/youtube-shorts-remix-and-collab/ (index).
  Untuk operasi ini, **remix via tool Remix YouTube sendiri justru jalur
  yang lebih bersih daripada download dan upload ulang** (atribusi otomatis,
  dan formatnya memaksa footage/komentarmu jadi bagian terbesar Short) —
  tapi hanya di mana video sumber mengizinkan remix dan brief/izin
  mengizinkannya. YTShark menyebut remix sebagai "major new 2026 signal" —
  https://ytshark.com/youtube-shorts-algorithm/ (index, klaim vendor,
  belum terverifikasi).
- **Seri Shorts.** Seri (season/episode) rilis 23 Sep 2026 (changelog
  OutlierKit, halaman terverifikasi). **Tidak ada data performa** apakah
  seri menaikkan distribusi — perlakukan sebagai belum terbukti; seri
  ("Part 1/2/3" dari satu cerita) layak diuji di channel terbaik karena
  memberi alasan untuk kembali, bukan karena YouTube diketahui
  mem-boost-nya.
- **Yang menumpuk (compounding):** konsistensi topikal (satu topik per
  channel memberi pencarian seed audience tempat mulai yang jelas —
  OutlierKit, terverifikasi), format berulang yang dikenali penonton, dan
  belajar dari outlier (bandingkan "chose to view" di 10 Shorts terakhir;
  ulangi apa yang dimiliki 3 teratas — Ryxa, terverifikasi).

## 8. Daftar JANGAN

- Jangan hapus + upload ulang file yang sama; jangan posting klip yang
  sama ke banyak channel; jangan tambah volume (2–3/hari/channel) untuk
  kompensasi; jangan beli views/engagement (tidak diteliti di sini, tapi
  tidak cocok dengan model seed-audience); jangan optimasi hashtag/tag/jam
  sebelum memperbaiki klipnya sendiri — menurut YouTube sendiri itu sinyal
  minor.
- Jangan posting narasi deskriptif + caption sebagai satu-satunya "nilai
  tambah" (§1.1); jangan pakai edit samaran (flip/crop/speed/filter/border)
  untuk menyembunyikan re-upload.
- Jangan menilai klip di bawah 48 jam, dari headline views, atau dari
  rata-rata (pakai median kanal sendiri).
- Jangan menulis klaim jaminan FYP/viral di mana pun — tulis "meningkatkan
  peluang" + cara mengukurnya (aturan repo).

## 9. Pertanyaan terbuka (tidak bisa diverifikasi riset ini)

- **Tidak ada threshold resmi YouTube** untuk viewed-vs-swiped-away %,
  APV %, atau ukuran seed audience. Operasi harus menetapkan baseline
  sendiri (median "chose to view" dari 10 Shorts terakhir per channel)
  daripada mengejar angka yang dipublikasikan.
- **Berapa lama evaluasi ulang jangkauan pasca-1 Okt 2026** setelah beralih
  ke konten orisinal — YouTube tidak bilang; tidak ada layar notifikasi/
  status yang memberi tahu channel di-flag "primarily aggregating".
- **Arti "primarily" secara angka** — tidak ada angka yang dipublikasikan.
- **Risiko kolateral level akun** untuk operasi multi-channel — diklaim
  marketing operator skala, tanpa sumber YouTube; satu-satunya pernyataan
  terkonfirmasi: strike mendarat di channel yang melanggar dan berbagi
  login tidak dihukum.
- **Ambang 500 subscriber tab Community** untuk channel 0–30 subs ini
  belum terverifikasi; community post prioritas rendah di ukuran ini.
- **First-hour velocity** sebagai sinyal yang berdiri sendiri — tidak ada
  dukungan resmi; perlakukan sebagai `FOLKLORE`.
- **"Shorts lebih tua dari ~30 hari kehilangan impresi"** — teori kreator
  (Mario Joos, Des 2025), eksplisit "not a confirmed fact", YouTube belum
  mengonfirmasi.
- **Data Studio operasi sendiri** (Shown in feed / chose-to-view /
  Restrictions / APV per Short) tidak tersedia untuk riset ini — diagnosis
  P0 di §3 tidak bisa dilengkapi tanpanya, dan diagnosis itu yang
  menentukan apakah bottleneck-nya distribusi (nyaris tidak ditayangkan)
  atau hook (ditayangkan tapi di-swipe).

## 10. Sumber (dibaca 11 Des 2026)

Ter verifikasi via browser_open: OutlierKit algorithm guide, Superdirector
algorithm guide, Pacing House original-content guide, HookCompass 0-views,
Ryxa 7 fixes, Captson SEO, Socialinsider timing, TrendReport Indonesia.
Semua sumber lain index-only dan dilabel begitu di atas.

- https://outlierkit.com/resources/youtube-shorts-algorithm/
- https://superdirector.app/how-to/youtube-shorts-algorithm-explained
- https://pacinghouse.com/guides/youtube-shorts-original-content/
- https://hookcompass.com/blog/youtube-shorts-0-views/
- https://www.ryxa.io/blog/why-are-my-youtube-shorts-not-getting-views
- https://captson.com/guides/youtube-shorts-seo
- https://www.socialinsider.io/blog/how-long-does-it-take-for-yt-shorts-to-get-views/
- https://trendreport.com/channels/best-time-to-upload/in-indonesia/
- https://outlierkit.com/resources/youtube-shorts-original-content-update/
- https://www.digitaltrends.com/phones/youtube-cracks-down-on-reposted-shorts-with-a-new-recommendation-update/
- https://www.dexerto.com/youtube/youtube-shorts-clipping-channels-in-shorts-update-prioritizing-original-content-3415700/
- https://vyro.com/blog/youtube-shorts-originality-update
- https://www.discords.ai/blog/how-youtube-clipping-works-2026
- https://autoclip.dev/blog/how-youtube-shorts-algorithm-treats-clipper-content
- https://blog.adaptivemarketers.com/youtube-shorts-stuck-at-0-views.html
- https://ismartanji.com/youtube-short-zero-views-fix/
- https://www.trendo.studio/blog/why-your-shorts-stopped-getting-views/
- https://support.google.com/youtube/thread/474919920/my-channel-was-consistently-getting-500-600-views-on-my-previous-videos-however-my-recent-video-is?hl=en
  (jawaban komunitas, bukan resmi)
- https://support.google.com/youtube/thread/435016162/youtube-shorts-suddenly-not-getting-views?hl=en
  (jawaban komunitas, bukan resmi)
- https://www.astryxlab.net/youtube-short-script-guide (index-only; live open gagal)
- https://talvexai.com/blog/youtube-shorts-automation-how-to-fix-low-views-and-retention-with-ai-in-2026
- https://talvexai.com/blog/why-your-youtube-shorts-get-200-views-and-how-ai-automation-fixes-retention-in-30-days
- https://www.vidgly.com/blog/how-to-write-a-hook-that-stops-scrolls-in-05-seconds
- https://kreateflo.com/blog/when-to-use-one-word-captions-vs-multi-line-captions
- https://rendercut.io/how-to-add-captions-to-youtube-shorts
- https://scribestamp.com/blog/how-to-create-word-by-word-animated-subtitles-tiktok-reels-shorts/
- https://capsai.co/blog/how-to-add-subtitles-to-youtube-shorts
- https://returbe.com/blog/how-long-should-a-youtube-short-be
- https://virlo.ai/data/how-long-should-a-youtube-short-be/
- https://trendreport.com/intelligence/how-long-should-a-youtube-short-be/
- https://www.autora.live/blog/youtube-shorts-explore-exploit-algorithm-retention-cohort-hack-2026
- https://www.socialync.io/blog/youtube-shorts-algorithm-2026
- https://contentmatch.io/youtube-shorts-algorithm-viewed-vs-swiped-ratio-2026/
- https://blitzcutai.com/blog/youtube-shorts-algorithm-2026
- https://ytshark.com/youtube-shorts-algorithm/
- https://audience.my/youtube/youtube-shorts-algorithm/
- https://creativital.space/blog/youtube-shorts-algorithm
- https://www.clyper.io/guides/youtube-shorts-seo
- https://www.revid.ai/blog/youtube-shorts-seo
- https://domer.io/blog/youtube-shorts-seo-analytics-and-audience-growth
- https://creatortribune.com/youtube-shorts-views-stopped/
- https://www.kestroll.com/blog/delete-and-repost-flopped-video
- https://superdirector.app/how-to/how-often-to-post-youtube-shorts
- https://abondy.com/blog/how-often-to-post-youtube-shorts
- https://slushybros.com/how-often-should-you-post-youtube-shorts/
- https://www.socialpilot.co/insights/best-time-to-post-on-youtube
- https://flonnect.com/blog/best-time-to-upload-youtube-shorts/
- https://youseo.app/youtube-monetization-indonesia
- https://medium.com/@md.abir1203/why-you-shouldnt-upload-the-same-video-twice-on-youtube-and-how-to-distribute-without-splitting-18693058c3a0
- https://maqtai.com/blog/start-multiple-youtube-channels-one-email/
- https://www.conbersa.ai/learn/youtube-channel-creation-at-scale
  (marketing operator skala — klaim tanpa sumber YouTube)
- https://blog.youtube/creator-and-artist-stories/grow-youtube-channel-interactive-shorts/
- https://outlierkit.com/resources/youtube-shorts-to-long-form/
- https://everpop.app/blog/how-to-send-shorts-viewers-to-your-long-video
- https://www.trendo.studio/blog/youtube-shorts-remix-and-collab/
- https://addmagazine.co.uk/youtube-views-how-to-grow-your-youtube-channel-fast-and-safely-in-2026/
- https://www.youtool.io/blog/youtube-growth-hacks
- https://agricidaniel.github.io/youtuber/concepts/Community-and-Engagement
