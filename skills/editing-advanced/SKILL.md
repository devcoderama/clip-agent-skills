# Editing Lanjutan — Teknik Visual Short-Form

Katalog teknik editing visual tingkat lanjut untuk Shorts / Reels — yang bikin
video terasa "AI-edited" (padat, halus, susah di-skip). Teknik-teknik di sini
diambil dari analisis frame-by-frame 5 video referensi (lihat §6 Referensi):
4 tutorial BEFORE/AFTER — edit podcast (grid background), marksoy (Premiere
Pro + After Effects), dan Gaku Lange ("Recent Visual Editing Trends") — plus
1 storytelling 3D (WarStoriesID, "Markas Bawah Tanah", lihat §7–§8).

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
   (teknik (n) + (o) + `transitions.md` §SFX). Transisi tanpa suara terasa
   "kering" — dan SFX harus di SETIAP transisi, bukan hanya beberapa.
   Selain SFX transisi, tiap momen kunci dapat SFX yang maknanya cocok
   dengan momennya (teknik (p)) — bunyi error untuk momen salah/seram,
   pop untuk angka besar, ding untuk notifikasi.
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

**Alternatif: caption tengah + komposisi ruang kosong (Ref 5).** Caption
tidak harus di bawah — Ref 5 (WarStoriesID) meletakkan karaoke di TENGAH
vertikal frame. Kuncinya bukan "naik/turun", tapi KOMPOSISI: visual sengaja
dibuat dengan RUANG KOSONG di tengah (mis. tanah oranye polos), karakter di
atas/bawah, dan caption duduk di ruang kosong itu. Kalau memakai cara ini,
rencanakan zona caption DULU saat mengomposisi scene (foto atau 3D), baru
tempatkan subjek di luar zona itu. Caption tengah cocok untuk video
storytelling (lihat §7) — untuk listicle yang subjeknya memenuhi frame,
tetap pakai posisi dinamis + safe zone di bawah.

**ATURAN KARAOKE — kata aktif HANYA berubah warna.** Tanpa blink, tanpa
pop-in scale, tanpa animasi apa pun pada kata. Bukti Ref 5: kata aktif
berwarna (cyan "LUBANG", pink "TETAP"/"GAS"/"KECIL", merah "DARI"/"CURIGA",
hijau "ADA", kuning "DIMASUKI"), kata lain putih, outline hitam, ALL CAPS,
2–3 kata per baris, rata tengah — hanya warna yang berubah saat kata
diucapkan. Review lapangan mengonfirmasi: karaoke yang BERKEDIP saat ganti
warna (pop-in scale + ganti warna bersamaan) bikin mata sakit dan
membingungkan — hapus kedipnya, cukup ganti warna. Warna aktif boleh
bersiklus (kuning→cyan→pink→lime), tapi perubahannya harus instan/halus,
bukan kedip.

**Aturan posisi FINAL (Shorts, frame 1080x1920) — zona "tangan":**
- **Tepi bawah caption y≈1500–1560 (~360–420px dari bawah frame).** Ini
  zona tengah-bawah frame — di bawah wajah/dada subjek, di atas judul
  Shorts. Tiga syarat: (a) tidak menutupi wajah/badan subjek (wajah
  umumnya di 2/3 atas frame); (b) tidak menyentuh overlay judul/deskripsi
  Shorts (mulai ~y1620 — jaga jarak ≥~50px); (c) tidak lebih tinggi dari
  y1450 (terlalu tinggi = menutupi gambar lagi).
- Kalau aksi sedang di bawah (tangan/objek di zona caption), pindahkan
  caption ke ATAS (y≈200–400) untuk segmen itu saja.
- Kalau memakai caption tengah (Ref 5), lihat alternatif di atas — zona
  tengah butuh komposisi ruang kosong, bukan sekadar posisi.

**Metode lingkaran hijau — cara tercepat mengunci posisi caption:**
jangan tebak-tebak "naik/turun berapa px" — minta reviewer (pemilik video)
menandai posisi yang dia mau LANGSUNG di screenshot HP (lingkaran/corak di
area yang diinginkan), lalu terjemahkan posisi screenshot ke koordinat
frame. Dua putaran revisi posisi (v3 hewan: caption terlalu bawah, ketutup
judul → dinaikkan ke maks y≈1400; Gen Z v1/v2: terlalu tinggi, menutupi
gambar) diselesaikan SATU screenshot: pemilik melingkari area tangan
wanita memegang HP di tengah-bawah frame — zona frame y≈1470–1720,
tengah ~y1600 — dan dari situlah aturan final di atas ditetapkan.
- Rumus: `frame_y = (screenshot_y - video_top) / video_height × 1920`
  (`video_top`/`video_height` = tepi atas + tinggi area video di
  screenshot, px screenshot).
- Contoh: screenshot HP 1080x2400, area video y=300–2220 (tinggi 1920px),
  lingkaran hijau y=1770–2020 → frame_y = (1770-300)/1920×1920 = 1470
  sampai (2020-300)/1920×1920 = 1720. (Angka contoh — ukur dari
  screenshot aslinya.)
- Setelah diterjemahkan, bulatkan ke aturan final (tepi bawah 1500–1560)
  dan verifikasi dari frame render (di bawah).

