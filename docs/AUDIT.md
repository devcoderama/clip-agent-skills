# AUDIT — clip-agent-skills (Fase 1: Audit Saja)

> **Status:** AUDIT — bukan refactor. Dokumen ini ditulis lokal saja (`docs/AUDIT.md`)
> dan BELUM di-push. Refactor/fondasi/skill baru HANYA jalan setelah pemilik repo
> memberi go-ahead atas daftar keputusan di §12.
>
> **Tanggal audit:** 3 Desember 2026 (23:xx WIB / ~17:00 UTC)
> **Commit main yang diaudit:** `c1d53420` (GitHub main, diverifikasi via API)
> **Alat uji:** ffmpeg 8.1.2, yt-dlp v2026.11.23, Python 3.12 + numpy/PIL (pengukuran luma/frame)
> **Cakupan:** 9 file, 2.590 baris, ±122 KB (README.md + 5 skill, lihat §2)
>
> **Label fakta (dipakai konsisten di dokumen ini):**
> - `[teruji]` — auditor menjalankan sendiri dan mengukur hasilnya
> - `[dari-repo]` — klaim lama dari repo, belum diuji ulang di audit ini
> - `[perlu-verifikasi]` — belum bisa dipastikan; butuh sumber/uji lanjutan

---

## 1. Ringkasan eksekutif — 8 temuan terbesar

1. **Flash putih / dip-to-black di `transitions.md` §4 SALAH TOTAL [teruji].**
   Resep `fade in + fade out` membuat video PUTIH (luma 255) di semua frame sebelum
   t=5 dan sesudah t=5,15; konten hanya terlihat 4 frame (~0,13 dtk). Dip-to-black
   pola yang sama (luma 0 di mana-mana kecuali 8 frame). Perbaikan `drawbox`
   + `enable='between(...)'` SUDAH DIUJI dan bekerja (§3, F1/F1b).
2. **Speed ramp di `transitions.md` §3 punya bug audio yang TIDAK disebut prompt
   [teruji].** Video di-trim, audio TIDAK: segmen slow-mo 0.5x menghasilkan video
   1,97 dtk + audio 19,99 dtk (file jadi ~20 dtk). Perbaikan `atrim` + `asetpts`
   SUDAH DIUJI dan bekerja (§3, F5).
3. **Shake di `transitions.md` §5 mengecilkan resolusi [teruji]** (270x480 →
   250x460) dan berlaku untuk seluruh klip. `scale` kembali SUDAH DIUJI. Tapi
   `enable='between(...)'` pada filter `crop` **GAGAL** di ffmpeg 8.1.2
   ("not supported") — pembatasan waktu harus lewat segmentasi, bukan `enable` (§3, F2/F2b/F2c).
4. **Zoompan `d=1` TIDAK ter-reproduksi jitter-nya pada input sintetis [teruji].**
   Frame count/durasi tepat (60 frame / 2,0 dtk), zoom naik halus dan monoton.
   Status jadi `[perlu-verifikasi]` di footage nyata; alternatif aman (Remotion /
   scale+crop statis) sudah tertulis di skill — tinggal dipromosikan.
5. **xfade + acrossfade LOLOS [teruji].** Durasi total 19,700 dtk video /
   19,715 dtk audio (harap 19,7). Satu-satunya resep transisi yang benar
   tanpa perbaikan.
6. **Metode heatmap "perlu dicek" TERTUTUP [teruji].** Field `heatmap` ADA di
   `yt-dlp --dump-json` (100 segmen, `start_time`/`end_time`/`value`); puncak
   11759–11935 value=1.000 PERSIS sama dengan klaim skill.
7. **Deadline campaign Mumford 31 Mei 2026 SUDAH LEWAT 6 bulan** tapi masih
   ditulis sebagai aturan aktif di `campaign-rules.md` (2 tempat). Budget repo
   ($12.000) vs pengamatan saat join ($12.431) selisih $431 `[perlu-verifikasi]`.
   Campaign ini kandidat ARSIP, bukan aturan aktif (§8, §12c).
8. **Aturan caption repo (tepi bawah y1500–1560) konsisten dengan pengukuran
   ORGANIK Shorts, tapi MELANGGAR safe zone template IKLAN Google** (aman hanya
   s.d. y1248). Untuk cross-post TikTok/Reels butuh preset kedua atau keputusan
   pindah ke y≤1248 (§10, §12e). Ini konflik terbesar kedua setelah bug ffmpeg.

**Yang TIDAK rusak:** klaim "pasti FYP/viral" TIDAK ADA di repo (grep kosong —
bagus, pertahankan). Pengetahuan lapangan (perangkap yt-dlp, quirk libass,
timing Whisper 16 kHz, alur Whop/Content Rewards) sebagian besar benar dan
harus dipertahankan (§11). Semua 9 file bersama di copy lokal IDENTIK dengan
main — tapi copy lokal masih menyimpan 2 folder yang sudah dihapus dari main (§13).

---

## 2. Inventaris repo (main, commit c1d53420)

| File | Baris | Byte | Catatan |
|---|---|---|---|
| README.md | 73 | 4.765 | Indeks + aturan emas |
| skills/whop-clip-ship/SKILL.md | 410 | 20.803 | > target 300 baris (§4.1 prompt) |
| skills/whop-clip-ship/campaign-rules.md | 264 | 12.523 | |
| skills/clip-production/SKILL.md | 217 | 9.228 | |
| skills/clip-production/layouts.md | 104 | 3.757 | |
| skills/clip-production/transitions.md | 192 | 11.524 | Berisi 4 resep yang diuji §3 |
| skills/editing-advanced/SKILL.md | 1.022 | 56.233 | Prompt bilang 916 — SUDAH 1.022 setelah teknik (p); >3x target |
| skills/youtube-clipping/SKILL.md | 133 | 4.561 | |
| skills/remotion-shorts/SKILL.md | 175 | 6.589 | |
| **Total** | **2.590** | **±122 KB** | |

**Tidak ada di repo:** YAML frontmatter (0 dari 5 SKILL.md — semua baris 1 adalah
`# Judul`); folder `scripts/` (0 script yang bisa dijalankan); `config.example.yaml`;
`CHANGELOG.md`; `docs/` (sebelum AUDIT.md ini); `references/`; file `last_verified`/
`expires` di skill mana pun.

---

## 3. Tabel bug ffmpeg — klaim prompt → hasil uji → status

Semua uji memakai input sintetis: `testsrc=duration=10:size=270x480:rate=30` +
`sine 440 Hz`, ffmpeg 8.1.2. Luma diukur per frame via decode rawvideo +
numpy (mean luma frame). Luma sumber testsrc ≈ 127.

### 3.1 Flash putih & dip-to-black — BUG TERKONFIRMASI

| Uji | Perintah (dari `transitions.md` §4) | Hasil ukur | Status |
|---|---|---|---|
| T1 flash | `fade=t=in:st=5:d=0.075:color=white,fade=t=out:st=5.075:d=0.075:color=white` | Luma **255,00 (putih murni) di SEMUA frame t<5 dan t>5,15** (frame 0, 30, 60, 120, 149, 155–299). Konten hanya terlihat frame 151–154 (t=5,03–5,13; luma 141–226, masa transisi). Video putih 9,87 dtk dari 10 dtk. | **BUG [teruji]** — klaim prompt benar, bahkan lebih parah dari angka prompt (prompt: luma 235 di t=2/t=8; terukur 255 — angka mutlak tergantung sumber, bentuk bug-nya sama) |
| T1b dip | `fade=t=in:st=8:d=0.15:color=black,fade=t=out:st=8.15:d=0.15:color=black` | Luma **0,00 (hitam murni) di SEMUA frame kecuali frame 241–248** (t=8,03–8,27; luma 28–113, masa transisi). Video hitam 9,7 dtk dari 10 dtk. | **BUG [teruji]** — pola sama dengan flash |
| F1 flash fix | `drawbox=x=0:y=0:w=iw:h=ih:color=white:t=fill:enable='between(t,5,5.15)'` | Luma normal ~127–128 di luar jendela; **255 hanya frame 150–152** (t=5,00–5,07). Tepat 0,15 dtk putih di beat. | **FIX TERUJI [teruji]** — pakai ini di refactor |
| F1b dip fix | `drawbox=...:color=black:t=fill:enable='between(t,8,8.3)'` | Luma **0 hanya frame 240–249** (t=8,00–8,30); normal ~127 di luar jendela. | **FIX TERUJI [teruji]** |

**Penyebab (untuk ditulis di skill):** `fade=t=in` berarti "mulai dari warna fade,
lalu muncul ke video" — SEBELUM `st`, frame ADALAH warna fade. `fade=t=out`
berarti "dari video menuju warna fade" — SESUDAH `st+d`, frame ADALAH warna
fade. Dua fade berurutan = video hanya hidup di celah 0,07–0,15 dtk di antaranya.

### 3.2 Shake — BUG TERKONFIRMASI, 1 fix berhasil + 1 fix GAGAL

| Uji | Perintah | Hasil ukur | Status |
|---|---|---|---|
| T2 shake | `crop=iw-20:ih-20:10+10*sin(2*PI*t*25):10+10*cos(2*PI*t*25)` | Output **250x460** dari input 270x480; durasi tetap 10,0 dtk (efek berlaku untuk SELURUH klip, tanpa batas waktu). | **BUG [teruji]** — klaim prompt benar |
| F2 shake fix | `...crop...,scale=270:480` | Output kembali **270x480**, durasi 10,0 dtk. | **FIX TERUJI [teruji]** (resolusi) |
| F2b shake + `enable` | `crop=...:enable='between(t,3,3.2)',scale=270:480` | **GAGAL**: ffmpeg 8.1.2 — `Timeline ('enable' option) not supported with filter 'crop'`, exit 176. | **TIDAK BISA [teruji]** — jangan tulis `enable` pada `crop` |
| F2c shake offset × `between()` | `crop=...:(10+10*sin(...))*between(t\,3\,3.2):...` | Jalan (exit 0) tapi **BURUK**: MAD vs sumber ~31 di SEMUA frame (juga di luar jendela) — crop (0,0) + scale = zoom statis 8% sepanjang klip + lompatan di batas jendela. | **DITOLAK [teruji]** — bukan perbaikan bersih |
| Rekomendasi | Segmentasi (sudah tertulis di `transitions.md` §5: "potong segmennya dulu, terapkan shake, lalu rangkai kembali") + `crop`+`scale` di dalam segmen | — | **RENCANA** — prosedur ini yang ditulis di refactor, bukan one-liner |

