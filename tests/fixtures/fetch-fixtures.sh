#!/usr/bin/env bash
# fetch-fixtures.sh — download test fixtures from manifest.yaml + verify.
#
#   ./fetch-fixtures.sh [--only ID]... [--force] [--verify-only]
#
# - Idempotent: existing files with matching sha256 are skipped; partial
#   files (size < expected) resume with curl -C -; corrupt files
#   (size >= expected but wrong sha) are deleted and re-downloaded.
# - Every file is verified: size + sha256 + ffprobe (duration ±2s,
#   exact resolution, fps ±0.05, exact video/audio codecs).
# - local_only fixtures are NOT downloaded — their local file is checked
#   (exists + sha256 + ffprobe) from local_path in the manifest.
# - The A1 subtitle (TimedText .srt) is downloaded too + sha256-verified.
# - Do NOT run in parallel with itself / renders / Whisper:
#   VM RAM is tight. One at a time, in manifest order.
# - Exit 0 if all requested fixtures are OK, 1 if any FAIL.
# - --verify-only: check only, no downloading (used by verify-fixtures.sh).
#
# Requires: curl, sha256sum, ffprobe, python3 + PyYAML.
set -euo pipefail
cd "$(dirname "$0")"

python3 - "$@" <<'PYEOF'
import hashlib
import json
import os
import subprocess
import sys

try:
    import yaml
except ImportError:
    print("FAIL: PyYAML missing (python3 -c 'import yaml').", file=sys.stderr)
    sys.exit(1)

MANIFEST = "manifest.yaml"
DOWNLOADS = "downloads"
DUR_TOL = 2.0      # seconds
FPS_TOL = 0.05

only = set()
force = False
verify_only = False
args = sys.argv[1:]
i = 0
while i < len(args):
    a = args[i]
    if a == "--only":
        i += 1
        only.add(args[i])
    elif a.startswith("--only="):
        only.add(a.split("=", 1)[1])
    elif a == "--force":
        force = True
    elif a == "--verify-only":
        verify_only = True
    else:
        print(f"FAIL: unknown argument: {a}", file=sys.stderr)
        print("Usage: fetch-fixtures.sh [--only ID]... [--force] [--verify-only]",
              file=sys.stderr)
        sys.exit(2)
    i += 1


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ffprobe(path):
    cmd = ["ffprobe", "-v", "error",
           "-show_entries", "format=duration,size",
           "-show_entries", "stream=codec_type,codec_name,width,height,r_frame_rate",
           "-of", "json", path]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        return None, r.stderr.strip()
    try:
        return json.loads(r.stdout), ""
    except json.JSONDecodeError as e:
        return None, f"ffprobe JSON corrupt: {e}"


def check_media(path, fx, label):
    """Check sha256 + size + ffprobe against the manifest. Return True if OK."""
    ok = True
    if not os.path.exists(path):
        print(f"  [{label}] FAIL: file missing: {path}")
        return False
    size = os.path.getsize(path)
    if size != fx["size_bytes"]:
        print(f"  [{label}] FAIL: size {size} != manifest {fx['size_bytes']}")
        ok = False
    digest = sha256_file(path)
    if digest != fx["sha256"]:
        print(f"  [{label}] FAIL: sha256 {digest} != manifest {fx['sha256']}")
        ok = False
    info, err = ffprobe(path)
    if info is None:
        print(f"  [{label}] FAIL: ffprobe failed: {err}")
        return False
    dur = float(info["format"].get("duration", 0))
    if abs(dur - fx["duration_sec"]) > DUR_TOL:
        print(f"  [{label}] FAIL: duration {dur:.3f} != manifest {fx['duration_sec']} "
              f"(tolerance {DUR_TOL}s)")
        ok = False
    streams = info.get("streams", [])
    video = next((s for s in streams if s["codec_type"] == "video"), None)
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    if video is None:
        print(f"  [{label}] FAIL: no video stream")
        return False
    res = f"{video['width']}x{video['height']}"
    if res != fx["resolution"]:
        print(f"  [{label}] FAIL: resolution {res} != manifest {fx['resolution']}")
        ok = False
    num, den = video["r_frame_rate"].split("/")
    fps = int(num) / int(den) if int(den) else 0
    if abs(fps - fx["fps"]) > FPS_TOL:
        print(f"  [{label}] FAIL: fps {fps:.2f} != manifest {fx['fps']}")
        ok = False
    if video["codec_name"] != fx["video_codec"]:
        print(f"  [{label}] FAIL: video codec {video['codec_name']} "
              f"!= manifest {fx['video_codec']}")
        ok = False
    if audio is None:
        print(f"  [{label}] FAIL: no audio stream")
        ok = False
    elif audio["codec_name"] != fx["audio_codec"]:
        print(f"  [{label}] FAIL: audio codec {audio['codec_name']} "
              f"!= manifest {fx['audio_codec']}")
        ok = False
    if ok:
        print(f"  [{label}] OK: {size} bytes, {dur:.3f}s, {res}@{fps:.2f}fps, "
              f"{video['codec_name']}+{audio['codec_name'] if audio else '?'}")
    return ok


