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

## Indeks pola per niche (file dipecah 12 Des 2026)

- §1 Streamer viral, §2 Challenge, §3 Gaming Indonesia:
  [`hook-library-streamer-gaming.md`](hook-library-streamer-gaming.md)
- §4 Fakta listicle, §5 Musik / live, §6 Podcast / obrolan:
  [`hook-library-fakta-musik-podcast.md`](hook-library-fakta-musik-podcast.md)
- §7 Edukasi / tutorial, §8 Review / unboxing, §9 Motivasi / cerita
  hidup, §10 Storytelling:
  [`hook-library-edukasi-review.md`](hook-library-edukasi-review.md)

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
