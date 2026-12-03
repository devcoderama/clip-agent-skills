# Editing Lanjutan — Teknik Visual Short-Form

Katalog teknik editing visual tingkat lanjut untuk Shorts / Reels — yang bikin
video terasa "AI-edited" (padat, halus, susah di-skip). Teknik-teknik di sini
diambil dari analisis frame-by-frame 4 video tutorial BEFORE/AFTER
(lihat §6 Referensi): edit podcast (grid background), marksoy (Premiere Pro +
After Effects), dan Gaku Lange ("Recent Visual Editing Trends").

Dipakai bersama:
- `../clip-production/SKILL.md` (render + subtitle + verifikasi frame)
- `../clip-production/transitions.md` (transisi dasar + SFX)
- `../clip-production/layouts.md` (v3 split, vertical crop, split bagi dua)

Aturan main: **pilih 2–3 teknik dari katalog ini per video, jangan semua
sekaligus.** Teknik yang tepat di momen yang tepat selalu mengalahkan video
yang penuh efek tapi berantakan.

---

## 1. Prinsip dasar (baca dulu sebelum pilih teknik)

1. **Potong tiap 1–2 detik.** Kepadatan edit adalah yang pertama terlihat di
   timeline: banyak track, potongan rapat. Satu shot diam >3 detik tanpa
   perubahan visual apa pun = penonton sudah scroll.
2. **Setiap kata penting dapat visual.** Kata kunci = B-roll, teks raksasa,
   grafik, atau gerakan kamera. Jangan biarkan kata penting lewat hanya
   sebagai audio.
3. **Caption tidak pernah menutupi aksi.** Caption boleh berpindah posisi
   mengikuti aksi (teknik (l)) — yang penting tidak menutupi wajah, teks
   penting, atau gerakan kunci.
4. **2–3 gaya per video, jangan semua sekaligus.** Satu video = satu bahasa
   visual. Campur 8 gaya = norak.
5. **Transisi mengikuti beat, bukan asal potong.** Potongan di ketukan musik,
   di akhir kalimat, atau di punchline — bukan di tengah kata.
6. **Suara ikut visual.** Whoosh/riser/hit di tiap perubahan besar
   (teknik (n) + `transitions.md` §SFX). Transisi tanpa suara terasa "kering".
7. **Pola pikir BEFORE/AFTER.** Sebelum render, tanyakan per detik: "apa
   yang berubah di layar dibanding detik sebelumnya?" Kalau jawabannya
   "tidak ada", tambahkan sesuatu (potongan, teks, zoom, grafik) — atau
   buang detik itu.

---

## 2. Katalog teknik

Setiap teknik: **APA** itu, **KAPAN** dipakai, **CONTOH** dari video
referensi, **Remotion** + **ffmpeg** (cara buat). Kalau satu jalur lebih
mudah, pakai jalur itu — hasil akhir yang penting, bukan alatnya.

### (a) Kinetic typography — kata raksasa + font campuran

**APA:** Kata/kalimat kunci ditampilkan BESAR (sering memenuhi lebar frame),
bergerak masuk dengan spring/zoom, dan kata yang berbeda memakai font yang
berbeda. Kata kunci diberi warna kontras.

**KAPAN:** Punchline, angka/statistik, pernyataan yang harus diingat
penonton. Paling kuat di hook (3 detik pertama) dan di tiap pergantian fakta.

**CONTOH:** Ref 2 (marksoy): kata bertumpuk raksasa "QUALITY / QUANTITY"
(dengan underline); kata "INCORPORATE" besar di atas speaker yang di-blur.
Ref 3 (marksoy): font CAMPURAN — "stays" sans bold, "consistent" script
miring; kata kunci "their" berwarna merah.

**Remotion:** kata masuk dengan `spring` (scale 0.6→1, opacity 0→1); tiap
kata boleh beda `fontFamily`/`color` — mis. Anton 160px untuk kata raksasa,
font script (Caveat / Dancing Script, tambahkan ke `public/`) untuk kata
miring, `color: "#FF3B30"` hanya untuk kata kunci.

