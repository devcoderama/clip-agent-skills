# Layout Klip — Referensi

Referensi layout untuk klip vertikal 1080x1920. Dipakai bersama
`clip-production/SKILL.md` (panduan render) dan
`youtube-clipping/SKILL.md` (riset momen).

Aturan umum:

- **Posisi facecam BERBEDA tiap video — selalu cek frame dulu** sebelum
  menentukan crop.
- **Subtitle standar ClipRush:** Montserrat ExtraBold, ALL CAPS, putih,
  Outline=3, FontSize=13 (lihat `SKILL.md` §3 untuk `force_style` dan
  quirk libass — FontSize=13 itu BENAR, FontSize=40 = teks raksasa).
- MarginV berbeda per layout (lihat tabel di bawah).

---

## Kapan pakai layout apa

| Konten | Layout | Alasan |
|---|---|---|
| Stream dengan facecam (Speed, Windah) | **v3 split** | Gameplay + wajah streamer sama-sama terlihat. |
| Video produksi tanpa facecam (MrBeast) | **Vertical crop** | Tidak ada facecam; crop vertikal mengikuti subjek. |
| Seseorang sedang BICARA / gaya podcast (bukan stream facecam gameplay) | **Split bagi dua** | Orang yang bicara harus tampil penuh. |

---

## 1. v3 Split — stream dengan facecam

Untuk klip **stream yang ADA facecam** (IShowSpeed, Windah Basudara).

| Elemen | Spesifikasi |
|---|---|
| Gameplay (atas) | **1080x1240 (~65%)** = frame 1920x1080 penuh di-scale ke 1080x607, dipusatkan vertikal, di atas salinan blur dari game. |
| Facecam (bawah) | **1080x680 (~35%)** = crop aspek ~1,59 dipusatkan di wajah. |
| Subtitle | FontSize=13, **MarginV=85**. |

### Contoh posisi facecam (crop)

Posisi facecam berbeda tiap video — contoh-contoh ini hanya titik awal,
**selalu cek frame dulu**:

| Video | Posisi facecam | Crop |
|---|---|---|
| Speed (GTA 6) | kiri-bawah | `crop=858:540:0:540` |
| Windah — Junji Ito | kanan-bawah | `crop=858:540:1062:540` |
| Windah — COD MW4 | kiri-bawah | `crop=858:540:0:540` |
| Windah — Among Us 3D | kanan-bawah | `crop=858:540:1062:540` |

### Optimasi render v3 (terbukti)

Preset `fast` + blur di resolusi seperempat (540x620) lalu scale up.
Jalankan render detached (`nohup`) — lihat `SKILL.md` §4.

---

## 2. Vertical Crop — video produksi tanpa facecam

Untuk video **produksi tanpa facecam** (MrBeast).

Filter (contoh):

```
[0:v]crop=608:1080:<x>:0,scale=1080:1920,subtitles=...FontSize=13,Alignment=2,MarginV=50
```

- `x` dipilih **per klip setelah cek frame** — jangan pakai satu nilai
  untuk semua klip.
- Subtitle di **BAWAH** (MarginV=50).

### Contoh nilai x (setelah cek frame)

| Klip | x |
|---|---|
| MrBeast — Grocery | 1200 |
| MrBeast — Cheetah v2 | 656 |
| MrBeast — Neymar setup | 656 |
| MrBeast — Neymar finale | 750 |

---

## 3. Split Bagi Dua — bicara / podcast

**Aturan format (Rams, 3 Des 15:07):**

> Untuk klip di mana seseorang sedang **BICARA / gaya podcast**
> (BUKAN stream facecam gameplay): **JANGAN** pakai split
> gameplay-atas / facecam-bawah. Pakai format **"split bagi dua"**
> (bagi dua horizontal atas+bawah) supaya orang yang bicara tampil penuh.

- Berlaku untuk **klip MASA DEPAN saja** — klip yang sudah jadi dibiarkan.
- Layout persisnya **belum dipatok** — konfirmasi dengan contoh sebelum
  klip pertama seperti itu (perlu dicek).

---

## 4. Catatan

- Jangan tertukar: v3 split untuk **stream ber-facecam**, vertical crop
  untuk **video produksi tanpa facecam**, split bagi dua untuk
  **konten bicara / podcast**.
- Kalau ragu layout mana yang cocok untuk satu klip, cek dulu apakah
  videonya punya facecam dan apakah isinya gameplay atau orang bicara.
- Detail render (pre-trim, nohup, verifikasi frame) ada di `SKILL.md`.
