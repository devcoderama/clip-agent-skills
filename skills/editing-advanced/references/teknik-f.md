# (f) Kartu 3D miring + rounded corner + drop shadow

> Induk: [`../SKILL.md`](../SKILL.md) (prinsip, matriks keputusan, indeks).
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Tujuan

Video/gambar ditampilkan sebagai "kartu" yang miring (perspektif),
sudut membulat, bayangan lembut, di atas background polos (biasanya abu-abu
terang atau putih). Terasa seperti kartu yang melayang — gaya edit tutorial /
showcase.

## Kapan dipakai

Membuka klip, menampilkan contoh video, atau membandingkan dua
versi (BEFORE/AFTER) tanpa split-screen penuh.

## Kapan TIDAK dipakai

- Di tengah perform musik / campaign Whop — kartu menutupi performer.
- Miring terlalu ekstrem (>~20°) — teks di dalam kartu jadi susah dibaca.
- Kartu dipakai di setiap segmen — kartu adalah "bingkai", bukan isi video.

## Input yang dibutuhkan

- Klip/gambar yang akan dijadikan kartu.
- Background polos (abu-abu terang / putih).

## Langkah

### APA

Video/gambar ditampilkan sebagai "kartu" yang miring (perspektif),
sudut membulat, bayangan lembut, di atas background polos (biasanya abu-abu
terang atau putih). Terasa seperti kartu yang melayang — gaya edit tutorial /
showcase.

### CONTOH (dari video referensi)

Ref 3 (marksoy): kartu video MIRING (perspektif 3D), rounded
corner + drop shadow, di atas background abu-abu terang. Ref 4 (Gaku Lange):
background putih bersih + rounded corner + soft shadow di hampir semua contoh.

### Remotion

`transform: perspective(1200px) rotateX(6deg) rotateY(-10deg)`,
`borderRadius: 32`, `boxShadow: 0 30px 80px rgba(0,0,0,0.35)`,
`overflow: hidden`. Animasikan `rotateY` -18°→-10° dengan spring saat kartu
masuk. (Ini 2.5D, bukan 3D camera beneran — lihat `../SKILL.md` §7.)
[dari-repo]

### ffmpeg

Filter `perspective` (uji dulu — sensitif). Rounded corner +
drop shadow di ffmpeg SANGAT rumit (butuh mask alpha) — untuk kartu seperti
ini, buat di Remotion.

Status resep: [teruji] — perintah `perspective` di bawah dijalankan 4 Des
2026 pada input sintetis (testsrc 270x480, ffmpeg 8.1.2) dengan koordinat
diskalakan ke 270x480; render sukses. Koordinat asli 1080x1920 di bawah
BELUM diuji di resolusi penuh [perlu-verifikasi] — uji di segmen pendek
sebelum render penuh.

```bash
ffmpeg -i in.mp4 -vf "perspective=x0=60:y0=0:x1=1020:y1=0:x2=0:y2=1920:x3=1080:y3=1920,format=yuv420p" -c:a copy out.mp4
```

## Biaya / efort

- Remotion: rendah — CSS saja, 10 menit.
- ffmpeg: tinggi — `perspective` sensitif + rounded corner/drop shadow
  butuh mask alpha; aturan praktis: bila butuh >30 menit di ffmpeg, buat
  di Remotion (`../SKILL.md` §7).

## Risiko visual

- Perspektif terlalu kuat → isi kartu terdistorsi, teks tidak terbaca.
- Kartu + rounded corner + shadow di ffmpeg tanpa mask → tepi kartu kasar /
  shadow tidak muncul.
- Kartu menutupi caption — sisakan zona caption kosong di bawah kartu.

## Output & kriteria lulus

- Kartu terbaca penuh (tidak ada isi terpotong oleh kemiringan), bayangan
  lembut terlihat, background polos bersih.
- Di Remotion: kartu masuk dengan animasi `rotateY` yang halus, bukan
  lompatan.

## Perangkap

- Memaksakan rounded corner + drop shadow di ffmpeg — buang waktu; pindah
  ke Remotion.

## Versi yang berjalan

- ffmpeg 8.1.2 [teruji] — filter `perspective` (input sintetis 270x480,
  4 Des 2026); koordinat 1080x1920 [perlu-verifikasi].
- Remotion 4.0.548 [teruji] — komponen `TiltCard.tsx` ter-render contoh 4 Des 2026 (demo 540p, frame diperiksa). Rounded corner + drop shadow:
  Remotion adalah jalur yang disarankan [dari-repo].

## Referensi

- Induk: `../SKILL.md` §2 (prinsip), §3 (matriks keputusan), §7 (batasan 2.5D).
- Resep pemakaian: `../recipes/fakta-listicle.md` (kartu intro per fakta).
- Referensi video: Ref 3, Ref 4 (`../SKILL.md` §9).