**ffmpeg:** `drawtext` per kata (ganti `fontfile` + `fontsize` + `fontcolor`
per kata; `borderw` + `bordercolor=black` untuk outline). Font script =
pilih file font italic-nya langsung (drawtext tidak punya opsi italic).
```bash
ffmpeg -i in.mp4 -vf "drawtext=text='QUALITY':fontfile=/path/Anton-Regular.ttf:fontsize=180:fontcolor=white:borderw=6:bordercolor=black:x=(w-text_w)/2:y=(h-text_h)/2-100,drawtext=text='QUANTITY':fontfile=/path/Anton-Regular.ttf:fontsize=180:fontcolor=white:borderw=6:bordercolor=black:x=(w-text_w)/2:y=(h-text_h)/2+100" -c:a copy out.mp4
```

### (b) Pill caption — caption kecil dalam pill

**APA:** Frasa pendek (2–4 kata) di dalam pill (kotak membulat) — background
gelap, teks putih. Lebih "nempel" daripada caption biasa dan terbaca dalam
0,5 detik.

**KAPAN:** Frasa yang harus diingat (kutipan, istilah, punchline pendek),
atau saat caption karaoke penuh terlalu ramai di layar.

**CONTOH:** Ref 2 (marksoy): pill hitam teks putih berisi "A BITCH TO"
muncul di atas speaker.

**Remotion:** div `background: rgba(0,0,0,0.85)`, `borderRadius: 999`,
`padding: 12px 28px`, font Montserrat ExtraBold 44px, pop-in dengan `spring`.

**ffmpeg:** `drawtext` dengan `box=1:boxcolor=black@0.85:boxborderw=24`
(pill kasar — sudutnya kotak, bukan membulat; pill benar-benar membulat
hanya bisa di Remotion via `borderRadius`, atau overlay PNG pill siap-pakai).
```bash
ffmpeg -i in.mp4 -vf "drawtext=text='A BITCH TO':fontfile=/path/Montserrat-ExtraBold.ttf:fontsize=48:fontcolor=white:box=1:boxcolor=black@0.85:boxborderw=24:x=(w-text_w)/2:y=h*0.62" -c:a copy out.mp4
```

### (c) B-roll cutaway + full-screen takeover (termasuk takeover tekstur)

**APA:** Saat narasi menyebut sesuatu, layar memotong ke visual yang
mengilustrasikannya (cutaway) — atau visual itu mengambil alih SELURUH layar
(takeover) selama 1–2 detik, lalu kembali ke subjek utama.

**KAPAN:** Setiap kata benda/konsep yang bisa divisualkan. Takeover dipakai
di momen paling penting (angka besar, perubahan topik, beat drop).

**CONTOH:** Ref 1 (podcast): B-roll peta + pin lokasi + ikon orang + panah
putus-putus (mengilustrasikan "lokasi"); wanita menulis catatan; grup siswa.
Ref 2 (marksoy): takeover full-screen background angka/huruf matriks oranye.
Ref 3 (marksoy): takeover full-screen tekstur koran.

**Remotion:** tampilkan `<Img>` B-roll hanya di rentang frame tertentu
(`isInRange`), dengan zoom spring; takeover tekstur = div `backgroundImage`
tekstur + opacity 1 selama 30–60 frame, lalu fade out.

**ffmpeg:** cutaway = ganti segmen dengan B-roll lalu sambung pakai `xfade`
(lihat `transitions.md` §1); takeover tekstur = overlay gambar tekstur
full-screen di rentang waktu tertentu.
```bash
ffmpeg -i in.mp4 -i texture.jpg -filter_complex "[1:v]scale=1080:1920,format=yuv420p[tex];[0:v][tex]overlay=0:0:enable='between(t,5,6)'[v]" -map "[v]" -c:a copy out.mp4
```

### (d) Overlay grafik — notifikasi, emoji, ikon, panah, pin

**APA:** Elemen grafik kecil yang muncul di atas video untuk menegaskan satu
momen: notifikasi (hati/like), emoji, ikon (kaca pembesar, kubus, crop),
panah, pin lokasi. Muncul dengan pop-in (spring), hilang setelah 1–2 detik.

