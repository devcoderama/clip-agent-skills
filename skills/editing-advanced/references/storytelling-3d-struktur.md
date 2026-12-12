# Storytelling 3D — Struktur + Resep (7.5–§8)

> Dipecah dari `storytelling-3d.md` (12 Des 2026, file induk kepanjangan).
> Isi tidak diubah; nomor § sama seperti di file induk.

## 7.5 Struktur problem → solusi → eskalasi → payoff

**APA:** Setiap kalimat = satu masalah baru + satu solusi cerdik. Ritme ini
yang bikin penonton bertahan sampai akhir — selalu ada "lalu apa?".

**KAPAN:** Video storytelling apa pun (bukan hanya 3D). Resep lengkap di §8
di bawah.

**CONTOH:** Ref 5 — banjir → lorong naik-turun; granat → belokan tajam; gas
→ kolam air; penyusup → jebakan bambu; kehabisan udara → pipa bambu; anjing
pelacak → sabun musuh. Setiap solusi memunculkan masalah BARU yang lebih
berat — eskalasi terus naik sampai payoff akhir.

**Biaya/efort:** Rendah di edit, tinggi di naskah — struktur ini hidup atau
mati di naskah, bukan di efek. **Risiko visual:** eskalasi yang datar
(masalah baru tidak lebih berat) = penonton bosan; eskalasi harus naik.

## 7.6 Progressive reveal / zoom-out payoff

**APA:** Video membangun sesuatu sedikit demi sedikit (tiap shot hanya
menunjukkan satu bagian), lalu di AKHIR kamera menarik jauh dan menampilkan
SELURUH hasil sekaligus — payoff visual yang memuaskan.

**KAPAN:** Penutup video listicle/storytelling apa pun: setelah semua bagian
dijelaskan satu per satu, tunjukkan semuanya sekaligus.

**Kapan TIDAK dipakai:** Video tanpa "hasil akhir" yang bisa ditunjukkan
utuh (opini, tips tanpa objek) — zoom-out tanpa objek = frame kosong.

**CONTOH:** Ref 5 — shot akhir menampilkan SELURUH markas sekaligus (ruangan
+ hemok + lentera + jebakan + pipa + hutan di atas) setelah 50 detik hanya
menunjukkan satu bagian per shot.

**Remotion:** zoom-out dengan `interpolate` scale (mis. 2→1) di 30–60 frame
terakhir, atau tampilkan wide shot final (gambar utuh) setelah rangkaian
close-up. [dari-repo]

**ffmpeg:** `zoompan` keluar (`z='max(1.2,2-0.5*on/30)'`).

Status resep: [teruji] — perintah di bawah dijalankan 4 Des 2026 pada input
gambar sintetis (testsrc 270x480, ffmpeg 8.1.2); render sukses, durasi
3,0 detik. Catatan audit: `zoompan d=1` pada input video TIDAK terbukti
jitter pada uji sintetis — status jitter di footage nyata tetap
[perlu-verifikasi]; uji dulu di segmen pendek.

```bash
ffmpeg -i wide.jpg -vf "zoompan=z='max(1,2-0.03*on)':d=90:s=1080x1920:fps=30" -c:v libx264 -t 3 out.mp4
```

**Biaya/efort:** Rendah — satu wide shot final atau satu filter zoompan.
**Risiko visual:** zoom-out terlalu cepat (<1 detik) → payoff tidak
terasa; terlalu lambat (>3 detik) → penonton sudah scroll.

**Versi yang berjalan:** ffmpeg 8.1.2 [teruji] (input gambar sintetis,
4 Des 2026); jitter `zoompan` di footage nyata [perlu-verifikasi].
Remotion 4.0.548 [dari-repo].

## 7.7 Teks minimal di layar — visual yang membawa cerita

**APA:** HANYA karaoke — tanpa pill, tanpa badge, tanpa angka besar, tanpa
overlay lain. Visual 3D yang membawa cerita; teks hanya menuntun narasi.

**KAPAN:** Saat visualnya sudah kaya (3D, ilustrasi detail, adegan yang
"bercerita sendiri"). Jangan tutupi visual yang bagus dengan teks yang
tidak perlu.

**Kapan TIDAK dipakai:** Visual sederhana (foto, talking head) — di sana
teks BOLEH lebih kaya (pill, kinetic typography, overlay).

**CONTOH:** Ref 5 — tidak ada satu pun pill/badge/angka besar di 51,5 detik.
Kontras dengan gaya marksoy (banyak overlay) — dua kutub yang sama-sama
valid. Pilih sesuai jenis video: visual kaya → teks minimal; visual
sederhana (foto, talking head) → teks boleh lebih kaya (pill, kinetic
typography, overlay).

**Biaya/efort:** Rendah — justru menghemat pekerjaan teks. **Risiko
visual:** teks minimal di visual yang ternyata TIDAK cukup bercerita →
penonton kehilangan narasi; pastikan tiap shot memang "bercerita sendiri"
sebelum membuang teks.

## 7.8 Satu shot per ide — kamera mengikuti ide baru

**APA:** Setiap kalimat/ide mendapat shot BARU (ganti sudut kamera: close-up
menggali → cross-section lorong → permukaan + tentara → jebakan dari atas →
wide shot markas). Kamera bergerak (pan, zoom, cut) mengikuti ide baru —
tidak ada shot diam lebih dari ~3 detik.

