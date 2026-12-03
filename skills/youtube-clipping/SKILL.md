---
name: youtube-clipping
description: Riset momen viral dari video/stream YouTube lewat heatmap, transkrip Whisper, dan rubrik skor — menemukan 5–10 kandidat klip Shorts terurut sebelum render. Dipakai saat memilih momen dari video panjang/stream, sebelum serah terima ke clip-production.
version: 2.0.0
last_verified: 2026-12-04
---

# YouTube Clipping — Riset Momen

> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.
> Tidak ada teknik di skill ini yang menjamin FYP/viral — yang diukur adalah
> sinyal momen (hook, emosi, payoff) dan hasilnya dicatat di loop performa.

## 1. Tujuan

Menemukan momen dari video/stream YouTube panjang yang layak jadi klip
short-form, lalu menyerahkannya ke produksi sebagai `moments.json`:
5–10 kandidat TERURUT dengan skor + alasan — bukan satu pilihan.

Skill ini HANYA riset (pilih momen + window). Render, caption, dan upload
ada di `clip-production` — lihat
[clip-production/SKILL.md](../clip-production/SKILL.md).

## 2. Kapan dipakai

- Ada video/stream panjang (contoh generik: stream game kreator publik
  seperti IShowSpeed, video challenge seperti MrBeast, gameplay seperti
  Windah Basudara) dan perlu dicari momen terbaiknya.
- Ada video baru tanpa heatmap — pakai sinyal fallback (§4.4).
- JANGAN dipakai untuk: memilih musik, menulis naskah fakta, atau menilai
  kelayakan campaign Whop (lihat `whop-clip-ship`).

## 3. Input yang dibutuhkan

- URL atau ID video/stream YouTube sumber.
- Jenis konten: stream ber-facecam / video produksi tanpa facecam /
  konten bicara/podcast (menentukan layout yang disarankan).
- Channel tujuan + aturan campaign yang berlaku (bila klip untuk campaign)
  — identitas channel/akun ada di
  [config.example.yaml](../../config.example.yaml), bukan di skill ini.
- Bila ada: brief campaign (durasi minimum, teks wajib, larangan) —
  kebijakan campaign/platform SELALU menang atas taktik growth.

## 4. Langkah

### 4.1 Alur riset 6 langkah `[dari-repo]`

1. **Cari video/stream viral** dari channel besar (sumber contoh generik
   di `references/examples-2026-12-03.md` — lampiran bertanggal).
2. **Baca heatmap** video — puncak heatmap = momen viral (§4.2).
3. **Unduh audio penuh** dengan yt-dlp (aturan download di
   `clip-production/SKILL.md` §1–§2).
4. **Transkripsi dengan Whisper** untuk mencari momen (§4.3).
5. **Tentukan window adaptif** di sekitar momen terbaik (§4.5).
6. **Serahkan ke produksi** (§6): `moments.json` + transkrip + layout.

### 4.2 Prosedur heatmap `[teruji]`

Baca puncak heatmap DULU sebelum mengunduh apa pun — ini mempersempit
pencarian dari video berjam-jam menjadi beberapa kandidat window.
Puncak heatmap = momen yang paling banyak ditonton/diulang penonton.

Perintah berikut `[teruji]` (yt-dlp 2026.11.23, diverifikasi 2026-12-04):

```bash
yt-dlp --dump-json --no-download "https://www.youtube.com/watch?v=<VIDEO_ID>"
```

Hasil yang diharapkan `[teruji]`: output JSON berisi field `heatmap` —
list segmen dengan kunci `start_time` / `end_time` / `value` (0–1).
Pada uji 2026-12-04: 100 segmen, puncak tertinggi `value=1.0`.
Angka puncak tiap video berbeda — contoh angka nyata yang bertanggal ada di
[references/examples-2026-12-03.md](references/examples-2026-12-03.md),
JANGAN pakai angka itu sebagai aturan.

Urutkan puncak dari `value` tertinggi, ambil 5–10 puncak teratas:

