#!/usr/bin/env bash
# fetch-fixtures.sh — unduh fixture uji dari manifest.yaml + verifikasi.
#
#   ./fetch-fixtures.sh [--only ID]... [--force] [--verify-only]
#
# - Idempotent: file yang sudah ada + sha256 cocok dilewati; file parsial
#   (ukuran < yang diharapkan) di-resume dengan curl -C -; file rusak
#   (ukuran >= harapan tapi sha salah) dihapus lalu diunduh ulang.
# - Setiap file diverifikasi: ukuran + sha256 + ffprobe (durasi ±2 dtk,
#   resolusi eksak, fps ±0,05, codec video/audio eksak).
# - Fixture local_only TIDAK diunduh — file lokalnya dicek (ada + sha256 +
#   ffprobe) dari local_path di manifest.
# - Subtitle A1 (TimedText .srt) ikut diunduh + diverifikasi sha256-nya.
# - JANGAN jalankan paralel dengan dirinya sendiri / render / Whisper:
#   RAM VM ketat. Satu per satu, sesuai urutan manifest.
# - Keluar 0 bila semua fixture yang diminta OK, 1 bila ada yang FAIL.
# - --verify-only: hanya cek, tanpa mengunduh (dipakai verify-fixtures.sh).
#
# Kebutuhan: curl, sha256sum, ffprobe, python3 + PyYAML.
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
    print("FAIL: PyYAML tidak ada (python3 -c 'import yaml').", file=sys.stderr)
    sys.exit(1)

