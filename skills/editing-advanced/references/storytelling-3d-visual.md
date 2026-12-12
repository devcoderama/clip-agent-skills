# Storytelling 3D — Teknik Visual (7.1–7.4)

> Dipecah dari `storytelling-3d.md` (12 Des 2026, file induk kepanjangan).
> Isi tidak diubah; nomor § sama seperti di file induk.

## 7.1 Animasi 3D low-poly + dunia konsisten

**APA:** Semua visual adalah render 3D gaya low-poly/stylized — SATU karakter
utama, SATU palet warna (tanah oranye/cokelat, hutan hijau, langit biru),
SATU gaya visual di seluruh video. Terasa seperti satu serial, bukan kumpulan
klip acak.

**KAPAN:** Video storytelling/serial — kalau penonton sudah kenal dunianya,
mereka kembali untuk episode berikutnya. Dunia yang konsisten = identitas
channel.

**Kapan TIDAK dipakai:** Video listicle yang tiap faktanya butuh foto
berbeda — dunia konsisten justru menghambat (tiap fakta boleh beda gambar,
asal beda beneran).

**CONTOH:** Ref 5 — karakter pria yang sama di semua shot; tanah oranye yang
sama; hutan hijau yang sama; tentara + anjing dengan gaya yang sama.

**Adaptasi (Remotion/ffmpeg):** Render 3D low-poly beneran butuh Blender —
di luar Remotion. Yang BISA di Remotion: (a) pakai SATU set aset visual yang
konsisten (karakter PNG yang sama, palet warna yang sama, background yang
sama) di semua scene satu serial; (b) render visual 3D-nya di Blender, lalu
rakit + beri caption + transisi di Remotion/ffmpeg. Jangan campur gaya
(foto realistis + ilustrasi + 3D) dalam satu video — pilih satu, konsisten.
[dari-repo]

**Biaya/efort:** Tinggi di awal (membangun set aset/dunia sekali), rendah
per episode sesudahnya. **Risiko visual:** dunia yang setengah konsisten
(2 gaya tercampur) terlihat seperti kesalahan, bukan gaya.

## 7.2 Cross-section / cutaway — potongan melintang

**APA:** Adegan bawah tanah ditampilkan dari SAMPING seperti sarang semut —
permukaan di atas, lorong + ruangan + jebakan + kolam di bawah, semua
terlihat SEKALIGUS dalam satu frame.

**KAPAN:** Saat harus menjelaskan struktur yang TERSEMBUNYI: bawah tanah,
dalam tubuh, dalam mesin, dalam bangunan. Satu gambar cross-section lebih
jelas daripada 10 kalimat.

**Kapan TIDAK dipakai:** Struktur yang sudah terlihat dari luar — potongan
melintang justru membingungkan penonton yang tidak membutuhkannya.

**CONTOH:** Ref 5 — lorong yang turun lalu naik (air terjebak di bawah,
ruangan tetap kering); belokan tajam (ledakan tertahan di tikungan); kolam
air di tengah lorong (gas tidak bisa lewat); lantai amruk + bambu runcing di
bawahnya; pipa bambu sampai ke permukaan — semua terlihat dalam potongan
melintang yang sama.

**Remotion:** bangun cross-section sebagai diagram SVG/CSS berlapis
(permukaan → tanah → lorong → ruangan), tiap lapisan elemen muncul per beat
(`isInRange` + fade/spring). Atau pakai foto/diagram potongan siap-pakai
sebagai `<Img>`. [dari-repo]

**ffmpeg:** overlay gambar/diagram cross-section siap-pakai; animasi
kemunculan elemen = overlay beberapa gambar di rentang waktu berbeda.

Status resep: [teruji] — perintah di bawah dijalankan 4 Des 2026 pada input
sintetis (testsrc 270x480, ffmpeg 8.1.2); overlay `between(t,4,12)` render
sukses.

```bash
ffmpeg -i base.mp4 -i cross-section.png -filter_complex "[1:v]scale=1080:1920[cs];[0:v][cs]overlay=0:0:enable='between(t,4,12)'[v]" -map "[v]" -c:a copy out.mp4
```

