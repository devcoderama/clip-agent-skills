#!/usr/bin/env python3
"""Preflight compliance — reject clip submissions that break campaign rules.

Checks clip metadata (JSON) against the machine-readable per-campaign
checklist (see references/preflight-checklist.md). If ONE item fails, the
script REJECTS the submission: exit 1 + list of failed items.

Usage:
    python3 preflight.py clip.json
    python3 preflight.py clip.json --json     # JSON output

clip.json format (full example in references/preflight-checklist.md):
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
      // --- optional fields for full preflight (v2.1.0) ---
      "file_path": "clip.mp4",         // ffprobe probe: duration/audio/vertical
      "accounts_connected": {"whop": true, "content_rewards": true},
      "submission_id": "UUID-dari-Content-Rewards",
      "url": "https://www.youtube.com/shorts/....",
      "posts_today": 1,                // this campaign's clips today, this platform
      // --- optional 15-hour submit-window fields (v2.3.0) ---
      "views_now": 1783,              // current views (posting platform)
      "hours_since_post": 12.5,       // hours since posting
      // --- live fact verification (required once repo facts expire) ---
      "campaign_budget_verified_at": "2026-12-12T20:56:26+07:00",
      "campaign_slots_verified_at": "2026-12-12T20:56:26+07:00",
      "campaign_rules_verified_at": "2026-12-12T20:56:26+07:00"
    }

Fact TTLs: campaign budget/slots 24 hours, campaign rules 7 days.
Expired facts FAIL preflight; each failure names campaign, fact,
verified timestamp, age, and TTL. Built-in facts verified 2026-12-04
are stale until the clip JSON carries fresh live-check timestamps.

Extra v2.1.0 checks (beyond self-declared metadata):
- Watermark read PER-CAMPAIGN: Ella allows "clip-ship", Mumford stays
  "none" (bug §1.1.1 UPGRADE-PLAN — previously every watermark besides
  "none" was FAILed, including Ella's allowed one).
- Real-file probe (ffprobe): file duration vs declared, audio stream
  presence, vertical 9:16 format.
- Connected accounts: Whop AND Content Rewards (lists are SEPARATE).
- Duplicate submission: read references/submission-tracker.csv, match
  submission_id / url — resubmitting = FAIL.
- Daily posting limit (max 3/day per platform) if posts_today filled.

Extra v2.3.0 checks:
- 15-hour submit window (universal 15-hour rule [teruji]): views_now +
  hours_since_post checked against the 1.500 views / 15 hours threshold —
  below threshold = FAIL; no data = WARN (check manually).

Items with unavailable data do NOT count as failures, but are recorded
as WARN (severity "warn"): preflight still LOLOS, but the agent must
check them manually before submitting. FAIL items (severity "fail")
make preflight DITOLAK (exit 1).

Top rule: campaign policy beats growth tactics. The campaign brief /
Google Doc read after joining is the newest source — if this checklist
conflicts with the brief, the BRIEF wins and this checklist must update.

Fact labels:
- Mumford/Ella rules [dari-repo] (brief read after joining) — recheck
  against the newest brief before submitting.
- Slash: brief LOCKED until application approved [perlu-verifikasi] —
  Slash preflight always FAILs until its official rules are known.

Stdlib only — no dependencies.
"""

import csv
import json
import os
import re
import sys
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path

# Default tracker: references/submission-tracker.csv in this skill folder.
DEFAULT_TRACKER_PATH = (
    Path(__file__).resolve().parent.parent
    / "references" / "submission-tracker.csv"
)

# Required hashtags per campaign (lowercase, no spaces).
REQUIRED_HASHTAGS = {
    "mumford": {"#mumfordandsons", "#chrisstapleton", "#cmas", "#performance"},
    "ella": {"#kameronmarlowe", "#country", "#ellalangley"},
}

# Words required in title/caption.
REQUIRED_TITLE_WORDS = {
    "mumford": set(),
    "ella": {"strangers"},
}

MIN_DURATION_SEC = 8  # general minimum for all campaigns [dari-repo]

