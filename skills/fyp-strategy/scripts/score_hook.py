#!/usr/bin/env python3
"""Penilai hook short-form berbasis checklist terukur (fyp-strategy).

Menilai SATU teks hook (detik 0-3 klip) dari hal yang bisa diukur tanpa
menonton video: durasi ucapan (estimasi dari jumlah kata), ada tidaknya
pemicu (pertanyaan / klaim / kontradiksi / angka), keterbacaan tanpa suara
(teks di layar), jumlah kata, ada tidaknya payoff di klip, dan
spesifisitas (bukan pembuka generik). Mengeluarkan skor 0-100, saran
perbaikan, dan 3 varian A/B — tiap varian mengubah SATU variabel saja.

Pemakaian:
    python3 score_hook.py --hook "Dia bilang ini mustahil. Sepuluh detik kemudian..."
    python3 score_hook.py --hook "Halo guys, di video kali ini..." --no-payoff
    python3 score_hook.py --hook "..." --duration 2.5 --json
    python3 score_hook.py --demo

Aturan dan batas kejujuran:
- Skor ini menilai TEKS hook, bukan performa nyata. Skor tinggi TIDAK
  menjamin FYP/viral; yang memutuskan adalah retention 3 detik dari data
  kanal sendiri (lihat fyp-strategy/SKILL.md SS5.4).
- Estimasi durasi memakai laju bicara ~2,5 kata/detik (150 kata/menit,
  laju percakapan umum) [perlu-verifikasi] — ukur durasi nyata dengan
  --duration bila ada transkrip ber-timestamp (faster-whisper).
- Ambang skor (85/60) adalah ambang KERJA repo, bukan ambang resmi
  platform — platform tidak mempublikasikan ambang apa pun
  (docs/RESEARCH-2026-12.md SS2.4). Kalibrasi dari data sendiri setelah
  >=10 klip tercatat.
- Varian A/B adalah DRAF yang harus diisi kata-kata momen yang sebenarnya
  dan diuji sebagai eksperimen variabel tunggal — bukan teks siap posting.

Stdlib saja - tanpa dependensi.
"""

import argparse
import json
import re
import sys

# Laju bicara untuk estimasi durasi hook [perlu-verifikasi].
WORDS_PER_SECOND = 2.5
DEFAULT_MAX_WORDS = 10

QUESTION_WORDS = (
    "apa", "siapa", "kenapa", "mengapa", "bagaimana", "berapa",
    "kapan", "di mana", "dimana", "yang mana", "bisakah", "mungkinkah",
)
CONTRADICTION_MARKERS = (
    "tapi", "ternyata", "padahal", "justru", "malah", "bukan",
    "tidak seperti", "kira", "pikir", "sangka", "nyatanya",
    "bukannya", "malah",
)
NUMBER_WORDS = (
    "satu", "dua", "tiga", "empat", "lima", "enam", "tujuh", "delapan",
    "sembilan", "sepuluh", "pertama", "kedua", "ketiga", "ratus", "ribu",
    "juta", "miliar", "persen", "%",
)
# Pembuka generik: tidak memberi alasan menonton. Bila hook DIAWALI salah
# satu frasa ini, cek spesifisitas gagal.
GENERIC_OPENERS = (
    "halo guys", "halo semua", "hai guys", "hai semua",
    "selamat datang", "kembali lagi", "di video kali ini",
    "di video ini", "jangan lupa like", "jangan lupa subscribe",
    "jangan lupa follow", "assalamualaikum guys",
)
WEAK_OPENERS = ("tahukah kamu", "tau nggak", "tahu nggak", "fakta menarik")
# Frasa clickbait: janji yang hampir pasti tidak dibayar isi klip.
CLICKBAIT_PATTERNS = (
    "tidak akan percaya", "nggak akan percaya", "tidak bakal percaya",
    "dijamin", "100%", "paling gila di dunia", "terbaik di dunia",
    "rahasia yang tidak pernah", "klik di sini", "biar fyp",
    "komen biar", "tonton sampai habis atau",
)


def count_words(text):
    """Jumlah kata: pisah spasi, buang tanda baca di ujung kata."""
    words = [w.strip(".,!?;:\"'()[]-") for w in text.split()]
    return len([w for w in words if w])


def estimate_seconds(text):
    """Estimasi durasi ucapan hook dalam detik (kata / 2,5)."""
    return count_words(text) / WORDS_PER_SECOND


def _norm(text):
    # Huruf kecil + tanda baca diganti spasi, agar "pertama..." tetap
    # cocok dengan kata "pertama" dan "?" tidak menempel pada kata.
    cleaned = re.sub(r"[^\w\s%]", " ", text.lower())
    return " " + re.sub(r"\s+", " ", cleaned.strip()) + " "


