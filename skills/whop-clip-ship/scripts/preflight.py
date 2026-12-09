#!/usr/bin/env python3
"""Preflight compliance — tolak submit klip yang melanggar aturan campaign.

Memeriksa metadata klip (JSON) terhadap checklist machine-readable per
campaign (lihat references/preflight-checklist.md). Bila ada SATU item
gagal, script MENOLAK submit: exit 1 + daftar item yang gagal.

Pemakaian:
    python3 preflight.py clip.json
    python3 preflight.py clip.json --json     # output JSON

Format clip.json (contoh lengkap ada di references/preflight-checklist.md):
    {
      "campaign": "mumford",           // mumford | ella | slash
      "footage_from_official_folder": true,
      "audio_live_kept": true,
      "on_screen_text": true,
      "hook_word_count": 6,
      "hashtags": ["#mumfordandsons", "#chrisstapleton", "#cmas",
                   "#performance"],
      "title": "Judul unik klip",
      "title_unique": true,
      "duration_sec": 36,
      "watermark": "none",             // "none" | "clip-ship" | "other"
      "overlay_format_used": true,
      "platforms": ["youtube", "instagram", "tiktok"],
      // --- field opsional untuk preflight lengkap (v2.1.0) ---
      "file_path": "clip.mp4",         // probe ffprobe: durasi/audio/vertikal
      "accounts_connected": {"whop": true, "content_rewards": true},
      "submission_id": "UUID-dari-Content-Rewards",
      "url": "https://www.youtube.com/shorts/....",
      "posts_today": 1,                // klip campaign ini hari ini, platform ini
      // --- field opsional jendela submit 15 jam (v2.3.0) ---
      "views_now": 1783,              // views saat ini (platform posting)
      "hours_since_post": 12.5        // jam sejak posting
    }

Cek tambahan v2.1.0 (di luar metadata self-declared):
- Watermark dibaca PER-CAMPAIGN: Ella mengizinkan "clip-ship", Mumford
  tetap "none" (bug §1.1.1 UPGRADE-PLAN — dulu semua watermark selain
  "none" di-FAIL, termasuk yang diizinkan Ella).
- Probe file nyata (ffprobe): durasi file vs deklarasi, ada/tidaknya
  audio stream, format vertikal 9:16.
- Akun terhubung: Whop DAN Content Rewards (daftarnya TERPISAH).
- Duplikasi submit: baca references/submission-tracker.csv, cocokkan
  submission_id / url — submit ulang = FAIL.
- Batas posting harian (maks 3/hari per platform) bila posts_today diisi.

Cek tambahan v2.3.0:
- Jendela submit 15 jam (aturan universal 15 jam [teruji]): views_now +
  hours_since_post diperiksa terhadap ambang 1.500 views / 15 jam —
  di bawah ambang = FAIL; tanpa data = WARN (periksa manual).

Item yang datanya tidak tersedia TIDAK dihitung gagal, tapi dicatat
sebagai WARN (severity "warn"): preflight tetap LOLOS, tapi agen wajib
memeriksanya manual sebelum submit. Item FAIL (severity "fail")
membuat preflight DITOLAK (exit 1).

Aturan tertinggi: kebijakan campaign menang atas taktik growth. Brief /
Google Doc campaign yang dibaca setelah join adalah sumber terbaru —
bila checklist di sini bertentangan dengan brief, BRIEF yang dipakai
dan checklist ini harus diperbarui.

Label fakta:
- Aturan Mumford/Ella [dari-repo] (brief yang dibaca setelah join) —
  cek ulang ke brief terbaru sebelum submit.
- Slash: brief TERKUNCI sampai aplikasi disetujui [perlu-verifikasi] —
  preflight Slash selalu GAGAL sampai aturan resminya diketahui.

Stdlib saja — tanpa dependensi.
"""

import csv
import json
import os
import sys
from pathlib import Path

# Tracker default: references/submission-tracker.csv di folder skill ini.
DEFAULT_TRACKER_PATH = (
    Path(__file__).resolve().parent.parent
    / "references" / "submission-tracker.csv"
)