**Verifikasi posisi caption — ukur dari frame render, bukan perkiraan:**
ekstrak frame di tiap segmen, ukur tepi bawah teks caption (analisis
bright-pixel: baris piksel terang terakhir dari teks). **PASS: tepi bawah
1500–1600. FAIL: >1620 (menyentuh judul) atau <1450 (terlalu tinggi,
menutupi gambar).** Uji juga dengan screenshot HP: buka video di aplikasi
Shorts, cek apakah caption ketutup judul/deskripsi.

**Remotion:** posisi caption digerakkan konfigurasi per segmen — mis.
`CAPTION_POS = { hook: { top: 1330 }, fact1: { top: 1350 }, fact2: { top: 300 }, cta: { top: 1330 } }`
(`top` = posisi atas container caption, px, frame 1080x1920. Nilai default
1330–1380 menempatkan tepi bawah caption 2 baris di y≈1500–1560 = zona
final. `fact2: top 300` = pengecualian saat aksi di bawah — caption pindah
ke atas untuk segmen itu saja. Jangan pernah set `top` > 1450 — tepi bawah
caption akan menyentuh judul Shorts.)

**ffmpeg:** posisi subtitle per segmen = render segmen terpisah dengan
MarginV berbeda, lalu rangkai dengan `xfade` (filter `subtitles` tidak bisa
ganti MarginV di tengah jalan). Caption atas: `Alignment=8` + MarginV=200.
Caption zona final: `Alignment=2` + MarginV yang menempatkan tepi bawah
di y≈1500–1560 — mulai dari MarginV=350, lalu UKUR dari frame render dan
sesuaikan sampai masuk rentang PASS (1500–1600). Ingat quirk libass:
FontSize DAN MarginV diskalakan ~6,67x di video 1920p (FontSize=13 itu
BENAR; lihat `../clip-production/SKILL.md` §3.2).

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

### (o) SFX transisi — sound effect di SETIAP ganti scene

**APA:** Setiap ganti scene/transisi diberi sound effect yang cocok dengan
jenis transisinya. Bukan hiasan — SFX adalah yang membuat potongan cepat
terasa "mulus" dan disengaja, bukan kasar. Review pemilik mengonfirmasi:
"setiap ganti transisi di kasih sound efek lebih bagus tuh" — dan skor
video naik setelah SFX ditambahkan (lihat §9).

**KAPAN:** Di SETIAP transisi — bukan hanya beberapa. Kalau ada 8 scene,
ada 7 transisi, berarti ada 7 SFX. Transisi tanpa suara terasa "kering"
(prinsip §1.6).

**Tabel pemetaan (satu jenis SFX per jenis transisi, konsisten di seluruh
video):**

| Transisi | SFX | Durasi | Catatan |
|---|---|---|---|
| Whip pan / slide | Whoosh (desis naik) | ~0,5 dtk | Paling umum — pakai di mayoritas transisi. |
| Punch / circle / iris | Pop (letup pendek) | ~0,12 dtk | Tajam, tepat di titik potong. |
| Blur crossfade | Swoosh (desis lembut, panjang) | ~0,8 dtk | Lebih halus dari whoosh — cocok untuk transisi lembut. |
| Dip / fade ke hitam | Thump lembut (dengung rendah) | ~0,25 dtk | Jangan pakai whoosh di fade — terlalu keras untuk momen tenang. |
| Sebelum punchline | Riser (nada naik) | ~0,6 dtk | Membangun ketegangan 0,6 dtk sebelum punchline. |
| Di punchline | Hit / thump | ~0,25 dtk | Titik impak — bareng dengan flash/angka besar. |

**Volume — subtil, di bawah narasi:** SFX mempertegas transisi, BUKAN
menutupi narasi. Target: SFX ~-18 sampai -12 dB DI BAWAH level narasi.
Di ffmpeg: `volume=0.2–0.3` per SFX (di contoh mixing di bawah). Di
Remotion: `volume={0.25–0.35}`. Kalau SFX terdengar lebih keras dari
narasi, turunkan — bukan naikkan narasi.

**Sumber SFX:**
1. **Pixabay sound effects** (pixabay.com/sound-effects) — gratis, tanpa
   login, link CDN langsung — download via curl. Cari "whoosh", "pop",
   "swoosh", "thump", "riser".
2. **Freesound** (freesound.org) — gratis, pakai link file langsung.
3. **Fallback: sintesis dengan ffmpeg** — kalau tidak ada file SFX, buat
   sendiri (perintah di bawah sudah diuji — semuanya me-render dengan
   benar). Kualitasnya cukup untuk transisi; kalau mau whoosh dengan
   sweep frekuensi beneran, pakai file SFX asli (filter `bandpass` /
   `lowpass` ffmpeg TIDAK menerima sweep frekuensi — `t` bukan variabel
   yang valid di opsi `f`).

