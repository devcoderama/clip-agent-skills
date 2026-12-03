# Hook Library — Pola Hook per Tipe Konten

> Detail dari `fyp-strategy/SKILL.md` §5.1. BUKAN template kosong: tiap pola
> berisi contoh SEBELUM/SESUDAH (teks hook generik — ganti dengan kata-kata
> momen yang sebenarnya), alasan mengapa bekerja, kapan TIDAK dipakai, dan
> cara mengukurnya.
>
> Aturan umum semua pola: hook ≤3 detik, momen terkuat dulu, terbaca tanpa
> suara, dan janji hook HARUS dibayar di dalam klip (bukan clickbait).
> **Cara ukur (semua pola):** retention 3 detik pertama — % penonton yang
> masih menonton setelah detik ke-3. Bandingkan median antar varian di
> `clip-performance-loop`, sampel minimum ≥5 klip per varian
> (lihat `../SKILL.md` §5.4). `[perlu-verifikasi]` — ambang "bagus" per kanal
> belum ditetapkan dari data sendiri.
>
> Label fakta: `[teruji]` / `[dari-repo]` / `[perlu-verifikasi]`
> (lihat `../SKILL.md` §1).

## 1. Streamer viral (reaksi / kejutan)

### 1A. Reaksi mentah dulu, konteks belakangan

- **SEBELUM:** "Hari ini streamer itu main game baru dan ada momen lucu."
- **SESUDAH (teks hook):** "[TERIAKAN] DIA BARU SAJA MELAKUKAN ITU?!" —
  frame: wajah streamer kaget di detik 0, konteks (game apa, kenapa kaget)
  baru dijelaskan di detik 3–5.
- **Mengapa bekerja:** emosi puncak adalah sinyal paling cepat dibaca
  penonton — wajah kaget + suara keras menghentikan scroll sebelum otak
  sempat bertanya "ini video apa" `[dari-repo]` (prinsip cold open).
- **Kapan TIDAK dipakai:** bila reaksi tanpa konteks membingungkan sampai
  penonton tidak tahu apa yang terjadi setelah 5 detik; bila reaksi itu
  direkayasa/dibuat-buat (melanggar kejujuran isi); bila campaign
  mewajibkan teks/judul tertentu di awal (brief campaign menang).
- **Cara ukur:** retention 3 detik; bila rendah, masalahnya biasanya
  konteks datang terlalu lambat — geser penjelasan ke detik 2–3, jangan
  ganti reaksinya.

### 1B. Klaim mustahil + bukti langsung

- **SEBELUM:** "Streamer ini mencoba trik yang sulit di game itu."
- **SESUDAH:** "Dia bilang ini mustahil. Sepuluh detik kemudian…" —
  frame: detik 0 menunjukkan hasil triknya (berhasil), lalu klip mundur
  ke prosesnya.
- **Mengapa bekerja:** kontradiksi (mustahil → terjadi) menciptakan open
  loop: penonton tinggal untuk melihat BAGAIMANA itu terjadi
  `[dari-repo]` (prinsip open loop → payoff).
- **Kapan TIDAK dipakai:** bila "mustahil" itu bohong (trik itu sebenarnya
  mudah / sudah sering dilakukan) — itu klaim palsu; bila hasil triknya
  tidak terlihat jelas di detik 0 (penonton tidak percaya janjinya).
- **Cara ukur:** retention 3 detik + completion % — pola ini hidup dari
  payoff; bila completion rendah, payoff datang terlalu lambat atau
  prosesnya membosankan (potong dead air di tengah).

### 1C. Pertanyaan yang hanya bisa dijawab klip ini

- **SEBELUM:** "Apa yang terjadi kalau streamer ini bertemu pemain pro?"
- **SESUDAH:** "Apa jadinya kalau pemula ini melawan pemain pro?" —
  frame: kedua pemain berdampingan, taruhan/konsekuensi tertulis 5 kata.
