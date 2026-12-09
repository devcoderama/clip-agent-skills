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
> **STATUS KEJUJURAN (keputusan pemilik repo D12, 4 Des 2026):
> `[menunggu-review-penutur-asli]`** — 34 pola di bawah ini ditulis dalam
> bahasa Indonesia natural (bukan terjemahan kaku), TETAPI klaim
> "natural" itu BELUM BOLEH ditulis `[teruji]` sebelum ditinjau penutur
> asli (pemilik repo — review dijadwalkan besok, 5 Des 2026). Bila review
> menemukan pola yang terdengar kaku/asing, pola itu diperbaiki atau
> dihapus — jangan pakai pola yang ditandai review sebagai tidak natural.
> Koreksi jujur (UPGRADE-PLAN §1.2): kelemahan library v2 adalah JUMLAH
> (11 pola) + niche yang hilang — bukan bahasa. Dari 11 pola v2, 9 contoh
> SESUDAH sudah Indonesia natural penuh.
>
> Label fakta lain: `[teruji]` / `[dari-repo]` / `[perlu-verifikasi]`
> (lihat `../SKILL.md` §1).

## Jumlah pola per niche (total 34)

| Niche | Pola | Nomor |
|---|---|---|
| Streamer viral | 4 | 1A–1D |
| Challenge | 3 | 2A–2C |
| Gaming Indonesia | 4 | 3A–3D |
| Fakta listicle | 3 | 4A–4C |
| Musik / live | 3 | 5A–5C |
| Podcast / obrolan | 4 | 6A–6D |
| Edukasi / tutorial | 4 | 7A–7D |
| Review / unboxing | 4 | 8A–8D |
| Motivasi / cerita hidup | 3 | 9A–9C |
| Storytelling | 1 | 10A |
| Umum (lintas niche) | 1 | 11A |

## 11. Pola umum (lintas niche)

### 11A. Janji + masalah `[perlu-verifikasi]`

- **SEBELUM:** "Di video ini saya akan membahas sound design untuk video yang diedit AI."
- **SESUDAH (teks hook):** "CLAUDE UDAH JAGO / BIKIN MOTION GRAPHIC" — teks raksasa kapital tebal di detik 0–1, kata kunci ("MOTION GRAPHIC") diberi **highlight blok warna solid** (oranye) di atas teks — lalu langsung masalahnya di detik 1–2: "TAPI SFX-NYA JELEK". Tanpa intro.
- **Mengapa bekerja:** janji besar menghentikan scroll; masalah yang langsung menyusul memberi alasan untuk tinggal — penonton yang pernah merasakan masalah itu merasa "ini gue banget". Dua kalimat pendek = dua ide visual dalam 2 detik (ritme visual 1–3 detik, lihat `editing-advanced` §2). Contoh dari Reel @dikawbo, Des 2026.
- **Kapan TIDAK dipakai:** bila janji tidak dibayar di dalam klip (itu clickbait, bukan hook); bila masalahnya tidak dialami audiens target (mereka tidak merasa tersindir); bila campaign mewajibkan teks/judul tertentu di awal (brief campaign menang).
- **Cara ukur:** retention 3 detik; bila rendah, masalahnya biasanya terlalu umum (bukan masalah spesifik yang dikenali audiens) atau janjinya terlalu lemah.
- **Gaya teks:** highlight blok warna solid untuk kata kunci adalah varian dari teks kuning — lihat `editing-advanced/references/teknik-a.md` (varian highlight blok). Pakai untuk kata kunci saja, bukan seluruh kalimat.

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

### 1D. Chat meledak — reaksi penonton jadi hook

- **SEBELUM:** "Penonton di chat ramai sekali saat momen ini."
- **SESUDAH:** "Chat sampai nggak bisa dibaca — ini yang bikin heboh." —
  frame: detik 0 = chat yang meluncur cepat / emoji membanjir, lalu potong
  ke momen yang memicunya.
