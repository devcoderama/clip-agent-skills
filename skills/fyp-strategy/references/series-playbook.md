# Series Playbook — Format Berulang, Loop & Rewatch

> Detail dari `fyp-strategy/SKILL.md` §5.2 dan §5.5. Sumber utama:
> `docs/RESEARCH-2026-12.md` §1.3 (aturan "unoriginal/reused"),
> §2 (sinyal ranking resmi), §3.3 (playbook seri episode 30–45 dtk).
>
> Label fakta: `[teruji]` / `[dari-repo]` / `[perlu-verifikasi]` /
> `[hipotesis]` — hipotesis adalah dugaan yang HARUS diuji sebagai
> eksperimen (`references/experiment-playbook.md`), bukan fakta.

## 1. Satu format konsisten — tiga penanda

Satu seri dikenali penonton dari TIGA penanda yang sama di tiap episode:

| Penanda | Contoh | Aturan |
|---|---|---|
| Nama seri | "Gagal Dulu, Menang Kemudian" / "5 Fakta Sebelum Tidur" | Sama persis di judul/caption tiap episode; nomor episode tertulis ("Ep. 3") |
| Pola hook | Selalu 1 pola dari `references/hook-library.md` (mis. pola 2C untuk tantangan harian) | Pola sama, KATA-KATA hook berbeda tiap episode — jangan salin teks hook yang sama |
| Template visual | Warna + posisi teks + layout yang sama (mis. bagi-dua v4 untuk podcast) | Template sama, ISI visual berbeda tiap episode (gambar/scene baru, bukan gambar yang sama di-zoom) |

Penanda boleh sama; **isi tiap episode harus berdiri sendiri**: episode
berikutnya WAJIB bisa dipahami tanpa menonton episode sebelumnya, dan
episode ini WAJIB memuaskan tanpa episode berikutnya. Bila episode hanya
bermakna sebagai "bagian 1 dari 5", itu bukan seri — itu satu video yang
dipotong-potong, dan penonton merasa dijebak.

## 2. Template episode 30–45 detik (RESEARCH §3.3)

| Bagian | Durasi | Isi |
|---|---|---|
| Recap hook | 2–3 dtk | Konteks minimum episode lalu + pertanyaan terbuka episode lalu — dijawab di 5 detik pertama episode ini, atau penonton merasa dijebak |
| Eskalasi / payload | 15–25 dtk | Payload episode ini — harus memuaskan BERDIRI SENDIRI |
| Cliffhanger | 3–5 dtk | SATU pertanyaan baru, spesifik & bisa dibayangkan penyelesaiannya ("apakah refund-nya disetujui?" — bukan "apa yang terjadi selanjutnya?") |

Aturan rantai: **setiap episode menyelesaikan payload-nya SENDIRI dan
membuka pertanyaan yang dijawab episode berikut**. Lantai praktis:
minimum 3 episode per seri; di atas 7–8 episode tanpa alasan
platform-native, attrition mengeras `[perlu-verifikasi]` (RESEARCH §3.3).

**Vital sign seri:** konversi Episode 1 → 2 — berapa % penonton Ep. 1
yang menonton Ep. 2. Bila konversi rendah, masalahnya di Ep. 1 (payload
tidak memuaskan) atau di cliffhanger (terlalu umum), bukan di Ep. 2.
Ukur dari data kanal sendiri; tidak ada ambang universal yang resmi.

**Fitur platform (RESEARCH §3.3):** YouTube Shorts Series (episode
berurutan, thumbnail kustom per episode), penandaan seri TikTok, fitur
Series Instagram — pakai penandaan resmi platform bila tersedia, jangan
hanya mengandalkan hashtag seri di caption.

## 3. Loop ending — akhir menyambung awal

Teknik: kalimat/visual terakhir sama dengan (atau melengkapi) kalimat/
visual pertama, sehingga penonton yang menonton ulang tidak merasakan
"patahan".

| Teknik loop | Contoh | Kapan dipakai |
|---|---|---|
| Kalimat melingkar | Awal: "Dia bilang ini mustahil." Akhir: "Dan dia tetap bilang mustahil — sampai..." (kembali ke awal) | Challenge / klaim mustahil (pola 1B) |
| Pertanyaan berulang | Awal: "Apa jadinya kalau...?" Akhir: jawaban + pertanyaan yang sama diajukan ke momen berikut | Fakta / edukasi (pola 4A, 7D) |
| Visual melingkar | Frame terakhir = frame pertama (wajah/posisi yang sama) | Musik / reaksi (pola 5A, 1A) |
| Punchline cepat | Akhir = punchline 1–2 detik, tanpa outro | Gaming lucu (pola 3A) — outro panjang membunuh loop |

Yang DILARANG di loop ending: outro panjang, kalimat penutup generik
("jangan lupa subscribe", "sampai jumpa di video berikutnya"), layar
akhir statis 3 detik. Semua itu memberi penonton alasan berhenti —
kebalikan dari loop.

**Catatan jujur:** "loop dihitung sebagai view tambahan" TIDAK
terverifikasi di sumber resmi (RESEARCH §2.4). Alasan memakai loop
ending adalah retention + rewatch yang terukur di data kanal sendiri,
bukan asumsi penghitungan view platform.

