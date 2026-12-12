"""Cross-skill consistency (UPGRADE-PLAN G13 / §5.9).

Three contracts that, if violated, produce false FAIL/PASS results or
trigger confusion — all compared from their SOURCE (not from a copy in
this test), so a change on one side is caught immediately:

(a) Watermark rules: the `qa_check.py` watermark permission map
    (compliance) MUST equal `ALLOWED_WATERMARKS` in `preflight.py`
    (Ella: none+clip-ship; Mumford/Slash: none). Background: bug
    UPGRADE-PLAN §1.1.1 — preflight used to reject "clip-ship" for
    every campaign; now fixed per campaign.
(b) D6 preset contract: `PLATFORM_PRESETS` in `make_ass.py` MUST equal
    the one in `qa_check.py` (+ `resolve_preset` behaves the same).
    Background: UPGRADE-PLAN §1.1.2 — an inconsistent default preset
    used to produce false caption FAILs in QA.
(c) The skill version in SKILL.md frontmatter MUST equal the one listed
    in the README (if the README lists versions).
"""

import re

import pytest
import yaml

from conftest import REPO_ROOT, load_script

PREFLIGHT = load_script("skills/whop-clip-ship/scripts/preflight.py")
QA_CHECK = load_script("skills/clip-qa-gate/scripts/qa_check.py")
MAKE_ASS = load_script("skills/clip-production/scripts/make_ass.py")

SKILL_DIRS = sorted(p.name for p in (REPO_ROOT / "skills").iterdir() if p.is_dir())
CAMPAIGNS = ("mumford", "ella", "slash")


def read_frontmatter_version(skill_dir):
    path = REPO_ROOT / "skills" / skill_dir / "SKILL.md"
    lines = path.read_text(encoding="utf-8").splitlines()
    end = next(i for i in range(1, min(len(lines), 30)) if lines[i].strip() == "---")
    return str(yaml.safe_load("\n".join(lines[1:end]))["version"])


# --- (a) Watermark: qa_check.CAMPAIGN_WATERMARK_OK vs preflight.ALLOWED_WATERMARKS ---

def test_watermark_maps_cover_same_campaigns():
    assert set(QA_CHECK.CAMPAIGN_WATERMARK_OK) == set(CAMPAIGNS), (
        f"qa_check CAMPAIGN_WATERMARK_OK: {sorted(QA_CHECK.CAMPAIGN_WATERMARK_OK)}"
    )
    assert set(PREFLIGHT.ALLOWED_WATERMARKS) == set(CAMPAIGNS), (
        f"preflight ALLOWED_WATERMARKS: {sorted(PREFLIGHT.ALLOWED_WATERMARKS)}"
    )


@pytest.mark.parametrize("campaign", CAMPAIGNS)
def test_watermark_allowed_sets_agree(campaign):
    """One campaign, one permission — in the QA gate and in preflight."""
    qa_ok = set(QA_CHECK.CAMPAIGN_WATERMARK_OK[campaign])
    pre_ok = set(PREFLIGHT.ALLOWED_WATERMARKS[campaign])
    assert qa_ok == pre_ok, (
        f"watermark {campaign}: qa_check allows {sorted(qa_ok)}, "
        f"preflight allows {sorted(pre_ok)} — make them match "
        f"(source of truth: campaign-rules.md)"
    )


def test_ella_allows_clip_ship_and_others_do_not():
    """Policy anchor (campaign-rules.md §4.2/§6): only Ella allows the
    The Clip Ship watermark; Mumford + Slash only 'none'."""
    assert QA_CHECK.CAMPAIGN_WATERMARK_OK["ella"] == {"none", "clip-ship"}
    assert PREFLIGHT.ALLOWED_WATERMARKS["ella"] == {"none", "clip-ship"}
    for campaign in ("mumford", "slash"):
        assert QA_CHECK.CAMPAIGN_WATERMARK_OK[campaign] == {"none"}
        assert PREFLIGHT.ALLOWED_WATERMARKS[campaign] == {"none"}


# --- (b) Kontrak preset D6: make_ass vs qa_check ---

def test_platform_presets_identical():
    assert MAKE_ASS.PLATFORM_PRESETS == QA_CHECK.PLATFORM_PRESETS, (
        f"PLATFORM_PRESETS differ:\nmake_ass: {MAKE_ASS.PLATFORM_PRESETS}\n"
        f"qa_check: {QA_CHECK.PLATFORM_PRESETS}\n"
        f"D6 contract: do not change one side only."
    )


def test_platform_preset_values_are_known_presets():
    """PLATFORM_PRESETS values must refer to presets known in both
    modules (same PRESETS keys; values differ in form by design:
    make_ass = MarginV, qa_check = y limit)."""
    assert set(MAKE_ASS.PRESETS) == set(QA_CHECK.PRESETS) == {
        "shorts-only", "cross-post",
    }
    for mod_name, mod in (("make_ass", MAKE_ASS), ("qa_check", QA_CHECK)):
        for platform, preset in mod.PLATFORM_PRESETS.items():
            assert preset in mod.PRESETS, (
                f"{mod_name}: PLATFORM_PRESETS[{platform!r}] = {preset!r} "
                f"is not a known preset ({sorted(mod.PRESETS)})"
            )


@pytest.mark.parametrize("platform", ["shorts", "tiktok", "reels", "auto"])
def test_resolve_preset_agrees_per_platform(platform):
    """The default preset (no explicit --preset) must be the same in
    render and in QA — otherwise a render-default clip false-FAILs in
    QA-default (bug UPGRADE-PLAN §1.1.2)."""
    assert MAKE_ASS.resolve_preset(None, platform) == QA_CHECK.resolve_preset(None, platform)


@pytest.mark.parametrize("preset", ["shorts-only", "cross-post"])
def test_explicit_preset_wins_over_platform(preset):
    """--preset eksplisit menang atas --platform, di kedua modul."""
    for platform in ("shorts", "tiktok", "auto"):
        assert MAKE_ASS.resolve_preset(preset, platform) == preset
        assert QA_CHECK.resolve_preset(preset, platform) == preset


def test_resolve_preset_rejects_unknown():
    for mod in (MAKE_ASS, QA_CHECK):
        with pytest.raises(ValueError):
            mod.resolve_preset("tidak-ada", "auto")
        with pytest.raises(ValueError):
            mod.resolve_preset(None, "tidak-ada")


# --- (c) Versi SKILL.md frontmatter vs README ---

def read_readme_versions():
    """Parse the README.md skill table: rows `| `skill` | X.Y.Z | ...`."""
    versions = {}
    for line in (REPO_ROOT / "README.md").read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        cells = [c.strip().strip("`").strip("*").strip() for c in line.strip().strip("|").split("|")]
        if len(cells) < 2 or cells[0] not in SKILL_DIRS:
            continue
        if re.fullmatch(r"\d+\.\d+\.\d+", cells[1]):
            versions[cells[0]] = cells[1]
    return versions


def test_readme_lists_all_fifteen_skills_with_versions():
    versions = read_readme_versions()
    assert set(versions) == set(SKILL_DIRS), (
        f"README does not list versions for all skills: "
        f"missing {sorted(set(SKILL_DIRS) - set(versions))}"
    )


@pytest.mark.parametrize("skill_dir", SKILL_DIRS)
def test_skill_version_matches_readme(skill_dir):
    """The frontmatter version MUST equal the README version."""
    versions = read_readme_versions()
    front = read_frontmatter_version(skill_dir)
    assert versions.get(skill_dir) == front, (
        f"{skill_dir}: frontmatter {front} != README {versions.get(skill_dir)} "
        f"— sync both in the same commit"
    )
