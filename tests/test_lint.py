"""Repo lint must have 0 failures (scripts/lint_skills.py).

Existing warnings are allowed (baseline 4 Dec 2026: 2 warnings —
clip-production 300 lines, clip-performance-loop 294 lines), but the
warning count must not grow without reason: the test fails if there is
a NEW warning outside the known list.
"""

import re
import sys
from datetime import datetime, timedelta, timezone

from conftest import REPO_ROOT, load_script, run_script

LINT = load_script("scripts/lint_skills.py")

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


def _ttl_warnings(lines, rel):
    LINT.warnings.clear()
    now = datetime(2026, 12, 12, 13, 56, 26, tzinfo=timezone.utc)
    LINT.check_last_verified(rel, lines, rel, now=now)
    return list(LINT.warnings)


def test_lint_fact_ttls_by_category():
    old_budget = ["budget_verified_at: 2026-12-11T13:56:25+00:00"]
    warnings = _ttl_warnings(
        old_budget, "skills/whop-clip-ship/campaign-rules.md")
    assert len(warnings) == 1
    assert "campaign budget/slots TTL 24h expired" in warnings[0]

    old_rules = ["last_verified: 2026-12-04"]
    warnings = _ttl_warnings(
        old_rules, "skills/whop-clip-ship/campaign-rules.md")
    assert len(warnings) == 1
    assert "campaign rules TTL 7d expired" in warnings[0]

    # Same 8-day-old date is still fresh for platform specs (120d TTL).
    assert _ttl_warnings(old_rules, "references/platform-specs.md") == []
    old_platform = ["last_verified: 2026-08-01"]
    warnings = _ttl_warnings(old_platform, "references/platform-specs.md")
    assert len(warnings) == 1
    assert "platform specs TTL 120d expired" in warnings[0]


def test_lint_quarantined_stale_campaign_facts_do_not_warn():
    lines = [
        "fact_status: stale",
        "budget_verified_at: 2026-12-04",
        "rules_verified_at: 2026-12-04",
        "last_verified: 2026-12-04",
    ]
    assert _ttl_warnings(
        lines, "skills/whop-clip-ship/campaign-rules.md") == []
