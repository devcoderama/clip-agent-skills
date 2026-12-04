#!/usr/bin/env python3
"""Smoke test untuk skill openverse-audio (clip-agent-skills v3.0.1).

Mengetes, terhadap API Openverse LIVE (tanpa API key):
  1. Query SFX: q=whoosh, license=cc0, length=shortest, page_size=5
     -> HTTP 200, result_count > 0, tiap hasil punya `url` dan `license`.
  2. Aturan filter lisensi (offline, deterministik): CC0/BY/BY-SA lolos,
     apa pun yang mengandung `nc` (non-komersial) atau `nd` (no derivatives)
     DITOLAK untuk konten monetisasi.
  3. Unduh hasil pertama -> verifikasi `file` + `ffprobe`
     (codec audio, durasi > 0).

API kadang 504: tiap request di-retry 3x (jeda 5/10/20 dtk).
Exit code: 0 = lolos; 1 = gagal (assert); 2 = network-dependent
(API down / rate limit setelah retry — BUKAN lolos, laporkan status HTTP-nya).

Pemakaian:
    python3 scripts/smoke_test.py [--out-dir DIR] [--keep]
Default out-dir: ./smoke-out (relatif terhadap cwd). Jangan hardcode
path pribadi di sini; oper path lewat argumen.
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
    """GET JSON dengan retry. Kembalikan (status, data|None, error|None)."""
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
    """True bila lisensi boleh dipakai di konten monetisasi + boleh di-trim/mix.

    Lolos: cc0, by, by-sa, pdm. Ditolak: apa pun ber-`nc` (non-komersial)
    atau ber-`nd` (no derivatives — trimming/mixing = perubahan).
    """
    lic = (license_slug or "").strip().lower()
    if not lic:
        return False
    if "nc" in lic or "nd" in lic:
        return False
    return lic in ("cc0", "by", "by-sa", "pdm")


def needs_attribution(license_slug):
    """True bila lisensi mewajibkan atribusi: semua varian BY (by, by-sa,
    by-nc, by-nd, by-nc-sa, by-nc-nd). CC0/PDM: tidak."""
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
                    help="Jangan hapus file unduhan setelah test")
    args = ap.parse_args()
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    failures, notes = [], []

    # --- 1. Query SFX live -----------------------------------------------
    q = {"q": "whoosh", "license": "cc0", "length": "shortest", "page_size": 5}
    url = BASE + "?" + urllib.parse.urlencode(q)
    print(f"[1/3] GET {url}")
    status, data, err = fetch_json(url)
    print(f"      status HTTP: {status} (error: {err})")
    if status != 200 or data is None:
        print(f"NETWORK-DEPENDENT: API tidak menjawab 200 setelah {RETRIES}x "
              f"retry (status terakhir: {status}, error: {err}). Test TIDAK lolos.")
        return 2
    rc = data.get("result_count")
    results = data.get("results") or []
    print(f"      result_count: {rc}, hasil diterima: {len(results)}")
    if not rc or rc <= 0 or not results:
        failures.append("query whoosh/cc0 mengembalikan 0 hasil")
    for r in results:
        if not r.get("url") or not r.get("license"):
            failures.append(f"hasil tanpa url/license: {r.get('id')}")
        if not is_usable_commercial(r.get("license")):
            failures.append(f"hasil berlisensi tak layak komersial: {r.get('license')}")
    first = results[0] if results else None
    if first:
        print(f"      pertama: {first.get('title')!r} oleh {first.get('creator')} "
              f"| {first.get('license')} | durasi {first.get('duration')} ms "
              f"| {first.get('source')}")

    # --- 2. Aturan filter lisensi (offline) -------------------------------
    print("[2/3] Aturan filter lisensi (offline)")
    bad = check_license_rules()
    if bad:
        failures.extend(bad)
    else:
        print("      9 kasus lisensi (cc0/by/by-sa/pdm lolos; nc/nd ditolak): OK")

    # --- 3. Unduh + verifikasi file ---------------------------------------
    if first is None:
        failures.append("tidak ada hasil pertama untuk diunduh")
    else:
        print(f"[3/3] Unduh hasil pertama: {first['url']}")
        dest = out_dir / "smoke-whoosh.mp3"
        try:
            req = urllib.request.Request(first["url"], headers=UA)
            with urllib.request.urlopen(req, timeout=60) as resp, open(dest, "wb") as f:
                f.write(resp.read())
            print(f"      tersimpan: {dest} ({dest.stat().st_size} byte)")
        except Exception as e:
            failures.append(f"unduh gagal: {e}")
            dest = None
        if dest is not None and dest.exists():
            code, out, _ = run(["file", str(dest)])
            print(f"      file: {out} (exit {code})")
            code, out, err = run(["ffprobe", "-v", "error",
                                  "-show_entries", "stream=codec_name,codec_type,sample_rate,channels",
                                  "-show_entries", "format=duration",
                                  "-of", "json", str(dest)])
            if code != 0:
                failures.append(f"ffprobe gagal: {err}")
            else:
                probe = json.loads(out)
                streams = probe.get("streams") or []
                dur = float(probe.get("format", {}).get("duration") or 0)
                print(f"      ffprobe: codec={streams[0].get('codec_name') if streams else '?'} "
                      f"type={streams[0].get('codec_type') if streams else '?'} "
                      f"durasi={dur:.3f} dtk")
                if not streams:
                    failures.append("ffprobe: tidak ada stream audio")
                elif streams[0].get("codec_type") != "audio":
                    failures.append(f"stream pertama bukan audio: {streams[0].get('codec_type')}")
                if dur <= 0:
                    failures.append(f"durasi ffprobe <= 0: {dur}")
            if not args.keep:
                dest.unlink(missing_ok=True)
                print("      file unduhan dihapus (--keep untuk menyimpan)")

    if failures:
        print("\nGAGAL:")
        for f in failures:
            print(f"  - {f}")
        return 1
    print("\nSMOKE TEST LOLOS: API 200, hasil > 0, lisensi terfilter, "
          "file terunduh + terverifikasi ffprobe.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