```bash
# whoosh — noise + bandpass tetap + fade masuk/keluar (0,5 dtk)
ffmpeg -y -f lavfi -i "anoisesrc=color=white:duration=0.5" -af "bandpass=f=1200:width_type=h:width=300,afade=t=in:st=0:d=0.08,afade=t=out:st=0.3:d=0.2,volume=0.4" whoosh.wav
# pop — burst sine pendek + fade keluar cepat (0,12 dtk)
ffmpeg -y -f lavfi -i "sine=frequency=700:duration=0.12" -af "afade=t=out:st=0.04:d=0.08,volume=0.5" pop.wav
# swoosh — noise + bandpass rendah, lebih panjang + lembut (0,8 dtk)
ffmpeg -y -f lavfi -i "anoisesrc=color=white:duration=0.8" -af "bandpass=f=900:width_type=h:width=400,afade=t=in:st=0:d=0.2,afade=t=out:st=0.5:d=0.3,volume=0.3" swoosh.wav
# thump — sine rendah 120 Hz + fade (0,25 dtk)
ffmpeg -y -f lavfi -i "sine=frequency=120:duration=0.25" -af "afade=t=in:st=0:d=0.02,afade=t=out:st=0.12:d=0.13,volume=0.6" thump.wav
# riser — chirp naik (frekuensi 300 Hz → ~2700 Hz) via aevalsrc (0,6 dtk)
ffmpeg -y -f lavfi -i "aevalsrc=sin(2*PI*(300*t+2000*t*t)):s=48000:d=0.6" -af "afade=t=in:st=0:d=0.1,afade=t=out:st=0.35:d=0.25,volume=0.35" riser.wav
```

**Mencampur — post-render, TANPA re-render video:** SFX dicampur ke video
yang SUDAH jadi (narasi + gambar sudah final) dengan `adelay` (menempatkan
tiap SFX di timestamp batas scene) + `amix` + `loudnorm`. Kalau SFX
salah/tidak pas, cukup ulangi mixing ini (detik) — tidak perlu re-render
video (menit). Contoh: transisi di t=5,0 / 12,3 / 20,1 dtk.
```bash
ffmpeg -y -i video-narasi.mp4 -i whoosh.wav -i pop.wav -i swoosh.wav -filter_complex "[1:a]adelay=5000|5000,volume=0.25[w1];[2:a]adelay=12300|12300,volume=0.25[p1];[3:a]adelay=20100|20100,volume=0.25[w2];[0:a][w1][p1][w2]amix=inputs=4:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac out.mp4
```
- `adelay` dalam milidetik, satu nilai per channel dipisah `|` (stereo →
  `5000|5000`, mono → `5000`). ffmpeg menangani beda sample rate /
  mono-stereo otomatis.
- `-c:v copy` = video TIDAK di-encode ulang (cepat, tanpa penurunan
  kualitas). `loudnorm` menormalkan hasil akhir dan mencegah clipping.
- **Verifikasi (sudah diuji):** `silencedetect` pada hasil mixing
  membuktikan SFX tepat di timestamp (suara hanya di 5,0 / 12,3 / 20,1
  dtk, hening di antaranya); `volumedetect` max_volume -10,2 dB = tidak
  ada clipping. Cek yang sama di video sendiri: `volumedetect`
  max_volume harus < 0 dB, dan narasi harus tetap jelas di semua titik.

**Aturan:**
- SFX di SETIAP transisi (bukan hanya beberapa). Satu jenis SFX per jenis
  transisi — jangan acak (whip selalu whoosh, punch selalu pop).
- Jangan pakai SFX yang sama dua kali berturut-turut untuk transisi yang
  berbeda jenis — penonton merasakan pengulangan.
- Untuk campaign Whop (audio live): SFX boleh, ASALKAN audio live tidak
  ditutupi (sama seperti teknik (n)).

**Remotion:** BISA pakai `<Audio>` seperti teknik (n) — tapi LEBIH BAIK
campur di ffmpeg setelah render (lihat di atas). Kalau SFX sudah final
sebelum render dan tidak akan diubah, `<Audio>` di Remotion boleh dipakai.

---

### (p) SFX yang sesuai konten (matched SFX) — bunyi yang maknanya cocok dengan momen

**APA:** SFX yang dipilih karena MAKNANYA cocok dengan teks/animasi yang
sedang tampil di layar — bukan sekadar bunyi transisi. SFX memperkuat
emosi/makna momen itu. Contoh nyata (review pemilik, video Gen Z v3):
saat tengkorak 💀 raksasa muncul dengan efek glitch di scene "EMOJI KETAWA
GEN Z", kasih sound kayak **sound error** (bunyi error komputer / sting
horor) — bunyi yang "salah" untuk momen yang "salah". Pemilik: "tambahin
sound efek kayak sound error kalo ada teks atau animasi kayak gitu dengan
sound yang sesuai pasti mantap" — dan skor naik 78 → jalan ke 80 (lihat
§9). Ini BUKAN SFX transisi — transisi adalah bunyi pindah scene (teknik
(o)); ini adalah bunyi ISI momen.

**KAPAN:** Di momen kunci saja — kemunculan elemen besar, punchline,
perubahan emosi. JANGAN di setiap kata (nanti jadi berisik dan SFX
kehilangan makna).

**Tabel pemetaan momen → SFX (contoh nyata dari video Gen Z + umum):**

