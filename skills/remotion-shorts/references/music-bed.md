# Music Bed + Ducking — Sumber Berlisensi Aman (Remotion Shorts)

> Sumber riset: `../../docs/RESEARCH-2026-12.md` §5.2 + §1.6
> (`last_verified: 2026-12-04`).

## Sumber musik yang boleh dipakai

| Sumber | Lisensi | Komersial? | Atribusi? | Catatan |
|---|---|---|---|---|
| **YouTube Audio Library** (di YouTube Studio) | Lisensi YouTube Audio Library / CC (per trek) | Ya, untuk video YouTube (termasuk monetisasi YPP) | Hanya trek CC (tombol Copy menulis kreditnya) | **Paling aman untuk YouTube** — pre-cleared terhadap Content ID. Cek lisensi sebelum dipakai di luar YouTube |
| **Pixabay Music** (pixabay.com/music/) | Pixabay Content License | Ya (termasuk iklan & video monetisasi) | Tidak (dihargai) | Tidak boleh dijual ulang as-is / dipakai sebagai merek dagang. Simpan License Certificate bila kena klaim Content ID (sebagian trek terdaftar di Content ID) |
| **Mixkit** (mixkit.co/free-stock-music/) | Mixkit Free License | Ya | Tidak | Tanpa signup; WAV+MP3 |
| **Freesound** (freesound.org) — HANYA file CC0 | **Per file: CC0 / CC BY / CC BY-NC / Sampling+** | Tergantung file — **CC BY-NC & Sampling+ DILARANG untuk komersial/iklan** | CC BY: wajib (nama + tautan + lisensi); CC0: tidak | Wajib cek lisensi TIAP file; akun gratis diperlukan untuk unduh |

**JANGAN PERNAH:** tempel lagu komersial dari editor luar (tidak
berlisensi → klaim/blokir mungkin); pakai Freesound CC BY-NC /
Sampling+ untuk konten monetisasi; ganti audio live campaign Whop
dengan musik (aturan repo).

**Satu lagu membawa DUA hak** (komposisi + rekaman); lisensi yang
hanya mencakup satu tidak membersihkan lagu itu.

## Aturan pakai

- Music bed = latar, bukan pemeran utama: musik **-18 s.d. -24 dB di
  bawah narasi** saat narasi bicara (ducking, lihat bawah).
- Jangan menaruh musik di atas hook 3 detik pertama bila mengganggu
  keterbacaan hook — hook harus bekerja tanpa suara.
- Target loudness akhir: -14 LUFS, true peak ≤ -1 dBTP sebagai
  **target kerja** (bukan spek resmi TikTok/IG — RESEARCH §1.7 #10).
- Catat tiap file musik di `sources.md`: judul, URL halaman file,
  lisensi, atribusi bila wajib (lihat `sources-template.md`).

## Template atribusi (bila lisensi mewajibkan)

```text
Musik latar: "<Judul Trek>" oleh <Nama Kreator> (<URL halaman file>),
lisensi <CC BY 4.0 / ...>. Atribusi: <teks atribusi sesuai lisensi>.
```

Simpan teks ini di `sources.md` DAN di deskripsi video bila lisensi
meminta atribusi publik (CC BY).

## Ducking — volume envelope, BUKAN `sidechaincompress`

Perintah lama di `template/README.md` memakai `sidechaincompress`
— **JANGAN PAKAI LAGI** untuk musik latar: deteksi RMS-nya bereaksi
lambat (sidechain 1 dtk yang di-delay hanya menurunkan dialog ~1,5 dB)
sehingga ducking nyaris tidak terasa [teruji — transitions.md].
Pakai `scripts/duck_music.py` (volume envelope deterministis):

```bash
# [teruji] — musik -12 dB dasar, -12 dB lagi saat narasi bicara (total ~-24 dB)
python3 scripts/duck_music.py --narration narasi.wav --music music.wav --output mix.wav
```

Skrip mendeteksi segmen bicara (silencedetect), menurunkan musik
dengan faktor tetap selama segmen itu (pad ±0,05 dtk), lalu mengukur
ulang RMS musik di jendela bicara vs jeda dan melaporkan rasionya.
Hasil terukur audio sintetis (4 Des 2026): segmen bicara 2 dtk →
rasio **-11,5 dB (target -12 dB)**; segmen 1 dtk → -10,2 dB
(meleset ~2 dB karena frame audio `volume` ~21 ms di tepi segmen —
makin pendek segmen, makin besar melesetnya; narasi nyata bersegmen
panjang sehingga efek ini kecil).

Verifikasi ducking **JANGAN** pakai `volumedetect` + `-ss`/`-to`
(memberi angka menyesatkan) — ukur RMS dari PCM hasil decode per
jendela (yang dilakukan skrip ini).