### 3.3 Zoompan `d=1` — TIDAK TER-REPRODUKSI (jitter)

| Uji | Perintah (dari `transitions.md` §2) | Hasil ukur | Status |
|---|---|---|---|
| T3 zoompan | `trim=start=2:end=4,setpts=PTS-STARTPTS,zoompan=z='min(1+0.1*on/60,1.1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30` | **60 frame / 2,000 dtk / 30 fps — tepat.** Zoom naik HALUS dan MONOTON (center-std region tengah 400x400: 81,69 → 82,43 → 82,97 → 83,57 → 84,22 → 84,86 → 85,51). Frame-diff MAD stabil per blok 10 frame (1,98 / 1,99 / 1,99 / 1,94 / 1,94 / 1,92), tanpa lonjakan. 9/59 diff <0,5 = perubahan piksel kecil antar frame (zoom 0,1%/frame), bukan duplikasi kasar. | **TIDAK TERKONFIRMASI [teruji]** pada input sintetis — klaim "dikenal jitter" TIDAK terbukti di sini |
| T3 kontrol | Trim + scale sama, tanpa zoompan | Frame-diff MAD mean 0,36 (testsrc nyaris statis) — baseline pembanding. | — |

**Keputusan:** resep dipertahankan dengan label `[perlu-verifikasi]` di footage
nyata (gerakan cepat / 60fps / sumber panjang) + peringatan yang SUDAH ADA
("Uji dulu di segmen pendek") dipertahankan. Alternatif aman (Remotion spring /
scale+crop statis) dipromosikan jadi rekomendasi utama. Catatan: resep memakai
`trim=start=10:end=12` — asumsi klip >12 dtk; tulis itu eksplisit.

### 3.4 xfade + acrossfade — LOLOS

| Uji | Perintah (dari `transitions.md` §1) | Hasil ukur | Status |
|---|---|---|---|
| T4 xfade | Dua segmen 10 dtk; `xfade=transition=fade:duration=0.3:offset=9.7` + `acrossfade=d=0.3` | Durasi total **video 19,700 dtk / audio 19,715 dtk** (harap 10+10−0,3 = 19,7). Selisih 15 ms = 1 frame audio — normal. | **TERUJI ✓** — satu-satunya resep transisi yang benar tanpa perbaikan |

Catatan untuk refactor: `offset` harus < durasi segmen pertama; kedua input
harus sama fps/resolusi; `acrossfade d` harus = durasi `xfade`.

### 3.5 Speed ramp — BUG BARU (audio tidak di-trim)

| Uji | Perintah (dari `transitions.md` §3) | Hasil ukur | Status |
|---|---|---|---|
| T5 slow-mo 0.5x | `trim=start=2:end=3,setpts=PTS-STARTPTS,setpts=2*PTS` + `atempo=0.5` | **Video 1,967 dtk vs audio 19,989 dtk.** Audio = SELURUH sumber 10 dtk × 2. File total ~20 dtk, bukan 2 dtk. | **BUG [teruji]** — TIDAK disebut prompt; lebih parah dari yang diminta dicek |
| T5b cepat 2x | `trim=start=2:end=4,setpts=0.5*PTS` + `atempo=2.0` | **Video 1,066 dtk vs audio 5,012 dtk.** Audio = 10 dtk ÷ 2. | **BUG [teruji]** — pola sama |
| F5 fix 0.5x | Tambah `atrim=start=2:end=3,asetpts=PTS-STARTPTS` di rantai audio | **Video 1,967 dtk + audio 1,972 dtk.** Total 1,972 dtk. | **FIX TERUJI [teruji]** |
| F5b fix 2x | Tambah `atrim=start=2:end=4,asetpts=PTS-STARTPTS` | **Video 1,066 dtk + audio 1,000 dtk.** Total 1,066 dtk. | **FIX TERUJI [teruji]** |

**Penyebab:** `trim` di `-vf` hanya memotong VIDEO; audio lewat `-af` tanpa
`atrim` tetap penuh. Saat segmen ini dirangkai ke klip, semua yang sesudahnya
bergeser (desync total). **Dampak nyata:** resep ini dipakai apa adanya akan
merusak sinkron A/V seluruh klip.
**Catatan minor:** video 1,9667 vs harap 2,0 (59 vs 60 frame) dan 1,066 vs 1,0
(32 vs 30 frame) = rounding batas trim ±1–2 frame, bukan bug.

### 3.6 Heatmap yt-dlp — "PERLU DICEK" TERTUTUP

| Uji | Perintah | Hasil ukur | Status |
|---|---|---|---|
| H1 heatmap | `yt-dlp --dump-json --no-download "https://www.youtube.com/watch?v=91c96JtcIFg"` | Field **`heatmap` ADA**: list 100 segmen (`start_time`/`end_time`/`value` 0–1). Puncak tertinggi **11759–11935 value=1.000** — PERSIS sama dengan klaim `youtube-clipping/SKILL.md` §2/§4.1. Puncak berikut: 702–878 (0,595), 878–1053 (0,557), 17200–17375 (0,482). Durasi video 17.550 dtk cocok dengan klaim skill. | **TERUJI ✓** — prosedur §5.3 prompt ("periksa field `heatmap`") sudah terbukti bisa; tulis prosedurnya (sort `value` desc, ambil 5–10 puncak) |

---

## 4. Temuan per file

### 4.1 README.md (73 baris)
- **DIPERTAHANKAN:** struktur indeks jelas; aturan emas bagus; pointer ke repo
  affiliate terpisah benar.
- **DIBUANG/DIUBAH:** klaim pembuka *"angka, aturan, command, dan URL di dalamnya
  sudah terverifikasi di lapangan"* — **TERBUKTI SALAH** untuk 3 resep
  (flash/dip/shake/speed-ramp audio, §3). Ganti dengan klaim jujur + status uji
  per resep.
- Baris 21 mengulang "pilih window 40–47 detik" — ikut diubah saat §4.3
  (jadi default, bukan aturan kaku).
- Belum ada: alur end-to-end, daftar skill baru (§6 prompt), cara konfigurasi,
  CHANGELOG.

### 4.2 skills/clip-production/SKILL.md (217 baris)
- **DIPERTAHANKAN [dari-repo]:** perangkap download §2.2 (a)–(e) — (a) section
  +10 dtk, (b) `--downloader native` + `-c copy`, (c) fallback audio penuh
  format 249, (d) pre-roll keyframe ~5 dtk, (e) pre-trim dua langkah tanpa
  output seeking; SABR itag 616 + AV1 + larangan `--concurrent-fragments`;
  Whisper `small` vs `base` (timing `base` meleset ~4,5 dtk); render detached
  `nohup`; larangan `pkill -f` pola sendiri; verifikasi frame sebelum upload;
  Studio HARUS ganti akun dulu; upload via field `files`; IG matikan
  "Share to Facebook".
- **DIUBAH:**
  - `:10` Output "durasi 40–47 detik" → default fleksibel (lihat §7).
  - `:11` `<your-email>` → config (lihat §9).
  - `:33` `PYTHONPATH=/home/hatch/.local/lib/python3.12/site-packages` → config
    (lihat §9).
  - `:100` Statistik Montserrat "61% dari 2 juta video; 34,8% export Submagic
    Okt–Nov 2026" — **tanpa sumber dikutip** `[perlu-verifikasi]`.
  - `:191` Jadwal "2x/hari (07:00 + 19:00 WIB)" — duplikat (§5); pindah ke
    fyp-strategy sebagai eksperimen, bukan jam tetap tanpa data.
  - §3.2 quirk libass FontSize/MarginV ~6,67x — **DIPERTAHANKAN [dari-repo]** +
    penjelasan PlayRes eksplisit di fase 2 (`PlayResX=1080`, `PlayResY=1920`
    agar FontSize = piksel nyata). Uji PlayRes belum dilakukan di audit ini
    `[perlu-verifikasi]`.

### 4.3 skills/clip-production/layouts.md (104 baris)
- **DIPERTAHANKAN [dari-repo]:** v3 split (gameplay 1080x1240 + facecam
  1080x680, crop ~1,59); vertical crop + `x` per klip setelah cek frame;
  "posisi facecam BERBEDA tiap video — selalu cek frame dulu".
- **DIUBAH:**
  - §3 **"Split bagi dua" BELUM DIPATOK** — "konfirmasi dengan contoh sebelum
    klip pertama (perlu dicek)". Ini BUKAN aturan; jangan definisikan sebagai
    aturan di refactor. Masuk daftar keputusan §12a.
  - Nilai `crop` manual per video (4 contoh facecam + 4 nilai `x`) → ganti
    deteksi facecam otomatis + reframe tracking (sesuai §5.1 prompt), dengan
    contoh manual dipertahankan sebagai fallback.
  - Tidak ada: layout 16:9 + background blur; gameplay penuh + facecam kecil;
    decision tree kapan pakai layout apa.

