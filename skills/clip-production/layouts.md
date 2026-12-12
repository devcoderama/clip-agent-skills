# Layout Klip — Referensi Template ffmpeg

Referensi layout untuk klip vertikal 1080x1920. Dipakai bersama
[`SKILL.md`](SKILL.md) (pipeline render) dan
[`../youtube-clipping/SKILL.md`](../youtube-clipping/SKILL.md)
(riset momen → `moments.json`).

Aturan umum:

- **Posisi facecam BERBEDA tiap video — selalu cek frame dulu**
  sebelum menentukan crop `[dari-repo]`.
- **Subtitle:** semua angka caption hanya ada di
  [`../../references/caption-preset.md`](../../references/caption-preset.md)
  (PlayRes 1080x1920, FontSize=88 px nyata, preset Shorts-only /
  cross-post). Jangan tulis angka caption di file ini.
- Setiap layout di bawah ini = template ffmpeg berparameter +
  hasil yang diharapkan. Parameter dalam huruf besar
  (`$FACE_X`, `$FACE_Y`, `$CROP_X`) diisi per klip.

> Label fakta: `[teruji]` = dijalankan/diukur sendiri (4 Des 2026,
> ffmpeg 8.1.2, input sintetis); `[dari-repo]` = klaim lama, belum
> diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Decision tree — kapan pakai layout apa

Jawab dari atas ke bawah; berhenti di jawaban YA pertama.

1. **Apakah videonya 16:9 dan TIDAK ada facecam/subjek yang harus
   di-crop?** (mis. gameplay polos, presentasi, video landscape)
   → YA: **blur-bg** (§4) atau **gameplay-penuh + facecam kecil**
   bila ada facecam (§5).
2. **Apakah ada facecam (wajah streamer di sudut frame)?**
   → YA: **v3 split** (§1).
3. **Apakah isinya orang BICARA / gaya podcast (bukan gameplay)?**
   → YA: **split-bagi-dua [draft — perlu uji klip podcast nyata]**
   (§3).
4. **Apakah ini video produksi tanpa facecam (challenge, vlog)?**
   → YA: **vertical crop** (§2).
5. **Ragu?** Cek frame dulu: ada wajah di sudut = v3; wajah
   memenuhi frame = vertical crop / split-bagi-dua; tidak ada wajah
   = blur-bg.

| Konten | Layout | Alasan |
|---|---|---|
| Stream dengan facecam | **v3 split** | Gameplay + wajah streamer sama-sama terlihat. |
| Video produksi tanpa facecam | **vertical crop** | Tidak ada facecam; crop vertikal mengikuti subjek. |
| Seseorang BICARA / gaya podcast | **split-bagi-dua [draft]** | Orang yang bicara harus tampil penuh. |
| Konten 16:9 (tanpa facecam dominan) | **blur-bg** | Frame penuh terlihat, tanpa crop. |
| Gameplay penuh + reaksi kecil | **gameplay-penuh + facecam kecil** | Gameplay jadi fokus, wajah tetap ada. |

## Indeks (file dipecah 12 Des 2026)

- §1 v3 Split (stream + facecam), §2 Vertical Crop:
  [`references/layouts-stream.md`](references/layouts-stream.md)
- §3 Split Bagi Dua, §4 Blur-BG, §5 PIP, §6 Layout switching:
  [`references/layouts-podcast-blur.md`](references/layouts-podcast-blur.md)

## 7. Verifikasi frame (berlaku untuk semua layout)

Sebelum upload, cek frame kunci (lihat `SKILL.md` Langkah 7):

- Awal / tengah / akhir klip: subjek/wajah terlihat, tidak
  terpotong, tidak ada frame hitam/kosong.
- Caption tidak menutup wajah/mulut pembicara dan tidak ketutup UI
  (patokan: `caption-preset.md`).
- Facecam (v3/PIP): wajah utuh; gameplay (v3/PIP/blur-bg): elemen
  penting tidak tertutup facecam atau caption.
- Bila ada frame gagal → perbaiki crop/window, render ulang.
  Jangan upload klip yang belum dicek frame-nya `[dari-repo]`.

## 8. Referensi

- [`SKILL.md`](SKILL.md) — pipeline render + QA gate.
- [`transitions.md`](transitions.md) — transisi antar segmen layout.
- [`../../references/caption-preset.md`](../../references/caption-preset.md)
  — satu sumber kebenaran preset subtitle.
- [`../../references/platform-specs.md`](../../references/platform-specs.md)
  §2 — safe zone per platform.
