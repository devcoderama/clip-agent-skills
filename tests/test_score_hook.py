"""Tests for score_hook.py — the fyp-strategy hook scorer.

24 good/bad hook examples (+ helper unit tests, A/B variants, and CLI).
Rule: the score rates the hook TEXT, not a promise of real performance.
Test thresholds: good >= 85 ("Strong"), medium 60-84 ("Fair"),
weak < 60 ("Weak") — repo working thresholds, not official platform ones.
Hook examples are audience text and stay verbatim.
"""

import json

import pytest

from conftest import REPO_ROOT, load_script, run_script

mod = load_script("skills/fyp-strategy/scripts/score_hook.py")

# (hook, kwargs, score_min, score_max, verdict_prefix)
# Default kwargs: on-screen text + payoff present in the clip.
GOOD = [
    ("Dia bilang ini mustahil. Sepuluh detik kemudian...", {}, 85, 100, "Strong"),
    ("Gagal sekali = kehilangan semuanya. Hari pertama...", {}, 85, 100, "Strong"),
    ("Kamu kira hewan ini lemah. Ternyata dia...", {}, 85, 100, "Strong"),
    ("Apa jadinya kalau pemula ini melawan pemain pro?", {}, 85, 100, "Strong"),
    ("Dia sok berani... 3 detik kemudian teriak.", {}, 85, 100, "Strong"),
    ("5 fakta luar angkasa. Nomor 3 paling gila.", {}, 85, 100, "Strong"),
    ("Satu ruangan ikut menyanyi - ini momennya.", {}, 85, 100, "Strong"),
    ("Jangan beli ini sebelum lihat kekurangannya.", {}, 85, 100, "Strong"),
    ("Dia pikir sudah menang. Musuhnya belum menyerang.", {}, 85, 100, "Strong"),
    ("Berhenti lakukan ini kalau mau progres.", {}, 85, 100, "Strong"),
    ("Setelah 30 hari pakai ini, hasilnya...", {}, 85, 100, "Strong"),
]

BAD = [
    ("Halo guys, di video kali ini kita akan membahas sesuatu yang menarik.",
     {}, 0, 59, "Weak"),
    ("Selamat datang di channel saya, jangan lupa subscribe ya.",
     {}, 0, 59, "Weak"),
    ("Hari ini saya akan menunjukkan sesuatu kepada kalian semua yang "
     "sangat menarik sekali dan pasti kalian suka.", {}, 0, 59, "Weak"),
    ("Ini video yang sangat bagus sekali, tonton sampai habis ya teman-teman.",
     {}, 0, 59, "Weak"),
    ("Tonton sampai habis atau kamu akan menyesal, dijamin tidak akan percaya!",
     {}, 0, 59, "Weak"),
    ("Kembali lagi bersama saya di video terbaru kali ini.",
     {}, 0, 59, "Weak"),
]

MEDIUM = [
    # Weak opener "tahukah kamu": trigger + specificity are cut.
    ("Tahukah kamu fakta menarik tentang luar angkasa?", {}, 60, 84, "Fair"),
    # No trigger, but short + specific + payoff present.
    ("Penampilan live lagu ini sangat bagus, tonton ya.", {}, 60, 84, "Fair"),
    # Good hook but NOT shown as on-screen text (-15).
    ("Apa jadinya kalau pemula ini melawan pemain pro?",
     {"has_on_screen_text": False}, 60, 84, "Fair"),
    # Good hook but payoff NOT stated as present in the clip (-15).
    ("Apa jadinya kalau pemula ini melawan pemain pro?",
     {"payoff_present": False}, 60, 84, "Fair"),
    # Strong question but too long (16 words, ~6,4s).
    ("Kenapa kebanyakan orang salah soal latihan ini? Jawabannya ada di "
     "akhir video dan kamu harus tahu.", {}, 60, 84, "Fair"),
    # Trigger present, but clickbait detected (-10 + warning).
    ("Ini rahasia yang tidak pernah diungkap siapa pun, dijamin 100% berhasil!",
     {}, 60, 84, "Fair"),
    # Contrast without an explicit trigger: short, specific, but no
    # detected number/question/contradiction.
    ("Dulu saya juga tidak bisa. Sampai saya coba ini.", {}, 60, 84, "Fair"),
]

ALL_CASES = GOOD + BAD + MEDIUM


