# Skema `moments.json` — Output Riset Momen

> **Pemilik skema: `skills/youtube-clipping/`.** File ini satu-satunya
> definisi skema. `clip-production` mengonsumsi file ini apa adanya.
> **Jangan ubah nama/tipe field tanpa kesepakatan dengan clip-production.**
>
> `last_verified: 2026-12-04` — skema disepakati dengan clip-production
> pada refactor skill v2.

## 1. Skema (persis)

```json
{"video_id": "string (YouTube ID)", "video_title": "string", "generated_at": "YYYY-MM-DD",
 "moments": [{"start": 123.4, "end": 168.9, "score": 0-100, "alasan": "string",
 "hook": "string (teks hook yang disarankan)", "layout": "v3-split | vertical-crop | split-bagi-dua | blur-bg",
 "risiko_hak_cipta": "rendah|sedang|tinggi + alasan singkat"}]}
```

## 2. Penjelasan tiap field

### 2.1 Level video

| Field | Tipe | Wajib | Keterangan |
|---|---|---|---|
| `video_id` | string | Ya | ID YouTube video sumber (11 karakter, contoh: `AbCdEfGhIjK`). Bukan URL — ID saja. |
| `video_title` | string | Ya | Judul video sumber, disalin apa adanya dari YouTube. |
| `generated_at` | string | Ya | Tanggal riset dibuat, format `YYYY-MM-DD` (contoh: `2026-12-04`). Bukan tanggal upload video. |
| `moments` | list | Ya | 5–10 kandidat momen, TERURUT skor tertinggi dulu. List kosong = riset gagal, jangan diserahkan ke produksi. |

### 2.2 Tiap momen

| Field | Tipe | Wajib | Keterangan |
|---|---|---|---|
| `start` | number (detik, 1 desimal) | Ya | Awal window. Harus `< end` dan `>= 0`. Titik awal hook, sudah termasuk pre-roll. |
| `end` | number (detik, 1 desimal) | Ya | Akhir window. Harus `> start` dan `<=` durasi video. Titik akhir payoff. |
| `score` | integer 0–100 | Ya | Skor total rubrik 7 kriteria (`youtube-clipping/SKILL.md` §4.6). Bukan tebakan — jumlah ketujuh kriteria. |
| `alasan` | string | Ya | 1–2 kalimat: momen apa, mengapa skornya begitu, apa risikonya. Alasan kosong = kandidat belum dinilai. |
| `hook` | string | Ya | Teks hook yang disarankan untuk 1–3 detik pertama klip (caption/overlay). Tulis persis kalimat yang diucapkan atau parafrase singkat yang setia ke isi — jangan mengarang kutipan. |
| `layout` | enum | Ya | Satu dari: `v3-split` (stream ber-facecam), `vertical-crop` (video produksi tanpa facecam), `split-bagi-dua` (konten bicara/podcast), `blur-bg` (konten 16:9). Definisi layout di `clip-production/layouts.md`. |
| `risiko_hak_cipta` | string | Ya | Diawali salah satu kata: `rendah`, `sedang`, atau `tinggi`, diikuti `+ alasan singkat`. Contoh: `"rendah - reaksi murni kreator, tanpa musik latar"`. Nilai ini HARUS konsisten dengan kriteria 7 rubrik (rendah = 10, sedang = 5, tinggi = 0). |

### 2.3 Aturan validasi

- `start < end` untuk tiap momen; durasi window (`end - start`) mematuhi
  minimum campaign yang berlaku dan maksimum platform (lihat
  `references/platform-specs.md`).
- `score` bilangan bulat 0–100.
- `layout` persis salah satu dari 4 nilai enum (huruf kecil, tanda `-`).
- `risiko_hak_cipta` diawali `rendah` / `sedang` / `tinggi`.
- `moments` terurut skor menurun (skor pertama >= skor kedua, dst.).
- Tidak ada dua momen yang tumpang tindih (overlap) lebih dari 5 detik —
  bila overlap besar, gabungkan jadi satu window atau pilih yang
  skornya lebih tinggi.

### 2.4 Field opsional (tambahan `find_moments.py` v1.0.0 — TIDAK merusak skema v2)

Field wajib di §2.1–§2.2 tidak berubah. Field di bawah ini BOLEH ada,
BOLEH tidak ada; `clip-production` mengabaikannya bila tidak ada.

