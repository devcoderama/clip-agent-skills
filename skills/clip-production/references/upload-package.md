# Paket Upload — Skema `upload_package/`

> Spesifikasi output `scripts/upload_package.py`. Judul/caption/
> hashtag/cover/jam posting adalah **eksperimen terukur** — lihat
> `fyp-strategy`. Jangan klaim "pasti FYP/viral".
>
> Label fakta: `[teruji]` = dijalankan/diukur sendiri;
> `[dari-repo]` = klaim lama, belum diuji ulang;
> `[perlu-verifikasi]` = belum bisa dipastikan.

## 1. Struktur paket `[teruji]`

```
upload_package/<clip_id>/
  video.mp4        # klip final (salinan dari output render)
  cover.jpg        # 1080x1920, frame terbaik (lihat §2)
  metadata.json    # judul + caption + hashtag per platform (§3)
  checklist.md     # daftar periksa sebelum posting (§4)
  loop.mp4         # OPSIONAL — varian loop ending (bila diminta)
```

`upload_package.py` bisa diimpor `clipkit.py` (Wave C) sebagai modul:
`build_package(...)` mengembalikan dict ringkasan; CLI kecil di
`__main__` untuk pemakaian manual. Jangan menulis data pribadi
(email, nama akun, path pribadi) ke `metadata.json`.

## 2. Cover — frame terbaik, bukan frame datar `[teruji]`

Aturan pemilihan otomatis (`pick_cover_frame`):

1. Kandidat: frame pada detik kata penekanan (dari `auto_punch.py`
   / `words.json`) + tengah klip + 25%/75% durasi.
2. Tolak frame datar/hitam: mean luma <20 atau standar deviasi luma
   <10 (frame hitam/kosong).
3. Skor tiap kandidat: ketajaman (varians Laplacian) + bonus wajah
   terdeteksi (YuNet, bila model tersedia) — pilih skor tertinggi.
4. Output `cover.jpg` 1080x1920 (frame klip vertikal apa adanya;
   jangan crop ulang).

Cover TIDAK BOLEH menyesatkan: frame harus benar-benar ada di klip
dan mewakili isinya (larangan judul/cover menyesatkan — lihat
`../../references/policies.md` §5).

## 3. `metadata.json` — skema per platform `[teruji]`

```json
{
  "clip_id": "speed-gta6-01",
  "video": "video.mp4",
  "cover": "cover.jpg",
  "duration_sec": 36.7,
  "platforms": {
    "youtube": {
      "title": "Judul ≤100 karakter",
      "description": "Deskripsi + hashtag",
      "hashtags": ["#tag1", "#tag2"],
      "playlist": "Nama playlist atau null",
      "schedule_wib": "19:00"
    },
    "tiktok": {
      "caption": "Caption + hashtag",
      "hashtags": ["#tag1", "#tag2"],
      "schedule_wib": "19:00"
    },
    "instagram": {
      "caption": "Caption + hashtag",
      "hashtags": ["#tag1", "#tag2"],
      "share_to_facebook": false,
      "schedule_wib": "19:00"
    }
  }
}
```

- Judul YouTube ≤100 karakter; caption TikTok/IG mengikuti batas
  platform (lihat `../../references/platform-specs.md`).
- Hashtag: dari campaign (Whop — lihat `whop-clip-ship`) atau dari
  `moments.json`; jangan tambah hashtag yang tidak relevan dengan isi.
- `share_to_facebook: false` untuk Reels (aturan repo
  `[dari-repo]` — matikan "Share to Facebook" per Reel).
- Jadwal default operasional: **2x/hari (07:00 + 19:00 WIB) per
  channel** `[dari-repo]`; jam lain adalah variabel eksperimen.

## 4. Checklist sebelum posting `[teruji]`

`checklist.md` yang dihasilkan WAJIB berisi (dicentang manual):

- [ ] `qa_check.py` PASS + contact sheet diperiksa.
- [ ] Hook terlihat di detik 0–3; teks hook terbaca tanpa suara.
- [ ] Caption tidak menutup wajah/mulut; tidak ketutup UI platform.
- [ ] Judul/caption/hashtag sesuai isi (tidak menyesatkan).
- [ ] YouTube Studio: channel target benar (nama + ID dicek).
- [ ] Instagram: "Share to Facebook" MATI per Reel.
- [ ] Jadwal posting tercatat (07:00 / 19:00 WIB atau eksperimen).
- [ ] Setelah terbit: verifikasi di halaman publik (video muter
      normal, judul + deskripsi + hashtag tampil).
