"""Uji score_hook.py — penilai hook fyp-strategy.

24 contoh hook baik/buruk (+ uji unit helper, varian A/B, dan CLI).
Aturan: skor adalah penilaian TEKS hook, bukan janji performa nyata.
Ambang uji: baik >= 85 ("Kuat"), sedang 60-84 ("Cukup"),
lemah < 60 ("Lemah") — ambang kerja repo, bukan ambang resmi platform.
"""

import json

import pytest

from conftest import REPO_ROOT, load_script, run_script

mod = load_script("skills/fyp-strategy/scripts/score_hook.py")

# (hook, kwargs, skor_min, skor_maks, verdict_awalan)
# kwargs default: teks tampil di layar + payoff ada di klip.
GOOD = [
    ("Dia bilang ini mustahil. Sepuluh detik kemudian...", {}, 85, 100, "Kuat"),
    ("Gagal sekali = kehilangan semuanya. Hari pertama...", {}, 85, 100, "Kuat"),
    ("Kamu kira hewan ini lemah. Ternyata dia...", {}, 85, 100, "Kuat"),
    ("Apa jadinya kalau pemula ini melawan pemain pro?", {}, 85, 100, "Kuat"),
    ("Dia sok berani... 3 detik kemudian teriak.", {}, 85, 100, "Kuat"),
    ("5 fakta luar angkasa. Nomor 3 paling gila.", {}, 85, 100, "Kuat"),
    ("Satu ruangan ikut menyanyi - ini momennya.", {}, 85, 100, "Kuat"),
    ("Jangan beli ini sebelum lihat kekurangannya.", {}, 85, 100, "Kuat"),
    ("Dia pikir sudah menang. Musuhnya belum menyerang.", {}, 85, 100, "Kuat"),
    ("Berhenti lakukan ini kalau mau progres.", {}, 85, 100, "Kuat"),
    ("Setelah 30 hari pakai ini, hasilnya...", {}, 85, 100, "Kuat"),
]

BAD = [
    ("Halo guys, di video kali ini kita akan membahas sesuatu yang menarik.",
     {}, 0, 59, "Lemah"),
    ("Selamat datang di channel saya, jangan lupa subscribe ya.",
     {}, 0, 59, "Lemah"),
    ("Hari ini saya akan menunjukkan sesuatu kepada kalian semua yang "
     "sangat menarik sekali dan pasti kalian suka.", {}, 0, 59, "Lemah"),
    ("Ini video yang sangat bagus sekali, tonton sampai habis ya teman-teman.",
     {}, 0, 59, "Lemah"),
    ("Tonton sampai habis atau kamu akan menyesal, dijamin tidak akan percaya!",
     {}, 0, 59, "Lemah"),
    ("Kembali lagi bersama saya di video terbaru kali ini.",
     {}, 0, 59, "Lemah"),
]

MEDIUM = [
    # Pembuka lemah "tahukah kamu": pemicu + spesifisitas dipotong.
    ("Tahukah kamu fakta menarik tentang luar angkasa?", {}, 60, 84, "Cukup"),
    # Tanpa pemicu, tapi pendek + spesifik + payoff ada.
    ("Penampilan live lagu ini sangat bagus, tonton ya.", {}, 60, 84, "Cukup"),
    # Hook bagus tapi TIDAK tampil sebagai teks di layar (-15).
    ("Apa jadinya kalau pemula ini melawan pemain pro?",
     {"has_on_screen_text": False}, 60, 84, "Cukup"),
    # Hook bagus tapi payoff TIDAK dinyatakan ada di klip (-15).
    ("Apa jadinya kalau pemula ini melawan pemain pro?",
     {"payoff_present": False}, 60, 84, "Cukup"),
    # Pertanyaan kuat tapi terlalu panjang (16 kata, ~6,4 dtk).
    ("Kenapa kebanyakan orang salah soal latihan ini? Jawabannya ada di "
     "akhir video dan kamu harus tahu.", {}, 60, 84, "Cukup"),
    # Ada pemicu, tapi clickbait terdeteksi (-10 + peringatan).
    ("Ini rahasia yang tidak pernah diungkap siapa pun, dijamin 100% berhasil!",
     {}, 60, 84, "Cukup"),
    # Kontras tanpa pemicu eksplisit: pendek, spesifik, tapi tanpa angka/
    # pertanyaan/kontradiksi yang terdeteksi.
    ("Dulu saya juga tidak bisa. Sampai saya coba ini.", {}, 60, 84, "Cukup"),
]

ALL_CASES = GOOD + BAD + MEDIUM


@pytest.mark.parametrize("hook,kwargs,lo,hi,verdict", ALL_CASES,
                         ids=[f"case-{i}" for i in range(len(ALL_CASES))])
def test_score_hook_cases(hook, kwargs, lo, hi, verdict):
    assert len(ALL_CASES) >= 20, "kasus uji harus >= 20 contoh"
    result = mod.score_hook(hook, **kwargs)
    assert lo <= result["score"] <= hi, (
        f"{hook!r}: skor {result['score']} di luar [{lo}, {hi}]")
    assert result["verdict"].startswith(verdict), (
        f"{hook!r}: verdict {result['verdict']!r} bukan {verdict!r}")
    assert result["words"] == mod.count_words(hook)
    assert result["variants"] and len(result["variants"]) == 3