**KAPAN:** Saat narasi menyebut angka/reaksi ("banyak yang like", "ini
lokasinya", "perhatikan ini"). Jangan lebih dari 1–2 overlay dalam satu
scene — layar cepat penuh.

**CONTOH:** Ref 1 (podcast): pin lokasi + ikon orang + panah putus-putus di
atas peta. Ref 2 (marksoy): notifikasi hati MERAH (ala notifikasi like
Instagram) muncul bersamaan dengan caption "CHASING LIKES". Ref 4 (Gaku
Lange): ikon lingkaran melayang — kaca pembesar, kubus 3D, crop — sebagai
metafora visual; piringan vinyl berputar sebagai overlay lingkaran.

**Remotion:** elemen absolut + pop-in `spring` + goyang sinus kecil
(`rotate(sin(frame*0.2)*3)`); ikon melayang = `translateY` sinus naik-turun
terus; vinyl = div lingkaran dengan `rotate(frame*2)` (putar terus).

**ffmpeg:** overlay PNG ikon di rentang waktu tertentu. Emoji sebagai teks:
`drawtext` butuh font emoji (Noto Color Emoji) dan di banyak build TIDAK
merender emoji berwarna — lebih aman pakai PNG emoji.
```bash
ffmpeg -i in.mp4 -i heart.png -filter_complex "[1:v]scale=160:160[icon];[0:v][icon]overlay=W-200:200:enable='between(t,3,5)'[v]" -map "[v]" -c:a copy out.mp4
```

### (e) Blur-untuk-fokus

**APA:** Background/subjek di-blur sementara satu elemen (kata, wajah, objek)
tetap tajam di depan. Otak penonton langsung tahu ke mana harus melihat.

**KAPAN:** Saat kata kunci muncul (kinetic typography di atas subjek yang
di-blur), atau saat ingin menyembunyikan detail background yang mengganggu.

**CONTOH:** Ref 2 (marksoy): speaker di-blur, kata "INCORPORATE" tajam besar
di depannya.

**Remotion:** `filter: blur(Xpx)` pada layer background, X di-`interpolate`
0→8 saat kata kunci muncul; kata kunci di div terpisah (tidak ikut blur).

**ffmpeg:** `gblur` pada video, lalu `drawtext` kata kunci tajam di atasnya.
Blur hanya sebagian frame: split + crop + `gblur` + overlay kembali.
```bash
ffmpeg -i in.mp4 -filter_complex "[0:v]gblur=sigma=8[blurred];[blurred]drawtext=text='INCORPORATE':fontfile=/path/Anton-Regular.ttf:fontsize=140:fontcolor=white:borderw=5:bordercolor=black:x=(w-text_w)/2:y=(h-text_h)/2[v]" -map "[v]" -c:a copy out.mp4
```

### (f) Kartu 3D miring + rounded corner + drop shadow

**APA:** Video/gambar ditampilkan sebagai "kartu" yang miring (perspektif),
sudut membulat, bayangan lembut, di atas background polos (biasanya abu-abu
terang atau putih). Terasa seperti kartu yang melayang — gaya edit tutorial /
showcase.

**KAPAN:** Membuka klip, menampilkan contoh video, atau membandingkan dua
versi (BEFORE/AFTER) tanpa split-screen penuh.

**CONTOH:** Ref 3 (marksoy): kartu video MIRING (perspektif 3D), rounded
corner + drop shadow, di atas background abu-abu terang. Ref 4 (Gaku Lange):
background putih bersih + rounded corner + soft shadow di hampir semua contoh.

**Remotion:** `transform: perspective(1200px) rotateX(6deg) rotateY(-10deg)`,
`borderRadius: 32`, `boxShadow: 0 30px 80px rgba(0,0,0,0.35)`,
`overflow: hidden`. Animasikan `rotateY` -18°→-10° dengan spring saat kartu
masuk. (Ini 2.5D, bukan 3D camera beneran — lihat §5.)

**ffmpeg:** filter `perspective` (uji dulu — sensitif). Rounded corner +
drop shadow di ffmpeg SANGAT rumit (butuh mask alpha) — untuk kartu seperti
ini, buat di Remotion.
```bash
ffmpeg -i in.mp4 -vf "perspective=x0=60:y0=0:x1=1020:y1=0:x2=0:y2=1920:x3=1080:y3=1920,format=yuv420p" -c:a copy out.mp4
```

### (g) Cutout + background ilustrasi

**APA:** Subjek dipotong dari background aslinya (cutout/rotoscope), lalu
diletakkan di atas background ilustrasi yang BERGANTI mengikuti kata yang
diucapkan (hutan, gunung, kota, tekstur).

**KAPAN:** Saat narasi berpindah tempat/tema dan kamu ingin penonton langsung
"merasa" perpindahannya tanpa B-roll video.

**CONTOH:** Ref 3 (marksoy): subjek di-cutout, background ilustrasi
hutan/pegunungan hijau yang berubah mengikuti kata.

**Remotion:** cutout = PNG transparan (dibuat di remove.bg / Photoshop /
green screen); background ilustrasi diganti per segmen (crossfade 0,3 dtk);
cutout `<Img>` absolut di atasnya.

**ffmpeg:** green screen → `chromakey`, lalu overlay ke background
ilustrasi. Tanpa green screen, cutout harus PNG siap-pakai — ffmpeg tidak
bisa rotoscope otomatis.
```bash
ffmpeg -i subject-greenscreen.mp4 -i forest.jpg -filter_complex "[0:v]chromakey=0x00FF00:0.3:0.1[cut];[1:v]scale=1080:1920[bg];[bg][cut]overlay=0:0[v]" -map "[v]" -c:a aac out.mp4
```

### (h) Mockup UI — klip di dalam HP / YouTube / Pinterest

**APA:** Klip ditampilkan di dalam UI PALSU: layar HP (iOS photo viewer),
halaman YouTube (dengan judul + tombol like), atau pin Pinterest — lengkap
dengan tombol back/pause/share/heart/delete dan filmstrip thumbnail di bawah.

**KAPAN:** Saat ingin penonton merasa "ini konten yang sedang dilihat di
aplikasi", atau saat membandingkan tampilan di platform yang berbeda.

**CONTOH:** Ref 4 (Gaku Lange): klip di dalam UI iOS photo viewer, halaman
YouTube, dan pin Pinterest — lengkap dengan tombol + filmstrip thumbnail.

**Remotion:** bangun chrome UI dari div — bar atas (tombol back, judul),
area video, bar bawah (heart, share, delete), filmstrip (baris thumbnail
kecil, `display: flex, gap: 8`, tiap thumb 90x120 `borderRadius: 8`).
Semua elemen UI adalah div/emoji — mudah dan presisi.

**ffmpeg:** overlay PNG frame UI siap-pakai di atas video (UI-nya harus
digambar dulu sebagai PNG — jauh lebih mudah dibuat sebagai div di Remotion).
```bash
ffmpeg -i clip.mp4 -i ui-frame.png -filter_complex "[1:v]scale=1080:1920[ui];[0:v][ui]overlay=0:0[v]" -map "[v]" -c:a copy out.mp4
```

### (i) Matchcut split screen — gerakan menyambung melintasi split

**APA:** Dua adegan berbeda ditampilkan berdampingan (split screen), dan
GERAKAN yang sama berlanjut dari satu sisi ke sisi lain — seolah-olah satu
gerakan yang sama terjadi di dua dunia.

**KAPAN:** Perbandingan (dulu vs sekarang, dua orang, dua tempat), atau
transisi antar adegan yang temanya berhubungan.

**CONTOH:** Ref 4 (Gaku Lange): contoh iklan Nike — tendangan bola (sepak
bola) menyambung menjadi lompatan (basket), gerakan berlanjut melintasi garis
split.

**Remotion:** dua `<Video>`/`<Img>` berdampingan (`display: flex`), garis
pembatas dianimasikan; kunci = timing gerakan di kedua klip harus SELARAS —
pilih momen yang gerakannya mirip.

**ffmpeg:** `hstack` dua klip yang masing-masing di-scale setengah lebar.
Gerakan menyambung = soal PEMILIHAN momen (dua klip harus punya gerakan
searah di titik potong). Tidak ada filter yang bisa "memperbaiki" gerakan
yang tidak selaras.
```bash
ffmpeg -i clipA.mp4 -i clipB.mp4 -filter_complex "[0:v]scale=540:1920[left];[1:v]scale=540:1920[right];[left][right]hstack=inputs=2[v]" -map "[v]" -c:a aac out.mp4
```

### (j) Freeze frame — bekukan + overlay (rotoscope sederhana)

**APA:** Bekukan SATU frame dari video, lalu overlay-kan frame beku itu di
atas klip lain — membuat penonton berhenti dan menganalisis detail. Versi
sederhana dari "freeze frame rotoscope".

**KAPAN:** Momen yang harus dianalisis penonton (detail kecil, ekspresi,
kesalahan, Easter egg), atau sebagai jeda dramatis sebelum punchline.

**CONTOH:** Ref 4 (Gaku Lange) — tren #1 "FREEZE FRAME ROTOSCOPE": bekukan
satu frame, overlay di atas klip lain yang diambil dari sudut yang SAMA persis.

**Remotion:** frame beku = gambar hasil ekstrak (`ffmpeg select`), tampil
sebagai `<Img>` dengan scale spring (0.9→1) + sedikit rotasi + `borderRadius`
+ `boxShadow`, di atas video yang jalan. Tambahkan panah/lingkaran di atas
frame beku untuk menunjuk detailnya.

**ffmpeg:** ekstrak frame (`select='eq(n\,150)'`), lalu overlay di rentang
waktu tertentu. Syarat Ref 4: kedua klip HARUS dari sudut yang sama persis —
kalau sudutnya beda, efeknya tidak terasa "beku", hanya seperti gambar tempel.
```bash
ffmpeg -i in.mp4 -vf "select='eq(n\,150)'" -frames:v 1 freeze.jpg
ffmpeg -i clip2.mp4 -i freeze.jpg -filter_complex "[1:v]scale=864:1536[fr];[0:v][fr]overlay=(W-w)/2:(H-h)/2:enable='between(t,2,5)'[v]" -map "[v]" -c:a copy out.mp4
```

### (k) Grow effect — objek scale masuk ke frame

**APA:** Ambil objek dari satu klip (rotoscope), lalu scale-kan masuk ke
dalam frame lain yang tadinya kosong (clean plate). Objek "tumbuh" ke dalam
adegan.

**KAPAN:** Reveal objek/karakter, atau saat ingin satu elemen muncul secara
dramatis di tengah adegan yang tenang.

**CONTOH:** Ref 4 (Gaku Lange) — tren #2 "GROW EFFECT": dua klip (satu
dengan objek di frame, satu clean plate kosong); rotoscope objeknya lalu
scale masuk.

