"""Konsistensi antar-skill (UPGRADE-PLAN G13 / §5.9).

Tiga kontrak yang bila dilanggar menghasilkan FAIL/PASS palsu atau
kebingungan pemicu — semuanya dibandingkan dari SUMBERNYA (bukan dari
salinan di test ini), sehingga perubahan di satu sisi langsung ketahuan:

(a) Aturan watermark: peta izin watermark `qa_check.py` (compliance)
    HARUS sama dengan `ALLOWED_WATERMARKS` di `preflight.py`
    (Ella: none+clip-ship; Mumford/Slash: none). Latar: bug
    UPGRADE-PLAN §1.1.1 — preflight dulu menolak "clip-ship" untuk
    semua campaign; kini sudah diperbaiki per-campaign.
(b) Kontrak preset D6: `PLATFORM_PRESETS` di `make_ass.py` HARUS sama
    dengan di `qa_check.py` (+ `resolve_preset` berperilaku sama).
    Latar: UPGRADE-PLAN §1.1.2 — default preset yang tidak konsisten
    dulu menghasilkan FAIL caption palsu di QA.
(c) Versi skill di frontmatter SKILL.md HARUS sama dengan yang tercantum
    di README (bila README mencantumkan versi).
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
    """Satu campaign, satu izin — di QA gate dan di preflight."""
    qa_ok = set(QA_CHECK.CAMPAIGN_WATERMARK_OK[campaign])
    pre_ok = set(PREFLIGHT.ALLOWED_WATERMARKS[campaign])
    assert qa_ok == pre_ok, (
        f"watermark {campaign}: qa_check mengizinkan {sorted(qa_ok)}, "
        f"preflight mengizinkan {sorted(pre_ok)} — samakan keduanya "
        f"(sumber kebenaran: campaign-rules.md)"
    )


def test_ella_allows_clip_ship_and_others_do_not():
    """Jangkar kebijakan (campaign-rules.md §4.2/§6): hanya Ella yang
    mengizinkan watermark The Clip Ship; Mumford + Slash hanya 'none'."""
    assert QA_CHECK.CAMPAIGN_WATERMARK_OK["ella"] == {"none", "clip-ship"}
    assert PREFLIGHT.ALLOWED_WATERMARKS["ella"] == {"none", "clip-ship"}
    for campaign in ("mumford", "slash"):
        assert QA_CHECK.CAMPAIGN_WATERMARK_OK[campaign] == {"none"}
        assert PREFLIGHT.ALLOWED_WATERMARKS[campaign] == {"none"}


# --- (b) Kontrak preset D6: make_ass vs qa_check ---

def test_platform_presets_identical():
    assert MAKE_ASS.PLATFORM_PRESETS == QA_CHECK.PLATFORM_PRESETS, (
        f"PLATFORM_PRESETS berbeda:\nmake_ass: {MAKE_ASS.PLATFORM_PRESETS}\n"
        f"qa_check: {QA_CHECK.PLATFORM_PRESETS}\n"
        f"Kontrak D6: jangan ubah sepihak."
    )


def test_platform_preset_values_are_known_presets():
    """Nilai PLATFORM_PRESETS harus merujuk ke preset yang dikenal di
    kedua modul (kunci PRESETS sama; nilainya beda bentuk by design:
    make_ass = MarginV, qa_check = batas y)."""
    assert set(MAKE_ASS.PRESETS) == set(QA_CHECK.PRESETS) == {
        "shorts-only", "cross-post",
    }
    for mod_name, mod in (("make_ass", MAKE_ASS), ("qa_check", QA_CHECK)):
        for platform, preset in mod.PLATFORM_PRESETS.items():
            assert preset in mod.PRESETS, (
                f"{mod_name}: PLATFORM_PRESETS[{platform!r}] = {preset!r} "
                f"bukan preset yang dikenal ({sorted(mod.PRESETS)})"
            )


@pytest.mark.parametrize("platform", ["shorts", "tiktok", "reels", "auto"])
def test_resolve_preset_agrees_per_platform(platform):
    """Preset default (tanpa --preset eksplisit) harus sama di render
    dan di QA — kalau tidak, klip render-default FAIL palsu di QA-default
    (bug UPGRADE-PLAN §1.1.2)."""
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
    """Parse tabel skill di README.md: baris `| `skill` | X.Y.Z | ...`."""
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


def test_readme_lists_all_thirteen_skills_with_versions():
    versions = read_readme_versions()
    assert set(versions) == set(SKILL_DIRS), (
        f"README tidak mencantumkan versi untuk semua skill: "
        f"hilang {sorted(set(SKILL_DIRS) - set(versions))}"
    )


@pytest.mark.parametrize("skill_dir", SKILL_DIRS)
def test_skill_version_matches_readme(skill_dir):
    """Versi frontmatter HARUS sama dengan versi di README."""
    versions = read_readme_versions()
    front = read_frontmatter_version(skill_dir)
    assert versions.get(skill_dir) == front, (
        f"{skill_dir}: frontmatter {front} != README {versions.get(skill_dir)} "
        f"— sinkronkan keduanya di commit yang sama"
    )