- **Mengapa bekerja:** bukti sosial instan — kalau ratusan orang bereaksi
  bersamaan, penonton baru mengira ada sesuatu yang layak ditonton
  `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila chat tidak terbaca di frame vertikal
  (teks kecil, menumpuk dengan caption); bila momennya sendiri datar dan
  chat hanya ramai karena hadiah/giveaway (bukan karena isi); bila chat
  berisi ujaran yang melanggar kebijakan (jangan tampilkan).
- **Cara ukur:** retention 3 detik + shares — bila penonton keluar setelah
  chat reda, momen pemicunya kurang kuat; ganti momen, bukan chat-nya.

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

### 2C. Tantangan harian — gagal di hari pertama

- **SEBELUM:** "Saya coba olahraga tiap hari selama 30 hari."
- **SESUDAH:** "Saya coba 30 hari tanpa gula. Hari pertama sudah gagal." —
  frame: detik 0 = momen gagalnya (bukan niatnya), lalu mundur ke awal
  tantangan.
- **Mengapa bekerja:** kegagalan di awal membalik ekspektasi video
  "sukses" — penonton tinggal untuk tahu apakah dia bangkit atau menyerah
  `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila "gagal"-nya direkayasa demi konten; bila
  tantangan tidak dilanjutkan (seri mati di episode 1 — lihat
  `references/series-playbook.md`: jangan buka seri yang tidak selesai).
- **Cara ukur:** konversi episode 1 → 2 (lihat series-playbook §3) +
  completion %; bila penonton tidak lanjut ke episode 2, cliffhanger-nya
  terlalu umum ("apa yang terjadi selanjutnya?").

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

### 3C. Tantangan dari penonton / chat

- **SEBELUM:** "Penonton menantang dia melakukan sesuatu di game."
- **SESUDAH:** "Chat nantangin dia pakai senjata paling jelek. Dia terima." —
  frame: detik 0 = tantangan tertulis (chat) + wajah streamer menerima.
- **Mengapa bekerja:** penonton merasa ikut menentukan isi — tantangan dari
  chat adalah taruhan yang dibuat penonton sendiri, jadi mereka tinggal
  untuk melihat hasilnya `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila tantangannya tidak terlihat di klip
  (penonton baru tidak tahu asal tantangannya); bila tantangan itu
  melanggar aturan game/platform (cheat, ujaran kebencian).
- **Cara ukur:** komentar — tantangan baru dari penonton di komentar =
  pola ini mengundang partisipasi; bila komentar sepi, tantangannya kurang
  menarik untuk ditiru.

### 3D. Nyaris menang — satu kesalahan kecil

- **SEBELUM:** "Dia kalah di detik terakhir pertandingan."
- **SESUDAH:** "Satu tombol salah — dan semuanya hilang." —
  frame: detik 0 = momen kesalahan itu (tangan / layar), lalu mundur
  sedetik ke situasi sebelum kesalahan.
- **Mengapa bekerja:** "nyaris" lebih menyakitkan daripada kalah telak —
  penonton yang pernah bermain langsung merasakan tegangnya
  `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila kesalahannya tidak kelihatan tanpa
  penjelasan (mis. keputusan strategi yang abstrak); bila klip butuh
  konteks pertandingan yang panjang.
- **Cara ukur:** rewatch/loop % + komentar "sakit banget" / "pernah
  ngalamin" — komentar yang berbagi pengalaman = hook mengena.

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

### 4C. Angka yang tidak masuk akal

- **SEBELUM:** "Benda ini sangat besar."
- **SESUDAH:** "Benda ini beratnya sama dengan 200 gajah." —
  frame: detik 0 = angka perbandingan tertulis besar + visual
  perbandingannya.
- **Mengapa bekerja:** angka yang dibanding-bandingkan dengan benda
  sehari-hari langsung terbayang besarnya — lebih kuat daripada angka
  mentah ("12.000 ton") yang tidak dirasakan `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila perbandingannya salah / tidak ada
  sumbernya (angka wajib benar — cek `sources.md`); bila perbandingannya
  lebih membingungkan daripada angkanya sendiri.
- **Cara ukur:** saves + komentar — penonton yang menyimpan atau
  mengoreksi angka di komentar menandakan angka itu "menempel"; koreksi
  yang benar = perbaiki angka + catat sumbernya.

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

### 5C. Lirik yang selama ini salah didengar

- **SEBELUM:** "Lirik lagu ini sering disalahartikan."
- **SESUDAH:** "Kamu nyanyiin lirik ini salah selama bertahun-tahun." —
  frame: detik 0 = lirik yang salah (teks besar) dicoret, diganti lirik
  yang benar + momen lagu itu dinyanyikan.
- **Mengapa bekerja:** penonton langsung mengecek ingatannya sendiri —
  "aku juga nyanyiin begitu?" — dan tinggal untuk pembuktiannya
  `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila lirik "benar"-nya tidak bisa dibuktikan
  (lirik resmi tidak tersedia / masih diperdebatkan); bila lagunya tidak
  cukup dikenal sehingga tidak ada yang "salah menyanyikan".