**Remotion:** objek = PNG cutout; clean plate = background polos/foto
kosong; scale 0→1 dengan `spring` (overshoot sedikit = terasa "tumbuh",
`damping: 14, stiffness: 160`).

**ffmpeg:** overlay objek PNG dengan scale beranimasi (`scale` expression
dengan `t`) di atas clean plate. Rotoscope penuh (mask animasi per frame)
butuh After Effects — di sini pakai PNG cutout siap-pakai.
```bash
ffmpeg -loop 1 -i bg.jpg -i object.png -filter_complex "[1:v]scale=w='800*min(1,0.1+0.9*t/1)':h=-1[obj];[0:v][obj]overlay=(W-w)/2:(H-h)/2:shortest=1[v]" -map "[v]" -t 3 -c:a copy out.mp4
```

### (l) Caption posisi dinamis + safe zone Shorts

**APA:** Caption kata-per-kata yang POSISINYA BERPINDAH mengikuti aksi —
kadang di atas, kadang tengah-bawah — supaya tidak pernah menutupi visual
penting. Plus aturan safe zone: caption JANGAN di strip bawah tempat judul
video Shorts muncul.

**KAPAN:** Selalu. Ini bukan hiasan — ini yang menentukan apakah penonton
bisa membaca caption DAN melihat aksinya sekaligus.

