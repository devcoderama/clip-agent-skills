# Layout — Split Bagi Dua, Blur-BG, PIP, Switching (§3–§6)

> Dipecah dari `layouts.md` (12 Des 2026, file induk kepanjangan).
> Isi tidak diubah; nomor § sama seperti di file induk.

## 3. Split Bagi Dua — bicara / podcast **[draft — perlu uji klip podcast nyata]**

> **Status draft di setiap penyebutan: [draft — perlu uji klip
> podcast nyata].** Layout ini BUKAN aturan final. Definisi di bawah
> adalah **Opsi 1 (rekomendasi audit)**: dua panel 1080x960
> atas+bawah, masing-masing full-width, pembicara tampil penuh.
> Jangan jadikan patokan final sebelum 1 klip podcast nyata diuji
> dan disetujui reviewer.

**Aturan format (keputusan pemilik channel) `[dari-repo]`:**
untuk klip di mana seseorang sedang **BICARA / gaya podcast**
(BUKAN stream facecam gameplay): **JANGAN** pakai split
gameplay-atas / facecam-bawah. Pakai format **"split bagi dua"**
(bagi dua horizontal atas+bawah) supaya orang yang bicara tampil
penuh. Berlaku untuk **klip MASA DEPAN saja** — klip yang sudah jadi
dibiarkan.

### 3.1 Spesifikasi draft (Opsi 1) [draft — perlu uji klip podcast nyata]

| Elemen | Spesifikasi draft |
|---|---|
| Panel atas | **1080x960** — pembicara 1, full-width, tampil penuh (kepala s.d. dada). |
| Panel bawah | **1080x960** — pembicara 2, full-width, tampil penuh. |
| Pemisah | Garis tipis (4 px, hitam 50% atau putih 30%) di y=960. |
| Caption | Di **panel bawah**, preset **cross-post** (tepi bawah ≤1248 — lihat `caption-preset.md`). Caption tidak boleh menutup mulut pembicara bawah. |
| Satu pembicara saja | Panel atas = pembicara (1080x960), panel bawah = reaksi / B-roll / teks hook — atau dua panel orang yang sama dari angle berbeda. |
| Audio | Audio live utuh (campaign Whop); tanpa musik pengganti. |

### 3.2 Template ffmpeg (draft)

`status: teruji` (di sintetis) `[teruji]` — diuji 4 Des 2026 pada
input sintetis 1920x1080 5 dtk (panel atas = kiri frame, panel bawah
= kanan frame sebagai pengganti dua pembicara) → output **1080x1920,
5,015 dtk**; kedua panel terisi konten berbeda (mean luma panel atas
123,1 vs bawah 129,6). **Hasil di klip podcast nyata masih
[perlu-verifikasi].**

```bash
# $TOP_CROP / $BOT_CROP = crop tiap pembicara, mis. "960:1080:0:0" dan "960:1080:960:0"
ffmpeg -y -i in.mp4 -filter_complex \
"[0:v]split[a][b]; \
 [a]crop=$TOP_CROP,scale=1080:960[top]; \
 [b]crop=$BOT_CROP,scale=1080:960[bot]; \
 [top][bot]vstack,drawbox=x=0:y=958:w=1080:h=4:color=black@0.5:t=fill,format=yuv420p[v]" \
-map "[v]" -map 0:a -c:v libx264 -c:a aac split2.mp4
```

- Bila sumbernya DUA file video (satu per pembicara), ganti
  `[0:v]split[a][b]` dengan dua input `-i p1.mp4 -i p2.mp4` dan
  `[0:v]...[top];[1:v]...[bot]`.
- **Hasil yang diharapkan (sintetis):** 1080x1920; dua panel sama
  besar; garis pemisah terlihat di y≈960; wajah kedua pembicara
  utuh.
- **Verifikasi sebelum dipatok:** render 1 klip podcast nyata,
  cek frame (wajah utuh? caption tidak menutup mulut? garis
  pemisah tidak mengganggu?), tonton di HP, minta reviewer
  menyetujui — baru hapus label draft.

## 4. Blur-BG — konten 16:9 + background blur

Untuk konten **16:9 yang harus tampil penuh** (tanpa crop):
frame asli fit lebar 1080 di tengah, sisanya diisi salinan blur
dari frame yang sama.