- **Cara ukur:** komentar — penonton yang menulis versi lirik mereka =
  hook mengena; bila komentar justru membuktikan lirikmu salah, perbaiki
  dan cantumkan sumber lirik resmi.

## 6. Podcast / obrolan (format bagi-dua, v4)

> Pola 6A–6D ditulis untuk format podcast dua orang (layout bagi-dua
> horizontal, v4 — lihat UPGRADE-PLAN D8). Hook harus datang dari UCAPAN
> tamu/pembawa acara, bukan dari narasi tambahan.

### 6A. Pernyataan tamu yang berlawanan dengan umum

- **SEBELUM:** "Di episode ini tamu bercerita tentang pengalamannya."
- **SESUDAH:** "Menurut dia, kerja keras itu bukan kuncinya. Ini kuncinya." —
  frame: detik 0 = wajah tamu saat mengucapkan kalimat itu, teks hook
  menampilkan kalimatnya kata per kata.
- **Mengapa bekerja:** pernyataan yang menentang nasihat umum membuat
  penonton berhenti — mereka ingin tahu alasan di baliknya
  `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila kalimat itu dipotong dari konteks sehingga
  artinya berubah (misquote — melanggar kejujuran isi); bila "kunci"
  yang dijanjikan ternyata tidak pernah dijelaskan di klip.
- **Cara ukur:** retention 3 detik + komentar yang setuju/menentang —
  perdebatan di komentar = hook bekerja; komentar "clickbait" = janji
  tidak dibayar.

### 6B. Kutipan paling tajam dulu

- **SEBELUM:** "Ada satu bagian menarik di podcast ini."
- **SESUDAH:** "'Saya dipecat hari itu juga.' — cerita selengkapnya." —
  frame: detik 0 = kutipan terkuat dari tamu (teks + wajah), baru setelah
  itu mundur ke awal cerita.
- **Mengapa bekerja:** satu kalimat yang berdiri sendiri lebih kuat
  daripada ringkasan — penonton tidak perlu tahu konteks untuk merasakan
  tarikannya `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila kutipan itu butuh konteks panjang untuk
  dipahami (mis. nama orang yang tidak dikenal penonton); bila kutipan
  dipotong sampai mengubah maksud pembicara.
- **Cara ukur:** completion % — pola ini hidup dari cerita lengkapnya;
  bila penonton keluar di tengah, ceritanya terlalu panjang untuk satu
  klip (potong jadi seri — lihat `references/series-playbook.md`).

### 6C. Pertanyaan pendengar yang dijawab tamu

- **SEBELUM:** "Banyak pendengar bertanya soal ini."
- **SESUDAH:** "Pertanyaan yang paling sering masuk: kenapa dia berhenti?" —
  frame: detik 0 = pertanyaan tertulis + wajah tamu yang siap menjawab.
- **Mengapa bekerja:** pertanyaan dari pendengar nyata adalah bukti ada
  yang peduli — penonton baru ikut penasaran karena "banyak yang nanya"
  `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila pertanyaan itu sebenarnya tidak pernah
  masuk (klaim palsu — jangan mengarang "banyak yang nanya"); bila
  jawaban tamu datar / tidak menjawab pertanyaan.
- **Cara ukur:** komentar — pertanyaan lanjutan dari penonton = pola ini
  membuka percakapan; jadikan pertanyaan itu bahan episode berikut.

### 6D. Cerita yang belum pernah diceritakan

- **SEBELUM:** "Tamu ini punya cerita menarik dari masa lalunya."
- **SESUDAH:** "Ini pertama kalinya dia cerita soal ini di depan umum." —
  frame: detik 0 = tamu menarik napas / jeda sebelum bercerita, teks hook
  menampilkan klaim "pertama kalinya".
- **Mengapa bekerja:** rasa eksklusif ("pertama kalinya") memberi alasan
  menonton sekarang, bukan nanti `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila klaim "pertama kalinya" tidak benar (dia
  sudah cerita di tempat lain); bila ceritanya ternyata biasa saja —
  klaim eksklusif + isi biasa = penonton merasa dijebak.