@pytest.mark.parametrize("hook,kwargs,lo,hi,verdict", ALL_CASES,
                         ids=[f"case-{i}" for i in range(len(ALL_CASES))])
def test_score_hook_cases(hook, kwargs, lo, hi, verdict):
    assert len(ALL_CASES) >= 20, "test cases must be >= 20 examples"
    result = mod.score_hook(hook, **kwargs)
    assert lo <= result["score"] <= hi, (
        f"{hook!r}: score {result['score']} outside [{lo}, {hi}]")
    assert result["verdict"].startswith(verdict), (
        f"{hook!r}: verdict {result['verdict']!r} is not {verdict!r}")
    assert result["words"] == mod.count_words(hook)
    assert result["variants"] and len(result["variants"]) == 3


def test_good_hooks_have_no_suggestions_or_clickbait():
    for hook, kwargs, _, _, _ in GOOD:
        result = mod.score_hook(hook, **kwargs)
        assert result["clickbait"] == [], hook
        # A good hook may have ONE reasonable suggestion: trim an estimated
        # 3,1-4,0s duration (8 words ~ 3,2s) — not a defect, just a trim.
        other = [s for s in result["suggestions"]
                 if not s.startswith("Hook ") or "TOO LONG" in s]
        assert other == [], (hook, result["suggestions"])


def test_bad_hooks_have_suggestions():
    for hook, kwargs, _, _, _ in BAD:
        result = mod.score_hook(hook, **kwargs)
        assert result["suggestions"], f"{hook!r}: weak hook without suggestions"


def test_clickbait_hook_is_flagged_and_penalised():
    hook = "Tonton sampai habis atau kamu akan menyesal, dijamin tidak akan percaya!"
    flagged = mod.score_hook(hook)
    clean = mod.score_hook("Dia bilang ini mustahil. Sepuluh detik kemudian...")
    assert flagged["clickbait"], "clickbait phrase not detected"
    assert any("CLICKBAIT" in s for s in flagged["suggestions"])
    assert flagged["score"] < clean["score"]


def test_helpers_word_count_and_duration():
    assert mod.count_words("Satu ruangan ikut menyanyi.") == 4
    assert mod.count_words("") == 0
    assert mod.estimate_seconds("satu dua tiga empat lima") == pytest.approx(2.0)
    # Real duration (transcript) beats the word estimate.
    fast = mod.score_hook("Dia bilang ini mustahil. Sepuluh detik kemudian...",
                          duration_sec=2.0)
    slow = mod.score_hook("Dia bilang ini mustahil. Sepuluh detik kemudian...",
                          duration_sec=6.0)
    assert fast["checks"]["durasi<=3dtk"] == 20
    assert slow["checks"]["durasi<=3dtk"] == 0


def test_detect_triggers_each_type():
    assert "question" in mod.detect_triggers("Apa yang terjadi di sini?")
    assert "contradiction" in mod.detect_triggers("Kamu kira lemah. Ternyata kuat.")
    assert "number" in mod.detect_triggers("Hari 1 dari 30 - dan ini sudah salah.")
    assert "claim" in mod.detect_triggers("Fakta ini mengubah segalanya.")
    assert "warning" in mod.detect_triggers("Jangan beli ini dulu.")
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
    assert labels == ["V1 - opening words", "V2 - point of view",
                      "V3 - visual order"]
    # V1 and V2 change the text; V3 changes visual order, text stays.
    assert variants[0]["text"] != hook
    assert variants[1]["text"] != hook
    assert variants[2]["text"].rstrip(".") == hook.rstrip(".")
    for v in variants:
        assert v["variable_changed"] and v["note"]
    # The variant of a generic hook must strip its greeting.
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
    assert data["verdict"] == "Strong"
    assert len(data["variants"]) == 3


def test_cli_text_output_and_demo():
    result = run_script(
        "skills/fyp-strategy/scripts/score_hook.py",
        ["--hook", "Halo guys, di video kali ini kita akan membahas ini."])
    assert result.returncode == 0, result.stderr
    assert "Weak" in result.stdout
    assert "Suggestions:" in result.stdout
    demo = run_script("skills/fyp-strategy/scripts/score_hook.py", ["--demo"])
    assert demo.returncode == 0, demo.stderr
    assert demo.stdout.count("Score:") == 5
    assert "Strong" in demo.stdout and "Weak" in demo.stdout
