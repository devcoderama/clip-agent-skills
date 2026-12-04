# Caption ASS — preset dari pemakaian nyata repo

> Angka di sini **disalin** dari satu sumber kebenaran preset
> subtitle repo (`references/caption-preset.md` di repo
> `clip-agent-skills`) dan generator `make_ass.py` — bukan angka
> karangan. Bila preset repo berubah, salinan ini harus ikut
> diperbarui dan diuji ulang.

## 1. Prinsip: PlayRes eksplisit, FontSize = piksel nyata

Setiap file ASS WAJIB menulis di `[Script Info]` `[dari-repo]`:

```text
PlayResX: 1080
PlayResY: 1920
```

Dengan begitu `FontSize` adalah **piksel nyata** di frame
1080x1920. Tanpa PlayRes, libass memakai default 384x288 dan
semua ukuran diskalakan ~6,67x — quirk lama yang membuat
`FontSize=13` merender tinggi cap ~42 px. **Jangan "memperbaiki"
FontSize=13 menjadi 40 di file ASS lama** — file lama memakai
quirk itu; file baru memakai PlayRes eksplisit + angka di bawah.

## 2. Dua preset

| | **Shorts-only** | **Cross-post** |
|---|---|---|
| Pakai saat | Klip HANYA di YouTube Shorts | Klip di >1 platform (TikTok/Reels/Shorts) |
| Tepi bawah caption (glyph putih) | y1500–1560 | ≤1248 |
| Font | Montserrat ExtraBold | Montserrat ExtraBold |
| FontSize (px nyata) | **88** | **88** |
| Outline (px nyata) | 12 | 12 |
| Shadow | 0 | 0 |
| MarginV (px nyata) | **360** | **672** |
| MarginL / MarginR | 40 / 40 | 40 / 40 |
| Alignment | 2 (tengah-bawah) | 2 (tengah-bawah) |
| ALL CAPS | ya | ya |
| Warna | putih `&HFFFFFF`, outline hitam `&H000000` | sama |
| Maks baris | 2 | 2 |
| Kata per chunk | 3–5 | 3–5 |

Style ASS lengkap (preset Shorts-only — ganti `MarginV` ke 672
untuk cross-post) `[dari-repo]`:

```text
Style: Default,Montserrat ExtraBold,88,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,2,40,40,360,1
```

- **Karaoke:** kata aktif kuning `&H00FFFF` (format ASS:
  `&HBBGGRR`); kata lewat putih; tanpa blink/pop-in/scale.
- **Chunking lebar:** chunk maks 4 kata DAN lebar render maks
  760 px (xmax ≤ x920, di bawah rail TikTok x940) — kata panjang
  bisa membuat 4 kata melewati batas; satu kata yang sendirian
  melewati batas tidak bisa dipecah `[dari-repo]`.
- **FontSize=88 terukur** `[dari-repo]`: tinggi cap 43 px, tepi
  bawah glyph y1535 (Shorts-only) / y1223 (cross-post) —
  setara tampilan lama quirk FontSize=13.
- Font Montserrat ExtraBold: gratis di Google Fonts, lisensi SIL
  OFL (aman untuk video monetisasi) `[dari-repo]`.
- Style Hook (teks hook 0–3 dtk, posisi atas): `MarginV=300`
  menaruh teks di y313–383, di dalam safe zone cross-post
  y288–1248 `[teruji]` di repo; `MarginV=200` lama menaruh teks
  di y213–283, DI ATAS safe zone — salah, jangan kembalikan.

## 3. Aturan render: pre-trim, tanpa seeking

**Jangan pakai output seeking (`-ss` setelah `-i`) saat render
dengan filter `subtitles`/`ass`** `[dari-repo]`: timestamp tidak
ter-reset dan subtitle bergeser. Prosedurnya: pre-trim sumber ke
file bersih dulu, lalu render dari file itu **TANPA seeking**,
dengan ASS berbasis waktu 0.

## 4. Verifikasi preset (resep dari repo, belum diuji ulang di skill ini)

Perintah di bawah `[dari-repo]` — dari bukti ukur preset repo
(ffmpeg 8.1.2, Montserrat ExtraBold terpasang):

```bash
# [dari-repo] — render ASS di atas video hitam 1080x1920, cek frame t=2 dtk
ffmpeg -y -v error -f lavfi -i color=c=black:size=1080x1920:duration=5:rate=30 \
  -vf "ass=preset.ass" -c:v libx264 -pix_fmt yuv420p preset_test.mp4
ffmpeg -y -v error -i preset_test.mp4 -vf "select=eq(n\,60)" -vframes 1 preset_frame.png
```

Lalu ukur bounding box piksel teks di `preset_frame.png`
(Python + PIL + numpy, ambang luma >10 untuk glyph putih).
Tepi bawah glyph (bukan total bbox) yang dibandingkan dengan
y1500–1560 / ≤1248. Uji di klip nyata (bukan video `color`
sintetis) masih `[perlu-verifikasi]`.
