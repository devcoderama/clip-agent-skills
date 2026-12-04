# `find_moments.py` — Riset Momen Multi-Sinyal (Detail Prosedur)

> Dokumen ini adalah detail prosedur untuk `skills/youtube-clipping/SKILL.md`
> §4.7. Badan skill hanya merangkum; yang di sini yang berlaku bila ada
> perbedaan detail. `last_verified: 2026-12-04`.
>
> Label fakta: `[teruji]` = dijalankan/diukur 2026-12-04 (bukti di bawah);
> `[perlu-verifikasi]` = belum bisa dipastikan.

Skrip: `skills/youtube-clipping/scripts/find_moments.py` (v1.0.0).
Test: `tests/test_find_moments.py` (31 tes: 26 sintetis + 4 video nyata
lokal + 1 heatmap live — semua lolos 2026-12-04).

## 1. Enam sinyal (bobot di `config.yaml`)

| # | Sinyal | Cara ukur | Bobot default |
|---|---|---|---|
| 1 | Heatmap yt-dlp `[teruji]` | `value` maksimum segmen heatmap yang bersinggungan window (0–1, relatif per video) | 0,30 |
| 2 | Energi audio | RMS per detik (ffmpeg decode 16 kHz mono, dibaca per chunk 10 dtk — bukan dimuat utuh, RAM ketat), dinormalisasi terhadap maks video | 0,20 |
| 3 | Transkrip: kepadatan kata + intonasi | Kata/detik vs median video; kata emosi; tanda `!`/`?` (proxy intonasi — BUKAN pitch tracking `[perlu-verifikasi]` sebagai prediktor); filler menurunkan skor | 0,20 |
| 4 | Tawa / teriakan / jeda-lalu-ledakan | Penanda transkrip (`hahaha`, `wkwk`, `[tawa]`, `[teriakan]`) + jeda hening ≥0,8 dtk diikuti energi ≥2× median dalam 2,5 dtk | 0,10 |
| 5 | Scene change `[teruji]` | scenedetect 0.7.3 ContentDetector; jumlah cut di window vs cut terbanyak di window sepanjang itu di video ini | 0,10 |
| 6 | Komentar bertimestamp | Kepadatan komentar unik di window; duplikat persis dihitung sekali (spam) | 0,10 |

Bobot default adalah **titik awal yang belum dikalibrasi** — alasan
proseduralnya: heatmap satu-satunya sinyal dari perilaku penonton nyata
(rewatch); audio + transkrip sinyal isi langsung; scene change dan
komentar paling kecil karena perubahan visual belum tentu momen, dan
komentar rawan spam. **Jangan ubah bobot tanpa data** — prosedurnya di
[calibration.md](calibration.md).

Benih kandidat: puncak heatmap (10 teratas), puncak energi (z-score
> 1,5 terhadap median + MAD, jarak minimum adaptif), kalimat beremosi
(≥2 kata emosi), titik jeda-ledakan. Benih < jarak gabung (adaptif:
`max(8 dtk, 0,4 × target)`) digabung (prioritas heatmap > energi >
transkrip). Tiap benih → `smart_cut` → skor → ranking → buang overlap
> 5 dtk (skor tertinggi menang).

## 2. Format `config.yaml` (bagian `find_moments`)

```yaml
find_moments:
  weights: {heatmap: 0.30, audio_energy: 0.20, transcript: 0.20,
            laugh_shout_burst: 0.10, scene_change: 0.10, comments: 0.10}
  window: {target_seconds: 45, min_seconds: 8, max_seconds: 180,
           preroll_seconds: 1.5}
  layout_default: v3-split
  content_type: stream   # stream | podcast | production | wide
  yt_dlp: /path/ke/yt-dlp   # opsional; default: PATH lalu ~/workspace/tools/yt-dlp
```

Bila file/config tidak ada atau tanpa PyYAML → bobot default dipakai.
Bobot yang ditulis dinormalisasi agar jumlahnya 1,0. `min_seconds: 8`
= minimum campaign (Whop); `max_seconds: 180` = maksimum Shorts.
Untuk video pendek (< 3× target), target mengecil otomatis ke
`durasi/3` (tetap ≥ minimum) supaya window tidak saling menelan.

## 3. Rubrik transkrip (6 dimensi → 7 kriteria SKILL.md §4.6)

Nilai SETIAP kandidat pada 6 dimensi di bawah (0–10), lalu petakan ke
7 kriteria rubrik momen (total 0–100). Pemetaan:

