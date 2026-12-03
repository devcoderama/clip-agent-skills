---
last_verified: 2026-12-04
---

# Caption Preset — Satu Sumber Kebenaran Subtitle ASS

> File ini SATU-SATUNYA sumber kebenaran untuk subtitle klip. Skill lain
> (clip-production, layouts, transitions, editing-advanced) MENAUTKAN ke
> sini, bukan mengulang angka. Bila angka di sini berubah, semua skill
> ikut berubah — jangan tulis angka caption di file lain.
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri;
> `[dari-repo]` = klaim lama, belum diuji ulang;
> `[perlu-verifikasi]` = belum bisa dipastikan.

## 1. Prinsip: PlayRes eksplisit, FontSize = piksel nyata

Setiap file ASS yang dihasilkan skill ini WAJIB menulis di `[Script Info]`:

```text
PlayResX: 1080
PlayResY: 1920
```

Dengan begitu `FontSize` di `[V4+ Styles]` adalah **piksel nyata** di
frame 1080x1920 — tidak ada lagi "keajaiban FontSize=13". Semua angka
di file ini dalam piksel nyata.

## 2. Quirk libass lama — mengapa preset ini dibuat `[dari-repo]`

Tanpa `PlayResX`/`PlayResY`, libass memakai default **384x288**.
Di video 1920p, semua ukuran diskalakan **~6,67x** (1920/288):

| Nilai tertulis (lama) | Yang dirender di 1920p |
|---|---|
| `FontSize=13` | tinggi cap ~42 px |
| `MarginV=50` | tepi bawah glyph ~y1562 |
| `MarginV=85` (v3 split) | tepi bawah glyph ~y1325 (turunan: 85×6,67≈567 px dari bawah — `[perlu-verifikasi]` pengukuran langsung) |
| `Outline=3` | outline ~20 px |

**JANGAN "memperbaiki" FontSize=13 menjadi 40 di file ASS lama** —
itu akan merusak subtitle. File lama memakai quirk itu; file baru
memakai PlayRes eksplisit + angka piksel nyata di bawah.

## 3. Dua preset (keputusan pemilik, 4 Des 2026)

| | **Shorts-only** | **Cross-post** |
|---|---|---|
| Pakai saat | Klip HANYA tayang di YouTube Shorts | Klip tayang di >1 platform (TikTok/Reels/Shorts) |
| Tepi bawah caption (glyph putih) | y1500–1560 (PASS s.d. 1600; judul Shorts ~y1620) | ≤1248 |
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

Style ASS lengkap (preset Shorts-only — ganti `MarginV` ke 672 untuk
cross-post):

```text
Style: Default,Montserrat ExtraBold,88,&H00FFFFFF,&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,12,0,2,40,40,360,1
```

Catatan:

- **Outline=12** adalah pilihan baru yang didokumentasikan: quirk lama
  merender outline efektif ~20 px (diukur §4); Outline=12 memberi
  tampilan yang sama gaya "sticker" Hormozi-nya dengan sedikit lebih
  ringan (total bbox 67 px vs 81 px lama) dan lebih kecil risiko
  huruf menempel. Outline=20 mereproduksi tampilan lama persis —
  pakai itu bila reviewer meminta tampilan lama tanpa kompromi.
- **MarginV Shorts-only = 360** menaruh tepi bawah glyph ~y1535
  (total bbox termasuk outline ~y1547) — di dalam y1500–1560.
  **MarginV cross-post = 672** menaruh tepi bawah glyph ~y1223
  (total ~y1236) — di bawah batas aman bersama y1248 (lihat
  `platform-specs.md` §2.3).
- FontSize=88 dipilih karena setara tampilan lama (tinggi cap ~42–43 px,
  diukur §4). FontSize=13 dengan PlayRes eksplisit hanya merender
  tinggi cap 7 px — jangan dipakai.
