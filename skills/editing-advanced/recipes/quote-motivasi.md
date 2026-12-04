# Resep: Quote / motivasi — kata raksasa + grading emosional

> Induk: [`../SKILL.md`](../SKILL.md). Preset gaya: `../styles/storytelling.yaml`.
> Contoh: quote 15-25 dtk — satu kalimat, satu emosi, satu payoff.
> Format seri: satu quote = satu episode (lihat fyp-strategy playbook seri).
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Kapan pakai

Satu quote/kalimat yang berdiri sendiri dan emosinya jelas (semangat,
tenang, marah, haru). Bila butuh penjelasan panjang, ini bukan formatnya —
pakai storytelling atau listicle.

## Urutan teknik

| Bagian | Teknik | Catatan |
|---|---|---|
| Hook (0-3 dtk) | Kinetic typography kata pertama raksasa + grading gelap | Mulai di kata paling kuat, bukan "Halo guys". |
| Tengah | B-roll cutaway per frasa + caption dinamis | Satu frasa = satu visual; ganti gambar tiap frasa. |
| Emosi | Color grading per-segmen | Gelap -> hangat saat emosi berubah; JANGAN grading tiap kata. |
| Payoff | Kata kunci terakhir raksasa + grow + hit | Kata terakhir = yang diingat; beri hening 0,5 dtk sesudahnya. |
| Ending | Loop close ke frame awal | Frame akhir = setup yang sama seperti awal (replay). |

File teknik: (a) `../references/teknik-a.md`, (c) `../references/teknik-c.md`,
(k) `../references/teknik-k.md`, (l) `../references/teknik-l.md`,
(m) `../references/teknik-m.md`, (o) `../references/teknik-o.md`,
(p) `../references/teknik-p.md`. SFX kit: `../sfx/README.md`.

## Beat sheet per detik (contoh 20 dtk)

| Detik | Visual | Audio / SFX | Teknik |
|---|---|---|---|
| 0-2 | Kata raksasa "GAGAL" (putih, layar gelap) | Hening 0,5 dtk, lalu narasi pelan | (a) |
| 2-5 | B-roll orang berjalan sendiri (grading dingin/biru) + caption "bukan akhir" | Narasi; whoosh lembut di cut | (c)+(m)+(o) |
| 5-9 | Kata "TAPI" script miring + B-roll matahari terbit | Riser pelan 0,6 dtk | (a)+(n) |
| 9-13 | Grading berubah dingin -> hangat; caption "AWAL YANG BARU" | Narasi naik; swoosh di perubahan grading | (m)+(o) |
| 13-17 | Kata kunci terakhir "MULAI LAGI" grow masuk raksasa | Hit tepat di kata terakhir | (a)+(k)+(p) |
| 17-20 | Hening + frame awal kembali (loop close) + pill kecil sumber quote | Tanpa SFX (jeda dramatis disengaja) | (b) |

## Hasil yang diharapkan

- Satu emosi, satu kalimat yang diingat — bukan 3 quote dalam 1 video.
- Perubahan grading TERASA (dingin -> hangat), bukan sekadar filter.
- Loop close membuat penonton replay tanpa sadar.

## Kriteria lulus

- [ ] Rubrik `../SKILL.md` §8.2 total ≥15 dari 25.
- [ ] Kata terakhir terbaca penuh dalam 0,5 detik kemunculannya.
- [ ] Grading berubah MAKS 1x per video (pergantian emosi), bukan tiap kata.
- [ ] SFX hanya di momen kunci (riser + hit); jeda dramatis akhir TANPA SFX.
- [ ] Atribusi quote benar (nama pengarang di pill akhir / deskripsi) — jangan klaim quote orang sebagai quote sendiri.
- [ ] `pacing_report.py` pada daftar shot: lulus (shot diam maks 3 dtk — gerakan kamera/zoom dihitung sebagai perubahan).