def detect_triggers(text):
    """Pemicu yang terdeteksi: pertanyaan / kontradiksi / angka / klaim.

    Kembalikan list nama pemicu (bisa kosong). "Klaim" di sini = kalimat
    pernyataan yang mengandung penanda fakta/kejutan; pertanyaan dan
    kontradiksi dideteksi terpisah karena lebih kuat.
    """
    low = _norm(text)
    found = []
    if "?" in text or any(w in low.split() for w in QUESTION_WORDS):
        found.append("pertanyaan")
    if any(" " + m + " " in low or low.startswith(" " + m + " ")
           for m in CONTRADICTION_MARKERS):
        found.append("kontradiksi")
    if re.search(r"\d", text) or any(" " + w + " " in low for w in NUMBER_WORDS):
        found.append("angka")
    if any(w in low for w in ("ternyata", "fakta", "rahasia", "bukti", "hasilnya")):
        if "kontradiksi" not in found:
            found.append("klaim")
    # Peringatan/larangan langsung ("Jangan beli...", "Berhenti...") adalah
    # pemicu juga: penonton bertahan untuk tahu APA yang dilarang.
    if low.startswith(" jangan ") or low.startswith(" berhenti "):
        found.append("peringatan")
    return found


def is_generic(text):
    """True bila hook diawali pembuka generik atau hanya basa-basi."""
    low = _norm(text)
    return any(low.startswith(" " + g) or (" " + g + " ") in low[:40]
               for g in GENERIC_OPENERS)


def is_weak(text):
    """True bila hook mengandalkan pembuka lemah ('tahukah kamu', dsb.).

    Pembuka seperti ini adalah pertanyaan, tapi terlalu umum: penonton
    sudah melihatnya di ribuan klip. Skor pemicu + spesifisitas dipotong
    bila hook diawali frasa ini, apa pun isi lanjutannya.
    """
    low = _norm(text)
    return any(low.startswith(" " + w + " ") or low.startswith(" " + w + "?")
               for w in WEAK_OPENERS)


def clickbait_flags(text):
    """Frasa clickbait yang terdeteksi (list, bisa kosong)."""
    low = _norm(text)
    return [p for p in CLICKBAIT_PATTERNS if p in low]


