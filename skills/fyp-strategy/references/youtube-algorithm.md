# Algoritma YouTube Shorts — Sinyal, Diagnosis Stuck, Engagement

> Sintesis riset 12 Des 2026 (8 karyawan DeepSeek via Bansos, ditinjau
> kepala peneliti) di atas riset web 11 Des 2026
> (`docs/RESEARCH-SHORTS-VIEWS-2026-12.md` — sumber bukti terkuat;
> file ini adalah versi aturan produksinya). Karyawan DeepSeek tidak
> punya akses web: klaim mereka yang tidak cocok dengan riset 11 Des
> ditolak di sintesis dan tidak masuk file ini.
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri;
> `[dari-repo]` = klaim lama repo; `[perlu-verifikasi]` = belum bisa
> dipastikan. **Tidak ada ambang persen resmi dari YouTube** — angka
> viewed-vs-swiped/APV dari vendor adalah hipotesis uji, bukan aturan.

## 1. Sinyal yang dinilai (urutan bukti, bukan bobot resmi)

1. **Appeal** — penonton memilih menonton atau swipe pergi (Studio:
   `Shown in feed` vs `How many chose to view`). Keputusan swipe
   mayoritas <2 detik `[perlu-verifikasi]` (data vendor) — hook
   frame 1 adalah tuas terbesar yang kita kontrol.
2. **Engagement** — average view duration + average percentage viewed
   (APV). APV >100% (loop) berkorelasi kuat dengan distribusi luas;
   bukti internal: klip Karomah 25 rb+ views, APV 131,4%, +17 subs
   `[teruji]` (data operasi sendiri, 12 Des 2026).
3. **Satisfaction** — likes + survei pasca-tonton. Judul/hook yang
   menjanjikan hal yang tidak ada di klip merusak sinyal ini.
4. **Kecocokan topik ke seed audience** — watch/search history
   penonton; kata yang diucapkan + teks on-screen + judul membantu
   YouTube menemukan penonton uji yang tepat. Subscriber count bukan
   penentu: feed menilai klip, bukan channel.
5. **Engagement turunan** — shares > comments > likes (konsensus
   vendor, bukan urutan resmi). Save adalah sinyal niat kuat di
   platform lain; di YouTube tidak ada tombol save khusus Shorts
   selain playlist — jangan kejar "save rate" sebagai metrik.

**First-hour velocity bukan sinyal resmi.** Klip bagus dapat views
cepat DAN terus naik (korelasi), bukan views cepat yang menyebabkan
naik. Tidak ada taktik sah memanipulasinya selain hook + topik.

## 2. Mekanisme distribusi (seed audience, bergelombang)

- Tiap Short diuji ke kelompok kecil penonton yang mungkin suka;
  respons bagus → gelombang lebih besar, respons jelek → berhenti.
  Ukuran kelompok uji tidak dipublikasikan — klaim "100–500 views
  pertama" adalah folklore `[perlu-verifikasi]`.
- **Vonis di 48 jam vs median channel sendiri**, bukan 8 jam dan
  bukan angka absolut. Lonjakan telat hari 2–3 (kadang lebih) nyata
  di data agregat; klip datar di 8 jam belum tentu mati.
- Yang "menyelamatkan" bukan klip yang stuck, tapi klip BERIKUTNYA:
  opening berbeda, topik jelas, APV tinggi. Upload ulang file yang
  sama berisiko dianggap spam (pernyataan resmi Sherman) — buat
  versi baru dengan opening/hook berbeda.

## 3. Diagnosis klip stuck (<10 views) — cek Studio, bukan angka publik

Dua kegagalan berbeda, perbaikan berbeda:

| Gejala di Studio (Analytics → Content → Shorts) | Arti | Perbaikan klip berikutnya |
|---|---|---|
| `Shown in feed` sangat rendah | Hampir tidak diuji: topik kabur, pembatasan (klaim/restriksi), atau demosi re-upload 1 Okt 2026 | Perjelas topik (judul + kata diucapkan + teks layar), cek kolom Restrictions, tambah nilai komentar/cerita sendiri |
| `Shown in feed` wajar, `chose to view` rendah | Ditayangkan lalu di-swipe: opening gagal | Ganti frame 1 (aksi/reaksi/payoff), teks hook 4–7 kata tampil penuh di frame 1, perubahan visual ~1 dtk |
| Keduanya wajar, views terasa kecil | Mungkin beda metrik (headline views vs engaged views sejak Mar 2025) | Nilai dari engaged views + APV + chose-to-view |

Checklist sebelum menyalahkan algoritma: status Publik? Masuk tab
Shorts (bukan Videos)? Tidak ada klaim/restriksi? Setting Made for
Kids benar? Processing selesai?

**Cek demosi orisinalitas per channel:** bandingkan `Shown in feed`
median 10 klip terakhir vs 10 klip sebelumnya. Turun tajam tanpa
perubahan format = curigai demosi channel-level 1 Okt 2026;
perbaikannya mengubah format (komentar/cerita sendiri), bukan
menambah caption/narasi deskriptif — itu eksplisit tidak dihitung.

