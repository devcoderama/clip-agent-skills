"""Frontmatter of every SKILL.md: strict YAML parse + required fields.

Regression test for the 4 Dec 2026 bug (UPGRADE-PLAN §5 R10): a
description containing ': ' MUST be quoted — unquoted, yaml.safe_load
fails ("mapping values are not allowed") and 4 of 8 frontmatters broke.
Lint already checks this; the tests here lock the rule at pytest level
and test the broken example directly.
"""

import re
from datetime import date

import pytest
import yaml

from conftest import REPO_ROOT

REQUIRED_FIELDS = ("name", "description", "version", "last_verified")
SKILL_DIRS = sorted(p.name for p in (REPO_ROOT / "skills").iterdir() if p.is_dir())

# Broken-frontmatter example from the 4 Dec 2026 bug: a description
# containing ': ' without quotes. It MUST fail to parse — if this test
# passes, our parser is not strict enough and the regression could slip
# through silently.
BROKEN_FRONTMATTER = """name: broken-example
description: Learn from data: record metrics and weekly analysis.
version: 0.1.0
last_verified: 2026-12-04
"""


def read_frontmatter(skill_dir):
    path = REPO_ROOT / "skills" / skill_dir / "SKILL.md"
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines and lines[0].strip() == "---", f"{skill_dir}: line 1 must be '---'"
    end = next(i for i in range(1, min(len(lines), 30)) if lines[i].strip() == "---")
    return "\n".join(lines[1:end]), lines


def test_all_fifteen_skills_present():
    assert len(SKILL_DIRS) == 15, f"skill count changed: {SKILL_DIRS}"
    assert (REPO_ROOT / "skills").is_dir()


@pytest.mark.parametrize("skill_dir", SKILL_DIRS)
def test_frontmatter_parses_and_has_required_fields(skill_dir):
    head, _lines = read_frontmatter(skill_dir)
    data = yaml.safe_load(head)
    assert isinstance(data, dict), f"{skill_dir}: frontmatter must be a YAML mapping"
    for field in REQUIRED_FIELDS:
        assert data.get(field), f"{skill_dir}: frontmatter has no '{field}:'"
    assert data["name"] == skill_dir, (
        f"{skill_dir}: name '{data['name']}' does not match the folder name"
    )
    assert re.fullmatch(r"\d+\.\d+\.\d+", str(data["version"])), (
        f"{skill_dir}: version '{data['version']}' is not semver X.Y.Z"
    )
    lv = data["last_verified"]
    assert isinstance(lv, (date, str)) and re.fullmatch(
        r"\d{4}-\d{2}-\d{2}", str(lv)), (
        f"{skill_dir}: last_verified '{lv}' is not YYYY-MM-DD"
    )


@pytest.mark.parametrize("skill_dir", SKILL_DIRS)
def test_description_with_colon_is_quoted(skill_dir):
    """Description contains ': ' -> its raw line must be quoted."""
    head, _lines = read_frontmatter(skill_dir)
    data = yaml.safe_load(head)
    desc = str(data["description"])
    if ": " not in desc:
        pytest.skip(f"{skill_dir}: description does not contain ': '")
    raw_line = next(
        ln for ln in head.splitlines() if ln.startswith("description:")
    )
    value = raw_line.split(":", 1)[1].strip()
    assert value[:1] in ("\"", "'"), (
        f"{skill_dir}: description contains ': ' but is not quoted: {raw_line}"
    )


def test_broken_frontmatter_must_fail_strict_parse():
    """The broken example (unquoted ': ' description) MUST fail to parse."""
    with pytest.raises(yaml.YAMLError):
        yaml.safe_load(BROKEN_FRONTMATTER)


def test_broken_frontmatter_fixed_by_quoting():
    """Sanity check: the quoted version of the same example must pass."""
    fixed = BROKEN_FRONTMATTER.replace(
        "description: Learn from data: record metrics and weekly analysis.",
        'description: "Learn from data: record metrics and weekly analysis."',
    )
    data = yaml.safe_load(fixed)
    assert data["description"].startswith("Learn from data:")
