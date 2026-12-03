# Transisi Klip — Panduan

Transisi yang bikin klip terasa "AI-edited" (halus, profesional, viral): **bukan transisi yang paling ramai, tapi yang paling pas di momennya** — halus, cepat, dan selaras dengan beat/audio. Satu transisi per ~5 detik maksimal; kalau tiap potongan pakai transisi, videonya malah terasa murahan.

> Aturan ini berlaku untuk semua klip (klip streamer viral, klip challenge, klip gaming Indonesia, Clip Ship, shorts fakta listicle). Untuk campaign Whop (Mumford/Ella), transisi adalah edit VISUAL — boleh dipakai, selama: audio live tetap dipertahankan, on-screen text wajib tetap terbaca, dan tidak ada watermark tambahan.

## Prinsip (kenapa video AI terasa halus)

1. **Transisi mengikuti beat, bukan asal potong.** Potongan terjadi di ketukan musik / di akhir kalimat / di momen punchline — bukan di tengah kata.
2. **Transisi itu pendek.** 0,2–0,4 detik. Lebih dari 0,5 detik terasa lambat untuk Shorts/Reels.
3. **Satu gaya per video.** Pilih 2–3 transisi andalan, pakai konsisten sepanjang klip. Jangan campur 8 gaya sekaligus.
4. **Transisi menyembunyikan potongan, bukan memamerkannya.** Penonton harus merasakan energinya, bukan memperhatikan efeknya.
5. **Suara ikut transisi.** Whoosh/SFX pendek di tiap transisi bikin efeknya terasa 2x lebih halus (lihat §5).

## Katalog transisi

| Transisi | Rasa | Durasi | Pakai saat | Cocok untuk |
|---|---|---|---|---|
| **Zoom punch-in** | Energi naik, fokus ke momen | 0,3 dtk | Punchline, reaksi, gol/kejadian penting | Semua klip (paling sering dipakai) |
| **Zoom punch-out** | Napas, ganti topik | 0,3 dtk | Akhir segmen, sebelum scene baru | Semua klip |
| **Whip pan / slide** | Cepat, dinamis | 0,25–0,35 dtk | Ganti scene / ganti pembicara | Shorts fakta listicle, podcast, split bagi dua |
| **Flash (putih)** | Hentakan, beat drop | 0,1–0,15 dtk | Beat drop, gol, momen "wow" | Musik/live, klip challenge viral |
| **Dip to black** | Emosional, jeda | 0,3 dtk | Momen sedih/serius, sebelum punchline | Mumford/Ella (live) |
| **Crossfade / dissolve** | Halus, mengalir | 0,3–0,5 dtk | Ganti scene yang temanya nyambung | Shorts fakta listicle, live |
| **Speed ramp** | Dramatis, sinematik | 0,5–1 dtk | Aksi cepat → slow-mo di momen kunci | Sport, klip challenge viral, COD |
| **Blur in/out** | Modern, bersih | 0,25 dtk | Ganti scene tanpa potongan kasar | Semua klip |
| **Shake (impact)** | Hentakan keras | 0,15–0,2 dtk | Pukulan, gol, ledakan, "MATI!" | Gaming, klip streamer Indonesia |
| **Glitch / RGB split** | Energik, Gen Z | 0,15–0,2 dtk | Momen kocak / absurd | Shorts fakta listicle, meme |
| **Circle open / iris** | Klasik, fokus | 0,4 dtk | Pembuka klip, reveal | Pembuka shorts fakta |
| **Spin** | Playful | 0,3–0,4 dtk | Transisi antar fakta | Shorts fakta listicle (hemat — maks 1x/klip) |

**JANGAN dipakai di klip Whop:** transisi yang menutup audio live, menutupi on-screen text wajib, atau menambah watermark. **JANGAN dipakai berlebihan:** spin + glitch + flash dalam satu klip = norak.

## Resep ffmpeg (pipeline klip: streamer viral / challenge / gaming Indonesia / Clip Ship)

### 1. Scene-to-scene: `xfade` (dua segmen → satu)

```bash
ffmpeg -i seg1.mp4 -i seg2.mp4 -filter_complex \
"[0:v][1:v]xfade=transition=fade:duration=0.3:offset=9.7,format=yuv420p[v]; \
 [0:a][1:a]acrossfade=d=0.3[a]" \
-map "[v]" -map "[a]" -c:v libx264 -c:a aac out.mp4
```

