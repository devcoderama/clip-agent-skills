# Riset Tren Terukur — Memilih Topik, Audio & Format yang Sedang Naik

> Detail dari `fyp-strategy/SKILL.md` §5.6. Prinsip: tren diikuti hanya
> bila RELEVAN dengan niche kanal dan BERSIH hak ciptanya. Tren yang
> diikuti tanpa relevansi menarik penonton yang salah → retention jatuh.
> Tren yang diikuti tanpa cek lisensi → klaim Content ID / supresi.
>
> Label fakta: `[teruji]` / `[dari-repo]` / `[perlu-verifikasi]`.

## 1. Sumber — resmi + alat publik

| Sumber | Yang dicek | Catatan |
|---|---|---|
| TikTok Creative Center (alat tren resmi TikTok) | Hashtag, lagu, kreator, dan video yang sedang naik — bisa difilter per negara & kategori | Sumber resmi; tanpa login untuk melihat tren umum. Cek tren INDONESIA, bukan global |
| Pencarian TikTok (kolom cari + autocomplete) | Kata kunci yang disarankan saat mengetik topik niche | Autocomplete = apa yang benar-benar dicari orang; catat frasa persisnya untuk caption/judul |
| YouTube Trending / charts | Video & musik yang sedang naik | Tren YouTube ≠ tren TikTok — catat per platform, jangan samakan |
| Google Trends (trends.google.com) | Minat pencarian topik per wilayah & waktu | Bagus untuk topik edukasi/fakta/review; kurang peka untuk tren audio |
| Instagram Explore / Reels tren | Format & audio yang berulang di niche | Amati, jangan salin mentah (lihat §4 soal orisinalitas) |
| Pencarian platform (TikTok/YouTube/IG) | Kata kunci niche + "7 hari terakhir" | Sinyal ranking resmi: video information (caption, suara, hashtag, topik) adalah sinyal menengah TikTok (RESEARCH §2.2) — kata kunci yang tepat membantu ditemukan, bukan menjamin FYP |

**Yang BUKAN sumber tren:** artikel "jam viral / hashtag viral" tanpa
tanggal dan tanpa data; screenshot FYP orang lain; klaim "lagu ini
jamin FYP". Semua itu `[perlu-verifikasi]` sampai dicek di sumber di
atas.

## 2. Prosedur — 6 langkah, 30 menit per minggu

| Langkah | Lakukan | Hasil |
|---|---|---|
| 1. Tetapkan niche | Tulis 1 kalimat niche kanal (mis. "klip streamer Indonesia main horor") — tren di luar kalimat ini DITOLAK | Kalimat niche tertulis |
| 2. Cek 3 sumber | Creative Center (filter Indonesia) + autocomplete pencarian TikTok + Google Trends untuk topik niche | Daftar 5–10 topik/audio/format yang naik |
| 3. Saring relevansi | Tiap kandidat dinilai: relevan niche? (ya/tidak), bisa dibuat dari materi yang SUDAH ada? (ya/tidak), ada sudut pandang sendiri? (ya/tidak). Hanya yang 3× "ya" yang lanjut | Daftar pendek 2–3 kandidat |
| 4. Cek hak cipta audio | Lihat §3 — JANGAN lewati langkah ini untuk audio | Audio: bersih / tolak + alasannya |
| 5. Uji 1 klip | Buat 1 klip per kandidat (bukan 5 sekaligus) dengan hook dari `references/hook-library.md` + nilai dengan `../scripts/score_hook.py` | 1 klip uji per kandidat |
| 6. Putuskan dari data | Bandingkan retention 3 detik + completion klip uji vs median kanal (lihat `../clip-performance-loop`) — bukan vs views | Lanjut / hentikan, tertulis |

**Frekuensi:** riset tren 1× seminggu (bukan tiap hari — tren harian
terlalu berisik dan mendorong ikut-ikutan). Kalender: lihat
`references/experiment-playbook.md` §4 (minggu riset = Minggu 1).

## 3. Cek hak cipta audio — WAJIB sebelum pakai audio tren

Aturan (RESEARCH §1.6, FAKTA RESMI — baca sumbernya di sana):

