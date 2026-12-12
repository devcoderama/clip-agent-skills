#!/usr/bin/env python3
"""Smoke test for the openverse-audio skill (clip-agent-skills v3.0.1).

Tests, against the LIVE Openverse API (no API key):
  1. Query SFX: q=whoosh, license=cc0, length=shortest, page_size=5
     -> HTTP 200, result_count > 0, each result has `url` and `license`.
  2. License filter rules (offline, deterministic): CC0/BY/BY-SA pass,
     anything containing `nc` (non-commercial) or `nd` (no derivatives)
     is REJECTED for monetized content.
  3. Download the first result -> verify with `file` + `ffprobe`
     (audio codec, duration > 0).

The API sometimes returns 504: each request is retried 3x (5/10/20 s pauses).
Exit code: 0 = pass; 1 = fail (assert); 2 = network-dependent
(API down / rate limit after retries — NOT a pass; report its HTTP status).

Usage:
    python3 scripts/smoke_test.py [--out-dir DIR] [--keep]
Default out-dir: ./smoke-out (relative to cwd). Do not hardcode
personal paths here; pass paths via arguments.
"""
import argparse
import json
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

BASE = "https://api.openverse.org/v1/audio/"
UA = {"User-Agent": "clip-agent-skills-smoke-test/3.0.1 (openverse-audio)"}
RETRIES = 3
BACKOFF = (5, 10, 20)


def fetch_json(url):
    """GET JSON with retries. Returns (status, data|None, error|None)."""
    last_status, last_err = None, None
    for attempt in range(RETRIES):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=30) as resp:
                return resp.status, json.load(resp), None
        except urllib.error.HTTPError as e:
            last_status, last_err = e.code, f"HTTP {e.code}"
            if e.code in (429, 500, 502, 503, 504) and attempt < RETRIES - 1:
                time.sleep(BACKOFF[attempt])
                continue
            return e.code, None, last_err
        except (urllib.error.URLError, TimeoutError) as e:
            last_err = str(e)
            if attempt < RETRIES - 1:
                time.sleep(BACKOFF[attempt])
                continue
            return None, None, last_err
    return last_status, None, last_err


def is_usable_commercial(license_slug):
    """True if the license may be used in monetized content + may be trimmed/mixed.

    Pass: cc0, by, by-sa, pdm. Rejected: anything with `nc` (non-commercial)
    or `nd` (no derivatives — trimming/mixing = modification).
    """
    lic = (license_slug or "").strip().lower()
    if not lic:
        return False
    if "nc" in lic or "nd" in lic:
        return False
    return lic in ("cc0", "by", "by-sa", "pdm")


def needs_attribution(license_slug):
    """True if the license requires attribution: all BY variants (by, by-sa,
    by-nc, by-nd, by-nc-sa, by-nc-nd). CC0/PDM: no."""
    return (license_slug or "").strip().lower().startswith("by")


def check_license_rules():
    cases = [
        ("cc0", True, False), ("by", True, True), ("by-sa", True, True),
        ("pdm", True, False), ("by-nc", False, True), ("by-nd", False, True),
        ("by-nc-sa", False, True), ("by-nc-nd", False, True), ("", False, False),
    ]
    bad = []
    for lic, want_ok, want_attr in cases:
        if is_usable_commercial(lic) != want_ok:
            bad.append(f"{lic!r}: usable={is_usable_commercial(lic)} want {want_ok}")
        if needs_attribution(lic) != want_attr:
            bad.append(f"{lic!r}: attr={needs_attribution(lic)} want {want_attr}")
    return bad


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out-dir", default="./smoke-out")
    ap.add_argument("--keep", action="store_true",
                    help="Do not delete the downloaded file after the test")
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    failures, notes = [], []

    # --- 1. Live SFX query -----------------------------------------------
    q = {"q": "whoosh", "license": "cc0", "length": "shortest", "page_size": 5}
    url = BASE + "?" + urllib.parse.urlencode(q)
    print(f"[1/3] GET {url}")
    status, data, err = fetch_json(url)
    print(f"      HTTP status: {status} (error: {err})")
    if status != 200 or data is None:
        print(f"NETWORK-DEPENDENT: API did not answer 200 after {RETRIES}x "
              f"retries (last status: {status}, error: {err}). Test did NOT pass.")
        return 2
    rc = data.get("result_count")
    results = data.get("results") or []
    print(f"      result_count: {rc}, results received: {len(results)}")
    if not rc or rc <= 0 or not results:
        failures.append("whoosh/cc0 query returned 0 results")
    for r in results:
        if not r.get("url") or not r.get("license"):
            failures.append(f"result without url/license: {r.get('id')}")
        if not is_usable_commercial(r.get("license")):
            failures.append(f"result with non-commercial-grade license: {r.get('license')}")
    first = results[0] if results else None
    if first:
        print(f"      first: {first.get('title')!r} by {first.get('creator')} "
              f"| {first.get('license')} | duration {first.get('duration')} ms "
              f"| {first.get('source')}")

    # --- 2. License filter rules (offline) -------------------------------
    print("[2/3] License filter rules (offline)")
    bad = check_license_rules()
    if bad:
        failures.extend(bad)
    else:
        print("      9 license cases (cc0/by/by-sa/pdm pass; nc/nd rejected): OK")

    # --- 3. Download + verify file ---------------------------------------
    if first is None:
        failures.append("no first result to download")
    else:
        print(f"[3/3] Downloading first result: {first['url']}")
        dest = out_dir / "smoke-whoosh.mp3"
        try:
            req = urllib.request.Request(first["url"], headers=UA)
            with urllib.request.urlopen(req, timeout=60) as resp, open(dest, "wb") as f:
                f.write(resp.read())
            print(f"      saved: {dest} ({dest.stat().st_size} bytes)")
        except Exception as e:
            failures.append(f"download failed: {e}")
            dest = None
        if dest is not None and dest.exists():
            code, out, _ = run(["file", str(dest)])
            print(f"      file: {out} (exit {code})")
            code, out, err = run(["ffprobe", "-v", "error",
                                  "-show_entries", "stream=codec_name,codec_type,sample_rate,channels",
                                  "-show_entries", "format=duration",
                                  "-of", "json", str(dest)])
            if code != 0:
                failures.append(f"ffprobe failed: {err}")
            else:
                probe = json.loads(out)
                streams = probe.get("streams") or []
                dur = float(probe.get("format", {}).get("duration") or 0)
                print(f"      ffprobe: codec={streams[0].get('codec_name') if streams else '?'} "
                      f"type={streams[0].get('codec_type') if streams else '?'} "
                      f"duration={dur:.3f} s")
                if not streams:
                    failures.append("ffprobe: no audio stream")
                elif streams[0].get("codec_type") != "audio":
                    failures.append(f"first stream is not audio: {streams[0].get('codec_type')}")
                if dur <= 0:
                    failures.append(f"ffprobe duration <= 0: {dur}")
            if not args.keep:
                dest.unlink(missing_ok=True)
                print("      downloaded file deleted (--keep to retain it)")

    if failures:
        print("\nFAILED:")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("\nSMOKE TEST PASSED: API 200, results > 0, licenses filtered, "
          "file downloaded + verified with ffprobe.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
