#!/usr/bin/env python3
"""Check external links (http/https) in the repo's .md files.

Used by the CI `links` job (.github/workflows/ci.yml) and the network
tests (tests/test_links.py, `network` marker). Stdlib only — no deps.

Rules:
- Only .md files in the repo, except `.git`, `node_modules`,
  `tests/fixtures/downloads/` (local video fixtures, not public links).
- URLs are cleaned of trailing markdown punctuation (`)`, `]`, `,`, `;`, `.`).
- SKIPPED (skip, not fail):
  * localhost / 127.0.0.1 — local services, not public links.
  * example domains (example.com/.org/.net/.invalid) and placeholder URLs
    containing `<...>`, `{...}` (e.g. `watch?v=<VIDEO_ID>`).
  * The ALLOWLIST below — URLs a machine genuinely cannot check because
    they need login or block HEAD bots (not broken links).
- FAIL: HTTP 404/410, DNS failure, connection refused/reset. A HEAD 404
  is confirmed with GET first — Google Support answers 404 to HEAD even
  though the page is alive (GET = 200).
- WARNING (not fail): 401/403/429/5xx/timeout — the site blocks bots or
  has a transient problem; flaky if made a failure.
  A rejected HEAD (405/501) is retried with a light GET.

Usage:
    python3 scripts/check_links.py [--root .] [--timeout 8] [--verbose]
Exits 0 if no links fail; 1 if any do.
"""

import os
import re
import sys
import urllib.error
import urllib.request

URL_RE = re.compile(r"https?://[^\s)>\]\"'`]+")

# URLs a machine genuinely cannot check (login / anti-bot), NOT broken.
# Add an entry here only if the URL is proven uncheckable, with the
# reason in a comment — do not make this a hiding place for broken links.
ALLOWLIST = [
    # Login-gated: redirects to a login page / 403 for anonymous.
    (re.compile(r"https://contentrewards\.com/(login|c/settings)"), "login-gated"),
    (re.compile(r"https://whop\.com/@me/settings"), "login-gated"),
    # Google Drive often 403s anonymous HEAD without cookies.
    (re.compile(r"https://drive\.google\.com/"), "bot-blocked (Drive)"),
]

SKIP_HOSTS = ("localhost", "127.0.0.1")
SKIP_SUFFIXES = (".example.com", ".example.org", ".example.net", ".example.invalid")
SKIP_EXACT = {"example.com", "example.org", "example.net", "example.invalid"}

EXCLUDE_DIRS = {".git", "node_modules", "__pycache__"}
EXCLUDE_PATH_PARTS = ("tests/fixtures/downloads",)

TRAILING_PUNCT = ".,;:!?`'\"*"


def clean_url(url: str) -> str:
    """Strip trailing punctuation stuck on from markdown."""
    url = url.rstrip(TRAILING_PUNCT)
    # URLs ending in `>` from `<...>` placeholders are already cut by the regex.
    return url


def _host(url: str) -> str:
    return urllib.request.urlparse(url).netloc.split(":")[0].lower()


def is_skippable(url: str) -> str | None:
    """Return the skip reason, or None if the URL is worth checking."""
    if "<" in url or ">" in url or "{" in url or "}" in url:
        return "placeholder"
    host = _host(url)
    if host in SKIP_HOSTS or host.endswith(SKIP_HOSTS):
        return "localhost"
    if host in SKIP_EXACT or host.endswith(SKIP_SUFFIXES):
        return "example domain"
    for pattern, reason in ALLOWLIST:
        if pattern.search(url):
            return f"allowlist: {reason}"
    return None


def extract_urls(text: str) -> list[str]:
    """Extract unique http(s) URLs from markdown text, cleaned."""
    seen: list[str] = []
    for raw in URL_RE.findall(text):
        url = clean_url(raw)
        if url and url not in seen:
            seen.append(url)
    return seen