### 4.4 skills/clip-production/transitions.md (192 baris)
- **DIUBAH (bug, §3):** §4 flash/dip (T1/T1b → pakai drawbox F1/F1b);
  §5 shake (T2 → crop+scale F2 + segmentasi); §3 speed ramp (T5 → tambah
  `atrim`+`asetpts` F5); §2 zoompan (T3 → label `[perlu-verifikasi]`,
  promosikan alternatif).
- **DIPERTAHANKAN:** katalog 12 transisi + matriks rasa/durasi/kapan dipakai;
  prinsip "1 transisi per ~5 detik, 2–3 gaya per video"; "transisi mengikuti
  beat"; tabel SFX per transisi; aturan Whop (audio live utuh, teks wajib
  terbaca, tanpa watermark); checklist sebelum render.
- **CATATAN:** snippet Remotion §"Resep Remotion" memakai `frame`/`fps`
  tanpa konteks komponen — ilustratif saja, bukan contoh yang bisa di-render
  `[dari-repo]`. Di refactor, pindah ke file contoh yang bisa di-render.
- **KONTRADIKSI SEMU:** "Potong tiap 1–2 detik" (editing-advanced prinsip 1)
  vs "1 transisi per ~5 detik" di sini — bukan kontradiksi (potongan ≠
  transisi), tapi rawan salah baca; jelaskan bedanya di refactor.
- Angka "caption minimal 350px di atas bawah frame" (paragraf akhir) vs
  editing-advanced "360–420px" — kira-kira konsisten, tapi dua angka berbeda;
  samakan ke satu sumber kebenaran (§5).

### 4.5 skills/editing-advanced/SKILL.md (1.022 baris / 56.233 byte)
- **DIPERTAHANKAN:** 16 teknik (a)–(p) + §7 storytelling 3D + §8 resep
  problem→solusi; metode lingkaran hijau + zona caption y1500–1560 (dengan
  batasan §10); karaoke ganti warna saja (tanpa blink/pop-in); SFX transisi
  (o) + matched SFX (p) beserta sintesis ffmpeg yang teruji di repo;
  §5 batasan/kejujuran Remotion (rotoscope, 3D camera, dsb.); §6 referensi
  5 video publik (URL lengkap, terverifikasi ada).
- **DIUBAH:**
  - **Pecah** (target ≤300 baris SKILL.md + `references/` per teknik).
  - §9 judul **"(bukti)" → "anekdot"**: skor 70→75→77→78 dari SATU reviewer,
    4 video, tanpa kontrol — BUKAN bukti. Label anekdot + tambah rubrik
    review kuantitatif 0–5 (hook, kepadatan visual, keterbacaan caption,
    audio, payoff).
  - (l) zona caption: samakan dengan safe zone platform terbaru (§10) +
    dua preset (Shorts-only vs cross-post) — lihat §12e.
  - Tiap teknik wajib punya: kapan TIDAK dipakai, biaya/efort, risiko visual,
    versi ffmpeg DAN Remotion yang berjalan.
  - Matriks keputusan (jenis konten × tujuan retention → 2–3 teknik).
  - "pemilik" muncul belasan kali (screenshot pemilik, review pemilik) →
    ganti "reviewer" + config.

### 4.6 skills/youtube-clipping/SKILL.md (133 baris)
- **DIPERTAHANKAN [dari-repo]:** alur riset 6 langkah; Whisper `base` cari
  momen + `small` untuk timing final; window harus memuat busur lengkap
  (hook–isi–penutup); serah terima ke produksi (§7, format `moments.json`
  direncanakan di fase 2).
- **DIUBAH:**
  - §2 heatmap "metode perlu dicek" → **TERTUTUP [teruji]** (§3.6): prosedur
    `yt-dlp --dump-json` + sort `value` desc.
  - "Window 40–47 detik" (3 kemunculan + intro) → default fleksibel (§7).
  - §4 contoh spesifik (ID video + views "terverifikasi 3 Des 2026") →
    contoh generik + lampiran contoh bertanggal. Views berubah tiap hari.
  - §5 "Semua 10 Shorts yang di-upload 3 Des lolos copyright check" → pindah
    ke lampiran bertanggal; tambah bagian hak cipta terbaru (transformatif,
    atribusi, risiko reused/unoriginal content) `[perlu-verifikasi]` sumber
    resmi.
  - Tambah rubrik skor kandidat momen (7 kriteria, §5.3 prompt) + window
    adaptif (batas kalimat/beat, pre-roll/trim).

### 4.7 skills/remotion-shorts/SKILL.md (175 baris)
- **DIPERTAHANKAN:** aturan scene "ganti scene = ganti gambar yang
  benar-benar berbeda"; karaoke ≤5 kata/chunk; verifikasi frame wajib
  sebelum upload; upload PRIVATE dulu + review; peringatan lisensi Piper
  `news_tts` non-komersial; perangkap timing kata Whisper 16 kHz (melar
  1,378x bila 22,05 kHz) + resample + teks tampilan dari naskah asli
  `[dari-repo]`.
- **DIUBAH:**
  - **KEDALUWARSA PARSIAL:** workflow narasi di lapangan SUDAH PINDAH ke
    ElevenLabs (voice Senandika) untuk video Gen Z v3 (3 Des 2026) — skill
    ini masih menulis Piper sebagai satu-satunya narasi dan tidak menyebut
    ElevenLabs sama sekali. Tambah tabel TTS (Piper vs ElevenLabs vs
    alternatif) + peringatan lisensi voice.
  - Versi tool tanpa `last_verified`: Remotion 4.0.548, Node v24.22.1,
    npm 10.9.4, ffmpeg 8.1.2, Playwright `chromium_headless_shell-1255`.
  - Path/lingkungan: `~/tts/`, `~/.cache/ms-playwright/`, "DIBLOKIR proxy VM"
    (2x), "Bekerja di VM" → config/troubleshooting, bukan teks skill.
  - "pemilik" (review/approve) → "reviewer".
  - Tambah: template proyek Remotion yang bisa di-clone + benar-benar
    ter-render; rumus naskah (hook ≤3 dtk, open loop, payoff, ending loop);
    `sources.md` per video (lisensi tiap gambar); music bed berlisensi +
    ducking; checklist anti-konten-template-repetitif (risiko tidak orisinal).

### 4.8 skills/whop-clip-ship/SKILL.md (410 baris)
- **DIPERTAHANKAN [dari-repo]:** alur 6 langkah; daftar akun Whop vs Content
  Rewards TERPISAH (jebakan #1, sudah benar); sign-in langsung di
  contentrewards.com/login (iframe TIDAK BISA); kode 5 menit + pengirim
  berbeda (no-reply@whop.com vs noreply@contentrewards.com); verifikasi IG
  via kode bio + hapus setelah verifikasi; aturan keras "jangan klaim palsu
  di formulir" (§3.3); clip picker YouTube fallback tempel URL; troubleshooting
  §6.1–§6.8; Aturan Emas README.
- **DIUBAH:**
  - Pecah (>300 baris): alur + referensi akun + troubleshooting.
  - §3.2 "Prioritas yang terbukti" — kata "terbukti" tanpa data (anekdot
    1 orang); label ulang.
  - Tambah: kalkulator kelayakan campaign; preflight compliance
    machine-readable; tracker submission (CSV/JSON); keamanan OTP eksplisit
    (agent tidak menyimpan/menebak/mengirim ulang kode; login oleh pemilik akun).
  - "pemilik akun" (login QR TikTok, checkpoint) → pertahankan maknanya,
    rapikan ke config (login selalu oleh pemilik akun, bukan agent).

### 4.9 skills/whop-clip-ship/campaign-rules.md (264 baris)
- **DIPERTAHANKAN:** tabel perbandingan + perhitungan ambang views (dapat
  diperiksa ulang — 1.500/2.000/300.000/133.333/66.667 views semua benar
  hitungannya); aturan DO/DON'T Mumford (audio live!) + Ella (1 klip =
  1 platform) + Slash (apply-only, syarat 200rb+ views/bulan); catatan
  Ella 2.000 vs 1.500 views (kedua angka di brief, patuhi 2.000 —
  keputusan didokumentasikan dengan baik); peringatan "brief setelah join
  adalah sumber terbaru".
- **DIUBAH:**
  - **Mumford deadline 31 Mei 2026 LEWAT** (tabel §1 + §3) — pindah ke
    `archive/` atau re-verifikasi live; jangan tampil sebagai aturan aktif.
  - Budget Mumford $12.000 vs $12.431 saat join — selisih $431
    `[perlu-verifikasi]` ke halaman campaign live.
  - Ella: deadline + creators masih "perlu dicek di campaign" (sejak 3 Des).
  - Slash: semua "perlu dicek", belum pernah join — tetap kandidat atau arsip
    (§12c).
  - Tambah `last_verified` + `expires` per campaign + template aturan campaign
    baru.
  - Potensi benturan: Mumford "format Overlays WAJIB" vs "posting di halaman
    sendiri: hapus layer Clip Ship" — repo sudah menulis "periksa brief";
    tegaskan prioritas brief di refactor.

---

## 5. Duplikasi — peta satu sumber kebenaran

