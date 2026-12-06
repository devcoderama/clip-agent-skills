"""Eval ringan pemicu skill (UPGRADE-PLAN G13 / docs/EVAL.md §1).

Tiap frontmatter `description` di SKILL.md HARUS mengandung kata kunci
pemicu intinya — kata kunci yang sama dengan tabel docs/EVAL.md §1.
Ini uji OTOMATIS ringan (substring, case-insensitive): ia mengunci bahwa
deskripsi masih menyebut pemicu intinya setelah edit. Ia TIDAK menilai
kualitas pemicu semantik — itu kerja eval manual di docs/EVAL.md §3
(5-10 prompt uji per skill + verifikasi deskripsi).

Satu temuan eval tercatat di sini sebagai xfail (BUKAN dilonggarkan):
`youtube-clipping` tidak menyebut output `moments.json` di deskripsinya
(docs/EVAL.md §1, catatan *). Test xfail strict: bila deskripsi
diperbaiki nanti, test itu XPASS dan suite gagal — memaksa pembaruan test.
"""

import pytest
import yaml

from conftest import REPO_ROOT

# Kata kunci pemicu inti per skill — SALINAN tabel docs/EVAL.md §1.
# Ubah di sini HANYA bersamaan dengan perubahan tabel itu + verifikasi
# manual docs/EVAL.md §3. Jangan hapus kata kunci supaya test hijau.
TRIGGER_KEYWORDS = {
    "clip-production": [
        "klip vertikal", "download", "transkripsi", "caption ASS",
        "render", "paket upload",
    ],
    "editing-advanced": [
        "editing lanjutan", "kinetic typography", "SFX transisi",
        "storytelling 3D",
    ],
    "youtube-clipping": [
        "momen viral", "heatmap", "rubrik skor",
        # "moments.json" sengaja TIDAK di daftar ini — lihat
        # test_youtube_clipping_names_moments_json (xfail) di bawah.
    ],
    "remotion-shorts": [
        "Remotion", "TTS", "Shorts narasi", "karaoke",
    ],
    "fyp-strategy": [
        "hook library", "retention", "metadata", "eksperimen posting",
    ],
    "clip-qa-gate": [
        "QA", "qa_check.py", "safe zone", "rubrik 0-5",
    ],
    "clip-performance-loop": [
        "metrik", "analisis mingguan", "retention",
        "lakukan lagi / hentikan / uji",
    ],
    "whop-clip-ship": [
        "Whop", "Content Rewards", "campaign", "submit",
        "dibayar per 1.000 views",
    ],
    "ffmpeg-cut-export": [
        "FFmpeg", "cut", "export", "loudnorm", "ffprobe",
    ],
    "hyperframes-graphics": [
        "HyperFrames", "Motion graphics", "judul animasi", "lower third",
    ],
    "openverse-audio": [
        "Openverse", "audio berlisensi terbuka", "SFX", "musik latar",
    ],
    "whisper-subtitles": [
        "faster-whisper", "transkripsi", "subtitle", "words.json",
    ],
    "yt-dlp-download": [
        "yt-dlp", "Download", "sumber", "referensi",
    ],
    "multi-speaker-tracker": [
        "multi-speaker", "face tracking", "podcast", "split", "SFX",
    ],
    "konten-com": [
        "konten.com", "clipper", "Rupiah", "campaign", "submit",
        "dibayar Rupiah per 1.000 views",
    ],
}

SKILL_DIRS = sorted(p.name for p in (REPO_ROOT / "skills").iterdir() if p.is_dir())


def read_description(skill_dir):
    path = REPO_ROOT / "skills" / skill_dir / "SKILL.md"
    lines = path.read_text(encoding="utf-8").splitlines()
    assert lines and lines[0].strip() == "---", f"{skill_dir}: baris 1 harus '---'"
    end = next(i for i in range(1, min(len(lines), 30)) if lines[i].strip() == "---")
    data = yaml.safe_load("\n".join(lines[1:end]))
    return str(data["description"])


def test_all_fifteen_skills_have_trigger_keywords():
    assert set(TRIGGER_KEYWORDS) == set(SKILL_DIRS), (
        f"daftar kata kunci tidak sama dengan folder skill: "
        f"{sorted(set(TRIGGER_KEYWORDS) ^ set(SKILL_DIRS))}"
    )


@pytest.mark.parametrize("skill_dir", SKILL_DIRS)
def test_description_contains_trigger_keywords(skill_dir):
    """Deskripsi harus mengandung kata kunci pemicu intinya (EVAL.md §1)."""
    desc = read_description(skill_dir)
    missing = [k for k in TRIGGER_KEYWORDS[skill_dir]
               if k.lower() not in desc.lower()]
    assert not missing, (
        f"{skill_dir}: description tidak mengandung kata kunci pemicu: "
        f"{missing}\nDeskripsi: {desc}"
    )


@pytest.mark.parametrize("skill_dir", SKILL_DIRS)
def test_description_is_not_empty_trigger_bait(skill_dir):
    """Deskripsi bukan sekadar daftar kata kunci: minimal 80 karakter."""
    desc = read_description(skill_dir)
    assert len(desc) >= 80, (
        f"{skill_dir}: description terlalu pendek ({len(desc)} karakter) — "
        f"deskripsi harus menjelaskan kapan skill dipakai, bukan hanya kata kunci"
    )


@pytest.mark.xfail(
    strict=True,
    reason="TEMUAN EVAL (docs/EVAL.md §1 *): description youtube-clipping "
           "tidak menyebut output 'moments.json'. Bila deskripsi diperbaiki, "
           "test ini XPASS (strict) dan WAJIB dipindahkan ke daftar kata "
           "kunci utama di atas.",
)
def test_youtube_clipping_names_moments_json():
    """Deskripsi youtube-clipping harus menamai artefak outputnya."""
    desc = read_description("youtube-clipping")
    assert "moments.json" in desc, (
        "description youtube-clipping tidak menyebut 'moments.json' — "
        "prompt 'Buatkan moments.json dari stream semalam' hanya tertangkap "
        "lewat kata 'kandidat klip', bukan nama artefaknya"
    )