def score_hook(hook_text, has_on_screen_text=True, payoff_present=True,
               max_words=DEFAULT_MAX_WORDS, duration_sec=None):
    """Nilai satu hook. Kembalikan dict skor + rincian + saran.

    Parameter:
    - hook_text: teks hook yang diucapkan/ditampilkan (wajib, str).
    - has_on_screen_text: True bila teks hook tampil di layar (terbaca
      tanpa suara). False bila hook hanya suara.
    - payoff_present: True bila janji hook BENAR-BENAR dibayar di klip.
      Ini penilaian manusia atas isi klip — skrip tidak bisa mengeceknya
      dari teks hook saja, jadi default True hanya bila pemanggil
      menyatakannya; CLI default False kecuali --payoff diberikan.
    - max_words: batas kata hook (default 10 ~ 4 detik di laju 2,5 k/dtk;
      target ideal <=8 kata agar muat <=3 detik).
    - duration_sec: durasi ucapan nyata (detik) bila diketahui; bila None,
      diestimasi dari jumlah kata.
    """
    text = (hook_text or "").strip()
    words = count_words(text)
    seconds = duration_sec if duration_sec is not None else estimate_seconds(text)
    triggers = detect_triggers(text)
    generic = is_generic(text)
    weak = is_weak(text)
    clickbait = clickbait_flags(text)

    checks = {}
    suggestions = []

    # 1. Durasi <=3 detik (20 poin).
    if seconds <= 3.0:
        checks["durasi<=3dtk"] = 20
    elif seconds <= 4.0:
        checks["durasi<=3dtk"] = 10
        suggestions.append(
            "Hook %.1f detik (estimasi) — potong ke <=3 detik: buang kata "
            "pembuka atau mulai dari momen terkuat." % seconds)
    else:
        checks["durasi<=3dtk"] = 0
        suggestions.append(
            "Hook %.1f detik (estimasi) — TERLALU PANJANG untuk detik 0-3. "
            "Potong jadi satu kalimat pendek, atau pindahkan konteks ke "
            "detik 3-5." % seconds)

    # 2. Ada pemicu: pertanyaan / klaim / kontradiksi / angka (20 poin).
    # Pembuka lemah ("tahukah kamu") memotong nilai pemicu jadi 10 — ia
    # pertanyaan, tapi terlalu umum untuk menghentikan scroll.
    if weak:
        checks["pemicu"] = 10
        suggestions.append(
            "'Tahukah kamu' saja bukan pemicu yang kuat — tambahkan "
            "kontradiksi ('ternyata...'), angka, atau pertanyaan spesifik "
            "yang hanya bisa dijawab klip ini.")
    elif triggers:
        checks["pemicu"] = 20
    else:
        checks["pemicu"] = 0
        suggestions.append(
            "Tidak ada pemicu (pertanyaan/kontradiksi/angka/klaim). "
            "Tambahkan satu: pertanyaan spesifik, angka, atau 'ternyata'.")

    # 3. Terbaca tanpa suara: teks hook tampil di layar (15 poin).
    if has_on_screen_text:
        checks["terbaca_tanpa_suara"] = 15
    else:
        checks["terbaca_tanpa_suara"] = 0
        suggestions.append(
            "Hook hanya suara — sebagian penonton menonton tanpa suara. "
            "Tampilkan teks hook di layar (safe zone cross-post).")

    # 4. Jumlah kata <= max_words (15 poin).
    if words <= max_words:
        checks["jumlah_kata"] = 15
    elif words <= max_words + 4:
        checks["jumlah_kata"] = 7
        suggestions.append(
            "Hook %d kata (batas %d) — pangkas 2-4 kata yang tidak mengubah "
            "janji." % (words, max_words))
    else:
        checks["jumlah_kata"] = 0
        suggestions.append(
            "Hook %d kata (batas %d) — terlalu panjang untuk dibaca sambil "
            "scroll. Satu kalimat, satu janji." % (words, max_words))

    # 5. Payoff ada di klip (15 poin).
    if payoff_present:
        checks["payoff_di_klip"] = 15
    else:
        checks["payoff_di_klip"] = 0
        suggestions.append(
            "Payoff BELUM dinyatakan ada di klip. Pastikan janji hook "
            "dibayar JELAS sebelum klip berakhir — bila tidak ada payoff, "
            "ganti momen, jangan tambah efek.")

    # 6. Spesifik, bukan generik (15 poin).
    if generic:
        checks["spesifik"] = 0
        suggestions.append(
            "Hook diawali pembuka generik ('halo guys' / 'di video kali "
            "ini' / ajakan subscribe). Mulai dari momen terkuat, bukan "
            "dari salam.")
    elif weak:
        checks["spesifik"] = 7
        suggestions.append(
            "Hook terlalu umum — sebut nama/momen/angka yang spesifik dari "
            "klip ini, bukan topiknya saja.")
    else:
        checks["spesifik"] = 15

    total = sum(checks.values())
    if clickbait:
        total = max(0, total - 10)
        suggestions.append(
            "CLICKBAIT terdeteksi (%s) — janji seperti ini hampir pasti "
            "tidak dibayar isi klip dan melanggar kebijakan (judul/cover "
            "menyesatkan). Tulis ulang janjinya sesuai isi." % ", ".join(clickbait))

    if total >= 85:
        verdict = "Kuat"
    elif total >= 60:
        verdict = "Cukup - perbaiki saran di atas sebelum render"
    else:
        verdict = "Lemah - tulis ulang hook-nya"

    return {
        "hook": text,
        "words": words,
        "seconds_est": round(seconds, 1),
        "triggers": triggers,
        "generic": generic,
        "clickbait": clickbait,
        "checks": checks,
        "score": total,
        "verdict": verdict,
        "suggestions": suggestions,
        "variants": suggest_variants(text),
    }


