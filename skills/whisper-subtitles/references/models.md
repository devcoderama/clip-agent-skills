# Model faster-whisper — kecepatan vs akurasi

> Label fakta: `[teruji]` = dijalankan/diukur sendiri;
> `[dari-repo]` = dari pemakaian pipeline repo; `[perlu-verifikasi]` =
> belum bisa dipastikan. Semua waktu di bawah CPU-only, tanpa GPU.

## 1. Tabel model

| Model | Pakai saat | Akurasi / timing | Kecepatan ukur [teruji] |
|---|---|---|---|
| `tiny` (~75 MB) | Uji cepat, hunting momen, smoke test | Teks sering kacau di ucapan cepat/overlap; timing cukup untuk cari momen, **bukan** acuan final | B1 10,3 dtk audio → **12,8 dtk** (0,8x realtime); A1 29,7 dtk → **39,8 dtk** (0,7x realtime) |
| `base` | Cari momen di video panjang (dipakai `youtube-clipping`) | Timing bisa meleset **~4,5 dtk** — JANGAN jadi acuan subtitle final | `[dari-repo]` |
| `small` | **Subtitle final + timing acuan** (dipakai `clip-production`, `remotion-shorts`) | Timing yang jadi acuan pipeline; teks paling bisa diandalkan dari ketiganya | B1 10,3 dtk audio → **63,7 dtk** (0,2x realtime, ~5x lebih lambat dari tiny) |
| `medium` / `large` | Tidak dipakai pipeline repo | Lebih akurat, jauh lebih lambat + rakus RAM | `[perlu-verifikasi]` di VM ini |

Model yang tersedia di daftar pipeline (`clipkit.py` `WHISPER_MODELS`):
`tiny`, `base`, `small`, `medium`, `large` `[dari-repo]`.
Model `tiny`/`base`/`small` sudah ada di cache VM ini
(`$HOME/.cache/huggingface`) sehingga tidak perlu diunduh ulang
`[teruji]` — cek isi cache sebelum mengira download gagal.

## 2. Aturan pilih model

- **Hunting momen / uji cepat → `tiny`.** Cukup untuk menemukan
  "di mana orang bicara" dan jendela hook kasar.
- **Subtitle final / karaoke / punch → `small`.** Satu-satunya model
  yang timing-nya dijadikan acuan pipeline `[dari-repo]`.
- **`base` JANGAN untuk subtitle final** — meleset ~4,5 dtk
  `[dari-repo]`; di `youtube-clipping` ia hanya dipakai mencari
  momen, timing final tetap dari `small`.
- **Jangan jalankan dua Whisper / Whisper + render bersamaan** —
  RAM VM ketat (diukur ~850 MB tersedia saat uji); `small` +
  render bisa OOM `[dari-repo]`.

## 3. Opsi transcribe yang dipakai pipeline

```python
# [dari-repo] — sama di transcribe_words.py dan sync_words.py
model = WhisperModel("small", device="cpu", compute_type="int8")
segments, info = model.transcribe(
    audio, word_timestamps=True, language="en")
```

- `device="cpu"`, `compute_type="int8"` — satu-satunya konfigurasi
  yang dipakai repo di VM tanpa GPU `[dari-repo]`.
- `word_timestamps=True` WAJIB — tanpa ini tidak ada timing per kata.
- `language`: isi kode bahasa (`en`, `id`) bila tahu bahasanya —
  deteksi otomatis bisa salah (contoh nyata: halusinasi Khmer
  terdeteksi sebagai bahasa `la`, lihat `perangkap.md`).
