---
name: whisper-subtitles
description: "Transkripsi word-level + subtitle karaoke/ASS pakai faster-whisper — dipakai saat butuh words.json untuk caption, karaoke, hook, atau punch di klip dan Shorts."
version: 3.0.1
last_verified: 2026-12-04
expires: 2027-03-04
---

# Whisper Subtitles — Transkripsi Word-Level + Subtitle Karaoke

> Transkripsi ucapan menjadi kata-per-kata bertimestamp
> (`words.json`) dengan **faster-whisper**, lalu ubah menjadi
> caption ASS karaoke. Dipakai pipeline `clip-production`
> (klip vertikal) dan `remotion-shorts` (Shorts narasi TTS).
> Tidak ada teknik di skill ini yang menjamin FYP/viral — yang
> bisa dilakukan adalah timing kata yang akurat dan subtitle
> yang terbaca.

## 1. Tujuan

Menghasilkan `words.json` (kata + `start`/`end` akurat) dari audio
klip atau narasi TTS, lalu caption ASS karaoke yang lolos
verifikasi frame. Satu aturan menjiwai seluruh skill ini:
**audio HARUS 16 kHz mono sebelum masuk Whisper** — kalau tidak,
timing melar ~1,378x dan semua langkah sesudahnya (karaoke, hook,
punch) ikut bergeser.

## 2. Kapan dipakai

**Pakai saat:** butuh timing kata untuk caption ASS karaoke,
karaoke Remotion, deteksi hook otomatis, auto-punch, atau deteksi
filler/deadair; men-transkripsi klip nyata maupun narasi TTS.
**Jangan pakai saat:** konten non-vokal (musik tanpa ucapan —
Whisper hanya menghalusinasi kata di keheningan, lihat §8);
mencari momen dari video panjang tanpa transkrip (pakai skill
`youtube-clipping` — ia memanggil Whisper sendiri);
butuh subtitle terjemahan (skill ini transkripsi, bukan terjemahan).

## 3. Prasyarat + instalasi

| Tool | Versi | Keterangan |
|---|---|---|
| ffmpeg + ffprobe | 8.1.2 | Ekstrak + resample audio, verifikasi output |
| Python | 3.12.3 | `python3` sistem |
| faster-whisper | **1.2.1** | `device="cpu"`, `compute_type="int8"` (tanpa GPU) |
| RAM bebas | ≥1 GB | Jangan jalan bareng render; cek `free -m` dulu |

Instalasi (bila belum terpasang) `[perlu-verifikasi]` — di VM ini
faster-whisper 1.2.1 sudah terpasang, jadi perintah di bawah belum
dijalankan ulang di skill ini:

```bash
# [perlu-verifikasi] — pip sistem butuh --break-system-packages di VM ini
pip install --break-system-packages faster-whisper==1.2.1
```

**Quirk PENTING — PYTHONPATH** `[teruji]`: paket user-site
(faster-whisper) hidup di luar `sys.path` python3 sistem, jadi
`import faster_whisper` gagal walau paket sudah terpasang.
Jalankan semua skrip Whisper dengan:

```bash
# [teruji] — tanpa ini: ImportError: No module named 'faster_whisper'
export PYTHONPATH=$HOME/.local/lib/python3.12/site-packages
PYTHONPATH=$HOME/.local/lib/python3.12/site-packages python3 scripts/smoke_test.py --help
```

Skrip di skill ini (`scripts/smoke_test.py`) juga menyisipkan
path user-site itu ke `sys.path` sendiri — pola yang sama dipakai
`clipkit.py` di repo `[dari-repo]` — jadi tetap jalan walau
`PYTHONPATH` lupa dipasang. Model `tiny`/`base`/`small` sudah ada
di cache `$HOME/.cache/huggingface` (tidak perlu download ulang).

## 4. Langkah

### 4.1 Aturan emas: resample ke 16 kHz mono DULU

faster-whisper mengasumsikan audio **16 kHz**. Audio TTS 22,05 kHz
atau audio klip 48 kHz stereo yang langsung ditranskripsi membuat
timing kata melar **~1,378x** (22.050/16.000) `[dari-repo]` —
karaoke terlambat, hook meleset, punch salah tempat.

```bash
# [teruji] — resample dulu, selalu; -ar 16000 -ac 1 tidak bisa ditawar
ffmpeg -y -v error -i narasi.wav -ar 16000 -ac 1 narasi-16k.wav
ffmpeg -y -v error -i klip.mp4 -ac 1 -ar 16000 klip-16k.wav
```

Cek hasilnya sebelum lanjut `[teruji]`:

