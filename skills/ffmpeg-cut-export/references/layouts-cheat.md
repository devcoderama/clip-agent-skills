# Layout Cheat Sheet — filtergraph dari render_clip.sh

> Ringkasan filtergraph layout dari `clip-production/scripts/render_clip.sh`
> (repo clip-agent-skills, v3.0.0). Semua layout berakhir dengan
> `format=yuv420p` dan output target **1080x1920**. Bila ada filter ASS,
> filter `ass=` dipasang SETELAH layout, pada file pre-trim TANPA seeking.
> Status tiap layout: `[dari-repo]` — teruji di repo pada input sintetis
> 1920x1080 5 dtk (semua layout -> 1080x1920, durasi 5,015 dtk), kecuali
> `split-bagi-dua` yang di repo masih berlabel draft (perlu uji klip
> podcast nyata). Di skill ini, `v3-split` dan `vertical-crop` sudah
> `[teruji]` ulang lewat `scripts/smoke-test.sh` (T2/T3).

## v3-split — gameplay + facecam (default pipeline)

```
[0:v]split[g][f];
[g]split[gb][gf];
[gb]scale=1080:1240:force_original_aspect_ratio=increase,crop=1080:1240,gblur=sigma=30[bg];
[gf]scale=1080:607[fg];
[bg][fg]overlay=(W-w)/2:(H-h)/2[game];
[f]crop=858:540:0:540,scale=1080:680[face];
[game][face]vstack,format=yuv420p
```

- `FACE_CROP` default `858:540:0:540` (w:h:x:y area wajah).
- Latar = gameplay di-scale 1080:1240 + blur sigma 30; foreground
  gameplay 1080:607 di tengah; facecam 1080:680 di bawah.
- Pelajaran layout (penilaian 4 Des 2026): split-bagi-dua HANYA untuk
  2 orang berdampingan; 1 pembicara -> vertical-crop.

## vertical-crop — 1 pembicara / klip musik statis

```
[0:v]crop=608:1080:656:0,scale=1080:1920,format=yuv420p
```

- `CROP_X` default `656` — geser untuk mengikuti pembicara.
- Klip musik non-vokal yang visualnya statis butuh gerakan (zoom/pan/
  cut) — vertical-crop saja tidak cukup (penilaian C2, 4 Des 2026).

## split-bagi-dua — 2 orang berdampingan (atas/bawah)

```
[0:v]split[a][b];
[a]crop=960:1080:0:0,scale=1080:960[top];
[b]crop=960:1080:960:0,scale=1080:960[bot];
[top][bot]vstack,drawbox=x=0:y=958:w=1080:h=4:color=black@0.5:t=fill,format=yuv420p
```

- `TOP_CROP` default `960:1080:0:0`, `BOT_CROP` default `960:1080:960:0`.
- Garis pemisah `drawbox` 4 px di y=958. Status di repo: draft.

## blur-bg — satu sumber, latar blur

```
[0:v]split[bg][fg];
[bg]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,gblur=sigma=40[bg2];
[fg]scale=1080:607[fg2];
[bg2][fg2]overlay=(W-w)/2:(H-h)/2,format=yuv420p
```

## pip — facecam kecil di pojok kanan bawah

```
[0:v]split[g][f];
[g]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920[game];
[f]crop=858:540:0:540,scale=480:270[face];
[game][face]overlay=W-w-40:H-h-40,format=yuv420p
```

## Pola scale/crop umum

```
scale=W:H:force_original_aspect_ratio=increase,crop=W:H
```

- `increase` = scale sampai sisi TERKECIL memenuhi target, lalu crop
  sisanya — tidak ada distorsi rasio, tidak ada bilah hitam.
- Selalu tutup rantai video dengan `format=yuv420p` (kompatibilitas
  pemutar + encoder H.264).