- **Mengapa bekerja:** pertanyaan spesifik + taruhan yang jelas memberi
  alasan menonton sampai akhir; penonton yang tidak peduli jawabannya
  tersaring di detik 0 (itu bagus — penonton yang tinggal adalah penonton
  yang tepat) `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila pertanyaan terlalu umum ("apa yang
  terjadi hari ini?"); bila jawabannya sudah ditebak semua orang di detik
  pertama; bila pertanyaan menjanjikan jawaban yang tidak ada di klip.
- **Cara ukur:** retention 3 detik + komentar: komentar yang menjawab
  pertanyaan = sinyal hook bekerja; komentar "nggak jelas" = hook gagal.

## 2. Challenge (tantangan / taruhan)

### 2A. Taruhan di detik 0

- **SEBELUM:** "Dia mencoba tantangan bertahan 100 hari."
- **SESUDAH:** "Gagal sekali = kehilangan semuanya. Hari pertama…" —
  frame: hadiah/konsekuensi terlihat (angka, hadiah, atau apa yang
  dipertaruhkan) sebelum proses dimulai.
- **Mengapa bekerja:** taruhan mengubah tontonan pasif menjadi "apakah dia
  berhasil?" — penonton bertahan untuk hasil, bukan untuk proses
  `[dari-repo]` (prinsip taruhan jelas, dari rumus naskah remotion-shorts).
- **Kapan TIDAK dipakai:** bila taruhannya tidak nyata / dibuat-buat
  (klaim palsu — dilarang, lihat `../../references/policies.md` §5); bila
  tantangan tidak punya momen gagal yang jelas (tidak ada ketegangan).
- **Cara ukur:** completion % — pola taruhan diukur dari berapa banyak
  yang bertahan sampai hasil diumumkan; bila completion rendah, hasil
  diumumkan terlalu lambat.

### 2B. Hitung mundur / progres terlihat

- **SEBELUM:** "Dia membangun sesuatu selama 30 hari."
- **SESUDAH:** "Hari 1 dari 30 — dan ini sudah salah." —
  frame: progres (hari ke-x / persen selesai) tertulis besar di layar.
- **Mengapa bekerja:** angka progres memberi penonton peta: mereka tahu
  seberapa jauh cerita berjalan dan kapan payoff datang; kegagalan dini
  ("sudah salah") menambah ketegangan `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila progres tidak terlihat di video (angka
  tidak cocok dengan yang ditampilkan); bila klip hanya 1 momen, bukan
  rangkaian hari (pakai pola 2A saja).
- **Cara ukur:** avg watch time — penonton yang melihat progres cenderung
  menonton lebih lama; bandingkan klip dengan vs tanpa indikator progres.

## 3. Gaming Indonesia (gaya streamer lokal)

### 3A. Momen gagal yang lucu

- **SEBELUM:** "Dia main game horor dan ketakutan."
- **SESUDAH:** "Dia sok berani… 3 detik kemudian teriak." —
  frame: detik 0 = wajah percaya diri, detik 1–3 = momen gagal/ketakutannya.
- **Mengapa bekerja:** kontras (sok berani → gagal) adalah punchline yang
  tidak butuh konteks panjang; penonton Indonesia mengenali gaya
  bercanda seperti ini dari streamer lokal `[dari-repo]` (pola klip
  gaming Indonesia di repo).
- **Kapan TIDAK dipakai:** bila "gagal"-nya dibuat-buat / akting yang
  terlihat palsu; bila momennya menyinggung orang lain (ejekan ke pemain
  lain, bukan ke diri sendiri); bila bahasa di klip kasar berlebihan
  sampai melanggar kebijakan platform.
- **Cara ukur:** retention 3 detik + shares — klip lucu yang bekerja
  dibagikan; bila shares rendah tapi retention tinggi, lucunya hanya
  untuk yang sudah kenal streamernya (kurang berdiri sendiri).

### 3B. Plot twist gameplay

- **SEBELUM:** "Dia hampir menang di pertandingan ini."
- **SESUDAH:** "Dia pikir sudah menang. Musuhnya belum menyerang." —
  frame: detik 0 = momen "kemenangan" palsu, lalu keadaan berbalik.
- **Mengapa bekerja:** penonton yang mengira tahu akhirnya dikagetkan —
  pembalikan adalah pattern interrupt alami yang tidak butuh efek
  `[dari-repo]`.
- **Kapan TIDAK dipakai:** bila pembalikannya tidak terlihat jelas tanpa
  penjelasan panjang; bila momennya butuh konteks 1 menit untuk dipahami
  (momen tidak berdiri sendiri — cari momen lain).
- **Cara ukur:** rewatch/loop % — penonton yang kaget cenderung menonton
  ulang momen pembalikannya; bila loop rendah, pembalikannya kurang jelas.

## 4. Fakta listicle (Fakta Unik / Remotion)

### 4A. Fakta yang berlawanan dengan intuisi