```bash
# [teruji] — harus keluar: 16000 Hz, 1 channel
ffprobe -v error -select_streams a:0 -show_entries stream=sample_rate,channels -of csv=p=0 narasi-16k.wav
```

### 4.2 Transkripsi word-level

JANGAN beri faster-whisper path file — jalur PyAV rusak di VM ini
(`av.open() ... metadata_errors`) `[teruji]`. Decode WAV via modul
`wave` Python → numpy array, baru `transcribe()`:

```bash
# [dari-repo] — skrip pipeline clip-production (resample otomatis bila input bukan WAV)
python3 transcribe_words.py --input klip-16k.wav --model small --language en --out words.json
python3 transcribe_words.py --input klip.mp4 --model small --out words.json
```

```python
# [dari-repo] — inti yang dilakukan skrip di atas (transcribe_words.py)
import wave
import numpy as np
from faster_whisper import WhisperModel

with wave.open("klip-16k.wav", "rb") as w:  # harus mono 16 kHz 16-bit
    raw = w.readframes(w.getnframes())
audio = np.frombuffer(raw, dtype=np.int16).astype(np.float32) / 32768.0
model = WhisperModel("small", device="cpu", compute_type="int8")
segments, info = model.transcribe(audio, word_timestamps=True, language="en")
```

Untuk narasi TTS + naskah (Remotion), pakai `sync_words.py`
`[dari-repo]` — ia menjalankan langkah yang sama, lalu memetakan
timing ke kata naskah (lihat §4.4):

```bash
# [dari-repo] — --resample = resample otomatis ke 16 kHz mono
python3 sync_words.py --audio narasi.wav --script naskah-topik.md --output words.json --model small --resample
```

### 4.3 Pilih model

| Model | Pakai saat | Catatan |
|---|---|---|
| `tiny` | Uji cepat, hunting momen, smoke test | Cepat (~0,8x realtime); teks sering kacau di ucapan cepat — timing saja, bukan teks final |
| `base` | Cari momen di video panjang | Timing bisa meleset ~4,5 dtk — JANGAN jadi acuan subtitle |
| `small` | **Subtitle final + timing acuan** | Paling lambat (~0,2x realtime, ~5x tiny) tapi timing-nya yang dipakai pipeline |

Detail kecepatan ukur + opsi transcribe: `references/models.md`.

### 4.4 words.json → karaoke (teks dari naskah, bukan Whisper)

Format output: `{"model", "language", "duration", "segments":
[{"start", "end", "text", "words": [{"word", "start", "end"}]}]}`
— `word` membawa spasi di depan (`" I"`). Detail + contoh nyata:
`references/words-json.md`.

**Teks TAMPILAN diambil dari naskah asli, bukan hasil Whisper
mentah** `[dari-repo]` — agar ejaan benar. Whisper hanya memberi
timing; kata naskah dipetakan via pencocokan urutan (`difflib`),
kata yang tidak ketemu diberi timing interpolasi (cara
`sync_words.py`). Bukti `[teruji]`: di klip B1 Speed, `tiny`
menulis "I'm up. I'm up. I'm up." berulang dan `small` menulis
"I got I'm up" — timing-nya benar, teksnya tidak.

Chunk karaoke: Remotion maks **5 kata/chunk**; caption ASS klip
maks **4 kata DAN lebar render maks 760 px** (lihat §4.5).

### 4.5 Caption ASS (preset repo — jangan karang angka)

Preset lengkap + cara verifikasi: `references/caption-ass.md`.
Angka kunci `[dari-repo]`: `PlayResX=1080`, `PlayResY=1920`
(agar FontSize = piksel nyata); Font **Montserrat ExtraBold**;
**FontSize=88**, Outline=12, Shadow=0, MarginL/R=40, Alignment 2
(tengah-bawah), ALL CAPS; **MarginV=360** (Shorts-only, tepi bawah
y1500–1560) / **MarginV=672** (cross-post, ≤1248); kata aktif
kuning `&H00FFFF`.

Generator pipeline: `make_ass.py` (baca `words.json` → ASS
karaoke). **Aturan render** `[dari-repo]`: pre-trim sumber ke file
bersih dulu, lalu render **TANPA seeking** (`-ss` setelah `-i`
membuat subtitle bergeser karena timestamp tidak ter-reset).

### 4.6 Verifikasi words.json (WAJIB sebelum dipakai)

Jalankan smoke test skill ini (lihat §7) atau periksa manual:
kata **terurut** (`start` naik), `start <= end`, `end` di dalam
durasi audio (+0,5 dtk toleransi). Bila 0 kata di konten yang
jelas ada ucapannya: cek audio (diam? bahasa salah? model
terlalu kecil?) — jangan lanjut ke caption dengan file kosong.

