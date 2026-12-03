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
      "platforms": ["youtube", "instagram", "tiktok"]
    }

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

import json
import sys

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


def _fail(checks, item, detail):
    checks.append({"item": item, "passed": False, "detail": detail})


def _pass(checks, item, detail=""):
    checks.append({"item": item, "passed": True, "detail": detail})


def check_common(clip: dict, checks: list) -> None:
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

    watermark = str(clip.get("watermark", "none")).lower()
    if watermark == "none":
        _pass(checks, "tanpa watermark", "tidak ada watermark")
    else:
        _fail(checks, "tanpa watermark",
              f"watermark '{watermark}' terdeteksi — periksa apakah "
              "campaign mengizinkannya (umumnya DILARANG)")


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


def check_mumford(clip: dict, checks: list) -> None:
    """Aturan khusus Mumford & Sons / Chris Stapleton [dari-repo]."""
    if clip.get("audio_live_kept") is True:
        _pass(checks, "audio live dipertahankan",
              "audio live TIDAK ditutup musik")
    else:
        _fail(checks, "audio live dipertahankan",
              "audio live ditutup/diganti — DILARANG di campaign ini")

    if clip.get("on_screen_text") is True:
        hook_words = clip.get("hook_word_count", 0)
        if isinstance(hook_words, (int, float)) and hook_words >= 5:
            _pass(checks, "on-screen text + hook >= 5 kata di detik pertama",
                  f"hook {hook_words} kata")
        else:
            _fail(checks, "on-screen text + hook >= 5 kata di detik pertama",
                  f"hook hanya {hook_words} kata (min 5 kata)")
    else:
        _fail(checks, "on-screen text + hook >= 5 kata di detik pertama",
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


def run_preflight(clip: dict) -> dict:
    """Jalankan semua pemeriksaan; kembalikan hasil terstruktur."""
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
            }],
        }

    check_common(clip, checks)
    check_hashtags(clip, campaign, checks)
    CAMPAIGN_CHECKERS[campaign](clip, checks)

    failed = [c for c in checks if not c["passed"]]
    return {
        "campaign": campaign,
        "passed": not failed,
        "checks": checks,
        "failed_items": [c["item"] for c in failed],
    }


def main(argv=None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in args
    args = [a for a in args if a != "--json"]
    if len(args) != 1:
        print("Pemakaian: python3 preflight.py clip.json [--json]",
              file=sys.stderr)
        return 2
    try:
        with open(args[0], encoding="utf-8") as f:
            clip = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR: tidak bisa membaca {args[0]}: {e}", file=sys.stderr)
        return 2

    result = run_preflight(clip)
    if as_json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        status = "LOLOS" if result["passed"] else "DITOLAK"
        print(f"Preflight [{result['campaign']}]: {status} "
              f"({len(result['checks']) - len(result['failed_items'])}/"
              f"{len(result['checks'])} item lolos)")
        for c in result["checks"]:
            mark = "OK  " if c["passed"] else "FAIL"
            print(f"  [{mark}] {c['item']}"
                  + (f" — {c['detail']}" if c["detail"] else ""))
        if not result["passed"]:
            print("SUBMIT DITOLAK — perbaiki item FAIL di atas sebelum submit.")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