| Aturan yang diulang | File-file | Rencana |
|---|---|---|
| Copyright / transformatif / Content ID | clip-production §7; youtube-clipping §5; whop SKILL §6.6 + §7; campaign-rules §2.2 + §3.3 | Satu sumber: `references/policies.md`; sisanya menautkan |
| Jadwal posting 07:00 + 19:00 WIB, 2x/hari + Reels jam sama | clip-production §6.3; youtube-clipping §6 | Pindah ke `fyp-strategy/` sebagai eksperimen terukur |
| Pembagian channel (Inggris / Indonesia / Clip Ship) | clip-production intro; youtube-clipping §6 | Pindah ke `config.example.yaml` |
| Standar subtitle (Montserrat ExtraBold, FontSize=13, MarginV 50/85) | clip-production §3; layouts.md intro; editing-advanced (l); transitions.md (rujukan) | Satu preset caption di `clip-production/` (ASS PlayRes eksplisit) |
| Aturan umum Whop (wajib/dilarang) | whop SKILL §7; campaign-rules §2 — hampir verbatim | Satu sumber di `campaign-rules.md`; SKILL.md menautkan |
| Folder Overlays (13 format + Drive link) | whop SKILL §5; campaign-rules §6 — hampir verbatim | Satu sumber di `campaign-rules.md` |
| Cara submit (clip picker → tempel URL → catat ID) | whop SKILL Langkah 5; campaign-rules §7 | Satu sumber di SKILL.md; campaign-rules menautkan |
| SFX transisi | transitions.md §SFX; editing-advanced (n)/(o)/(p) | Tumpang tindih, bukan duplikat penuh — rapikan batasnya: transitions = katalog + mixing; editing-advanced = kapan pakai + emosi |
| Safe zone caption (350px vs 360–420px) | transitions.md (paragraf akhir); editing-advanced (l) + §4 | Samakan ke satu angka + sumber (§10) |

---

## 6. Konten kedaluwarsa (per 3 Des 2026)

| Item | Lokasi | Status |
|---|---|---|
| Deadline Mumford 31 Mei 2026 | campaign-rules.md §1, §3 | **LEWAT 6 bulan** — arsip / re-verifikasi (§12c) |
| Budget Mumford $12.000 vs $12.431 saat join | campaign-rules.md §1, §3 | Selisih $431 `[perlu-verifikasi]` |
| Contoh video/ID/views "terverifikasi 3 Des 2026" | youtube-clipping §4 | Views berubah harian — jadi lampiran bertanggal |
| "Semua 10 Shorts 3 Des lolos copyright check" | youtube-clipping §5 | Klaim bertanggal — lampiran |
| yt-dlp v2026.11.23 | clip-production §1 | Tanpa `last_verified` |
| Remotion 4.0.548, Node v24.22.1, npm 10.9.4, ffmpeg 8.1.2, Playwright chromium_headless_shell-1255 | remotion-shorts | Tanpa `last_verified` |
| Skor review §9 (70→75→77→78) | editing-advanced §9 | Bukan kedaluwarsa — tapi label "(bukti)" salah; jadi "anekdot" |
| Narasi Piper-only (ElevenLabs sudah dipakai lapangan) | remotion-shorts | Kedaluwarsa parsial (§4.7) |
| "Review 24–48 jam", "views dihitung setelah disetujui" | whop SKILL §1, §6; campaign-rules §1 | `[dari-repo]` — cek ulang di brief berikutnya |

---

## 7. Kontradiksi & ambiguitas

1. **"40–47 detik" (5 kemunculan: clip-production intro, youtube-clipping
   intro/§1/§3, README).** CATAT: itu panjang window klip NYATA
   (Speed/MrBeast/Windah), BUKAN aturan baku platform. Jangan tulis sebagai
   aturan kaku. Rencana: default awal untuk klip stream/challenge; patuhi
   minimum campaign (Whop min 8 dtk) dan maksimum platform (Shorts 3 mnt).
2. **"Split bagi dua" belum dipatok** (layouts.md §3). Bukan aturan — lihat §12a.
3. **Heatmap "perlu dicek" — TERTUTUP [teruji]** (§3.6).
4. **FontSize=13 + PlayRes default libass 384x288** — quirk `[dari-repo]`
   dipertahankan; uji ASS PlayRes eksplisit di fase 2 `[perlu-verifikasi]`.
5. **"1 transisi per ~5 detik" vs "potong tiap 1–2 detik"** — bukan kontradiksi
   (potongan ≠ transisi); jelaskan di refactor.
6. **Ella 2.000 vs 1.500 views** — kedua angka ada di brief; repo sudah
   memutuskan patuhi 2.000. Pertahankan keputusan + catat sumbernya.
7. **Mumford Overlays WAJIB vs "hapus layer Clip Ship"** — potensi benturan;
   brief menang (sudah tertulis, tegaskan).
8. **"Prioritas yang terbukti" (whop §3.2)** — anekdot, bukan bukti; label ulang.

---

## 8. Keputusan: dipertahankan / dibuang / diubah

### DIPERTAHANKAN (pengetahuan lapangan — jangan dibuang)
Perangkap yt-dlp §2.2 (a)–(e); SABR 616/AV1/`--concurrent-fragments`;
Whisper 16 kHz (melar 1,378x) + `small` vs `base` ~4,5 dtk; quirk libass
~6,67x; render detached + kill by PID; verifikasi frame; alur Whop/Content
Rewards (daftar akun terpisah, login langsung, kode 5 menit, clip picker
fallback URL); Aturan Emas; "ganti scene = ganti gambar"; metode lingkaran
hijau + zona caption (Shorts organik); karaoke ganti warna saja; SFX (o)/(p)
+ sintesis ffmpeg; heatmap peak 11759–11935 (kini `[teruji]`); peringatan
lisensi Piper `news_tts`; §5 editing-advanced (batasan Remotion).

### DIBUANG
- Klaim README "sudah terverifikasi di lapangan" (terbukti salah untuk 3 resep).
- Resep flash/dip `fade in + fade out` (diganti drawbox).
- Resep speed ramp tanpa `atrim` (diganti versi F5).
- One-liner shake tanpa `scale` dan tanpa segmentasi.
- Label "(bukti)" di editing-advanced §9.
- Kata "terbukti" tanpa data (whop §3.2).
- Folder lokal basi `shopee-affiliate/` + `social-engagement/` (§13) —
  sudah dihapus dari main, jangan dibawa ke refactor.

### DIUBAH (ringkas — detail di §5 prompt)
- Semua SKILL.md: frontmatter `name`/`description`/`version`/`last_verified`;
  struktur seragam (Tujuan → Kapan dipakai → Input → Langkah → Output &
  kriteria lulus → Perangkap → Referensi); ≤300 baris; detail ke `references/`.
- `editing-advanced`: pecah 1.022 → SKILL.md + `references/<teknik>.md` +
  `recipes/`; tambah matriks keputusan + rubrik kuantitatif.
- `clip-production`: pipeline berurutan + `scripts/` (fetch, transcribe,
  make_ass, render, loudnorm); preset caption ASS PlayRes eksplisit.
- `transitions.md`: resep diperbaiki + kolom `status: teruji`; matriks
  transisi→emosi; SFX kit + ducking + `volumedetect`.
- `youtube-clipping`: prosedur heatmap teruji + rubrik skor momen + output
  `moments.json` + window adaptif.
- `remotion-shorts`: template proyek bisa di-clone + ter-render; tabel TTS;
  `sources.md` per video.
- `whop-clip-ship`: pecah 410 baris; kalkulator campaign; preflight
  compliance; tracker submission; `campaign-rules.md` + `archive/` +
  template campaign baru.
- Baru: `fyp-strategy/` (hook library, retention, metadata sebagai eksperimen,
  kepatuhan) → `clip-qa-gate/` (qa_check.py + contact sheet + rubrik) →
  `clip-performance-loop/` (metrik + analisis mingguan).
- Fondasi dulu (§9 prompt langkah 2): `references/platform-specs.md`,
  `references/policies.md`, `config.example.yaml`, `scripts/lint_skills.py`.

---

## 9. Data pribadi / environment di skill (harus dibersihkan)

| Temuan | Lokasi | Rencana |
|---|---|---|
| `<your-email>` | clip-production:11 | → `config.example.yaml` |
| `PYTHONPATH=/home/hatch/.local/lib/python3.12/site-packages` | clip-production:33 | → config (variabel environment) |
| `~/tts/`, `~/.cache/ms-playwright/`, `chromium_headless_shell-1255` | remotion-shorts | → config + prasyarat generik |
| "DIBLOKIR proxy VM" (2x), "Bekerja di VM" | remotion-shorts | → troubleshooting generik (tanpa menyebut VM/proxy tertentu) |
| "pemilik" (24 kemunculan di repo) | editing-advanced, remotion-shorts, whop-clip-ship, clip-production, README | → "reviewer" / "pemilik akun" generik; identitas channel ke config |
| Nama channel placeholder ("channel klip Inggris kamu", dst.) | clip-production, youtube-clipping, remotion-shorts | → `config.example.yaml` |

**Verifikasi de-identifikasi:** tidak ada email/nama akun/nama channel pribadi
asli di main (grep 0 untuk pola email; yang ada hanya placeholder generik di
atas). Nama kreator publik sebagai CONTOH (IShowSpeed, MrBeast, Windah
Basudara, marksoy, Gaku Lange, WarStoriesID, Nike) diizinkan tetap sebagai
contoh, sesuai aturan repo.

---

## 10. Spesifikasi platform — hasil riset web (3 Des 2026)

> Angka-angka ini untuk `references/platform-specs.md` (fase 2). Semua URL +
> tanggal verifikasi dicatat di sini; JANGAN tulis `platform-specs.md` dulu
> sebelum go-ahead.