```python
import json, subprocess
raw = subprocess.check_output(
    ["yt-dlp", "--dump-json", "--no-download",
     "https://www.youtube.com/watch?v=<VIDEO_ID>"], text=True)
data = json.loads(raw)
peaks = sorted(data.get("heatmap") or [],
               key=lambda s: s["value"], reverse=True)[:10]
for s in peaks:
    print(f"{s['start_time']:.0f}–{s['end_time']:.0f}  value={s['value']:.3f}")
```

Catatan:

- `value` adalah intensitas relatif (0–1) di video itu, BUKAN jumlah
  penonton absolut — puncak 0,6 di satu video tidak sebanding dengan
  puncak 0,6 di video lain.
- Bila field `heatmap` tidak ada pada video tertentu, lanjut ke sinyal
  fallback (§4.4) — jangan memaksa memakai heatmap yang tidak ada.
- Heatmap hanya menunjukkan "banyak ditonton ulang", bukan "layak klip":
  tiap puncak tetap dinilai dengan rubrik §4.6.

### 4.3 Transkripsi & cari momen `[dari-repo]`

Ekstrak segmen audio untuk transkripsi (decode, JANGAN `-c copy`).
Perintah berikut `[dari-repo]`:

```bash
ffmpeg -ss <start> -t <dur> -i <input.opus> -ac 1 -ar 16000 <out.wav>
```

Model Whisper `[dari-repo]`:

- `"base"` = **cari momen** (cepat, cukup untuk berburu momen).
- `"small"` = **timing final** — subtitle akurat, timing-nya yang jadi acuan.
- **PERINGATAN:** timing model `base` bisa meleset ~4,5 detik (terbukti
  pada transkrip Cheetah). Jangan tentukan window final dari timing
  `base` saja — verifikasi dengan `small`.

Cari di transkrip: kalimat dengan emosi tinggi, punchline, reaksi,
angka/taruhan ("$1M", "kalah", "menang"), dan momen yang bisa dikutip.

### 4.4 Sinyal fallback bila heatmap tidak ada

Pakai bila field `heatmap` tidak tersedia, dikombinasikan (bukan satu sinyal
saja). Semua sinyal di bawah ini `[perlu-verifikasi]` sebagai prediktor
momen — catat mana yang dipakai per kandidat di field `alasan`:

1. **Lonjakan energi audio** — bagian audio yang jelas lebih keras/ramai
   dari sekitarnya (teriakan, sorakan, tawa penonton).
2. **Tawa / teriakan** — deteksi dari transkrip (penanda `[tawa]`,
   `[teriakan]`) atau dari lonjakan energi audio.
3. **Kata kunci emosional di transkrip** — kata seru, makian, nama orang,
   angka taruhan, "tidak mungkin", "gila", dan sejenisnya.
4. **Chat replay bila ada** — lonjakan pesan/donasi pada stream (bila
   tersedia); chat ramai ≠ momen bagus bila isinya spam — baca isinya.

### 4.5 Window adaptif

- **Default awal 40–47 detik** untuk klip stream/challenge `[dari-repo]`
  — ini DEFAULT, BUKAN aturan kaku. Durasi mengikuti isi.
- **Batas minimum campaign:** patuhi minimum campaign yang berlaku
  (contoh: Whop min 8 detik) — lihat
  [platform-specs.md](../../references/platform-specs.md).
- **Batas maksimum platform:** YouTube Shorts 3 menit — lihat
  [platform-specs.md](../../references/platform-specs.md).
- **Cari batas kalimat/beat:** window dimulai tepat sebelum kalimat/beat
  hook dan berakhir tepat sesudah payoff. Tambah **pre-roll** secukupnya
  (biasanya 1–3 detik sebelum hook) agar hook tidak terpotong, lalu
  **trim** kelebihan di ujung.
- Window HARUS memuat satu busur lengkap: hook di awal, isi, dan penutup
  yang memuaskan (punchline / reaksi / hasil). Jangan potong di tengah
  kalimat atau di tengah momen.
- Kalau `--download-sections` gagal atau section mendarat tidak tepat,
  lihat perangkap di `clip-production/SKILL.md` §2.2 (minta 10 detik lebih
  awal, pre-roll keyframe ~5 detik, dst.) `[dari-repo]`.

### 4.6 Rubrik skor kandidat momen

