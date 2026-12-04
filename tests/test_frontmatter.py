"""Frontmatter semua SKILL.md: parse YAML ketat + field wajib.

Regression test untuk bug 4 Des 2026 (UPGRADE-PLAN §5 R10): deskripsi yang
mengandung ': ' WAJIB dikutip — tanpa kutip, yaml.safe_load gagal
("mapping values are not allowed") dan 4 dari 8 frontmatter rusak.
Lint sudah memeriksa ini; test di sini mengunci aturannya di level pytest
dan menguji contoh rusaknya secara langsung.
"""

import re
from datetime import date

import pytest
import yaml

from conftest import REPO_ROOT

REQUIRED_FIELDS = ("name", "description", "version", "last_verified")
SKILL_DIRS = sorted(p.name for p in (REPO_ROOT / "skills").iterdir() if p.is_dir())

# Contoh frontmatter rusak dari bug 4 Des 2026: deskripsi mengandung ': '
# tanpa kutip. WAJIB gagal di-parse — bila test ini lolos, parser kita
# tidak cukup ketat dan regresi bisa lolos diam-diam.
BROKEN_FRONTMATTER = """name: contoh-rusak
description: Belajar dari data: catat metrik dan analisis mingguan.
version: 0.1.0
last_verified: 2026-12-04
"""


def read_frontmatter(skill_dir):
    path = REPO_ROOT / "skills" / skill_dir / "SKILL.md"
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines and lines[0].strip() == "---", f"{skill_dir}: baris 1 harus '---'"
    end = next(i for i in range(1, min(len(lines), 30)) if lines[i].strip() == "---")
    return "\n".join(lines[1:end]), lines


def test_all_thirteen_skills_present():
    assert len(SKILL_DIRS) == 13, f"jumlah skill berubah: {SKILL_DIRS}"
    assert (REPO_ROOT / "skills").is_dir()


@pytest.mark.parametrize("skill_dir", SKILL_DIRS)
def test_frontmatter_parses_and_has_required_fields(skill_dir):
    head, _lines = read_frontmatter(skill_dir)
    data = yaml.safe_load(head)
    assert isinstance(data, dict), f"{skill_dir}: frontmatter harus mapping YAML"
    for field in REQUIRED_FIELDS:
        assert data.get(field), f"{skill_dir}: frontmatter tidak punya '{field}:'"
    assert data["name"] == skill_dir, (
        f"{skill_dir}: name '{data['name']}' tidak sama dengan nama folder"
    )
    assert re.fullmatch(r"\d+\.\d+\.\d+", str(data["version"])), (
        f"{skill_dir}: version '{data['version']}' bukan semver X.Y.Z"
    )
    lv = data["last_verified"]
    assert isinstance(lv, (date, str)) and re.fullmatch(
        r"\d{4}-\d{2}-\d{2}", str(lv)), (
        f"{skill_dir}: last_verified '{lv}' bukan YYYY-MM-DD"
    )


@pytest.mark.parametrize("skill_dir", SKILL_DIRS)
def test_description_with_colon_is_quoted(skill_dir):
    """Deskripsi mengandung ': ' -> baris mentahnya harus dikutip."""
    head, _lines = read_frontmatter(skill_dir)
    data = yaml.safe_load(head)
    desc = str(data["description"])
    if ": " not in desc:
        pytest.skip(f"{skill_dir}: deskripsi tidak mengandung ': '")
    raw_line = next(
        ln for ln in head.splitlines() if ln.startswith("description:")
    )
    value = raw_line.split(":", 1)[1].strip()
    assert value[:1] in ("\"", "'"), (
        f"{skill_dir}: deskripsi mengandung ': ' tapi tidak dikutip: {raw_line}"
    )


def test_broken_frontmatter_must_fail_strict_parse():
    """Contoh rusak (deskripsi ': ' tanpa kutip) WAJIB gagal di-parse."""
    with pytest.raises(yaml.YAMLError):
        yaml.safe_load(BROKEN_FRONTMATTER)


def test_broken_frontmatter_fixed_by_quoting():
    """Sanity check: versi dikutip dari contoh yang sama harus lolos."""
    fixed = BROKEN_FRONTMATTER.replace(
        "description: Belajar dari data: catat metrik dan analisis mingguan.",
        'description: "Belajar dari data: catat metrik dan analisis mingguan."',
    )
    data = yaml.safe_load(fixed)
    assert data["description"].startswith("Belajar dari data:")