# Allowed watermarks PER CAMPAIGN [teruji from brief]:
# - Mumford: "none" only (campaign-rules.md §3.2 — any watermark FORBIDDEN).
# - Ella: "none" OR "clip-ship" (campaign-rules.md §4.2, §6 — The Clip Ship
#   watermark explicitly ALLOWED).
# - Slash: "none" only (brief LOCKED; without proof of permission, strictest
#   default — do not assume allowed).
# Other values ("other", other platforms' watermarks, etc.) always FAIL.
ALLOWED_WATERMARKS = {
    "mumford": {"none"},
    "ella": {"none", "clip-ship"},
    "slash": {"none"},
}

MAX_POSTS_PER_DAY = 3  # max posts per platform per day [dari-repo]

# Universal 15-hour submit rule [teruji] (repo owner decision
# 7 Dec 2026, reinforced 16:35 — Whop AND konten.com): submit ONLY
# after the clip reaches the view threshold WITHIN 15 hours of posting.
# Whop: 1.500 views (min-payout threshold $4,50 at $3/1K rate).
SUBMIT_MIN_VIEWS = 1500
SUBMIT_WINDOW_HOURS = 15

# Fact TTLs. Built-in campaign facts were verified 2026-12-04; after
# expiry, clip JSON must carry fresh live-check timestamps.
BUDGET_TTL = timedelta(hours=24)
SLOTS_TTL = timedelta(hours=24)
RULES_TTL = timedelta(days=7)
CAMPAIGN_FACTS = {
    "mumford": {
        "label": "Mumford & Sons / Chris Stapleton",
        "budget_verified_at": "2026-12-04",
        "slots_verified_at": "2026-12-04",
        "rules_verified_at": "2026-12-04",
    },
    "ella": {
        "label": "Ella Langley x Kameron Marlowe",
        "budget_verified_at": "2026-12-04",
        "slots_verified_at": "2026-12-04",
        "rules_verified_at": "2026-12-04",
    },
    "slash": {
        "label": "Slash",
        "budget_verified_at": "2026-12-04",
        "slots_verified_at": "2026-12-04",
        "rules_verified_at": "2026-12-04",
    },
}

# Tolerance for real-file vs declared duration difference (seconds).
DURATION_TOLERANCE_SEC = 2.0
DURATION_TOLERANCE_PCT = 0.05


def _fail(checks, item, detail):
    checks.append({"item": item, "passed": False, "detail": detail,
                   "severity": "fail"})


def _pass(checks, item, detail=""):
    checks.append({"item": item, "passed": True, "detail": detail,
                   "severity": "pass"})


def _warn(checks, item, detail):
    """Warning: data unavailable / cannot be machine-verified.

    Does NOT fail preflight (passed=True), but must be checked manually
    before submitting. Appears in result["warnings"].
    """
    checks.append({"item": item, "passed": True, "detail": detail,
                   "severity": "warn"})


def parse_fact_time(value: str) -> datetime:
    """Parse YYYY-MM-DD or ISO datetime; date-only means start of day UTC."""
    value = str(value).strip().replace(" ", "T")
    if len(value) == 10:
        return datetime.combine(date.fromisoformat(value), time.min,
                                tzinfo=timezone.utc)
    if value.endswith("Z"):
        value = value[:-1] + "+00:00"
    m = re.search(r"([+-]\d{2})(\d{2})$", value)
    if m:
        value = value[:-5] + m.group(1) + ":" + m.group(2)
    parsed = datetime.fromisoformat(value)
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def stale_facts(clip: dict, campaign: str,
                now: datetime | None = None) -> list[str]:
    """Expired budget/slots/rules facts, honoring clip JSON overrides."""
    now = now or datetime.now(timezone.utc)
    facts = CAMPAIGN_FACTS[campaign]
    checks = (
        ("budget", "campaign_budget_verified_at",
         "budget_verified_at", BUDGET_TTL, "24h"),
        ("slots", "campaign_slots_verified_at",
         "slots_verified_at", SLOTS_TTL, "24h"),
        ("rules", "campaign_rules_verified_at",
         "rules_verified_at", RULES_TTL, "7d"),
    )
    expired = []
    for fact, clip_field, fact_field, ttl, ttl_label in checks:
        raw = clip.get(clip_field) or facts.get(fact_field)
        if not raw:
            expired.append(
                f"STALE: campaign={facts['label']} fact={fact} "
                f"verified_at=missing age=unknown TTL={ttl_label} "
                "— re-check live before use")
            continue
        try:
            verified = parse_fact_time(raw)
        except ValueError:
            expired.append(
                f"STALE: campaign={facts['label']} fact={fact} "
                f"verified_at={raw} age=unparseable TTL={ttl_label} "
                "— re-check live before use")
            continue
        age = now - verified
        if age > ttl:
            expired.append(
                f"STALE: campaign={facts['label']} fact={fact} "
                f"verified_at={raw} age={age.days}d "
                f"{age.seconds // 3600}h TTL={ttl_label} "
                "— re-check live before use")
    return expired