Nilai SETIAP kandidat pada 7 kriteria di bawah. Skor total 0–100.
Hasilkan **5–10 kandidat TERURUT** (skor tertinggi dulu), masing-masing
dengan skor + alasan — bukan satu pilihan.

| # | Kriteria | Bobot | Cara menilai |
|---|---|---|---|
| 1 | Hook kuat | 0–20 | 1–3 detik pertama langsung menarik tanpa konteks (kalimat mengejutkan, reaksi besar, taruhan jelas) |
| 2 | Puncak emosi | 0–20 | Ada emosi puncak yang terasa (kaget, tawa, kecewa, kemenangan) — bukan datar |
| 3 | Berdiri sendiri tanpa konteks | 0–15 | Penonton baru paham tanpa menonton video penuh |
| 4 | Payoff jelas | 0–15 | Ada hasil/penutup yang memuaskan di dalam window (bukan menggantung tanpa jawaban) |
| 5 | Bisa dikutip | 0–10 | Ada kalimat yang bisa jadi teks hook / judul / caption |
| 6 | Dinamika visual | 0–10 | Ada perubahan visual (reaksi wajah, gerakan, pergantian adegan) — bukan satu frame diam |
| 7 | Risiko hak cipta | 0–10 | Rendah = 10, sedang = 5, tinggi = 0. Musik/lagu penuh, cuplikan film, atau klip orang lain tanpa transformasi = risiko tinggi |

Aturan skor:

- Skor total = jumlah ketujuh kriteria (maks 100).
- Kandidat dengan kriteria 7 = 0 (risiko tinggi) tetap dicantumkan dengan
  peringatan — JANGAN disembunyikan, supaya reviewer bisa memutuskan.
- Bila dua kandidat berdekatan skornya (±5), utamakan yang hook-nya lebih
  kuat (kriteria 1) — hook menentukan 1–3 detik pertama.
- Tulis alasan per kandidat dalam 1–2 kalimat: momen apa, mengapa skornya
  begitu, dan apa risikonya. Alasan kosong = kandidat belum dinilai.

## 5. Output & kriteria lulus

### 5.1 Output standar: `moments.json`

Satu file JSON per video sumber. Skema dimiliki skill ini — definisi
lengkap + contoh + cara validasi ada di
[references/moments-schema.md](references/moments-schema.md).
Ringkasnya: `video_id`, `video_title`, `generated_at`, dan list `moments`
(`start`, `end`, `score`, `alasan`, `hook`, `layout`,
`risiko_hak_cipta`). Field/nama tidak boleh diubah sepihak — skema ini
disepakati dengan `clip-production` yang mengonsumsinya.

### 5.2 Serah terima ke produksi

Serahkan ke [clip-production/SKILL.md](../clip-production/SKILL.md):

- `moments.json` (5–10 kandidat terurut).
- Transkrip model `small` untuk subtitle.
- Layout yang disarankan per momen (lihat
  [clip-production/layouts.md](../clip-production/layouts.md)):
  `v3-split` untuk stream ber-facecam, `vertical-crop` untuk video
  produksi tanpa facecam, `split-bagi-dua` untuk konten bicara/podcast,
  `blur-bg` untuk konten 16:9.
- Judul, deskripsi, hashtag, playlist, dan channel tujuan (dari config).

### 5.3 Kriteria lulus (riset selesai bila semua terpenuhi)

- [ ] `moments.json` valid (lolos `python3 -m json.tool`, lihat
  [moments-schema.md](references/moments-schema.md)).
- [ ] 5–10 kandidat, terurut skor tertinggi dulu, tiap kandidat punya
  skor + alasan + hook yang disarankan + layout + risiko hak cipta.
- [ ] Tiap window memuat busur lengkap (hook–isi–penutup), tidak memotong
  tengah kalimat/momen.
- [ ] Durasi tiap window mematuhi minimum campaign dan maksimum platform.
- [ ] Tidak ada kandidat yang disembunyikan karena risiko hak cipta —
  risiko tinggi dicantumkan dengan peringatan.

## 6. Hak cipta & kebijakan

