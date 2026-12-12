# Transisi Klip — Katalog + Resep Teruji

Transisi yang bikin klip terasa "AI-edited" (halus, profesional): **bukan
transisi yang paling ramai, tapi yang paling pas di momennya** — halus,
cepat, dan selaras dengan beat/audio.

> **Aturan tertinggi:** kebijakan campaign dan platform SELALU menang
> atas taktik growth. Untuk campaign Whop, transisi adalah edit VISUAL —
> boleh dipakai selama: audio live tetap dipertahankan, on-screen text
> wajib tetap terbaca, dan tidak ada watermark tambahan. Detail kebijakan:
> [`../../references/policies.md`](../../references/policies.md).
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri (4 Des 2026,
> ffmpeg 8.1.2, input sintetis `testsrc` 270x480 + `sine` 440 Hz,
> kecuali disebut lain); `[dari-repo]` = klaim lama, belum diuji ulang;
> `[perlu-verifikasi]` = belum bisa dipastikan.

## Prinsip

1. **Transisi mengikuti beat, bukan asal potong.** Potongan terjadi di
   ketukan musik / akhir kalimat / momen punchline — bukan di tengah kata.
2. **Transisi itu pendek.** 0,2–0,4 detik. Lebih dari 0,5 detik terasa
   lambat untuk Shorts/Reels.
3. **Satu gaya per video.** Pilih 2–3 transisi andalan, pakai konsisten
   sepanjang klip. Jangan campur 8 gaya sekaligus.
4. **Transisi menyembunyikan potongan, bukan memamerkannya.** Penonton
   harus merasakan energinya, bukan memperhatikan efeknya.
5. **Suara ikut transisi.** Whoosh/SFX pendek di tiap transisi bikin
   efeknya terasa 2x lebih halus (lihat §SFX).

## Aturan kepadatan + "potong" vs "transisi"

- **Maks 1 transisi per ±5 detik; hard cut adalah default.**
  2–3 gaya saja per video. Kalau transisi terasa "norak" di review —
  buang, ganti dengan potongan bersih (hard cut). Hard cut yang tepat
  waktu selalu lebih baik daripada transisi yang salah tempat.
- **"Potong tiap 1–2 detik" ≠ "1 transisi per ~5 detik".**
  *Potongan* (cut) adalah pergantian gambar — klip retention tinggi
  memang memotong tiap 1–2 detik (pattern interrupt: potongan, zoom,
  teks, B-roll). *Transisi* adalah EFEK yang menjembatani potongan
  (crossfade, whip pan, flash). Sebagian besar potongan memakai
  **hard cut** (tanpa efek); hanya ~1 dari 3–5 potongan yang diberi
  efek transisi. Jangan memberi efek di tiap potongan — videonya
  malah terasa murahan.

## Matriks transisi → emosi / tipe konten → kapan dilarang

| Transisi | Rasa / emosi | Cocok untuk | DILARANG saat |
|---|---|---|---|
| Zoom punch-in | Energi naik, fokus ke momen | Semua klip (paling sering dipakai) | Momen butuh ketenangan / duka |
| Zoom punch-out | Napas, ganti topik | Semua klip | Di tengah kalimat |
| Whip pan / slide | Cepat, dinamis | Fakta listicle, podcast, split bagi dua | Audio live yang harus utuh terdengar tanpa jeda |
| Flash (putih) | Hentakan, beat drop | Musik/live, klip challenge viral | Berurutan rapat (risiko photosensitive / norak); menutupi teks wajib campaign |
| Dip to black | Emosional, jeda | Mumford/Ella (live), momen sedih/serius | Terlalu sering (klip jadi terasa putus-putus) |
| Crossfade / dissolve | Halus, mengalir | Fakta listicle, live, scene nyambung | Potongan yang butuh energi / punch |
| Speed ramp | Dramatis, sinematik | Sport, klip challenge viral, COD | Audio live (pitch/tempo berubah) — kecuali segmen sangat pendek |
| Blur in/out | Modern, bersih | Semua klip | Wajah/subjek harus tetap tajam terbaca |
| Shake (impact) | Hentakan keras | Gaming, "MATI!", gol, ledakan | Durasi >0,2 dtk; klip tenang; teks sedang dibaca |
| Glitch / RGB split | Energik, Gen Z | Fakta listicle, meme, momen kocak | Konten serius / emosional; campaign yang menuntut teks bersih |
| Circle open / iris | Klasik, fokus | Pembuka klip, reveal | Tengah klip (terasa kuno) |
| Spin | Playful | Antar-fakta (hemat — maks 1x/klip) | Lebih dari 1x per klip |

**JANGAN dipakai di klip Whop:** transisi yang menutup audio live,
menutupi on-screen text wajib, atau menambah watermark.
**JANGAN dipakai berlebihan:** spin + glitch + flash dalam satu klip = norak.

## Indeks (file dipecah 12 Des 2026)

- Katalog resep ffmpeg (zoom punch-in, whip pan, flash, speed ramp,
  shake, dsb.): [`references/transitions-resep.md`](references/transitions-resep.md)
- SFX kit — sintesis + mixing (riser, whoosh, hit, pop, ducking):
  [`references/transitions-sfx.md`](references/transitions-sfx.md)

## Batas dengan editing-advanced

File ini = **katalog transisi + resep + SFX mixing**.
[`../editing-advanced/SKILL.md`](../editing-advanced/SKILL.md) =
**kapan pakai tiap teknik + emosi + kombinasi per jenis video**
(teknik a–p, storytelling 3D, matriks keputusan). Jangan duplikasi
resep dari sana ke sini atau sebaliknya — tautkan saja.

Teknik visual lanjutan (kinetic typography, pill caption, B-roll
takeover, overlay grafik, kartu 3D miring, cutout + background
ilustrasi, mockup UI, matchcut split screen, freeze frame, grow
effect, caption posisi dinamis) ada di `editing-advanced`.

**Posisi caption:** angka "minimal 350px di atas bawah frame" di versi
lama file ini SUDAH DIHAPUS — satu sumber kebenaran posisi caption
adalah
[`../../references/caption-preset.md`](../../references/caption-preset.md)
(Shorts-only tepi bawah y1500–1560; cross-post ≤1248).

## Resep Remotion

Resep Remotion (slide, punch-in spring, blur, flash, shake) dipindah
ke file contoh yang bisa di-render:
[`examples/Transitions.tsx`](examples/Transitions.tsx)
(komponen `Transition`, `PunchIn`, `Shake`, `Flash` — lengkap dengan
import; status `[dari-repo]`, belum diuji render).

## Checklist sebelum render

- [ ] Transisi ditaruh di beat / akhir kalimat / punchline — bukan di tengah kata.
- [ ] Durasi tiap transisi 0,2–0,4 detik (flash 0,1–0,15; dip to black 0,3).
- [ ] Maksimal 1 transisi per ~5 detik; 2–3 gaya saja per video; hard cut sebagai default.
- [ ] Audio live tetap utuh (campaign Whop); SFX hanya di titik transisi, volume di bawah audio live.
- [ ] On-screen text wajib tetap terbaca selama transisi (Mumford/Ella).
- [ ] Verifikasi frame di tiap transisi (frame sebelum, tengah, sesudah) — tidak ada frame hitam/pecah/teks terpotong.
- [ ] Verifikasi durasi A/V (speed ramp) dan luma (flash/dip) sesuai §1–§5.
- [ ] Cek clipping setelah mixing (`volumedetect` max ≤ −1 dB).
- [ ] Kalau transisi terasa "norak" di review — buang, ganti dengan potongan bersih (hard cut).
