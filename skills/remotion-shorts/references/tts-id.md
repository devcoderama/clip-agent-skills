# TTS Bahasa Indonesia — Perbandingan + Bukti Uji (Remotion Shorts)

> Perbandingan SAJA — tidak ada pembelian/langganan yang dilakukan.
> Harga dicek Nov 2026, dapat berubah — cek ulang sebelum membeli.
> Sumber riset: `../../docs/RESEARCH-2026-12.md` §5.1
> (`last_verified: 2026-12-04`).

## Tabel perbandingan

| Opsi | Kualitas (Indonesia) | Lisensi | Biaya (Nov 2026) | Putusan |
|---|---|---|---|---|
| **ElevenLabs** (voice Senandika dipakai produksi) | Terbaik di kelasnya; Multilingual v2 dukung ID (29 bahasa); v3 70+ bahasa; suara ID native: Andi, Putri Maharani, Bian, Dakocan, Ahmad | Lisensi komersial di SEMUA paket berbayar; Free = non-komersial + atribusi | Free 10 rb kredit/bln; Starter $6/bln (30 rb kredit); Creator $22/bln (121 rb); Pro $99/bln (600 rb); 1 kredit/karakter. API v3/Multilingual v2 $80/1 jt karakter; Turbo/Flash $40/1 jt | **PAKAI (utama)** — satu-satunya TTS ID premium yang teruji di produksi repo |
| **Piper `id_ID-news_tts-medium`** | Baik untuk draf; satu-satunya suara ID resmi Piper | **NON-KOMERSIAL** — keturunan Lessac (riset-only); engine GPL-3.0-or-later; tiap suara punya lisensi sendiri | Gratis (lokal, CPU) | **JANGAN PAKAI untuk konten monetisasi/Clip Ship.** Boleh untuk draf internal / uji timing |
| **Google Cloud TTS (id-ID)** | Baik (Neural2/WaveNet); tanpa kloning suara | Ketentuan Google Cloud (komersial, bayar per pakai) | Standard/WaveNet $4/1 jt karakter (4 jt gratis/bln); Neural2 $16/1 jt (1 jt gratis); Chirp 3 HD $30/1 jt (1 jt gratis); Studio $160/1 jt | **ALTERNATIF** — termurah untuk narasi ID bila kredit ElevenLabs habis; daftar suara id-ID persisnya `[perlu-verifikasi]` di halaman voices Google |
| Kokoro-82M | TIDAK ada bahasa Indonesia (8 bahasa: EN, JA, ZH, ES, FR, HI, IT, PT-BR) | Apache-2.0 (komersial OK) | Gratis (lokal, CPU) | **JANGAN PAKAI untuk ID**; boleh untuk narasi Inggris |
| Qwen3-TTS (0.6B/1.7B) | TIDAK ada bahasa Indonesia (10 bahasa, tanpa ID) | Apache-2.0 (komersial OK) | Gratis (lokal; kloning dari klip 3 dtk) | **JANGAN PAKAI untuk ID** |
| Coqui XTTS v2 | 17 bahasa (termasuk ID) | **Coqui Public Model License — NON-KOMERSIAL SAJA** | Gratis (non-komersial) | **JANGAN PAKAI** |
| F5-TTS | Bervariasi per checkpoint | Bobot **CC-BY-NC-4.0 (non-komersial)** | Gratis (non-komersial) | **JANGAN PAKAI** |

**Temuan kunci [teruji — riset Fase 1]:** TIDAK ADA model TTS
open-weight berlisensi permisif yang mendukung bahasa Indonesia
(Kokoro & Qwen3-TTS tidak mencakup ID). Untuk narasi ID komersial,
pilihannya hanya layanan berbayar (ElevenLabs / Google Cloud TTS).

**Aturan lisensi voice:** engine boleh gratis (MIT/Apache) tapi
**voice-nya bisa punya lisensi terpisah** — selalu cek lisensi voice,
bukan hanya lisensi engine. Jangan meniru suara orang nyata tanpa izin.

## Bukti uji `sync_words.py` — audio TTS nyata, model `small` [teruji]

Diuji 4 Des 2026 (lihat `tests/test_remotion.py`):

| Audio | Durasi | Kata naskah | Hasil | Catatan |
|---|---|---|---|---|
| Piper `id_ID-news_tts` (draf, naskah hewan abadi) | 35,9 dtk (22,05 kHz → resample 16 kHz) | 97 | 97 kata, 20 chunk karaoke, 0 warning, timing monotonik, kata terakhir berakhir 35,66 dtk | DRAF SAJA — suara non-komersial |
| ElevenLabs voice Senandika (produksi, naskah Gen Z) | 42,19 dtk (44,1 kHz → resample 16 kHz) | 98 | 98 kata, 20 chunk karaoke, 0 warning, timing monotonik, kata terakhir berakhir 41,86 dtk | Produksi |

**Kualitas alignment ElevenLabs [teruji]:** dari 98 kata, 67 kata
yang posisinya sama persis dengan `words.json` produksi lama
cocok start-nya dalam **0,3 dtk (67/67 = 100%)**. Sisanya berbeda
BUKAN karena timing salah — melainkan karena `words.json` lama
dibangun dari teks transkrip Whisper (ejaan salah: "nelfon",
"telefon", "lipak", "bumer", "GenZ"), sementara `sync_words.py`
mengambil teks tampilan dari **naskah asli** (ejaan benar) — persis
perilaku yang dirancang (§5.5). Item `[perlu-verifikasi]` di
UPGRADE-PLAN §1 (G11) untuk `sync_words.py` model `small` di TTS
nyata kini **TERTUTUP**.

**Perangkap yang tetap berlaku:** faster-whisper mengasumsikan
16 kHz — audio TTS 22,05/44,1 kHz WAJIB di-resample dulu
(`--resample` atau ffmpeg manual), kalau tidak timing melar ~1,378x.
API path-file faster-whisper RUSAK di env ini (PyAV) — skrip memakai
jalur decode numpy via ffmpeg.