def check_fact_freshness(clip: dict, campaign: str, checks: list,
                         now: datetime | None = None) -> None:
    expired = stale_facts(clip, campaign, now=now)
    if not expired:
        _pass(checks, "campaign facts fresh",
              "budget/slots within 24h TTL; rules within 7d TTL")
        return
    for line in expired:
        fact = line.split("fact=", 1)[1].split()[0]
        _fail(checks, f"campaign fact fresh: {fact}", line)


def check_common(clip: dict, campaign: str, checks: list) -> None:
    """Items common to all campaigns."""
    if clip.get("footage_from_official_folder") is True:
        _pass(checks, "footage dari folder resmi",
              "only approved-folder footage used")
    else:
        _fail(checks, "footage dari folder resmi",
              "footage NOT from the approved folder — rejection reason")

    if clip.get("title_unique") is True and clip.get("title"):
        _pass(checks, "judul unik per klip", f"title: {clip['title'][:60]}")
    else:
        _fail(checks, "judul unik per klip",
              "title empty or same as another clip — may be rejected")

    duration = clip.get("duration_sec")
    if isinstance(duration, (int, float)) and duration >= MIN_DURATION_SEC:
        _pass(checks, "durasi minimum",
              f"{duration} dtk >= min {MIN_DURATION_SEC} dtk")
    else:
        _fail(checks, "durasi minimum",
              f"duration {duration} dtk < min {MIN_DURATION_SEC} dtk")

    # Watermark PER-CAMPAIGN (not "none or fail" for all).
    # Ella allows "clip-ship"; Mumford/Slash do not.
    watermark = str(clip.get("watermark", "none")).lower()
    allowed = ALLOWED_WATERMARKS.get(campaign, {"none"})
    if watermark in allowed:
        _pass(checks, "watermark diizinkan campaign",
              f"watermark '{watermark}' allowed for {campaign} "
              f"(allowed: {', '.join(sorted(allowed))})")
    else:
        _fail(checks, "watermark diizinkan campaign",
              f"watermark '{watermark}' FORBIDDEN for {campaign} "
              f"(allowed: {', '.join(sorted(allowed))})")


def check_hashtags(clip: dict, campaign: str, checks: list) -> None:
    required = REQUIRED_HASHTAGS.get(campaign, set())
    have = {str(h).lower().strip() for h in clip.get("hashtags", [])}
    missing = sorted(required - have)
    if not missing:
        _pass(checks, "hashtag wajib", ", ".join(sorted(required)))
    else:
        _fail(checks, "hashtag wajib",
              "required hashtags missing: " + ", ".join(missing))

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
                  "required words missing: " + ", ".join(missing_words))


