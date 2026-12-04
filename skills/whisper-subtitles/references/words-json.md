# Format words.json + pemakaian karaoke

> Format ini yang ditulis `transcribe_words.py` (pipeline
> `clip-production`) dan dibaca `make_ass.py`, `hook_reorder.py`,
> `auto_punch.py`, serta `sync_words.py` (Remotion). Jangan ubah
> nama field — semua pembaca di repo mengandalkan struktur ini.

## 1. Struktur

```json
{
  "model": "small",
  "language": "en",
  "duration": 10.304,
  "segments": [
    {
      "start": 0.0,
      "end": 3.54,
      "text": "I got I'm up. I got I'm up.",
      "words": [
        {"start": 0.0, "end": 0.38, "word": " I"},
        {"start": 0.4, "end": 0.72, "word": " got"}
      ]
    }
  ]
}
```

- `word` membawa **spasi di depan** (`" I"`, `" got"`) — format
  asli Whisper. Gabungkan kata apa adanya untuk merekonstruksi
  kalimat; jangan `strip()` lalu gabung dengan spasi bila ingin
  teks persis (spasi ganda bisa muncul di tanda baca).
- `start`/`end` dalam **detik**, relatif terhadap awal audio yang
  ditranskripsi (bukan awal video sumber bila audio di-trim).
- `duration` = durasi audio menurut Whisper (`info.duration`).

## 2. Validasi minimal sebelum dipakai

Kata harus **terurut** (`start` naik), `start <= end`, dan `end`
tidak melewati durasi audio (+toleransi 0,5 dtk). Skrip
`scripts/smoke_test.py` memeriksa ketiganya dan gagal bila ada
yang melanggar. Catatan ukur `[teruji]`: model `tiny` bisa
mengeluarkan kata berdurasi **0 dtk** setelah pembulatan
(mis. `1.82–1.82`, 5 kata dari 29 di B1) — itu artefak pembulatan,
bukan error, dan diloloskan sebagai peringatan (lihat
`perangkap.md`).

## 3. Karaoke word-level — teks tampilan dari naskah, bukan Whisper

**Aturan emas:** Whisper hanya menyumbang **timing**
(`start`/`end`); teks yang tampil di layar diambil dari **naskah
asli** `[dari-repo]`. Alasannya: ejaan Whisper mentah bisa salah
("TARDIGRADA" jadi lain) dan di ucapan cepat teksnya kacau —
bukti ukur `[teruji]`: `tiny` di klip B1 Speed menulis
"I'm up. I'm up. I'm up." berulang; `small` pun menulis
"I got I'm up" yang tidak sesuai ucapan aslinya.

Cara pemetaan (dipakai `sync_words.py` `[dari-repo]`):

1. Normalisasi kata naskah + kata Whisper (huruf kecil, buang
   tanda baca) lalu cocokkan urutannya (`difflib.SequenceMatcher`).
2. Kata naskah yang cocok mendapat `start`/`end` Whisper.
3. Kata naskah yang tidak ketemu diberi timing **interpolasi**
   dari tetangganya (bagi rata selisih waktu).
4. Output `sync_words.py` menambah `chunks`: kelompok **≤5 kata**
   untuk karaoke Remotion, dan `fact` per kata (dari penanda
   "FAKTA n" di naskah).

Untuk caption ASS klip (`make_ass.py`), chunking berbeda: maks
**4 kata DAN lebar render maks 760 px** — chunking berbasis lebar
piksel, bukan jumlah kata (lihat `caption-ass.md`).

## 4. Pemakaian lain words.json di pipeline

| Pembaca | Memakai words.json untuk |
|---|---|
| `make_ass.py` | Caption ASS karaoke (word-highlight kuning) |
| `hook_reorder.py` | Jendela hook otomatis: jendela 3 dtk dengan kata terbanyak |
| `auto_punch.py` | Kata penekanan (punch) dari timing kata |
| `remove_deadair.py` | Deteksi filler ("eee", "anu", "um", "eh", "hmm") |
| `find_moments.py` | Titik potong kalimat + momen puncak dari transkrip |