`status: teruji` `[teruji]` — diuji 4 Des 2026 pada input sintetis
1920x1080 5 dtk → output **1080x1920, 5,015 dtk**.

```bash
ffmpeg -y -i in.mp4 -filter_complex \
"[0:v]split[bg][fg]; \
 [bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40[bg2]; \
 [fg]scale=1080:607[fg2]; \
 [bg2][fg2]overlay=(W-w)/2:(H-h)/2,format=yuv420p[v]" \
-map "[v]" -map 0:a -c:v libx264 -c:a aac blurbg.mp4
```

- `scale=1080:607` = frame 16:9 fit lebar 1080 (607 = 1080×9/16).
  Ganti 607 bila sumber bukan 16:9 (mis. 4:3 → 810).
- `gblur=sigma=40` — naikkan bila background masih terlalu tajam,
  turunkan bila terlalu "berkabut".
- **Hasil yang diharapkan:** 1080x1920; konten utuh tanpa crop;
  tidak ada bar hitam polos (terisi blur).
- **Verifikasi:** `ffprobe` resolusi; cek frame — konten tidak
  terpotong, background blur tidak mengganggu keterbacaan.

## 5. Gameplay Penuh + Facecam Kecil (PIP)

Untuk klip di mana **gameplay adalah fokus** dan wajah hanya reaksi
pendukung (bukan setara seperti v3).

`status: teruji` `[teruji]` — diuji 4 Des 2026 pada input sintetis
1920x1080 5 dtk → output **1080x1920**.

```bash
# Facecam kecil 480x270 di kanan-bawah, margin 40 px
ffmpeg -y -i in.mp4 -filter_complex \
"[0:v]split[g][f]; \
 [g]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[game]; \
 [f]crop=$FACE_CROP,scale=480:270[face]; \
 [game][face]overlay=W-w-40:H-h-40,format=yuv420p[v]" \
-map "[v]" -map 0:a -c:v libx264 -c:a aac pip.mp4
```

- `$FACE_CROP` dari deteksi §1.1 / fallback §1.2.
- Ukuran facecam bisa diubah (mis. 360x202 untuk reaksi sangat
  kecil); posisi bisa kiri-bawah (`overlay=40:H-h-40`).
- Tambahkan border pada facecam bila perlu:
  `...scale=480:270,drawbox=x=0:y=0:w=480:h=270:color=white@0.8:t=4[face]`.
- **Hasil yang diharapkan:** 1080x1920; gameplay memenuhi frame;
  facecam kecil tidak menutup elemen penting gameplay (cek frame!).
- **Verifikasi:** ekstrak frame — facecam tidak menutup HUD/teks
  penting; bila menutup, pindah posisi atau kecilkan.

## 6. Layout switching — talking-head statis `[perlu-verifikasi]`

Untuk materi talking-head statis (satu orang bicara ke kamera tanpa
gerakan — mis. materi King Cello), satu layout monoton selama 30 detik
terasa membosankan. Polanya: **ganti layout mengikuti kalimat** —
split-screen (atas ilustrasi/grafis, bawah talking head), sesekali
layar penuh (talking head saja atau grafis saja) — supaya footage
statis terasa dinamis (Reel @dikawbo, Des 2026).

- **Split-screen (default):** panel atas = ilustrasi/grafis yang
  relevan dengan kalimat yang diucapkan; panel bawah = talking head.
  Pakai spesifikasi split-bagi-dua (§3) sebagai dasar.
- **Layar penuh (sesekali):** di punchline / angka kunci — talking head
  penuh atau grafis penuh, 1–3 detik, lalu kembali ke split-screen.
- **Pergantian mengikuti kalimat** (bukan timer acak) — tiap ide visual
  1–3 detik, sejalan dengan prinsip ritme di
  `../editing-advanced/SKILL.md` §2.
- **SFX ikut ganti layout** — tiap pergantian layout dapat SFX transisi
  (lihat `transitions.md` §SFX + frame-exact di
  `../editing-advanced/references/teknik-o.md`).
- Status `[perlu-verifikasi]` — pola ini diamati dari satu Reel
  referensi, belum diuji di klip King Cello nyata.