- Font Montserrat ExtraBold: gratis di Google Fonts, lisensi SIL OFL
  (aman untuk video monetisasi) `[dari-repo]`. Klaim lama "61% dari
  2 juta video; 34,8% export Submagic Okt–Nov 2026" — tanpa sumber
  dikutip `[perlu-verifikasi]`.
- Karaoke: ganti warna kata aktif saja, tanpa blink/pop-in/scale
  `[dari-repo]`.

## 4. Bukti ukur (ffmpeg 8.1.2, Montserrat ExtraBold terpasang)

Diukur 4 Des 2026: render ASS di atas video `color=black` 1080x1920,
ekstrak frame t=2 dtk, ukur bounding box piksel teks
(`HELLO WORLD TEST`, 1 baris). `[teruji]`

| Uji | Hasil ukur |
|---|---|
| Quirk lama: tanpa PlayRes, FontSize=13, MarginV=50 | Tinggi cap **42 px**, lebar 604 px, tepi bawah glyph y1562 (total bbox 81 px — outline efektif ~20 px) |
| PlayRes eksplisit, FontSize=48, MarginV=360 | Tinggi cap **26 px** (terlalu kecil) |
| PlayRes eksplisit, FontSize=96, MarginV=360 | Tinggi cap **46 px**, lebar 670 px |
| PlayRes eksplisit, FontSize=88, MarginV=360 | Tinggi cap **43 px**, lebar 613 px, tepi bawah glyph y1535 (total y1547) — **setara quirk lama** |
| PlayRes eksplisit, FontSize=88, MarginV=672 | Tinggi cap **43 px**, tepi bawah glyph y1223 (total ~y1236) — **≤1248** |
| PlayRes eksplisit, FontSize=13, MarginV=360 | Tinggi cap **7 px** — bukti FontSize lama tidak berlaku di PlayRes eksplisit |

Perintah verifikasi ulang (ganti `preset.ass` dengan file ASS yang
diuji) `[teruji]`:

```bash
ffmpeg -y -v error -f lavfi -i color=c=black:size=1080x1920:duration=5:rate=30 \
  -vf "ass=preset.ass" -c:v libx264 -pix_fmt yuv420p preset_test.mp4
ffmpeg -y -v error -i preset_test.mp4 -vf "select=eq(n\,60)" -vframes 1 preset_frame.png
```

Lalu ukur bounding box piksel teks di `preset_frame.png` (contoh:
Python + PIL + numpy, ambang luma >10 untuk glyph putih; untuk
outline hitam pakai background abu-abu dan ambang <100 atau >200).
Tepi bawah glyph (bukan total bbox) yang dibandingkan dengan
y1500–1560 / ≤1248.

## 5. Yang masih `[perlu-verifikasi]`

- **Uji ASS PlayRes eksplisit di klip nyata** (bukan video `color`
  sintetis): render 1 klip nyata dengan preset ini, ukur tinggi
  teks di frame + tonton di HP — pastikan keterbacaan di atas
  gameplay/facecam ramai, bukan hanya di atas background polos.
- Safe zone ORGANIK per platform (angka antar-sumber berbeda) —
  lihat `platform-specs.md` §2. Bila pengukuran HP menunjukkan
  batas cross-post berbeda dari y1248, ubah MarginV cross-post
  di sini (satu tempat) dan catat tanggalnya.
- Perilaku `ScaledBorderAndShadow` di libass versi lain: preset ini
  diukur di ffmpeg 8.1.2 (libass bawaan build Ubuntu). Bila build
  ffmpeg berbeda, ulangi uji §4.

## 6. Referensi

- [`platform-specs.md`](platform-specs.md) §2 — safe zone per platform
  (sumber + tanggal verifikasi).
- [`policies.md`](policies.md) — hak cipta, orisinalitas, etika.
- [`../skills/clip-production/SKILL.md`](../skills/clip-production/SKILL.md)
  Langkah 5 — pemakaian preset ini di pipeline (pre-trim + ASS
  berbasis waktu 0).
- [`../skills/clip-production/scripts/make_ass.py`](../skills/clip-production/scripts/make_ass.py)
  — generator ASS yang memakai preset ini.
