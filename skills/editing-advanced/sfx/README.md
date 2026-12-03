# SFX kit — editing-advanced

> Sintesis ffmpeg + daftar aset berlisensi aman + aturan mixing/ducking.
> `last_verified: 2026-12-04`. Satu sumber kebenaran untuk resep mixing
> + ducking adalah `../../clip-production/transitions.md` § "Suara
> transisi (SFX)" dan § "Mixing: SFX di bawah dialog (ducking)" — file
> ini TIDAK menduplikasi resep itu, hanya merangkum aturannya + memberi
> file SFX-nya.

## 1. Isi kit

| SFX | Durasi | Pakai saat | Sumber |
|---|---|---|---|
| `whoosh` | 0,5 dtk | Transisi whip pan / slide (paling umum) | Sintesis `synth_sfx.sh` [teruji] |
| `swoosh` | 0,8 dtk | Transisi lembut (blur crossfade) | Sintesis [teruji] |
| `pop` | 0,12 dtk | Punch / angka besar muncul | Sintesis [teruji] |
| `thump` | 0,25 dtk | Dip / fade ke hitam; impak punchline | Sintesis [teruji] |
| `hit` | 0,25 dtk | Impak punchline (teknik (n)) — nama peran di preset style; bunyi = file `thump.wav` (bukan file baru) | Sintesis `thump.wav` [teruji] |
| `riser` | 0,6 dtk | 0,6 dtk SEBELUM punchline (bangun tegang) | Sintesis [teruji] |
| `ding` | 0,3 dtk | Fakta baru / notifikasi muncul | Sintesis [teruji] |
| `error-sting` | 0,35 dtk | Momen seram / ejekan / glitch (teknik (p)) | Sintesis [teruji] |

Hasilkan semuanya dengan (ffmpeg 8.1.2):

```bash
./synth_sfx.sh ./kit   # [teruji] — 7/7 file LULUS verifikasi 4 Des 2026 (durasi ±0,05 dtk, peak < 0 dB)
```

Verifikasi skrip ini (4 Des 2026): whoosh 0,50 dtk / -19,5 dB; pop
0,12 dtk / -24,1 dB; swoosh 0,80 dtk / -18,6 dB; thump 0,25 dtk /
-22,5 dB; riser 0,60 dtk / -9,1 dB; ding 0,30 dtk / -25,0 dB;
error-sting 0,35 dtk / -0,9 dB. Semua peak < 0 dB.

## 2. Aset berlisensi aman (bila sintesis kurang)

Hanya tiga sumber ini (RESEARCH-2026-12 §5.2): **Pixabay** (Content
License — komersial boleh, tanpa atribusi, tidak boleh dijual ulang
as-is), **Mixkit** (Free License — komersial boleh, tanpa atribusi,
tidak boleh di-upload ulang standalone / didaftarkan ke Content ID),
**Freesound-CC0 saja** (CC0 — tanpa atribusi; JANGAN CC BY-NC /
Sampling+ untuk konten monetisasi). Daftar file per peran + metadata
lisensi: `assets.yaml`. Aturan keras:

- Cek lisensi PER FILE sebelum dipakai; simpan URL halaman file +
  sha256 di `assets.yaml` saat mengunduh (entri di sana masih
  [perlu-verifikasi] sampai file itu diunduh + diverifikasi).
- Simpan License Certificate Pixabay bila kena klaim Content ID
  (sebagian trek terdaftar di Content ID).
- Musik bed: YouTube Audio Library (video YouTube) / Pixabay Music
  (cross-post) — JANGAN tempel lagu komersial dari editor luar.

## 3. Aturan mixing + ducking [teruji]

Aturan ringkas (resep lengkap + perangkap di `transitions.md`):

1. **SFX SELALU di bawah audio utama:** volume 0,2-0,3 per SFX di
   ffmpeg (0,25-0,35 di Remotion); target SFX -18 s.d. -12 dB di bawah
   narasi. Kalau SFX terdengar lebih keras dari narasi, turunkan SFX.
2. **Satu jenis SFX per jenis transisi**, konsisten di seluruh video.
3. **Matched SFX (teknik (p)):** satu momen kunci = satu SFX, tepat di
   frame kemunculan elemen; JANGAN di tiap kata; emosi SFX harus cocok
   (whoosh untuk momen sedih / ding untuk momen seram = lebih buruk
   daripada tanpa SFX).
4. **Ducking dialog (SFX pendek):** volume-envelope deterministis
   (`volume='if(between(t,a,b),0.35,1)'`) — BUKAN `sidechaincompress`
   (bereaksi lambat: SFX 0,2-0,3 dtk nyaris tidak ter-ducking
   [teruji]). `sidechaincompress` hanya untuk musik latar panjang.
5. **Mixing post-render:** `adelay` + `amix` + `loudnorm` (I=-16,
   TP=-1,5) di video yang SUDAH jadi; `-c:v copy` (video tidak
   di-encode ulang). Kalau SFX salah, ulangi mixing saja (detik),
   bukan re-render (menit).
6. **Verifikasi akhir:** `volumedetect` pada hasil mixing — peak
   (`max_volume`) HARUS < 0 dB; dialog tetap jelas. JANGAN pakai
   `volumedetect` + `-ss`/`-to` untuk mengukur ducking (angka
   menyesatkan [teruji]) — decode ke PCM + hitung RMS per jendela.

Bukti mixing kit ini [teruji 4 Des 2026]: klip sintetis 6 dtk
(testsrc 320x180 + sine 440 Hz sebagai "narasi") + whoosh di t=2,0 +
pop di t=4,0 + error-sting di t=5,0 (masing-masing volume 0,25) +
`loudnorm` I=-16/TP=-1,5: durasi output 6,1 dtk, mean_volume -15,1 dB,
**max_volume -3,9 dB (< 0 dB)**, narasi tetap terdengar. Perintah
persisnya ada di `teknik-o.md` § "Mencampur" (pola `adelay` + `amix` +
`loudnorm` yang sama).

## 4. Batasan

- Sintesis whoosh TIDAK punya sweep frekuensi beneran (bandpass ffmpeg
  tidak menerima sweep) — untuk whoosh yang "menyapu", pakai file asli
  dari Pixabay/Mixkit (lihat `assets.yaml`).
- Piper `id_ID-news_tts` NON-KOMERSIAL — jangan pakai untuk narasi
  konten monetisasi; pakai ElevenLabs / Google Cloud TTS (RESEARCH §5.1).
- SFX kit ini TIDAK berisi file audio yang diunduh — hanya sintesis +
  daftar aset. File unduhan dicatat di `assets.yaml` + disimpan di luar
  repo (jangan commit file audio berlisensi tanpa metadata).
