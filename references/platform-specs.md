---
last_verified: 2026-12-11
expires: 2027-03-03
---

# Spesifikasi Platform — Short-Form (TikTok / Reels / Shorts)

> Satu sumber kebenaran untuk angka platform. Setiap angka di bawah ini punya
> sumber + tanggal verifikasi. Spesifikasi berubah — cek ulang sebelum dipakai
> bila `expires` sudah lewat.
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri; `[dari-repo]` = klaim
> lama, belum diuji ulang; `[perlu-verifikasi]` = belum bisa dipastikan.

## 1. Durasi maksimum (terverifikasi 3 Des 2026)

| Platform | Maksimum | Sumber |
|---|---|---|
| YouTube Shorts | **3 menit** (upload ≥15 Okt 2024; square/vertikal) | support.google.com/youtube/answer/15424877 |
| TikTok — rekam di app | 10 menit | TikTok Help Center (via hubstudio.ai, dibaca 8 Okt 2026) |
| TikTok — upload file di app | 60 menit (tergantung akun) | sumber sama |
| TikTok — Studio web | **30 mnt (Help Center) vs 60 mnt (Creator Academy)** — dua halaman resmi BERBEDA `[perlu-verifikasi]` | dev.to/deepege (8 Nov 2026) |
| TikTok — Content Posting API | 3 mnt (semua kreator); 5/10 mnt (sebagian akun) | TikTok for Developers |
| TikTok — iklan in-feed | 10 mnt, ≤500 MB, ≥516 kbps, min 540×960 | TikTok Ads Help (Juni 2026) |
| Instagram Reels — di app | **20 menit** (rollout bertahap; sebagian akun masih 3 mnt) | Instagram Help Center (via feedhive.com, 17 Nov 2026) |
| Instagram Reels — direkomendasikan ke non-follower | **≤3 menit** (sejak 21 Jan 2025; >3 mnt hanya ke follower) | sumber sama |
| Instagram Reels — via API | 3 dtk–15 mnt, ≤300 MB | Meta developer docs |

**Aturan repo:** durasi mengikuti brief campaign — aturan durasi campaign
selalu menang. Bila campaign TIDAK mencantumkan aturan durasi, default
klip Shorts 11–25 detik (riset Des 2026 `[perlu-verifikasi]` — zona mati
31–90 detik); patuhi rentang durasi brief bila ada (mis. Nada Doaku
30–60 dtk; Whop min 8 detik) dan maksimum platform di atas. Potong
sependek mungkin tanpa merusak busur cerita.

## 2. Safe zone (terverifikasi 3 Des 2026)

> Semua angka resmi adalah template IKLAN, bukan organik. TikTok/IG/YouTube
> tidak mempublikasikan safe zone organik dalam piksel. Angka organik di bawah
> berasal dari pengukuran pihak ketiga dan antar-sumber berbeda
> `[perlu-verifikasi]`.

### 2.1 Template iklan (frame 1080×1920)

| Platform | Atas | Bawah | Kiri | Kanan | Catatan |
|---|---|---|---|---|---|
| TikTok | 240 | 660 | 120 | 120 | Kolom tombol 180px (x780–960) dari y840 |
| YouTube Shorts | 288 (15%) | 672 (35%) | 48 | 192 | Area aman: x48–888, y288–1248 |
| Instagram Reels | ~269 (14%) | ~672 (35%) | ~65 (6%) | ~65 (6%) | — |

Sumber: template TikTok 720×1280 (Apr 2025) via primores.org (4 Nov 2026);
Google Ads Help vertikal 9:16 via revid.ai (13 Okt 2026); Meta Reels ads
guide via primores.org (4 Nov 2026).

### 2.2 Organik terukur (pihak ketiga — antar-sumber berbeda)

| Platform | Atas | Bawah | Kanan | Sumber |
|---|---|---|---|---|
| TikTok | ~200 | ~334 | ~140 | adchecklab.com (2026) |
| YouTube Shorts | ~120–180 | ~300–350 | ~96–120 | postplanify.com |
| Instagram Reels | `[perlu-verifikasi]` | `[perlu-verifikasi]` | `[perlu-verifikasi]` | — |

### 2.3 Cross-post aman bersama

**x120–888, y288–1248** (menyempit ke x120–780 di bawah y840, karena kolom
tombol TikTok). Ini zona paling ketat dari ketiga template iklan.

### 2.4 Preset caption repo (keputusan pemilik, 4 Des 2026)

| Preset | Tepi bawah caption | Pakai saat |
|---|---|---|
| **Shorts-only** | y1500–1560 (PASS s.d. 1600; judul Shorts ~y1620) | Klip HANYA tayang di YouTube Shorts |
| **Cross-post** | y≤1248 | Klip tayang di >1 platform (TikTok/Reels/Shorts) |

> **Konflik yang dicatat jujur:** zona Shorts-only (y1500–1560) konsisten
> dengan pengukuran ORGANIK Shorts `[teruji — metode lingkaran hijau]`, tapi
> MELANGGAR safe zone template iklan Google (aman hanya s.d. y1248). Untuk
> cross-post, caption di y1500–1560 masih lolos tipis di TikTok organik
> (aman s.d. y1586) tapi GAGAL di template iklan TikTok (aman s.d. y1260).
> Default = cross-post bila klip tayang di >1 platform.

## 3. Loudness

- Target kerja umum: **-14 LUFS integrated, true peak ≤ -1 dBTP**
  (YouTube/TikTok/Reels) — `[perlu-verifikasi]` sebagai "resmi": YouTube TIDAK
  mempublikasikan target resmi; TikTok/IG tidak ada spek publik sama sekali.
  Ini praktik umum, bukan spek resmi.
- Normalisasi dua-pass `loudnorm` (ffmpeg); ukur dengan `ebur128`.
  Dialog tetap jelas di atas SFX/musik (ducking).
- Sumber: audiopod.ai; nexivo.org.in (loudnorm dua-pass, ffmpeg 6.1);
  flf.studio (tabel 2026–2027: YouTube/Shorts/Reels/TikTok −14 LUFS /
  −1,0 dBTP).

## 4. Format teknis output

- 1080×1920, 9:16, H.264 High, `yuv420p`, AAC, `-movflags +faststart`.
- Pertahankan fps sumber bila perlu (jangan paksa 30 bila sumber 60 dan
  gerakan cepat).
- Bitrate dan batas ukuran file per platform (organik): `[perlu-verifikasi]`
  — TikTok/Reels/Shorts tidak mempublikasikan angka resmi.

## 5. Catatan kepatuhan terkait spesifikasi

- Shorts **>1 menit + klaim Content ID aktif**: sebelum 24 Sep 2026 diblokir
  global; sejak 24 Sep 2026 tidak lagi auto-block (support.google.com
  answer 15424877). Klip Clip Ship umumnya <1 menit → tidak terdampak.
- Detail kebijakan hak cipta / orisinalitas: lihat `policies.md`.