Satu sumber kebenaran: [references/policies.md](../../references/policies.md).
Ringkasan yang berlaku untuk riset momen (bukan pengganti file itu):

- **Transformatif atau tidak sama sekali.** Klip harus transformatif:
  potongan pendek + edit sendiri (caption, reframing, pacing, konteks
  baru) + atribusi sumber. Repost video orang lain tanpa transformasi
  DILARANG.
- **JANGAN menjanjikan "lolos copyright".** Content ID claim bisa muncul
  kapan saja; klaim ≠ strike. Klip musik live sangat rawan kena klaim
  melodi/lirik `[dari-repo]`. Baca notifikasi platform sebelum panik.
- **Risiko monetisasi reused/unoriginal content** (YouTube): konten
  template repetitif tanpa nilai tambah berisiko dinilai tidak orisinal
  `[perlu-verifikasi]` sumber resmi terbaru — variasikan hook, pacing,
  dan sudut pandang tiap klip.
- **Musik berhak cipta tanpa izin DILARANG.** Jangan ganti audio live
  (campaign Whop) dengan musik. Hanya musik/SFX bebas lisensi.
- **Larangan etika (eksplisit):** tidak ada fake engagement/views; tidak
  ada judul/thumbnail menyesatkan; tidak ada repost tanpa transformasi;
  tidak ada konten AI "slop" massal; tidak ada klaim palsu di formulir;
  tidak ada penyimpanan/penebakan/pengiriman ulang kode login/OTP —
  login selalu dilakukan pemilik akun sendiri.
- **Kebijakan campaign/platform menang atas taktik growth.** Bila aturan
  campaign (audio live, teks wajib, durasi minimum, larangan watermark)
  bertentangan dengan taktik memilih momen, aturan campaign yang dipakai.

## 7. Perangkap

- **"Metode heatmap perlu dicek" — SUDAH TERTUTUP `[teruji]`.** Prosedur
  §4.2 terverifikasi 2026-12-04 (yt-dlp 2026.11.23): field `heatmap` ada,
  100 segmen, kunci `start_time`/`end_time`/`value`.
- **Timing `base` meleset ~4,5 detik `[dari-repo]`** — window final selalu
  dari timing `small`, bukan `base`.
- **"40–47 detik" bukan aturan kaku** — itu default awal untuk klip
  stream/challenge `[dari-repo]`; patuhi minimum campaign dan maksimum
  platform, potong sependek mungkin tanpa merusak busur cerita.
- **Views dan puncak heatmap berubah.** Contoh angka spesifik (ID video,
  views, puncak) cepat basi — semuanya dipindah ke lampiran bertanggal
  [references/examples-2026-12-03.md](references/examples-2026-12-03.md).
  Jangan salin angka dari lampiran ke badan skill.
- **Video MrBeast: waspadai SABR itag 616 dan AV1 `[dari-repo]`** — paksa
  H.264 DASH; video bisa 30fps (format 299 mungkin TIDAK ada). Detail di
  `clip-production/SKILL.md` §2.1.
- **Puncak heatmap ≠ momen layak klip otomatis.** Puncak dari momen
  kontroversial/menyesatkan tetap harus lolos rubrik §4.6 dan kebijakan §6.

## 8. Referensi

- [references/moments-schema.md](references/moments-schema.md) — skema `moments.json` (pemilik: skill ini) + contoh + validasi.
- [references/examples-2026-12-03.md](references/examples-2026-12-03.md) — lampiran bertanggal: contoh spesifik (ID, views, puncak heatmap).
- [references/platform-specs.md](../../references/platform-specs.md) — durasi maksimum, safe zone, loudness (sumber + tanggal verifikasi).
- [references/policies.md](../../references/policies.md) — hak cipta, orisinalitas, larangan etika (satu sumber kebenaran).
- [config.example.yaml](../../config.example.yaml) — channel/akun/path
  (placeholder generik, bukan data asli).
- [clip-production/SKILL.md](../clip-production/SKILL.md) — pipeline
  render + perangkap download.
- [clip-production/layouts.md](../clip-production/layouts.md) — definisi
  layout (`v3-split`, `vertical-crop`, `split-bagi-dua`, `blur-bg`).