# Hashtag wajib per campaign (huruf kecil, tanpa spasi).
REQUIRED_HASHTAGS = {
    "mumford": {"#mumfordandsons", "#chrisstapleton", "#cmas", "#performance"},
    "ella": {"#kameronmarlowe", "#country", "#ellalangley"},
}

# Kata yang wajib ada di judul/caption.
REQUIRED_TITLE_WORDS = {
    "mumford": set(),
    "ella": {"strangers"},
}

MIN_DURATION_SEC = 8  # minimum umum semua campaign [dari-repo]

# Watermark yang diizinkan PER CAMPAIGN [teruji dari brief]:
# - Mumford: "none" saja (campaign-rules.md §3.2 — watermark apa pun DILARANG).
# - Ella: "none" ATAU "clip-ship" (campaign-rules.md §4.2, §6 — watermark
#   The Clip Ship secara eksplisit DIIZINKAN).
# - Slash: "none" saja (brief TERKUNCI; tanpa bukti izin, default paling
#   ketat — jangan berasumsi diizinkan).
# Nilai lain ("other", watermark platform lain, dsb.) selalu FAIL.
ALLOWED_WATERMARKS = {
    "mumford": {"none"},
    "ella": {"none", "clip-ship"},
    "slash": {"none"},
}

MAX_POSTS_PER_DAY = 3  # maks posting per platform per hari [dari-repo]

# Aturan submit universal 15 jam [teruji] (keputusan pemilik repo
# 7 Des 2026, diperkuat 16:35 — Whop DAN konten.com): submit HANYA
# setelah klip mencapai ambang views DALAM 15 jam setelah posting.
# Whop: 1.500 views (ambang min payout $4,50 pada rate $3/1K).
SUBMIT_MIN_VIEWS = 1500
SUBMIT_WINDOW_HOURS = 15

# Toleransi selisih durasi file nyata vs deklarasi (detik).
DURATION_TOLERANCE_SEC = 2.0
DURATION_TOLERANCE_PCT = 0.05


def _fail(checks, item, detail):
    checks.append({"item": item, "passed": False, "detail": detail,
                   "severity": "fail"})


def _pass(checks, item, detail=""):
    checks.append({"item": item, "passed": True, "detail": detail,
                   "severity": "pass"})


def _warn(checks, item, detail):
    """Peringatan: data tidak tersedia / tidak bisa diverifikasi mesin.

    TIDAK membuat preflight gagal (passed=True), tapi wajib diperiksa
    manual sebelum submit. Muncul di result["warnings"].
    """
    checks.append({"item": item, "passed": True, "detail": detail,
                   "severity": "warn"})


def check_common(clip: dict, campaign: str, checks: list) -> None:
    """Item yang sama untuk semua campaign."""
    if clip.get("footage_from_official_folder") is True:
        _pass(checks, "footage dari folder resmi",
              "hanya footage folder yang disetujui dipakai")
    else:
        _fail(checks, "footage dari folder resmi",
              "footage BUKAN dari folder yang disetujui — alasan penolakan")

    if clip.get("title_unique") is True and clip.get("title"):
        _pass(checks, "judul unik per klip", f"judul: {clip['title'][:60]}")
    else:
        _fail(checks, "judul unik per klip",
              "judul kosong atau sama dengan klip lain — bisa ditolak")

    duration = clip.get("duration_sec")
    if isinstance(duration, (int, float)) and duration >= MIN_DURATION_SEC:
        _pass(checks, "durasi minimum",
              f"{duration} dtk >= min {MIN_DURATION_SEC} dtk")
    else:
        _fail(checks, "durasi minimum",
              f"durasi {duration} dtk < min {MIN_DURATION_SEC} dtk")

    # Watermark PER-CAMPAIGN (bukan "none atau gagal" untuk semua).
    # Ella mengizinkan "clip-ship"; Mumford/Slash tidak.
    watermark = str(clip.get("watermark", "none")).lower()
    allowed = ALLOWED_WATERMARKS.get(campaign, {"none"})
    if watermark in allowed:
        _pass(checks, "watermark diizinkan campaign",
              f"watermark '{watermark}' diizinkan {campaign} "
              f"(diizinkan: {', '.join(sorted(allowed))})")
    else:
        _fail(checks, "watermark diizinkan campaign",
              f"watermark '{watermark}' DILARANG {campaign} "
              f"(diizinkan: {', '.join(sorted(allowed))})")


