# Metadata Playbook — Judul / Caption / Hashtag / Cover per Platform

> Detail dari `fyp-strategy/SKILL.md` §5.3. Aturan umum (janji judul = isi,
> caption kalimat pertama = hook, CTA ≤1 dan bukan engagement bait) ada di
> `../SKILL.md` — file ini hanya berisi perbedaan per platform.
>
> **Peringatan jujur:** sebagian besar praktik metadata di bawah ini
> `[perlu-verifikasi]` — platform tidak mempublikasikan panduan resmi
> terbaru untuk jumlah hashtag, penempatan, atau batas karakter, dan
> praktik yang beredar berubah cepat. Angka di sini adalah praktik lapangan
> yang umum dipakai, BUKAN aturan resmi. Uji sendiri sebagai eksperimen
> (`references/experiment-playbook.md`) dan perbarui file ini bila ada
> sumber resmi.
>
> **Yang RESMI (docs/RESEARCH-2026-12.md §2):** TikTok menyatakan video
> information — caption, suara, hashtag, efek, topik — adalah sinyal
> ranking bobot MENENGAH (di bawah user interactions, di atas device &
> account settings), dan follower count BUKAN faktor ranking langsung.
> YouTube Shorts diranking dari Appeal (dipilih vs di-swipe) →
> Engagement (average view duration, average percentage viewed) →
> Satisfaction (likes + survei). Instagram: sistem melihat watch time
> DAN percentage watched. Karena itu kata kunci + hashtag membantu
> DITEMUKAN, tapi tidak menjamin distribusi — retention yang memutuskan.
>
> Label fakta: `[teruji]` / `[dari-repo]` / `[perlu-verifikasi]`.

## 1. Aturan yang sama untuk semua platform

| Elemen | Aturan |
|---|---|
| Judul | 1 janji = isi klip; 1–2 kata kunci utama di awal; jangan keyword stuffing; jangan klaim jaminan distribusi/viral |
| Caption | Kalimat pertama = hook tertulis; info penting di awal; hashtag + tautan di akhir |
| Kata kunci (SEO) | Pakai kata yang benar-benar diucapkan/ditampilkan di klip (topik, nama, momen) — bukan kata populer tak berhubungan. Kata kunci utama di AWAL judul (Shorts) / kalimat pertama caption (TikTok/Reels). Pakai frasa yang benar-benar dicari orang — cek autocomplete pencarian TikTok + Google Trends (lihat `references/trend-research.md` §1) |
| Cover | Frame momen puncak; teks cover ≤5 kata; kontras tinggi; di dalam safe zone cross-post x120–888, y288–1248 `[dari-repo]` (lihat `../../references/platform-specs.md` §2) |
| CTA | Maksimal 1 per klip, di akhir, relevan isi; dilarang: "komen X", "tag 3 teman", "komen biar FYP" (engagement bait — lihat §6) |
| Safe zone teks | Caption/hook text dan wajah wajib di dalam safe zone platform; preset caption repo: Shorts-only tepi bawah y1500–1560, cross-post y≤1248 `[dari-repo]` |

## 2. TikTok

