"""Lightweight skill-trigger eval (UPGRADE-PLAN G13 / docs/EVAL.md §1).

Each SKILL.md frontmatter `description` MUST contain its core trigger
keywords — the same keywords as the docs/EVAL.md §1 table. This is a
lightweight AUTOMATED test (substring, case-insensitive): it locks in
that the description still names its core triggers after edits. It does
NOT judge semantic trigger quality — that is the manual eval work in
docs/EVAL.md §3 (5-10 test prompts per skill + description verification).

One eval finding is recorded here as xfail (NOT loosened):
`youtube-clipping` does not name the `moments.json` output in its
description (docs/EVAL.md §1, note *). Strict xfail test: if the
description is fixed later, that test XPASSes and the suite fails —
forcing a test update.
"""

import pytest
import yaml

from conftest import REPO_ROOT

# Core trigger keywords per skill — a COPY of the docs/EVAL.md §1 table.
# Change here ONLY together with that table + the manual verification in
# docs/EVAL.md §3. Do not delete keywords to make the test green.
# Each entry is a tuple of language alternatives (Indonesian, English):
# the description passes if ANY alternative is present, so the test stays
# valid before, during, and after SKILL.md descriptions are translated.
TRIGGER_KEYWORDS = {
    "clip-production": [
        ("klip vertikal", "vertical clip"), "download",
        ("transkripsi", "transcription"),
        ("caption ASS", "ASS karaoke caption", "ASS caption"),
        "render", ("paket upload", "upload package"),
    ],
    "editing-advanced": [
        ("editing lanjutan", "advanced editing"), "kinetic typography",
        ("SFX transisi", "transition SFX"),
        "storytelling 3D",
    ],
    "youtube-clipping": [
        ("momen viral", "viral moment"), "heatmap",
        ("rubrik skor", "scoring rubric", "score rubric"),
        # "moments.json" is deliberately NOT in this list — see
        # test_youtube_clipping_names_moments_json (xfail) below.
    ],
    "remotion-shorts": [
        "Remotion", "TTS", ("Shorts narasi", "narrated Shorts",
                            "narration Shorts", "narrated"), "karaoke",
    ],
    "fyp-strategy": [
        "hook library", "retention", "metadata",
        ("eksperimen posting", "posting experiment"),
    ],
    "clip-qa-gate": [
        "QA", "qa_check.py", "safe zone", ("rubrik 0-5", "0-5 rubric"),
    ],
    "clip-performance-loop": [
        ("metrik", "metrics"), ("analisis mingguan", "weekly analysis",
                                "weekly review"), "retention",
        ("lakukan lagi / hentikan / uji", "repeat / stop / test",
         "do again / stop / test"),
    ],
    "whop-clip-ship": [
        "Whop", "Content Rewards", "campaign", "submit",
        ("dibayar per 1.000 views", "paid per 1,000 views",
         "paid per 1000 views", "paid per 1.000 views"),
    ],
    "ffmpeg-cut-export": [
        "FFmpeg", "cut", "export", "loudnorm", "ffprobe",
    ],
    "hyperframes-graphics": [
        "HyperFrames", "Motion graphics",
        ("judul animasi", "animated title"), "lower third",
    ],
    "openverse-audio": [
        "Openverse", ("audio berlisensi terbuka", "openly licensed audio",
                      "open-licensed audio"), "SFX",
        ("musik latar", "background music"),
    ],
    "whisper-subtitles": [
        "faster-whisper", ("transkripsi", "transcription"), "subtitle",
        "words.json",
    ],
    "yt-dlp-download": [
        "yt-dlp", "Download", ("sumber", "source"),
        ("referensi", "reference"),
    ],
    "multi-speaker-tracker": [
        "multi-speaker", "face tracking", "podcast", "split", "SFX",
    ],
    "konten-com": [
        "konten.com", "clipper", "Rupiah", "campaign", "submit",
        ("dibayar Rupiah per 1.000 views", "paid in Rupiah per 1,000 views",
         "paid Rupiah per 1,000 views", "paid in Rupiah per 1.000 views"),
    ],
}

SKILL_DIRS = sorted(p.name for p in (REPO_ROOT / "skills").iterdir() if p.is_dir())


def read_description(skill_dir):
    path = REPO_ROOT / "skills" / skill_dir / "SKILL.md"
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines and lines[0].strip() == "---", f"{skill_dir}: line 1 must be '---'"
    end = next(i for i in range(1, min(len(lines), 30)) if lines[i].strip() == "---")
    data = yaml.safe_load("\n".join(lines[1:end]))
    return str(data["description"])


def test_all_fifteen_skills_have_trigger_keywords():
    assert set(TRIGGER_KEYWORDS) == set(SKILL_DIRS), (
        f"keyword list does not match skill folders: "
        f"{sorted(set(TRIGGER_KEYWORDS) ^ set(SKILL_DIRS))}"
    )


@pytest.mark.parametrize("skill_dir", SKILL_DIRS)
def test_description_contains_trigger_keywords(skill_dir):
    """The description must contain its core trigger keywords (EVAL.md §1)."""
    desc = read_description(skill_dir).lower()

    def present(keyword):
        alternatives = (keyword,) if isinstance(keyword, str) else keyword
        return any(a.lower() in desc for a in alternatives)

    missing = [k for k in TRIGGER_KEYWORDS[skill_dir] if not present(k)]
    assert not missing, (
        f"{skill_dir}: description lacks trigger keywords: "
        f"{missing}\nDescription: {desc}"
    )


@pytest.mark.parametrize("skill_dir", SKILL_DIRS)
def test_description_is_not_empty_trigger_bait(skill_dir):
    """The description is not just a keyword list: at least 80 characters."""
    desc = read_description(skill_dir)
    assert len(desc) >= 80, (
        f"{skill_dir}: description too short ({len(desc)} characters) — "
        f"the description must explain when the skill is used, not just keywords"
    )


@pytest.mark.xfail(
    strict=True,
    reason="EVAL FINDING (docs/EVAL.md §1 *): the youtube-clipping "
           "description does not name the 'moments.json' output. If the "
           "description is fixed, this test XPASSes (strict) and MUST be "
           "moved into the main keyword list above.",
)
def test_youtube_clipping_names_moments_json():
    """The youtube-clipping description must name its output artifact."""
    desc = read_description("youtube-clipping")
    assert "moments.json" in desc, (
        "the youtube-clipping description does not name 'moments.json' — "
        "a prompt like 'Buatkan moments.json dari stream semalam' is only "
        "caught via the words 'kandidat klip', not the artifact name"
    )