- `offset` = detik saat transisi MULAI (di segmen pertama). `duration` = lama transisi.
- Ganti `transition=` sesuai katalog: `fade` (crossfade), `wipeleft`/`wiperight` (whip pan), `slideleft`/`slideright` (slide), `smoothleft`/`smoothright` (slide halus), `circleopen` (iris), `dissolve`, `pixelize` (glitch-ish), `fadeblack` (dip to black), `fadewhite` (flash putih), `hblur` (blur).
- **Audio:** selalu pasangkan `xfade` dengan `acrossfade` (d sama) supaya audio tidak putus kasar.
- Daftar lengkap transisi `xfade`: `fade`, `wipeleft`, `wiperight`, `wipeup`, `wipedown`, `slideleft`, `slideright`, `slideup`, `slidedown`, `smoothleft`, `smoothright`, `smoothup`, `smoothdown`, `circlecrop`, `rectcrop`, `circleopen`, `circleclose`, `horzopen`, `horzclose`, `vertopen`, `vertclose`, `diagbl`, `diagbr`, `diagtl`, `diagtr`, `hlslice`, `hrslice`, `vuslice`, `vdslice`, `dissolve`, `pixelize`, `radial`, `hblur`, `fadeblack`, `fadewhite`.

### 2. Zoom punch-in (di dalam satu segmen, di momen kunci)

```bash
# Zoom 1.0 -> 1.10 selama 2 detik, mulai detik ke-10 (fps 30, 60 frame)
ffmpeg -i seg.mp4 -vf \
"trim=start=10:end=12,setpts=PTS-STARTPTS, \
 zoompan=z='min(1+0.1*on/60,1.1)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30" \
-c:v libx264 -c:a copy punch.mp4
```

- `on` = nomor frame output; `1+0.1*on/60` = zoom naik 10% selama 60 frame (2 detik @30fps). `min(...,1.1)` = berhenti di 1.10.
- Untuk punch-in CEPAT (0,3 dtk = 9 frame): ganti `on/60` jadi `on/9` dan `1.1` jadi `1.08`.
- **Uji dulu di segmen pendek** sebelum dipakai di render penuh — `zoompan` sensitif terhadap fps dan ukuran input.
- Alternatif yang lebih aman: punch-in di **Remotion** (lihat §4) atau potong segmen lalu `scale` + `crop` statis (zoom tetap, tanpa animasi).

### 3. Speed ramp (slow-mo di momen kunci)

```bash
# Segmen 10-11 detik jadi slow-mo 0.5x (durasi jadi 2 detik)
ffmpeg -i seg.mp4 -vf \
"trim=start=10:end=11,setpts=PTS-STARTPTS,setpts=2*PTS" \
-af "atempo=0.5" -c:v libx264 -c:a aac slow.mp4
```

- `setpts=2*PTS` = video 0.5x (lambat); `setpts=0.5*PTS` = video 2x (cepat).
- Audio ikut melambat: `atempo=0.5`. Kalau audio tidak boleh berubah (live music), **jangan** pakai `atempo` — potong audio terpisah atau biarkan audio jalan normal dan hanya video yang slow-mo (sinkronisasi akan bergeser — hanya untuk momen sangat pendek).
- Speed ramp yang terasa "AI": cepat (1.5x) → normal → slow-mo (0.5x) di momen kunci, lalu kembali normal. Rangkai 3 segmen dengan `xfade` di antaranya.

### 4. Flash putih / dip to black (di titik beat)

```bash
# Flash putih 0,15 detik di detik ke-5
ffmpeg -i in.mp4 -vf \
"fade=t=in:st=5:d=0.075:color=white,fade=t=out:st=5.075:d=0.075:color=white" \
-c:a copy out.mp4

# Dip to black 0,3 detik di detik ke-8
ffmpeg -i in.mp4 -vf \
"fade=t=in:st=8:d=0.15:color=black,fade=t=out:st=8.15:d=0.15:color=black" \
-c:a copy out.mp4
```

- Flash = `fade in` + `fade out` putih berurutan (total 0,15 dtk). Dip to black = sama dengan warna hitam (total 0,3 dtk).
- Taruh TEPAT di beat / di momen punchline (cek waveform audio atau transkrip).

### 5. Shake (impact, 0,2 detik)

```bash
# Goyang kecil di detik ke-3 (crop + translate acak cepat)
ffmpeg -i in.mp4 -vf \
"crop=iw-20:ih-20:10+10*sin(2*PI*t*25):10+10*cos(2*PI*t*25)" \
-c:a copy out.mp4
```

- Hanya untuk momen SANGAT pendek (0,15–0,2 dtk) — potong segmennya dulu, terapkan shake, lalu rangkai kembali. Shake di sepanjang klip = bikin pusing.
- Alternatif yang lebih terkontrol: shake di **Remotion** (lihat §4).

## Resep Remotion (shorts fakta listicle / Shorts narasi)

Remotion adalah tempat transisi paling mudah dan paling halus — pakai `interpolate` + `spring` dari `remotion`.

