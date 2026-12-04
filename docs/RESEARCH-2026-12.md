# RESEARCH — clip-agent-skills v2.0.0 → v3.0.0 (Fase 1)

> **Status:** riset Fase 1 selesai 4 Des 2026. Dokumen ini SATU-SATUNYA output
> Fase 1 (`docs/RESEARCH-2026-12.md`), sesuai UPGRADE-PLAN.md §4.
> Branch: `upgrade/skills-v3`. Rencana kerja & urutan: UPGRADE-PLAN.md §2
> (P1 hook/momen → P2 profesional → P3 clipkit → P4 QA/loop → P5
> Remotion/ROI/CI-eval).
>
> Label fakta: **FAKTA RESMI** = pernyataan platform/proyek di halaman
> resminya (boleh jadi fakta di skill); **REKOMENDASI** = praktik yang
> didukung data/studi publik tapi bukan aturan resmi; **[perlu-verifikasi]**
> = belum bisa dipastikan, jangan ditulis sebagai fakta.
> Setiap klaim fakta mencantumkan sumber + `last_verified: 2026-12-04` +
> URL. Tidak ada klaim "pasti FYP/viral" di dokumen ini.
>
> Metode: `browser.search` + `browser.open` (sumber resmi didahulukan),
> lalu uji jalan di VM untuk tiap kandidat tooling (§4). Halaman resmi yang
> dibaca langsung: YouTube channel monetization policies
> (support.google.com, dibaca 2026-12-04).

## 0. Lingkungan uji (VM, 4 Des 2026)

- Python 3.12.3, ffmpeg 8.1.2, Node v24.22.1, faster-whisper 1.2.1
  (via `PYTHONPATH=$HOME/.local/lib/python3.12/site-packages`).
- RAM SANGAT KETAT selama riset: `free` 122–371 MB, `available` 560–1.042 MB
  (total 7,7 GB). Semua uji tooling dijalankan SATU PER SATU, tidak
  paralel. Disk lapang (128 GB tersedia). CPU-only, tanpa GPU/hwaccel.
- Sudah terpasang sebelum riset (oleh koordinator): **opencv 5.1.0**,
  **pytest 9.2.0** (user site, PYTHONPATH-gated). Terpasang selama riset
  ini: scenedetect 0.7.3, mediapipe 1.2.3, matplotlib 3.11.2 (user site);
  lib sistem `libegl1` + `libgles2` via apt (lihat §4.5 — TIDAK persisten
  bila VM diganti).
- Temuan lingkungan (penting untuk Fase 2):
  - numpy 2.5.5 (dibawa opencv 5.1.0) vs scipy 1.11.4: pip mengeluh
    `scipy requires numpy<1.28.0` — peringatan konflik, tidak fatal
    untuk uji di §4, tapi skrip Fase 2 yang memakai scipy harus diuji
    eksplisit.
  - matplotlib sistem 3.6.3 RUSAK dengan numpy 2.x
    (`numpy.core.multiarray failed to import`) — diperbaiki dengan
    matplotlib 3.11.2 di user site. Skrip yang mengimpor matplotlib
    wajib memakai PYTHONPATH user site.

## 1. Spesifikasi & kebijakan terbaru (TikTok / Reels / Shorts)

### 1.1 Durasi maksimum — FAKTA RESMI