- **Cara ukur:** shares + saves — cerita eksklusif yang bekerja dibagikan;
  bila shares rendah, ceritanya kurang kuat untuk klaimnya.

## 7. Edukasi / tutorial

### 7A. Kesalahan umum yang dilakukan kebanyakan orang

- **SEBELUM:** "Cara yang benar memakai alat ini."
- **SESUDAH:** "Kebanyakan orang salah pakai ini. Kamu juga?" —
  frame: detik 0 = kesalahan itu ditunjukkan (visual), bukan dijelaskan.
- **Mengapa bekerja:** penonton langsung mengecek diri sendiri — "aku
  juga begitu?" — dan tinggal untuk jawaban benarnya
  `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila "kesalahan umum"-nya sebenarnya jarang
  terjadi (klaim palsu); bila cara benarnya butuh penjelasan panjang
  yang tidak muat satu klip (potong jadi seri).
- **Cara ukur:** saves — tutorial yang bekerja disimpan untuk dipakai
  nanti; bila saves rendah tapi retention tinggi, penonton hanya
  penasaran, bukan butuh tutorialnya.

### 7B. Langkah pertama yang dilewati semua orang

- **SEBELUM:** "Tutorial ini menjelaskan langkah-langkahnya."
- **SESUDAH:** "Langkah 1 ini yang dilewati semua orang — makanya gagal." —
  frame: detik 0 = hasil gagal (akibat melewati langkah 1), lalu tunjukkan
  langkah 1 yang benar.
- **Mengapa bekerja:** memberi tahu penonton ADA langkah yang mereka lewati
  menciptakan rasa "aku harus tahu ini" — lebih kuat daripada sekadar
  "ini caranya" `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila langkah 1 itu sebenarnya tidak sepenting
  yang diklaim; bila tutorialnya hanya 1 langkah (tidak ada yang
  dilewati).
- **Cara ukur:** completion % + saves — penonton yang menonton sampai
  akhir dan menyimpan = tutorialnya dipakai; bila completion rendah,
  langkah-langkah tengah terlalu panjang (potong dead air).

### 7C. Analogi sehari-hari

- **SEBELUM:** "Konsep ini sulit dijelaskan."
- **SESUDAH:** "Bayangkan otakmu itu seperti dapur kosan." —
  frame: detik 0 = analogi tertulis + visual dapur (bukan definisi).
- **Mengapa bekerja:** analogi mengubah konsep abstrak jadi benda yang
  sudah dikenal — penonton langsung "oh, begitu" dan tinggal untuk
  kelanjutannya `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila analoginya tidak akurat dan menyesatkan
  (analogi yang salah lebih buruk daripada tidak ada analogi); bila
  analoginya lebih panjang daripada penjelasannya sendiri.
- **Cara ukur:** komentar — penonton yang mengulang analogi dengan kata
  sendiri = mereka paham; bila komentar justru membetulkan analogi,
  perbaiki dan akui koreksinya.

### 7D. Tebak dulu sebelum jawabannya muncul

- **SEBELUM:** "Jawaban soal ini adalah..."
- **SESUDAH:** "Coba tebak dulu — jawabannya 5 detik lagi." —
  frame: detik 0 = soal tertulis besar + jeda 2–3 detik untuk menebak,
  jawaban muncul setelahnya.
- **Mengapa bekerja:** menebak membuat penonton BERPARTISIPASI, bukan
  sekadar menonton — mereka tinggal untuk mengecek tebakannya
  `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila soalnya terlalu sulit (penonton menyerah)
  atau terlalu mudah (tidak ada tantangan); bila jawaban tidak muncul
  dalam 5 detik (janji "5 detik lagi" harus ditepati).