| Field | Tipe | Keterangan |
|---|---|---|
| `signals` | object | Enam sinyal per momen (0–1): `heatmap`, `audio_energy`, `transcript`, `laugh_shout_burst`, `scene_change`, `comments` |
| `signal_score` | number 0–1 | Skor sinyal gabungan (jumlah sinyal × bobot `config.yaml`) — dipakai sebagai tie-break bila skor rubrik sama |
| `sumber_sinyal` | list string | Sinyal yang memicu kandidat ini (mis. `["heatmap", "audio_energy"]`) |
| `rubrik` | object | Ketujuh kriteria rubrik (SKILL.md §4.6) per nama: `hook_kuat`, `puncak_emosi`, `berdiri_sendiri`, `payoff_jelas`, `bisa_dikutip`, `dinamika_visual`, `risiko_hak_cipta` — jumlahnya HARUS = `score` |
| `rubrik_transkrip` | object | Enam dimensi rubrik transkrip (0–10): `hook`, `konflik`, `payoff`, `konteks`, `emosi`, `standalone` (lihat `references/find-moments.md` §3) |
| `potong` | object | `mulai_kalimat` (kalimat awal window) + `saran_cold_open` (string atau `null`) |
| `risiko` | object | `level` (`rendah`/`sedang`/`tinggi`) + `flags` (list string: musik/film, bahasa kasar, cek kebijakan) |
| `find_moments` (level video) | object | `version`, `weights` (bobot yang dipakai), `signals_used`, `kalibrasi` (status kalibrasi, mis. `"belum dikalibrasi"`), `transkrip_kata`, `heatmap_segmen`, `scene_cuts` |

## 3. Contoh lengkap (angka generik — bukan video nyata)

Contoh di bawah ini memakai ID, judul, dan angka CONTOH yang jelas generik
(bukan video nyata). Jangan pakai angka ini sebagai data riset.

```json
{
  "video_id": "AbCdEfGhIjK",
  "video_title": "Contoh Stream Gameplay — Momen Terbaik (contoh generik)",
  "generated_at": "2026-12-04",
  "moments": [
    {
      "start": 123.4,
      "end": 168.9,
      "score": 92,
      "alasan": "Puncak emosi tertinggi di video: kreator kalah taruhan besar di detik terakhir dan reaksinya spontan; berdiri sendiri tanpa konteks.",
      "hook": "Dia kehilangan semuanya di detik terakhir!",
      "layout": "v3-split",
      "risiko_hak_cipta": "rendah - reaksi murni kreator, tanpa musik latar"
    },
    {
      "start": 452.0,
      "end": 493.5,
      "score": 81,
      "alasan": "Momen lucu yang bisa dikutip, payoff jelas (tantangan selesai), tapi butuh sedikit konteks dari momen sebelumnya.",
      "hook": "Tantangan mustahil ini akhirnya selesai...",
      "layout": "v3-split",
      "risiko_hak_cipta": "rendah - dialog dan gameplay orisinal kreator"
    },
    {
      "start": 901.2,
      "end": 940.0,
      "score": 74,
      "alasan": "Kutipan kuat dan visual dinamis, tapi ada musik latar berlisensi singkat di tengah window sehingga risiko sedang.",
      "hook": "Kalimat ini yang bikin semua orang terdiam.",
      "layout": "vertical-crop",
      "risiko_hak_cipta": "sedang - ada musik latar berlisensi singkat di tengah window"
    }
  ]
}
```

## 4. Cara validasi

Validasi JSON (sintaks) dengan perintah berikut:

```bash
python3 -m json.tool moments.json > /dev/null && echo "JSON valid"
```

Hasil yang diharapkan: tercetak `JSON valid` tanpa error. Bila ada error,
`json.tool` menunjukkan baris/kolom yang rusak — perbaiki di sana, jangan
menebak.

Validasi isi (skema) — periksa manual atau dengan script kecil:

1. `start < end`, `score` 0–100, `layout` salah satu dari 4 nilai enum.
2. `risiko_hak_cipta` diawali `rendah` / `sedang` / `tinggi`.
3. `moments` terurut skor menurun, 5–10 item, tanpa overlap > 5 detik.
4. Tiap `alasan` dan `hook` terisi (bukan string kosong).