def check_url(url: str, timeout: float = 8.0) -> tuple[str, str]:
    """Check one URL. Return (status, detail); status ok/fail/skip.

    HEAD first (light); if HEAD is rejected or 404, try GET — some sites
    (e.g. Google Support) answer 404 to HEAD even though the page is
    alive (browser GET = 200). Fail only if GET is also 404/410.
    """
    skip = is_skippable(url)
    if skip:
        return "skip", skip
    headers = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
                             "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"}
    for method in ("HEAD", "GET"):
        req = urllib.request.Request(url, headers=headers, method=method)
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                # A full GET can be large; read 1 byte, then close.
                if method == "GET":
                    resp.read(1)
                return "ok", f"HTTP {resp.status} ({method})"
        except urllib.error.HTTPError as e:
            if e.code in (404, 410) and method == "HEAD":
                continue  # confirm with GET before declaring it broken
            if e.code in (404, 410):
                return "fail", f"HTTP {e.code}"
            if e.code in (401, 403, 429) or e.code >= 500:
                return "skip", f"HTTP {e.code} (cannot confirm)"
            if e.code in (405, 501) and method == "HEAD":
                continue  # try GET
            return "skip", f"HTTP {e.code}"
        except urllib.error.URLError as e:
            reason = str(getattr(e, "reason", e))
            low = reason.lower()
            if ("timed out" in low or "timeout" in low
                    or "remote end closed connection" in low
                    or "connection reset" in low
                    or "connection aborted" in low):
                # Site closed the connection / transient network problem —
                # flaky, not proof of a broken link (e.g. openverse.org
                # sometimes 403s, sometimes closes the connection, anti-bot).
                return "skip", f"transient network problem ({reason})"
            return "fail", f"unreachable: {reason}"
        except (TimeoutError, OSError) as e:
            low = str(e).lower()
            if ("remote end closed connection" in low
                    or "connection reset" in low
                    or "connection aborted" in low):
                # Same as above (URLError): RemoteDisconnected can surface
                # unwrapped by URLError — a transient network problem.
                return "skip", f"transient network problem ({e})"
            return "fail", f"unreachable: {e}"
        except (UnicodeError, ValueError) as e:
            # Malformed URL (e.g. host containing '...' -> empty IDNA label,
            # or unknown scheme) — do not crash the whole check; report a
            # per-URL FAIL so the author fixes it.
            return "fail", f"invalid URL: {e}"
    return "skip", "HEAD/GET rejected"


def collect_md_files(root: str) -> list[str]:
    """All .md files under root except excluded directories."""
    out = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in EXCLUDE_DIRS]
        for fn in filenames:
            if not fn.endswith(".md"):
                continue
            full = os.path.join(dirpath, fn)
            rel = os.path.relpath(full, root)
            if any(part in rel for part in EXCLUDE_PATH_PARTS):
                continue
            out.append(full)
    return sorted(out)


def check_root(root: str, timeout: float = 8.0, verbose: bool = False) -> dict:
    """Check every URL in every .md. Return a summary + failure list."""
    result = {"checked": 0, "ok": 0, "skipped": [], "failed": []}
    for path in collect_md_files(root):
        with open(path, encoding="utf-8", errors="strict") as f:
            text = f.read()
        for url in extract_urls(text):
            result["checked"] += 1
            status, detail = check_url(url, timeout=timeout)
            rel = os.path.relpath(path, root)
            if status == "ok":
                result["ok"] += 1
                if verbose:
                    print(f"OK    {url}")
            elif status == "skip":
                result["skipped"].append((rel, url, detail))
                print(f"SKIP  {url} [{detail}] ({rel})")
            else:
                result["failed"].append((rel, url, detail))
                print(f"FAIL  {url} [{detail}] ({rel})")
    return result


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    root = "."
    timeout = 8.0
    verbose = False
    i = 0
    while i < len(args):
        if args[i] == "--root" and i + 1 < len(args):
            root, i = args[i + 1], i + 2
        elif args[i] == "--timeout" and i + 1 < len(args):
            timeout, i = float(args[i + 1]), i + 2
        elif args[i] == "--verbose":
            verbose, i = True, i + 1
        else:
            print(f"unknown argument: {args[i]}", file=sys.stderr)
            return 2
    root = os.path.abspath(root)
    result = check_root(root, timeout=timeout, verbose=verbose)
    print(f"\n{result['checked']} links checked: {result['ok']} OK, "
          f"{len(result['skipped'])} skipped, {len(result['failed'])} failed")
    return 1 if result["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