- **Cara ukur:** komentar yang berisi tebakan = pola bekerja; bila
  komentar sepi, soalnya kurang mengundang untuk ditebak.

## 8. Review / unboxing

### 8A. Jangan beli sebelum lihat ini

- **SEBELUM:** "Review produk ini secara lengkap."
- **SESUDAH:** "Jangan beli ini sebelum lihat 1 menit ini." —
  frame: detik 0 = produk + satu kekurangan/kelebihan paling menentukan.
- **Mengapa bekerja:** penonton yang sedang mempertimbangkan beli langsung
  merasa klip ini menghemat uang mereka — alasan menonton yang konkret
  `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila "1 menit ini" tidak berisi info yang
  benar-benar menentukan keputusan beli (janji kosong); bila review-nya
  berbayar dan tidak diungkapkan (wajib ungkap — lihat kebijakan platform
  + `../../references/policies.md` §5).
- **Cara ukur:** saves + komentar pertanyaan beli ("worth it nggak?") —
  pertanyaan beli = penonton menganggap review-mu bisa dipercaya.

### 8B. Satu kekurangan yang tidak ada di iklan

- **SEBELUM:** "Produk ini punya kelebihan dan kekurangan."
- **SESUDAH:** "Iklannya nggak nunjukin bagian ini. Ini masalahnya." —
  frame: detik 0 = kekurangan itu ditunjukkan langsung (bukan diceritakan).
- **Mengapa bekerja:** kekurangan yang disembunyikan iklan adalah info
  yang tidak bisa didapat di tempat lain — itu nilai review-mu
  `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila kekurangan itu sebenarnya cacat unit
  review-mu saja (bukan cacat produk) — sebutkan itu; bila kekurangan
  dibesar-besarkan demi drama (tidak jujur).
- **Cara ukur:** komentar — penonton yang berterima kasih / berbagi
  pengalaman sama = review dipercaya; bila komentar menuduh "dibayar
  kompetitor", cek lagi nada dan bukti di klip.

### 8C. Harga vs isi — bandingkan langsung

- **SEBELUM:** "Produk ini harganya sekian."
- **SESUDAH:** "Rp50 ribu vs Rp500 ribu — bedanya di mana?" —
  frame: detik 0 = kedua produk berdampingan + harga tertulis.
- **Mengapa bekerja:** perbandingan harga adalah pertanyaan yang sudah ada
  di kepala penonton — klip tinggal menjawabnya `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila perbandingannya tidak adil (produk beda
  kelas / beda fungsi); bila harga yang ditulis sudah tidak berlaku
  (cek harga saat posting, bukan saat syuting).
- **Cara ukur:** completion % + saves — penonton yang menonton sampai
  putusan akhir dan menyimpan = perbandingannya dipakai untuk memutuskan.

### 8D. Setelah 30 hari pakai

- **SEBELUM:** "Saya sudah mencoba produk ini."
- **SESUDAH:** "Setelah 30 hari pakai ini, hasilnya..." —
  frame: detik 0 = kondisi produk / hasil setelah 30 hari (bukan unboxing).
- **Mengapa bekerja:** "30 hari pakai" adalah bukti pengalaman nyata —
  lebih dipercaya daripada kesan pertama `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila produk belum benar-benar dipakai 30 hari
  (klaim palsu); bila "hasilnya" ternyata tidak ada perubahan apa pun
  (jangan paksakan kesimpulan).