- Library musik in-app ketiga platform dilisensikan untuk **personal,
  non-commercial use** saja. Konten komersial/brand/sponsored wajib
  memakai library komersial: TikTok Commercial Music Library, Meta
  Sound Collection.
- **JANGAN tempel lagu komersial dari editor luar** — lagu komersial
  yang ditempel dari luar = tidak berlisensi → klaim/blokir mungkin.
  Satu lagu membawa DUA hak (komposisi + rekaman); lisensi yang hanya
  mencakup satu tidak membersihkan lagu itu.
- YouTube Shorts: library audio Shorts in-app (sebagian lagu maks 60–90
  dtk) + YouTube Audio Library (royalty-free, tanpa klaim Content ID;
  trek CC butuh kredit di deskripsi). Shorts >1 menit + klaim Content ID
  aktif: sejak 24 Sep 2026 tidak lagi auto-block (tetap bisa dibatasi /
  dimonetisasi pihak lain).
- **JANGAN PERNAH mengganti audio live campaign Whop dengan musik**
  (sudah aturan repo) — audio tren tidak berlaku untuk klip campaign.

**Checklist sebelum memakai audio apa pun:**

| # | Cek | Lolos bila... |
|---|---|---|
| 1 | Sumber audio | Dari library in-app platform TEMPAT video diposting, atau YouTube Audio Library / Pixabay / Freesound-CC0 — bukan unduhan dari video orang lain |
| 2 | Lisensi komersial | Bila klip campaign / monetisasi: audio dari library komersial (Commercial Music Library / Sound Collection) atau royalty-free — bukan library personal |
| 3 | Durasi batas | Lagu Shorts in-app yang dibatasi 60–90 dtk tidak dipakai untuk klip yang lebih panjang |
| 4 | Bukan rekaman orang lain | Audio live / rekaman konser orang lain tanpa izin = tolak |
| 5 | Atribusi | Trek CC: kredit ditulis di deskripsi (tombol Copy di Audio Library menulis kreditnya) |

Bila ragu di SATU baris pun: **tolak audio itu**. Audio tren yang
ditolak bukan kerugian — audio yang kena klaim setelah upload merusak
lebih banyak (waktu edit + risiko channel).

## 4. Relevansi niche — jangan ikut tren di luar niche

Tren yang tidak relevan menarik penonton yang salah: mereka klik karena
tren, keluar karena isi bukan yang mereka mau → retention jatuh →
distribusi berikutnya lebih buruk. Itu sebabnya "ikut semua tren"
adalah strategi yang merugikan kanal kecil.

**Uji relevansi 3 pertanyaan (semua harus "ya"):**

1. Apakah penonton kanal ini akan mengenali topik/audio ini sebagai
   "konten kanal ini" bila tanpa nama channel?
2. Apakah ada materi (footage / momen / pengetahuan) di repo yang bisa
   membuat klip ini TANPA mengarang?
3. Apakah klip ini menambah sudut pandang / komentar / konteks sendiri
   — bukan sekadar mengulang format tren itu? (Uji IG, RESEARCH §1.3:
   "bila kontribusimu dihapus dan postingannya praktis tetap sama, itu
   butuh lebih banyak dirimu di dalamnya.")

Bila satu jawaban "tidak": tolak tren itu, atau ubah sudut pandangnya
sampai 3× "ya". Tren yang ditolak dicatat (topik + alasan) agar tidak
diusulkan lagi minggu depan.

## 5. Yang tidak boleh dilakukan atas nama tren

- Mengikuti tren berbahaya / tantangan yang membahayakan diri atau
  orang lain — tolak apa pun risikonya.
- Memakai audio tren berhak cipta "sebentar saja" / "dipotong pendek"
  — durasi pendek tidak membersihkan hak cipta.
- Mengubah niche kanal demi satu tren (mis. kanal gaming tiba-tiba
  posting tren dance) — merusak ekspektasi penonton lama.
- Menyalin format tren kata-per-kata tanpa transformasi — itu
  "unoriginal/reused" (TikTok CG 24 Sep 2026, IG 30 Apr 2026, YouTube
  "inauthentic" 15 Jul 2025 — lihat `references/series-playbook.md` §4).
- Membeli / memalsukan engagement untuk "menunggangi" tren — dilarang
  (`../../references/policies.md` §5).
