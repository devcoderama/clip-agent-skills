# Perangkap Lapangan — Gejala → Penyebab → Perbaikan

> Tabel lengkap (a)–(j), dipindah dari `SKILL.md` §6 (4 Des 2026)
> supaya `SKILL.md` tetap ≤300 baris. Isi TIDAK berubah.
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri;
> `[dari-repo]` = klaim lama, belum diuji ulang;
> `[perlu-verifikasi]` = belum bisa dipastikan.

| # | Gejala | Penyebab | Perbaikan | Status |
|---|---|---|---|---|
| (a) | Section download mendarat **+10 dtk terlambat** | yt-dlp `--download-sections` mulai dari keyframe | Minta section 10 dtk lebih awal + verifikasi start via transkripsi sebelum render | `[dari-repo]` |
| (b) | Section download hasilkan file **terpotong** | `--force-keyframes-at-cuts` + re-encode | Pakai `--downloader native` dengan `-c copy`, tanpa re-encode. **Utamakan `-c copy`.** | `[dari-repo]` |
| (c) | `--download-sections` **gagal total** | Video tertentu tidak mendukung section | Download audio penuh (format 249) dulu, potong lokal | `[dari-repo]` |
| (d) | File section punya **~5 dtk pre-roll keyframe** | Keyframe sebelum start section ikut terunduh | Jangan asumsikan file mulai di awal section | `[dari-repo]` |
| (e) | Subtitle **bergeser** setelah render | Output seeking (`-ss` setelah `-i`) tidak me-reset timestamp untuk filter `subtitles` | Dua langkah: pre-trim sumber ke file bersih, render dari file itu **tanpa seeking** | `[dari-repo]` |
| (f) | Download HLS jalan 0,001x / macet AV1; file `.part` ke-reset 0 | Format default resolve ke SABR itag 616 atau AV1; `--concurrent-fragments` | Paksa H.264 DASH: `-f "bestvideo[height<=1080][vcodec^=avc1]+bestaudio"`; jangan pakai `--concurrent-fragments` | `[dari-repo]` |
| (g) | Timing subtitle meleset ~4,5 dtk | Model Whisper `base` | Timing acuan = model `small` | `[dari-repo]` |
| (h) | Transkripsi gagal `PyAV` / `av.open()` | faster-whisper diberi path file (jalur PyAV, sensitif versi `av`) | Decode via `wave` → numpy array (lihat Langkah 3) | `[teruji]` |
| (i) | Render mati/rusak tengah jalan | Service restart membunuh proses foreground | Render detached (`nohup`); kill by PID, bukan `pkill -f` pola sendiri | `[dari-repo]` |
| (j) | Subtitle raksasa / nyaris tak terlihat | Quirk libass: PlayRes default 384x288 → skala ~6,67x | Pakai preset ASS PlayRes eksplisit (`references/caption-preset.md`); JANGAN "perbaiki" FontSize=13 lama menjadi 40 di file lama | `[dari-repo]` |

## Perangkap baru (Fase 2, v3)

| # | Gejala | Penyebab | Perbaikan | Status |
|---|---|---|---|---|
| (k) | Klip render default lalu QA default = FAIL caption palsu (atau sebaliknya lolos palsu di TikTok/Reels) | Default preset caption tidak konsisten: `make_ass.py` dulu `shorts-only`, `qa_check.py` `cross-post` | Default disamakan ke `cross-post` (4 Des 2026); `--platform` memilih preset otomatis; `--preset` eksplisit menang | `[teruji]` |
| (l) | Skor wajah YuNet terbaca 271,6 (bukan 0–1) | Di cv2 5.1.0, confidence ada di elemen TERAKHIR baris hasil (indeks 14), bukan `f[4]` | `reframe.py` membaca `row[-1]` sebagai skor | `[teruji]` |
| (m) | `remove_deadair` / `auto_punch` menggeser audio vs video | Segmen audio dipotong tanpa `atrim` yang sama, atau `acrossfade` tanpa `xfade` pendamping | Potong video+audio dengan trim yang sama; tiap `acrossfade` dipasangkan `xfade` durasi sama | `[teruji]` |
| (n) | Shake `crop` + `enable` gagal / zoom statis di semua frame | Filter `crop` tidak mendukung timeline (`enable`) di ffmpeg 8.1.2 | Shake hanya via segmentasi (potong → efek → rangkai), lihat `transitions.md` §5 | `[teruji]` |
