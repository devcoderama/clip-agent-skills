# Format Komposisi §5.6 — Detail (Remotion Shorts v3.0.0)

> Detail yang dipindah dari `SKILL.md` §5.6 agar SKILL.md tetap ≤280 baris.
> Semua komposisi berbasis props/JSON dari `template/src/data/formats.ts`,
> terdaftar di `template/src/Root.tsx`, memakai komponen Wave-A
> (`template/src/components/` — jangan ubah). Latar gradien di contoh =
> placeholder; ganti dengan foto asli berlisensi sebelum produksi (§5.3).
> Bukti render [teruji — render penuh 540p, 4 Des 2026]:
> QuoteShort 300f (~45 dtk), RankingShort 480f (~69 dtk),
> StoryShort 510f (~80 dtk), ReactionOverlay 300f (~75 dtk), concurrency 1.

## Tabel komposisi

| Komposisi | Durasi | Struktur | Dipakai untuk |
|---|---|---|---|
| `QuoteShort` | 300f (10 dtk) | Kutipan besar + kata kunci (`KineticType`) + penulis + sumber | Kutipan/motivasi; `source` WAJIB diisi |
| `RankingShort` | 60 + N×120 + 60f | Header + kartu peringkat (`TiltCard`), #N → #1 (open loop) + CTA | Top-N; tiap item butuh bukti singkat + kriteria peringkat yang jelas |
| `StoryShort` | N×150 + 60f | 3 babak: headline pendek + kata kunci (`BlurFocus`) + karaoke narasi | Cerita/narasi; headline ≠ kalimat narasi (jangan tampil dua kali) |
| `ReactionOverlay` | 300f (10 dtk) | Panel klip sumber + panel reaksi (nama, rating, karaoke komentar) | Reaksi berkomentar — komentar WAJIB ada (reaksi diam = tidak bisa dimonetisasi, lihat SKILL.md §12) |

## Aturan komponen

- `PillCaption`/`OverlayGraphic` tampil maks ~2 detik (default 60f) —
  set `durationInFrames` bila harus tampil sepanjang scene.
- Posisi absolut (`top`) dihitung dari frame 1080x1920 — komponen di
  dalam panel memakai `top` relatif panel, bukan frame (lihat SKILL.md §10:
  karaoke ReactionOverlay pernah hilang karena `top: 1330` di dalam panel
  bawah jatuh di y=2386, di luar frame [teruji]).
- `StoryShort`: `scene.text` = headline pendek (1–2 baris); narasi lengkap
  hanya di `words` karaoke — bila `text` = kalimat narasi penuh, teks
  tampil dua kali [teruji].

## Frame kunci per format (SKILL.md §5.8)

- Quote — kata kunci + penulis + sumber terbaca, tanpa overlap.
- Ranking — tiap peringkat (#N → #1) + CTA; hindari frame tepat di
  batas transisi (slide 0,3 dtk — konten masih di luar frame).
- Story — headline + kata kunci + karaoke (tanpa duplikasi teks); pill
  babak tampil (set `durationInFrames` PillCaption = durasi scene).
- Reaction — panel sumber + karaoke komentar tampil; overlay heart
  hanya ~2 detik pertama (default komponen).
