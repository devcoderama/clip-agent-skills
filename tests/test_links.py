"""Check external links in the repo's .md files.

- Checker unit tests (no network): URL extraction, skip/allowlist rules.
- Live test (`network` marker, does NOT run by default): HEAD/GET every
  http(s) URL in .md files via scripts/check_links.py. Fails only if a
  link is truly broken (404/410/DNS); 403/429/5xx/timeout are only
  warnings — see scripts/check_links.py for why.
"""

import pytest
from pathlib import Path

from conftest import REPO_ROOT, load_script

check_links = load_script("scripts/check_links.py")


# --- Checker unit tests (no network) ----------------------------------------

def test_extract_urls_cleans_markdown_punctuation():
    text = "See [guide](https://example.com/panduan), and https://example.org/a."
    urls = check_links.extract_urls(text)
    assert "https://example.com/panduan" in urls
    assert "https://example.org/a" in urls  # trailing period stripped
    assert len(urls) == len(set(urls))  # unique


def test_skippable_localhost_and_examples():
    assert check_links.is_skippable("http://localhost:5173/contoh") == "localhost"
    assert check_links.is_skippable("http://127.0.0.1:1336/uji") == "localhost"
    assert check_links.is_skippable("https://example.com/a") == "example domain"


def test_skippable_placeholders():
    assert check_links.is_skippable("https://www.youtube.com/watch?v=<VIDEO_ID>") == "placeholder"
    assert check_links.is_skippable("https://api.contoh.com/{id}/detail") == "placeholder"
    # Google Video URL in yt-dlp-download/SKILL.md — <...> pattern is skipped.
    assert check_links.is_skippable("https://rr<...>.googlevideo.com/<...>") == "placeholder"


def test_malformed_url_does_not_crash_checker(monkeypatch):
    """A URL with an invalid host must not crash the whole check.

    Regression: CI v3.0.1 PR #3 — check_links.py crashed with UnicodeError
    (IDNA, 'label empty or too long') on https://rr...googlevideo.com/
    because '...' makes an empty host label. Must be a per-URL FAIL,
    not a crash.
    """
    import urllib.request

    def _boom(req, timeout=None):
        raise UnicodeError("label empty or too long")

    monkeypatch.setattr(urllib.request, "urlopen", _boom)
    status, detail = check_links.check_url("https://rr...googlevideo.com/")
    assert status == "fail"
    assert "invalid" in detail


def test_remote_closed_connection_is_skipped_not_failed(monkeypatch):
    """A server closing the connection (flaky) must be SKIP, not FAIL.

    Regression: CI v3.0.1 PR #3 — check_links failed on
    https://openverse.org with 'Remote end closed connection without
    response'. The site is alive (sometimes replies 403 anti-bot,
    sometimes closes the connection) — a transient network problem,
    not a broken link.
    """
    import urllib.error
    import urllib.request

    def _boom(req, timeout=None):
        raise urllib.error.URLError("Remote end closed connection without response")

    monkeypatch.setattr(urllib.request, "urlopen", _boom)
    status, detail = check_links.check_url("https://openverse.org")
    assert status == "skip"
    assert "transient" in detail


def test_remote_closed_connection_as_oserror_is_skipped(monkeypatch):
    """RemoteDisconnected surfacing as OSError must also SKIP.

    Follow-up regression: medium.com in docs/RESEARCH-2026-12.md failed
    with the same message, but via the (TimeoutError, OSError) branch —
    not URLError — because RemoteDisconnected is a ConnectionResetError.
    """
    import http.client
    import urllib.request

    def _boom(req, timeout=None):
        raise http.client.RemoteDisconnected("Remote end closed connection without response")

    monkeypatch.setattr(urllib.request, "urlopen", _boom)
    status, detail = check_links.check_url("https://medium.com/postbuzz/test")
    assert status == "skip"
    assert "transient" in detail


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
    assert rels, "no .md files found"
    assert not any("node_modules" in r for r in rels)
    assert any(r == "README.md" for r in rels)
    assert any(r.startswith("skills/") for r in rels)


# --- Live test (needs network) ----------------------------------------------

@pytest.mark.network
def test_all_external_links_reachable():
    result = check_links.check_root(str(REPO_ROOT), timeout=8.0)
    assert not result["failed"], (
        "broken external links:\n" +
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