| Elemen | Praktik | Status |
|---|---|---|
| Judul | TikTok tidak punya kolom judul terpisah — kalimat pertama caption BERFUNGSI sebagai judul. Tulis hook di 1 baris pertama | `[perlu-verifikasi]` |
| Caption | Singkat (1–2 kalimat) + hashtag di akhir. Jangan menaruh info penting setelah hashtag — sebagian penonton tidak membaca sampai bawah | `[perlu-verifikasi]` |
| Kata kunci (SEO) | Kata kunci topik di kalimat pertama caption (bukan hanya di hashtag) — pencarian TikTok membaca teks caption; video information (caption, suara, hashtag, topik) adalah sinyal ranking bobot menengah (RESEARCH §2.2, FAKTA RESMI) | FAKTA RESMI (sinyalnya); praktik penempatan `[perlu-verifikasi]` |
| Hashtag | **3–5 hashtag** per video: 2–3 hashtag topik spesifik + 1 hashtag format/konten + 1 hashtag campaign bila diwajibkan brief. Jangan memakai hashtag viral umum yang tidak berhubungan dengan isi | `[perlu-verifikasi]` |
| Penempatan hashtag | Di caption, setelah teks utama. Jangan di komentar terpisah sebagai pengganti — hashtag di caption yang terindeks | `[perlu-verifikasi]` |
| Cover | Pilih frame cover saat upload (frame momen puncak); teks cover besar, ≤5 kata, jangan menutupi wajah | `[perlu-verifikasi]` |
| Deskripsi | Tidak ada kolom deskripsi terpisah — caption adalah deskripsi. Info penting (atribusi sumber, kredit trek CC) masuk caption, sebelum hashtag | `[perlu-verifikasi]` |
| Playlist / seri | Pakai penandaan seri / playlist TikTok bila tersedia untuk episode seri (lihat `references/series-playbook.md` §2) — jangan hanya mengandalkan hashtag seri | `[perlu-verifikasi]` |
| CTA | Pertanyaan terbuka di akhir caption atau di teks video, mis. "menurutmu siapa yang menang?" — bukan "komen X" | `[perlu-verifikasi]` |
| Durasi | Maksimum upload file 60 menit (tergantung akun); klip repo umumnya <1 menit. Patuhi minimum campaign (Whop min 8 detik) `[dari-repo]` | `platform-specs.md` §1 |

## 3. Instagram Reels

| Elemen | Praktik | Status |
|---|---|---|
| Judul | Reels tidak punya kolom judul — kalimat pertama caption berfungsi sebagai judul, sama seperti TikTok | `[perlu-verifikasi]` |
| Caption | Boleh lebih panjang dari TikTok (cerita/konteks 2–3 kalimat), tapi kalimat pertama tetap hook — sisanya hanya dibaca bila penonton mengetuk "selengkapnya" | `[perlu-verifikasi]` |
| Kata kunci (SEO) | Kata kunci topik di kalimat pertama caption + di teks dalam video (IG membaca teks di video untuk pencarian) | `[perlu-verifikasi]` |
| Hashtag | **3–5 hashtag** per Reels (praktik yang sama dengan TikTok). Sebagian sumber menyarankan sampai 10 — belum ada bukti yang membuat repo mengubah angka 3–5; uji sendiri bila mau | `[perlu-verifikasi]` |
| Penempatan hashtag | Di akhir caption. Jangan menaruh hashtag di tengah kalimat — merusak keterbacaan | `[perlu-verifikasi]` |
| Cover | Pilih frame cover saat upload; cover juga tampil di grid profil — pastikan teks cover terbaca dalam ukuran kecil grid | `[perlu-verifikasi]` |
| Deskripsi | Caption adalah deskripsi; atribusi sumber + kredit trek CC masuk caption sebelum hashtag | `[perlu-verifikasi]` |
| Playlist / seri | Pakai fitur Series Instagram bila tersedia untuk episode seri (lihat `references/series-playbook.md` §2) | `[perlu-verifikasi]` |
| CTA | Sama seperti TikTok: 1 pertanyaan terbuka di akhir. Jangan ajakan "share ke story" berulang di tiap klip | `[perlu-verifikasi]` |
| Durasi | Maksimum 20 menit di app (rollout bertahap; sebagian akun masih 3 menit); **direkomendasikan ≤3 menit** untuk menjangkau non-follower `[dari-repo]` | `platform-specs.md` §1 |

## 4. YouTube Shorts

