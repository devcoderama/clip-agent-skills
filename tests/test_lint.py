"""Repo lint must have 0 failures (scripts/lint_skills.py).

Existing warnings are allowed (baseline 4 Dec 2026: 2 warnings —
clip-production 300 lines, clip-performance-loop 294 lines), but the
warning count must not grow without reason: the test fails if there is
a NEW warning outside the known list.
"""

import re
import sys

from conftest import REPO_ROOT, run_script

# Warnings already in the baseline (UPGRADE-PLAN §0.1) — allowed.
# Lint warning baseline: EMPTY since v3.0.0 (4 Dec 2026) — both old
# warnings (clip-production 300 lines, clip-performance-loop 294 lines)
# are gone because both SKILL.md files were trimmed to ≤280 lines in
# Phase 2. Any lint warning now fails test_lint_no_new_warnings.
KNOWN_WARNINGS = set()


def test_lint_zero_failures():
    result = run_script("scripts/lint_skills.py", [], timeout=120)
    assert result.returncode == 0, (
        f"lint failed (exit {result.returncode}):\n{result.stdout}\n{result.stderr}"
    )
    assert "0 failed" in result.stdout, f"unexpected lint summary:\n{result.stdout}"
    assert "FAIL:" not in result.stdout


def test_lint_no_new_warnings():
    result = run_script("scripts/lint_skills.py", [], timeout=120)
    warnings = re.findall(r"WARN: (.+)", result.stdout)
    unknown = [w for w in warnings if not any(k in w for k in KNOWN_WARNINGS)]
    assert not unknown, f"new lint warnings (outside baseline): {unknown}"
