# Preflight Checklist — Whop Clip Ship

> Checklist machine-readable per campaign. Script pemeriksanya:
> `../scripts/preflight.py` — memeriksa metadata klip (JSON) terhadap
> checklist ini dan **MENOLAK submit bila ada item gagal** (exit 1 + daftar
> item gagal).
>
> **Aturan tertinggi:** brief / Google Doc campaign yang dibaca setelah join
> adalah sumber terbaru. Bila checklist ini bertentangan dengan brief, BRIEF
> yang dipakai dan checklist ini harus diperbarui.
>
> Label fakta: aturan Mumford/Ella `[dari-repo]` (brief yang dibaca setelah
> join); aturan Slash `[perlu-verifikasi]` (brief terkunci sampai aplikasi
> disetujui).

---

## 1. Format input (clip.json)

```json
{
  "campaign": "mumford",
  "footage_from_official_folder": true,
  "audio_live_kept": true,
  "on_screen_text": true,
  "hook_word_count": 6,
  "hashtags": ["#mumfordandsons", "#chrisstapleton", "#cmas", "#performance"],
  "title": "Judul unik klip",
  "title_unique": true,
  "caption": "Caption postingan (untuk cek kata wajib)",
  "duration_sec": 36,
  "watermark": "none",
  "overlay_format_used": true,
  "platforms": ["youtube", "instagram", "tiktok"],
  "file_path": "clip.mp4",
  "accounts_connected": {"whop": true, "content_rewards": true},
  "submission_id": "UUID-dari-Content-Rewards",
  "url": "https://www.youtube.com/shorts/....",
  "posts_today": 1,
  "views_now": 1783,
  "hours_since_post": 12.5
}
```

| Field | Tipe | Keterangan |
|---|---|---|
| `campaign` | string | `mumford` \| `ella` \| `slash` |
| `footage_from_official_folder` | boolean | `true` bila SEMUA footage dari folder resmi campaign |
| `audio_live_kept` | boolean | `true` bila audio live dipertahankan (tidak ditutup musik) |
| `on_screen_text` | boolean | `true` bila ada on-screen text |
| `hook_word_count` | integer | Jumlah kata hook (opsional, INFORMATIF saja — TIDAK ada aturan min kata; koreksi 9 Des 2026: brief live tidak mensyaratkan jumlah kata) |
| `hashtags` | list string | Hashtag yang dipakai di postingan |
| `title` | string | Judul klip |
| `title_unique` | boolean | `true` bila judul ini belum dipakai klip lain |
| `caption` | string | Caption postingan (opsional; dipakai cek kata wajib) |
| `duration_sec` | number | Durasi klip dalam detik |
| `watermark` | string | `none` \| `clip-ship` \| `other` — izinnya PER-CAMPAIGN (lihat C4) |
| `overlay_format_used` | boolean | `true` bila memakai format dari folder ClipShip_Overlays |
| `platforms` | list string | Platform tempat klip diposting |
| `file_path` | string | (opsional, v2.1.0) Path file klip untuk probe ffprobe — durasi/audio/vertikal dicek dari FILE NYATA, bukan deklarasi. Alias: `video_path`. Tanpa ini, probe jadi WARN |
| `accounts_connected` | dict/list | (opsional, v2.1.0) `{"whop": true, "content_rewards": true}` atau `["whop", "content_rewards"]`. Tanpa ini, cek akun jadi WARN |
| `submission_id` | string | (opsional, v2.1.0) UUID submission Content Rewards — dipakai cek duplikasi di tracker |
| `url` | string | (opsional, v2.1.0) URL publik postingan — dipakai cek duplikasi bila tanpa submission_id |
| `posts_today` | integer | (opsional, v2.1.0) Jumlah klip campaign ini yang sudah diposting hari ini di platform ini (maks 3) |
| `views_now` | integer | (opsional, v2.3.0) Views saat ini — dipakai cek jendela submit 15 jam (C10) |
| `hours_since_post` | number | (opsional, v2.3.0) Jam sejak posting — dipakai cek jendela submit 15 jam (C10) |

---

## 2. Item umum (semua campaign)