| Momen di layar | SFX | Durasi | Catatan |
|---|---|---|---|
| 💀 tengkorak / glitch / momen seram | Error sting (dua nada) / sting horor pendek | ~0,3 dtk | Contoh Gen Z F2: tengkorak muncul → error sound. |
| "BOOMER!" (ejekan) | Error buzz / record scratch / "bruh" (komedi) | ~0,3 dtk | Nada "salah" = ejekan terasa. |
| Angka besar muncul ("70%") | Pop / cash register / ding | ~0,15 dtk | Angka harus "berbunyi" saat muncul. |
| "2X" / kecepatan | Fast-forward whoosh / chipmunk | ~0,5 dtk | Bunyi ngebut = rasa ngebut. |
| Notifikasi HP / 📞 telepon | Notification ding / ringtone pendek | ~0,3 dtk | Bunyi yang penonton kenal dari HP sendiri. |
| ❤️ +999 / like | Heart pop / sparkle | ~0,2 dtk | Ringan, manis — jangan thump berat. |
| Teks kunci muncul (pill) | Pop lembut / typewriter tick | ~0,1 dtk | Satu tick per pill, bukan per kata. |
| Momen "salah" / plot twist | Record scratch / trombone sedih (womp) | ~0,25–0,6 dtk | Scratch = "tunggu dulu"; womp = "gagal". |

**Volume — sama subtilnya dengan SFX transisi:** ~-18 sampai -12 dB di
bawah narasi. SFX momen memperkuat, BUKAN menutupi narasi.

**Sumber SFX:**
1. **Freesound** (freesound.org) — cari "error", "horror sting",
   "record scratch", "cash register", "notification". Pakai link file
   langsung.
2. **Pixabay sound effects** (pixabay.com/sound-effects) — gratis, tanpa
   login. Catatan: Pixabay pernah DIBLOKIR Cloudflare 403 dari VM (saat
   mengerjakan Gen Z v3) — kalau 403, pakai Freesound atau sintesis.
3. **Fallback: sintesis dengan ffmpeg** — perintah di bawah sudah DIUJI
   sampai me-render. Kualitasnya cukup untuk momen singkat; kalau mau
   bunyi yang lebih kaya (mis. error Windows asli), pakai file SFX asli.

```bash
# error sound — dua nada sine berurutan: 660 Hz (0,15 dtk) lalu 520 Hz (0,15 dtk), total 0,3 dtk
ffmpeg -y -f lavfi -i "sine=frequency=660:duration=0.15" -f lavfi -i "sine=frequency=520:duration=0.15" -filter_complex "[0:a]volume=0.5[a1];[1:a]adelay=150|150,volume=0.5[a2];[a1][a2]amix=inputs=2:normalize=0,afade=t=out:st=0.2:d=0.1" error.wav
# pop — burst sine 700 Hz + fade keluar cepat (0,12 dtk) — sama seperti teknik (o)
ffmpeg -y -f lavfi -i "sine=frequency=700:duration=0.12" -af "afade=t=out:st=0.04:d=0.08,volume=0.5" pop.wav
# record scratch — noise burst pendek 0,25 dtk, bandpass tinggi + fade cepat
ffmpeg -y -f lavfi -i "anoisesrc=color=white:duration=0.25" -af "bandpass=f=2500:width_type=h:width=800,afade=t=in:st=0:d=0.02,afade=t=out:st=0.15:d=0.1,volume=0.5" scratch.wav
```

**Mencampur — sama seperti teknik (o), bedanya timestamp:** SFX dicampur
post-render dengan `adelay` + `amix` + `loudnorm`. Bedanya: timestamp
SFX momen didapat dari **konstanta timing komponen (saat elemen muncul)**,
BUKAN dari batas scene. Contoh: error sound di t=2,0 dtk (tengkorak
muncul), scratch di t=3,5 dtk.
```bash
ffmpeg -y -i video-narasi.mp4 -i error.wav -i scratch.wav -filter_complex "[1:a]adelay=2000|2000,volume=0.25[e1];[2:a]adelay=3500|3500,volume=0.25[s1];[0:a][e1][s1]amix=inputs=3:normalize=0,loudnorm=I=-16:TP=-1.5:LRA=11[a]" -map 0:v -map "[a]" -c:v copy -c:a aac out.mp4
```
- **Verifikasi (sudah diuji):** `silencedetect` pada mix uji (base hening)
  membuktikan penempatan TEPAT — bunyi hanya di 2,00–2,30 dtk (error,
  0,3 dtk) dan 3,50–3,75 dtk (scratch, 0,25 dtk), hening di antaranya.
  Dengan narasi hadir, `volumedetect` max_volume -9,2 dB = tidak ada
  clipping. Cek yang sama di video sendiri: max_volume harus < 0 dB,
  narasi tetap jelas.
- **Catatan jujur:** pada mix uji ber-base hening, `loudnorm` menaikkan
  max_volume sampai -0,0 dB (artefak normalisasi atas file yang hampir
  hening) — ukur clipping SELALU pada mix final dengan narasi, bukan
  pada mix uji hening.

**Aturan:**
- Satu momen = satu SFX. Jangan ditumpuk (error + pop bersamaan = berisik).
- Timing PERSIS saat visual muncul (frame yang sama) — SFX yang telat
  0,2 detik terasa salah.
- SFX harus cocok EMOSI momennya. SFX yang salah (mis. whoosh untuk momen
  sedih, ding untuk momen seram) LEBIH BURUK daripada tidak ada SFX.
- Jangan pakai SFX di SETIAP kata — hanya di momen kunci (kemunculan
  elemen besar, punchline, perubahan emosi). Kalau semua berbunyi, tidak
  ada yang menonjol.
- Bedakan dari SFX transisi (o): (o) = bunyi PINDAH scene, (p) = bunyi ISI
  momen. Keduanya boleh ada di video yang sama — SFX transisi di batas
  scene, SFX momen di dalam scene.