| Elemen | Praktik | Status |
|---|---|---|
| Judul | Kolom judul TERPISAH — ini yang paling penting di Shorts. Judul = janji hook dalam 1 baris; 1–2 kata kunci di awal judul. Batas karakter judul YouTube 100 karakter | `[perlu-verifikasi]` |
| Kata kunci (SEO) | Kata kunci utama di awal JUDUL (bukan hanya deskripsi) — judul adalah sinyal pencarian terkuat di YouTube. Tambahkan kata kunci yang sama di 1–2 kalimat pertama deskripsi | `[perlu-verifikasi]` |
| Caption / deskripsi | Deskripsi Shorts jarang dibaca penonton — taruh info penting di judul atau teks dalam video, bukan hanya di deskripsi. Deskripsi tetap diisi (1–2 kalimat + atribusi sumber bila perlu + kredit trek CC bila ada) | `[perlu-verifikasi]` |
| Hashtag | **3–5 hashtag** di deskripsi; s.d. 3 hashtag tampil di atas judul — YouTube yang MEMILIH mana yang tampil (yang dinilai paling engaging), BUKAN 3 pertama (koreksi riset 11 Des 2026). Tambahkan hashtag campaign bila diwajibkan brief | `[perlu-verifikasi]` |
| Penempatan hashtag | Di deskripsi. Jangan menaruh hashtag di judul — merusak keterbacaan judul | `[perlu-verifikasi]` |
| Cover / thumbnail | Shorts memakai frame video sebagai thumbnail; pilih frame momen puncak saat upload (bila tersedia opsi pilih frame). Thumbnail kustom untuk Shorts lewat YouTube Studio — ketersediaannya berubah-ubah, cek saat upload | `[perlu-verifikasi]` |
| Playlist / seri | Pakai YouTube Shorts Series (episode berurutan, thumbnail kustom per episode) untuk seri — lihat `references/series-playbook.md` §2 | `[perlu-verifikasi]` |
| CTA | Di deskripsi atau teks akhir video; jangan CTA "subscribe" di hook. Satu CTA di akhir saja | `[perlu-verifikasi]` |
| Durasi | Maksimum **3 menit** (upload ≥15 Okt 2024; square/vertikal) `[dari-repo]` | `platform-specs.md` §1 |

## 5. Cross-post (satu klip, tiga platform)

- Tulis **1 judul/caption dasar**, lalu sesuaikan per platform (bukan
  salin mentah bila aturan platform berbeda):
  - Judul Shorts = kalimat pertama caption TikTok/Reels.
  - Hashtag: pakai 3–5 yang sama di ketiganya, KECUALI hashtag wajib
    campaign yang spesifik per platform (cek brief per campaign).
  - Cover: 1 frame yang sama, dengan teks cover di dalam safe zone
    cross-post (x120–888, y288–1248) `[dari-repo]`.
  - Kata kunci: kata kunci utama yang sama di awal judul Shorts +
    kalimat pertama caption TikTok/Reels.
- **Jangan** memakai hashtag / kata kunci / CTA yang dilarang di salah
  satu platform demi platform lain — aturan paling ketat yang dipakai.
- Bila campaign melarang lintas platform (mis. 1 klip = 1 platform),
  brief campaign menang — jangan cross-post klip itu.

## 6. Engagement bait — yang dilarang (FAKTA RESMI, RESEARCH §1.3)

Dilarang di semua platform (bukan sekadar praktik):

- "komen X biar ...", "like kalau kamu ...", "tag 3 teman", "komen biar
  FYP", "share ke story biar ...", dan segala ajakan yang hadiahnya
  adalah engagement itu sendiri.
- Alasan: TikTok CG (24 Sep 2026) menilai konten yang memanipulasi
  engagement sebagai ineligible untuk For You feed; Instagram menilai
  pola engagement bait sebagai sinyal konten tidak orisinal / tidak
  direkomendasikan; YouTube menilai "manipulative" sebagai bagian dari
  "inauthentic content" (15 Jul 2025).
- **Boleh:** satu CTA di akhir, relevan isi — pertanyaan terbuka yang
  jawabannya beragam ("menurutmu siapa yang menang?"), ajakan tonton
  klip lanjutan, ajakan follow bila ada alasan nyata.