def probe_file(path: str) -> dict:
    """Probe a real video file with ffprobe.

    Return dict: duration_sec (float|None), has_audio (bool),
    width/height (int|None), vertical (bool), error (str|None).
    Stdlib + external ffprobe; without ffprobe return error (caller
    turns it into WARN, not FAIL).
    """
    import shutil
    import subprocess

    ffprobe = shutil.which("ffprobe")
    if ffprobe is None:
        return {"error": "ffprobe not found on PATH"}
    try:
        proc = subprocess.run(
            [ffprobe, "-v", "error", "-print_format", "json",
             "-show_format", "-show_streams", str(path)],
            capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.TimeoutExpired) as exc:
        return {"error": f"ffprobe failed to run: {exc}"}
    if proc.returncode != 0:
        return {"error": f"ffprobe exit {proc.returncode}: "
                         f"{proc.stderr.strip()[:200]}"}
    try:
        info = json.loads(proc.stdout)
    except json.JSONDecodeError:
        return {"error": "ffprobe output is not JSON"}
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
    """Check the real file (ffprobe) — not just self-declared input."""
    path = clip.get("file_path") or clip.get("video_path")
    if not path:
        _warn(checks, "probe file nyata (ffprobe)",
              "file_path not filled — real-file duration/audio/format "
              "NOT checked; fill file_path for automatic probe")
        return
    if not os.path.exists(str(path)):
        _fail(checks, "probe file nyata (ffprobe)",
              f"file not found: {path}")
        return
    info = probe_file(str(path))
    if info.get("error"):
        _warn(checks, "probe file nyata (ffprobe)",
              f"probe failed ({info['error']}) — check duration/audio/"
              "format manually before submitting")
        return

    declared = clip.get("duration_sec")
    actual = info.get("duration_sec")
    if isinstance(declared, (int, float)) and actual is not None:
        tol = max(DURATION_TOLERANCE_SEC,
                  DURATION_TOLERANCE_PCT * declared)
        if abs(actual - declared) <= tol:
            _pass(checks, "durasi file nyata = deklarasi",
                  f"file {actual:.1f} dtk, declared {declared} dtk "
                  f"(tolerance {tol:.1f} dtk)")
        else:
            _fail(checks, "durasi file nyata = deklarasi",
                  f"real file {actual:.1f} dtk, declared {declared} dtk "
                  f"(difference > tolerance {tol:.1f} dtk) — submitted "
                  "duration must be the actual file duration")
    elif actual is not None:
        _pass(checks, "durasi file nyata",
              f"{actual:.1f} dtk (no declared value to compare)")

    if info.get("has_audio"):
        _pass(checks, "audio stream ada di file",
              "file has an audio stream (live audio can be kept)")
    else:
        _fail(checks, "audio stream ada di file",
              "file has NO audio stream — no live audio; "
              "music campaigns reject clips without audio")

    width, height = info.get("width"), info.get("height")
    if width and height:
        if info.get("vertical"):
            _pass(checks, "format vertikal 9:16",
                  f"file resolution {width}x{height}")
        else:
            _fail(checks, "format vertikal 9:16",
                  f"file resolution {width}x{height} is not vertical — "
                  "campaign requires vertical 9:16 format")


def check_accounts(clip: dict, checks: list) -> None:
    """Check connected accounts on Whop AND Content Rewards (SEPARATE lists).

    accounts_connected field: dict {"whop": bool, "content_rewards": bool}
    or list ["whop", "content_rewards"]. If not filled -> WARN
    (check manually); if either not connected -> FAIL.
    """
    conn = clip.get("accounts_connected")
    if conn is None:
        _warn(checks, "akun terhubung (Whop + Content Rewards)",
              "accounts_connected not filled — check manually before "
              "submitting: Content Rewards → Settings → Accounts AND Whop → "
              "Settings → External Accounts (both lists are SEPARATE)")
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
              "unrecognized accounts_connected format "
              f"({type(conn).__name__}) — use dict "
              '{"whop": bool, "content_rewards": bool}')
        return
    if whop and content_rewards:
        _pass(checks, "akun terhubung (Whop + Content Rewards)",
              "Whop AND Content Rewards connected")
    else:
        missing = [n for n, ok in (("Whop", whop),
                                   ("Content Rewards", content_rewards))
                   if not ok]
        _fail(checks, "akun terhubung (Whop + Content Rewards)",
              "not connected: " + ", ".join(missing) + " — connect "
              "directly on the missing side (refresh does NOT sync "
              "the two); submission fails if account says 'Masuk lagi'")


