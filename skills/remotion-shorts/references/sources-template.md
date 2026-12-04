# Template `sources.md` — WAJIB per video (Remotion Shorts)

> Salin file ini menjadi `sources.md` di folder kerja tiap video, isi
> semua bagian, dan JANGAN render final sebelum terisi penuh.
> Aturan: `../SKILL.md` §5.2 + `../../references/policies.md` §4.

## Template (kosong)

```markdown
# Sources — <Judul video> (<tanggal>)

## Fakta
| # | Klaim di naskah | Sumber tepercaya (URL) | Diverifikasi |
|---|---|---|---|
| 1 | ... | ... | ... |

## Gambar (satu baris per scene — gambar harus BERBEDA per scene, §5.3)
| Scene | File | Sumber (URL halaman) | Lisensi | Atribusi |
|---|---|---|---|---|
| Hook | ... | ... | ... | ... |

## Audio
| Peran | File | Sumber (URL halaman) | Lisensi | Atribusi |
|---|---|---|---|---|
| Narasi TTS | ... | ElevenLabs / Piper (draf) / Google Cloud TTS | ... | ... |
| Musik latar | ... | ... | ... | ... |

## Catatan
- Narasi memakai TTS (bukan suara manusia direkam): <ya, ElevenLabs voice ...>.
- Gambar AI: TIDAK ADA / ada di scene ... (bila ada: JANGAN dipakai).
```

## Aturan pengambilan gambar

- **Foto asli ≠ bebas pakai.** Foto jurnalistik / museum / arsip
  tetap punya pemegang hak cipta — cek lisensi SEBELUM dipakai,
  simpan buktinya di tabel di atas. Gambar tanpa lisensi yang jelas
  = **jangan dipakai**.
- Sumber yang umumnya aman (cek PER FILE, bukan per situs):
  Wikimedia Commons (perhatikan lisensi tiap file + atribusi),
  Unsplash/Pexels/Pixabay (baca ketentuan tiap situs), arsip
  museum/lembaga yang menyatakan domain publik/CC.
- **JANGAN:** gambar AI; gambar ber-watermark sumber; foto yang sama
  di dua scene berurutan (re-zoom/re-tint); screenshot video orang
  lain tanpa transformasi + atribusi.
- Bila lisensi meminta atribusi (mis. CC BY): tulis nama kreator +
  tautan + lisensi di `sources.md` DAN di deskripsi video.

## Contoh terisi (video "3 Sifat Gen Z", 3 Des 2026)

```markdown
# Sources — 3 Sifat Gen Z yang Bikin Orang Tua Bingung (2026-12-03)

## Fakta
| # | Klaim di naskah | Sumber tepercaya (URL) | Diverifikasi |
|---|---|---|---|
| 1 | 70% anak muda lebih milih chat daripada telepon; seperempat tidak pernah angkat telepon | Survei Uswitch 2024 (2.000 orang usia 18–34), via Psychology Today / BBC | 2026-12-03 |
| 2 | Emoji 💀 menggantikan 😂 sebagai tanda ketawa di Gen Z | Emojipedia (Jeremy Burge, Jan 2021); CNN; The Guardian | 2026-12-03 |
| 3 | 76% Gen Z mempercepat konten video | Studi Sky Broadband (Nov 2026, 2.000 dewasa) | 2026-12-03 |

## Gambar
| Scene | File | Sumber (URL halaman) | Lisensi | Atribusi |
|---|---|---|---|---|
| Hook | genz-phone.jpg | <URL halaman foto> | <lisensi file> | <bila wajib> |

## Audio
| Peran | File | Sumber (URL halaman) | Lisensi | Atribusi |
|---|---|---|---|---|
| Narasi TTS | narasi-genz-elevenlabs.mp3 | ElevenLabs, voice Senandika (custom) | Lisensi komersial paket berbayar | — |
| Musik latar | — | — | — | — |

## Catatan
- Narasi memakai TTS: ya, ElevenLabs voice Senandika.
- Gambar AI: TIDAK ADA.
```

(Catatan: baris gambar di contoh di atas memakai placeholder
`<URL halaman foto>` / `<lisensi file>` — isi dengan URL + lisensi
asli file yang benar-benar dipakai sebelum render final.)