**CONTOH:** Ref 4 (Gaku Lange): caption putih bold + outline hitam yang
posisinya berpindah-pindah mengikuti aksi. Pelajaran dari review video fakta
listicle: caption yang ditaruh terlalu bawah KETUTUP judul/deskripsi/nama
channel di UI Shorts (screenshot pemilik: caption "BARU DEWASA DI UMUR 150"
tertutup teks judul).

**Aturan safe zone (Shorts, frame 1080x1920):**
- **Sisi bawah caption minimal 350px di atas bawah frame** (area caption
  maksimal sampai y≈1400). Jangan letakkan caption di strip bawah.
- Jangan tutup wajah pembicara atau objek yang sedang bergerak.
- Kalau aksi sedang di bawah, pindahkan caption ke ATAS (y≈200–400).
- Kalau aksi sedang di atas, caption boleh di tengah-bawah (y≈1100–1400).
- Uji dengan screenshot HP: buka video di aplikasi Shorts, cek apakah
  caption ketutup judul/deskripsi.

**Remotion:** posisi caption digerakkan konfigurasi per segmen — mis.
`CAPTION_POS = { hook: { top: 900 }, fact1: { top: 1150 }, fact2: { top: 300 }, cta: { top: 1000 } }`
(`top` = posisi atas container caption, px, frame 1080x1920; jangan pernah
set `top` > 1400 — melanggar safe zone bawah).