| Platform | Maksimum | Sumber |
|---|---|---|
| YouTube Shorts | **3 menit** (upload ≥15 Okt 2024, square/vertikal; Official Artist Channel ≥8 Des 2025) | https://support.google.com/youtube/answer/15424877?hl=en — `last_verified: 2026-12-04` |
| YouTube Shorts | Resolusi maks **1080p**; **tidak ada durasi minimum resmi** | https://www.ytdetective.com/blog/youtube-shorts-length-and-size — `last_verified: 2026-12-04` (meringkas halaman Help YouTube) |
| TikTok — rekam di app | 10 menit | TikTok Help Center, Camera tools (via https://dev.to/deepege/how-long-can-tiktok-videos-be-in-2026-limits-for-the-app-web-schedulers-and-ads-4jpp — `last_verified: 2026-12-04`) |
| TikTok — upload file di app | 60 menit | sumber sama |
| TikTok — Studio web | **30 mnt (Help Center) vs 60 mnt (Creator Academy)** — dua halaman resmi MASIH BERBEDA (lihat §1.6, item #9) | sumber sama |
| TikTok — Content Posting API | 3 mnt (semua kreator); 5/10 mnt (sebagian akun) | TikTok for Developers (via dev.to di atas) |
| Instagram Reels — di app | **20 menit** (rollout bertahap; sebagian akun masih 3 mnt) | Instagram Help Center (via https://buffer.com/resources/instagram-reels-length/ — `last_verified: 2026-12-04`) |
| Instagram Reels — direkomendasikan ke non-follower | **≤3 menit** (sejak 21 Jan 2025) | sumber sama; juga https://www.feedhive.com/blog/instagram-reels-length — `last_verified: 2026-12-04` |
| Instagram Reels — via API | 3 dtk–15 mnt, ≤300 MB | Meta developer docs (via feedhive di atas) |

**Implikasi repo:** "40–47 detik" tetap BUKAN batas platform — itu default
awal klip stream/challenge. Aturan praktis cross-post: patuhi minimum
campaign (Whop min 8 dtk) dan batas rekomendasi (Reels ≤3 mnt untuk
jangkauan baru; Shorts ≤3 mnt).

### 1.2 Safe zone / UI overlay — FAKTA RESMI (iklan) vs pengukuran organik

Tidak satu pun platform mempublikasikan safe zone ORGANIK dalam piksel.
Semua angka resmi adalah template IKLAN.

| Platform | Template iklan (1080×1920) | Organik terukur |
|---|---|---|
| TikTok | atas 240, bawah 660, kiri/kanan 120; kolom tombol 180px (x780–960) dari y840 | ~atas 200, bawah 334, kanan ~140 (adchecklab, 2026) |
| YouTube Shorts | atas 288 (15%), bawah 672 (35%), kiri 48, kanan 192 → aman x48–888, y288–1248 | **BARU Nov 2026:** atas ~221, bawah ~317, kanan ~135 — lihat bawah |
| Instagram Reels | atas ~269 (14%), bawah ~672 (35%), sisi ~65 (6%) | `[perlu-verifikasi]` |
| Cross-post aman bersama | **x120–888, y288–1248** (menyempit ke x120–780 di bawah y840) | — |

Sumber template iklan: https://www.revid.ai/youtube-shorts-safe-zone —
`last_verified: 2026-12-04`; https://www.markstudios.com/tools/safe-zone-checker —
`last_verified: 2026-12-04`.

**Pengukuran organik Shorts terbaru (REKOMENDASI, bukan resmi):**
Fernya mengukur dari screenshot aplikasi YouTube iOS v21.44.4 (Nov 2026):
atas ~221 px, bawah ~317 px, kanan ~135 px; judul+channel ~y1603–1776,
tab bar bawah y1824–1920. Dilabeli sendiri "preliminary estimate".
Sumber: https://fernya.netlify.app/guides/youtube-shorts-safe-zone/ —
`last_verified: 2026-12-04`.
Catatan: player Shorts berubah Juni 2026 (thumbs-up → heart, tombol
dislike dihapus) — sumber: https://www.markstudios.com/tools/youtube-shorts-safe-zone —
`last_verified: 2026-12-04`.

**Implikasi repo:** preset caption dua lapis (D6) TETAP BENAR.
Shorts-only y1500–1560 konsisten dengan organik Nov 2026 (bawah ~317 →
aman s.d. ~y1603; judul mulai ~y1603), tapi melanggar template iklan
(aman s.d. y1248). Cross-post ≤1248 tetap preset default bila tayang di
>1 platform. Pengukuran HP sendiri tetap dibutuhkan untuk TikTok/Reels
organik (lihat §7, #3).

### 1.3 Aturan konten "unoriginal / reused" — FAKTA RESMI (AUDIT §11 #8: TERTUTUP)

**YouTube — Channel monetization policies** (dibaca langsung 2026-12-04):
https://support.google.com/youtubecreatorstudio/answer/1311392?hl=en —
`last_verified: 2026-12-04`.
- 15 Jul 2025: kebijakan "repetitious content" diganti nama jadi
  **"inauthentic content"** (repetitif / mass-produced). Halaman saat ini
  memuat tiga bagian: **Generic or Repetitive Content**, **Unsatisfying or
  Off-putting Content**, **AI Personas Related to Sensitive Topics**.
- Konten harus orisinal & autentik: "not be mass-produced, generic,
  repetitive, or manipulative". Konten yang "looks like it's made with a
  template, or may feel repetitive to viewers after watching several
  videos in a row" = tidak bisa dimonetisasi.
- **AI-generated content made with generic or unoriginal templates giving
  the impression of mass production without adding the creator's original,
  authentic insights or perspective** = TIDAK BOLEH dimonetisasi.
- **Reused content** (tanpa komentar orisinal signifikan / modifikasi
  substantif / nilai edukasi-hiburan) dinilai per CHANNEL keseluruhan;
  bila reviewer tidak bisa memastikan kamulah pembuatnya, monetisasi bisa
  dicabut dari SELURUH channel. Izin kreator asli TIDAK menyelamatkan
  (reused ≠ copyright).
- Yang DIIZINKAN (contoh resmi): klip untuk critical review; scene film
  dengan dialog ditulis ulang + voiceover diganti; replay olahraga dengan
  penjelasan; reaction video DENGAN komentar; edited footage + storyline
  dan komentar; edit konten remix Shorts + konten orisinal; konten yang
  terutama menampilkan uploader; reused content di mana kreator terlihat
  atau menjelaskan tambahannya; edit dengan efek audio-visual yang
  menunjukkan substantive editing.
- Yang DILARANG (contoh resmi): klip momen acara favorit dirangkai tanpa
  narasi; kompilasi video pendek dari media sosial lain; reaksi mayoritas
  non-verbal tanpa komentar suara; bacaan eksklusif atas materi orang
  lain; lagu diubah pitch/kecepatan tapi identik.
- **Dampak langsung ke repo:** klip Clip Ship (potongan stream/konser +
  caption + reframe + hook) masuk kategori "diizinkan" HANYA bila
  transformasinya nyata dan terlihat (komentar/konteks/penyuntingan
  substantif), bukan repost mentah. Template repetitif tanpa variasi
  substansi per video = risiko "inauthentic".

**TikTok — Community Guidelines** (berlaku 24 Sep 2026, dirilis 25 Agu 2026):
- Konten **ineligible for the For You feed** bila "includes unoriginal or
  reused material without anything new"; contoh: "Reused or unoriginal
  content posted without creative edits, such as clips that show someone
  else's watermark or logo" dan "Low-quality or minimally edited content,
  such as short clips made from GIFs only".
- Panduan orisinalitas (Creator Academy): 4 jenis — disalin utuh dari
  orang lain; sebagian besar repurpose tanpa creative edit; gabungan
  beberapa sumber tanpa info/nilai tambah; watermark/logo orang lain.
- Konsekuensi = supresi distribusi (FYF-ineligible), bukan penghapusan;
  juga ineligible untuk Creator Rewards Program.
- Sumber: https://contentiq.media/rules/tiktok —
  `last_verified: 2026-12-04`; https://www.clyper.io/guides/tiktok-unoriginal-content —
  `last_verified: 2026-12-04`.

**Instagram — Recommendations Guidelines + monetisasi:**
- Sejak 30 Apr 2026 aturan orisinalitas diperluas dari Reels ke foto &
  carousel: akun yang "primarily post unoriginal content" tidak
  direkomendasikan ke non-follower sampai sebagian besar postingan dalam
  jendela 30 hari bergulir dinilai orisinal. Ambang yang dilaporkan:
  10+ postingan unoriginal dalam 30 hari → ineligible rekomendasi.
- Yang TIDAK cukup (disebut eksplisit): border, watermark, subtitle,
  credit di caption, perubahan kecepatan. Yang DIHITUNG: teks on-screen
  unik yang memberi konteks lebih dari sekadar deskripsi; grafis kreatif
  yang memberi info baru; Remix yang mentransformasi.
- Uji resmi Instagram: "bila kontribusimu dihapus dan postingannya
  praktis tetap sama, itu butuh lebih banyak dirimu di dalamnya."
- Duplikat: hanya versi orisinal yang direkomendasikan.
- Monetisasi IG (Gifts + bonus invite-only) mengecualikan konten
  unoriginal.
- Sumber: https://fastclips.app/learn/instagram-reels-for-clippers —
  `last_verified: 2026-12-04`; https://www.tryclipup.com/instagram-unoriginal-content-policy —
  `last_verified: 2026-12-04`; https://stramedia.ch/thinking/instagram-original-content-rule/ —
  `last_verified: 2026-12-04`.

### 1.4 Monetisasi / Creator Rewards — FAKTA RESMI

**YouTube Partner Program** (ambang saat ini; perubahan 1 Feb 2027
diumumkan 10 Agu 2026):
- Fan funding + Shopping: 500 subscriber + 3 upload publik/90 hari +
  3.000 jam tonton valid/12 bln ATAU 3 jt Shorts views valid/90 hari.
- Ad revenue + Premium: 1.000 subscriber + 4.000 jam tonton/12 bln ATAU
  10 jt Shorts views/90 hari (berlaku s.d. 31 Jan 2027).
- **Mulai 1 Feb 2027 (pemain baru): 1.000 subscriber + 8.000 jam/365 hari
  ATAU 20 jt Shorts views/90 hari.** Partner lama mempertahankan status
  (wajib menyetujui ketentuan baru di Studio sebelum 31 Jan 2027).
- Mulai 1 Feb 2027, berbagi pendapatan Shorts (ads + subscription)
  mensyaratkan 10 jt qualified Shorts views dalam 90 hari bergulir.
- Sumber (meringkas halaman Help resmi YouTube):
  https://vidiq.com/youtube-monetization-checker/ —
  `last_verified: 2026-12-04`;
  https://air.io/en/monetization/youtube-partner-program-requirements-2026-the-complete-guide —
  `last_verified: 2026-12-04`;
  https://www.trackmedia.app/blog/how-to-make-money-on-youtube —
  `last_verified: 2026-12-04`.

**TikTok Creator Rewards Program:**
- Video ≥1 menit, konten orisinal "designed, filmed, and produced by
  you"; butuh 1.000 qualified For You feed views sebelum mulai
  mengumpulkan reward; akun butuh 10.000 follower + 100.000 views dalam
  30 hari terakhir.
- TIDAK orisinal menurut TikTok: Duet/Stitch; salinan utuh + watermark
  orang lain; reproduksi dengan sedikit modifikasi (termasuk dipercepat,
  filter, teks tetap, stiker); kompilasi tanpa ide baru.
- Sumber: https://www.clyper.io/guides/tiktok-unoriginal-content —
  `last_verified: 2026-12-04`; https://fyproof.com/guides/tiktok-creator-rewards-eligible-videos —
  `last_verified: 2026-12-04`.

**Instagram:** payout Reels terbatas pada bonus invite-only + Gifts;
konten unoriginal dikecualikan. Sumber: https://fastclips.app/learn/instagram-reels-for-clippers —
`last_verified: 2026-12-04`.

### 1.5 Label AI-generated — FAKTA RESMI

**YouTube (update 27 Mei 2026):**
- Disclosure wajib HANYA untuk konten AI yang "meaningfully altered or
  generated and appears photorealistic": orang nyata tampak berkata/
  melakukan hal yang tidak dilakukannya; rekaman peristiwa/tempat nyata
  diubah; scene realistis yang tidak pernah terjadi; musik AI yang jadi
  fokus utama video.
- TIDAK wajib: edit estetika minor (filter, color correction), bantuan
  produksi (naskah/outline AI), konten non-realistis (animasi/fantasi).
- Label dipindah ke posisi lebih terlihat: long-form tepat di bawah
  player; **Shorts sebagai overlay di video itu sendiri**.
- Mulai Mei 2026: deteksi otomatis — bila kreator tidak mengisi survei
  "AI use" saat upload dan sistem mendeteksi pemakaian AI fotorealistik
  signifikan, label diterapkan otomatis (bisa dikoreksi di Studio,
  kecuali konten dari tool AI YouTube sendiri seperti Veo/Dream Screen
  dan file ber-metadata C2PA full-generatif — labelnya permanen).
- **Label saja TIDAK mengubah rekomendasi maupun kelayakan monetisasi**
  (dinyatakan eksplisit oleh YouTube).
- Sumber: https://blog.google/intl/en-in/products/platforms/improving-ai-labels-for-viewers-and-creators/ —
  `last_verified: 2026-12-04`; https://whatblag.com/guides/youtube-ai-disclosure/ —
  `last_verified: 2026-12-04`.

**TikTok:** wajib label (AIGC label, atau caption/watermark/stiker
jelas) untuk konten AI-generated/diedit signifikan yang menampilkan
orang/scene yang tampak realistis (Creator Academy, diperbarui 26 Sep
2026). Tidak perlu untuk edit kecil (color correction, reframing,
cropping), gaya artistik (anime), atau TTS generik yang bukan suara orang
yang dikenali. Pelanggaran: penghapusan/pembatasan/label otomatis.
Sumber: https://www.oposto.app/en/blog/ai-generated-content-label-tiktok-instagram-youtube —
`last_verified: 2026-12-04`.

**Meta (Instagram/Facebook/Threads, sejak Mei 2024):** wajib label untuk
video fotorealistik atau audio realistis yang dibuat/diubah secara
digital (termasuk AI). Gambar TIDAK wajib dilabeli, tapi Meta bisa
melabelinya sendiri bila terdeteksi. Label "AI info" diterapkan otomatis
bila terdeteksi.
Sumber: https://bigpipe.agency/ai-disclosure-requirements —
`last_verified: 2026-12-04`.

**Implikasi repo:** klip Clip Ship (rekaman live asli + caption + reframe)
bukan konten AI fotorealistik → label AI TIDAK diperlukan. Label WAJIB
bila Fase 2 memakai: gambar AI realistis sebagai pengganti footage,
voice clone orang nyata, atau scene yang tidak pernah terjadi. Aturan
praktis: jawab survei "AI use" dengan jujur di setiap upload; TTS
narasi (ElevenLabs/Piper) untuk Fakta = suara narator generik, bukan
suara orang nyata yang ditiru → tidak masuk kategori wajib (tetapi
tulis di `sources.md` per video bahwa narasi memakai TTS).

### 1.6 Kebijakan musik — FAKTA RESMI (ringkas)

- Ketiga platform melisensikan library musik in-app untuk **personal,
  non-commercial use** saja. Konten komersial/brand/sponsored wajib
  memakai library komersial: TikTok Commercial Music Library, Meta
  Sound Collection.
- YouTube Shorts: library audio Shorts in-app (lagu dari label mitra
  dengan perjanjian Shorts; sebagian lagu maks 60–90 dtk) + YouTube Audio
  Library (royalty-free, tanpa klaim Content ID; trek CC butuh kredit di
  deskripsi). Lagu komersial yang ditempel dari editor luar = tidak
  berlisensi → klaim/blokir mungkin. Shorts >1 menit + klaim Content ID
  aktif: SEBELUM 24 Sep 2026 diblokir global; SEJAK 24 Sep 2026 tidak
  lagi auto-block (tetap bisa dibatasi/dimonetisasi pihak lain).
- Satu lagu membawa DUA hak (komposisi + rekaman); lisensi yang hanya
  mencakup satu tidak membersihkan lagu itu.
- Sumber: https://tallyterms.com/blog/music-in-sponsored-and-business-posts —
  `last_verified: 2026-12-04`; https://www.shortclips.jp/en/guides/short-video-bgm-copyright —
  `last_verified: 2026-12-04`; https://www.clyper.io/guides/how-to-add-music-to-a-video —
  `last_verified: 2026-12-04`.
- **Implikasi repo:** JANGAN PERNAH mengganti audio live campaign Whop
  dengan musik (sudah aturan repo). Musik bed Fakta/Remotion HANYA dari
  YouTube Audio Library / Pixabay / Freesound-CC0 (lihat §5.3).

### 1.7 Verifikasi ulang AUDIT §11 — item #3, #4, #8, #9, #10

| # | Item | Verdik riset ini |
|---|---|---|
| #3 | Safe zone ORGANIK per platform | **TERTUTUP-SEBAGIAN.** Shorts organik kini ada pengukuran segar Nov 2026 (Fernya, iOS v21.44.4: atas ~221, bawah ~317, kanan ~135 — "preliminary estimate"). TikTok/Reels organik: tetap terbuka (angka antar-sumber berbeda, tidak ada pengukuran segar yang dikutip). Screenshot HP sendiri tetap dibutuhkan. |
| #4 | Bitrate + batas ukuran file (organik) | **TERTUTUP-SEBAGIAN.** YouTube mempublikasikan bitrate REKOMENDASI upload (1080p SDR 8 Mbps @24–30 fps / 12 Mbps @48–60 fps; audio AAC-LC 48 kHz 384 kbps stereo; MP4 faststart) — https://support.google.com/youtube/answer/1722171?hl=en — `last_verified: 2026-12-04`. Batas ukuran file: TikTok Studio web <10 GB (resmi); YouTube 256 GB / 12 jam (akun terverifikasi). TikTok/IG organik: TIDAK ada angka resmi → tetap terbuka. |
| #8 | Aturan monetisasi reused/unoriginal terbaru (YouTube) | **TERTUTUP.** Halaman resmi YouTube dibaca langsung (§1.3): "inauthentic content" (15 Jul 2025) + tiga bagian kebijakan + contoh diizinkan/dilarang. TikTok CG 24 Sep 2026 + IG 30 Apr 2026 juga terverifikasi. |
| #9 | TikTok Studio web: 30 vs 60 menit | **TERTUTUP-SEBAGIAN (konflik DIVERIFIKASI masih ada).** Tiga sumber independen (dev.to 8 Nov 2026, trackmedia 22 Okt 2026, postnext 19 Nov 2026) sama-sama menemukan: Help Center "Tools for creators" = 30 mnt, MP4/WebM, ≥720×1280, <10 GB; Creator Academy "TikTok Studio on the web" (diperbarui Jan 2026 / 10 Sep 2026) = 60 mnt, s.d. 30 GB. Tidak ada sumber yang bisa menentukan mana yang benar di layar upload akun sendiri. **Aturan praktis: rencanakan upload web ≤30 mnt dan <10 GB; lebih dari itu pakai aplikasi HP.** |
| #10 | −14 LUFS sebagai target RESMI TikTok/IG | **TERTUTUP-SEBAGIAN.** −14 LUFS adalah "preferred loudness level" YouTube (Wikipedia, https://en.wikipedia.org/wiki/Loudness_normalization — `last_verified: 2026-12-04`); YouTube menurunkan video yang lebih keras, tidak menaikkan yang pelan. TikTok/IG: TIDAK ada spek publik yang ditemukan — semua sumber menyebutnya "common practice". Jadi: **−14 LUFS / TP ≤ −1 dBTP tetap target kerja repo (praktik umum), BUKAN spek resmi TikTok/IG.** Jangan tulis "resmi" di skill. |

## 2. Sinyal ranking yang dinyatakan resmi

> Prinsip: hanya pernyataan resmi (halaman Help/blog resmi, pernyataan
> staf platform yang dikutip) yang boleh jadi FAKTA di skill. Bobot,
> ambang persen, dan "poin" TIDAK PERNAH dipublikasikan platform mana
> pun — semua angka semacam itu adalah **[perlu-verifikasi]**.

### 2.1 YouTube Shorts — FAKTA RESMI

Dari halaman Help "Shorts search and discovery" + "performance signals"
(diringkas dan dikutip oleh dua penulis independen yang membaca halaman
yang sama):
- Shorts diranking berdasarkan **performa + personalisasi per penonton**.
  Sistem "has no opinion about what type of Shorts you make".
- Tiga pertanyaan berurutan: (1) **Appeal** — apakah penonton memilih
  menonton vs swipe away ("viewed vs swiped away", "Stayed to watch");
  (2) **Engagement** — apakah mereka bertahan (average view duration,
  average percentage viewed); (3) **Satisfaction** — apakah mereka
  menikmatinya (likes + hasil survei pasca-tonton).
- Personalisasi: Shorts & channel yang pernah dinikmati penonton, topik
  yang ditonton, lagu/audio tren yang pernah di-engage.
- Faktor luar: topic interest, competition (Shorts lain yang performanya
  lebih baik), seasonality.
- **Tidak ada bobot, ambang swipe-away, atau aturan frekuensi posting
  yang dipublikasikan.**
- Sejak 24 Agu 2026: satu view dihitung sejak frame pertama; "engaged
  views" adalah hitungan yang lebih ketat (dan dasar sebagian besar
  Analytics + earnings).
- Sumber: https://superdirector.app/how-to/youtube-shorts-algorithm-explained —
  `last_verified: 2026-12-04`; https://www.clyper.io/guides/youtube-shorts-algorithm —
  `last_verified: 2026-12-04`; https://creativital.space/blog/youtube-shorts-algorithm —
  `last_verified: 2026-12-04`.
- Pernyataan staf (kredibel, bukan dokumentasi): Todd Sherman (ex-product
  lead Shorts, 2023): "the audience is the algorithm" — jangkauan tumbuh/
  menyusut tergantung respons seed audience. Todd Beaupre (Sr Director
  Growth & Discovery, Creator Insider 1 Sep 2026): rekomendasi ditarik
  per penonton saat membuka aplikasi, memakai watch history, time of day,
  device. Rene Ritchie (Creator Liaison, 2024): "the algorithm follows
  the audience".

### 2.2 TikTok For You feed — FAKTA RESMI

Dari TikTok Newsroom 2020, "How TikTok recommends videos #ForYou"
(masih penjelasan kanonik TikTok; dikutip konsisten oleh semua panduan
2026):
- Tiga kelompok sinyal, **dengan bobot berbeda**: (1) **User
  interactions — terberat**: video yang disukai/dibagikan/dikomentari/
  ditonton sampai habis / dilewati / ditandai "Not interested", akun
  yang diikuti; (2) **Video information — menengah**: caption, suara,
  hashtag, efek, topik; (3) **Device & account settings — teringan**:
  bahasa, negara, tipe perangkat.
- **Indikator ketertarikan terkuat yang dinyatakan eksplisit: apakah
  pengguna menonton video sampai selesai** — TikTok mencontohkan
  penyelesaian video yang lebih panjang lebih berbobot daripada kecocokan
  negara penonton-kreator.
- **Follower count BUKAN faktor ranking langsung**; setiap video diuji
  dengan seed audience segar.
- "Your first set of likes, comments, and replays will initiate an
  early round of recommendations" (Newsroom) — interaksi awal memicu
  ronde rekomendasi berikutnya.
- Sumber: https://blog.hootsuite.com/tiktok-algorithm/ —
  `last_verified: 2026-12-04`; https://onlysocial.io/tiktok-algorithm/ —
  `last_verified: 2026-12-04`; https://medium.com/postbuzz/how-the-tiktok-algorithm-works-in-2026-and-what-it-ranks-6d3e03fe3daf —
  `last_verified: 2026-12-04`.

### 2.3 Instagram Reels — FAKTA RESMI (terbatas) + data vendor

- Pernyataan resmi yang ditemukan: Adam Mosseri — tidak ada satu durasi
  ideal; sistem melihat **watch time DAN percentage watched**. Tidak ada
  halaman Help yang merinci bobot sinyal Reels setara TikTok/YouTube.
- **Data vendor (REKOMENDASI, bukan resmi):** Buffer, 2,7 jt Reels
  (1 Jan–15 Agu 2026): Reels 90 dtk–3 mnt jangkauan tertinggi (+4–7%
  vs baseline akun); Reels >3 mnt engagement tertinggi.
  FeedHive, sampel 8.000 Reels (13 Jul–12 Nov 2026): 30–60 dtk
  jangkauan tertinggi (+8–18%). Socialinsider, 6 jt Reels brand
  (Jan–Jun 2026): 45–60 dtk engagement tertinggi (0,35%).
  Sumber: https://buffer.com/resources/instagram-reels-length/ —
  `last_verified: 2026-12-04`; https://www.feedhive.com/blog/instagram-reels-length —
  `last_verified: 2026-12-04`.

### 2.4 Yang BUKAN fakta — dugaan komunitas, tetap [perlu-verifikasi]

- Sistem poin interaksi ("1 like = 1 poin, share = 5 poin", dsb.):
  TikTok TIDAK pernah mengonfirmasi sistem poin apa pun.
- Ambang persen ("butuh 70% view-through", "Shorts 73% / TikTok 78% /
  Reels 65%", "retensi 3 dtk >70%", "completion 55%+"): TIDAK ADA di
  halaman resmi mana pun; angka-angka itu hipotesis vendor/kreator.
- "Seed 1.000 penonton pertama", "checkpoint retensi 5 detik sejak Apr
  2025", "loop dihitung sebagai view tambahan": tidak terverifikasi di
  sumber resmi.
- Target metrik di skill HARUS ditulis sebagai perbandingan dengan median
  kanal sendiri (seperti yang sudah dilakukan fyp-strategy), bukan ambang
  universal.

## 3. Praktik editing short-form terkini (2026)

Ringkasan dari sumber kredibel (blog creator platform, studi data publik,
kreator yang membuka metrik). Bukan salinan; angka yang dikutip hanya yang
bersumber.

### 3.1 Hook & retensi

- **Hook 1–3 detik pertama** adalah konsensus semua sumber; sebagian
  praktisi mempersempit ke 1,5 detik pertama (frame pembuka harus sudah
  berisi wajah di tengah emosi / klaim kontradiktif / visual tak
  terduga). Social Media Examiner (dikutip terramarketgroup): rata-rata
  TikTok/Reel kehilangan **47% audiens dalam 3 detik pertama**.
  Sumber: https://www.writepanda.ai/blog/how-to-create-youtube-shorts-viral/ —
  `last_verified: 2026-12-04`; https://www.terramarketgroup.com/blog/short-form-video-retention-hooks-2026-25-openers-and-testable-formulas —
  `last_verified: 2026-12-04`.
- **Studi ACM CHI 2024** (9,2 jt rekomendasi TikTok, 347 pengguna):
  hanya **45%** video yang direkomendasikan ditonton sampai selesai;
  **24%** dilewati sebelum 20% durasi; **40%** berakhir sebelum setengah.
  Sumber (mengutip studi): https://www.revid.ai/blog/how-to-make-cool-edits —
  `last_verified: 2026-12-04`.
- **Perubahan visual tiap 1–3 detik** (cut, punch-in, B-roll) sebelum
  bosan; mulai langsung di momen paling mengejutkan, pangkas throat-clearing.
- **Caption yang dibakar ke video (burned-in), kata-per-kata**, bukan
  caption platform (dinonaktifkan default & posisinya tidak di tempat
  pandangan). Klaim "80% Shorts ditonton tanpa suara" beredar luas
  (writepanda) — **tidak terverifikasi sumber primernya**, jadi di skill
  tulis "sebagian besar penonton menonton tanpa suara" tanpa angka, atau
  kutip studi Facebook (video ber-caption +16% reach, via Atlantis Press,
  dikutip revid.ai).
- **Loop close:** frame akhir mengalir kembali ke frame awal agar
  platform me-replay; pola: akhiri dengan setup yang sama seperti awal.
- **Satu ide per video; satu payoff.** Loop narasi: buka di 0–3 dtk,
  tutup di akhir; jangan jawab terlalu dini.
- **Sound design > pemilihan musik:** whoosh di tiap cut, thump di frame
  penekanan, bed musik pelan (~30% volume) di bawah dialog.
- **9:16 full-bleed, tanpa letterbox.**
- **Durasi sweet spot (REKOMENDASI praktisi, bukan resmi):** 15–45 dtk
  untuk replay rate tertinggi; 20–35 dtk untuk informatif; 12–18 dtk
  untuk punchline. Sumber: writepanda (di atas).

### 3.2 Gaya caption

- Font tebal sans-serif, kontras tinggi; **Montserrat ExtraBold/Black**
  adalah font caption paling umum (lihat §3.4 untuk angka).
- 1–3 kata per layar, kemunculan kata sinkron dengan ucapan; penekanan
  kata kunci dengan warna/ukuran (bukan animasi blink/pop-in — aturan
  repo tetap berlaku).
- Teks di bawah 5% tinggi frame sulit dibaca di HP; di atas 12% menutupi
  terlalu banyak video; praktisnya 7–9% tinggi frame (REKOMENDASI dari
  panduan caption 2026 — https://rendercut.io/best-fonts-for-video-captions-on-mobile —
  `last_verified: 2026-12-04`).
- Jaga teks di dalam safe zone (§1.2); sisi kanan 15% + bawah 20%
  dihindari (tombol & caption platform).

### 3.3 Format seri (playbook 2026)

- Platform kini menyediakan infrastruktur serialisasi: **YouTube Shorts
  Series** (episode berurutan, thumbnail kustom per episode),
  penandaan seri TikTok, fitur Series Instagram.
- Template episode 30–45 dtk: (1) **recap hook 2–3 dtk** (konteks
  minimum + pertanyaan terbuka episode lalu); (2) **eskalasi 15–25 dtk**
  (payload episode ini — harus memuaskan berdiri sendiri); (3)
  **cliffhanger 3–5 dtk** (satu pertanyaan baru, idealnya visual).
- Aturan rantai: **setiap episode menyelesaikan payload-nya SENDIRI dan
  membuka pertanyaan yang dijawab episode berikut**. Cliffhanger harus
  spesifik & bisa dibayangkan penyelesaiannya ("apakah refund-nya
  disetujui?" — bukan "apa yang terjadi selanjutnya?"); episode berikut
  WAJIB menjawab loop itu dalam 5 detik pertama, atau penonton merasa
  dijebak.
- Lantai praktis: 3 bagian minimum; di atas 7–8 bagian tanpa alasan
  platform-native, attrition mengeras.
- Sinyal yang diukur: konversi Episode 1 → 2 adalah "vital sign" seri.
- Survei Sprout Social Q2 2025 (2.000+ pengguna): 57% ingin brand
  memprioritaskan **original content series**; Deloitte memperkirakan
  pendapatan micro-series in-app US$7,8 miliar (2026) — keduanya
  dikutip sebagai konteks pasar, bukan janji performa.
- Sumber: https://videoideas.org/blogs/youtube-shorts-series-retention-playbook —
  `last_verified: 2026-12-04`; https://www.influencers-time.com/cliffhanger-series-the-retention-loop-that-beats-one-off-pos/ —
  `last_verified: 2026-12-04`; https://www.nurdd.club/blogs/episodic-content-strategy-social-media-india-2026 —
  `last_verified: 2026-12-04`.

### 3.4 Angka font caption — AUDIT §11 #11: TERTUTUP

Klaim repo "61% dari 2 juta video; 34,8% export Submagic Okt–Nov 2026"
ternyata DUA sampel berbeda yang tercampur — keduanya kini bersumber:
- **61% dari ~2 juta video** = sampel Submagic **April 2025** (TikTok,
  Reels, YouTube). Sumber: https://monty.fast/blog/best-font-for-subtitles/ —
  `last_verified: 2026-12-04`.
- **34,8% video ekspor Submagic, 51,5% kreator** = ekspor 15 Okt–14 Nov
  2026 (bukan API). Montserrat tetap #1, di depan Arial (9,2%) dan
  Poppins (6,6%). Catatan Submagic sendiri: Montserrat adalah font
  default template mereka, jadi sebagian keunggulan berasal dari pengguna
  yang tidak mengganti default.
- Sumber: https://www.submagic.co/blog/best-font-for-subtitle —
  `last_verified: 2026-12-04`.
- **Penulisan benar di skill:** "Montserrat adalah font caption paling
  umum di ekspor Submagic (34,8% video Okt–Nov 2026; 61% pada sampel
  ~2 jt video Apr 2025)". Jangan gabungkan kedua angka jadi satu klaim.

## 4. Tooling lokal — transkripsi / diarization / face-tracking

Semua kandidat diuji jalan di VM (4 Des 2026), SATU PER SATU, `free -m`
sebelum tiap langkah berat. Keputusan per tool ada di tabel §4.8.

### 4.1 faster-whisper 1.2.1 — PAKAI (sudah terpasang)

- Lisensi: **MIT** (SYSTRAN; CTranslate2 juga MIT). Versi stabil terbaru:
  **1.2.1** (31 Okt 2025). Sumber: https://whipscribe.com/tools/faster-whisper —
  `last_verified: 2026-12-04`.
- Uji VM: import OK; model `tiny` int8 CPU memuat + mentranskripsi audio
  Indonesia 3,13 dtk (narasi Piper, §5) dalam **2,6 dtk total**.
  Hasil: "Ubudu buat abadi bisa kembali menjadi baik." (salah dengar
  "Ubur-ubur"→"Ubudu", "bayi"→"baik" — wajar untuk model tiny; yang diuji
  timing, bukan isi).
- **PERANGKAP (terkonfirmasi ulang di riset ini): API path-file RUSAK
  di env ini** — `transcribe('/tmp/x.wav')` gagal:
  `TypeError: av.open() got an unexpected keyword argument
  'metadata_errors'` (PyAV tidak cocok dengan faster-whisper 1.2.1).
  **Workaround yang bekerja:** decode via ffmpeg ke PCM 16 kHz mono
  numpy, lalu `transcribe(ndarray)` — persis perangkap yang sudah
  didokumentasikan di TESTING.md §3.1. Skrip Fase 2 WAJIB memakai jalur
  numpy, bukan path file.
- Model `small` untuk timing final tetap [perlu-verifikasi] di audio TTS
  nyata (Fase 3).

### 4.2 opencv 5.1.0 + pytest 9.2.0 — PAKAI (sudah terpasang)

- opencv 5.1.0: lisensi **Apache-2.0** (sejak 4.5.0). `import cv2` OK;
  dipakai sebagai fondasi YuNet (§4.4) dan scenedetect (§4.3).
  Catatan: opencv 5.x menarik numpy 2.5.5 (lihat konflik di §0).
- pytest 9.2.0: lisensi **MIT**. Terpasang; belum ada tes yang
  dijalankan di riset ini (tes ditulis Fase 2, G13).

### 4.3 scenedetect (PySceneDetect) 0.7.3 — PAKAI

- Lisensi: **BSD-3-Clause**. Versi stabil terbaru: **0.7.3** (8 Nov 2026;
  0.7.2 pada 12 Okt 2026). Sumber: https://pypi.org/project/scenedetect/0.7.2/ —
  `last_verified: 2026-12-04`.
- Uji VM: `pip install --user scenedetect` berhasil (menarik
  opencv-python 5.1.0.95 + numpy 2.5.5 + click/tqdm; ada peringatan
  konflik scipy 1.11.4 vs numpy 2.5.5 — tidak fatal).
- Uji deteksi: video sintetis 640×360 6 dtk (3 dtk testsrc + 3 dtk merah
  polos) → `detect-content` menemukan **2 scene, cut tepat di 3,0 dtk**,
  ~850 FPS. Uji kontrol (dua segmen testsrc identik) → 0 cut, benar
  (tidak ada perubahan visual).
- Cocok untuk G7 (sinyal scene change di `find_moments.py`).

### 4.4 YuNet (OpenCV Zoo, 2023mar) — PAKAI (deteksi facecam utama)

- Lisensi bobot: **MIT** (file LICENSE di opencv_zoo); library OpenCV
  Apache-2.0. Model ~227 KB, ONNX, CPU. Sumber lisensi:
  https://www.aiterra.co.il/models/LICENSES.txt —
  `last_verified: 2026-12-04` (mengutip LICENSE YuNet di opencv_zoo).
- Uji VM: model `face_detection_yunet_2023mar.onnx` diunduh (232.589
  byte); `cv2.FaceDetectorYN_create` + `detect` pada foto Lena 512×512
  → **1 wajah, skor 0,909, 0,09 dtk** (sama dengan uji repo sebelumnya).
- **PERANGKAP (baru, penting untuk `reframe.py`): di cv2 5.1.0, urutan
  kolom hasil BUKAN `[x, y, w, h, confidence, ...]`** — baris hasil
  berbentuk `[x, y, w, h, landmark×10, confidence]`; confidence ada di
  **elemen TERAKHIR (indeks 14)**, nilainya 0,909. Membaca `f[4]`
  sebagai skor akan menghasilkan angka koordinat landmark (271,6 pada
  uji ini). `reframe.py` WAJIB membaca elemen terakhir sebagai skor.

### 4.5 MediaPipe 1.2.3 — TUNDA (cadangan; YuNet lebih ringan)

- Lisensi: **Apache-2.0** (Google). Versi stabil terbaru: **1.2.3**
  (PyPI, Nov 2026). Deteksi wajah BlazeFace (short-range) + 478
  landmark 3D, 52 blendshape, pose — kemampuan yang TIDAK dimiliki
  YuNet.
- Uji VM (berhasil, TAPI dengan biaya setup):
  - `pip install --user mediapipe` berhasil (1.2.3).
  - **Gagal import pertama:** `import mediapipe` menarik matplotlib
    sistem 3.6.3 yang rusak dengan numpy 2.x → diperbaiki dengan
    matplotlib 3.11.2 di user site (lihat §0).
  - **Gagal kedua:** Tasks API butuh lib sistem `libEGL.so.1` lalu
    `libGLESv2.so.2` yang tidak ada di VM headless → diperbaiki dengan
    `apt-get install libegl1 libgles2` (berhasil, cepat). **Kedua lib
    ini TIDAK persisten bila VM diganti** (di luar `$HOME`).
  - **Legacy API `mp.solutions` HILANG di 1.2.x**
    (`AttributeError: module 'mediapipe' has no attribute 'solutions'`)
    — wajib memakai **Tasks API** (`mp.tasks.python.vision`).
  - Uji akhir (Tasks API, model BlazeFace short-range .tflite 229.746
    byte, CPU XNNPACK): foto Lena → **1 wajah, skor 0,866,
    bbox (197, 221, 160, 160), 0,59 dtk** (termasuk init).
- Keputusan TUNDA: untuk kebutuhan v3 (deteksi + tracking facecam),
  YuNet sudah cukup, lebih cepat (0,09 vs 0,59 dtk), tanpa dependensi
  sistem dan tanpa matplotlib. MediaPipe baru dipakai bila Fase 2
  membutuhkan landmark/pose/blendshape — dengan catatan setup di atas
  harus ditulis di prasyarat (apt libegl1+libgles2, matplotlib
  user-site, Tasks API).

### 4.6 WhisperX 3.8.6 — TUNDA (jangan pakai di VM ini)

- Lisensi: kode **BSD-2-Clause**; memakai faster-whisper (MIT) +
  wav2vec2 alignment + pyannote diarization (lihat §4.7). Versi stabil
  terbaru: **3.8.6** (25 Mei 2026). Sumber:
  https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/whisperx-diarization-word-level-timestamps —
  `last_verified: 2026-12-04`.
- Nilai tambah vs faster-whisper: word-level timestamps via forced
  alignment wav2vec2 + speaker diarization per kata. Klaim README: ~70×
  real-time dengan large-v2 di GPU.
- **Fakta instalasi (teruji 4 Des 2026): WhisperX menarik torch 2.8.0
  (wheel 887,9 MB) beserta rantai dependensi besar (torchaudio,
  transformers, pyannote.audio, speechbrain, dst.).** Percobaan pertama
  GAGAL: pip memakai /tmp (tmpfs 512 MB) sebagai temp dir →
  `OSError: [Errno 28] No space left on device` pada 225 MB dari
  887,9 MB. Retry dengan `TMPDIR` di disk home: berjalan **>13 menit**,
  temp membengkak s.d. 2,6 GB, **belum satu pun paket terpasang**
  (site-packages tetap 1,2 GB, `import whisperx` tetap gagal), pip masih
  mengunduh/membangun dependensi — instalasi DIHENTIKAN (SIGTERM) dan
  temp dibersihkan; tidak ada sisa torch/whisperx di user site.
  Pelajaran: **wheel besar WAJIB `TMPDIR` di disk home, bukan /tmp.**
- **Keputusan TUNDA:** bobot instalasi tidak sebanding dengan nilai
  tambah di VM ini — faster-whisper sudah memenuhi transkripsi +
  timing kata; nilai tambah WhisperX (alignment wav2vec2 +
  diarization) tidak bisa dibuktikan di sini, dan diarizationnya
  tetap butuh token HF (di bawah). Evaluasi ulang bila ada mesin
  dengan GPU / jaringan lebih cepat.
- **Batasan yang sudah pasti (terlepas dari instalasi):**
  diarization memakai model gated
  `pyannote/speaker-diarization-community-1` — butuh akun HF, menerima
  syarat model, dan token baca HF. Riset ini DILARANG memakai
  kredensial/token apa pun, jadi **diarization WhisperX TIDAK BISA
  diuji di riset ini**; hanya transkripsi + alignment (tanpa
  `--diarize`) yang bisa diuji. CPU mode ada
  (`--device cpu --compute_type int8`) tapi lambat vs GPU.

### 4.7 pyannote.audio (speaker-diarization-community-1) — TUNDA

- Lisensi: kode **MIT**; bobot model community-1 **CC-BY-4.0**
  (komersial boleh, wajib atribusi). **Model GATED di Hugging Face:**
  wajib login + menerima syarat (termasuk berbagi info kontak dan
  menerima email berkala pyannote) + token baca HF untuk mengunduh.
  Sumber: https://acta.ai/blogs/whisperx-vs-pyannote-local-speaker-diarization —
  `last_verified: 2026-12-04`; https://www.ssdnodes.com/learn/speaker-diarization-on-a-vps —
  `last_verified: 2026-12-04`.
- **TIDAK diuji jalan di VM** (sengaja): tanpa token HF, pipeline
  diarization tidak bisa mengunduh model; riset ini tidak memakai
  kredensial/token. Instalasi juga menarik torch (lihat §4.6).
- Keputusan TUNDA: diarization ditunda sampai (a) pemilik menerima
  syarat model di HF dan menyediakan cara aman memakai token (token
  TIDAK PERNAH masuk repo), dan (b) ada mesin dengan RAM lebih lega /
  GPU. Untuk v3, kebutuhan diarization (podcast 2 pembicara, G4)
  bisa didekati dulu tanpa diarization penuh: tracking wajah aktif
  (YuNet) + jeda bicara (silencedetect) sebagai proxy speaker-switch.
- Alternatif yang dicatat (BELUM diuji, [perlu-verifikasi]):
  NVIDIA NeMo Sortformer (Apache-2.0) dan NVIDIA Nemotron-3-Diarization
  (OpenMDW License, TIDAK gated — tanpa token). Kandidat Fase 2 bila
  pyannote tertahan.

### 4.8 Keputusan tooling

| Tool | Versi | Lisensi | Hasil uji VM (4 Des 2026) | Keputusan |
|---|---|---|---|---|
| faster-whisper | 1.2.1 | MIT | tiny int8: audio ID 3,13 dtk → 2,6 dtk; API path-file RUSAK (PyAV), jalur numpy OK | **PAKAI** (transkripsi utama) |
| opencv (cv2) | 5.1.0 | Apache-2.0 | import OK; fondasi YuNet/scenedetect | **PAKAI** |
| pytest | 9.2.0 | MIT | terpasang; tes ditulis Fase 2 | **PAKAI** |
| scenedetect | 0.7.3 | BSD-3-Clause | cut sintetis 3 dtk terdeteksi (2 scene, ~850 FPS) | **PAKAI** (sinyal scene change G7) |
| YuNet 2023mar | 2023mar | MIT (bobot) | Lena: 1 wajah, skor 0,909, 0,09 dtk | **PAKAI** (facecam/reframe utama) |
| MediaPipe | 1.2.3 | Apache-2.0 | Lena: 1 wajah, skor 0,866, 0,59 dtk; butuh apt libegl1+libgles2 + matplotlib 3.11.2; `solutions` API hilang (wajib Tasks API) | **TUNDA** (cadangan; butuh bila perlu landmark/pose) |
| WhisperX | 3.8.6 | BSD-2-Clause | install gagal 2×: (1) /tmp tmpfs penuh di 225/888 MB torch; (2) retry TMPDIR disk >13 mnt, temp 2,6 GB, 0 paket terpasang → dihentikan; diarization butuh token HF (tak bisa diuji) | **TUNDA** (jangan pakai di VM ini; evaluasi ulang bila ada GPU) |
| pyannote.audio | community-1 | MIT (kode) / CC-BY-4.0 (bobot, GATED) | TIDAK diuji (butuh token HF — dilarang di riset ini) | **TUNDA** (butuh persetujuan syarat HF oleh pemilik) |
| Piper (engine) | piper-tts 1.8.0 | GPL-3.0-or-later (OHF-Voice/piper1-gpl) | audio ID 3,13 dtk ter-generate (lihat §5) | **PAKAI TERBATAS** (lihat §5: suara ID non-komersial) |

## 5. TTS & SFX/musik berlisensi aman

Perbandingan SAJA (D4: tanpa TTS berbayar baru dulu). Tidak ada
pembelian/langganan yang dilakukan. Harga dalam USD, dicek Nov 2026
(dapat berubah — cek ulang sebelum membeli).

### 5.1 TTS bahasa Indonesia — perbandingan

| Opsi | Kualitas ID | Lisensi | Biaya (Nov 2026) | Putusan |
|---|---|---|---|---|
| **ElevenLabs** (sudah opsi resmi repo; voice Senandika dipakai produksi) | Terbaik di kelasnya; Multilingual v2 mendukung ID (29 bahasa); v3 70+ bahasa; suara ID native: Andi, Putri Maharani, Bian, Dakocan, Ahmad | Lisensi komersial di SEMUA paket berbayar; Free = non-komersial + atribusi | Free 10 rb kredit/bln; Starter $6/bln (30 rb kredit); Creator $22/bln (121 rb); Pro $99/bln (600 rb); 1 kredit/karakter. API: v3/Multilingual v2 $80/1 jt karakter; Turbo/Flash $40/1 jt | **PAKAI (utama)** — sudah dipakai lapangan; satu-satunya TTS ID premium yang teruji di produksi repo |
| **Piper `id_ID-news_tts-medium`** (sudah terpasang di VM) | Baik untuk draf; satu-satunya suara ID resmi Piper | **NON-KOMERSIAL** — keturunan Lessac (riset-only); masuk daftar non-komersial TTS.ai + dikecualikan studi lisensi loudness.ai (102 dari 177 file resmi Piper dikecualikan karena alasan ini). Engine GPL-3.0-or-later; tiap suara punya lisensi sendiri | Gratis (lokal, CPU) | **JANGAN PAKAI untuk konten monetisasi/Clip Ship.** Boleh untuk draf internal / uji timing. Bila narasi Fakta harus komersial, pindah ke ElevenLabs / Google Cloud TTS |
| **Google Cloud TTS (id-ID)** | Baik (Neural2/WaveNet); tanpa kloning suara | Ketentuan Google Cloud (komersial, bayar per pakai) | Standard/WaveNet $4/1 jt karakter (4 jt gratis/bln); Neural2 $16/1 jt (1 jt gratis); Chirp 3 HD $30/1 jt (1 jt gratis); Studio $160/1 jt | **ALTERNATIF** — termurah untuk narasi ID bila kredit ElevenLabs habis; daftar suara id-ID persisnya [perlu-verifikasi] di halaman voices Google |
| Kokoro-82M | — (TIDAK ada bahasa Indonesia; 8 bahasa: EN, JA, ZH, ES, FR, HI, IT, PT-BR) | Apache-2.0 (komersial OK) | Gratis (lokal, CPU, 82M param) | **JANGAN PAKAI untuk ID**; boleh untuk narasi Inggris |
| Qwen3-TTS (0.6B/1.7B) | — (TIDAK ada bahasa Indonesia; 10 bahasa: ZH, EN, JA, KO, DE, FR, RU, PT, ES, IT) | Apache-2.0 (komersial OK) | Gratis (lokal; kloning dari klip 3 dtk; streaming) | **JANGAN PAKAI untuk ID**; kandidat kloning suara EN bila perlu |
| Coqui XTTS v2 | 17 bahasa (termasuk ID) | **Coqui Public Model License — NON-KOMERSIAL SAJA** (model + output); perusahaan tutup, tidak ada jalur lisensi komersial | Gratis (non-komersial) | **JANGAN PAKAI** |
| F5-TTS | Bervariasi per checkpoint | Bobot **CC-BY-NC-4.0 (non-komersial)** | Gratis (non-komersial) | **JANGAN PAKAI** |

Sumber TTS: ElevenLabs — https://aivideotoolsguide.com/reviews/elevenlabs-review/ —
`last_verified: 2026-12-04`; https://aidealspro.com/elevenlabs-text-to-speech-indonesia/ —
`last_verified: 2026-12-04`; Google Cloud TTS — https://www.assemblyai.com/blog/tts-api-pricing —
`last_verified: 2026-12-04`; https://apis.io/plans/google-cloud-text-to-speech/google-cloud-text-to-speech-plans-pricing/ —
`last_verified: 2026-12-04`; Piper — https://loudness.ai/research/piper-tts-voices-ranked/ —
`last_verified: 2026-12-04`; https://freakyjolly.com/piper-tts-local/ —
`last_verified: 2026-12-04`; https://tts.ai/terms/ —
`last_verified: 2026-12-04`; Kokoro/Qwen3/XTTS/F5 —
https://www.assemblyai.com/blog/free-open-source-text-to-speech —
`last_verified: 2026-12-04`; https://www.cartesia.ai/learn/open-source-tts —
`last_verified: 2026-12-04`.
- **Temuan kunci:** TIDAK ADA model TTS open-weight berlisensi permisif
  yang mendukung bahasa Indonesia (Kokoro & Qwen3-TTS tidak mencakup
  ID). Untuk narasi ID komersial, pilihannya hanya layanan berbayar
  (ElevenLabs / Google Cloud TTS). Ini memperkuat D4: tidak ada TTS
  baru yang perlu dibeli — ElevenLabs sudah tepat.
- Catatan: halaman review ElevenLabs menyebut default voices lama
  kedaluwarsa 31 Des 2026 — **[perlu-verifikasi]**; voice Senandika
  (custom) tidak terdampak klaim itu, tapi cek sebelum 2027.
- Uji VM Piper: `piper --model id.onnx` menghasilkan `speech.wav`
  3,13 dtk dari kalimat Indonesia — mesin jalan; yang bermasalah hanya
  lisensi suaranya (di atas), bukan teknisnya.

### 5.2 SFX & musik — perbandingan lisensi

| Sumber | Lisensi | Komersial? | Atribusi? | Catatan |
|---|---|---|---|---|
| **YouTube Audio Library** (di YouTube Studio) | Lisensi YouTube Audio Library / CC (per trek) | Ya, untuk video YouTube (termasuk monetisasi YPP) | Hanya trek CC (tombol Copy menulis kreditnya) | **Paling aman untuk YouTube** — pre-cleared terhadap Content ID. Cek lisensi sebelum dipakai di luar YouTube |
| **Pixabay** (musik + SFX, 120 rb+ file) | Pixabay Content License | Ya (termasuk iklan & video monetisasi) | Tidak (dihargai) | Tidak boleh dijual ulang as-is / dipakai sebagai merek dagang. Simpan License Certificate bila kena klaim Content ID (sebagian trek terdaftar di Content ID) |
| **Mixkit** (SFX + musik kurasi) | Mixkit Free License | Ya | Tidak | Tanpa signup; WAV+MP3 |
| **Freesound** (700 rb+ suara) | **Per file: CC0 / CC BY / CC BY-NC / Sampling+** | Tergantung file — **CC BY-NC & Sampling+ DILARANG untuk komersial/iklan** | CC BY: wajib (nama + tautan + lisensi); CC0: tidak | Wajib cek lisensi TIAP file; akun gratis diperlukan untuk unduh |
| **Free Music Archive** | CC per trek (CC BY / CC BY-SA / CC0 aman; varian NC tidak) | Tergantung trek | Mayoritas ya | Filter "commercial use" sebelum unduh |
| **Epidemic Sound / Artlist / Musicbed** | Langganan (lisensi per channel/penggunaan) | Ya, selama langganan aktif | Tidak | Hanya bila berlangganan aktif; produksi yang selesai saat langganan aktif umumnya tetap boleh tayang (cek ketentuan masing-masing) |

Sumber: https://gyre.pro/blog/top--websites-with-free-sound-effects —
`last_verified: 2026-12-04`; https://skedcast.com/tools/sound-effects —
`last_verified: 2026-12-04`; https://seothemes.net/free-sound-effects-sites/ —
`last_verified: 2026-12-04`; https://polytested.com/blog/music-for-logos-intro-stingers —
`last_verified: 2026-12-04`.
- **Aturan untuk Fase 2 (SFX kit, G6):** bangun kit dari Pixabay +
  Mixkit + Freesound-CC0 saja (tanpa atribusi, tanpa risiko NC);
  tiap file dicatat `sumber + lisensi + URL` di metadata kit; JANGAN
  pakai Freesound CC BY-NC / Sampling+ untuk konten monetisasi.
- **Musik bed Remotion:** YouTube Audio Library untuk video YouTube;
  Pixabay Music untuk cross-post (TikTok/Reels) — JANGAN tempel lagu
  komersial dari editor luar (lihat §1.6).

## 6. Yang tetap [perlu-verifikasi] (AUDIT §11 — status akhir Fase 1)

| # | Item | Status setelah Fase 1 |
|---|---|---|
| 1 | Zoompan `d=1` di footage nyata | **Tetap terbuka** — hanya tertutup via uji klip nyata Fase 3. |
| 2 | Quirk libass ASS PlayRes eksplisit | **TERTUTUP** (TESTING.md §3.1, teruji 4 Des 2026: FontSize=88 → cap 43 px; MarginV=672 → tepi bawah glyph y1223 ≤1248). |
| 3 | Safe zone ORGANIK per platform | **TERTUTUP-SEBAGIAN** (§1.7): Shorts organik ada pengukuran Nov 2026; TikTok/Reels organik tetap terbuka — butuh screenshot HP sendiri. |
| 4 | Bitrate + batas ukuran file (organik) | **TERTUTUP-SEBAGIAN** (§1.7): bitrate rekomendasi YouTube + batas file TikTok Studio web & YouTube terverifikasi; TikTok/IG organik tetap terbuka. |
| 5 | Mumford: deadline/budget/sisa live | **TERTUTUP** (cek live 4 Des 2026 00:10: AKTIF, sisa $9.649, 58 kreator; "31 Mei 2026" TIDAK BISA dipakai sebagai deadline — AUDIT §15). |
| 6 | Ella: deadline + creators live | **TERTUTUP** (cek live 4 Des: AKTIF, sisa $2.478, 30 kreator; tanpa deadline). |
| 7 | Slash: apply-only + syarat 200rb+ views/bulan | **TERTUTUP-SEBAGIAN** (cek live 4 Des: AKTIF, sisa $765, 5 kreator; syarat 200rb+ tetap tidak bisa diverifikasi dari halaman publik — brief terkunci). |
| 8 | Aturan monetisasi reused/unoriginal terbaru | **TERTUTUP** (§1.3 — sumber resmi dibaca langsung). |
| 9 | TikTok Studio web 30 vs 60 mnt | **TERTUTUP-SEBAGIAN** (§1.7 — konflik diverifikasi masih ada; aturan praktis ≤30 mnt/<10 GB). |
| 10 | −14 LUFS sebagai target RESMI TikTok/IG | **TERTUTUP-SEBAGIAN** (§1.7 — YouTube −14 LUFS terverifikasi sebagai preferred level; TikTok/IG tetap praktik umum). |
| 11 | Montserrat "61% / 34,8%" | **TERTUTUP** (§3.4 — kedua angka bersumber dari Submagic). |
| 12 | Versi tool terbaru saat refactor | **TERTUTUP-SEBAGIAN** — terverifikasi di §4: opencv 5.1.0, pytest 9.2.0, scenedetect 0.7.3, mediapipe 1.2.3, whisperx 3.8.6, faster-whisper 1.2.1, piper-tts 1.8.0. **Tetap terbuka:** Remotion, Node, yt-dlp (tidak dicek ulang di riset ini — cek saat Fase 2). |
| 13 | Durasi minimum efektif Shorts (<15 dtk?) | **TERTUTUP-SEBAGIAN** — YouTube TIDAK menetapkan minimum resmi (tidak ada angka minimum di halaman Help). "Efektif untuk distribusi" tetap pertanyaan data → uji via performance-loop, bukan aturan. |
| 14 | "Review 24–48 jam" + "views dihitung setelah disetujui" (Whop) | **Tetap terbuka** — butuh brief campaign berikutnya. |
| 15 | `fadewhite`/`fadeblack` xfade | **Tetap terbuka** — butuh uji ffmpeg Fase 2/3. |

Ringkasan: **tertutup penuh 6** (#2, #5, #6, #8, #11, + #13-sebagian
dihitung terpisah), **tertutup-sebagian 6** (#3, #4, #7, #9, #10, #12),
**tetap terbuka 3** (#1, #14, #15). Sisanya hanya tertutup via uji
klip nyata Fase 3 / brief berikutnya — bukan via riset web.

## 7. Implikasi untuk Fase 2 (per skill — perubahan dari UPGRADE-PLAN.md)

- **clip-production (G1, G5):** samakan default preset caption
  `make_ass.py` ↔ `qa_check.py` (temuan §1.1 UPGRADE-PLAN) + pilih
  otomatis dari target platform (D6 — dua preset tetap). Target export:
  H.264 High Profile, 1080p SDR 8 Mbps @30fps / 12 Mbps @60fps, AAC-LC
  48 kHz 384 kbps, MP4 faststart (§1.7 #4). Loudnorm tetap −14 LUFS /
  TP ≤ −1 dBTP sebagai **target kerja** (bukan "resmi"). Tulis
  perangkap baru: faster-whisper jalur numpy (§4.1); YuNet confidence
  indeks terakhir (§4.4).
- **editing-advanced (G6):** SFX kit dibangun dari Pixabay + Mixkit +
  Freesound-CC0, tiap file bermetadata lisensi (§5.2). Gaya caption:
  Montserrat ExtraBold tetap (data §3.4); varian per niche + penekanan
  kata kunci tetap jalan; patokan ukuran teks 7–9% tinggi frame (§3.2).
- **youtube-clipping (G7):** `find_moments.py` multi-sinyal +
  scenedetect sebagai sinyal scene change (§4.3). Rubrik momen TAMBAH
  dimensi orisinalitas: klip tanpa edit kreatif = risiko FYF-ineligible
  / YPP-reused (§1.3) — bukan sekadar skor rendah.
- **fyp-strategy (G8):** hook library ID ≥30 pola + 4 niche (reviewer:
  pemilik, D12). Sinyal ranking resmi masuk sebagai FAKTA (§2.1–§2.2);
  HAPUS/larang ambang persen universal (tidak ada angka resmi, §2.4).
  Playbook seri masuk skill ini (§3.3: episode 30–45 dtk, recap 2–3 dtk,
  cliffhanger spesifik, konversi Ep1→2 sebagai vital sign). Jadwal
  07:00+19:00 tetap eksperimen (D7). Loop-ending diperluas dari 1 baris
  jadi pola teruji.
- **clip-qa-gate (G9):** overlay mock UI memakai angka organik Fernya
  (Shorts, Nov 2026) + mode ketat template iklan (§1.2). Tambah cek
  WARN "reused": watermark orang lain / tanpa edit kreatif terdeteksi.
  Cek caption ukur piksel tetap prioritas (G9).
- **clip-performance-loop (G10):** impor mulai CSV manual (D5). Target
  pembanding: median kanal sendiri; data Buffer/FeedHive/Socialinsider
  (§2.3) hanya konteks eksternal, bukan target. Retention curve →
  saran edit per detik; "pemenang" → `winners.md` + usulan bobot rubrik
  (prosedur saja, JANGAN bobot karangan — R8).
- **remotion-shorts (G11):** TTS ID — ElevenLabs tetap utama; **Piper
  `news_tts` DILARANG untuk konten monetisasi** (non-komersial, §5.1) —
  narasi Fakta komersial pindah ke ElevenLabs (atau Google Cloud TTS
  sebagai cadangan murah). Uji `sync_words.py` model `small` di audio
  TTS nyata (Fase 3). Komposisi baru Quote/Ranking/Story/Reaction tetap.
- **whop-clip-ship (G12):** preflight TAMBAH cek watermark orang lain +
  label AI (bila konten realistis-AI, §1.5). Perbaiki bug watermark Ella
  (§1.1 UPGRADE-PLAN: Ella boleh `clip-ship`) + regression test. Data
  campaign baseline 4 Des (Mumford $9.649 / Ella $2.478 / Slash $765)
  WAJIB di-refresh sebelum Fase 2 selesai (R7). ROI = payout ÷ jam +
  rentang pesimis/realistis/optimis.
- **Repo-level (G13):** tests/ pytest + CI didahulukan (D9, R1).
  Perangkap lingkungan baru masuk prasyarat: PYTHONPATH user site;
  matplotlib user-site 3.11.2; MediaPipe butuh apt libegl1+libgles2
  (tidak persisten di VM baru); pip `TMPDIR` wajib di disk home untuk
  wheel besar (torch 888 MB menggagalkan install lewat /tmp tmpfs —
  §4.6). Validasi Fase 3: 3 klip di-upload PRIVATE ke YouTube (revisi
  D10, 4 Des 2026) supaya pemilik bisa menonton.
- **references/platform-specs.md + policies.md:** perbarui dari §1
  dokumen ini (durasi, safe zone organik Nov 2026, bitrate rekomendasi
  YouTube, kebijakan inauthentic/reused 2025–2026, label AI Mei 2026,
  YPP 2027, TikTok Studio 30-vs-60, −14 LUFS sebagai praktik).
  `last_verified` baru: 2026-12-04; `expires` berikut: 2027-03-04.

## 8. Batas kejujuran & sumber

- **Yang tidak bisa diverifikasi di riset ini:** isi layar upload
  TikTok Studio di akun sendiri (konflik 30 vs 60 mnt hanya bisa
  diputus dari layar itu); safe zone organik TikTok/Reels (butuh
  screenshot HP); status join/submission akun Whop sendiri + formulir
  aplikasi Slash (butuh login — bukan bagian riset ini); daftar suara
  id-ID persis Google Cloud TTS; klaim kedaluwarsa default voices
  ElevenLabs 31 Des 2026; angka "80% menonton tanpa suara" (sumber
  primer tidak ditemukan).
- **Yang tidak dilakukan:** tidak ada pembelian/langganan; tidak ada
  kredensial/token yang dipakai (diarization pyannote/WhisperX tidak
  diuji karena butuh token HF); tidak ada upload/publikasi; tidak ada
  file repo lain yang diubah.
- **Daftar sumber utama (semua `last_verified: 2026-12-04`):**
  YouTube Help — channel monetization policies
  (https://support.google.com/youtubecreatorstudio/answer/1311392?hl=en);
  YouTube Help — three-minute Shorts
  (https://support.google.com/youtube/answer/15424877?hl=en); YouTube
  Help — recommended upload encoding settings
  (https://support.google.com/youtube/answer/1722171?hl=en); Google Blog
  — Improving AI labels (https://blog.google/intl/en-in/products/platforms/improving-ai-labels-for-viewers-and-creators/);
  TikTok unoriginal content (https://contentiq.media/rules/tiktok,
  https://www.clyper.io/guides/tiktok-unoriginal-content); TikTok
  Creator Rewards (https://fyproof.com/guides/tiktok-creator-rewards-eligible-videos);
  TikTok lengths (https://dev.to/deepege/how-long-can-tiktok-videos-be-in-2026-limits-for-the-app-web-schedulers-and-ads-4jpp);
  Instagram originality (https://fastclips.app/learn/instagram-reels-for-clippers,
  https://www.tryclipup.com/instagram-unoriginal-content-policy,
  https://stramedia.ch/thinking/instagram-original-content-rule/);
  Instagram Reels length (https://buffer.com/resources/instagram-reels-length/,
  https://www.feedhive.com/blog/instagram-reels-length); YouTube Shorts
  algorithm (https://superdirector.app/how-to/youtube-shorts-algorithm-explained,
  https://www.clyper.io/guides/youtube-shorts-algorithm,
  https://creativital.space/blog/youtube-shorts-algorithm); TikTok
  algorithm (https://blog.hootsuite.com/tiktok-algorithm/,
  https://onlysocial.io/tiktok-algorithm/); YPP 2027
  (https://vidiq.com/youtube-monetization-checker/,
  https://air.io/en/monetization/youtube-partner-program-requirements-2026-the-complete-guide);
  AI labels cross-platform (https://bigpipe.agency/ai-disclosure-requirements,
  https://www.oposto.app/en/blog/ai-generated-content-label-tiktok-instagram-youtube,
  https://whatblag.com/guides/youtube-ai-disclosure/); music
  (https://tallyterms.com/blog/music-in-sponsored-and-business-posts,
  https://www.shortclips.jp/en/guides/short-video-bgm-copyright,
  https://www.clyper.io/guides/how-to-add-music-to-a-video); safe zone
  (https://www.revid.ai/youtube-shorts-safe-zone,
  https://fernya.netlify.app/guides/youtube-shorts-safe-zone/,
  https://www.markstudios.com/tools/safe-zone-checker); editing
  (https://www.writepanda.ai/blog/how-to-create-youtube-shorts-viral/,
  https://www.revid.ai/blog/how-to-make-cool-edits,
  https://www.terramarketgroup.com/blog/short-form-video-retention-hooks-2026-25-openers-and-testable-formulas,
  https://rendercut.io/best-fonts-for-video-captions-on-mobile); series
  (https://videoideas.org/blogs/youtube-shorts-series-retention-playbook,
  https://www.influencers-time.com/cliffhanger-series-the-retention-loop-that-beats-one-off-pos/,
  https://www.nurdd.club/blogs/episodic-content-strategy-social-media-india-2026);
  fonts (https://www.submagic.co/blog/best-font-for-subtitle,
  https://monty.fast/blog/best-font-for-subtitles/); loudness
  (https://en.wikipedia.org/wiki/Loudness_normalization); tooling
  (https://whipscribe.com/tools/faster-whisper,
  https://pypi.org/project/scenedetect/0.7.2/,
  https://www.forasoft.com/learn/ai-for-video-engineering/articles-ai/whisperx-diarization-word-level-timestamps,
  https://acta.ai/blogs/whisperx-vs-pyannote-local-speaker-diarization,
  https://www.ssdnodes.com/learn/speaker-diarization-on-a-vps,
  https://www.aiterra.co.il/models/LICENSES.txt); TTS
  (https://aivideotoolsguide.com/reviews/elevenlabs-review/,
  https://aidealspro.com/elevenlabs-text-to-speech-indonesia/,
  https://www.assemblyai.com/blog/tts-api-pricing,
  https://apis.io/plans/google-cloud-text-to-speech/google-cloud-text-to-speech-plans-pricing/,
  https://loudness.ai/research/piper-tts-voices-ranked/,
  https://freakyjolly.com/piper-tts-local/, https://tts.ai/terms/,
  https://www.assemblyai.com/blog/free-open-source-text-to-speech,
  https://www.cartesia.ai/learn/open-source-tts); SFX
  (https://gyre.pro/blog/top--websites-with-free-sound-effects,
  https://skedcast.com/tools/sound-effects,
  https://seothemes.net/free-sound-effects-sites/,
  https://polytested.com/blog/music-for-logos-intro-stingers).