**Biaya/efort:** Sedang — diagram berlapis sekali buat, pakai ulang dengan
elemen yang muncul per beat. **Risiko visual:** diagram terlalu detail →
penonton tidak sempat membaca; sederhanakan sampai 3–5 elemen per frame.

**Versi yang berjalan:** ffmpeg 8.1.2 [teruji] (pola overlay, input
sintetis, 4 Des 2026). Remotion 4.0.548 [dari-repo].

## 7.3 Caption di TENGAH frame + komposisi ruang kosong

**APA:** Karaoke diletakkan di TENGAH vertikal frame, BUKAN di bawah. Visual
dikomposisi dengan RUANG KOSONG di tengah khusus untuk caption (mis. tanah
oranye polos di tengah, karakter di atas/bawah).

**KAPAN:** Video storytelling di mana visualnya "dirancang" (3D, ilustrasi,
diagram) — komposisi bisa diatur. Untuk video foto/talking-head yang
subjeknya memenuhi frame, tetap pakai caption posisi dinamis + safe zone
(`teknik-l.md`).

**Kapan TIDAK dipakai:** Video yang subjeknya memenuhi frame (talking head,
listicle foto) — tidak ada ruang kosong di tengah; pakai posisi dinamis.

**CONTOH:** Ref 5 — caption duduk di tanah oranye polos di tengah frame;
karakter menggali di atas, lorong di bawah; caption tidak menutupi apa pun.

**Pelajaran:** posisi caption bukan cuma soal "naik/turun" — tapi soal
KOMPOSISI. Rencanakan zona caption DULU saat mengomposisi scene, baru
tempatkan subjek di luar zona itu. Di Remotion: tentukan `CAPTION_ZONE`
(y tengah, mis. 800–1100) sebelum menata elemen visual lain. [dari-repo]

**Biaya/efort:** Rendah bila direncanakan sejak awal; tinggi bila
diperbaiki belakangan (harus mengomposisi ulang scene). **Risiko visual:**
ruang kosong yang terlalu besar → frame terasa kosong; terlalu kecil →
caption menutupi subjek.

## 7.4 Karaoke GANTI WARNA SAJA — tanpa blink, tanpa pop-in (konfirmasi)

**APA:** Kata aktif berwarna, kata lain putih, outline hitam, ALL CAPS,
2–3 kata per baris, rata tengah. TANPA blink, TANPA pop-in scale, TANPA
animasi apa pun pada kata — hanya warna yang berubah saat kata diucapkan.

**KAPAN:** Selalu. Ini aturan karaoke yang benar (lihat `teknik-l.md`).

**CONTOH:** Ref 5 — kata aktif: cyan "LUBANG", pink "TETAP"/"GAS"/"KECIL",
merah "DARI"/"CURIGA", hijau "ADA", kuning "DIMASUKI". Kata lain tetap
putih. Tidak ada kata yang membesar, berkedip, atau bergerak — hanya warna
yang berubah. Video ini MEMBUKTIKAN aturan tersebut: 51,5 detik penuh,
karaoke tetap terbaca dengan tenang.

**Remotion:** kata aktif = ganti `color` saja (dan warna boleh bersiklus
kuning→cyan→pink→lime). JANGAN pakai `transform: scale` / `opacity` pada kata
aktif. Perubahan warna instan (atau crossfade ≤50ms), bukan kedip.
[dari-repo]

**ffmpeg:** `subtitles` filter dengan `force_style` — warna kata aktif
tidak bisa di-ASS per kata tanpa karaoke tag (`{\1c&H00FFFF&}` per kata di
file .ass). Cara paling mudah: render caption sebagai ASS dengan tag warna
per kata, tanpa tag animasi (`\t`, `\move`, `\fad` di kata aktif).
[dari-repo]

**Biaya/efort:** Rendah — hanya ganti warna. **Risiko visual:** karaoke
berkedip (pop-in scale + ganti warna bersamaan) bikin mata sakit dan
membingungkan — hapus kedipnya (temuan review lapangan, lihat
`../SKILL.md` §8.1).