- **SEBELUM:** "Tahukah kamu fakta menarik tentang hewan ini?"
- **SESUDAH:** "Kamu kira hewan ini lemah. Ternyata dia…" —
  frame: gambar hewan/benda + teks hook 3–5 kata, narasi langsung ke fakta.
- **Mengapa bekerja:** kontradiksi dengan pengetahuan penonton menciptakan
  rasa penasaran instan — otak ingin menyelesaikan ketidaksesuaian itu
  `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila "fakta"-nya tidak benar / tidak ada
  sumbernya (wajib `sources.md` per video — lihat remotion-shorts);
  bila faktanya sebenarnya sudah umum diketahui (tidak ada kejutan).
- **Cara ukur:** retention 3 detik + saves — fakta yang mengejutkan
  disimpan orang; bila saves rendah, faktanya kurang mengejutkan atau
  payoff-nya lemah.

### 4B. Daftar bernomor + payoff di akhir

- **SEBELUM:** "5 fakta menarik tentang luar angkasa."
- **SESUDAH:** "5 fakta luar angkasa. Nomor 3 paling gila." —
  frame: nomor 1 muncul cepat, tiap fakta = scene dengan gambar yang
  benar-benar berbeda.
- **Mengapa bekerja:** nomor memberi struktur (penonton tahu ada 5 dan
  tahu posisinya) dan janji "nomor 3" menahan mereka sampai tengah klip
  `[dari-repo]` (prinsip open loop; aturan "ganti scene = ganti gambar").
- **Kapan TIDAK dipakai:** bila "nomor 3 paling gila" bohong (nomor 3
  biasa saja) — itu judul menyesatkan; bila daftar sebenarnya hanya 2–3
  fakta yang kuat (jangan dipaksa jadi 5 dengan fakta lemah — potong
  daftarnya).
- **Cara ukur:** avg watch time + completion % — bila penonton berhenti
  di nomor 2, nomor 2 terlalu lama atau nomor 3 tidak cukup kuat.

## 5. Musik / live (campaign Clip Ship)

### 5A. Momen vokal / musikal puncak dulu

- **SEBELUM:** "Penampilan live lagu ini sangat bagus."
- **SESUDAH:** "[nada tinggi / chorus] — langsung dari panggung." —
  frame: detik 0 = nada tertinggi / momen paling emosional lagu, bukan
  intro musik atau tepuk tangan pembuka.
- **Mengapa bekerja:** musik dinilai dalam 1–2 detik pertama — nada puncak
  adalah "momen terkuat" untuk konten musik, sama seperti reaksi untuk
  konten streamer `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila campaign mewajibkan audio live UTUH dari
  awal tanpa pemotongan (brief campaign menang — cek
  `../whop-clip-ship/campaign-rules.md` dulu); bila momen puncak ada di
  tengah lagu dan memotong ke sana merusak konteks penampilan.
- **Cara ukur:** retention 3 detik + completion % — klip musik yang
  bekerja ditonton sampai akhir lagu/segmen; bila penonton keluar di
  detik 3–5, momen puncaknya bukan yang mereka kira.

### 5B. Konteks panggung + reaksi penonton

- **SEBELUM:** "Penonton sangat menikmati penampilan ini."
- **SESUDAH:** "Satu ruangan ikut menyanyi — ini momennya." —
  frame: detik 0 = kerumunan penonton bernyanyi / bersorak, lalu potong
  ke panggung.
- **Mengapa bekerja:** bukti sosial visual (banyak orang merasakan hal
  yang sama) memberi alasan emosional untuk tinggal, terutama untuk lagu
  yang belum dikenal penonton `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila reaksi penonton tidak terlihat/jelas di
  footage; bila footage penonton menutupi teks wajib campaign atau
  melanggar aturan campaign (cek brief).
- **Cara ukur:** shares + komentar — klip dengan bukti sosial yang bekerja
  dibagikan ("kamu harus lihat ini"); bila shares rendah, konteksnya
  kurang kuat.

---

## Cara memakai library ini

1. Pilih tipe konten → pilih 1 pola yang janji-nya BENAR-BENAR ada di momen.
2. Tulis 3 varian teks hook dari pola yang sama (ubah kata pembuka / sudut
   pandang / urutan visual — bukan tiga pola berbeda).
3. Uji varian sebagai eksperimen variabel tunggal (`../SKILL.md` §5.4),
   nilai dari retention 3 detik (median, ≥5 klip per varian).
4. Pola yang menang di satu kanal belum tentu menang di kanal lain —
   jangan pindahkan hasil antar kanal tanpa uji ulang.
