#!/usr/bin/env python3
"""Cek tautan eksternal (http/https) di file .md repo.

Dipakai CI job `links` (.github/workflows/ci.yml) dan test jaringan
(tests/test_links.py, marker `network`). Stdlib saja — tanpa dependensi.

Aturan:
- Hanya file .md di repo, kecuali `.git`, `node_modules`,
  `tests/fixtures/downloads/` (fixture video lokal, bukan tautan publik).
- URL dibersihkan dari tanda baca akhir markdown (`)`, `]`, `,`, `;`, `.`).
- DILEWATI (skip, bukan gagal):
  * localhost / 127.0.0.1 — layanan lokal, bukan tautan publik.
  * domain contoh (example.com/.org/.net/.invalid) dan URL placeholder
    yang mengandung `<...>`, `{...}` (mis. `watch?v=<VIDEO_ID>`).
  * ALLOWLIST di bawah — URL yang memang tidak bisa dicek mesin karena
    butuh login atau memblokir bot HEAD (bukan tautan rusak).
- GAGAL: HTTP 404/410, DNS gagal, koneksi ditolak/reset. HEAD yang 404
  dipastikan dulu dengan GET — Google Support menjawab 404 untuk HEAD
  padahal halaman hidup (GET = 200).
- PERINGATAN (bukan gagal): 401/403/429/5xx/timeout — situs memblokir
  bot atau sedang bermasalah sesaat; flaky bila dijadikan gagal.
  HEAD yang ditolak (405/501) dicoba ulang dengan GET ringan.

Penggunaan:
    python3 scripts/check_links.py [--root .] [--timeout 8] [--verbose]
Keluar 0 bila tidak ada tautan gagal; 1 bila ada.
"""

import os
import re
import sys
import urllib.error
import urllib.request

URL_RE = re.compile(r"https?://[^\s)>\]\"'`]+")

# URL yang memang tidak bisa dicek mesin (login / anti-bot), BUKAN rusak.
# Tambah entri di sini hanya bila URL terbukti tidak bisa dicek, dengan
# alasan di komentar — jangan jadikan tempat sembunyi tautan rusak.
ALLOWLIST = [
    # Login-gated: redirect ke halaman login / 403 untuk anonim.
    (re.compile(r"https://contentrewards\.com/(login|c/settings)"), "login-gated"),
    (re.compile(r"https://whop\.com/@me/settings"), "login-gated"),
    # Google Drive sering 403 untuk HEAD anonim tanpa cookie.
    (re.compile(r"https://drive\.google\.com/"), "bot-blocked (Drive)"),
]

SKIP_HOSTS = ("localhost", "127.0.0.1")
SKIP_SUFFIXES = (".example.com", ".example.org", ".example.net", ".example.invalid")
SKIP_EXACT = {"example.com", "example.org", "example.net", "example.invalid"}

EXCLUDE_DIRS = {".git", "node_modules", "__pycache__"}
EXCLUDE_PATH_PARTS = ("tests/fixtures/downloads",)

TRAILING_PUNCT = ".,;:!?`'\"*"


def clean_url(url: str) -> str:
    """Buang tanda baca akhir yang menempel dari markdown."""
    url = url.rstrip(TRAILING_PUNCT)
    # URL yang berakhiran `>` dari placeholder `<...>` sudah dipotong regex.
    return url


def _host(url: str) -> str:
    return urllib.request.urlparse(url).netloc.split(":")[0].lower()


def is_skippable(url: str) -> str | None:
    """Kembalikan alasan skip, atau None bila URL layak dicek."""
    if "<" in url or ">" in url or "{" in url or "}" in url:
        return "placeholder"
    host = _host(url)
    if host in SKIP_HOSTS or host.endswith(SKIP_HOSTS):
        return "localhost"
    if host in SKIP_EXACT or host.endswith(SKIP_SUFFIXES):
        return "domain contoh"
    for pattern, reason in ALLOWLIST:
        if pattern.search(url):
            return f"allowlist: {reason}"
    return None


def extract_urls(text: str) -> list[str]:
    """Ambil URL http(s) unik dari teks markdown, sudah dibersihkan."""
    seen: list[str] = []
    for raw in URL_RE.findall(text):
        url = clean_url(raw)
        if url and url not in seen:
            seen.append(url)
    return seen


def check_url(url: str, timeout: float = 8.0) -> tuple[str, str]:
    """Cek satu URL. Kembalikan (status, detail); status ok/fail/skip.

    HEAD dulu (ringan); bila HEAD ditolak atau 404, coba GET — sebagian
    situs (mis. Google Support) menjawab 404 untuk HEAD padahal halaman
    hidup (GET browser = 200). Gagal hanya bila GET juga 404/410.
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
                # GET penuh bisa besar; baca 1 byte saja lalu tutup.
                if method == "GET":
                    resp.read(1)
                return "ok", f"HTTP {resp.status} ({method})"
        except urllib.error.HTTPError as e:
            if e.code in (404, 410) and method == "HEAD":
                continue  # pastikan dengan GET sebelum menyatakan rusak
            if e.code in (404, 410):
                return "fail", f"HTTP {e.code}"
            if e.code in (401, 403, 429) or e.code >= 500:
                return "skip", f"HTTP {e.code} (tidak bisa dipastikan)"
            if e.code in (405, 501) and method == "HEAD":
                continue  # coba GET
            return "skip", f"HTTP {e.code}"
        except urllib.error.URLError as e:
            reason = str(getattr(e, "reason", e))
            low = reason.lower()
            if ("timed out" in low or "timeout" in low
                    or "remote end closed connection" in low
                    or "connection reset" in low
                    or "connection aborted" in low):
                # Situs menutup koneksi / masalah jaringan sesaat — flaky,
                # bukan bukti tautan rusak (mis. openverse.org kadang 403,
                # kadang menutup koneksi karena anti-bot).
                return "skip", f"masalah jaringan sesaat ({reason})"
            return "fail", f"tidak bisa dijangkau: {reason}"
        except (TimeoutError, OSError) as e:
            low = str(e).lower()
            if ("remote end closed connection" in low
                    or "connection reset" in low
                    or "connection aborted" in low):
                # Sama seperti di atas (URLError): RemoteDisconnected bisa
                # muncul tanpa dibungkus URLError — masalah jaringan sesaat.
                return "skip", f"masalah jaringan sesaat ({e})"
            return "fail", f"tidak bisa dijangkau: {e}"
        except (UnicodeError, ValueError) as e:
            # URL malformed (mis. host berisi '...' -> label IDNA kosong,
            # atau skema tak dikenal) — jangan jatuhkan seluruh pengecekan;
            # laporkan sebagai FAIL per-URL agar penulis memperbaikinya.
            return "fail", f"URL tidak valid: {e}"
    return "skip", "HEAD/GET ditolak"


def collect_md_files(root: str) -> list[str]:
    """Semua .md di root kecuali direktori yang dikecualikan."""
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
    """Cek semua URL di semua .md. Kembalikan ringkasan + daftar gagal."""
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
            print(f"argumen tidak dikenal: {args[i]}", file=sys.stderr)
            return 2
    root = os.path.abspath(root)
    result = check_root(root, timeout=timeout, verbose=verbose)
    print(f"\n{result['checked']} tautan diperiksa: {result['ok']} OK, "
          f"{len(result['skipped'])} dilewati, {len(result['failed'])} gagal")
    return 1 if result["failed"] else 0


if __name__ == "__main__":
    sys.exit(main())