def download(url, dest, expected_size):
    """Download (resume if partial, full redo if corrupt). Return True if OK."""
    if os.path.exists(dest) and not force:
        size = os.path.getsize(dest)
        if size == expected_size:
            return True  # caller checks sha; if wrong, caller deletes
        if size < expected_size:
            print(f"  resume {dest} from {size}/{expected_size} bytes ...")
            r = subprocess.run(["curl", "-fL", "-C", "-", "--retry", "2",
                                "-o", dest, url])
            return r.returncode == 0
    if os.path.exists(dest):
        os.remove(dest)  # corrupt / --force: full download from zero
    print(f"  download {url}")
    print(f"    -> {dest}")
    r = subprocess.run(["curl", "-fL", "--retry", "2", "-o", dest, url])
    return r.returncode == 0


def check_subtitle(fx):
    """Download (if needed) + verify subtitle. Return True if OK / absent."""
    if not fx.get("subtitle_file"):
        return True
    dest = os.path.join(DOWNLOADS, fx["subtitle_file"])
    url = fx["subtitle_download_url"]
    if not verify_only:
        if not download(url, dest, fx["subtitle_size_bytes"]):
            print(f"  [subtitle {fx['id']}] FAIL: curl failed")
            return False
    if not os.path.exists(dest):
        print(f"  [subtitle {fx['id']}] FAIL: file missing: {dest}")
        return False
    size = os.path.getsize(dest)
    digest = sha256_file(dest)
    ok = True
    if size != fx["subtitle_size_bytes"]:
        print(f"  [subtitle {fx['id']}] FAIL: size {size} "
              f"!= manifest {fx['subtitle_size_bytes']}")
        ok = False
    if digest != fx["subtitle_sha256"]:
        print(f"  [subtitle {fx['id']}] FAIL: sha256 {digest} "
              f"!= manifest {fx['subtitle_sha256']}")
        ok = False
    if ok:
        print(f"  [subtitle {fx['id']}] OK: {size} bytes, sha256 matches")
    return ok


def main():
    with open(MANIFEST) as f:
        manifest = yaml.safe_load(f)
    os.makedirs(DOWNLOADS, exist_ok=True)
    n_ok = n_fail = n_skip = 0
    for fx in manifest["fixtures"]:
        fid = fx["id"]
        if only and fid not in only:
            n_skip += 1
            continue
        print(f"== {fid} ({fx['title']})")
        if fx["local_only"]:
            path = os.path.expanduser(fx["local_path"])
            print(f"  local (not downloaded): {fx['local_path']}")
            ok = check_media(path, fx, fid)
        else:
            dest = os.path.join(DOWNLOADS, fx["file"])
            if verify_only:
                ok = check_media(dest, fx, fid) if os.path.exists(dest) else False
                if not os.path.exists(dest):
                    print(f"  [{fid}] FAIL: file missing: {dest} "
                          f"(run fetch-fixtures.sh first)")
            else:
                if not download(fx["download_url"], dest, fx["size_bytes"]):
                    print(f"  [{fid}] FAIL: curl failed: {fx['download_url']}")
                    n_fail += 1
                    continue
                # If the file is complete but the sha is wrong (corrupt), re-download once.
                if os.path.getsize(dest) == fx["size_bytes"] and \
                        sha256_file(dest) != fx["sha256"]:
                    print(f"  [{fid}] file complete but sha wrong — re-downloading once ...")
                    os.remove(dest)
                    if not download(fx["download_url"], dest, fx["size_bytes"]):
                        print(f"  [{fid}] FAIL: curl failed on re-download")
                        n_fail += 1
                        continue
                ok = check_media(dest, fx, fid)
        ok_sub = check_subtitle(fx)
        if ok and ok_sub:
            n_ok += 1
        else:
            n_fail += 1
    print(f"\nSummary: {n_ok} OK, {n_fail} FAIL, {n_skip} skipped (--only)")
    if n_fail:
        print("Some fixtures FAIL — see above. Do not use FAIL files "
              "for tests; fix the manifest / re-download, never loosen checks.")
        return 1
    return 0


sys.exit(main())
PYEOF