def test_good_hooks_have_no_suggestions_or_clickbait():
    for hook, kwargs, _, _, _ in GOOD:
        result = mod.score_hook(hook, **kwargs)
        assert result["clickbait"] == [], hook
        # Hook baik boleh punya SATU saran wajar: pangkas durasi estimasi
        # 3,1-4,0 detik (8 kata ~ 3,2 dtk) — bukan cacat, hanya trim.
        other = [s for s in result["suggestions"]
                 if not s.startswith("Hook ") or "TERLALU PANJANG" in s]
        assert other == [], (hook, result["suggestions"])


def test_bad_hooks_have_suggestions():
    for hook, kwargs, _, _, _ in BAD:
        result = mod.score_hook(hook, **kwargs)
        assert result["suggestions"], f"{hook!r}: hook lemah tanpa saran"


def test_clickbait_hook_is_flagged_and_penalised():
    hook = "Tonton sampai habis atau kamu akan menyesal, dijamin tidak akan percaya!"
    flagged = mod.score_hook(hook)
    clean = mod.score_hook("Dia bilang ini mustahil. Sepuluh detik kemudian...")
    assert flagged["clickbait"], "frasa clickbait tidak terdeteksi"
    assert any("CLICKBAIT" in s for s in flagged["suggestions"])
    assert flagged["score"] < clean["score"]


def test_helpers_word_count_and_duration():
    assert mod.count_words("Satu ruangan ikut menyanyi.") == 4
    assert mod.count_words("") == 0
    assert mod.estimate_seconds("satu dua tiga empat lima") == pytest.approx(2.0)
    # Durasi nyata (transkrip) mengalahkan estimasi kata.
    fast = mod.score_hook("Dia bilang ini mustahil. Sepuluh detik kemudian...",
                          duration_sec=2.0)
    slow = mod.score_hook("Dia bilang ini mustahil. Sepuluh detik kemudian...",
                          duration_sec=6.0)
    assert fast["checks"]["durasi<=3dtk"] == 20
    assert slow["checks"]["durasi<=3dtk"] == 0


def test_detect_triggers_each_type():
    assert "pertanyaan" in mod.detect_triggers("Apa yang terjadi di sini?")
    assert "kontradiksi" in mod.detect_triggers("Kamu kira lemah. Ternyata kuat.")
    assert "angka" in mod.detect_triggers("Hari 1 dari 30 - dan ini sudah salah.")
    assert "klaim" in mod.detect_triggers("Fakta ini mengubah segalanya.")
    assert "peringatan" in mod.detect_triggers("Jangan beli ini dulu.")
    assert mod.detect_triggers("Penampilan live lagu ini sangat bagus.") == []


def test_generic_and_weak_openers():
    assert mod.is_generic("Halo guys, lihat ini.")
    assert mod.is_generic("Selamat datang di video saya.")
    assert not mod.is_generic("Dia bilang ini mustahil.")
    assert mod.is_weak("Tahukah kamu fakta menarik tentang kucing?")
    assert not mod.is_weak("Kamu kira kucing ini lemah. Ternyata dia...")


def test_variants_change_exactly_one_variable():
    hook = "Dia bilang ini mustahil. Sepuluh detik kemudian..."
    variants = mod.suggest_variants(hook)
    assert len(variants) == 3
    labels = [v["label"] for v in variants]
    assert labels == ["V1 - kata pembuka", "V2 - sudut pandang",
                      "V3 - urutan visual"]
    # V1 dan V2 mengubah teks; V3 mengubah urutan visual, teks tetap.
    assert variants[0]["text"] != hook
    assert variants[1]["text"] != hook
    assert variants[2]["text"].rstrip(".") == hook.rstrip(".")
    for v in variants:
        assert v["variable_changed"] and v["note"]
    # Varian dari hook generik harus membuang salamnya.
    generic = mod.suggest_variants("Halo guys, di video kali ini kita bahas ini.")
    assert not generic[0]["text"].lower().startswith("halo guys")


def test_cli_help_and_json_output(tmp_path):
    result = run_script("skills/fyp-strategy/scripts/score_hook.py", ["--help"])
    assert result.returncode == 0
    assert "--hook" in result.stdout
    result = run_script(
        "skills/fyp-strategy/scripts/score_hook.py",
        ["--hook", "Dia bilang ini mustahil. Sepuluh detik kemudian...",
         "--payoff", "--json"])
    assert result.returncode == 0, result.stderr
    data = json.loads(result.stdout)
    assert data["score"] == 100
    assert data["verdict"] == "Kuat"
    assert len(data["variants"]) == 3


def test_cli_text_output_and_demo():
    result = run_script(
        "skills/fyp-strategy/scripts/score_hook.py",
        ["--hook", "Halo guys, di video kali ini kita akan membahas ini."])
    assert result.returncode == 0, result.stderr
    assert "Lemah" in result.stdout
    assert "Saran perbaikan" in result.stdout
    demo = run_script("skills/fyp-strategy/scripts/score_hook.py", ["--demo"])
    assert demo.returncode == 0, demo.stderr
    assert demo.stdout.count("Skor:") == 5
    assert "Kuat" in demo.stdout and "Lemah" in demo.stdout