- Untuk campaign Whop (audio live): SFX momen boleh, ASALKAN audio live
  tidak ditutupi (sama seperti teknik (n) + (o)).

**Remotion:** BISA pakai `<Audio>` seperti teknik (n) — tapi LEBIH BAIK
campur di ffmpeg setelah render (lihat di atas). Timestamp momen sudah
pasti dari konstanta timing komponen, jadi mixing ffmpeg-nya langsung.

---

## 3. Resep kombinasi per jenis video

Jangan pakai katalog di atas satu per satu secara acak — pakai resep ini.
Setiap resep memakai 2–3 teknik saja, konsisten dari awal sampai akhir.
Untuk video STORYTELLING (bukan listicle) — struktur problem → solusi +
format 3D — lihat §7–§8, bukan resep di bawah ini.

### (a) Fakta listicle — hook + 3 fakta + CTA

Contoh: Shorts narasi "3 Sifat..." / "3 Hewan..." (fakta unik, gaya Gen Z).

| Bagian | Teknik | Catatan |
|---|---|---|
| Hook (0–5 dtk) | Kinetic typography kata kunci + zoom punch-in + flash di beat | Kata kunci hook HARUS raksasa; flash tepat di kata terakhir hook. |
| Kartu intro per fakta | Pill caption + kartu 3D miring ringan (atau slide masuk) | 0,7 detik; nama fakta + emoji; font Poppins ExtraBold. |
| Isi fakta | B-roll cutaway per kata penting + caption posisi dinamis (safe zone!) | Ganti gambar tiap scene (aturan: ganti scene = ganti gambar). |
| Angka besar | Kinetic typography (Anton) + grow effect (scale masuk) + flash | "70%", "400 TAHUN", "2X" — angka harus jadi momen. SFX yang sesuai momen (teknik (p)): pop / cash register / ding tepat saat angka muncul. |
| Transisi antar fakta | Whip pan/slide + blur (1 gaya saja, konsisten) | SFX di SETIAP transisi (teknik (o)): whoosh untuk whip, pop untuk punch — volume subtil. |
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

- [ ] Caption tidak ketutup judul/deskripsi/nama channel? (zona final: tepi
      bawah caption y≈1500–1560; ukur dari frame render — PASS 1500–1600,
      FAIL >1620 atau <1450; cek juga dengan screenshot HP.)
- [ ] Tiap 4 detik ada perubahan visual? (potongan / B-roll / teks / gerakan /
      grading — kalau tidak ada, tambahkan atau buang detik itu.)
- [ ] Maksimal 1 transisi per ~5 detik; 2–3 gaya saja per video?
- [ ] Setiap kata penting dapat visual? (B-roll / teks raksasa / grafik.)
- [ ] Audio sinkron? (kata yang diucapkan = visual yang tampil di saat yang sama.)
- [ ] SFX di SETIAP transisi? (teknik (o): satu jenis SFX per jenis transisi,
      volume subtil, tidak ada clipping — cek `volumedetect` max_volume < 0 dB,
      narasi tetap jelas.)
- [ ] SFX momen kunci ada + timing tepat? (teknik (p): satu momen = satu
      SFX, tepat di frame kemunculan elemen, emosinya cocok — error untuk
      momen salah/seram, pop untuk angka besar; tidak ada SFX di tiap kata.)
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
- Semua teknik (a)–(o) dalam bentuk sederhana: freeze + scale (bukan
  rotoscope mask), tilt CSS 2.5D (bukan 3D camera), cutout PNG siap-pakai
  (bukan masking otomatis), mockup UI dari div, matchcut dari pemilihan
  momen (bukan motion tracking).
- Cross-section / potongan melintang (§7): bukan 3D beneran — buat sebagai
  diagram SVG/CSS berlapis (permukaan, tanah, lorong) dengan elemen yang
  muncul per beat; atau pakai foto/diagram potongan siap-pakai. Progressive
  reveal (§7): zoom-out dengan `interpolate` scale di frame akhir.
- Kinetic typography, pill caption, B-roll, overlay grafik, blur, grading,
  caption dinamis, sound design — semua bisa penuh di Remotion.
- SFX transisi (teknik (o)) + SFX yang sesuai momen (teknik (p)): BISA di
  Remotion (`<Audio>`, lihat teknik (n)), tapi LEBIH BAIK dicampur di
  ffmpeg SETELAH render — kalau SFX salah/tidak pas, cukup ulangi mixing
  ffmpeg (detik) tanpa re-render video (menit). Perintah mixing lengkap
  di teknik (o) + (p).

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

Teknik-teknik di skill ini dianalisis frame-by-frame dari 5 video referensi
berikut (4 tutorial BEFORE/AFTER + 1 storytelling 3D, semua publik):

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
5. **WarStoriesID — "Markas Bawah Tanah"** (storytelling 3D low-poly, 51,5
   dtk: dunia konsisten satu karakter + satu palet; cross-section potongan
   melintang; caption di TENGAH frame + komposisi ruang kosong; karaoke
   ganti warna saja tanpa blink/pop-in; struktur problem → solusi →
   eskalasi; progressive reveal zoom-out di akhir; teks minimal hanya
   karaoke; satu shot per ide). Detail lengkap di §7–§8.
   https://youtube.com/shorts/OUWMR938jVs

