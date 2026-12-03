# Resep: Tutorial before-after — kartu miring + reveal hasil

> Induk: [`../SKILL.md`](../SKILL.md). Preset gaya: `../styles/storytelling.yaml`
> (pacing lambat, teks minimal) + kartu (f) dari `podcast-clean` bila perlu.
> Contoh: tutorial edit / masak / DIY 30-45 dtk — "sebelum" jelek, "sesudah" bagus.
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Kapan pakai

Tutorial yang hasilnya BISA dilihat (visual before-after jelas). Bila
hasilnya abstrak (mis. "lebih produktif"), jangan pakai resep ini —
pakai listicle atau storytelling problem → solusi.

## Urutan teknik

| Bagian | Teknik | Catatan |
|---|---|---|
| Hook (0-3 dtk) | Kartu 3D miring "SEBELUM" + label besar | Kartu miring ringan (rotateY -10°), background polos bersih. |
| Masalah | Cutout + background ilustrasi (pindah tema) | Narasi pindah tempat/tema = ganti background. |
| Proses | B-roll cutaway per langkah + caption dinamis | Satu shot per langkah; caption pindah bila menutupi tangan/alat. |
| Reveal | Grow effect hasil akhir + mockup UI | Objek scale masuk ~1 dtk; mockup HP/YouTube bila hasilnya konten. |
| Perbandingan | Matchcut split / kartu SEBELUM vs SESUDAH | Dua kartu berdampingan; JANGAN pakai split bila gerakannya tidak selaras (ganti whip pan / hard cut). |
| CTA | Pill "COBAIN SENDIRI" + mockup UI hasil | Satu CTA saja, 2-3 dtk. |

File teknik: (f) `../references/teknik-f.md`, (g) `../references/teknik-g.md`,
(h) `../references/teknik-h.md`, (i) `../references/teknik-i.md`,
(k) `../references/teknik-k.md`, (l) `../references/teknik-l.md`.
SFX kit: `../sfx/README.md`.

## Beat sheet per detik (contoh 40 dtk)

| Detik | Visual | Audio / SFX | Teknik |
|---|---|---|---|
| 0-3 | Kartu miring "SEBELUM" (hasil jelek) + label besar | Narasi: "Ini hasil pertamaku…" + whoosh masuk | (f)+(o) |
| 3-6 | Kartu miring "SESUDAH" (hasil bagus) berdampingan | Pop saat kartu kedua muncul | (f)+(p) |
| 6-8 | Kata raksasa "BEDANYA 1 LANGKAH" | Hit di kata terakhir | (a)+(p) |
| 8-14 | Langkah 1: B-roll tangan/alat + caption langkah | Narasi langkah 1; whoosh tiap cut | (c)+(l)+(o) |
| 14-20 | Langkah 2: cutout + background ilustrasi baru | Riser kecil sebelum trik utama | (g)+(n) |
| 20-26 | Langkah 3 (trik utama): zoom punch-in + pill "KUNCINYA INI" | Pop saat pill muncul | (a)+(b)+(p) |
| 26-32 | REVEAL: grow effect hasil akhir scale masuk ke clean plate | Ding + hit berurutan (satu momen = satu SFX — pilih ding SAJA bila ragu) | (k)+(p) |
| 32-36 | Split SEBELUM vs SESUDAH (matchcut, gerakan selaras) | Whoosh di batas split | (i)+(o) |
| 36-40 | Mockup UI hasil akhir di HP + pill "COBAIN SENDIRI" | Pop; narasi CTA | (h)+(b) |

## Hasil yang diharapkan

- Penonton melihat JELAS beda sebelum-sesudah dalam 6 detik pertama.
- Trik utama (langkah 3) terasa seperti "rahasia" (pill + zoom + pop).
- Reveal hasil akhir jadi momen yang diingat (grow + ding).

## Kriteria lulus

- [ ] Rubrik `../SKILL.md` §8.2 total ≥15 dari 25.
- [ ] Kartu miring ≤20°, isi kartu tidak terpotong, bayangan lembut terlihat.
- [ ] Grow effect 0,5-2 dtk (tidak terlalu cepat/lambat); objek menyatu dengan clean plate.
- [ ] Caption di dalam preset (ukur dari frame render).
- [ ] Satu momen = satu SFX; max_volume < 0 dB.
- [ ] `pacing_report.py` pada daftar shot: lulus.