| # | Item | Lolos bila | Gagal = |
|---|---|---|---|
| C1 | Footage dari folder resmi | `footage_from_official_folder` = true | Sumber di luar folder = ditolak |
| C2 | Judul unik per klip | `title` terisi dan `title_unique` = true | Judul kosong/sama = bisa ditolak |
| C3 | Durasi minimum | `duration_sec` >= 8 | Di bawah min 8 detik |
| C4 | Watermark diizinkan campaign | `watermark` ada di daftar izin campaign itu — **Mumford: `none` saja; Ella: `none` atau `clip-ship`; Slash: `none` saja** (brief terkunci, default ketat) | Watermark di luar daftar izin campaign itu. Dulu (bug §1.1.1 UPGRADE-PLAN) semua watermark selain `none` di-FAIL termasuk `clip-ship` di Ella — sudah diperbaiki v2.1.0 + regression test |
| C5 | Probe file nyata (ffprobe) | `file_path` diisi DAN durasi file ≈ deklarasi (toleransi maks 2 dtk / 5%) DAN file punya audio stream DAN resolusi vertikal (tinggi > lebar) | File tidak ditemukan / durasi file ≠ deklarasi / tanpa audio stream / bukan vertikal. Tanpa `file_path` atau bila ffprobe tidak ada → **WARN** (periksa manual), bukan FAIL |
| C6 | Akun terhubung (Whop + Content Rewards) | `accounts_connected` menyatakan Whop DAN Content Rewards terhubung | Salah satu belum terhubung. Tanpa field → **WARN** (periksa manual di kedua Settings — daftarnya TERPISAH) |
| C7 | Duplikasi submit (tracker) | `submission_id`/`url` belum ada di `references/submission-tracker.csv` | Sudah ada di tracker = submit ulang → FAIL. Tanpa `submission_id`/`url` atau tracker tidak ditemukan → **WARN** |
| C8 | Batas posting harian | `posts_today` (bila diisi) < 3 | Sudah 3 klip hari ini di platform ini. Tanpa field, item ini dilewati |
| C9 | Teks non-lirik ada (CEK MANUAL) | Produser menonton klip dan memastikan ada teks NON-LIRIK (hook/komentar/narasi) yang jelas — **bukan hanya lirik karaoke** `[teruji]` (penolakan 6 Des 2026: lirik tidak dihitung sebagai on-screen text) | Klip yang teksnya HANYA lirik karaoke = DITOLAK. **Item ini TIDAK diperiksa script** (script hanya memeriksa metadata `on_screen_text`, bukan isi teks) — wajib dicek manual sebelum submit |
| C10 | Jendela submit 15 jam (v2.3.0) | `views_now` >= 1.500 DAN `hours_since_post` <= 15 (aturan universal 15 jam — `campaign-rules.md` §2.4) | Di bawah 1.500 views sebelum 15 jam = jangan submit dulu; 15 jam lewat tanpa nyentuh 1.500 = JANGAN submit otomatis, laporkan ke pemilik repo. Tanpa `views_now`/`hours_since_post` → **WARN** (periksa manual) |

**Catatan C9:** `on_screen_text: true` di `clip.json` hanya menyatakan ADA teks
di layar — script tidak bisa membedakan lirik karaoke dengan teks non-lirik.
Karena itu C9 selalu dicek manual: tonton klip sampai habis, baca semua teks
yang tampil, dan pastikan minimal satu teks hook/komentar/narasi yang jelas
(mis. "how is Kameron Marlowe not bigger??"). Bila semua teks yang tampil
adalah lirik lagu, JANGAN submit — tambah teks non-lirik dulu.

---

## 3. Item khusus Mumford & Sons / Chris Stapleton

| # | Item | Lolos bila | Gagal = |
|---|---|---|---|
| M1 | Audio live dipertahankan | `audio_live_kept` = true | Audio live ditutup/diganti musik — DILARANG |
| M2 | On-screen text | `on_screen_text` = true — DAN teksnya NON-LIRIK (lihat C9). `hook_word_count` hanya informatif (koreksi 9 Des 2026: brief live TIDAK mensyaratkan jumlah kata hook — aturan lama "min 5 kata" SALAH dan dihapus) | Tanpa teks / teks HANYA lirik karaoke |
| M3 | Format Overlays dipakai | `overlay_format_used` = true | Format Overlays WAJIB di campaign ini |
| M4 | Hashtag wajib | `#mumfordandsons #chrisstapleton #cmas #performance` semua ada | Hashtag wajib hilang |
| M5 | Lintas platform | Klip yang sama BOLEH 1x per platform (tidak dibatasi preflight) | — |

