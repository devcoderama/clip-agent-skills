# Format yt-dlp — Referensi Singkat

> Ringkasan format yang dipakai skill `yt-dlp-download`. Sumber:
> `fetch_source.sh` + `pipeline-detail.md` §1 di repo
> (`[dari-repo]`), dan uji `-F` pada fixture A3 4 Des 2026
> (`[teruji]`).

## Video — paksa H.264 DASH

| Selector | Arti |
|---|---|
| `bestvideo[height<=1080][vcodec^=avc1]+bestaudio` | Video H.264 terbaik ≤1080p + audio terbaik `[dari-repo]` |
| `bestvideo[height<=720][vcodec^=avc1]+bestaudio` | Sama, batas 720p (hemat bandwidth) `[perlu-verifikasi]` |
| `137` | Video saja, avc1 1920x1080 (A3) `[teruji]` |
| `136` | Video saja, avc1 1280x720 (A3) `[teruji]` |

Tanpa `[vcodec^=avc1]`, format default bisa resolve ke **SABR
itag 616** (HLS yang ffmpeg-nya jalan 0,001x) atau ke **AV1**
(macet) `[dari-repo]`. Itag 616 adalah stream SABR YouTube —
bukan DASH biasa — dan ffmpeg tidak menanganinya dengan baik.

## Audio — 249 ringan, 251 lebih bagus

| Format | Codec | Bitrate | Pakai untuk |
|---|---|---|---|
| `249` | Opus | ~48–50 kbps | Transkripsi (ringan, cukup) `[teruji]` |
| `251` | Opus | ~107 kbps | Audio kualitas lebih baik `[teruji]` |
| `140` | AAC (m4a) | ~129 kbps | Bila butuh AAC, bukan Opus `[teruji]` |

Selector audio di pipeline: `249/bestaudio[ext=opus]/bestaudio`
`[dari-repo]` — coba 249 dulu, lalu Opus terbaik, lalu audio apa pun.

**Sufiks bahasa:** format audio bisa punya sufiks bahasa, contoh
`249-22` / `251-22` `[dari-repo]`. Bila video punya beberapa trek
audio (dubbing), periksa `yt-dlp -F` dulu dan pilih sufiks yang
benar — jangan tebak nomornya.

## Cek daftar format dulu

Perintah berikut `[teruji]` (A3, 4 Des 2026 — menampilkan 249,
251, 140, 136, 137 seperti tabel di atas):

```bash
yt-dlp -F --no-download "https://www.youtube.com/watch?v=q3h2CRhie3g"
```
