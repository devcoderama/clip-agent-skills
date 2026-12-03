# (g) Cutout + background ilustrasi

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Subjek dipotong dari background aslinya (cutout/rotoscope), lalu
diletakkan di atas background ilustrasi yang BERGANTI mengikuti kata yang
diucapkan (hutan, gunung, kota, tekstur).

## Kapan dipakai

Saat narasi berpindah tempat/tema dan kamu ingin penonton langsung
"merasa" perpindahannya tanpa B-roll video.

## Kapan TIDAK dipakai

- Tanpa cutout yang bersih — tepi cutout bergerigi / ada sisa background
  merusak ilusi lebih parah daripada tidak memakai cutout sama sekali.
- Rotoscope penuh frame-by-frame — TIDAK BISA di Remotion/ffmpeg 1:1;
  butuh After Effects (lihat `../SKILL.md` §7). Pakai PNG cutout siap-pakai
  atau green screen + `chromakey`.
- Background ilustrasi berlisensi tidak jelas — cek lisensi
  (`../../../references/policies.md` §4).

## Input yang dibutuhkan

- Cutout subjek: PNG transparan (remove.bg / Photoshop / green screen).
- Background ilustrasi per tema (hutan, gunung, kota, tekstur).

## Langkah

### APA

Subjek dipotong dari background aslinya (cutout/rotoscope), lalu
diletakkan di atas background ilustrasi yang BERGANTI mengikuti kata yang
diucapkan (hutan, gunung, kota, tekstur).

### CONTOH (dari video referensi)

Ref 3 (marksoy): subjek di-cutout, background ilustrasi
hutan/pegunungan hijau yang berubah mengikuti kata.

### Remotion

Cutout = PNG transparan (dibuat di remove.bg / Photoshop /
green screen); background ilustrasi diganti per segmen (crossfade 0,3 dtk);
cutout `<Img>` absolut di atasnya. [dari-repo]

### ffmpeg

Green screen → `chromakey`, lalu overlay ke background
ilustrasi. Tanpa green screen, cutout harus PNG siap-pakai — ffmpeg tidak
bisa rotoscope otomatis.

Status resep: [teruji] — perintah di bawah dijalankan 4 Des 2026 pada input
sintetis (layar hijau solid + testsrc sebagai background, ffmpeg 8.1.2);
render sukses, `chromakey` + overlay jalan.

```bash
ffmpeg -i subject-greenscreen.mp4 -i forest.jpg -filter_complex "[0:v]chromakey=0x00FF00:0.3:0.1[cut];[1:v]scale=1080:1920[bg];[bg][cut]overlay=0:0[v]" -map "[v]" -c:a aac out.mp4
```

## Biaya / efort

- Tinggi — pekerjaan utamanya adalah MEMBUAT cutout yang bersih (remove.bg /
  Photoshop / green screen saat syuting). Filternya sendiri rendah.
- Ganti background per segmen: rendah (crossfade 0,3 dtk).

## Risiko visual

- Tepi cutout bergerigi / green spill (sisa hijau di rambut/tepi) → subjek
  terlihat "tempelan".
- Background ilustrasi berganti terlalu cepat (<1 detik per tema) →
  penonton pusing; ganti hanya saat tema narasi benar-benar berpindah.
- Skala subjek vs background tidak konsisten antar segmen → subjek
  tiba-tiba membesar/mengecil tanpa alasan.

## Output & kriteria lulus

- Tepi cutout bersih di frame render (zoom frame, cek tepi rambut/baju).
- Background berganti tepat saat tema narasi berpindah, dengan crossfade
  0,3 dtk.

## Perangkap

- Mengira ffmpeg bisa rotoscope otomatis — tidak bisa; tanpa green screen
  atau PNG siap-pakai, teknik ini tidak jalan di ffmpeg.

## Versi yang berjalan

- ffmpeg 8.1.2 [teruji] — perintah `chromakey` di atas (input sintetis,
  4 Des 2026). Kualitas cutout pada footage nyata [perlu-verifikasi]
  (tergantung pencahayaan green screen).
- Remotion 4.0.548 [dari-repo] — contoh PNG cutout + crossfade di atas
  belum di-render ulang di refactor ini [perlu-verifikasi].

## Referensi

- Induk: `../SKILL.md` §2 (prinsip), §3 (matriks keputusan), §7 (batasan
  rotoscope).
- Referensi video: Ref 3 (`../SKILL.md` §9).