**ffmpeg:** posisi subtitle per segmen = render segmen terpisah dengan
MarginV berbeda, lalu rangkai dengan `xfade` (filter `subtitles` tidak bisa
ganti MarginV di tengah jalan). Caption atas: `Alignment=8` + MarginV=200;
caption tengah-bawah: `Alignment=2` + MarginV=350 (aman dari judul Shorts).
Ingat quirk libass: FontSize DAN MarginV diskalakan ~6,67x di video 1920p
(FontSize=13 itu BENAR; lihat `../clip-production/SKILL.md` §3.2).

### (m) Color grading per-segmen

**APA:** Setiap segmen/fakta punya grade warna sendiri (lebih hangat, lebih
dingin, lebih jenuh, lebih merah) — penonton merasakan pergantian segmen
bahkan sebelum membaca teksnya.

**KAPAN:** Pergantian fakta/topik, BEFORE vs AFTER, momen emosional
(hangat = nyaman, dingin = serius, merah = marah/urgent).

**CONTOH:** Ref 2 (marksoy): sisi AFTER lebih hangat/merah dibanding
BEFORE. Ref 3 (marksoy): background ilustrasi berubah warna mengikuti kata.

**Remotion:** filter CSS per segmen — `saturate` / `hue-rotate` /
`brightness` di-`interpolate` saat transisi antar segmen; atau overlay warna
dengan `mixBlendMode: "overlay"` + opacity 0.15–0.25.

**ffmpeg:** `colorbalance` + `eq` per segmen (potong dulu), lalu rangkai
dengan `xfade`. Hangat/merah: `colorbalance=rs=0.15:gs=0.02:bs=-0.12,
eq=saturation=1.25:brightness=0.03`. Dingin: `colorbalance=rs=-0.10:bs=0.12,
eq=saturation=0.9`.
```bash
ffmpeg -i in.mp4 -vf "colorbalance=rs=0.15:gs=0.02:bs=-0.12,eq=saturation=1.25:brightness=0.03" -c:a copy out.mp4
```

### (n) Sound design — whoosh / riser / hit di tiap perubahan

**APA:** Setiap perubahan visual besar disertai SFX pendek: whoosh (geser),
riser (naik, sebelum punchline), hit/impact (di titik punchline).

**KAPAN:** Di tiap transisi, tiap kemunculan teks raksasa, tiap takeover,
tiap angka besar.

**CONTOH:** Semua 4 video referensi memakai SFX di titik potong — tanpa SFX,
potongan cepat terasa "kering" dan kasar.

**Detail lengkap** (tabel SFX per transisi + resep `amix`/`adelay`): lihat
`../clip-production/transitions.md` § "Suara transisi (SFX)". Aturan yang
sama berlaku di sini: SFX hanya di titik transisi (0,2 dtk), volume di bawah
audio utama. Untuk campaign Whop (audio live): SFX boleh, ASALKAN audio live
tidak ditutupi.

**Remotion:** SFX sebagai `<Audio src={staticFile("whoosh.mp3")}
startFrom={transitionFrame} volume={0.35} />`.

---

## 3. Resep kombinasi per jenis video

Jangan pakai katalog di atas satu per satu secara acak — pakai resep ini.
Setiap resep memakai 2–3 teknik saja, konsisten dari awal sampai akhir.

### (a) Fakta listicle — hook + 3 fakta + CTA

Contoh: Shorts narasi "3 Sifat..." / "3 Hewan..." (fakta unik, gaya Gen Z).

