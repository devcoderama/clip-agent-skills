"""Lint repo harus 0 gagal (scripts/lint_skills.py).

Peringatan yang sudah ada diizinkan (baseline 4 Des 2026: 2 peringatan —
clip-production 300 baris, clip-performance-loop 294 baris), tapi jumlah
peringatan tidak boleh bertambah tanpa alasan: test gagal bila ada
peringatan BARU di luar daftar yang dikenal.
"""

import re
import sys

from conftest import REPO_ROOT, run_script

# Peringatan yang sudah ada di baseline (UPGRADE-PLAN §0.1) — diizinkan.
# Baseline peringatan lint: KOSONG sejak v3.0.0 (4 Des 2026) — kedua
# peringatan lama (clip-production 300 baris, clip-performance-loop 294
# baris) sudah hilang karena kedua SKILL.md dipangkas ≤280 baris di
# Fase 2. Peringatan lint apa pun kini gagal di test_lint_no_new_warnings.
KNOWN_WARNINGS = set()


def test_lint_zero_failures():
    result = run_script("scripts/lint_skills.py", [], timeout=120)
    assert result.returncode == 0, (
        f"lint gagal (exit {result.returncode}):\n{result.stdout}\n{result.stderr}"
    )
    assert "0 gagal" in result.stdout, f"ringkasan lint tak terduga:\n{result.stdout}"
    assert "FAIL:" not in result.stdout


def test_lint_no_new_warnings():
    result = run_script("scripts/lint_skills.py", [], timeout=120)
    warnings = re.findall(r"WARN: (.+)", result.stdout)
    unknown = [w for w in warnings if not any(k in w for k in KNOWN_WARNINGS)]
    assert not unknown, f"peringatan lint baru (di luar baseline): {unknown}"