| Dimensi transkrip (0–10) | Kriteria rubrik (SKILL.md §4.6) | Cara hitung |
|---|---|---|
| Hook potensial | 1. Hook kuat (0–20) = hook × 2 | Skor hook kalimat pertama (kata hook/konflik, `?`, `!`, angka) + sinyal heatmap/energi di awal window |
| Emosi | 2. Puncak emosi (0–20) = emosi × 2 | Kata emosi + tawa/teriakan + lonjakan energi |
| Standalone-ness | 3. Berdiri sendiri (0–15) = standalone × 1,5 | Kelengkapan konteks − penalti bila kalimat awal diawali pronomina (`dia`, `itu`, `mereka`, `he`, `it`) atau frasa `seperti yang kubilang` |
| Payoff | 4. Payoff jelas (0–15) = payoff × 1,5 | Kata payoff di kalimat akhir + kalimat akhir berakhir `.`/`!` |
| Konflik / penasaran | 5. Bisa dikutip (0–10) | ≥6 → 10; hook ≥6 → 7; selain itu 4 |
| Kelengkapan konteks | (masuk kriteria 3, lihat standalone) | Rasio kalimat lengkap + jumlah kalimat |
| — | 6. Dinamika visual (0–10) = 3 + 7 × sinyal scene change | Bukan dari teks |
| — | 7. Risiko hak cipta (0–10) | rendah = 10, sedang = 5, tinggi = 0 (lihat §5) |

Tanpa transkrip: keenam dimensi = 5 (netral) + flag `tanpa_transkrip`
di alasan — skor itu BUKAN bukti, reviewer wajib verifikasi manual
sebelum produksi. Ranking memakai `signal_score` sebagai tie-break
supaya puncak heatmap 1,0 tetap di atas bila semua skor netral-identik.

Leksikon kata (Indonesia + Inggris, slang termasuk `gila`, `anjir`,
`wkwk`, `ngakak`, `ternyata`, `kok bisa`) ada di dalam skrip sebagai
konstanta transparan — tiap skor bisa dilacak ke kata pemicunya.
Leksikon ini HEURISTIK, bukan model bahasa; keputusan akhir tetap
reviewer manusia.

## 4. Titik potong cerdas (`smart_cut`)

- Mulai di AWAL kalimat/klaim yang memuat puncak, dikurangi pre-roll
  (default 1,5 dtk), tidak < 0. Bukan di tengah kata.
- Akhir di AKHIR kalimat pertama sesudah puncak + target/2 tercapai
  (payoff tidak terpotong), dibatasi `max_seconds`. Bila kalimat
  penutup jauh melewati target (kalimat SRT kasar bisa 8+ dtk tanpa
  tanda baca), potong di AKHIR KATA terakhir sebelum `start + target`
  — tidak pernah di tengah kata.
- Fragmen pendek (< 3 kata, tanpa tanda baca akhir, mis. `First` dari
  jeda segmen SRT) digabung ke kalimat berikut.
- Saran cold open: bila kalimat hook terkuat di dalam window mulainya
  > 5 dtk setelah awal window, skrip menyarankan memindahkan kalimat
  itu ke depan (reorder, bukan memotong isi) — field `potong.saran_cold_open`.
- Tanpa transkrip: jendela simetris di sekitar puncak (target/2 tiap sisi).

## 5. Penanda risiko

`detect_risks` memeriksa teks window (leksikon di skrip):

- **Hak cipta** — musik/lagu/nyanyian (`lagu`, `musik`, `[musik]`,
  `soundtrack`, `konser`, `song`, `singing`) atau cuplikan film/video
  lain (`film`, `movie`, `cuplikan`, `trailer`) di latar. ≥2 penanda
  musik → `tinggi`; 1 penanda musik/film → `sedang`; tidak ada →
  `rendah`. Negasi (`tanpa musik`, `tidak ada lagu`) BUKAN penanda.
  Batasan jujur: leksikon tidak bisa membedakan kata yang DISEBUT
  (`trailer Avengers`) dari footage yang DITAMPILKAN — flag ini untuk
  reviewer, bukan vonis.
- **Bahasa kasar** — flag untuk reviewer, tidak mengubah skor hak cipta.
- **Cek kebijakan** — kata `penipuan`, `scam`, `hoax`, `judi`, dsb. →
  flag, reviewer yang memutuskan.
- **Butuh konteks** — kalimat awal pronomina / `seperti yang kubilang`
  → skor standalone turun (lihat §3).

Kandidat berisiko tinggi tetap dicantumkan dengan peringatan — JANGAN
disembunyikan (aturan SKILL.md §4.6).

## 6. Dukungan bahasa Indonesia

- Transkripsi: `--language id` diteruskan ke faster-whisper (model
  `tiny`/`base` cari momen, `small` timing final). Deteksi otomatis
  bila kosong.