| Bagian | Teknik | Catatan |
|---|---|---|
| Hook (0–5 dtk) | Kinetic typography kata kunci + zoom punch-in + flash di beat | Kata kunci hook HARUS raksasa; flash tepat di kata terakhir hook. |
| Kartu intro per fakta | Pill caption + kartu 3D miring ringan (atau slide masuk) | 0,7 detik; nama fakta + emoji; font Poppins ExtraBold. |
| Isi fakta | B-roll cutaway per kata penting + caption posisi dinamis (safe zone!) | Ganti gambar tiap scene (aturan: ganti scene = ganti gambar). |
| Angka besar | Kinetic typography (Anton) + grow effect (scale masuk) + flash | "70%", "400 TAHUN", "2X" — angka harus jadi momen. |
| Transisi antar fakta | Whip pan/slide + blur (1 gaya saja, konsisten) | Tambah whoosh 0,2 dtk. |
| CTA | Mockup UI (tombol komentar) + pill "TULIS DI KOMENTAR!" | Emoji 💬 + panah ke bawah (arah tombol komentar asli). |
| Sepanjang video | Karaoke warna bersiklus (kuning→cyan→pink→lime) + color grading beda per fakta | 3 font: Montserrat ExtraBold (karaoke), Anton (angka), Poppins ExtraBold (kartu + CTA). |

### (b) Klip podcast / talking-head — split bagi dua + B-roll + kinetic typography

Contoh: klip wawancara/podcast yang dipotong jadi Shorts.

| Bagian | Teknik | Catatan |
|---|---|---|
| Layout dasar | Split bagi dua (pembicara tampil penuh) | Lihat `../clip-production/layouts.md` §3 — JANGAN pakai split gameplay/facecam untuk konten bicara. |
| Kata penting | B-roll cutaway (Ref 1) — peta, foto, grafik, orang | B-roll menggantikan talking head selagi audio jalan terus. |
| Pernyataan kunci | Kinetic typography (Ref 2) + blur-untuk-fokus | Kata raksasa di atas pembicara yang di-blur. |
| Frasa pendek | Pill caption (Ref 2) | 2–4 kata, hitam-putih, 1 detik. |
| Perbandingan | Split-screen / BEFORE-AFTER + label BESAR | Label "BEFORE"/"AFTER" sans bold putih. |
| Background | Grid / putih bersih + rounded corner + soft shadow (Ref 4) | Jangan background ramai — fokus ke pembicara + teks. |

### (c) Klip musik / perform — keep live audio + overlay + hashtag

Contoh: campaign Whop Clip Ship (live performance, duet, music video).

| Bagian | Teknik | Catatan |
|---|---|---|
| Audio | **KEEP LIVE AUDIO** — jangan tutup dengan musik/SFX | SFX hanya 0,2 dtk di titik transisi, volume di bawah audio live. |
| Overlay | Kartu 3D miring / mockup UI / overlay grafik lingkaran | Jangan menutupi wajah performer atau on-screen text wajib. |
| Teks | Caption kata-per-kata, posisi dinamis (Ref 4) | On-screen text WAJIB terbaca selama transisi (aturan campaign). |
| Warna | Color grading hangat di chorus / momen emosional | Jangan ubah warna kulit performer sampai aneh. |
| Takeover | Takeover tekstur HANYA di intro/outro, bukan di tengah perform | Tengah perform = performer yang tampil, bukan efek. |
| Hashtag | Di deskripsi/caption posting, BUKAN di dalam video | Kecuali campaign secara eksplisit meminta hashtag di video. |

---

## 4. Checklist sebelum render

- [ ] Caption tidak ketutup judul/deskripsi/nama channel? (safe zone: sisi
      bawah caption min 350px dari bawah frame 1920; cek dengan screenshot HP.)
- [ ] Tiap 4 detik ada perubahan visual? (potongan / B-roll / teks / gerakan /
      grading — kalau tidak ada, tambahkan atau buang detik itu.)
- [ ] Maksimal 1 transisi per ~5 detik; 2–3 gaya saja per video?
- [ ] Setiap kata penting dapat visual? (B-roll / teks raksasa / grafik.)
- [ ] Audio sinkron? (kata yang diucapkan = visual yang tampil di saat yang sama.)
- [ ] On-screen text terbaca selama transisi? (tidak ketutup efek/blur/takeover.)
- [ ] Tidak ada watermark tambahan? (kecuali watermark brand sendiri: kecil,
      konsisten, di pojok yang sama — seperti Ref 3.)