def suggest_variants(text):
    """3 varian A/B — tiap varian mengubah SATU variabel saja.

    V1: kata pembuka (ganti pembuka generik/lemah dengan kontradiksi).
    V2: sudut pandang (pernyataan <-> pertanyaan).
    V3: urutan visual (tampilkan hasil/payoff dulu, proses belakangan).
    Teks varian adalah DRAF — ganti placeholder dengan kata momen nyata.
    """
    clean = text.strip().rstrip(".")
    variants = []

    # V1 — kata pembuka: buang salam/pembuka generik (berulang bila perlu),
    # mulai dari kontradiksi. Bila hook sudah berkontradiksi, ganti kata
    # pembukanya dengan penanda fakta agar V1 benar-benar berbeda.
    low = _norm(clean)
    v1 = clean
    stripped = True
    while stripped:
        stripped = False
        low_v1 = _norm(v1)
        for opener in GENERIC_OPENERS + WEAK_OPENERS:
            if low_v1.startswith(" " + opener):
                v1 = v1[len(opener):].strip(" ,-").capitalize()
                stripped = True
                break
    if v1 == clean:
        if low.startswith(" ternyata"):
            v1 = "Faktanya," + clean[len("Ternyata"):]
        elif "ternyata" not in low:
            v1 = "Ternyata, " + clean[0].lower() + clean[1:]
        else:
            v1 = "Faktanya, " + clean[0].lower() + clean[1:]
    variants.append({
        "label": "V1 - kata pembuka",
        "variable_changed": "kata pembuka saja (isi + sudut pandang sama)",
        "text": v1,
        "note": "Bandingkan retention 3 detik vs hook asli; bila V1 menang, "
                "pembuka generik adalah masalahnya.",
    })

    # V2 — sudut pandang: pernyataan jadi pertanyaan, atau sebaliknya.
    if "?" in text:
        v2 = clean.replace("?", "").strip() + " - ini jawabannya."
    else:
        v2 = clean + "?"
    variants.append({
        "label": "V2 - sudut pandang",
        "variable_changed": "pernyataan <-> pertanyaan (kata-kata inti sama)",
        "text": v2,
        "note": "Uji apakah penonton kanal ini lebih merespons pertanyaan "
                "atau klaim langsung. Jangan ubah kata lain.",
    })

    # V3 — urutan visual: hasil dulu.
    variants.append({
        "label": "V3 - urutan visual",
        "variable_changed": "urutan visual saja (teks sama, frame hasil dulu)",
        "text": clean,
        "note": "Teks tidak berubah — yang berubah hanya EDIT: detik 0 "
                "tampilkan frame HASIL/payoff, lalu mundur ke proses. "
                "Bila V3 menang, masalahnya bukan kata-kata, tapi urutan.",
    })
    return variants


def format_report(result):
    """Laporan teks untuk manusia."""
    lines = [
        "Hook: %s" % result["hook"],
        "Kata: %d | Estimasi durasi: %.1f dtk | Pemicu: %s"
        % (result["words"], result["seconds_est"],
           ", ".join(result["triggers"]) or "tidak ada"),
        "Skor: %d/100 - %s" % (result["score"], result["verdict"]),
        "Rincian: " + ", ".join(
            "%s=%d" % (k, v) for k, v in result["checks"].items()),
    ]
    if result["clickbait"]:
        lines.append("PERINGATAN clickbait: " + ", ".join(result["clickbait"]))
    if result["suggestions"]:
        lines.append("Saran perbaikan:")
        lines.extend("  - " + s for s in result["suggestions"])
    lines.append("Varian A/B (ubah SATU variabel per varian):")
    for v in result["variants"]:
        lines.append("  %s [%s]: %s" % (v["label"], v["variable_changed"], v["text"]))
        lines.append("    -> " + v["note"])
    return "\n".join(lines)


DEMO_HOOKS = [
    "Dia bilang ini mustahil. Sepuluh detik kemudian...",
    "Halo guys, di video kali ini kita akan membahas sesuatu yang menarik.",
    "Gagal sekali = kehilangan semuanya. Hari pertama...",
    "Kamu kira hewan ini lemah. Ternyata dia...",
    "Tahukah kamu fakta menarik tentang luar angkasa?",
]


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Nilai satu teks hook (detik 0-3) dengan checklist "
                    "terukur + 3 varian A/B.")
    parser.add_argument("--hook", help="teks hook yang dinilai")
    parser.add_argument("--duration", type=float, default=None,
                        help="durasi ucapan nyata (detik); bila kosong, "
                             "diestimasi dari jumlah kata")
    parser.add_argument("--no-on-screen-text", action="store_true",
                        help="hook TIDAK tampil sebagai teks di layar")
    parser.add_argument("--payoff", action="store_true",
                        help="janji hook BENAR-BENAR dibayar di dalam klip")
    parser.add_argument("--max-words", type=int, default=DEFAULT_MAX_WORDS,
                        help="batas kata hook (default %(default)s)")
    parser.add_argument("--json", action="store_true",
                        help="keluarkan hasil sebagai JSON")
    parser.add_argument("--demo", action="store_true",
                        help="nilai 5 contoh hook (baik + buruk)")
    args = parser.parse_args(argv)

    if args.demo:
        results = [score_hook(h, payoff_present=True) for h in DEMO_HOOKS]
        if args.json:
            print(json.dumps(results, ensure_ascii=False, indent=2))
        else:
            for r in results:
                print(format_report(r))
                print("-" * 60)
        return 0
    if not args.hook:
        parser.error("--hook wajib diisi (atau pakai --demo)")
    result = score_hook(
        args.hook,
        has_on_screen_text=not args.no_on_screen_text,
        payoff_present=args.payoff,
        max_words=args.max_words,
        duration_sec=args.duration,
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_report(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