## 5. Output & kriteria lulus

| Output | Kriteria lulus |
|---|---|
| `audio-16k.wav` | `ffprobe`: 16000 Hz, 1 channel |
| `words.json` | Kata terurut, `start <= end`, di dalam durasi; `language` sesuai isi; model tercatat |
| Caption ASS | Preset §4.5; tepi bawah sesuai preset; maks 2 baris; kata aktif kuning |
| Karaoke Remotion | Teks tampilan = naskah asli; chunk ≤5 kata |

## 6. Bukti uji [teruji, 4 Des 2026]

Smoke test `scripts/smoke_test.py` dijalankan 3x di VM ini
(CPU-only, faster-whisper 1.2.1) — ketiganya **lolos validasi**
(keluar 0). Output tersimpan di work dir (bukan deliverable):

| Uji | Audio | Model | Hasil |
|---|---|---|---|
| B1 Speed `final.mp4` (10,4 dtk) | 10,30 dtk | tiny | **29 kata**, 1 segmen, `en`, 12,8 dtk transcribe; kata pertama `" I'm"` 0,0–0,76; terakhir `' a'` 10,2–10,28 |
| B1 Speed `final.mp4` (10,4 dtk) | 10,30 dtk | small | **30 kata**, 4 segmen, `en`, 63,7 dtk transcribe; pertama `' I'` 0,0–0,38; terakhir `' got'` 10,04–10,14 |
| A1 podcast `window.mp4` (29,7 dtk) | 29,72 dtk | tiny | **81 kata**, 7 segmen, `en`, 39,8 dtk transcribe; pertama `' moment'` 0,0–0,54; terakhir `' film.'` 29,52–29,62 |

```bash
# [teruji] — perintah yang dijalankan (ganti --model/--input sesuai uji)
PYTHONPATH=$HOME/.local/lib/python3.12/site-packages python3 scripts/smoke_test.py --input <klip.mp4> --model tiny --workdir <dir-output>
```

Temuan dari uji ini: `tiny` mengeluarkan **5 kata berdurasi 0 dtk**
(mis. `1.82–1.82`) — artefak pembulatan, diloloskan sebagai
peringatan (lihat §8); `small` 0 kata durasi-0 di B1. Teks B1
kacau di kedua model (ucapan cepat + overlap + audio game) —
alasan teks tampilan harus dari naskah, bukan Whisper (§4.4).

## 7. Perangkap

Tabel lengkap: `references/perangkap.md`. Yang paling sering
mematikan, hafalkan:

| Gejala | Perbaikan |
|---|---|
| Timing karaoke melar ~1,378x | Resample 16 kHz mono dulu (§4.1) |
| Transkripsi gagal PyAV | Decode via `wave` → numpy, jangan beri path file |
| Timing meleset ~4,5 dtk | Pakai `small`, bukan `base`, untuk subtitle final |
| Kata halusinasi di silence akhir | Potong silence trailing / abaikan kata di luar segmen bicara |
| `words.json` pra-deadair dipakai pasca-deadair | **Transkripsi ulang setelah deadair** (`words_final.json`) |
| `hook_reorder` gagal rc=2 di konten non-vokal (Defect 5) | Resume `--skip-steps hook`; isi hook manual dari judul karya |

## 8. Referensi

- Detail model + kecepatan ukur: `references/models.md`
- Format `words.json` + karaoke: `references/words-json.md`
- Preset caption ASS: `references/caption-ass.md`
- Tabel perangkap lengkap: `references/perangkap.md`
- Smoke test (ekstrak → resample → transkripsi → validasi): `scripts/smoke_test.py`

## 9. Yang tidak boleh dilakukan

- Jangan transkripsi audio 22,05/48 kHz tanpa resample 16 kHz.
- Jangan beri faster-whisper path file (PyAV rusak) — selalu
  numpy via `wave`.
- Jangan pakai model `base` sebagai acuan timing subtitle final.
- Jangan ambil teks tampilan karaoke dari Whisper mentah.
- Jangan pakai `words.json` pra-deadair untuk file pasca-deadair.
- Jangan "memperbaiki" FontSize=13 menjadi 40 di file ASS lama.
- Jangan pakai output seeking (`-ss` setelah `-i`) saat render
  dengan filter `subtitles`/`ass`.
- Jangan klaim subtitle akurat dari konten non-vokal — Whisper
  menghalusinasi kata di keheningan (lihat §7).
