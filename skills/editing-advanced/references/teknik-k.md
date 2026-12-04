# (k) Grow effect — objek scale masuk ke frame

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Ambil objek dari satu klip (rotoscope), lalu scale-kan masuk ke
dalam frame lain yang tadinya kosong (clean plate). Objek "tumbuh" ke dalam
adegan.

## Kapan dipakai

Reveal objek/karakter, atau saat ingin satu elemen muncul secara
dramatis di tengah adegan yang tenang.

## Kapan TIDAK dipakai

- Tanpa clean plate (frame kosong yang cocok) — objek "tumbuh" di atas
  adegan yang ramai terlihat seperti tempelan.
- Rotoscope penuh (mask animasi per frame) — butuh After Effects; di sini
  pakai PNG cutout siap-pakai (`../SKILL.md` §7).
- Objek muncul berulang kali dengan grow yang sama — reveal kehilangan
  efek kejutnya.

## Input yang dibutuhkan

- Objek: PNG cutout siap-pakai (rotoscope penuh TIDAK bisa di ffmpeg).
- Clean plate: background polos/foto kosong yang cocok dengan objek.

## Langkah

### APA

Ambil objek dari satu klip (rotoscope), lalu scale-kan masuk ke
dalam frame lain yang tadinya kosong (clean plate). Objek "tumbuh" ke dalam
adegan.

### CONTOH (dari video referensi)

Ref 4 (Gaku Lange) — tren #2 "GROW EFFECT": dua klip (satu
dengan objek di frame, satu clean plate kosong); rotoscope objeknya lalu
scale masuk.

### Remotion

Objek = PNG cutout; clean plate = background polos/foto
kosong; scale 0→1 dengan `spring` (overshoot sedikit = terasa "tumbuh",
`damping: 14, stiffness: 160`). [dari-repo]

### ffmpeg

Overlay objek PNG dengan scale beranimasi (`scale` expression
dengan `t`) di atas clean plate. Rotoscope penuh (mask animasi per frame)
butuh After Effects — di sini pakai PNG cutout siap-pakai.

> **Koreksi resep lama [teruji]:** resep lama memakai `-loop 1` hanya pada
> background + `shortest=1` pada overlay — diuji 4 Des 2026 (ffmpeg 8.1.2)
> dan GAGAL: output hanya 1 frame (0,04 detik), karena `shortest=1`
> memotong di input terpendek (objek PNG = 1 frame). Perbaikan teruji:
> beri `-loop 1` pada KEDUA input dan HAPUS `shortest=1`; durasi diatur
> `-t`. Jangan pakai resep lama.

Status resep (versi perbaikan): [teruji] — dijalankan 4 Des 2026 pada input
sintetis (gambar 1080x1920 + PNG objek, ffmpeg 8.1.2); output 3,0 detik /
75 frame, scale objek tumbuh sesuai `t`.

```bash
ffmpeg -y -loop 1 -t 3 -i bg.jpg -loop 1 -t 3 -i object.png -filter_complex "[1:v]scale=w='800*min(1,0.1+0.9*t/1)':h=-1:eval=frame[obj];[0:v][obj]overlay=(W-w)/2:(H-h)/2[v]" -map "[v]" -t 3 -c:a copy out.mp4
```

Catatan: `eval=frame` WAJIB pada `scale` bila ekspresi memakai `t` — tanpa
itu ffmpeg menolak ("Expressions with frame variables 'n', 't', 'pos' are
not valid in init eval_mode") [teruji].

## Biaya / efort

- Sedang — menyiapkan PNG cutout + clean plate yang cocok adalah pekerjaan
  utamanya; filternya rendah.
- Tinggi bila cutout harus dibuat dari footage bergerak (rotoscope) — itu
  pekerjaan After Effects, bukan ffmpeg.

## Risiko visual

- Objek tumbuh terlalu cepat (<0,5 detik) → penonton tidak sempat
  mengenali objeknya; terlalu lambat (>2 detik) → terasa lemas.
- Clean plate tidak cocok (pencahayaan/arah bayangan beda dari objek) →
  objek terlihat "melayang", tidak menyatu dengan adegan.
- Scale tanpa overshoot spring (di Remotion) → tumbuh terasa kaku/mekanis.

## Output & kriteria lulus

- Objek scale 0→1 dalam ~1 detik, mendarat di posisi yang menyatu dengan
  clean plate (cek frame akhir: bayangan/skala masuk akal).
- Durasi output sesuai `-t` (bukan 1 frame — verifikasi dengan `ffprobe`).

## Perangkap

- Menyalin resep lama (`shortest=1` + satu `-loop 1`) — output 1 frame.
  Selalu verifikasi durasi output dengan `ffprobe` setelah render.

## Versi yang berjalan

- ffmpeg 8.1.2 [teruji] — versi perbaikan di atas (input sintetis,
  4 Des 2026). Resep lama (dengan `shortest=1`) [teruji] GAGAL — jangan
  dipakai.
- Remotion 4.0.548 [teruji] — komponen `GrowEffect.tsx` ter-render contoh 4 Des 2026 (demo 540p, frame diperiksa; spring damping 14, stiffness 160).

## Referensi

- Induk: `../SKILL.md` §2 (prinsip), §3 (matriks keputusan), §7 (batasan
  rotoscope).
- Referensi video: Ref 4 (`../SKILL.md` §9).