def check_duplicates(clip: dict, checks: list, tracker_path=None) -> None:
    """Check duplicate submissions by reading submission-tracker.csv.

    Match submission_id, then url. Title alone is NOT enough (tracker
    does not store titles) — if only a title is available, WARN.
    Tracker not found -> WARN, not FAIL.
    """
    sub_id = str(clip.get("submission_id") or "").strip()
    url = str(clip.get("url") or "").strip()
    title = str(clip.get("title") or "").strip()
    if not sub_id and not url:
        if title:
            _warn(checks, "duplikasi submit (tracker)",
                  "duplicates can only be checked via submission_id/url — "
                  "fill one of them (title alone cannot be matched)")
        else:
            _warn(checks, "duplikasi submit (tracker)",
                  "no submission_id/url/title — duplicates cannot "
                  "be checked")
        return
    path = tracker_path if tracker_path is not None else DEFAULT_TRACKER_PATH
    if not os.path.exists(str(path)):
        _warn(checks, "duplikasi submit (tracker)",
              f"tracker not found at {path} — duplicates cannot "
              "be checked")
        return
    try:
        with open(path, newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
    except OSError as exc:
        _warn(checks, "duplikasi submit (tracker)",
              f"tracker cannot be read ({exc}) — duplicates cannot "
              "be checked")
        return
    for row in rows:
        row_id = (row.get("submission_id") or "").strip()
        row_url = (row.get("url") or "").strip()
        if sub_id and row_id and sub_id == row_id:
            _fail(checks, "duplikasi submit (tracker)",
                  f"submission_id {sub_id} ALREADY in tracker "
                  f"(platform {row.get('platform')}, status "
                  f"{row.get('review_status') or row.get('status')}) — "
                  "do not resubmit the same clip")
            return
        if url and row_url and url == row_url:
            _fail(checks, "duplikasi submit (tracker)",
                  f"url {url} ALREADY in tracker (submission "
                  f"{row_id or '[no ID]'}) — do not resubmit "
                  "the same clip")
            return
    _pass(checks, "duplikasi submit (tracker)",
          "this submission is not in the tracker yet "
          f"({len(rows)} rows checked)")


def check_daily_limit(clip: dict, checks: list) -> None:
    """Daily posting limit (max 3/day per platform) — only if
    posts_today is filled. Without data, this item is skipped silently."""
    n = clip.get("posts_today")
    if n is None:
        return
    if isinstance(n, (int, float)) and n < MAX_POSTS_PER_DAY:
        _pass(checks, "batas posting harian",
              f"{n:.0f} clips of this campaign today on this platform "
              f"(max {MAX_POSTS_PER_DAY}/day)")
    elif isinstance(n, (int, float)):
        _fail(checks, "batas posting harian",
              f"{n:.0f} clips already posted today (max "
              f"{MAX_POSTS_PER_DAY}/day per platform) — postpone to tomorrow")
    else:
        _fail(checks, "batas posting harian",
              f"posts_today is not a number: {n!r}")


def check_submit_window(clip: dict, checks: list) -> None:
    """15-hour submit window [teruji] (v2.3.0, universal 15-hour rule).

    Optional fields: views_now (int) + hours_since_post (number).
    Without both -> WARN (check manually before submitting).
    Below threshold & <15 hours -> FAIL (do not submit yet).
    Below threshold & >=15 hours -> FAIL (do NOT submit automatically —
    report the numbers to the repo owner, wait for a decision).
    Already >= threshold -> PASS.
    """
    views = clip.get("views_now")
    hours = clip.get("hours_since_post")
    if not isinstance(views, (int, float)) or not isinstance(
            hours, (int, float)):
        _warn(checks, "jendela submit 15 jam",
              "views_now / hours_since_post not filled — check manually: "
              f"submit ONLY if views >= {SUBMIT_MIN_VIEWS} within "
              f"{SUBMIT_WINDOW_HOURS} hours after posting")
        return
    if views >= SUBMIT_MIN_VIEWS:
        _pass(checks, "jendela submit 15 jam",
              f"{views:.0f} views within {hours:.1f} hours "
              f"(threshold {SUBMIT_MIN_VIEWS} views / "
              f"{SUBMIT_WINDOW_HOURS} hours) — may submit")
    elif hours < SUBMIT_WINDOW_HOURS:
        _fail(checks, "jendela submit 15 jam",
              f"only {views:.0f} views after {hours:.1f} hours "
              f"(threshold {SUBMIT_MIN_VIEWS} views / "
              f"{SUBMIT_WINDOW_HOURS} hours) — do NOT submit yet, "
              f"wait until the threshold is reached")
    else:
        _fail(checks, "jendela submit 15 jam",
              f"only {views:.0f} views after {hours:.1f} hours "
              f"(threshold {SUBMIT_MIN_VIEWS} views / "
              f"{SUBMIT_WINDOW_HOURS} hours) — 15 hours PASSED without "
              f"reaching the threshold: do NOT submit automatically, report "
              f"the numbers to the repo owner and wait for a decision")


def check_mumford(clip: dict, checks: list) -> None:
    """Mumford & Sons / Chris Stapleton specific rules [dari-repo]."""
    if clip.get("audio_live_kept") is True:
        _pass(checks, "audio live dipertahankan",
              "live audio NOT covered by music")
    else:
        _fail(checks, "audio live dipertahankan",
              "live audio covered/replaced — FORBIDDEN in this campaign")

    if clip.get("on_screen_text") is True:
        # CORRECTION 9 Dec 2026: live brief does NOT require a hook word
        # count — old "hook >= 5 words" rule was WRONG and removed.
        # hook_word_count is now only informative (if filled). NON-LYRIC
        # text is checked manually via C9 (script cannot inspect text).
        hook_words = clip.get("hook_word_count")
        if isinstance(hook_words, (int, float)):
            _pass(checks, "on-screen text ada (teks NON-LIRIK dicek manual, C9)",
                  f"on-screen text present; hook {hook_words} words (informative — "
                  f"no minimum-word rule)")
        else:
            _pass(checks, "on-screen text ada (teks NON-LIRIK dicek manual, C9)",
                  "on-screen text present")
    else:
        _fail(checks, "on-screen text ada (teks NON-LIRIK dicek manual, C9)",
              "no on-screen text")

    if clip.get("overlay_format_used") is True:
        _pass(checks, "format posting dari folder Overlays dipakai",
              "ClipShip_Overlays format REQUIRED in this campaign")
    else:
        _fail(checks, "format posting dari folder Overlays dipakai",
              "Overlays format REQUIRED — clips without it may be rejected")

    # Cross-platform ALLOWED (1x per platform); no restriction here.
    _pass(checks, "lintas platform diizinkan",
          "same clip allowed 1x per platform")


def check_ella(clip: dict, checks: list) -> None:
    """Ella Langley x Kameron Marlowe specific rules [dari-repo]."""
    if clip.get("on_screen_text") is True:
        _pass(checks, "on-screen text WAJIB di setiap klip",
              "text from the per-folder text list")
    else:
        _fail(checks, "on-screen text WAJIB di setiap klip",
              "without on-screen text = NOT PAID")

    platforms = clip.get("platforms", [])
    if isinstance(platforms, list) and len(platforms) == 1:
        _pass(checks, "1 klip = 1 platform saja",
              f"posted only on {platforms[0]}")
    else:
        _fail(checks, "1 klip = 1 platform saja",
              f"clip used on {len(platforms)} platforms "
              f"({', '.join(map(str, platforms))}) — cross-platform "
              "FORBIDDEN in this campaign")

    duration = clip.get("duration_sec")
    if isinstance(duration, (int, float)) and 15 <= duration <= 120:
        _pass(checks, "durasi dalam rentang tabel posting (15 dtk–2 mnt)",
              f"{duration} dtk")
    elif isinstance(duration, (int, float)) and duration >= MIN_DURATION_SEC:
        _pass(checks, "durasi dalam rentang tabel posting (15 dtk–2 mnt)",
              f"{duration} dtk — outside 15 dtk–2 min but above min "
              f"8 dtk; check brief (posting-table range, not a hard fail)")
    # Below min already fails in check_common; not repeated here.


def check_slash(clip: dict, checks: list) -> None:
    """Slash: brief locked until application approved [perlu-verifikasi]."""
    _fail(checks, "aturan campaign diketahui (brief terbuka)",
          "Slash is an apply-only campaign; rules, asset folder, hashtags, "
          "and duration are LOCKED until the application is approved — no "
          "checklist can be checked before then")


CAMPAIGN_CHECKERS = {
    "mumford": check_mumford,
    "ella": check_ella,
    "slash": check_slash,
}


def run_preflight(clip: dict, tracker_path=None, probe: bool = True,
                  now: datetime | None = None) -> dict:
    """Run all checks; return structured result.

    tracker_path: tracker CSV path (default: references/submission-
    tracker.csv in the skill folder). probe=False disables the real-file
    probe (file check skipped silently).
    """
    campaign = str(clip.get("campaign", "")).lower().strip()
    checks: list = []
    if campaign not in CAMPAIGN_CHECKERS:
        return {
            "campaign": campaign or "[not filled]",
            "passed": False,
            "checks": [{
                "item": "campaign dikenal",
                "passed": False,
                "detail": "campaign must be one of: "
                          + ", ".join(sorted(CAMPAIGN_CHECKERS)),
                "severity": "fail",
            }],
            "failed_items": ["campaign dikenal"],
            "warnings": [],
        }

    check_fact_freshness(clip, campaign, checks, now=now)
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
    # Manual parsing (not argparse) — kept so "--help" behavior stays:
    # treated as a clip.json path -> exit 2 + ERROR (locked by
    # test_scripts_smoke.py).
    args = list(sys.argv[1:] if argv is None else argv)
    as_json = "--json" in args
    no_probe = "--no-probe" in args
    tracker_path = None
    now = None
    rest: list = []
    i = 0
    while i < len(args):
        a = args[i]
        if a in ("--json", "--no-probe"):
            i += 1
            continue
        if a == "--tracker":
            if i + 1 >= len(args):
                print("ERROR: --tracker needs a CSV path", file=sys.stderr)
                return 2
            tracker_path = args[i + 1]
            i += 2
            continue
        if a.startswith("--tracker="):
            tracker_path = a.split("=", 1)[1]
            i += 1
            continue
        if a == "--now":
            if i + 1 >= len(args):
                print("ERROR: --now needs an ISO timestamp", file=sys.stderr)
                return 2
            try:
                now = parse_fact_time(args[i + 1])
            except ValueError as e:
                print(f"ERROR: invalid --now timestamp: {e}", file=sys.stderr)
                return 2
            i += 2
            continue
        if a.startswith("--now="):
            try:
                now = parse_fact_time(a.split("=", 1)[1])
            except ValueError as e:
                print(f"ERROR: invalid --now timestamp: {e}", file=sys.stderr)
                return 2
            i += 1
            continue
        rest.append(a)
        i += 1
    if len(rest) != 1:
        print("Usage: python3 preflight.py clip.json [--json] "
              "[--tracker tracker.csv] [--no-probe] [--now ISO-time]",
              file=sys.stderr)
        return 2
    try:
        with open(rest[0], encoding="utf-8") as f:
            clip = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        print(f"ERROR: cannot read {rest[0]}: {e}", file=sys.stderr)
        return 2

    result = run_preflight(clip, tracker_path=tracker_path,
                           probe=not no_probe, now=now)
    if as_json:
        print(json.dumps(result, indent=2, ensure_ascii=False))
    else:
        status = "LOLOS" if result["passed"] else "DITOLAK"
        n_pass = sum(1 for c in result["checks"]
                     if c["passed"] and c.get("severity") != "warn")
        n_warn = len(result["warnings"])
        print(f"Preflight [{result['campaign']}]: {status} "
              f"({n_pass} items passed, {len(result['failed_items'])} failed, "
              f"{n_warn} warnings)")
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
            print("WARNING — check manually before submitting: "
                  + "; ".join(result["warnings"]))
        if not result["passed"]:
            print("SUBMIT DITOLAK — fix the FAIL items above before submitting.")
    return 0 if result["passed"] else 1


if __name__ == "__main__":
    sys.exit(main())