**Potensi benturan (catat):** campaign ini mewajibkan format Overlays (M3),
sementara sebagian campaign menulis "posting di halaman sendiri: hapus layer
Clip Ship, tanpa watermark". **Brief campaign ini yang menang** — bila brief
Mumford terbaru mengubah aturan overlay/watermark, perbarui checklist ini
dan jangan memakai aturan campaign lain.

---

## 4. Item khusus Ella Langley x Kameron Marlowe

| # | Item | Lolos bila | Gagal = |
|---|---|---|---|
| E1 | On-screen text WAJIB | `on_screen_text` = true — DAN teksnya NON-LIRIK (lihat C9) | Tanpa teks = TIDAK DIBAYAR; teks HANYA lirik karaoke = DITOLAK (6 Des 2026) |
| E2 | Hashtag wajib | `#kameronmarlowe #country #ellalangley` semua ada | Hashtag wajib hilang |
| E3 | Kata wajib di judul/caption | Kata `Strangers` ada di judul atau caption | Kata wajib hilang |
| E4 | 1 klip = 1 platform | `platforms` berisi tepat 1 platform | Lintas platform DILARANG |
| E5 | Durasi tabel posting | 15 dtk – 2 mnt (di luar itu tapi >= 8 dtk = lolos dengan catatan cek brief) | Di bawah min 8 dtk (gagal di C3) |

**Catatan ambang views:** brief menyatakan klip harus mencapai **2.000 views**
sebelum mulai menghasilkan, sementara perhitungan min payout $4,50 pada rate
$3/1K = 1.500 views. Kedua angka sama-sama tertulis di brief — **patuhi
2.000 views**. Preflight tidak memeriksa views (baru diketahui setelah
posting); catat ambang ini di tracker.

---

## 5. Item khusus Slash

| # | Item | Lolos bila | Gagal = |
|---|---|---|---|
| S1 | Aturan campaign diketahui | Brief terbuka (aplikasi disetujui) | Brief TERKUNCI — preflight selalu GAGAL |

Slash adalah campaign apply-only `[perlu-verifikasi]`: rules, folder asset,
hashtag, durasi, dan batas posting **terkunci sampai aplikasi disetujui**.
Tidak ada checklist yang bisa diperiksa sebelum itu. Jangan submit klip Slash
sebelum approved dan brief dibaca.

---

## 6. Menjalankan preflight

```bash
# Dari folder skill whop-clip-ship:
python3 scripts/preflight.py clip.json
python3 scripts/preflight.py clip.json --json   # output JSON
python3 scripts/preflight.py clip.json --tracker path/ke/tracker.csv
python3 scripts/preflight.py clip.json --no-probe  # lewati probe file nyata

# Exit 0 = LOLOS (boleh submit). Exit 1 = DITOLAK (perbaiki item FAIL dulu).
# Exit 2 = file JSON tidak bisa dibaca / pemakaian salah.
# WARN tidak menggagalkan — tapi wajib diperiksa manual sebelum submit.
```

**Contoh lolos** (Mumford, 10 item + 3 WARN bila tanpa `file_path` /
`accounts_connected` / `submission_id`): lihat contoh JSON di §1 dengan
`audio_live_kept: true`, `hook_word_count: 6`, keempat hashtag wajib,
`overlay_format_used: true`, `watermark: "none"`, durasi 36 dtk.

**Contoh lolos Ella dengan watermark** (regression test bug §1.1.1):
`campaign: "ella"`, `watermark: "clip-ship"`, hashtag Ella lengkap,
judul mengandung "Strangers", `platforms: ["tiktok"]` (tepat 1),
durasi 36 dtk → LOLOS. Watermark yang sama di Mumford → FAIL (C4).

**Contoh gagal** (Ella, 2/8 item lolos): `on_screen_text: false`,
`duration_sec: 5`, `watermark: "other"`, hashtag hanya `#country`,
`title_unique: false`, `platforms: ["youtube", "tiktok"]` — 6 item FAIL,
submit DITOLAK.

---

## 7. Referensi

- Script pemeriksa: `../scripts/preflight.py`
- Aturan detail per campaign: `../campaign-rules.md`
- Workflow submit: `../SKILL.md` Langkah 5–6
- Tracker submission: `submission-tracker.csv`
