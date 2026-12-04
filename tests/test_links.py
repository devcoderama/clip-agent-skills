"""Cek tautan eksternal di file .md repo.

- Uji unit checker (tanpa jaringan): ekstraksi URL, aturan skip/allowlist.
- Uji live (marker `network`, TIDAK jalan di run default): HEAD/GET semua
  URL http(s) di .md via scripts/check_links.py. Gagal hanya bila ada
  tautan benar-benar rusak (404/410/DNS); 403/429/5xx/timeout hanya
  peringatan — lihat scripts/check_links.py untuk alasannya.
"""

import pytest
from pathlib import Path

from conftest import REPO_ROOT, load_script

check_links = load_script("scripts/check_links.py")


# --- Unit test checker (tanpa jaringan) -------------------------------------

def test_extract_urls_cleans_markdown_punctuation():
    text = "Lihat [panduan](https://example.com/panduan), dan https://example.org/a."
    urls = check_links.extract_urls(text)
    assert "https://example.com/panduan" in urls
    assert "https://example.org/a" in urls  # titik akhir dibuang
    assert len(urls) == len(set(urls))  # unik


def test_skippable_localhost_and_examples():
    assert check_links.is_skippable("http://localhost:5173/contoh") == "localhost"
    assert check_links.is_skippable("http://127.0.0.1:1336/uji") == "localhost"
    assert check_links.is_skippable("https://example.com/a") == "domain contoh"


def test_skippable_placeholders():
    assert check_links.is_skippable("https://www.youtube.com/watch?v=<VIDEO_ID>") == "placeholder"
    assert check_links.is_skippable("https://api.contoh.com/{id}/detail") == "placeholder"
    # URL Google Video di yt-dlp-download/SKILL.md — pola dengan <...> di-skip.
    assert check_links.is_skippable("https://rr<...>.googlevideo.com/<...>") == "placeholder"


def test_malformed_url_does_not_crash_checker(monkeypatch):
    """URL dengan host tak valid tidak boleh menjatuhkan seluruh pengecekan.

    Regresi: CI v3.0.1 PR #3 — check_links.py crash UnicodeError (IDNA,
    'label empty or too long') pada https://rr...googlevideo.com/ karena
    '...' membuat label host kosong. Harus jadi FAIL per-URL, bukan crash.
    """
    import urllib.request

    def _boom(req, timeout=None):
        raise UnicodeError("label empty or too long")

    monkeypatch.setattr(urllib.request, "urlopen", _boom)
    status, detail = check_links.check_url("https://rr...googlevideo.com/")
    assert status == "fail"
    assert "tidak valid" in detail


def test_remote_closed_connection_is_skipped_not_failed(monkeypatch):
    """Server menutup koneksi (flaky) harus jadi SKIP, bukan FAIL.

    Regresi: CI v3.0.1 PR #3 — check_links gagal pada https://openverse.org
    dengan 'Remote end closed connection without response'. Situsnya hidup
    (kadang membalas 403 anti-bot, kadang menutup koneksi) — itu masalah
    jaringan sesaat, bukan tautan rusak.
    """
    import urllib.error
    import urllib.request

    def _boom(req, timeout=None):
        raise urllib.error.URLError("Remote end closed connection without response")

    monkeypatch.setattr(urllib.request, "urlopen", _boom)
    status, detail = check_links.check_url("https://openverse.org")
    assert status == "skip"
    assert "sesaat" in detail


def test_remote_closed_connection_as_oserror_is_skipped(monkeypatch):
    """RemoteDisconnected yang muncul sebagai OSError juga harus SKIP.

    Regresi lanjutan: medium.com di docs/RESEARCH-2026-12.md gagal dengan
    pesan yang sama, tapi lewat cabang (TimeoutError, OSError) — bukan
    URLError — karena RemoteDisconnected adalah ConnectionResetError.
    """
    import http.client
    import urllib.request

    def _boom(req, timeout=None):
        raise http.client.RemoteDisconnected("Remote end closed connection without response")

    monkeypatch.setattr(urllib.request, "urlopen", _boom)
    status, detail = check_links.check_url("https://medium.com/postbuzz/test")
    assert status == "skip"
    assert "sesaat" in detail


def test_allowlisted_login_gated_urls_are_skipped():
    assert check_links.is_skippable("https://contentrewards.com/login") is not None
    assert check_links.is_skippable("https://whop.com/@me/settings/external-accounts/") is not None
    assert check_links.is_skippable("https://drive.google.com/drive/folders/abc") is not None


def test_real_public_url_is_checkable():
    assert check_links.is_skippable("https://opensource.org/licenses/MIT") is None
    assert check_links.is_skippable("https://support.google.com/youtube/answer/15424877") is None


def test_collect_md_files_excludes_node_modules():
    files = check_links.collect_md_files(str(REPO_ROOT))
    rels = [str(Path(p).relative_to(REPO_ROOT)) for p in files]
    assert rels, "tidak ada file .md ditemukan"
    assert not any("node_modules" in r for r in rels)
    assert any(r == "README.md" for r in rels)
    assert any(r.startswith("skills/") for r in rels)


# --- Uji live (butuh jaringan) ----------------------------------------------

@pytest.mark.network
def test_all_external_links_reachable():
    result = check_links.check_root(str(REPO_ROOT), timeout=8.0)
    assert not result["failed"], (
        "tautan eksternal rusak:\n" +
        "\n".join(f"  {rel}: {url} [{detail}]"
                  for rel, url, detail in result["failed"])
    )


@pytest.mark.network
def test_link_checker_cli_exits_zero():
    import subprocess
    import sys

    from conftest import script_env

    proc = subprocess.run(
        [sys.executable, str(REPO_ROOT / "scripts" / "check_links.py"),
         "--root", str(REPO_ROOT)],
        capture_output=True, text=True, timeout=300, env=script_env(),
    )
    assert proc.returncode == 0, f"{proc.stdout}\n{proc.stderr}"