def check_hashtags(clip: dict, campaign: str, checks: list) -> None:
    required = REQUIRED_HASHTAGS.get(campaign, set())
    have = {str(h).lower().strip() for h in clip.get("hashtags", [])}
    missing = sorted(required - have)
    if not missing:
        _pass(checks, "hashtag wajib", ", ".join(sorted(required)))
    else:
        _fail(checks, "hashtag wajib",
              "hashtag wajib hilang: " + ", ".join(missing))

    words_needed = REQUIRED_TITLE_WORDS.get(campaign, set())
    if words_needed:
        haystack = (str(clip.get("title", "")) + " " +
                    str(clip.get("caption", ""))).lower()
        missing_words = sorted(w for w in words_needed if w not in haystack)
        if not missing_words:
            _pass(checks, "kata wajib di judul/caption",
                  ", ".join(sorted(words_needed)))
        else:
            _fail(checks, "kata wajib di judul/caption",
                  "kata wajib hilang: " + ", ".join(missing_words))


def probe_file(path: str) -> dict:
    """Probe file video nyata dengan ffprobe.

    Kembalikan dict: duration_sec (float|None), has_audio (bool),
    width/height (int|None), vertical (bool), error (str|None).
    Stdlib + ffprobe eksternal; tanpa ffprobe kembalikan error (pemanggil
    mengubahnya jadi WARN, bukan FAIL).
    """
    import shutil
    import subprocess

    ffprobe = shutil.which("ffprobe")
    if ffprobe is None:
        return {"error": "ffprobe tidak ditemukan di PATH"}
    try:
        proc = subprocess.run(
            [ffprobe, "-v", "error", "-print_format", "json",
             "-show_format", "-show_streams", str(path)],
            capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"error": f"ffprobe gagal dijalankan: {exc}"}
    if proc.returncode != 0:
        return {"error": f"ffprobe exit {proc.returncode}: "
                         f"{proc.stderr.strip()[:200]}"}
    try:
        info = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"error": "output ffprobe bukan JSON"}
    duration = None
    try:
        duration = float(info.get("format", {}).get("duration"))
    except (TypeError, ValueError):
        duration = None
    width = height = None
    has_audio = False
    for stream in info.get("streams", []):
        if stream.get("codec_type") == "video" and width is None:
            width = stream.get("width")
            height = stream.get("height")
        if stream.get("codec_type") == "audio":
            has_audio = True
    return {
        "duration_sec": duration,
        "has_audio": has_audio,
        "width": width,
        "height": height,
        "vertical": bool(width and height and height > width),
        "error": None,
    }


def check_file_probe(clip: dict, checks: list) -> None:
    """Cek file nyata (ffprobe) — bukan hanya input self-declared."""
    path = clip.get("file_path") or clip.get("video_path")
    if not path:
        _warn(checks, "probe file nyata (ffprobe)",
              "file_path tidak diisi — durasi/audio/format file nyata "
              "TIDAK diperiksa; isi file_path untuk probe otomatis")
        return
    if not os.path.exists(str(path)):
        _fail(checks, "probe file nyata (ffprobe)",
              f"file tidak ditemukan: {path}")
        return
    info = probe_file(str(path))
    if info.get("error"):
        _warn(checks, "probe file nyata (ffprobe)",
              f"probe gagal ({info['error']}) — periksa durasi/audio/"
              "format manual sebelum submit")
        return

    declared = clip.get("duration_sec")
    actual = info.get("duration_sec")
    if isinstance(declared, (int, float)) and actual is not None:
        tol = max(DURATION_TOLERANCE_SEC,
                  DURATION_TOLERANCE_PCT * declared)
        if abs(actual - declared) <= tol:
            _pass(checks, "durasi file nyata = deklarasi",
                  f"file {actual:.1f} dtk, deklarasi {declared} dtk "
                  f"(toleransi {tol:.1f} dtk)")
        else:
            _fail(checks, "durasi file nyata = deklarasi",
                  f"file nyata {actual:.1f} dtk, deklarasi {declared} dtk "
                  f"(selisih > toleransi {tol:.1f} dtk) — durasi yang "
                  "di-submit harus durasi file sebenarnya")
    elif actual is not None:
        _pass(checks, "durasi file nyata",
              f"{actual:.1f} dtk (tidak ada deklarasi pembanding)")

    if info.get("has_audio"):
        _pass(checks, "audio stream ada di file",
              "file punya audio stream (audio live bisa dipertahankan)")
    else:
        _fail(checks, "audio stream ada di file",
              "file TIDAK punya audio stream — audio live tidak ada; "
              "campaign musik menolak klip tanpa audio")

    width, height = info.get("width"), info.get("height")
    if width and height:
        if info.get("vertical"):
            _pass(checks, "format vertikal 9:16",
                  f"resolusi file {width}x{height}")
        else:
            _fail(checks, "format vertikal 9:16",
                  f"resolusi file {width}x{height} bukan vertikal — "
                  "campaign mewajibkan format vertikal 9:16")