- [ ] Verifikasi frame di tiap transisi + tiap perubahan caption? (frame
      sebelum, tengah, sesudah — tidak ada frame hitam/pecah/teks terpotong.)
- [ ] Kalau satu teknik terasa "norak" di review — buang, ganti hard cut.
      Hard cut yang tepat waktu selalu lebih baik daripada efek yang salah tempat.

---

## 5. Batasan + kejujuran — apa yang BISA dan TIDAK BISA

**BISA di Remotion (versi sederhana dari teknik di atas):**
- Semua teknik (a)–(n) dalam bentuk sederhana: freeze + scale (bukan
  rotoscope mask), tilt CSS 2.5D (bukan 3D camera), cutout PNG siap-pakai
  (bukan masking otomatis), mockup UI dari div, matchcut dari pemilihan
  momen (bukan motion tracking).
- Kinetic typography, pill caption, B-roll, overlay grafik, blur, grading,
  caption dinamis, sound design — semua bisa penuh di Remotion.

**TIDAK BISA 1:1 di Remotion (butuh After Effects / Premiere):**
- **Rotoscope penuh** — masking objek frame-by-frame dengan mask animasi.
  Di Remotion: pakai freeze + scale, atau PNG cutout siap-pakai (remove.bg /
  Photoshop / green screen + chromakey).
- **3D camera After Effects** — camera tracking, depth, parallax 3D asli.
  Di Remotion: tilt CSS 2.5D (`perspective` + `rotateX`/`rotateY`) — terlihat
  mirip dari jauh, tapi bukan 3D beneran.
- **Motion tracking objek** — grafik yang menempel mengikuti objek bergerak.
  Di Remotion: animasikan posisi grafik manual mengikuti perkiraan gerakan
  (keyframe kasar), atau pakai posisi tetap.
- **Matchcut yang sempurna** — butuh dua klip dengan gerakan yang
  benar-benar selaras. Kalau gerakannya tidak selaras, JANGAN dipaksakan:
  ganti dengan whip pan atau hard cut.

**BISA di ffmpeg, tapi lebih mudah di Remotion:**
- Mockup UI, kartu 3D + rounded corner + drop shadow, pill membulat,
  kinetic typography multi-font — semua ini butuh banyak filter + overlay
  PNG di ffmpeg, sementara di Remotion hanya div + CSS.

**Aturan praktis:** kalau satu efek butuh lebih dari 30 menit untuk dibuat di
ffmpeg, buat di Remotion. Kalau butuh rotoscope/motion tracking beneran,
kerjakan di After Effects — jangan memaksakan Remotion/ffmpeg.

---

## 6. Referensi

Teknik-teknik di skill ini dianalisis frame-by-frame dari 4 video tutorial
BEFORE/AFTER berikut (semua publik, semua kreator tutorial editing):

1. **Podcast edit — BEFORE/AFTER, grid background** (B-roll cutaway, label
   BEFORE/AFTER besar). https://youtube.com/shorts/V3XkiRzyIZI
2. **marksoy — Premiere Pro, kinetic typography** (kata raksasa
   "QUALITY / QUANTITY", pill caption, takeover matriks oranye, notifikasi
   hati, blur-untuk-fokus, grade hangat AFTER).
   https://youtube.com/shorts/LyAoEo4NnDc
3. **marksoy — Premiere + After Effects, 3D + font campuran** (kartu 3D
   miring, cutout + background ilustrasi, font sans + script, kata kunci
   merah, takeover tekstur koran, kartu teks minimal, watermark kecil).
   https://youtube.com/shorts/MoVlt-ptxIk
4. **Gaku Lange — "Recent Visual Editing Trends"** (3 tren: Freeze Frame
   Rotoscope, Grow Effect, Match Cut Split Screen; mockup UI iOS/YouTube/
   Pinterest; ikon lingkaran melayang; caption posisi dinamis; vinyl
   berputar). https://youtube.com/shorts/SmsNAtaLR9I

Kreator publik lain yang disebut sebagai CONTOH saja (bukan channel
pembaca): IShowSpeed (streamer viral), MrBeast (kreator challenge viral),
Windah Basudara (streamer gaming Indonesia), Nike (iklan matchcut).