### 10.1 Durasi maksimum (terverifikasi 3 Des 2026)
| Platform | Maksimum | Sumber |
|---|---|---|
| YouTube Shorts | **3 menit** (upload ≥15 Okt 2024; square/vertikal) | https://support.google.com/youtube/answer/15424877 (resmi; dibaca 3 Des 2026) |
| TikTok — rekam di app | 10 menit | TikTok Help Center, Camera tools (via https://www.hubstudio.ai/resources/insights/tiktok-video-specs, dibaca 8 Okt 2026) |
| TikTok — upload file di app | 60 menit (tergantung akun) | sumber sama |
| TikTok — Studio web | **30 mnt (Help Center) vs 60 mnt (Creator Academy)** — dua halaman resmi BERBEDA | https://dev.to/deepege/how-long-can-tiktok-videos-be-in-2026-limits-for-the-app-web-schedulers-and-ads-4jpp (8 Nov 2026) |
| TikTok — Content Posting API | 3 mnt (semua kreator); 5/10 mnt (sebagian akun) | TikTok for Developers (via dev.to di atas) |
| TikTok — iklan in-feed | 10 mnt, ≤500 MB, ≥516 kbps, min 540×960 | TikTok Ads Help (Juni 2026; via https://huggingface.co/blog/Jacob123222/tiktok-video-size, 13 Nov 2026) |
| Instagram Reels — di app | **20 menit** (rollout bertahap; sebagian akun masih 3 mnt) | Instagram Help Center (via https://www.feedhive.com/blog/instagram-reels-length, 17 Nov 2026; https://buffer.com/resources/instagram-reels-length/, Nov 2026) |
| Instagram Reels — direkomendasikan ke non-follower | **≤3 menit** (sejak 21 Jan 2025; >3 mnt hanya ke follower) | sumber sama |
| Instagram Reels — via API | 3 dtk–15 mnt, ≤300 MB | Meta developer docs (via feedhive, 17 Nov 2026) |

**Implikasi:** "40–47 detik" repo BUKAN batas platform — Shorts mengizinkan
s.d. 3 mnt, Reels s.d. 20 mnt. Durasi mengikuti isi (prompt §4.3).

### 10.2 Safe zone (3 Des 2026) — ADA KONFLIK, baca dengan teliti
**Semua angka resmi adalah template IKLAN, bukan organik.** TikTok/IG/YouTube
tidak mempublikasikan safe zone organik dalam piksel.

| Platform | Template iklan (1080×1920) | Organik terukur | Sumber |
|---|---|---|---|
| TikTok | atas 240, bawah 660, kiri/kanan 120, kolom tombol 180px (x780–960) dari y840 | ~atas 200, bawah 334, kiri 86, kanan 140 | Template TikTok 720×1280 (Apr 2025) via https://primores.org/wiki/marketing/short-form-video-safe-zones/ (4 Nov 2026); organik via https://adchecklab.com/articles/tiktok-safe-zone-dimensions-2026 |
| YouTube Shorts | atas 288 (15%), bawah 672 (35%), kiri 48, kanan 192 → aman x48–888, y288–1248 | atas ~120–180, bawah ~300–350, kanan ~96–120 (ANTAR-SUMBER BERBEDA) | Google Ads Help vertikal 9:16 via https://www.revid.ai/youtube-shorts-safe-zone (13 Okt 2026) + https://primores.org (4 Nov 2026); organik via https://postplanify.com/tools/youtube-shorts-safe-zone-checker |
| Instagram Reels | atas 14% (~269), bawah 35% (~672), sisi 6% (~65) | `[perlu-verifikasi]` | Meta Reels ads guide via https://primores.org (4 Nov 2026) |
| Cross-post aman bersama | **x120–888, y288–1248** (menyempit ke x120–780 di bawah y840) | — | https://primores.org (4 Nov 2026) |

**KONFLIK dengan aturan repo [teruji vs dari-repo]:** zona caption repo
(tepi bawah y1500–1560, PASS s.d. 1600, judul Shorts ~y1620) **konsisten
dengan pengukuran organik Shorts**, tapi **MELANGGAR safe zone template
iklan** (aman hanya s.d. y1248). Untuk cross-post, caption di y1500–1560
jatuh di dalam area caption TikTok organik (~334px → aman s.d. y1586, masih
lolos tipis) tapi di DALAM area bawah template iklan TikTok (660px → aman
s.d. y1260, GAGAL). Keputusan di §12e.

### 10.3 Loudness (3 Des 2026)
- Target kerja umum: **-14 LUFS integrated, true peak ≤ -1 dBTP**
  (YouTube/TikTok/Reels) — `[perlu-verifikasi]` sebagai "resmi":
  YouTube TIDAK mempublikasikan target resmi (hanya menurunkan video yang
  lebih keras); TikTok/IG tidak ada spek publik sama sekali ("common
  practice"). Sumber: https://audiopod.ai/blog/creator-audio-loudness-best-practices-every-platform;
  https://www.nexivo.org.in/posts/ffmpeg-loudnorm-two-pass-14-lufs/
  (loudnorm dua-pass, ffmpeg 6.1 — perintah teruji di sumber, belum diuji
  ulang di audit ini); https://flf.studio/tools/audio-lufs-loudness-normalization-calculator/
  (tabel 2026–2027: YouTube/Shorts/Reels/TikTok −14 LUFS / −1,0 dBTP / LRA 5–9 LU).

### 10.4 Catatan kepatuhan baru dari riset
- Shorts **>1 menit + klaim Content ID aktif**: SEBELUM 24 Sep 2026 diblokir
  global; SEJAK 24 Sep 2026 tidak lagi auto-block (support.google.com
  answer 15424877). Klip Clip Ship umumnya <1 menit → tidak terdampak,
  tapi catat di `policies.md`.
- TikTok/Reels/Shorts TIDAK mempublikasikan angka bitrate/batas ukuran
  organik — `[perlu-verifikasi]` (§11).

---

## 11. Daftar `[perlu-verifikasi]` (terbuka untuk fase 2)

| # | Item | Yang dibutuhkan untuk menutup |
|---|---|---|
| 1 | Zoompan `d=1` di footage nyata (gerakan cepat / 60fps / sumber panjang) | Render 1 segmen nyata, ukur frame-diff + tonton |
| 2 | Quirk libass: ASS `PlayResX=1080`/`PlayResY=1920` eksplisit → FontSize = piksel nyata? | Render ASS uji, ukur tinggi teks di frame |
| 3 | Safe zone ORGANIK per platform (angka antar-sumber berbeda) | Screenshot HP di aplikasi Shorts/TikTok/Reels, ukur overlay |
| 4 | Bitrate + batas ukuran file per platform (organik) | Sumber resmi / uji upload |
| 5 | Mumford: deadline/budget/sisa budget live — masih aktif? | Buka halaman campaign live |
| 6 | Ella: deadline + creators live | Buka halaman campaign live |
| 7 | Slash: masih apply-only + syarat 200rb+ views/bulan berlaku? | Buka halaman campaign / ajukan |
| 8 | Aturan monetisasi reused/unoriginal content terbaru (YouTube) | Sumber resmi YouTube |
| 9 | TikTok Studio web: 30 vs 60 menit (dua halaman resmi berbeda) | Cek kedua halaman resmi |
| 10 | −14 LUFS sebagai target RESMI TikTok/IG | Sumber resmi (kemungkinan tidak ada — catat sebagai praktik) |
| 11 | Montserrat "61% dari 2 juta video / 34,8% Submagic Okt–Nov 2026" | Sumber asli statistik |
| 12 | Versi tool terbaru saat refactor (Remotion, Node, yt-dlp) | Cek rilis terbaru |
| 13 | Durasi minimum efektif Shorts untuk distribusi (<15 dtk?) | Data / uji |
| 14 | "Review 24–48 jam" + "views dihitung setelah disetujui" Whop | Brief campaign berikutnya |
| 15 | Apakah `fadewhite`/`fadeblack` xfade punya masalah serupa? | Uji xfade fadewhite/fadeblack (bukan fade in/out) |

---

## 12. Keputusan yang butuh pemilik repo (RAMS) — JANGAN lanjut refactor sebelum ini dijawab

### (a) Layout "split bagi dua" yang persis — BELUM PERNAH DIPATOK
JANGAN definisikan sebagai aturan di refactor sebelum ada contoh. Draft/proposal
audit (pilih satu):
1. **Opsi 1 (rekomendasi audit):** dua panel 1080x960 atas+bawah, masing-masing
   full-width, pembicara tampil penuh; garis pemisah tipis; caption di panel
   bawah (zona caption Shorts-organik) — paling sederhana, paling sesuai
   "bagi dua horizontal atas+bawah, tiap orang tampil penuh".
2. Opsi 2: panel atas 1080x1240 + bawah 1080x680 (mirip v3, tapi tanpa gameplay —
   dua pembicara).
3. Opsi 3: panel atas/bawah + teks hook besar di tengah sebagai pemisah.
**Butuh dari Rams:** contoh video/klip referensi (atau pilih opsi 1 untuk diuji
di 1 klip podcast dulu, baru dipatok).

### (b) Workflow PR vs push langsung ke main
- **Opsi PR (rekomendasi audit + perintah prompt §9.6):** branch
  `upgrade/skills-v2`, 1 commit per skill, PR dengan ringkasan + bukti uji +
  daftar `[perlu-verifikasi]`. Alasan: perubahan besar (8 skill + 3 baru);
  Rams dapat me-review sebelum merge.
- Opsi push langsung: seperti biasa selama ini (cepat, tapi tanpa titik review).
**Butuh dari Rams:** pilih PR atau push langsung.

### (c) Campaign kedaluwarsa mana yang diarsipkan
- **Mumford:** deadline 31 Mei 2026 LEWAT + budget selisih $431 — rekomendasi
  audit: pindah ke `archive/` + re-verifikasi live SEBELUM dipakai lagi.
- **Ella:** deadline/creators tidak diketahui — cek live dulu, baru putuskan
  arsip/aktif.
- **Slash:** belum pernah join; syarat 200rb+ views/bulan belum terpenuhi —
  tetap kandidat aktif ATAU arsip sampai ada halaman yang memenuhi syarat?
**Butuh dari Rams:** putuskan per campaign (arsip / cek-live-dulu / tetap aktif).

### (d) Durasi klip — tetap fleksibel per konten?
Rekomendasi audit: **YA, fleksibel.** "40–47 detik" jadi default awal untuk
klip stream/challenge (BUKAN aturan kaku); patuhi minimum campaign (Whop min
8 dtk) dan maksimum platform (Shorts 3 mnt); potong sependek mungkin tanpa
merusak busur cerita. **Butuh dari Rams:** setuju / atau tetapkan rentang lain.

### (e) Safe zone caption — Shorts-only vs cross-post
- **Opsi A (rekomendasi audit):** dua preset — "Shorts-only" (tepi bawah
  y1500–1560, seperti sekarang) + "cross-post" (tepi bawah ≤1248, aman di
  TikTok/Reels/Shorts). Default = cross-post bila klip tayang di >1 platform.
- Opsi B: pertahankan y1500–1560 untuk semua (risiko ketutup UI di TikTok/Reels).
- Opsi C: pindah semua ke y≤1248 (aman di mana-mana, tapi caption lebih tinggi
  dari zona "tangan" yang sudah teruji di Shorts).
**Butuh dari Rams:** pilih A/B/C (atau beri contoh screenshot TikTok/Reels
sebagai patokan seperti metode lingkaran hijau).

### (f) Narasi Remotion — Piper tetap utama atau tambah ElevenLabs?
Fakta lapangan: video Gen Z v3 (3 Des 2026) sudah memakai ElevenLabs (voice
Senandika). Rekomendasi audit: tambah tabel TTS (Piper vs ElevenLabs vs
alternatif) + peringatan lisensi voice di `remotion-shorts/`.
**Butuh dari Rams:** setuju tambah ElevenLabs sebagai opsi resmi di skill?

### (g) Skor review §9 — pertahankan sebagai "anekdot" atau hapus?
Rekomendasi audit: pertahankan dengan label jujur "anekdot (1 reviewer,
4 video)" + tambah rubrik kuantitatif 0–5 sebagai pengganti bukti.
**Butuh dari Rams:** setuju / hapus skor dari skill.

### (h) Jadwal posting 07:00 + 19:00 — default operasional atau eksperimen?
Rekomendasi audit: tetap sebagai default sementara + pindah ke
`fyp-strategy/` sebagai variabel eksperimen (uji jam lain dengan sampel
minimum). **Butuh dari Rams:** setuju / tetapkan jam lain.

---

## 13. Selisih copy lokal vs main (peringatan)

- 9 file bersama **IDENTIK** (diff kosong) antara `~/workspace/clip-agent-skills/`
  dan main commit c1d53420.
- Copy lokal masih menyimpan **`skills/shopee-affiliate/` + `skills/social-engagement/`**
  (SKILL.md + linktree.md) yang **SUDAH DIHAPUS dari main** (commit 5c229dcc,
  3 Des 2026 — repo split ke affiliate-social-skills). JANGAN edit dari copy
  lokal tanpa sinkronisasi — hapus folder basi di lokal atau `git pull`.
- `docs/AUDIT.md` ini hanya ada lokal sampai diputuskan (tidak di-push).

---

## 14. Batasan audit ini (kejujuran)

- Uji ffmpeg memakai **input sintetis** (testsrc/sine), bukan footage nyata —
  angka luma mutlak (127/255) tergantung sumber; yang diuji adalah BENTUK
  bug-nya, bukan angka luma footage asli.
- Uji zoompan hanya pada 1 segmen sintetis 2 dtk — jitter pada footage nyata
  belum bisa dipastikan (§11.1).
- Riset web memakai hasil pencarian 3 Des 2026 — angka platform bisa berubah;
  semua URL + tanggal dicatat di §10 untuk pengecekan ulang.
- Audit ini TIDAK mengubah satu pun file skill, TIDAK membuat branch/PR,
  TIDAK push — sesuai §9 prompt langkah 1 (audit → tulis AUDIT.md → BERHENTI).

---

## 15. Koreksi 4 Des 2026 — cek live campaign (addendum)

**Rekomendasi audit §12(c) DITARIK sebagai salah.** Audit merekomendasikan
arsip Mumford (deadline brief 31 Mei 2026 sudah lewat 6 bulan; selisih budget
repo $12.000 vs $12.431 saat join). Cek live halaman publik Content Rewards
(4 Des 2026, 00:10 WIB, tanpa login) membuktikan ketiganya MASIH AKTIF:

- **Mumford**: AKTIF ("Menerima klip", diluncurkan 1 minggu lalu). $2/1K,
  min $3, maks $600/klip. Anggaran terpakai $2.782/$12.431, SISA $9.649.
  58 kreator (naik dari 56 saat join). **Deadline TIDAK tercantum di halaman
  campaign** — brief lama menyebut 31 Mei 2026 (atau sampai anggaran habis),
  TAPI campaign-nya live dan menerima klip + budget terus terpakai ($2.693 →
  $2.782 dalam sehari). Jadi tanggal 31 Mei 2026 di brief itu TIDAK BISA
  DIPAKAI sebagai dasar arsip. Status di `campaign-rules.md`: AKTIF,
  `last_verified: 2026-12-04`, deadline `[perlu-verifikasi]` (perlakukan
  sebagai "sampai anggaran habis" sampai ada bukti lain). Brief Google Doc
  dibaca ulang dan isinya TIDAK berubah (audio live, min 8 dtk, analitik
  setelah 1.500 views, maks 30% anggaran per clipper, 4 hashtag wajib).
  Selisih budget $12.000 vs $12.431 tertutup — angka live $12.431 yang benar.
- **Ella**: AKTIF (diluncurkan 2 bulan lalu). $3/1K, min $4,50, maks $400/klip.
  Terpakai $1.666/$4.144, SISA $2.478. 30 kreator (naik dari 29). Deadline:
  tidak ada tanggal di halaman campaign maupun brief. AKTIF,
  `last_verified: 2026-12-04`.
- **Slash**: AKTIF (diluncurkan 3 hari lalu). $3/1K, min $6, maks $200/klip.
  Terpakai $1.060/$1.825, SISA $765. 5 kreator (sama seperti 3 Des). Syarat
  200rb+ views/bulan TIDAK BISA diverifikasi dari halaman publik (brief
  terkunci sampai diterima; pertanyaan screening hanya muncul di dialog
  aplikasi saat login). Tetap KANDIDAT, `[perlu-verifikasi]`, JANGAN klaim
  apa pun. Deadline tidak ditampilkan.

**Tidak ada campaign yang diarsip di ronde ini** — `archive/` di
`skills/whop-clip-ship/` dibuat kosong dengan struktur siap pakai. Status
join/submission akun sendiri + formulir aplikasi Slash TIDAK bisa dicek tanpa
login (bukan bagian cek ini).

**Temuan pasca-audit (4 Des 2026, uji end-to-end koordinator)** — bukan bagian
audit, didokumentasikan di `docs/TESTING.md` §1.2: loudnorm.sh verifikasi TP
tidak ditegakkan; codec AAC menaikkan TP ~0,3 dB; qa_check.py `check_ass`
mengabaikan Alignment; contact sheet `tile` tanpa label → 4/5 tile hitam;
frame akhir gagal diekstrak (durasi format vs stream video). Semua sudah
diperbaiki + diuji ulang sampai PASS 14/14.

---

## Addendum Fase 2 (v3.0.0 — 4 Des 2026)

> **Status:** addendum repo-level (§5.9) — HANYA MENAMBAH, tidak mengubah
> isi audit fase 1 di atas. Disusun dari file repo hasil Fase 2 +
> `docs/UPGRADE-PLAN.md` (§0 baseline, §1 gap, §7 keputusan) +
> `docs/RESEARCH-2026-12.md` (§1.7, §6) + `docs/TESTING.md`.
> Label fakta sama seperti audit fase 1: `[teruji]` = dijalankan/diukur;
> `[dari-repo]` = klaim lama, belum diuji ulang; `[perlu-verifikasi]` =
> belum bisa dipastikan. Tidak ada klaim jaminan FYP/viral di addendum ini.
>
> **Catatan proses:** Fase 2 dikerjakan agen paralel per skill + Wave C
> (clipkit) di branch `upgrade/skills-v3`. Selama penulisan addendum ini,
> agen Wave C mendaratkan `clipkit.py` + `references/clipkit.md` dan
> menaikkan `clip-production` 2.1.0 → 2.2.0 — versi di bawah sudah
> mencerminkan kondisi repo saat addendum ditulis, bukan saat tugas §5.9
> dibuka.

### A1. Perubahan per skill (versi lama → baru)

Baseline v2.0.0 dari UPGRADE-PLAN §0.1 (semua `last_verified: 2026-12-04`).

| Skill | v2 → v3 | Yang berubah (ringkas) |
|---|---|---|
| `clip-production` | 2.0.0 → **2.2.0** | SKILL.md 300 → 137 baris (detail pindah ke `references/`); orkestrator `clipkit.py` + `references/clipkit.md` (G1 — fetch → window → transcribe → deadair → hook → punch → reframe → caption → render → loop → loudnorm → qa → package; batch dari `moments.json`; resume; log per langkah); skrip baru `hook_reorder.py`, `remove_deadair.py`, `auto_punch.py`, `reframe.py`, `loop_ending.py`, `upload_package.py`; penekanan kata kunci caption + varian niche + pilih preset otomatis dari target platform (G5, D6); `references/encoding.md` (target export H.264 High 8 Mbps @30fps / 12 Mbps @60fps, AAC-LC 48 kHz 384 kbps, faststart) |
| `editing-advanced` | 2.0.0 → **2.1.0** | `styles/*.yaml` 5 preset (`podcast-clean`, `gaming-hype`, `fakta-listicle`, `musik-perform`, `storytelling` — pemetaan dari matriks, `[perlu-verifikasi]` di klip nyata); SFX kit rapi (`sfx/assets.yaml` + `synth_sfx.sh`, sumber Pixabay + Mixkit + Freesound-CC0, tiap file bermetadata lisensi); `scripts/pacing_report.py`; resep 3 → 7 (`recipes/`); 12 komponen Remotion ber-props di template (`KineticType`, `DynamicCaption`, `FactCard`, dst.) |
| `youtube-clipping` | 2.0.0 → **2.1.0** | `scripts/find_moments.py` multi-sinyal (G7): heatmap + energi audio + tawa/teriakan + kepadatan kata/intonasi + scene change (scenedetect) + komentar bertimestamp; bobot di `config.yaml` + `references/calibration.md` (prosedur kalibrasi dari performance-loop — bobot TIDAK dikarang, kalibrasi menunggu data); `references/moments-schema.md`; rubrik momen tambah dimensi orisinalitas (klip tanpa edit kreatif = risiko FYF-ineligible / YPP-reused, RESEARCH §1.3) |
| `remotion-shorts` | 2.0.0 → **3.0.0** | Komposisi 1 → 5 (`FactsShort` + `QuoteShort`, `RankingShort`, `StoryShort`, `ReactionOverlay`); `scripts/duck_music.py` (perbaiki ducking `sidechaincompress` yang terbukti lambat); `references/tts-id.md` (ElevenLabs utama; Piper `news_tts` DILARANG untuk konten monetisasi — non-komersial, RESEARCH §5.1) + `references/music-bed.md` + `references/formats.md`; `sync_words.py` model `small` diuji di audio TTS nyata (Piper 97 kata + ElevenLabs 98 kata, 0 warning — G11 **tertutup**, TESTING.md) |
| `fyp-strategy` | 1.0.0 → **2.0.0** | Hook library 11 → **33 pola** + 4 niche (reviewer: pemilik, D12); `scripts/score_hook.py` (checklist + 3 varian A/B, skor ≥60); `references/series-playbook.md` (episode 30–45 dtk, recap 2–3 dtk, cliffhanger spesifik, konversi Ep1→2 sebagai vital sign); `references/trend-research.md` + `metadata-playbook.md` + `experiment-playbook.md`; sinyal ranking resmi masuk sebagai FAKTA (RESEARCH §2.1–§2.2); ambang persen universal DIHAPUS/dilarang (tidak ada angka resmi — RESEARCH §2.4) |
| `clip-qa-gate` | 0.1.0 → **0.2.0** | Cek caption UKUR PIKSEL (render frame → deteksi area teks, bukan lagi estimasi ASS saja — G9); overlay mock UI TikTok/Reels/Shorts di contact sheet; cek hook heuristik + pacing (WARN saja, tidak pernah FAIL); cek keterbacaan; cek WARN "reused" (watermark orang lain / tanpa edit kreatif); definisi hitung RESMI (lihat A2) |
| `clip-performance-loop` | 0.1.0 → **0.2.0** | `scripts/import_metrics.py` (impor CSV YouTube Analytics / TikTok Studio / IG → normalisasi ke `metrics-log.csv`; mulai dari ekspor CSV manual, D5); `scripts/retention_curve.py` (kurva retensi → tandai drop-off → saran edit per detik); `analyze_metrics.py` diperluas (median + IQR, deteksi outlier pagar IQR 1,5x, uji antar varian, laporan mingguan Markdown); `winners.md` ditulis OTOMATIS begitu ada data nyata (status awal 4 Des 2026: 0 klip nyata, belum ada pemenang); target pembanding = median kanal sendiri |
| `whop-clip-ship` | 2.0.0 → **2.1.0** | Perbaiki bug watermark preflight (lihat A2); `campaign_calc.py` ROI = rentang 3 skenario (pesimis/realistis/optimis) vs jam kerja; tracker multi-akun `references/submission-tracker.csv` (kolom `account`, `submitted_at`, `review_status`, `payout_actual_usd`, `rejection_reason`) + baris nyata (Mumford "Here" + 3 Ella, 3 Des 2026); preflight tambah cek akun terhubung + duplikasi (baca tracker) + probe file nyata (ffprobe durasi/audio) |

Repo-level (G13): `tests/` pytest (18 file test; 257 fungsi test) + CI
`.github/workflows/ci.yml` (lint + pytest + cek tautan, jalan di PR) +
eval pemicu skill (`docs/EVAL.md` + `tests/test_eval.py` — 8/8 deskripsi
COCOK, 1 temuan xfail: `youtube-clipping` tidak menyebut `moments.json`)
+ test konsistensi antar-skill (`tests/test_cross_skill_consistency.py`)
+ lint diperluas (cek 6–8: label resep baru, `last_verified` >120 hari,
larangan klaim jaminan — `scripts/lint_skills.py`).

### A2. Bug yang ditemukan / diperbaiki di Fase 2

| # | Bug / temuan | Status |
|---|---|---|
| 1 | **Preflight watermark over-strict** (UPGRADE-PLAN §1.1.1): `preflight.py` FAIL untuk watermark apa pun kecuali `"none"` — termasuk `"clip-ship"`, padahal Ella mengizinkan watermark The Clip Ship (`campaign-rules.md` §4.2, §6). | **DIPERBAIKI [teruji]** — `ALLOWED_WATERMARKS` per-campaign (Ella: none+clip-ship; Mumford/Slash: none) + regression test (`tests/test_preflight.py`); `qa_check.py` `CAMPAIGN_WATERMARK_OK` sudah sama nilainya. CATATAN: komentar di `qa_check.py:169-172` masih menulis "preflight.py MASIH menolak 'clip-ship'" — komentar itu BASI (bug sudah diperbaiki) dan perlu dirapikan pemilik `clip-qa-gate`; isi map-nya sudah konsisten (diuji `tests/test_cross_skill_consistency.py`). |
| 2 | **Default preset caption tidak konsisten** (UPGRADE-PLAN §1.1.2): `make_ass.py --preset` default `shorts-only` (tepi bawah ~y1546) vs `qa_check.py --caption-preset` default `cross-post` (batas y1248) → klip render-default FAIL palsu di QA-default (dan sebaliknya lolos palsu di TikTok/Reels). | **DIPERBAIKI [teruji]** — kontrak preset D6: kedua default kini `cross-post`; `PLATFORM_PRESETS` identik di kedua file + `resolve_preset` berperilaku sama; dikunci `tests/test_cross_skill_consistency.py`. |
| 3 | **Hitung cek QA "14 cek" vs 16 nama** (UPGRADE-PLAN §1.1.3): prompt menyebut 14 cek; hitungan 16 berasal dari penghitungan ganda sub-cek (`check_container` = 5 sub-cek, `check_true_peak_and_clipping` = 2). | **DITETAPKAN [dari-repo]** — definisi resmi v0.2.0 (SKILL.md §3): satu cek = satu nama `check` di output JSON — run lengkap v2 = **14 nama**, v3 = **20 nama** (14 lama + 6 baru: caption piksel, keterbacaan, overlay UI, hook heuristik, pacing, compliance). Bukan bug — beda cara hitung, kini dipatok. |
| 4 | **Concat AAC priming** (temuan Fase 2, `hook-pacing-reframe.md:43`): merangkai segmen dengan encode per segmen mengakumulasi priming AAC — 3 segmen memberi selisih A/V 0,046 dtk. | **DIPERBAIKI [teruji]** — `hook_reorder.py` (+ `auto_punch.py`) merangkai timeline dulu lalu encode SEKALI (satu pass = tanpa akumulasi priming); diuji `tests/test_hook_reorder.py`. |
| 5 | **xfade margin 1 frame** (temuan Fase 2, `transitions.md` §1): `offset` + `duration` melewati durasi *frame-rounded* segmen pertama → `xfade` MEMBUANG segmen pertama. Teruji di klip nyata B1 60fps (rantai 2 xfade tanpa margin: video 7,03 dtk vs audio 10,09 dtk). | **DIPERBAIKI [teruji]** — aturan `offset` ≤ durasi_aktual − `duration` − 1/fps; `remove_deadair.py` menerapkan otomatis (offset = total − durasi − 1/fps, acrossfade d = durasi + 1/fps). |
| 6 | **Color flags ffmpeg 8.1.2 diabaikan** (temuan Fase 2, `render_clip.sh` + `encoding.md`): flag CLI `-color_primaries` / `-color_trc` DIABAIKAN ffmpeg 8.1.2 (stream tetap `unknown`) — colorspace bt709 tidak tercatat. | **DIPERBAIKI [teruji]** — untuk libx264 pakai `-x264-params colorprim=bt709:transfer=bt709:colormatrix=bt709` (teruji: ketiganya bt709); `-colorspace` tetap dipakai (berfungsi) + flag CLI dipertahankan untuk encoder HW. |
| 7 | **YuNet confidence di indeks salah** (RESEARCH §4.4, perangkap baru): di cv2 5.1.0, baris hasil YuNet berbentuk `[x, y, w, h, landmark×10, confidence]` — confidence ada di elemen TERAKHIR (indeks 14), bukan `f[4]` (itu koordinat landmark, 271,6 pada uji Lena). | **DIDOKUMENTASIKAN [teruji]** — `reframe.py` WAJIB membaca elemen terakhir sebagai skor (uji Lena: 1 wajah, skor 0,909, 0,09 dtk). |
| 8 | **faster-whisper API path-file RUSAK** (RESEARCH §4.1, konfirmasi ulang): `transcribe('/tmp/x.wav')` gagal (`TypeError: av.open() ... 'metadata_errors'` — PyAV tidak cocok dengan faster-whisper 1.2.1). | **WORKAROUND [teruji]** — decode via ffmpeg ke PCM 16 kHz mono numpy, lalu `transcribe(ndarray)`; skrip Fase 2 WAJIB memakai jalur numpy, bukan path file (sudah didokumentasikan di TESTING.md §3.1). |
| 9 | **Klaim prompt v3 yang dikoreksi Fase 0** (UPGRADE-PLAN §1.2): (a) "Hook library banyak contoh Inggris/placeholder" — TIDAK TERBUKTI (dari 11 pola: 9 Indonesia natural penuh, 0 Inggris penuh); kelemahan sebenarnya = jumlah + niche hilang. (b) Jumlah skill 8, bukan 9. | **DIDOKUMENTASIKAN** — tidak ada yang perlu diperbaiki di kode; dicatat agar tidak terulang. |

### A3. Status AUDIT §11 (15 item `[perlu-verifikasi]`) — setelah Fase 1

Ringkasan RESEARCH §6 (riset Fase 1, 4 Des 2026): **tertutup penuh 6,
tertutup-sebagian 6, tetap terbuka 3.** Fase 2 TIDAK mengubah status
riset ini — yang berubah hanya uji klip nyata Fase 3 yang bisa menutup
sisanya (lihat A4).

| # | Item | Status akhir Fase 1 |
|---|---|---|
| 1 | Zoompan `d=1` di footage nyata | Tetap terbuka — hanya tertutup via uji klip nyata Fase 3 |
| 2 | Quirk libass ASS PlayRes eksplisit | **TERTUTUP** (TESTING.md §3.1: FontSize=88 → cap 43 px; MarginV=672 → tepi bawah glyph y1223 ≤1248) |
| 3 | Safe zone ORGANIK per platform | **TERTUTUP-SEBAGIAN** — Shorts organik ada pengukuran Nov 2026 (Fernya, iOS v21.44.4: atas ~221, bawah ~317, kanan ~135 — "preliminary estimate"); TikTok/Reels organik tetap terbuka |
| 4 | Bitrate + batas ukuran file (organik) | **TERTUTUP-SEBAGIAN** — bitrate rekomendasi YouTube + batas file TikTok Studio web & YouTube terverifikasi; TikTok/IG organik tetap terbuka |
| 5 | Mumford: deadline/budget/sisa live | **TERTUTUP** (cek live 4 Des 2026 00:10: AKTIF, sisa $9.649, 58 kreator; "31 Mei 2026" TIDAK BISA dipakai sebagai deadline — §15) |
| 6 | Ella: deadline + creators live | **TERTUTUP** (cek live 4 Des: AKTIF, sisa $2.478, 30 kreator; tanpa deadline) |
| 7 | Slash: apply-only + syarat 200rb+ views/bulan | **TERTUTUP-SEBAGIAN** (cek live 4 Des: AKTIF, sisa $765, 5 kreator; syarat 200rb+ tetap tidak bisa diverifikasi dari halaman publik — brief terkunci) |
| 8 | Aturan monetisasi reused/unoriginal terbaru | **TERTUTUP** (halaman resmi YouTube dibaca langsung, RESEARCH §1.3: "inauthentic content" 15 Jul 2025; TikTok CG 24 Sep 2026; IG 30 Apr 2026) |
| 9 | TikTok Studio web 30 vs 60 mnt | **TERTUTUP-SEBAGIAN** (konflik diverifikasi masih ada; aturan praktis: rencanakan upload web ≤30 mnt dan <10 GB) |
| 10 | −14 LUFS sebagai target RESMI TikTok/IG | **TERTUTUP-SEBAGIAN** (YouTube −14 LUFS terverifikasi sebagai preferred level; TikTok/IG tetap praktik umum — jangan tulis "resmi" di skill) |
| 11 | Montserrat "61% / 34,8%" | **TERTUTUP** (RESEARCH §3.4 — kedua angka bersumber dari Submagic; jangan gabungkan jadi satu klaim) |
| 12 | Versi tool terbaru saat refactor | **TERTUTUP-SEBAGIAN** (opencv 5.1.0, pytest 9.2.0, scenedetect 0.7.3, mediapipe 1.2.3, whisperx 3.8.6, faster-whisper 1.2.1, piper-tts 1.8.0 terverifikasi; Remotion/Node/yt-dlp tidak dicek ulang di riset) |
| 13 | Durasi minimum efektif Shorts (<15 dtk?) | **TERTUTUP-SEBAGIAN** (YouTube TIDAK menetapkan minimum resmi; "efektif untuk distribusi" tetap pertanyaan data → uji via performance-loop) |
| 14 | "Review 24–48 jam" + "views dihitung setelah disetujui" (Whop) | Tetap terbuka — butuh brief campaign berikutnya |
| 15 | `fadewhite`/`fadeblack` xfade | Tetap terbuka — butuh uji ffmpeg Fase 2/3 |

Keputusan audit §12 yang SUDAH terjawab di v3: (d) durasi fleksibel —
"40–47 detik" jadi default awal, bukan aturan kaku; (e) safe zone dua
preset tetap (D6) + pilih otomatis dari target platform; (f) ElevenLabs
ditambah sebagai opsi resmi (dipakai lapangan Gen Z v3); (g) skor review
§9 dipertahankan sebagai "anekdot" + rubrik kuantitatif 0–5; (h) jadwal
07:00+19:00 tetap default + variabel eksperimen. Yang masih menunggu
pemilik repo: (a) layout split-bagi-dua (lihat A4); (b) workflow PR vs
push langsung (kerja Fase 2 di branch `upgrade/skills-v3`, PR di akhir);
(c) arsip campaign — TIDAK ADA yang diarsip (ketiganya AKTIF, §15).

### A4. Yang masih `[perlu-verifikasi]` (terbuka setelah Fase 2)

1. **Hook library ID menunggu review Rams (D12).** 33 pola ditulis dalam
   Bahasa Indonesia dan diberi label `[menunggu-review-penutur-asli]` —
   tanpa review penutur asli, klaim "natural" tidak bisa ditulis
   `[teruji]`. Pemilik repo (atau 1 reviewer yang ditunjuknya) yang
   memutuskan.
2. **Split-bagi-dua masih `[draft]`.** Opsi 1 (dua panel 1080×960
   atas+bawah, D8) baru bisa dipatok setelah diuji di 1 klip podcast
   nyata Fase 3 sampai reviewer setuju.
3. **Kalibrasi bobot rubrik momen = n=0.** Prosedur kalibrasi ditulis
   (`references/calibration.md`); bobot TIDAK dikarang. Kalibrasi hanya
   dari performance-loop setelah sampel memenuhi syarat — belum ada data
   nyata (0 klip tayang terhitung di `winners.md`).
4. **Ekspor nyata pertama performance-loop.** Impor CSV + retention curve
   + `winners.md` otomatis teruji di data sintetis/contoh; belum ada
   ekspor Analytics/TikTok/IG nyata yang diimpor end-to-end.
5. **Angka Slash.** Campaign AKTIF (sisa $765, 5 kreator, cek live 4 Des)
   tapi syarat 200rb+ views/bulan tetap tidak bisa diverifikasi dari
   halaman publik (brief terkunci sampai diterima); tetap KANDIDAT —
   jangan klaim apa pun soal syarat itu.
6. **Sisa AUDIT §11 yang tetap terbuka:** #1 zoompan di footage nyata;
   #14 "review 24–48 jam" Whop; #15 `fadewhite`/`fadeblack` xfade;
   safe zone organik TikTok/Reels (butuh screenshot HP sendiri); bitrate
   + batas ukuran file organik TikTok/IG.
7. ~~**`sync_words.py` model `small` di audio TTS nyata.**~~ **TERTUTUP di Wave B (remotion-shorts v3.0.0):** `sync_words.py` model `small` diuji di audio TTS nyata — Piper 97 kata + ElevenLabs Senandika 98 kata, 0 warning, timing monotonik, 67/67 kata cocok `words.json` produksi lama dalam 0,3 dtk (100%). Item G11 tertutup.
8. **Keputusan tooling yang DITUNDA (RESEARCH §4.8):** MediaPipe 1.2.3
   (cadangan — YuNet sudah cukup; butuh apt `libegl1`+`libgles2` yang
   tidak persisten di VM baru + Tasks API, `solutions` API hilang);
   WhisperX 3.8.6 (install gagal 2x: /tmp tmpfs penuh di 225/888 MB
   torch, retry >13 mnt 0 paket terpasang — jangan pakai di VM ini);
   pyannote diarization (model GATED — butuh token HF + persetujuan
   syarat oleh pemilik; token TIDAK PERNAH masuk repo).
9. **Catatan untuk koordinator (temuan §5.9, di luar skill):**
   `references/clipkit.md` merujuk `tests/test_clipkit.py` sebagai bukti
   uji clipkit — file test itu BELUM ADA di copy repo saat addendum ini
   ditulis. Verifikasi keberadaannya sebelum merge (atau perbaiki rujukan).
   Komentar basi di `qa_check.py:169-172` (lihat A2 #1) juga perlu
   dirapikan pemilik `clip-qa-gate`.

### A5. Kejujuran Fase 2 (batasan addendum ini)

- Hampir semua `[teruji]` v3 = sintetis ATAU 1–2 klip nyata (B1 Speed,
  A3 Robyn Grant) — bukan bukti distribusi. Satu-satunya bukti nyata
  sebelum Fase 3: heatmap + 1 unduhan + 1 foto + klip uji clipkit.
  Jangan promosikan `[perlu-verifikasi]` jadi `[teruji]` tanpa uji klip
  nyata Fase 3 (3 klip, upload PRIVATE ke ClipRush Clips — revisi D10).
- Angka campaign di skill (Mumford $9.649 / Ella $2.478 / Slash $765,
  4 Des 2026 00:10) adalah baseline — budget bergerak harian (Mumford
  naik $2.693→$2.782 dalam sehari saat audit). Refresh angka live sebelum
  merge (R7); `last_verified` + prosedur refresh sudah ditulis.
- Addendum ini tidak mengubah satu pun file skill dan tidak menulis
  `CHANGELOG.md` (koordinator yang menulis v3.0.0).