**KAPAN:** Selalu — ini versi storytelling dari prinsip dasar
(`../SKILL.md` §2.1: "potong tiap 1–2 detik"). Di storytelling, potongan
mengikuti IDE, bukan hanya beat.

**CONTOH:** Ref 5 — 51,5 detik dengan belasan shot; tiap kalimat narasi =
sudut kamera baru. Tidak ada satu pun shot yang diam lebih dari ~3 detik.

**Remotion:** tiap ide = satu `<Sequence>`/scene dengan komposisi kamera
berbeda (zoom/pan/crop berbeda); jangan pakai satu gambar statis untuk dua
ide berturut-turut. **ffmpeg:** potong per ide, rangkai dengan hard cut /
whip / zoom (lihat `../../clip-production/transitions.md`). [dari-repo]

**Biaya/efort:** Sedang — butuh lebih banyak shot/aset per video.
**Risiko visual:** ganti sudut terlalu sering tanpa alasan ide →
penonton pusing; potongan mengikuti IDE baru, bukan jadwal.

---

## 8. Resep: video storytelling "problem → solusi"

Pakai resep ini untuk video yang bercerita (bukan listicle). Struktur naskah
+ teknik dari §7 yang dipakai di tiap bagian.

| Bagian | Isi naskah | Teknik (§7) | Durasi |
|---|---|---|---|
| **Hook masalah (0–3 dtk)** | Nyatakan masalahnya LANGSUNG, orang kedua ("kamu"), present tense. Penonton harus tahu taruhannya dalam 3 detik. | 7.1 dunia konsisten (kenalkan dunia + karakter) + 7.4 karaoke warna saja | 0–3 dtk |
| **Solusi 1** | Solusi cerdik pertama untuk masalah hook. Satu kalimat = satu ide = satu shot. | 7.2 cross-section (tunjukkan cara kerjanya) + 7.8 satu shot per ide | ~5–8 dtk |
| **Eskalasi 1** | Masalah BARU yang lebih berat, muncul karena/dari solusi 1. | 7.8 ganti sudut kamera + 7.5 ritme problem→solusi | ~5–8 dtk |
| **Solusi 2 … N** | Ulangi 3–5 kali: solusi → eskalasi yang lebih berat. Tiap solusi harus lebih cerdik dari sebelumnya. | 7.2 cross-section per solusi + 7.3 caption tengah + 7.7 teks minimal | ~5–8 dtk per beat |
| **Reveal akhir / payoff** | Zoom-out: tunjukkan SELURUH hasil sekaligus. Satu kalimat penutup yang membingkai ulang seluruh cerita. | 7.6 progressive reveal (zoom-out) + 7.1 dunia konsisten (tampilkan dunia utuh) | ~5–8 dtk |
| **CTA (opsional, 2–3 dtk)** | Satu ajakan singkat (komen/subscribe) — jangan panjang, payoff sudah jadi penutup emosionalnya. | Pill CTA (teknik (b)) | 2–3 dtk |

**Aturan eskalasi:** setiap masalah baru HARUS lebih berat dari sebelumnya
(banjir < granat < gas < penyusup < kehabisan udara < anjing pelacak).
Eskalasi yang datar = penonton bosan; eskalasi yang naik = penonton
bertahan sampai payoff.

**Narasi:** orang kedua ("kamu") — penonton ADALAH protagonisnya. Present
tense, kalimat pendek, satu ide per kalimat. Contoh Ref 5: "Awalnya kamu
cuma menggali lubang untuk bersembunyi, tapi saat hujan deras, lubangmu
langsung banjir. Jadi kamu buat lorong yang turun lalu naik lagi."

**Kapan pakai format ini vs listicle:**

| | Storytelling problem → solusi (§8) | Listicle 3 fakta (`../recipes/fakta-listicle.md`) |
|---|---|---|
| Topik | PROSES / cerita / "gimana cara X bekerja" / anekdot sejarah / "what if" | Kumpulan fakta/tips yang TIDAK berhubungan sebab-akibat |
| Struktur | Rantai sebab-akibat (solusi → masalah baru → solusi) | Fakta 1, 2, 3 — masing-masing berdiri sendiri |
| Dunia visual | SATU dunia konsisten (3D / ilustrasi / satu set foto se-gaya) | Foto boleh beda-beda per fakta (asal beda beneran) |
| Teks di layar | Minimal — hanya karaoke (§7.7) | Boleh kaya — pill, angka besar, kinetic typography |
| Penutup | Progressive reveal / zoom-out (§7.6) | CTA pill + pertanyaan ke penonton |
| Contoh | "Markas Bawah Tanah" (Ref 5) | "3 Sifat Gen Z..." / "3 Hewan..." |

**Hybrid (boleh):** tiap fakta di listicle bisa diceritakan sebagai mini
problem → solusi (fakta = masalah, penjelasan = solusi). Contoh: fakta
"Gen Z takut nelpon" → masalah: "ditelepon mendadak, langsung panik" →
solusi: "lebih milih chat". Struktur mini ini bikin fakta terasa seperti
cerita, bukan seperti daftar.

**Hasil yang diharapkan:** penonton bertahan sampai reveal akhir karena
tiap beat memunculkan masalah baru yang lebih berat; penutup zoom-out
memberi payoff visual yang memuaskan.

**Kriteria lulus:** tiap beat 5–8 dtk dengan eskalasi yang naik; tidak ada
shot diam >3 dtk; karaoke hanya ganti warna (§7.4); reveal akhir menampilkan
seluruh hasil sekaligus.
