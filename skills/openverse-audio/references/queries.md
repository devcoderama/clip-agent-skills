# Query — pemetaan kebutuhan ke query Openverse

> Cara memetakan kebutuhan SFX/musik pipeline ke query API.
> Semua contoh query di bawah memakai `license=cc0` atau
> `license_type=commercial` — jangan hapus filter itu (lihat §1).

## 1. Parameter yang dipakai skill ini

| Parameter | Nilai yang dipakai | Keterangan |
|---|---|---|
| `q` | kata kunci Inggris | Judul/tag/deskripsi diindeks; pakai bahasa Inggris |
| `license` | `cc0` (utama) / `by` / `by-sa` | Satu nilai, atau koma: `license=cc0,by` [teruji] |
| `license_type` | `commercial` | Buang semua NC; nilai valid: `all`, `commercial`, `non-commercial` — `all-commercial` mengembalikan HTTP 400 [teruji] |
| `source` | `freesound` (SFX) / `jamendo` (musik) | `wikimedia_audio` jarang cocok untuk SFX/musik bed |
| `length` | `shortest` (SFX) / `short` / `medium` | `shortest` < 30 dtk; `short` 30 dtk–2 mnt [teruji]; `medium` 2–10 mnt, `long` > 10 mnt [perlu-verifikasi] |
| `page_size` | 5 (cari) / 20 (maks anonim) | Anonim: maks 20; lebih dari itu API menolak |

**JANGAN pakai `category=sound_effect`** — filter itu mengembalikan 0 hasil
untuk semua query [teruji, 4 Des 2026: `q=whoosh&category=sound_effect` → 0,
tanpa filter → 240]. Sebagian besar item Freesound tidak punya kategori
(`category: null`); kategori hanya terisi pada sebagian musik Jamendo.
Ganti `category` dengan `source=freesound` + `length=shortest`.

## 2. SFX — peran `assets.yaml` → query

Peran di bawah = kolom `role` di skill `editing-advanced`, file
`sfx/assets.yaml` (versi repo: 9 peran, semua masih `status: perlu-verifikasi`
dengan `synth_fallback` dari `synth_sfx.sh`). Unduhan Openverse MENGGANTIKAN
`synth_fallback` — isi `file_url` (halaman sumber), `sha256`,
`downloaded_at`, dan ubah `status` jadi `terverifikasi` per file.

| Peran (`assets.yaml`) | Pakai saat | Query Openverse (tambah `&license=cc0&source=freesound&length=shortest&page_size=5`) |
|---|---|---|
| `whoosh` | transisi whip pan / slide | `q=whoosh` (sinonim bila tipis: `swoosh`, `swish`, `air pass`) |
| `swoosh` | transisi lembut (blur crossfade) | `q=swoosh` (sinonim: `soft whoosh`, `swish`) |
| `pop` | punch / angka besar muncul | `q=pop` (sinonim: `click pop`, `bubble pop`) |
| `thump` | dip / fade ke hitam; impak punchline | `q=thump` (sinonim: `deep impact`, `boom`) |
| `hit` | impak punchline | **SAMA dengan `thump`** — satu file kit `thump.wav`, jangan unduh file kedua |
| `riser` | 0,6 dtk sebelum punchline | `q=riser` (sinonim: `build up`, `tension riser`) |
| `ding` | fakta baru / notifikasi muncul | `q=ding` (sinonim: `notification bell`, `chime`) |
| `error-sting` | momen seram / ejekan / glitch | `q=error` (sinonim: `horror sting`, `glitch`) |
| `cash-register` | angka uang / harga muncul | `q=cash register` (sinonim: `money`, `coin`) |

Contoh hasil nyata [teruji, 4 Des 2026] — `q=whoosh&license=cc0&length=shortest`:
`result_count` 240; 5 pertama: "Deep Whoosh #1" (Kinoton, 3.155 dtk),
"Swosh swoosh whoosh air sound" (0.490 dtk), "Swipe Whoosh" (0.447 dtk),
"Cartoony whooshes" (2.344 dtk), "processed swish, swoosh, whoosh" (5.800 dtk).

**Memilih di antara hasil:** dengarkan preview (field `url`) — pilih yang
durasi dan karakternya paling dekat dengan peran (whoosh transisi idealnya
0,3–1 dtk; riser ~0,6 dtk; thump < 0,5 dtk). Bila hasil pertama terlalu
panjang, ambil hasil lain di halaman yang sama sebelum ganti kata kunci.
Jangan ambil file yang durasinya jauh dari peran lalu dipotong ekstrem —
potong ≤30% durasi asli masih wajar; lebih dari itu cari file lain.

## 3. Musik latar — query awal

| Kebutuhan bed | Query awal (tambah `&license_type=commercial&source=jamendo&page_size=5`) |
|---|---|
| Ambient netral (fakta/misteri) | `q=ambient` |
| Piano tenang | `q=piano ambient` / `q=soft piano` |
| Sinematik / tegang | `q=cinematic` |
| Upbeat ringan (ranking/quote) | `q=upbeat` / `q=happy` |

Contoh hasil nyata [teruji, 4 Des 2026] — `q=ambient&source=jamendo&
license_type=commercial`: 195 hasil, 3 pertama berlisensi `by` ("Ambient
Flight", "Ambient Dance", "Ambient Voyager", durasi ~4 mnt) — jadi musik
Jamendo umumnya **BY (atribusi wajib)**, bukan CC0. Jangan asumsikan CC0
untuk musik; cek `license` tiap hasil. Bila butuh tanpa atribusi, coba
`license=cc0` dulu — untuk musik hasilnya tipis (contoh: `q=ambient+piano&
license=cc0&source=jamendo` → 0 hasil [teruji]) — lalu putuskan: BY +
atribusi, atau cari di sumber lain (YouTube Audio Library / Pixabay Music,
lihat skill `remotion-shorts` §8).

**Panjang bed:** bed musik dipotong/diloop ke durasi video; pilih trek
≥ durasi video (Shorts ≤ 60 dtk umumnya — `length=short` atau `medium`).
Bila trek lebih pendek dari video, loop dengan crossfade pendek, bukan
diulang mentah dengan jeda hening.

## 4. Menyimpan hasil — struktur yang sama dengan `assets.yaml`

Satu file audio = satu entri. Simpan file di folder kerja proyek
(mis. `sfx/kit/whoosh.wav` untuk SFX, `music/bed-ambient.wav` untuk bed),
lalu catat di `CREDITS.md` per proyek:

```text
- sfx/kit/whoosh.wav — "Deep Whoosh #1" by Kinoton, CC0 1.0,
  halaman sumber: https://freesound.org/people/Kinoton/sounds/351256,
  lisensi: https://creativecommons.org/publicdomain/zero/1.0/,
  diunduh: 2026-12-04, via Openverse (tanpa API key)
```

Bila file itu masuk kit tetap (`assets.yaml`): isi `file_url` dengan
`foreign_landing_url` (halaman sumber, BUKAN `url` file langsung),
`sha256` dari file yang diunduh, `downloaded_at` tanggal unduh, dan
`status: terverifikasi`. Jangan isi `file_url` dengan tebakan — hanya URL
halaman yang benar-benar dibuka (aturan yang sama dengan `assets.yaml`).