## 4. Batas aman — format berulang TANPA jatuh ke "mass-produced / unoriginal"

Aturan platform (RESEARCH §1.3, FAKTA RESMI — baca sumbernya di sana):

- **YouTube (15 Jul 2025):** kebijakan "repetitious content" diganti
  "inauthentic content" — konten "looks like it's made with a template,
  or may feel repetitive to viewers after watching several videos in a
  row" = tidak bisa dimonetisasi. AI-generated dengan template generik
  tanpa wawasan/perspektif orisinal kreator = tidak bisa dimonetisasi.
  Reused content dinilai per CHANNEL keseluruhan.
- **TikTok (Community Guidelines, berlaku 24 Sep 2026):** konten
  ineligible for the For You feed bila "includes unoriginal or reused
  material without anything new" — contoh: klip tanpa creative edit,
  watermark/logo orang lain, klip pendek dari GIF saja.
- **Instagram (30 Apr 2026):** aturan orisinalitas diperluas dari Reels
  ke foto & carousel — akun yang "primarily post unoriginal content"
  tidak direkomendasikan ke non-follower sampai sebagian besar postingan
  dalam jendela 30 hari bergulir dinilai orisinal; dilaporkan: 10+
  postingan unoriginal dalam 30 hari → ineligible rekomendasi. Yang
  TIDAK cukup: border, watermark, subtitle, credit di caption,
  perubahan kecepatan. Uji resmi IG: "bila kontribusimu dihapus dan
  postingannya praktis tetap sama, itu butuh lebih banyak dirimu di
  dalamnya."

**Checklist batas aman — tiap episode WAJIB lolos semua baris:**

| # | Cek | Lolos bila... |
|---|---|---|
| 1 | Kontribusi kreator | Bila hook/caption/reaksimu dihapus, episode itu BERBEDA dari episode lain (bukan hanya angka/nama yang diganti) |
| 2 | Variasi substansi | Hook, pacing, sudut pandang, atau struktur BERBEDA dari episode sebelumnya — bukan template yang sama dengan kata diganti |
| 3 | Gambar/scene baru | Tiap scene memakai gambar/footage yang benar-benar berbeda (aturan Fakta: "ganti scene = ganti gambar") |
| 4 | Bukan repost mentah | Potongan + edit sendiri + konteks/reaksi/komentar baru; watermark orang lain = gagal |
| 5 | Nilai per episode | Episode ini memuaskan berdiri sendiri (payload selesai) — bukan potongan video panjang |

**Tanda bahaya (berhenti dan perbaiki format):** 3+ episode berturut-turut
dengan struktur kata-per-kata yang sama; penonton berkomentar "ini
kayak kemarin"; retention turun episode demi episode padahal topik sama
menariknya; rasio episode "template" vs "bervariasi" di 30 hari terakhir
mendekati mayoritas template.

## 5. Durasi ideal per niche — HIPOTESIS, bukan fakta

Tidak ada platform yang mempublikasikan durasi ideal per niche
(RESEARCH §2). Angka di bawah ini adalah **[hipotesis]** dari praktik
praktisi 2026 (RESEARCH §3.1: 15–45 dtk untuk replay rate tertinggi;
20–35 dtk untuk informatif; 12–18 dtk untuk punchline) + data vendor
Reels (§2.3, hanya konteks eksternal) — HARUS diuji per kanal sebagai
eksperimen (`references/experiment-playbook.md`), jangan ditulis sebagai
aturan.

| Niche | Hipotesis durasi awal | Alasan hipotesis |
|---|---|---|
| Streamer viral / reaksi | 20–35 dtk | Satu momen + payoff; lebih panjang hanya bila ada 2 beat |
| Gaming Indonesia | 20–35 dtk | Punchline cepat; plot twist butuh ruang sampai pembalikan |
| Challenge / taruhan | 30–45 dtk | Butuh busur: taruhan → proses → hasil |
| Fakta listicle | 20–35 dtk | 1 fakta kuat, atau 3–5 fakta cepat |
| Musik / live | 30–45 dtk | Segmen lagu butuh napas; potong setelah puncak, bukan di tengah |
| Podcast / obrolan | 30–45 dtk | Satu kutipan/cerita lengkap; lebih panjang = potong jadi seri |
| Edukasi / tutorial | 30–60 dtk | Satu langkah/trik lengkap; bila >60 dtk, jadikan seri |
| Review | 30–45 dtk | Satu putusan + 1 bukti; perbandingan 2 produk boleh 45 dtk |
| Motivasi / cerita | 20–35 dtk | Satu cerita, satu kesimpulan; jangan ceramah |
| Storytelling | 30–45 dtk | Busur lengkap; cliffhanger hanya bila ada episode berikut |

**Cara menguji hipotesis durasi:** eksperimen A/B durasi pendek vs
menengah untuk momen SEJENIS di kanal yang sama, sampel ≥5 per kondisi,
keputusan pakai median completion (bukan views) — lihat
`references/experiment-playbook.md` §3.