def check_accounts(clip: dict, checks: list) -> None:
    """Cek akun terhubung di Whop DAN Content Rewards (daftar TERPISAH).

    Field accounts_connected: dict {"whop": bool, "content_rewards": bool}
    atau list ["whop", "content_rewards"]. Bila tidak diisi -> WARN
    (periksa manual); bila salah satu belum terhubung -> FAIL.
    """
    conn = clip.get("accounts_connected")
    if conn is None:
        _warn(checks, "akun terhubung (Whop + Content Rewards)",
              "accounts_connected tidak diisi — periksa manual sebelum "
              "submit: Content Rewards → Settings → Accounts DAN Whop → "
              "Settings → External Accounts (daftar keduanya TERPISAH)")
        return
    if isinstance(conn, dict):
        whop = conn.get("whop") is True
        content_rewards = conn.get("content_rewards") is True
    elif isinstance(conn, (list, tuple, set)):
        have = {str(x).lower() for x in conn}
        whop = "whop" in have
        content_rewards = ("content_rewards" in have
                           or "contentrewards" in have)
    else:
        _fail(checks, "akun terhubung (Whop + Content Rewards)",
              "format accounts_connected tidak dikenal "
              f"({type(conn).__name__}) — pakai dict "
              '{"whop": bool, "content_rewards": bool}')
        return
    if whop and content_rewards:
        _pass(checks, "akun terhubung (Whop + Content Rewards)",
              "Whop DAN Content Rewards terhubung")
    else:
        missing = [n for n, ok in (("Whop", whop),
                                   ("Content Rewards", content_rewards))
                   if not ok]
        _fail(checks, "akun terhubung (Whop + Content Rewards)",
              "belum terhubung: " + ", ".join(missing) + " — hubungkan "
              "langsung di sisi yang hilang (refresh TIDAK menyinkronkan "
              "keduanya); submission gagal bila akun 'Masuk lagi'")


