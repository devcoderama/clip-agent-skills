# Skema preset gaya — editing-advanced v3

> Dipakai `clipkit.py --style <nama>` (Wave C, clipkit) untuk memilih
> teknik + caption + pacing + SFX dari jenis konten, tanpa menebak.
> `last_verified: 2026-12-04`. Aturan repo tetap berlaku: maks 2-3 teknik
> per video, kebijakan campaign/platform menang (lihat `../../references/policies.md`).

## Skema (semua field wajib kecuali ditandai opsional)

| Field | Tipe | Aturan |
|---|---|---|
| `name` | string | Nama file = nama preset (mis. `podcast-clean.yaml` -> `podcast-clean`). |
| `version` | integer | Mulai 1; naik tiap perubahan yang mengubah hasil render. |
| `description` | string | Satu kalimat: konten apa + kesan yang dituju. |
| `content_type` | string | Jenis konten: `podcast`, `gaming`, `fakta-listicle`, `musik-perform`, `storytelling`. |
| `techniques` | list 2-3 item | ID teknik (a)-(p) + `name` + `when` (kapan dipakai). WAJIB 2-3, dari SATU baris matriks SKILL.md §3 — jangan campur baris. |
| `caption.style` | enum | `karaoke` (kata-per-kata, ganti warna saja) / `pill` / `dynamic` (posisi berpindah) / `minimal` (hanya kata kunci). |
| `caption.font` | string | Font utama caption. Default repo: Montserrat ExtraBold. |
| `caption.size_px` | integer | 7-9% tinggi frame 1920 = 134-173 px untuk teks raksasa; caption biasa 56-70 px (lihat RESEARCH-2026-12 §3.2). |
| `caption.active_color` | string | Warna kata aktif (hex). |
| `caption.preset` | enum | `shorts-only` (tepi bawah y1500-1560) / `cross-post` (y<=1248). Default `cross-post` bila tayang di >1 platform. |
| `caption.max_words_per_chunk` | integer | Maks 5 kata per chunk (aturan skill). |
| `pacing.cuts_per_minute` | string "min-max" | Rentang target; diukur `pacing_report.py`. |
| `pacing.max_static_shot_sec` | number | 3 (aturan: shot diam >3 dtk = peringatan). |
| `pacing.max_transitions_per_5s` | integer | 1 (hanya transisi berefek; hard cut rapat boleh). |
| `pacing.visual_change_every_sec` | number | Tiap berapa detik minimal ada perubahan visual (target <=4). |
| `sfx.transition` | string | SFX default tiap transisi (dari SFX kit: `whoosh`/`pop`/`riser`/`hit`). |
| `sfx.moment_map` | map | Momen -> SFX matched (teknik (p)); satu momen = satu SFX. |
| `sfx.ducking_db` | number | SFX di bawah narasi/audio utama, -18 s.d. -12 dB. |
| `sfx.max_volume_db` | number | Peak akhir < 0 dB (cek `volumedetect`). |
| `sfx.music_bed_volume` | number/null | Volume bed musik 0-1; `null` = tanpa bed (dialogue/live murni). |
| `colors` | map | `primary`, `accent`, `background` (hex). |
| `fonts` | map | `headline`, `body`, `script` (opsional). |
| `notes` | list | Peringatan khusus preset ini (mis. "jangan tutupi wajah performer"). |

## Validasi (dijalankan clipkit sebelum render)

1. `techniques` berisi 2-3 ID yang semuanya ada di SKILL.md §4 (a)-(p).
2. `caption.size_px` dalam 40-200; `max_words_per_chunk` <= 5.
3. `pacing.max_static_shot_sec` <= 3; `max_transitions_per_5s` <= 1.
4. `sfx.transition` + semua nilai `moment_map` ada di SFX kit
   (`../sfx/assets.yaml` atau hasil `synth_sfx.sh`).
5. `sfx.ducking_db` antara -24 dan -6; `max_volume_db` < 0.

## Daftar preset

| Preset | Untuk | Teknik |
|---|---|---|
| `podcast-clean` | Podcast / talking-head | (a) kinetic, (e) blur-fokus, (b) pill |
| `gaming-hype` | Gaming / stream reaction | (a) kinetic, (j) freeze frame, (d) overlay |
| `fakta-listicle` | Fakta / listicle | (a) kinetic, (k) grow, (b) pill |
| `musik-perform` | Musik / perform live | (d) overlay, (m) grading, (l) caption dinamis |
| `storytelling` | Storytelling / proses | (l) caption dinamis, (c) B-roll, (k) grow |

Status preset: [perlu-verifikasi] di klip nyata — pemetaan tekniknya
diambil dari matriks SKILL.md §3 [dari-repo]; angka pacing/SFX mengikuti
aturan repo yang sudah [teruji] di resep ffmpeg/sintesis. Uji A/B via
performance loop sebelum mengklaim satu preset menaikkan retention.