Kreator publik lain yang disebut sebagai CONTOH saja (bukan channel
pembaca): IShowSpeed (streamer viral), MrBeast (kreator challenge viral),
Windah Basudara (streamer gaming Indonesia), Nike (iklan matchcut).

---

## 7. Format Storytelling 3D (referensi: WarStoriesID "Markas Bawah Tanah")

Video 51,5 detik, Bahasa Indonesia, tentang membangun markas bawah tanah
yang tidak bisa dimasuki tentara. Ceritanya: menggali lubang → banjir →
lorong naik-turun → granat → belokan tajam → gas beracun → kolam air →
penyusup → jebakan bambu runcing → kehabisan udara → pipa bambu → anjing
pelacak → mandi sabun musuh → pintu masuk dari bawah sungai → markas terus
membesar. https://youtube.com/shorts/OUWMR938jVs

Delapan teknik yang terbukti dari video ini (analisis 8 frame: 02, 09, 16,
25, 31, 38, 45, 50):

### 7.1 Animasi 3D low-poly + dunia konsisten

**APA:** Semua visual adalah render 3D gaya low-poly/stylized — SATU karakter
utama, SATU palet warna (tanah oranye/cokelat, hutan hijau, langit biru),
SATU gaya visual di seluruh video. Terasa seperti satu serial, bukan kumpulan
klip acak.

**KAPAN:** Video storytelling/serial — kalau penonton sudah kenal dunianya,
mereka kembali untuk episode berikutnya. Dunia yang konsisten = identitas
channel.

**CONTOH:** Ref 5 — karakter pria yang sama di semua shot; tanah oranye yang
sama; hutan hijau yang sama; tentara + anjing dengan gaya yang sama.

**Adaptasi (Remotion/ffmpeg):** Render 3D low-poly beneran butuh Blender —
di luar Remotion. Yang BISA di Remotion: (a) pakai SATU set aset visual yang
konsisten (karakter PNG yang sama, palet warna yang sama, background yang
sama) di semua scene satu serial; (b) render visual 3D-nya di Blender, lalu
rakit + beri caption + transisi di Remotion/ffmpeg. Jangan campur gaya
(foto realistis + ilustrasi + 3D) dalam satu video — pilih satu, konsisten.

### 7.2 Cross-section / cutaway — potongan melintang

**APA:** Adegan bawah tanah ditampilkan dari SAMPING seperti sarang semut —
permukaan di atas, lorong + ruangan + jebakan + kolam di bawah, semua
terlihat SEKALIGUS dalam satu frame.

**KAPAN:** Saat harus menjelaskan struktur yang TERSEMBUNYI: bawah tanah,
dalam tubuh, dalam mesin, dalam bangunan. Satu gambar cross-section lebih
jelas daripada 10 kalimat.

**CONTOH:** Ref 5 — lorong yang turun lalu naik (air terjebak di bawah,
ruangan tetap kering); belokan tajam (ledakan tertahan di tikungan); kolam
air di tengah lorong (gas tidak bisa lewat); lantai amruk + bambu runcing di
bawahnya; pipa bambu sampai ke permukaan — semua terlihat dalam potongan
melintang yang sama.

**Remotion:** bangun cross-section sebagai diagram SVG/CSS berlapis
(permukaan → tanah → lorong → ruangan), tiap lapisan elemen muncul per beat
(`isInRange` + fade/spring). Atau pakai foto/diagram potongan siap-pakai
sebagai `<Img>`.

**ffmpeg:** overlay gambar/diagram cross-section siap-pakai; animasi
kemunculan elemen = overlay beberapa gambar di rentang waktu berbeda.
```bash
ffmpeg -i base.mp4 -i cross-section.png -filter_complex "[1:v]scale=1080:1920[cs];[0:v][cs]overlay=0:0:enable='between(t,4,12)'[v]" -map "[v]" -c:a copy out.mp4
```

### 7.3 Caption di TENGAH frame + komposisi ruang kosong

**APA:** Karaoke diletakkan di TENGAH vertikal frame, BUKAN di bawah. Visual
dikomposisi dengan RUANG KOSONG di tengah khusus untuk caption (mis. tanah
oranye polos di tengah, karakter di atas/bawah).

**KAPAN:** Video storytelling di mana visualnya "dirancang" (3D, ilustrasi,
diagram) — komposisi bisa diatur. Untuk video foto/talking-head yang
subjeknya memenuhi frame, tetap pakai caption posisi dinamis + safe zone
(teknik (l)).

**CONTOH:** Ref 5 — caption duduk di tanah oranye polos di tengah frame;
karakter menggali di atas, lorong di bawah; caption tidak menutupi apa pun.

**Pelajaran:** posisi caption bukan cuma soal "naik/turun" — tapi soal
KOMPOSISI. Rencanakan zona caption DULU saat mengomposisi scene, baru
tempatkan subjek di luar zona itu. Di Remotion: tentukan `CAPTION_ZONE`
(y tengah, mis. 800–1100) sebelum menata elemen visual lain.

### 7.4 Karaoke GANTI WARNA SAJA — tanpa blink, tanpa pop-in (konfirmasi)

**APA:** Kata aktif berwarna, kata lain putih, outline hitam, ALL CAPS,
2–3 kata per baris, rata tengah. TANPA blink, TANPA pop-in scale, TANPA
animasi apa pun pada kata — hanya warna yang berubah saat kata diucapkan.