- **Maksimal 1 CTA per klip**, di payoff/akhir — jangan di hook.
- Efek samping engagement bait: komentar jadi spam kata yang sama,
  bukan diskusi — merusak sinyal komentar bermakna yang dipakai
  performance-loop untuk menilai klip.

## 7. Yang belum terverifikasi (tutup dengan sumber resmi / uji)

| # | Praktik | Yang dibutuhkan |
|---|---|---|
| 1 | Jumlah hashtag optimal per platform (3–5 di atas) | Sumber resmi platform terbaru, atau uji A/B jumlah hashtag dengan sampel ≥5 klip per kondisi |
| 2 | Penempatan hashtag (caption vs komentar) | Uji A/B + sumber resmi |
| 3 | Batas 100 karakter judul YouTube | Cek halaman bantuan YouTube resmi |
| 4 | Thumbnail kustom Shorts (ketersediaan saat ini) | Cek YouTube Studio saat upload |
| 5 | Apakah teks dalam video dibaca pencarian IG/TikTok | Sumber resmi / uji pencarian |
| 6 | Praktik CTA mana yang dinilai engagement bait oleh platform | SEBAGIAN TERTUTUP (RESEARCH §1.3: TikTok CG 24 Sep 2026 + IG 30 Apr 2026 + YouTube "inauthentic" 15 Jul 2025) — daftar §6 di atas dari sumber itu; batas abu-abu (mis. "komen pendapatmu") tetap `[perlu-verifikasi]` |
| 7 | Jam posting optimal per platform | Eksperimen jam (`references/experiment-playbook.md` §4) — JANGAN pakai jam "viral" dari artikel tanpa sumber |
| 8 | Apakah kata kunci di teks dalam video (bukan caption) membantu SEO TikTok/Shorts | Sumber resmi / uji pencarian dengan kata kunci yang hanya ada di teks video |

## 8. Pola kata kunci per kategori campaign (riset 12 Des 2026)

Pola pencarian penonton Indonesia `[perlu-verifikasi]` — titik
awal, validasi dengan data search traffic channel sendiri.
Template judul: **[emosi/hook] + [kata kunci] + [detail]**,
35–60 karakter, 1–2 kata kunci, tanpa stuffing. Brief campaign
(format judul/hashtag wajib) selalu menang atas pola ini.

| Kategori | Kata kunci pola pencarian | Contoh arah judul |
|---|---|---|
| Kuliner viral (Karomah) | susu kambing viral, susu kambing murah | emosi + "susu kambing viral" + harga/reaksi |
| Lagu religi (Nada Doaku) | lagu religi, sholawat viral, nama lagu | "lagu religi" + rasa (tenang/merinding) |
| Hair color (Miranda) | cat rambut viral, hair color, tutorial cat rambut | hasil visual + "cat rambut viral" |
| Susu anak berhadiah (Milkow) | susu anak berhadiah, susu anak viral | hadiah di depan + "susu anak" |
| English Whop (Ella/Mumford) | nama artis + judul lagu/lirik dikenal | "Nama Artis — Judul Lagu" + twist live/acoustic |

- **Nama brand di judul:** pakai hanya bila penonton mencari
  berdasarkan nama itu (artis/lagu: ya). Kategori generik (susu
  viral): kata kategori lebih kuat dari nama brand kecil — kecuali
  brief campaign mewajibkan nama brand, maka brief menang.
- **Emoji:** maks 1–2 di akhir judul, uji per campaign; religi/
  profesional cenderung tanpa emoji. **ALL CAPS penuh: hindari**
  (terlihat spam, sulit dibaca mobile); Title Case + 1 kata
  kapital untuk penekanan cukup.
- **Tags video:** sinyal minimal (resmi). Bila diisi: 5–8 tags
  (spesifik + generik + variasi ejaan), bukan prioritas.
- **Deskripsi campaign:** baris wajib brief dulu, lalu 1–2 kalimat
  konteks berisi kata kunci varian, hashtag 2–3 di baris akhir.
  Teks panjang tidak membantu Shorts.