## 4. Engagement — yang dikerjakan, yang tidak

- **Komentar pertanyaan channel sendiri (unpinned, ~5 menit setelah
  tayang):** kosmetik untuk algoritma, berguna sebagai pemancing
  percakapan. Tidak ada bobot khusus komentar pemilik channel.
  Unpinned lebih natural untuk channel kecil; pinned sendirian
  terlihat seperti bot. Pertanyaan harus bervariasi per klip —
  template identik di semua video terlihat spam di mata penonton.
  Pola yang bekerja: pengalaman pribadi (produk), preferensi A/B
  (musik/perbandingan), relatable (emosi). Bukan "komen X".
- **Balas komentar penonton:** tidak terbukti menaikkan distribusi,
  tapi memperpanjang percakapan dan memberi ide klip berikut.
  Pola: akui + tambah + tanya balik. Balasan "makasih" menutup
  percakapan. Balas di hari yang sama (komentar hari itu juga).
- **Share:** dipancing oleh isi (momen langka, berguna, atau
  "ini kamu banget"), bukan ajakan "share ke teman". Ajakan
  eksplisit save/share/follow di dalam video = engagement bait,
  dilarang (lihat `metadata-playbook.md` §6).
- **Community tab:** prioritas rendah di bawah ~500 subs —
  jangkauannya nyaris nol. Jangan habiskan waktu produksi di sini.
- **Video reply ke komentar:** format sah dan bersih (atribusi
  otomatis) HANYA bila komentarnya nyata. Jangan mengarang
  komentar sendiri lalu membalasnya — terlihat palsu.

## 5. Strategi channel (operasi campaign berbayar per views)

- **1 video/channel/hari sudah di ceiling** untuk channel kecil;
  menambah volume menurunkan kualitas per klip. Aturan pemilik sama.
- **Banyak channel kecil vs konsolidasi:** riset 11 Des menyarankan
  konsolidasi 10→2–3 untuk sinyal; karyawan strategi 12 Des
  membantah untuk model dibayar-per-views: 10 channel = 10 slot
  submit/hari + distribusi risiko + brand berbeda tidak campur.
  **Keputusan ini milik pemilik repo** (lihat laporan sintesis) —
  sampai diputuskan, jangan ubah struktur channel dari skill ini.
  Yang disepakati dua riset: 1 klip = 1 channel, file identik ke
  banyak channel memecah sinyal + risiko reused-content; daur ulang
  hanya dengan edit benar-benar berbeda (hook, struktur, teks,
  pacing — minimal 3 dimensi berubah).
- **Konsistensi topik per channel** membantu pencocokan seed
  audience. Jangan campur kategori yang audiensnya bertabrakan
  (mis. produk kewanitaan + susu anak) di channel yang sama.
- **Jam upload:** efek kecil, bukti bertentangan (data Indonesia:
  11:00–14:00 WIB +6% vs panduan umum 19:00–22:00; YouTube: waktu
  tidak dioptimasi). Slot sore/malam yang ada dapat dipertahankan;
  uji slot tengah hari di SATU channel saja bila ingin data sendiri
  (desain eksperimen di `experiment-playbook.md`).
- **Hapus video stuck:** aturan pemilik — stuck >24 jam dan belum
  pernah submit dihapus; yang sudah submit/Pending/Approved tidak
  pernah dihapus. Catatan jujur: riset 11 Des menemukan menghapus
  membuang data retensi + klip yang dihapus tidak bisa naik telat,
  dan upload ulang file sama berisiko spam. Menghapus TANPA upload
  ulang file sama adalah jalan tengah yang dipakai operasi ini;
  penggantinya wajib edit berbeda nyata.

## 6. Eksperimen murah (data sendiri, variabel tunggal)

1. **Loop vs non-loop:** 5 klip dengan kalimat penutup menyambung
   pembuka vs 5 tanpa, kategori sama. Ukur APV + views 48 jam vs
   median channel.
2. **Hook deklaratif vs pertanyaan:** 5 vs 5, kategori sama. Ukur
   chose-to-view + APV 48 jam.
3. **Slot tengah hari:** 1 channel pindah 11:00–14:00 WIB selama
   2 minggu, channel lain tetap. Bandingkan chose-to-view 48 jam.
4. **Chunk caption musik:** baris penuh vs chunk 2–3 kata di
   campaign musik yang plateau. Ukur APV.

Semua eksperimen tunduk aturan pemilik (1/hari/channel, durasi
minimum campaign, submit di threshold) dan desain di
`experiment-playbook.md` (sampel minimum, median, bukan rata-rata).

## 7. Ditolak eksplisit

Bot views, engagement pods, beli likes/comments/subs, view-for-view
antar channel sendiri, thumbnail/frame menyesatkan, hook menjanjikan
momen yang tidak ada, keyword stuffing, hashtag wall. Selain
melanggar kebijakan YouTube, di skala channel kecil satu penalti
lebih mahal daripada seratus klip gagal.