**KAPAN:** Selalu. Ini aturan karaoke yang benar (lihat teknik (l)).

**CONTOH:** Ref 5 — kata aktif: cyan "LUBANG", pink "TETAP"/"GAS"/"KECIL",
merah "DARI"/"CURIGA", hijau "ADA", kuning "DIMASUKI". Kata lain tetap
putih. Tidak ada kata yang membesar, berkedip, atau bergerak — hanya warna
yang berubah. Video ini MEMBUKTIKAN aturan tersebut: 51,5 detik penuh,
karaoke tetap terbaca dengan tenang.

**Remotion:** kata aktif = ganti `color` saja (dan warna boleh bersiklus
kuning→cyan→pink→lime). JANGAN pakai `transform: scale` / `opacity` pada kata
aktif. Perubahan warna instan (atau crossfade ≤50ms), bukan kedip.

**ffmpeg:** `subtitles` filter dengan `force_style` — warna kata aktif
tidak bisa di-ASS per kata tanpa karaoke tag (`{\1c&H00FFFF&}` per kata di
file .ass). Cara paling mudah: render caption sebagai ASS dengan tag warna
per kata, tanpa tag animasi (`\t`, `\move`, `\fad` di kata aktif).

### 7.5 Struktur problem → solusi → eskalasi → payoff

**APA:** Setiap kalimat = satu masalah baru + satu solusi cerdik. Ritme ini
yang bikin penonton bertahan sampai akhir — selalu ada "lalu apa?".

**KAPAN:** Video storytelling apa pun (bukan hanya 3D). Resep lengkap di §8.

**CONTOH:** Ref 5 — banjir → lorong naik-turun; granat → belokan tajam; gas
→ kolam air; penyusup → jebakan bambu; kehabisan udara → pipa bambu; anjing
pelacak → sabun musuh. Setiap solusi memunculkan masalah BARU yang lebih
berat — eskalasi terus naik sampai payoff akhir.

### 7.6 Progressive reveal / zoom-out payoff

**APA:** Video membangun sesuatu sedikit demi sedikit (tiap shot hanya
menunjukkan satu bagian), lalu di AKHIR kamera menarik jauh dan menampilkan
SELURUH hasil sekaligus — payoff visual yang memuaskan.

**KAPAN:** Penutup video listicle/storytelling apa pun: setelah semua bagian
dijelaskan satu per satu, tunjukkan semuanya sekaligus.

**CONTOH:** Ref 5 — shot akhir menampilkan SELURUH markas sekaligus (ruangan
+ hemok + lentera + jebakan + pipa + hutan di atas) setelah 50 detik hanya
menunjukkan satu bagian per shot.

**Remotion:** zoom-out dengan `interpolate` scale (mis. 2→1) di 30–60 frame
terakhir, atau tampilkan wide shot final (gambar utuh) setelah rangkaian
close-up. **ffmpeg:** `zoompan` keluar (`z='max(1.2,2-0.5*on/30)'`).
```bash
ffmpeg -i wide.jpg -vf "zoompan=z='max(1,2-0.03*on)':d=90:s=1080x1920:fps=30" -c:v libx264 -t 3 out.mp4
```

### 7.7 Teks minimal di layar — visual yang membawa cerita

**APA:** HANYA karaoke — tanpa pill, tanpa badge, tanpa angka besar, tanpa
overlay lain. Visual 3D yang membawa cerita; teks hanya menuntun narasi.

**KAPAN:** Saat visualnya sudah kaya (3D, ilustrasi detail, adegan yang
"bercerita sendiri"). Jangan tutupi visual yang bagus dengan teks yang
tidak perlu.

**CONTOH:** Ref 5 — tidak ada satu pun pill/badge/angka besar di 51,5 detik.
Kontras dengan gaya marksoy (banyak overlay) — dua kutub yang sama-sama
valid. Pilih sesuai jenis video: visual kaya → teks minimal; visual
sederhana (foto, talking head) → teks boleh lebih kaya (pill, kinetic
typography, overlay).

### 7.8 Satu shot per ide — kamera mengikuti ide baru

**APA:** Setiap kalimat/ide mendapat shot BARU (ganti sudut kamera: close-up
menggali → cross-section lorong → permukaan + tentara → jebakan dari atas →
wide shot markas). Kamera bergerak (pan, zoom, cut) mengikuti ide baru —
tidak ada shot diam lebih dari ~3 detik.