MANIFEST = "manifest.yaml"
DOWNLOADS = "downloads"
DUR_TOL = 2.0      # detik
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
        print(f"FAIL: argumen tidak dikenal: {a}", file=sys.stderr)
        print("Pakai: fetch-fixtures.sh [--only ID]... [--force] [--verify-only]",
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
        return None, f"ffprobe JSON rusak: {e}"


def check_media(path, fx, label):
    """Cek sha256 + ukuran + ffprobe terhadap manifest. Return True bila OK."""
    ok = True
    if not os.path.exists(path):
        print(f"  [{label}] FAIL: file tidak ada: {path}")
        return False
    size = os.path.getsize(path)
    if size != fx["size_bytes"]:
        print(f"  [{label}] FAIL: ukuran {size} != manifest {fx['size_bytes']}")
        ok = False
    digest = sha256_file(path)
    if digest != fx["sha256"]:
        print(f"  [{label}] FAIL: sha256 {digest} != manifest {fx['sha256']}")
        ok = False
    info, err = ffprobe(path)
    if info is None:
        print(f"  [{label}] FAIL: ffprobe gagal: {err}")
        return False
    dur = float(info["format"].get("duration", 0))
    if abs(dur - fx["duration_sec"]) > DUR_TOL:
        print(f"  [{label}] FAIL: durasi {dur:.3f} != manifest {fx['duration_sec']} "
              f"(toleransi {DUR_TOL} dtk)")
        ok = False
    streams = info.get("streams", [])
    video = next((s for s in streams if s["codec_type"] == "video"), None)
    audio = next((s for s in streams if s["codec_type"] == "audio"), None)
    if video is None:
        print(f"  [{label}] FAIL: tidak ada stream video")
        return False
    res = f"{video['width']}x{video['height']}"
    if res != fx["resolution"]:
        print(f"  [{label}] FAIL: resolusi {res} != manifest {fx['resolution']}")
        ok = False
    num, den = video["r_frame_rate"].split("/")
    fps = int(num) / int(den) if int(den) else 0
    if abs(fps - fx["fps"]) > FPS_TOL:
        print(f"  [{label}] FAIL: fps {fps:.2f} != manifest {fx['fps']}")
        ok = False
    if video["codec_name"] != fx["video_codec"]:
        print(f"  [{label}] FAIL: codec video {video['codec_name']} "
              f"!= manifest {fx['video_codec']}")
        ok = False
    if audio is None:
        print(f"  [{label}] FAIL: tidak ada stream audio")
        ok = False
    elif audio["codec_name"] != fx["audio_codec"]:
        print(f"  [{label}] FAIL: codec audio {audio['codec_name']} "
              f"!= manifest {fx['audio_codec']}")
        ok = False
    if ok:
        print(f"  [{label}] OK: {size} byte, {dur:.3f} dtk, {res}@{fps:.2f}fps, "
              f"{video['codec_name']}+{audio['codec_name'] if audio else '?'}")
    return ok


def download(url, dest, expected_size):
    """Unduh (resume bila parsial, ulang penuh bila rusak). Return True bila OK."""
    if os.path.exists(dest) and not force:
        size = os.path.getsize(dest)
        if size == expected_size:
            return True  # sha dicek pemanggil; bila salah, pemanggil yang hapus
        if size < expected_size:
            print(f"  resume {dest} dari {size}/{expected_size} byte ...")
            r = subprocess.run(["curl", "-fL", "-C", "-", "--retry", "2",
                                "-o", dest, url])
            return r.returncode == 0
    if os.path.exists(dest):
        os.remove(dest)  # rusak / --force: unduh penuh dari nol
    print(f"  unduh {url}")
    print(f"    -> {dest}")
    r = subprocess.run(["curl", "-fL", "--retry", "2", "-o", dest, url])
    return r.returncode == 0


def check_subtitle(fx):
    """Unduh (bila perlu) + verifikasi subtitle. Return True bila OK / tidak ada."""
    if not fx.get("subtitle_file"):
        return True
    dest = os.path.join(DOWNLOADS, fx["subtitle_file"])
    url = fx["subtitle_download_url"]
    if not verify_only:
        if not download(url, dest, fx["subtitle_size_bytes"]):
            print(f"  [subtitle {fx['id']}] FAIL: curl gagal")
            return False
    if not os.path.exists(dest):
        print(f"  [subtitle {fx['id']}] FAIL: file tidak ada: {dest}")
        return False
    size = os.path.getsize(dest)
    digest = sha256_file(dest)
    ok = True
    if size != fx["subtitle_size_bytes"]:
        print(f"  [subtitle {fx['id']}] FAIL: ukuran {size} "
              f"!= manifest {fx['subtitle_size_bytes']}")
        ok = False
    if digest != fx["subtitle_sha256"]:
        print(f"  [subtitle {fx['id']}] FAIL: sha256 {digest} "
              f"!= manifest {fx['subtitle_sha256']}")
        ok = False
    if ok:
        print(f"  [subtitle {fx['id']}] OK: {size} byte, sha256 cocok")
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
            print(f"  lokal (tidak diunduh): {fx['local_path']}")
            ok = check_media(path, fx, fid)
        else:
            dest = os.path.join(DOWNLOADS, fx["file"])
            if verify_only:
                ok = check_media(dest, fx, fid) if os.path.exists(dest) else False
                if not os.path.exists(dest):
                    print(f"  [{fid}] FAIL: file tidak ada: {dest} "
                          f"(jalankan fetch-fixtures.sh dulu)")
            else:
                if not download(fx["download_url"], dest, fx["size_bytes"]):
                    print(f"  [{fid}] FAIL: curl gagal: {fx['download_url']}")
                    n_fail += 1
                    continue
                # Bila file sudah lengkap tapi sha salah (rusak), unduh ulang 1x.
                if os.path.getsize(dest) == fx["size_bytes"] and \
                        sha256_file(dest) != fx["sha256"]:
                    print(f"  [{fid}] file lengkap tapi sha salah — unduh ulang 1x ...")
                    os.remove(dest)
                    if not download(fx["download_url"], dest, fx["size_bytes"]):
                        print(f"  [{fid}] FAIL: curl gagal pada unduh ulang")
                        n_fail += 1
                        continue
                ok = check_media(dest, fx, fid)
        ok_sub = check_subtitle(fx)
        if ok and ok_sub:
            n_ok += 1
        else:
            n_fail += 1
    print(f"\nRingkasan: {n_ok} OK, {n_fail} FAIL, {n_skip} dilewati (--only)")
    if n_fail:
        print("Ada fixture FAIL — lihat di atas. Jangan pakai file yang FAIL "
              "untuk uji; perbaiki manifest / unduh ulang, jangan longgarkan cek.")
        return 1
    return 0


sys.exit(main())
PYEOF