- **Cara ukur:** komentar pertanyaan lanjutan ("awet nggak setelah 3
  bulan?") = penonton percaya pengalamanmu; jadikan bahan klip lanjutan.

## 9. Motivasi / cerita hidup

### 9A. Dulu saya juga tidak bisa

- **SEBELUM:** "Saya akan berbagi tips sukses."
- **SESUDAH:** "Dulu saya juga nggak bisa. Sampai saya coba ini." —
  frame: detik 0 = kondisi dulu (foto/video lama) vs sekarang.
- **Mengapa bekerja:** pengakuan "dulu saya juga" meruntuhkan jarak —
  penonton merasa pembicaranya pernah di posisi mereka
  `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila cerita "dulu"-nya tidak benar / dilebih-
  lebihkan; bila "coba ini"-nya ternyata produk berbayar yang tidak
  diungkapkan.
- **Cara ukur:** shares + komentar berbagi cerita — penonton yang ikut
  bercerita = hook mengena secara emosional.

### 9B. Satu kebiasaan kecil

- **SEBELUM:** "Kebiasaan ini mengubah hidup saya."
- **SESUDAH:** "Satu kebiasaan 5 menit ini mengubah pagi saya." —
  frame: detik 0 = kebiasaan itu dilakukan (visual), bukan dijelaskan.
- **Mengapa bekerja:** "satu" + "5 menit" membuat perubahan terasa
  MUNGKIN — penonton tidak merasa disuruh mengubah hidupnya sekaligus
  `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila kebiasaan itu diklaim mengubah hidup tapi
  buktinya hanya perasaan (jangan klaim hasil yang tidak terukur);
  bila "5 menit" sebenarnya butuh 1 jam (angka harus jujur).
- **Cara ukur:** saves — kebiasaan yang bekerja disimpan untuk dicoba;
  bila saves rendah, kebiasaannya kurang konkret untuk ditiru.

### 9C. Berhenti lakukan ini

- **SEBELUM:** "Tips untuk menjadi lebih baik."
- **SESUDAH:** "Berhenti lakukan ini kalau mau progres." —
  frame: detik 0 = kebiasaan buruk itu ditunjukkan + teks larangan.
- **Mengapa bekerja:** larangan langsung lebih tajam daripada nasihat —
  penonton berhenti scroll untuk tahu APA yang harus dihentikan
  `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila yang dilarang itu sebenarnya tidak
  berbahaya / hanya opini tanpa dasar (jangan melarang demi drama);
  bila larangan dipakai di semua klip (menjadi template repetitif —
  lihat `references/series-playbook.md` §4 soal batas aman format).
- **Cara ukur:** komentar setuju/menentang — perdebatan = hook tajam;
  bila komentar sepi, larangannya kurang relevan dengan penonton.

## 10. Storytelling

### 10A. Hari itu semuanya berubah

- **SEBELUM:** "Saya akan menceritakan pengalaman saya."
- **SESUDAH:** "Hari itu, semuanya berubah." —
  frame: detik 0 = momen perubahan itu (visual) + kalimat pendek, lalu
  mundur ke "sebelumnya".
- **Mengapa bekerja:** satu kalimat + satu gambar yang tidak dijelaskan
  membuat penonton harus tinggal untuk tahu APA yang berubah
  `[perlu-verifikasi]`.
- **Kapan TIDAK dipakai:** bila "perubahan"-nya ternyata kecil / biasa
  saja (janji terlalu besar untuk isinya); bila cerita butuh konteks
  2 menit sebelum momennya dipahami (cari momen lain atau potong jadi
  seri).
- **Cara ukur:** completion % — storytelling hidup dari akhir cerita;
  bila penonton keluar di tengah, tengah cerita terlalu panjang (potong
  dead air, percepat beat).

---

## Cara memakai library ini

1. Pilih tipe konten → pilih 1 pola yang janji-nya BENAR-BENAR ada di momen.
2. Nilai teks hook dengan `../scripts/score_hook.py` (checklist + 3 varian
   A/B) sebelum render — skor <60 = tulis ulang.
3. Tulis 3 varian teks hook dari pola yang sama (ubah kata pembuka / sudut
   pandang / urutan visual — bukan tiga pola berbeda).
4. Uji varian sebagai eksperimen variabel tunggal (`../SKILL.md` §5.4),
   nilai dari retention 3 detik (median, ≥5 klip per varian).
5. Pola yang menang di satu kanal belum tentu menang di kanal lain —
   jangan pindahkan hasil antar kanal tanpa uji ulang.
6. **Batas orisinalitas (RESEARCH §1.3):** jangan pakai pola yang sama
   dengan kata-kata yang sama di semua klip — template repetitif tanpa
   variasi substansi per video berisiko dinilai "inauthentic" (YouTube,
   15 Jul 2025) / FYF-ineligible (TikTok, CG 24 Sep 2026) / tidak
   direkomendasikan (IG, 30 Apr 2026). Variasikan hook, pacing, dan sudut
   pandang tiap klip — lihat `references/series-playbook.md` §4.