**KAPAN:** Selalu — ini versi storytelling dari prinsip dasar §1 ("potong
tiap 1–2 detik"). Di storytelling, potongan mengikuti IDE, bukan hanya beat.

**CONTOH:** Ref 5 — 51,5 detik dengan belasan shot; tiap kalimat narasi =
sudut kamera baru. Tidak ada satu pun shot yang diam lebih dari ~3 detik.

**Remotion:** tiap ide = satu `<Sequence>`/scene dengan komposisi kamera
berbeda (zoom/pan/crop berbeda); jangan pakai satu gambar statis untuk dua
ide berturut-turut. **ffmpeg:** potong per ide, rangkai dengan hard cut /
whip / zoom (lihat `transitions.md`).

---

## 8. Resep: video storytelling "problem → solusi"

Pakai resep ini untuk video yang bercerita (bukan listicle). Struktur naskah
+ teknik dari §7 yang dipakai di tiap bagian.

| Bagian | Isi naskah | Teknik (§7) | Durasi |
|---|---|---|---|
| **Hook masalah (0–3 dtk)** | Nyatakan masalahnya LANGSUNG, orang kedua ("kamu"), present tense. Penonton harus tahu taruhannya dalam 3 detik. | 7.1 dunia konsisten (kenalkan dunia + karakter) + 7.4 karaoke warna saja | 0–3 dtk |
| **Solusi 1** | Solusi cerdik pertama untuk masalah hook. Satu kalimat = satu ide = satu shot. | 7.2 cross-section (tunjukkan cara kerjanya) + 7.8 satu shot per ide | ~5–8 dtk |
| **Eskalasi 1** | Masalah BARU yang lebih berat, muncul karena/dari solusi 1. | 7.8 ganti sudut kamera + 7.5 ritme problem→solusi | ~5–8 dtk |
| **Solusi 2 … N** | Ulangi 3–5 kali: solusi → eskalasi yang lebih berat. Tiap solusi harus lebih cerdik dari sebelumnya. | 7.2 cross-section per solusi + 7.3 caption tengah + 7.7 teks minimal | ~5–8 dtk per beat |
| **Reveal akhir / payoff** | Zoom-out: tunjukkan SELURUH hasil sekaligus. Satu kalimat penutup yang membingkai ulang seluruh cerita. | 7.6 progressive reveal (zoom-out) + 7.1 dunia konsisten (tampilkan dunia utuh) | ~5–8 dtk |
| **CTA (opsional, 2–3 dtk)** | Satu ajakan singkat (komen/subscribe) — jangan panjang, payoff sudah jadi penutup emosionalnya. | Pill CTA (teknik (b)) | 2–3 dtk |

**Aturan eskalasi:** setiap masalah baru HARUS lebih berat dari sebelumnya
(banjir < granat < gas < penyusup < kehabisan udara < anjing pelacak).
Eskalasi yang datar = penonton bosan; eskalasi yang naik = penonton
bertahan sampai payoff.

**Narasi:** orang kedua ("kamu") — penonton ADALAH protagonisnya. Present
tense, kalimat pendek, satu ide per kalimat. Contoh Ref 5: "Awalnya kamu
cuma menggali lubang untuk bersembunyi, tapi saat hujan deras, lubangmu
langsung banjir. Jadi kamu buat lorong yang turun lalu naik lagi."

**Kapan pakai format ini vs listicle:**

| | Storytelling problem → solusi (§8) | Listicle 3 fakta (§3a) |
|---|---|---|
| Topik | PROSES / cerita / "gimana cara X bekerja" / anekdot sejarah / "what if" | Kumpulan fakta/tips yang TIDAK berhubungan sebab-akibat |
| Struktur | Rantai sebab-akibat (solusi → masalah baru → solusi) | Fakta 1, 2, 3 — masing-masing berdiri sendiri |
| Dunia visual | SATU dunia konsisten (3D / ilustrasi / satu set foto se-gaya) | Foto boleh beda-beda per fakta (asal beda beneran) |
| Teks di layar | Minimal — hanya karaoke (§7.7) | Boleh kaya — pill, angka besar, kinetic typography |
| Penutup | Progressive reveal / zoom-out (§7.6) | CTA pill + pertanyaan ke penonton |
| Contoh | "Markas Bawah Tanah" (Ref 5) | "3 Sifat Gen Z..." / "3 Hewan..." |

**Hybrid (boleh):** tiap fakta di listicle bisa diceritakan sebagai mini
problem → solusi (fakta = masalah, penjelasan = solusi). Contoh: fakta
"Gen Z takut nelpon" → masalah: "ditelepon mendadak, langsung panik" →
solusi: "lebih milih chat". Struktur mini ini bikin fakta terasa seperti
cerita, bukan seperti daftar.

---

## 9. Catatan: loop review → skor naik (bukti)

Skor review pemilik untuk video fakta listicle (skala 0–100, dinilai dari
tontonan di HP):
- v3 hewan abadi: **70** — transisi + animasi bagus, subtitle terlalu
  bawah (ketutup judul).
- Gen Z v1: **75** (+5) — caption dinaikkan + transisi/animasi makin kaya,
  tapi caption terlalu tinggi (menutupi gambar) + karaoke berkedip.
- Gen Z v2: **77** (+2) — setelah feedback posisi caption (metode
  lingkaran hijau, teknik (l)) + SFX di tiap transisi (teknik (o)).
- Gen Z v3: **78** (+1) — caption duduk di zona lingkaran hijau
  (tepi bawah y≈1550–1561) + karaoke ganti warna saja (tanpa kedip) +
  font naik 62→70px + SFX transisi 8 momen. Jalan ke **80** = SFX yang
  sesuai konten (teknik (p)): bunyi error saat tengkorak 💀 muncul,
  pop saat angka besar, ding saat notifikasi — satu SFX per momen kunci,
  maknanya cocok.

Pelajaran: loop "review pemilik → perbaiki SATU masalah spesifik → skor
naik" bekerja. Setiap putaran hanya memperbaiki 1–2 hal yang ditunjuk
pemilik — bukan merombak semuanya. Catat skor tiap versi; kalau skor
berhenti naik, masalahnya bukan lagi di teknik, tapi di naskah/hook.