def check_duplicates(clip: dict, checks: list, tracker_path=None) -> None:
    """Cek duplikasi submit dengan membaca submission-tracker.csv.

    Cocokkan submission_id, lalu url. Judul saja TIDAK cukup (tracker
    tidak menyimpan judul) — bila hanya judul yang tersedia, WARN.
    Tracker tidak ditemukan -> WARN, bukan FAIL.
    """
    sub_id = str(clip.get("submission_id") or "").strip()
    url = str(clip.get("url") or "").strip()
    title = str(clip.get("title") or "").strip()
    if not sub_id and not url:
        if title:
            _warn(checks, "duplikasi submit (tracker)",
                  "duplikasi hanya bisa dicek via submission_id/url — "
                  "isi salah satunya (judul saja tidak bisa dicocokkan)")
        else:
            _warn(checks, "duplikasi submit (tracker)",
                  "tidak ada submission_id/url/judul — duplikasi tidak "
                  "bisa dicek")
        return
    path = tracker_path if tracker_path is not None else DEFAULT_TRACKER_PATH
    if not os.path.exists(str(path)):
        _warn(checks, "duplikasi submit (tracker)",
              f"tracker tidak ditemukan di {path} — duplikasi tidak "
              "bisa dicek")
        return
    try:
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    except OSError as exc:
        _warn(checks, "duplikasi submit (tracker)",
              f"tracker tidak bisa dibaca ({exc}) — duplikasi tidak "
              "bisa dicek")
        return
    for row in rows:
        row_id = (row.get("submission_id") or "").strip()
        row_url = (row.get("url") or "").strip()
        if sub_id and row_id and sub_id == row_id:
            _fail(checks, "duplikasi submit (tracker)",
                  f"submission_id {sub_id} SUDAH ada di tracker "
                  f"(platform {row.get('platform')}, status "
                  f"{row.get('review_status') or row.get('status')}) — "
                  "jangan submit ulang klip yang sama")
            return
        if url and row_url and url == row_url:
            _fail(checks, "duplikasi submit (tracker)",
                  f"url {url} SUDAH ada di tracker (submission "
                  f"{row_id or '[tanpa ID]'}) — jangan submit ulang "
                  "klip yang sama")
            return
    _pass(checks, "duplikasi submit (tracker)",
          "submission ini belum ada di tracker "
          f"({len(rows)} baris diperiksa)")


def check_daily_limit(clip: dict, checks: list) -> None:
    """Batas posting harian (maks 3/hari per platform) — hanya bila
    posts_today diisi. Tanpa data, item ini dilewati diam-diam."""
    n = clip.get("posts_today")
    if n is None:
        return
    if isinstance(n, (int, float)) and n < MAX_POSTS_PER_DAY:
        _pass(checks, "batas posting harian",
              f"{n:.0f} klip campaign ini hari ini di platform ini "
              f"(maks {MAX_POSTS_PER_DAY}/hari)")
    elif isinstance(n, (int, float)):
        _fail(checks, "batas posting harian",
              f"{n:.0f} klip sudah diposting hari ini (maks "
              f"{MAX_POSTS_PER_DAY}/hari per platform) — tunda ke besok")
    else:
        _fail(checks, "batas posting harian",
              f"posts_today bukan angka: {n!r}")


def check_submit_window(clip: dict, checks: list) -> None:
    """Jendela submit 15 jam [teruji] (v2.3.0, aturan universal 15 jam).

    Field opsional: views_now (int) + hours_since_post (number).
    Tanpa keduanya -> WARN (periksa manual sebelum submit).
    Di bawah ambang & <15 jam -> FAIL (jangan submit dulu).
    Di bawah ambang & >=15 jam -> FAIL (JANGAN submit otomatis —
    laporkan angkanya ke pemilik repo, tunggu keputusan).
    Sudah >= ambang -> PASS.
    """
    views = clip.get("views_now")
    hours = clip.get("hours_since_post")
    if not isinstance(views, (int, float)) or not isinstance(
            hours, (int, float)):
        _warn(checks, "jendela submit 15 jam",
              "views_now / hours_since_post tidak diisi — periksa manual: "
              f"submit HANYA bila views >= {SUBMIT_MIN_VIEWS} dalam "
              f"{SUBMIT_WINDOW_HOURS} jam setelah posting")
        return
    if views >= SUBMIT_MIN_VIEWS:
        _pass(checks, "jendela submit 15 jam",
              f"{views:.0f} views dalam {hours:.1f} jam "
              f"(ambang {SUBMIT_MIN_VIEWS} views / "
              f"{SUBMIT_WINDOW_HOURS} jam) — boleh submit")
    elif hours < SUBMIT_WINDOW_HOURS:
        _fail(checks, "jendela submit 15 jam",
              f"baru {views:.0f} views setelah {hours:.1f} jam "
              f"(ambang {SUBMIT_MIN_VIEWS} views / "
              f"{SUBMIT_WINDOW_HOURS} jam) — JANGAN submit dulu, "
              f"tunggu sampai ambang tercapai")
    else:
        _fail(checks, "jendela submit 15 jam",
              f"hanya {views:.0f} views setelah {hours:.1f} jam "
              f"(ambang {SUBMIT_MIN_VIEWS} views / "
              f"{SUBMIT_WINDOW_HOURS} jam) — 15 jam LEWAT tanpa "
              f"nyentuh ambang: JANGAN submit otomatis, laporkan "
              f"angkanya ke pemilik repo dan tunggu keputusan")


