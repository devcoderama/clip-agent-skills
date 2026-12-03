# Resep: Review produk singkat — hook masalah + demo + verdict

> Induk: [`../SKILL.md`](../SKILL.md). Preset gaya: `../styles/podcast-clean.yaml`
> (kata kunci + pill) + kartu (f) untuk harga.
> Contoh: review 30-40 dtk — satu produk, satu masalah yang diselesaikan,
> satu verdict jujur. Bukan iklan: sebut kekurangan juga.
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Kapan pakai

Produk yang bisa DIDEMOKAN di kamera dalam <40 dtk. Bila produk butuh
penjelasan >1 menit, buat seri (satu episode = satu fitur), bukan satu
klip panjang.

## Urutan teknik

| Bagian | Teknik | Catatan |
|---|---|---|
| Hook (0-3 dtk) | Kinetic typography masalahnya ("MAHAL?") + produk di tangan | Masalah dulu, produk kemudian — bukan sebaliknya. |
| Demo | B-roll cutaway tiap fitur + pill caption harga/fitur | Satu fitur = satu shot; pill untuk angka (harga, ukuran, baterai). |
| Detail | Freeze frame + panah ke detail kecil | Detail yang tidak kelihatan saat bergerak (port, jahitan, tekstur). |
| Verdict | Kartu 3D miring skor + kata raksasa verdict | Skor jujur (mis. 8/10) + SATU kekurangan disebut. |
| CTA | Pill "LINK DI BIO" / "KOMEN BUAT PART 2" | Satu CTA saja. |

File teknik: (a) `../references/teknik-a.md`, (b) `../references/teknik-b.md`,
(c) `../references/teknik-c.md`, (f) `../references/teknik-f.md`,
(j) `../references/teknik-j.md`, (l) `../references/teknik-l.md`,
(o) `../references/teknik-o.md`, (p) `../references/teknik-p.md`.
SFX kit: `../sfx/README.md`.

## Beat sheet per detik (contoh 35 dtk)

| Detik | Visual | Audio / SFX | Teknik |
|---|---|---|---|
| 0-3 | Kata raksasa "MAHAL?" + produk di tangan, zoom punch-in | Narasi: "Rp500 ribu buat ini?" + hit | (a)+(p) |
| 3-6 | Pill "Rp499.000" + kartu miring produk | Pop saat pill muncul | (b)+(f)+(p) |
| 6-12 | Demo fitur 1: B-roll tangan memakai produk + caption dinamis | Narasi fitur 1; whoosh tiap cut | (c)+(l)+(o) |
| 12-18 | Demo fitur 2: B-roll close-up + pill "BATERAI 40 JAM" | Pop saat angka muncul | (c)+(b)+(p) |
| 18-22 | FREEZE detail kecil (port/jahitan) + panah + lingkaran | Hit di frame beku; narasi menjelaskan detail | (j)+(p) |
| 22-27 | Kekurangan: kata raksasa "TAPI…" + B-roll masalahnya | Error-sting pelan (emosi "sayang") | (a)+(p) |
| 27-32 | Verdict: kartu miring skor "8/10" + kata "WORTH IT" | Ding saat skor muncul | (f)+(a)+(p) |
| 32-35 | Pill "LINK DI BIO" + produk di tangan (loop ke frame awal) | Pop; narasi CTA | (b) |

## Hasil yang diharapkan

- Penonton tahu harga + 2 fitur + 1 kekurangan + verdict dalam 35 detik.
- Verdict terasa jujur karena kekurangannya disebut (bukan iklan).
- Freeze detail memberi alasan menonton ulang ("oh, itu port-nya").

## Kriteria lulus

- [ ] Rubrik `../SKILL.md` §8.2 total ≥15 dari 25.
- [ ] Harga/fitur dalam pill terbaca dalam 0,5 detik; tidak menutupi produk.
- [ ] Verdict menyebut SATU kekurangan nyata (bukan "kekurangannya tidak ada").
- [ ] Bila ada link affiliate / sponsor: diungkap di video + deskripsi (kebijakan platform).
- [ ] SFX di tiap transisi + matched SFX di angka/verdict; max_volume < 0 dB.
- [ ] `pacing_report.py` pada daftar shot: lulus.