- Skoring: leksikon ID + EN dicampur (slang, logat, kata seru, filler
  `anu`, `eee`, `gitu`, `kayak`, `sih`, `dong`, `deh`, `loh`, `kan`).
  Kalimat tanya ID (`kenapa`, `kok bisa`, `berapa`) dihitung sebagai
  hook/konflik sama seperti `why`/`how`.
- Batasan: model `tiny` sering salah dengar kata ID dan menghilangkan
  tanda baca — timing final dan kutipan hook selalu dari model `small`
  atau SRT yang sudah dicek.

## 7. Cara pakai

```bash
# Video YouTube penuh (heatmap + metadata; tanpa audio/transkrip)
python3 find_moments.py --url "https://www.youtube.com/watch?v=<ID>" \
    --layout v3-split --out moments.json

# File lokal + transkrip SRT / words.json
python3 find_moments.py --input clip.mp4 --transcript clip.srt \
    --layout v3-split --out moments.json

# File lokal + transkripsi otomatis (jalur numpy — JANGAN path file ke Whisper)
python3 find_moments.py --input clip.mp4 --transcribe --model tiny \
    --language id --out moments.json

# Dengan komentar bertimestamp + config bobot sendiri
python3 find_moments.py --url "https://www.youtube.com/watch?v=<ID>" \
    --comments comments.json --config config.yaml --out moments.json
```

Output: `moments.json` (skema di [moments-schema.md](moments-schema.md))
+ ringkasan kandidat di stdout + peringatan validasi di stderr.
Exit 1 hanya bila NOL kandidat. < 5 kandidat pada sumber pendek
(mis. klip 47 dtk yang memang sudah jadi klip) itu sah — aturan 5–10
berlaku untuk serah terima dari video panjang; sumber pendek dicatat
di peringatan validasi.

## 8. Bukti uji `[teruji]` 2026-12-04

- **Sintetis (pytest, 26 tes):** sinyal, rubrik, titik potong, risiko,
  config, CLI end-to-end (SRT + WAV buatan) — semua lolos.
- **Video nyata lokal (4 tes, `CLIP_REAL_VIDEO=1`):** clip2/clip3/clip4
  (46–49 dtk, SRT + audio + scenedetect) → 2–3 kandidat valid tiap
  video; audio `clip-audio.wav` + `--transcribe tiny` → momen puncak
  `He died!` jadi kandidat #1 (skor 54), transkripsi 43,5 dtk dalam
  ~14 dtk total. Waktu jalan per klip lokal: ~14–29 dtk.
- **Heatmap live (1 tes, marker `network`):** Speed GTA 6
  (`91c96JtcIFg`, 17.550 dtk) → 8 kandidat; puncak 1,0
  (11759–11935) jadi kandidat #1, diikuti 0,595 / 0,557 / 0,482 —
  cocok dengan puncak tercatat di
  [examples-2026-12-03.md](examples-2026-12-03.md). Waktu jalan ~5 dtk.
- **Reviewer manusia:** kandidat teratas dinilai oleh agen (BUKAN Rams),
  dari isi transkrip + window-nya — per kandidat:
  - clip2 (2 kandidat): 2/2 layak — #1 `It doesn't take two brain cells
    to hate the bro` (quotable, emosi); #2 `Why do they call everything
    LARPing bro?` (hook tanya; risiko sedang karena menyebut trailer
    film — flag leksikon, reviewer yang memutuskan).
  - clip3 (3 kandidat): 2/3 layak — #2/#3 rant `do not bring it on the
    internet` (lucu, quotable; reviewer pilih satu, satu rant yang sama);
    #1 `First ones to discover the planet` TIDAK layak standalone
    (kriptik tanpa konteks "Jupiter incident").
  - clip4 (3 kandidat): 2/3 layak — #1 `20 seconds left!` (ketegangan +
    `Did he stole it? No way`); #3 hitung mundur `Seven... Five...
    Four... Yes!` (payoff jelas); #2 `I can't find Randy` TIDAK layak
    (18 dtk kebingungan, standalone lemah).
  - audio `He died!` (2 kandidat): 1/2 layak — #1 momen puncak `He
    died!` layak; #2 (`Okay, chat, let's play to see`, 27,8–40,3 dtk)
    TIDAK layak (jeda panjang + kalimat datar, tanpa payoff).
  - **Total layak-klip: 7/10 = 70%** — di atas ambang 60%, dengan
    catatan reviewernya agen, bukan Rams.
  - Speed-full (8 kandidat heatmap): BELUM dinilai layak-klip — tanpa
    transkrip, hook harus diisi manual. 8/8 valid sebagai *benih riset*
    (puncak cocok dengan data tercatat di lampiran).
