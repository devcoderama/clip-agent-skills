# Resep: Gaming / stream reaction — clutch + freeze + overlay

> Induk: [`../SKILL.md`](../SKILL.md). Preset gaya: `../styles/gaming-hype.yaml`.
> Contoh: klip stream/gameplay 30-45 dtk (Speed/Windah-style: facecam +
> gameplay). Audio live stream/game JANGAN diganti musik.
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## Kapan pakai

Momen gameplay/stream yang punya SATU puncak emosi (clutch, kill,
gagal lucu, jump scare). Bila tidak ada puncak yang jelas, jangan pakai
resep ini — pakai potongan highlight biasa dari `clip-production`.

## Urutan teknik

| Bagian | Teknik | Catatan |
|---|---|---|
| Hook (0-3 dtk) | Kinetic typography kata raksasa + zoom punch-in | Kata teriakan/clutch HARUS raksasa; mulai di momen paling keras. |
| Tengah | B-roll cutaway gameplay <-> facecam + pill caption | Potong tiap 1-2 dtk (hard cut); pill untuk skor/istilah. |
| Puncak (clutch) | Freeze frame + panah/lingkaran + hit | Freeze MAKS 1x per video, 1-3 dtk; panah menunjuk detailnya. |
| Reaksi | Overlay grafik (hati/ikon) + caption dinamis | Maks 1-2 overlay per scene; caption pindah bila menutupi facecam. |
| Ending | Loop ke awal / punchline cepat | Frame akhir mengalir ke frame awal (loop close). |
| Sepanjang video | SFX transisi di SETIAP ganti scene + matched SFX di momen kunci | Clutch = hit; gagal lucu = error-sting; skor naik = pop. |

File teknik: (a) `../references/teknik-a.md`, (b) `../references/teknik-b.md`,
(d) `../references/teknik-d.md`, (j) `../references/teknik-j.md`,
(l) `../references/teknik-l.md`, (o) `../references/teknik-o.md`,
(p) `../references/teknik-p.md`. SFX kit: `../sfx/README.md`.

## Beat sheet per detik (contoh 36 dtk)

| Detik | Visual | Audio / SFX | Teknik |
|---|---|---|---|
| 0-1 | Kata raksasa "CLUTCH!" memenuhi layar di atas gameplay | Teriakan streamer (live) + hit | (a) |
| 1-3 | Zoom punch-in ke facecam, kata mengecil jadi pill "1 VS 3" | Whoosh di cut | (a)+(b)+(o) |
| 3-8 | Gameplay + facecam bergantian tiap 1-2 dtk (hard cut) | Audio live; whoosh tiap ganti scene | (c)+(o) |
| 8-10 | Pill "HP TINGGAL 10" di atas gameplay | Pop saat pill muncul | (b)+(p) |
| 10-14 | Build-up: riser + zoom pelan ke crosshair | Riser 0,6 dtk sebelum tembakan | (o)+(n) |
| 14-17 | FREEZE frame kill + panah ke crosshair + lingkaran | Hit tepat di frame beku; hening 0,5 dtk sesudahnya | (j)+(p) |
| 17-22 | Unfreeze: gameplay lanjut, overlay hati "+1.2K" | Sorakan live; ding saat overlay muncul | (d)+(p) |
| 22-28 | Facecam reaksi besar + caption dinamis (pindah ke atas saat tangan menutupi bawah) | Audio live; whoosh tiap cut | (l)+(o) |
| 28-33 | Replay kilat momen kill (0,5x, 3 dtk) + kata raksasa "GILA!" | Hit di tiap replay cut | (a)+(o) |
| 33-36 | CTA pill "KOMEN MOMEN TERBAIKMU" + loop ke frame awal | Pop; audio live memudar | (b) |

## Hasil yang diharapkan

- Penonton paham taruhannya (1 vs 3, HP 10) tanpa suara dalam 3 detik.
- Puncak clutch terasa "berhenti" (freeze) lalu meledak (hit + reaksi).
- Satu video = satu puncak; jangan tumpuk 2 clutch dalam satu klip.

## Kriteria lulus

- [ ] Rubrik `../SKILL.md` §8.2 total ≥15 dari 25.
- [ ] Freeze frame 1-3 dtk dengan panah/lingkaran; sudut frame beku = sudut klip.
- [ ] Caption di dalam preset (ukur dari frame render).
- [ ] SFX di tiap transisi + matched SFX di clutch saja; max_volume < 0 dB.
- [ ] Audio live TIDAK diganti musik; SFX di bawah audio live.
- [ ] `pacing_report.py` pada daftar shot: lulus (tanpa LONG_STATIC_SHOT).