def check_mumford(clip: dict, checks: list) -> None:
    """Aturan khusus Mumford & Sons / Chris Stapleton [dari-repo]."""
    if clip.get("audio_live_kept") is True:
        _pass(checks, "audio live dipertahankan",
              "audio live TIDAK ditutup musik")
    else:
        _fail(checks, "audio live dipertahankan",
              "audio live ditutup/diganti — DILARANG di campaign ini")

    if clip.get("on_screen_text") is True:
        # KOREKSI 9 Des 2026: brief live TIDAK mensyaratkan jumlah kata
        # hook — aturan lama "hook >= 5 kata" SALAH dan dihapus.
        # hook_word_count kini hanya informatif (bila diisi). Teks
        # NON-LIRIK dicek manual lewat C9 (script tidak bisa memeriksa
        # isi teks).
        hook_words = clip.get("hook_word_count")
        if isinstance(hook_words, (int, float)):
            _pass(checks, "on-screen text ada (teks NON-LIRIK dicek manual, C9)",
                  f"on-screen text ada; hook {hook_words} kata (informatif — "
                  f"tidak ada aturan min kata)")
        else:
            _pass(checks, "on-screen text ada (teks NON-LIRIK dicek manual, C9)",
                  "on-screen text ada")
    else:
        _fail(checks, "on-screen text ada (teks NON-LIRIK dicek manual, C9)",
              "tidak ada on-screen text")

    if clip.get("overlay_format_used") is True:
        _pass(checks, "format posting dari folder Overlays dipakai",
              "format ClipShip_Overlays WAJIB di campaign ini")
    else:
        _fail(checks, "format posting dari folder Overlays dipakai",
              "format Overlays WAJIB — klip tanpa format ini bisa ditolak")

    # Lintas platform BOLEH (1x per platform); tidak ada batasan di sini.
    _pass(checks, "lintas platform diizinkan",
          "klip yang sama boleh 1x per platform")


def check_ella(clip: dict, checks: list) -> None:
    """Aturan khusus Ella Langley x Kameron Marlowe [dari-repo]."""
    if clip.get("on_screen_text") is True:
        _pass(checks, "on-screen text WAJIB di setiap klip",
              "teks dari daftar teks per folder")
    else:
        _fail(checks, "on-screen text WAJIB di setiap klip",
              "tanpa on-screen text = TIDAK DIBAYAR")

    platforms = clip.get("platforms", [])
    if isinstance(platforms, list) and len(platforms) == 1:
        _pass(checks, "1 klip = 1 platform saja",
              f"hanya diposting di {platforms[0]}")
    else:
        _fail(checks, "1 klip = 1 platform saja",
              f"klip dipakai di {len(platforms)} platform "
              f"({', '.join(map(str, platforms))}) — lintas platform "
              "DILARANG di campaign ini")

    duration = clip.get("duration_sec")
    if isinstance(duration, (int, float)) and 15 <= duration <= 120:
        _pass(checks, "durasi dalam rentang tabel posting (15 dtk–2 mnt)",
              f"{duration} dtk")
    elif isinstance(duration, (int, float)) and duration >= MIN_DURATION_SEC:
        _pass(checks, "durasi dalam rentang tabel posting (15 dtk–2 mnt)",
              f"{duration} dtk — di luar 15 dtk–2 mnt tapi di atas min "
              f"8 dtk; cek brief (rentang tabel posting, bukan hard fail)")
    # Di bawah min sudah gagal di check_common; tidak diulang di sini.


def check_slash(clip: dict, checks: list) -> None:
    """Slash: brief terkunci sampai aplikasi disetujui [perlu-verifikasi]."""
    _fail(checks, "aturan campaign diketahui (brief terbuka)",
          "Slash adalah campaign apply-only; rules, folder asset, hashtag, "
          "dan durasi TERKUNCI sampai aplikasi disetujui — tidak ada "
          "checklist yang bisa diperiksa sebelum itu")