```tsx
import { interpolate, spring, useCurrentFrame, useVideoConfig } from "remotion";

// 1. Slide antar scene (0,3 detik, ganti scene = ganti gambar — aturan pemilik channel)
const slide = interpolate(frame, [0, 9], [100, 0], { extrapolateRight: "clamp" }); // geser dari kanan
// style: transform: `translateX(${slide}%)`

// 2. Zoom punch-in (spring — terasa organik, gaya video AI)
const zoom = spring({ frame, fps, config: { damping: 100, stiffness: 200 } });
const scale = interpolate(zoom, [0, 1], [1, 1.08]);
// style: transform: `scale(${scale})`

// 3. Blur in/out
const blur = interpolate(frame, [0, 8], [8, 0], { extrapolateRight: "clamp" });
// style: filter: `blur(${blur}px)`

// 4. Flash putih di beat (frame tertentu)
const flash = interpolate(frame, [beat, beat + 4], [0.9, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
// overlay div putih dengan opacity: flash

// 5. Shake (impact, 6 frame)
const shake = Math.sin(frame * 2.5) * 6 * (frame < 6 ? 1 : 0);
// style: transform: `translateX(${shake}px)`
```

- **Standar yang sudah terbukti di video fakta listicle v2:** transisi slide 0,3 detik + Ken Burns + color grading per fakta. Tambahkan punch-in (spring) di punchline dan flash di beat — itu yang bikin terasa seperti video AI.
- Aturan scene tetap berlaku: **ganti scene = ganti gambar** (foto benar-benar berbeda, bukan re-zoom/re-tint).

## Suara transisi (SFX — separuh dari "rasa halus")

Transisi tanpa suara terasa "kering". Tambahkan SFX pendek di tiap transisi:

| Transisi | SFX | Durasi |
|---|---|---|
| Whip pan / slide | Whoosh | 0,2–0,3 dtk |
| Zoom punch-in | Whoosh naik / "riser" pendek | 0,2 dtk |
| Flash | "Hit" / "impact" | 0,1 dtk |
| Dip to black | Suara turun / low thud | 0,3 dtk |
| Speed ramp | Risers + "hit" di titik slow-mo | 0,5 dtk |
| Glitch | Glitch zap | 0,15 dtk |

- Sumber SFX bebas lisensi: YouTube Audio Library, Pixabay, Freesound (cek lisensi per file).
- **Untuk campaign Whop:** SFX boleh ditambahkan ASALKAN audio live tidak ditutupi — SFX hanya di titik transisi (0,2 dtk), volume di bawah audio live. Jangan pernah ganti audio live dengan musik.
- Campur SFX dengan ffmpeg: `amix` / `adelay` (delay SFX ke detik transisi).

```bash
# Tambah whoosh di detik ke-5 (whoosh.wav 0,3 dtk)
ffmpeg -i video.mp4 -i whoosh.wav -filter_complex \
"[1:a]adelay=5000|5000[whoosh];[0:a][whoosh]amix=inputs=2:duration=first[a]" \
-map 0:v -map "[a]" -c:v copy -c:a aac out.mp4
```

## Teknik lanjutan dari referensi

Teknik editing visual tingkat lanjut — kinetic typography, pill caption,
B-roll takeover, overlay grafik, blur-untuk-fokus, kartu 3D miring, cutout +
background ilustrasi, mockup UI, matchcut split screen, freeze frame, grow
effect, caption posisi dinamis + safe zone Shorts, color grading per-segmen,
sound design — ada di **`../editing-advanced/SKILL.md`**.

Teknik-teknik itu dianalisis frame-by-frame dari 4 video tutorial
BEFORE/AFTER (edit podcast, marksoy di Premiere Pro + After Effects, Gaku
Lange "Recent Visual Editing Trends"). Setiap teknik dilengkapi contoh dari
referensi + cara buat di Remotion dan di ffmpeg + resep kombinasi per jenis
video (fakta listicle, podcast/talking-head, musik/perform).

**Kapan pakai:** kalau transisi di skill ini sudah tidak cukup — mis. video
butuh kata raksasa, B-roll yang mengilustrasikan tiap kata, caption yang
berpindah posisi mengikuti aksi, atau mockup UI. Aturan yang sama berlaku:
pilih 2–3 teknik per video, jangan semua sekaligus. Dan ingat safe zone
Shorts (teknik (l) di skill itu): sisi bawah caption minimal 350px di atas
bawah frame 1920 — jangan sampai caption ketutup judul video.

## Checklist sebelum render

- [ ] Transisi ditaruh di beat / akhir kalimat / punchline — bukan di tengah kata.
- [ ] Durasi tiap transisi 0,2–0,4 detik (flash 0,1–0,15; dip to black 0,3).
- [ ] Maksimal 1 transisi per ~5 detik; 2–3 gaya saja per video.
- [ ] Audio live tetap utuh (campaign Whop); SFX hanya di titik transisi, volume di bawah audio live.
- [ ] On-screen text wajib tetap terbaca selama transisi (Mumford/Ella).
- [ ] Verifikasi frame di tiap transisi (frame sebelum, tengah, sesudah) — tidak ada frame hitam/pecah/teks terpotong.
- [ ] Kalau transisi terasa "norak" di review — buang, ganti dengan potongan bersih (hard cut). Hard cut yang tepat waktu selalu lebih baik daripada transisi yang salah tempat.