CAMPAIGN_CHECKERS = {
    "mumford": check_mumford,
    "ella": check_ella,
    "slash": check_slash,
}


def run_preflight(clip: dict, tracker_path=None, probe: bool = True) -> dict:
    """Jalankan semua pemeriksaan; kembalikan hasil terstruktur.

    tracker_path: path CSV tracker (default: references/submission-
    tracker.csv di folder skill). probe=False mematikan probe file
    nyata (cek file dilewati diam-diam).
    """
    campaign = str(clip.get("campaign", "")).lower().strip()
    checks: list = []
    if campaign not in CAMPAIGN_CHECKERS:
        return {
            "campaign": campaign or "[tidak diisi]",
            "passed": False,
            "checks": [{
                "item": "campaign dikenal",
                "passed": False,
                "detail": "campaign harus salah satu dari: "
                          + ", ".join(sorted(CAMPAIGN_CHECKERS)),
                "severity": "fail",
            }],
            "failed_items": ["campaign dikenal"],
            "warnings": [],
        }

    check_common(clip, campaign, checks)
    check_hashtags(clip, campaign, checks)
    CAMPAIGN_CHECKERS[campaign](clip, checks)
    if probe:
        check_file_probe(clip, checks)
    check_accounts(clip, checks)
    check_duplicates(clip, checks, tracker_path=tracker_path)
    check_daily_limit(clip, checks)
    check_submit_window(clip, checks)

    failed = [c for c in checks if not c["passed"]]
    warnings = [c["item"] for c in checks if c.get("severity") == "warn"]
    return {
        "campaign": campaign,
        "passed": not failed,
        "checks": checks,
        "failed_items": [c["item"] for c in failed],
        "warnings": warnings,
    }


def main(argv=None) -> int:
    # Parsing manual (bukan argparse) — dipertahankan supaya perilaku
    # "--help" tetap: diperlakukan sebagai path clip.json -> exit 2 +
    # ERROR (dikunci test_scripts_smoke.py).
    args = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in args
    no_probe = "--no-probe" in args
    tracker_path = None
    rest: list = []
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("--json", "--no-probe"):
            i += 1
            continue
        if a == "--tracker":
            if i + 1 >= len(args):
                print("ERROR: --tracker butuh path CSV", file=sys.stderr)
                return 2
            tracker_path = args[i + 1]
            i += 2
            continue
        if a.startswith("--tracker="):
            tracker_path = a.split("=", 1)[1]
            i += 1
            continue
        rest.append(a)
        i += 1
    if len(rest) != 1:
        print("Pemakaian: python3 preflight.py clip.json [--json] "
              "[--tracker tracker.csv] [--no-probe]",
              file=sys.stderr)
        return 2
    try:
        with open(rest[0], encoding="utf-8") as f:
            clip = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR: tidak bisa membaca {rest[0]}: {e}", file=sys.stderr)
        return 2

    result = run_preflight(clip, tracker_path=tracker_path,
                           probe=not no_probe)
    if as_json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        status = "LOLOS" if result["passed"] else "DITOLAK"
        n_pass = sum(1 for c in result["checks"]
                     if c["passed"] and c.get("severity") != "warn")
        n_warn = len(result["warnings"])
        print(f"Preflight [{result['campaign']}]: {status} "
              f"({n_pass} item lolos, {len(result['failed_items'])} gagal, "
              f"{n_warn} peringatan)")
        for c in result["checks"]:
            if c.get("severity") == "warn":
                mark = "WARN"
            elif c["passed"]:
                mark = "OK  "
            else:
                mark = "FAIL"
            print(f"  [{mark}] {c['item']}"
                  + (f" — {c['detail']}" if c["detail"] else ""))
        if result["warnings"]:
            print("PERINGATAN — periksa manual sebelum submit: "
                  + "; ".join(result["warnings"]))
        if not result["passed"]:
            print("SUBMIT DITOLAK — perbaiki item FAIL di atas sebelum submit.")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
