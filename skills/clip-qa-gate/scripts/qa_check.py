#!/usr/bin/env python3
"""qa_check.py — automatic QA gate before uploading a short-form clip.

Checks ONE rendered video file + (optionally) an ASS caption file and
moments.json, then writes a PASS/FAIL report (text + JSON + Markdown)
and a contact sheet (frames at seconds 0, 1, 3, middle, end) in the same
folder as the video. Since v0.2.0 there is also a platform-UI-overlay
contact sheet (`*_contact_sheet_ui.png`).

CHECK COUNTING DEFINITION (official v0.2.0 — closes Phase 0 finding §1.1.3):
  One check = one `check` name in the JSON output. `check_container`
  emits 5 names (audio_codec, durasi, resolusi, codec_pixfmt, fps) and
  `check_true_peak_and_clipping` emits 2 names (true_peak, clipping).
  A full v2 run = 14 names (not 16 as the v3 prompt said — verified
  empirically 4 Dec 2026: 14 names, PASS 14/14 in TESTING.md §3.1;
  "14 checks" in the prompt = this name count). A full v3 run = 20 names
  (14 old + 6 new: caption_pixels, caption_readability, ui_overlay,
  hook_auto, pacing, compliance). Checks whose input is not given are
  still emitted with SKIP status (not dropped), except contact_sheet
  with --no-contact-sheet. `total_checks` in JSON = number of check names.

Automatic checks [teruji — ffmpeg 8.1.2, 4 Dec 2026] (old):
  durasi, resolusi 1080x1920, codec H.264 + yuv420p, fps, audio AAC,
  blackdetect, freezedetect, silencedetect, loudness (ebur128),
  true peak + clipping (loudnorm stats / volumedetect),
  caption inside the safe zone (estimated from the ASS file — see
  check_ass()), moments.json structure (if given).

New v0.2.0 checks [teruji — ffmpeg 8.1.2 + PIL/numpy, 4 Dec 2026]:
  caption_pixels — measure the ACTUAL caption pixels in rendered frames
    (color threshold, NOT OCR — tesseract is not on this VM); measured
    glyph bottom edge vs the preset limit; measured line count.
  caption_readability — minimum font size (from ASS: cap height
    ≈ FontSize x 0,49 [teruji — caption-preset.md §4]), caption contrast
    against the background (from pixels), max 2 lines.
  ui_overlay — measured caption/hook bbox collisions with platform UI
    zones (TikTok/Reels/Shorts mocks, RESEARCH-2026-12 §1.2) + an overlay
    contact sheet for visual checking.
  hook_auto — hook heuristic (motion in the first 1s, hook text, audio
    onset <1s, not a black frame): result is WARN, not FAIL — the final
    score stays manual via the SKILL.md §5 rubric.
  pacing — calls skills/editing-advanced/scripts/pacing_report.py
    --video (scene detection): static shots >3s, dead air (via
    silencedetect, already FAIL in the old check), transition density.
    Result is WARN, not FAIL (scene threshold 0,4 [perlu-verifikasi] on
    real footage — do not make it a hard FAIL).
  compliance — campaign compliance from preflight-checklist.md (C3/C4/M1/
    E1/E3/E4/E5): campaign minimum duration, per-campaign watermark
    (Mumford: none only; Ella: none/clip-ship), required text, live
    audio, 1 clip = 1 platform (Ella). Needs --campaign (+ --clip-json
    if available).

A "muted-readable" hook frame CANNOT be fully judged automatically —
hook_auto is only a heuristic; final judgment stays manual via the
contact sheet + rubric in skills/clip-qa-gate/SKILL.md.

Caption preset contract (D6 — IDENTICAL to make_ass.py, do not change
one side only): --platform {shorts,tiktok,reels,auto} (default auto)
selects the preset: shorts -> shorts-only, tiktok/reels -> cross-post,
auto -> cross-post. An explicit --caption-preset WINS over --platform.
The --caption-preset default is now None (was cross-post) so explicit
vs platform-derived can be told apart; the end result is the same
(cross-post).

Dependencies: Python 3.10+ (stdlib) + ffmpeg/ffprobe on PATH. PIL +
numpy OPTIONAL (without them, caption_pixels/ui_overlay/contrast become
SKIP with a clear reason — ASS checks + contact sheet still run). pacing
needs pacing_report.py in this repo (missing -> SKIP).

Usage:
  python3 qa_check.py klip.mp4 [--ass caption.ass] [--moments moments.json]
      [--caption-preset cross-post|shorts-only] [--platform auto]
      [--campaign mumford|ella|slash] [--clip-json clip.json]
      [--required-text STRANGERS] [--out-dir DIR]

Exit: 0 = PASS (WARN allowed), 1 = FAIL (back to editing), 2 = error
(file missing / ffmpeg not found / probe failed).

Standards used (see ../../references/platform-specs.md):
  video 1080x1920 H.264 yuv420p AAC; loudness target -14 LUFS, true peak
  <= -1 dBTP; Shorts-only caption preset bottom edge y1500-1560 (PASS up
  to 1600) / cross-post <=1248.
"""

import argparse
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

# --- Default thresholds (changeable via flags; all [dari-repo] except
# --- those marked [teruji] below) ---
TARGET_LUFS = -14.0        # loudness target [dari-repo — common practice, not an official spec]
LOUDNESS_TOL = 2.0         # +/- LUFS tolerance [dari-repo]
MAX_TRUE_PEAK = -1.0       # dBTP [dari-repo]
MAX_VOLUME = -1.0          # dB — volumedetect max_volume, WARN threshold near clipping [dari-repo]
CLIP_FAIL_DB = -0.5        # dB — max_volume >= this = FAIL (samples at full-scale threshold) [dari-repo]
MIN_DURATION = 8.0         # seconds — Whop campaign minimum [dari-repo]
MAX_BLACK = 0.5            # seconds — longest tolerated black interval [dari-repo]
MAX_FREEZE = 1.0           # seconds — longest tolerated freeze interval [dari-repo]
MAX_SILENCE_GAP = 3.0      # seconds — longest single silence gap [dari-repo]
MAX_SILENCE_FRAC = 0.30    # fraction of duration allowed silent [dari-repo]
FPS_MIN, FPS_MAX = 24, 60  # [dari-repo]

PRESETS = {
    # maximum caption bottom edge (y) — see platform-specs.md §2.4
    "cross-post": 1248,    # publishes on >1 platform [dari-repo]
    "shorts-only": 1600,   # YouTube Shorts ONLY [dari-repo]
}
# Preset selection from target platform (D6 — IDENTICAL to make_ass.py):
# shorts -> shorts-only; tiktok/reels -> cross-post; auto -> cross-post.
PLATFORM_PRESETS = {
    "shorts": "shorts-only",
    "tiktok": "cross-post",
    "reels": "cross-post",
    "auto": "cross-post",
}
LINE_SPACING = 1.2  # line-height multiplier vs FontSize (libass estimate) [dari-repo]

# --- New v0.2.0 check thresholds ---
PIXEL_ROW_MIN = 25      # minimum candidate pixels per row (full 1080x1920 scale) [teruji]
PIXEL_DILATE_R = 6      # dark-mask dilation radius (px) — outline ~12 px [teruji]
PIXEL_OUTLINE = 12      # caption outline thickness (px) [teruji — caption-preset.md §4]
CAP_MIN_HEIGHT = 30     # minimum cap height (px, 1920-space) [teruji: FontSize 48 -> 26 px "too small"]
CAP_WARN_HEIGHT = 38    # cap height below this = WARN [teruji: FontSize 88 -> 43 px]
CAP_HEIGHT_RATIO = 0.49  # cap height ≈ FontSize x 0,49 [teruji — caption-preset.md §4: 88 -> 43 px]
CONTRAST_PASS = 3.0     # contrast ratio (WCAG large text 3:1) [dari-repo]
CONTRAST_WARN = 2.0     # below this = FAIL
MOTION_MIN = 2.0        # mean luma difference between frames 0/0,5/1s [teruji]
HOOK_LUMA_MIN = 16      # mean luma of the 0,5s frame below this = black [teruji]
AUDIO_ONSET_DB = -60.0  # first-1s max_volume above this = audio onset present [teruji]

# Platform UI zones (1080x1920) for the overlay mock + collision check
# [dari-repo — RESEARCH-2026-12 §1.2: ad templates + organic Shorts
# measurements Nov 2026 (Fernya); Reels bottom [perlu-verifikasi]].
UI_ZONES = {
    # Button columns use ORGANIC measurements (not ad templates):
    # TikTok right ~140 px (adchecklab 2026), Shorts right ~135 px
    # (Fernya, iOS Nov 2026). The TikTok ad template is stricter
    # (column x780-960) — the repo's standard caption chunk (4 words,
    # FontSize 88, ending ~x881) touches that template column but does
    # NOT hit the organic buttons; since this gate checks organic posts,
    # the organic numbers are used. Captions past x940 still FAIL.
    "shorts": [
        {"label": "top", "x": 0, "y": 0, "w": 1080, "h": 221},
        {"label": "right buttons", "x": 945, "y": 600, "w": 135, "h": 1020},
        {"label": "title+channel", "x": 48, "y": 1603, "w": 900, "h": 173},
        {"label": "tab bar", "x": 0, "y": 1824, "w": 1080, "h": 96},
    ],
    "tiktok": [
        {"label": "top", "x": 0, "y": 0, "w": 1080, "h": 240},
        {"label": "right buttons", "x": 940, "y": 840, "w": 140, "h": 720},
        {"label": "bottom caption", "x": 48, "y": 1260, "w": 732, "h": 326},
        {"label": "bottom nav", "x": 0, "y": 1800, "w": 1080, "h": 120},
    ],
    "reels": [
        {"label": "top", "x": 0, "y": 0, "w": 1080, "h": 269},
        {"label": "right buttons", "x": 960, "y": 900, "w": 120, "h": 700},
        {"label": "bottom", "x": 0, "y": 1500, "w": 1080, "h": 420},
    ],
}
# Overlay platform when --platform auto: TikTok (strictest — button column
# x780 + bottom caption y1260 bind cross-post; Reels/Shorts are looser).
OVERLAY_DEFAULT_PLATFORM = "tiktok"

# Campaign compliance rules (preflight-checklist.md §2-§5 [dari-repo]).
# Per-campaign watermark (C4): Mumford none only; Ella none/clip-ship.
# NOTE: the §1.1.1 UPGRADE-PLAN bug (preflight.py rejecting 'clip-ship')
# was fixed in Wave B (whop-clip-ship v2.1.0); this check still implements
# C4 directly from the checklist, and sync with preflight.py is guarded by
# tests/test_cross_skill_consistency.py.
CAMPAIGNS = ("mumford", "ella", "slash")
CAMPAIGN_MIN_DUR = {"mumford": 8.0, "ella": 8.0, "slash": 8.0}
CAMPAIGN_RECOMMENDED_MIN_DUR = {"ella": 15.0}  # E5: posting table 15s-2min
CAMPAIGN_REQUIRED_WORDS = {"ella": {"strangers"}, "mumford": set(), "slash": set()}
CAMPAIGN_WATERMARK_OK = {
    "mumford": {"none"},
    "ella": {"none", "clip-ship"},
    "slash": {"none"},
}

# Manual rubric (SKILL.md §5) — included in JSON so trackers know this
# score is NOT machine-filled. Binding threshold: total <18/30 or any
# item 0 -> back to editing.
RUBRIC_ITEMS = [
    "Hook (1-3s)", "Retention", "Caption", "Audio",
    "Originality", "Campaign compliance",
]


def run(cmd, timeout=600):
    """Run a command, return (returncode, stdout+stderr)."""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True,
                           timeout=timeout, errors="replace")
        return p.returncode, p.stdout + p.stderr
    except FileNotFoundError:
        return 127, f"command not found: {cmd[0]}"
    except subprocess.TimeoutExpired:
        return 124, f"timeout after {timeout}s: {' '.join(cmd)}"


def resolve_preset(preset, platform="auto"):
    """Pick the final preset: explicit --caption-preset wins over --platform.

    IDENTICAL to make_ass.resolve_preset (D6 contract — do not change one
    side only): preset=None (not given) -> preset from platform (default
    auto -> cross-post). A valid explicit preset -> used as-is.
    """
    if preset is not None:
        if preset not in PRESETS:
            raise ValueError(f"unknown preset: {preset}")
        return preset
    if platform not in PLATFORM_PRESETS:
        raise ValueError(f"unknown platform: {platform}")
    return PLATFORM_PRESETS[platform]


class Check:
    def __init__(self, name, status, detail, fix=""):
        self.name = name
        self.status = status  # PASS / FAIL / WARN / SKIP
        self.detail = detail
        self.fix = fix

    def as_dict(self):
        return {"check": self.name, "status": self.status,
                "detail": self.detail, "fix": self.fix}


def probe(video):
    rc, out = run(["ffprobe", "-v", "quiet", "-print_format", "json",
                   "-show_format", "-show_streams", video])
    if rc != 0:
        return None, f"ffprobe failed (rc={rc}): {out.strip()[:300]}"
    try:
        return json.loads(out), ""
    except json.JSONDecodeError as e:
        return None, f"ffprobe emitted invalid JSON: {e}"


def check_container(info):
    fmt = info.get("format", {})
    streams = info.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    checks = []
    if video is None:
        return [Check("video_stream", "FAIL", "no video stream",
                      "re-render — this file is not a video")], 0.0
    if audio is None:
        checks.append(Check("audio_stream", "FAIL", "no audio stream",
                            "re-render with audio; a clip without audio "
                            "does not pass QA"))
    else:
        codec = audio.get("codec_name", "?")
        if codec == "aac":
            checks.append(Check("audio_codec", "PASS", f"audio codec: {codec}"))
        else:
            checks.append(Check("audio_codec", "FAIL",
                                f"audio codec: {codec} (must be AAC)",
                                "re-encode audio to AAC "
                                "(-c:a aac -b:a 128k)"))
    dur = float(fmt.get("duration", 0) or 0)
    if dur <= 0:
        checks.append(Check("durasi", "FAIL", "duration unreadable from ffprobe",
                            "check the file — possibly a broken render"))
    elif dur < MIN_DURATION:
        checks.append(Check("durasi", "FAIL",
                            f"duration {dur:.2f}s < minimum {MIN_DURATION:.0f}s",
                            "lengthen the clip or pick a longer moment "
                            "window (campaign minimum 8 seconds)"))
    else:
        checks.append(Check("durasi", "PASS", f"duration {dur:.2f}s"))
    w, h = video.get("width"), video.get("height")
    if (w, h) == (1080, 1920):
        checks.append(Check("resolusi", "PASS", "1080x1920 (9:16)"))
    else:
        checks.append(Check("resolusi", "FAIL", f"resolution {w}x{h} (must be 1080x1920)",
                            "re-render with scale=1080:1920 + crop/pad "
                            "to 9:16 — do not stretch"))
    codec = video.get("codec_name", "?")
    pix = video.get("pix_fmt", "?")
    if codec == "h264" and pix == "yuv420p":
        checks.append(Check("codec_pixfmt", "PASS", f"{codec} + {pix}"))
    else:
        checks.append(Check("codec_pixfmt", "FAIL",
                            f"codec {codec} + pix_fmt {pix} (must be H.264 + yuv420p)",
                            "re-encode: -c:v libx264 -pix_fmt yuv420p "
                            "-movflags +faststart"))
    fps_s = video.get("avg_frame_rate", "0/1")
    try:
        num, den = fps_s.split("/")
        fps = float(num) / float(den) if float(den) else 0.0
    except (ValueError, ZeroDivisionError):
        fps = 0.0
    if fps <= 0:
        checks.append(Check("fps", "FAIL", "fps unreadable",
                            "check the file — possibly a broken render"))
    elif FPS_MIN <= fps <= FPS_MAX:
        checks.append(Check("fps", "PASS", f"{fps:.2f} fps"))
    else:
        checks.append(Check("fps", "WARN",
                            f"{fps:.2f} fps outside {FPS_MIN}-{FPS_MAX}",
                            "keep the source fps if possible; "
                            "fps <24 looks choppy, >60 wastes size"))
    return checks, dur


def _parse_intervals(out, prefix, dur):
    """Extract [(start, end, duration)] from ffmpeg detection filter logs.

    Two log-format traps [teruji — ffmpeg 8.1.2]:
    1. start/end/duration values are NOT always on one line: silencedetect
       writes silence_start on its own line, then silence_end |
       silence_duration on the next line (with a filter prefix between).
    2. freezedetect does NOT write freeze_end/freeze_duration when the
       freeze lasts to the end of the stream — only freeze_start is
       recorded. An interval without end closes at clip duration
       (dur - start).
    Tokens are therefore parsed sequentially (start/end/duration), not
    via a single three-field pattern.
    """
    tokens = re.findall(rf"{prefix}_(start|end|duration):\s*([\d.]+)", out)
    intervals = []
    pending = {}
    def flush():
        if "start" in pending:
            s = pending["start"]
            if "duration" in pending:
                d = pending["duration"]
            elif "end" in pending:
                d = pending["end"] - s
            else:
                d = max(dur - s, 0.0)
            intervals.append((s, s + d, d))
        pending.clear()
    for kind, val in tokens:
        if kind == "start" and pending:
            flush()
        try:
            pending[kind] = float(val)
        except ValueError:
            continue
    flush()
    return intervals


def check_black(video, dur):
    rc, out = run(["ffmpeg", "-hide_banner", "-i", video,
                   "-vf", "blackdetect=d=0.5:pic_th=0.98:pix_th=0.10",
                   "-an", "-f", "null", "-"])
    iv = _parse_intervals(out, "black", dur)
    if rc != 0 and not iv:
        return Check("blackdetect", "SKIP", f"filter failed to run (rc={rc})",
                     "check ffmpeg supports blackdetect; check frames manually")
    if not iv:
        return Check("blackdetect", "PASS", "no black frames >=0,5s")
    longest = max(d for _, _, d in iv)
    detail = f"{len(iv)} black intervals, longest {longest:.2f}s " \
             f"(first at {iv[0][0]:.2f}s)"
    if longest > MAX_BLACK:
        return Check("blackdetect", "FAIL", detail,
                     "cut the black segment / fix the wrong fade or "
                     "transition (see transitions.md — consecutive fade "
                     "in+out makes a black/white screen)")
    return Check("blackdetect", "WARN", detail,
                 "check whether the black is intentional (dip to black); "
                 "if not, cut it")


def check_freeze(video, dur):
    rc, out = run(["ffmpeg", "-hide_banner", "-i", video,
                   "-vf", "freezedetect=n=0.003:d=0.5",
                   "-an", "-f", "null", "-"])
    iv = _parse_intervals(out, "freeze", dur)
    if rc != 0 and not iv:
        return Check("freezedetect", "SKIP", f"filter failed to run (rc={rc})",
                     "check ffmpeg supports freezedetect; check frames manually")
    if not iv:
        return Check("freezedetect", "PASS", "no frozen frames >=0,5s")
    longest = max(d for _, _, d in iv)
    detail = f"{len(iv)} freeze intervals, longest {longest:.2f}s"
    if longest > MAX_FREEZE:
        return Check("freezedetect", "FAIL", detail,
                     "replace the frozen segment with moving footage / cut; "
                     "a static frame >1s reads to viewers as a stuck video")
    return Check("freezedetect", "WARN", detail,
                 "check whether the stillness is intentional (freeze frame); "
                 "if not, cut it")


def check_silence(video, dur):
    rc, out = run(["ffmpeg", "-hide_banner", "-i", video,
                   "-af", "silencedetect=noise=-50dB:d=0.5",
                   "-vn", "-f", "null", "-"])
    iv = _parse_intervals(out, "silence", dur)
    if rc != 0 and not iv:
        return Check("silencedetect", "SKIP", f"filter failed to run (rc={rc})",
                     "check ffmpeg supports silencedetect; listen manually")
    total = sum(d for _, _, d in iv)
    frac = total / dur if dur > 0 else 0
    longest = max((d for _, _, d in iv), default=0.0)
    detail = f"total silence {total:.2f}s ({frac:.0%} of duration), " \
             f"longest {longest:.2f}s"
    if frac > MAX_SILENCE_FRAC or longest > MAX_SILENCE_GAP:
        return Check("silencedetect", "FAIL", detail,
                     "cut the dead air (silencedetect) — keep only "
                     "intentional dramatic pauses; check source audio "
                     "was not lost in the render")
    if iv:
        return Check("silencedetect", "WARN", detail,
                     "listen to the silent gaps — if not dramatic pauses, "
                     "cut them")
    return Check("silencedetect", "PASS", "no silence >=0,5s")


def check_loudness(video):
    # ebur128: ffmpeg's built-in EBU R128 filter [teruji — in ffmpeg 8.1.2].
    # Its summary gives Integrated loudness (I) + LRA, but NOT True Peak
    # in ffmpeg 8.1.2 — True Peak comes from loudnorm below.
    rc, out = run(["ffmpeg", "-hide_banner", "-i", video, "-vn",
                   "-af", "ebur128=framelog=verbose", "-f", "null", "-"])
    m = re.search(r"Integrated loudness:\s*\n\s*I:\s*(-?[\d.]+)\s*LUFS", out)
    integrated = float(m.group(1)) if m else None
    if integrated is None:
        # Fallback: single-pass loudnorm, read input_i (source measurement).
        rc2, out2 = run(["ffmpeg", "-hide_banner", "-i", video, "-vn",
                         "-af", "loudnorm=print_format=json", "-f", "null", "-"])
        m2 = re.search(r'"input_i"\s*:\s*"(-?[\d.]+)"', out2)
        integrated = float(m2.group(1)) if m2 else None
        source = "loudnorm input_i (fallback — ebur128 gave no number)"
    else:
        source = "ebur128"
    if integrated is None:
        return (Check("loudness", "SKIP",
                      "cannot measure loudness (ebur128 + loudnorm failed)",
                      "measure manually with ffmpeg ebur128; do not upload "
                      "without a loudness number"), None)
    lo, hi = TARGET_LUFS - LOUDNESS_TOL, TARGET_LUFS + LOUDNESS_TOL
    detail = f"integrated {integrated:.1f} LUFS (target {TARGET_LUFS:.0f} " \
             f"+/-{LOUDNESS_TOL:.0f}, via {source})"
    if lo <= integrated <= hi:
        return Check("loudness", "PASS", detail), integrated
    return (Check("loudness", "FAIL", detail,
                  "re-normalize with two-pass loudnorm to -14 LUFS "
                  "(see loudnorm.sh in clip-production), then re-check"), integrated)


def check_true_peak_and_clipping(video):
    # loudnorm print_format=json gives input_tp (source true peak, dBTP)
    # [teruji — ffmpeg 8.1.2 prints input_tp JSON].
    rc, out = run(["ffmpeg", "-hide_banner", "-i", video, "-vn",
                   "-af", "loudnorm=print_format=json", "-f", "null", "-"])
    m = re.search(r'"input_tp"\s*:\s*"(-?[\d.]+)"', out)
    checks = []
    if m is None:
        checks.append(Check("true_peak", "SKIP",
                            "loudnorm gave no input_tp",
                            "check manually with loudnorm print_format=json; "
                            "do not upload without a true-peak number"))
    else:
        tp = float(m.group(1))
        detail = f"true peak {tp:.1f} dBTP (max {MAX_TRUE_PEAK:.0f} dBTP)"
        if tp <= MAX_TRUE_PEAK:
            checks.append(Check("true_peak", "PASS", detail))
        else:
            checks.append(Check("true_peak", "FAIL", detail,
                                "lower the gain / re-normalize with "
                                "true peak <= -1 dBTP (loudnorm TP=-1)"))
    # volumedetect: max_volume near 0 dB = digital clipping.
    rc, out = run(["ffmpeg", "-hide_banner", "-i", video, "-vn",
                   "-af", "volumedetect", "-f", "null", "-"])
    m = re.search(r"max_volume:\s*(-?[\d.]+)\s*dB", out)
    if m is None:
        checks.append(Check("clipping", "SKIP",
                            "volumedetect gave no max_volume",
                            "check manually with volumedetect"))
    else:
        mv = float(m.group(1))
        detail = f"max_volume {mv:.1f} dB (WARN >= {MAX_VOLUME:.0f} dB, " \
                 f"FAIL >= {CLIP_FAIL_DB:.1f} dB)"
        if mv < MAX_VOLUME:
            checks.append(Check("clipping", "PASS", detail))
        elif mv < CLIP_FAIL_DB:
            checks.append(Check("clipping", "WARN",
                                detail + " — approaching clipping",
                                "lower dialogue/SFX gain slightly and re-measure"))
        else:
            checks.append(Check("clipping", "FAIL", detail,
                                "audio clipping — lower gain, check SFX/music "
                                "ducking against dialogue, re-measure"))
    return checks

def _ass_sections(text):
    sections = {}
    current = None
    for line in text.splitlines():
        line = line.strip()
        if line.startswith("[") and line.endswith("]"):
            current = line[1:-1]
            sections[current] = []
        elif current is not None and line:
            sections[current].append(line)
    return sections


def _ass_time_to_sec(s):
    """ASS time 'H:MM:SS.cc' -> seconds (float); None if unparseable."""
    m = re.match(r"(\d+):(\d{2}):(\d{2})[.,](\d+)$", s.strip())
    if not m:
        return None
    h, mi, sec, cs = (int(m.group(i)) for i in range(1, 5))
    return h * 3600 + mi * 60 + sec + cs / 100.0


def _load_ass(ass_path):
    """Parse an ASS file -> (data, error_check).

    data = {"playres": (1080, 1920), "styles": {name: (fs, mv, al)},
            "events": [{"start","end","style","text","lines",
                        "has_pos_override","fontsize","marginv",
                        "alignment"}]}.
    error_check = FAIL Check if the file is missing / unreadable / wrong
    PlayRes / no Style — same as v2 (check_ass returns this).
    """
    if not os.path.exists(ass_path):
        return None, Check("caption_ass", "FAIL", f"ASS file not found: {ass_path}",
                           "generate ASS captions first (make_ass.py) or drop "
                           "the --ass flag if the clip truly has no captions")
    try:
        with open(ass_path, encoding="utf-8-sig") as f:
            text = f.read()
    except (OSError, UnicodeDecodeError) as e:
        return None, Check("caption_ass", "FAIL", f"ASS file unreadable: {e}",
                           "check the file encoding (must be UTF-8) and content")
    sec = _ass_sections(text)
    info = {}
    for line in sec.get("Script Info", []):
        if ":" in line:
            k, v = line.split(":", 1)
            info[k.strip()] = v.strip()
    try:
        prx, pry = int(info.get("PlayResX", "0")), int(info.get("PlayResY", "0"))
    except ValueError:
        prx = pry = 0
    if (prx, pry) != (1080, 1920):
        return None, Check("caption_ass", "FAIL",
                           f"PlayResX/Y = {prx}/{pry} (must be explicit 1080/1920)",
                           "regenerate the ASS with PlayResX=1080, PlayResY=1920 "
                           "— without this FontSize is not real pixels (libass quirk)")
    styles = {}
    fmt = None
    for line in sec.get("V4+ Styles", []) or sec.get("V4 Styles", []):
        if line.lower().startswith("format:"):
            fmt = [c.strip() for c in line.split(":", 1)[1].split(",")]
        elif line.lower().startswith("style:") and fmt:
            vals = [c.strip() for c in line.split(":", 1)[1].split(",")]
            d = dict(zip(fmt, vals))
            try:
                styles[d.get("Name", "")] = (
                    float(d.get("Fontsize", d.get("FontSize", "0"))),
                    float(d.get("MarginV", "0")),
                    int(float(d.get("Alignment", "2"))))
            except ValueError:
                continue
    if not styles:
        return None, Check("caption_ass", "FAIL",
                           "no parseable Style in the ASS file",
                           "check the [V4+ Styles] section — needs Format + Style "
                           "with FontSize and MarginV")
    fmt_e = None
    events = []
    for line in sec.get("Events", []):
        if line.lower().startswith("format:"):
            fmt_e = [c.strip() for c in line.split(":", 1)[1].split(",")]
        elif line.lower().startswith("dialogue:") and fmt_e:
            body = line.split(":", 1)[1]
            parts = body.split(",", len(fmt_e) - 1)
            if len(parts) < len(fmt_e):
                continue
            d = dict(zip(fmt_e, [p.strip() for p in parts]))
            txt = d.get("Text", "")
            style_name = d.get("Style", "Default")
            fs, mv, al = styles.get(style_name, next(iter(styles.values())))
            clean = re.sub(r"\{[^}]*\}", "", txt)
            events.append({
                "start": _ass_time_to_sec(d.get("Start", "0:00:00.00")),
                "end": _ass_time_to_sec(d.get("End", "0:00:00.00")),
                "style": style_name,
                "text": re.sub(r"\\[Nn]", " ", clean).strip(),
                "raw_text": txt,
                "lines": clean.count("\\N") + clean.count("\\n") + 1,
                "has_pos_override": bool(re.search(r"\\(pos|move|org)\s*\(", txt)),
                "fontsize": fs, "marginv": mv, "alignment": al,
            })
    return {"playres": (prx, pry), "styles": styles, "events": events}, None


def _ass_event_bottom(ev, pry=1920):
    """Estimated bottom edge of one ASS event (v2 logic — used by
    check_ass and as the pixel-measurement search band)."""
    block_h = ev["lines"] * ev["fontsize"] * LINE_SPACING
    al = ev["alignment"]
    if al in (7, 8, 9):
        return ev["marginv"] + block_h, block_h
    if al in (4, 5, 6):
        return pry / 2 + block_h / 2, block_h
    return pry - ev["marginv"], block_h


def check_ass(ass_path, preset):
    """Check ASS captions against the safe-zone preset.

    HONEST METHOD (read this): this check is an ESTIMATE from the ASS file
    [dari-repo]:
      bottom-aligned (Alignment 1/2/3): bottom edge = PlayResY - MarginV
      top-aligned (Alignment 7/8/9): bottom edge = MarginV + block height
      center-aligned (Alignment 4/5/6): bottom edge = PlayResY/2 + height/2
      block height = line count x FontSize x 1,2 (libass line spacing)
    Only BOTTOM-aligned events count toward the caption preset limit
    (shorts-only y1560 / cross-post y1248) — top-aligned events (e.g. hook
    text) are reported separately and WARNed if their bottom edge > y600
    (heuristic [dari-repo]: hook too low, may hit the subject).
    This estimate is right when PlayResX/Y is explicit 1080/1920 and the
    style is used as-is (no \\pos/\\move/\\fs override per line).
    With position overrides, the estimate can be wrong — certainty comes
    from PIXEL MEASUREMENT (caption_pixels check) + frame checks (contact
    sheet + watch on a phone).
    A \\pos/\\move override on a Dialogue makes this check SKIP that
    line with a clear reason.
    """
    data, err = _load_ass(ass_path)
    if err is not None:
        return err
    events = data["events"]
    worst_bottom, worst_lines, n_events, n_pos_override = 0, 0, 0, 0
    n_top, worst_top_bottom = 0, 0
    for ev in events:
        n_events += 1
        if ev["has_pos_override"]:
            n_pos_override += 1
            continue
        if ev["alignment"] in (7, 8, 9):
            n_top += 1
            bottom, _ = _ass_event_bottom(ev)
            worst_top_bottom = max(worst_top_bottom, bottom)
        else:
            bottom, _ = _ass_event_bottom(ev)
            worst_bottom = max(worst_bottom, bottom)
        worst_lines = max(worst_lines, ev["lines"])
    if n_events == 0:
        return Check("caption_ass", "FAIL", "ASS file contains no Dialogue",
                     "generate captions from the transcript (make_ass.py) — "
                     "a clip without captions does not pass QA")
    limit = PRESETS[preset]
    detail = (f"{n_events} Dialogue, estimated caption bottom edge "
              f"(bottom-aligned) y{worst_bottom:.0f} (preset {preset} limit: "
              f"y{limit}), max {worst_lines} lines/event")
    if n_top:
        detail += (f"; {n_top} top-aligned events (hook) — estimated bottom "
                   f"edge y{worst_top_bottom:.0f} (not counted toward the "
                   f"caption limit)")
    if n_pos_override:
        detail += f"; {n_pos_override} lines have \\pos/\\move overrides " \
                  f"(excluded from the estimate — check frames manually)"
    if worst_lines > 2:
        return Check("caption_ass", "FAIL",
                     detail + " — an event has >2 lines",
                     "split captions to max 2 lines / 3-5 words per chunk "
                     "(re-chunk in make_ass.py)")
    if worst_bottom > limit:
        return Check("caption_ass", "FAIL", detail,
                     f"caption outside the {preset} preset safe zone — raise "
                     f"the style MarginV (bottom edge = 1920 - MarginV) or "
                     f"use the shorts-only preset if the clip publishes "
                     f"ONLY on Shorts; then check frames in the contact sheet")
    warn_top = worst_top_bottom > 600
    status = "WARN" if (n_pos_override or warn_top) else "PASS"
    fix = ""
    if n_pos_override:
        fix += ("check contact-sheet frames for position-override lines. ")
    if warn_top:
        fix += ("top-aligned hook text too low (bottom edge "
                f"y{worst_top_bottom:.0f} > y600) — raise its position "
                "(smaller MarginV) so it does not hit the subject.")
    return Check("caption_ass", status,
                 detail + " — ESTIMATE from the ASS file, not a pixel "
                 "measurement; certainty from the caption_pixels check", fix)


def check_moments(path, dur):
    if not os.path.exists(path):
        return Check("moments_json", "FAIL", f"file not found: {path}",
                     "generate moments.json from youtube-clipping or "
                     "drop the --moments flag")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        return Check("moments_json", "FAIL", f"invalid moments.json: {e}",
                     "fix the JSON — needs a list/dict with start, end, "
                     "score, alasan, hook, layout, risiko_hak_cipta")
    items = data if isinstance(data, list) else data.get("moments", data.get("candidates", []))
    if not isinstance(items, list) or not items:
        return Check("moments_json", "FAIL",
                     "moments.json contains no moment candidate list",
                     "fill with 5-10 ranked candidates (start, end, score, "
                     "alasan, hook, layout, risiko_hak_cipta)")
    required = ("start", "end", "score", "alasan", "hook", "layout", "risiko_hak_cipta")
    bad = [i for i, it in enumerate(items)
           if not isinstance(it, dict) or any(k not in it for k in required)]
    oob = [i for i, it in enumerate(items)
           if isinstance(it, dict) and isinstance(it.get("start"), (int, float))
           and isinstance(it.get("end"), (int, float))
           and (it["start"] < 0 or it["end"] > dur + 0.5 or it["end"] <= it["start"])]
    if bad:
        return Check("moments_json", "FAIL",
                     f"{len(bad)} of {len(items)} candidates lack required "
                     f"fields {required}",
                     "complete each candidate's fields (see youtube-clipping)")
    if oob:
        return Check("moments_json", "WARN",
                     f"{len(oob)} candidates have start/end outside the clip "
                     f"duration ({dur:.1f}s) — the clip may be cut from another window",
                     "match the clip window to the chosen candidate")
    return Check("moments_json", "PASS",
                 f"{len(items)} candidates, all have the required fields; "
                 f"no start/end outside the duration")


def probe_video_duration(video):
    """Video stream duration (seconds) — NOT container duration.

    Format duration (container, includes audio) can be longer than the
    video: the last frame is cut by frame quantization (example [teruji
    — e2e 4 Dec 2026]: format 9,80s vs video 9,667s). Use video duration
    for frame times so end-frame extraction does not fail.
    """
    rc, out = run(["ffprobe", "-v", "error", "-select_streams", "v:0",
                   "-show_entries", "stream=duration",
                   "-of", "csv=p=0", video])
    try:
        return float(out.strip().splitlines()[0])
    except (ValueError, IndexError):
        return 0.0


def _contact_times(dur, video):
    """Times of the 5 contact-sheet frames: 0, 1, 3, middle, end."""
    vdur = probe_video_duration(video)
    base = min(dur, vdur) if vdur > 0 else dur
    return sorted({0.0, 1.0, 3.0, base / 2, max(base - 0.15, 0.0)})


def make_contact_sheet(video, dur, out_png):
    """Extract frames at seconds 0, 1, 3, middle, end, join into a 5x1 tile.

    Hook frames (0/1/3s) are on this sheet — judge manually whether the
    hook is muted-readable (SKILL.md rubric); do not rely on automatic
    checks.
    """
    times = _contact_times(dur, video)
    tmpdir = out_png + ".frames"
    os.makedirs(tmpdir, exist_ok=True)
    frames = []
    try:
        for i, t in enumerate(times):
            fp = os.path.join(tmpdir, f"f{i}.png")
            rc, out = run(["ffmpeg", "-hide_banner", "-y", "-ss", f"{t:.3f}",
                           "-i", video, "-frames:v", "1", fp])
            if rc != 0 or not os.path.exists(fp):
                return None, f"frame extraction at t={t:.2f}s failed (rc={rc})"
            frames.append(fp)
        inputs = []
        for fp in frames:
            inputs += ["-i", fp]
        # Do NOT use the `tile=5x1` filter without input labels: unlabeled
        # tile reads only the FIRST input (1 frame + 4 black slots)
        # [teruji — e2e 4 Dec 2026: a 5400x1920 sheet but only the first
        # tile held a frame]. Use hstack with explicit labels per input.
        filt = "".join(f"[{i}:v]" for i in range(len(frames))) + \
            f"hstack=inputs={len(frames)}"
        rc, out = run(["ffmpeg", "-hide_banner", "-y", *inputs,
                       "-filter_complex", filt,
                       "-frames:v", "1", out_png])
        if rc != 0 or not os.path.exists(out_png):
            return None, f"tile join failed (rc={rc}): {out.strip()[-200:]}"
        return out_png, f"frames at seconds {', '.join(f'{t:.1f}' for t in times)}"
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


# ===========================================================================
# New v0.2.0 checks — pixel measurement, readability, hook, pacing, overlay, compliance
# ===========================================================================

def _pil_numpy():
    """Import PIL + numpy if present; return (Image, np) or (None, None).

    NOT OCR: tesseract is not on this VM (checked 4 Dec 2026) — the pixel
    measurement below uses luma threshold + outline proximity, not letter
    recognition. Do not claim OCR anywhere.
    """
    try:
        from PIL import Image
        import numpy as np
        return Image, np
    except ImportError:
        return None, None


def _extract_frame_gray(video, t, tmpdir, width=None):
    """Extract one frame -> numpy luma array (or None on failure).

    width: if set, the frame is scaled to that width (saves RAM for the
    hook motion check); if None, native resolution (for caption pixel
    measurement).
    """
    Image, np = _pil_numpy()
    if Image is None:
        return None
    fp = os.path.join(tmpdir, f"px_{t:.2f}.png")
    cmd = ["ffmpeg", "-hide_banner", "-y", "-v", "error",
           "-ss", f"{t:.3f}", "-i", video, "-frames:v", "1"]
    if width:
        cmd += ["-vf", f"scale={width}:-2"]
    cmd += [fp]
    rc, _ = run(cmd, timeout=120)
    if rc != 0 or not os.path.exists(fp):
        return None
    try:
        return np.asarray(Image.open(fp).convert("L")).astype(np.int16)
    except (OSError, ValueError):
        return None


def _dilate(mask, np, r):
    """Binary dilation radius r WITHOUT edge wrap (np.roll wraps edges —
    do not use it: right-edge pixels would 'leak' to the left edge)."""
    h, w = mask.shape
    padded = np.pad(mask, r, mode="constant", constant_values=False)
    out = np.zeros_like(mask)
    for dy in range(2 * r + 1):
        for dx in range(2 * r + 1):
            out |= padded[dy:dy + h, dx:dx + w]
    return out


def _glyph_x_range(cand, groups, y0, x0, np):
    """Glyph x-range from the candidate mask (DEFECT-2, Dec 2026).

    `cand`: candidate mask (bright near dark) in the band; `groups`: list
    of kept glyph-row (top, bottom) pairs (frame coordinates);
    `y0`/`x0`: band offsets. Return frame-coordinate (xmin, xmax), or
    None if no column passes.

    Only glyph-bearing columns: per group, a column passes if it has
    >= max(5, 15% of group height) candidate pixels in that group's rows.
    The 15% threshold + 5 px floor: curved letter-edge columns ('s'/'y'
    in frame A3 220-230, t=1,69) have 4-8 px/column — true edges (x300:
    8 px, x780: 6 px) pass, while animal-fur columns in the same frame
    have only <= 4 px/column (x920-1023) and are dropped. Then the
    densest column cluster is taken (gap <= 32 px = ~17 px word spacing
    + curved letter edges) — background clumps that happen to pass the
    threshold but sit far from the text are still dropped. Without this
    step that frame's x_range was (300,1023) though the text ends at
    x~781 (PIL prediction x299-781) -> false ui_overlay FAIL; after the
    fix (300,780).
    """
    supported = np.zeros(cand.shape[1], dtype=bool)
    for a, b in groups:
        height = b - a + 1
        threshold = max(5, int(round(0.15 * height)))
        cols = cand[a - y0:b - y0 + 1].sum(axis=0)
        supported |= cols >= threshold
    xs = np.where(supported)[0]
    if len(xs) == 0:
        return None
    clusters = []
    start = prev = int(xs[0])
    for v in (int(v) for v in xs[1:]):
        if v - prev <= 32:
            prev = v
        else:
            clusters.append((start, prev))
            start = prev = v
    clusters.append((start, prev))
    # Densest cluster (most supporting columns) — text is far denser
    # than scattered background clumps.
    def _support(a, b):
        return int(supported[a:b + 1].sum())
    a, b = max(clusters, key=lambda c: (_support(*c), c[1] - c[0]))
    return (a + x0, b + x0)


def analyze_caption_band(gray, y0, y1, np, x0=40, x1=1040):
    """Detect text rows in one frame band (luma array, frame pixels).

    Method [teruji — 4 Dec 2026, caption 'Halo semua ini momen' over
    1080x1920 testsrc vs a no-caption control]:
    caption = WHITE glyphs (luma >200) with a BLACK outline (luma <60,
    ~12 px). Candidate pixels = bright pixels with a dark pixel within a
    6 px radius (the outline). Rows with >=25 candidates/row are grouped
    (gap <=3 rows); groups whose pixel total is <25% of the largest group
    are dropped (outline-halo artifacts on busy backgrounds). The band is
    narrowed from the ASS estimate (not the whole frame) so other bright
    objects are not counted. The reported bottom edge = the lowest glyph
    row, INCLUDING descenders (letters g/j/p/q/y) — tested: 'oke lanjut
    lagi gas' measured y1240 vs y1222 without descenders; both <= the
    cross-post limit y1248.
    Return dict {groups, bottom, lines, core_height, glyph_luma,
    outline_luma, bg_luma, contrast}, or None if there are no groups.
    All y in frame pixels.

    x_range (DEFECT-2, Dec 2026): ONLY glyph-bearing columns — a column
    passes if it has >= max(5, 15% of group height) candidate pixels in
    that group's rows, then the densest column cluster is taken (gap
    <= 32 px = word spacing). Bright background pixels (animal fur) on
    the same rows as the text but scattered (frame A3 220-230, t=1,69:
    the text 'so it's very, very' ends at x~781 but fur columns at
    x920-1023 were counted -> x_range (300,1023) -> false ui_overlay
    FAIL) are excluded: those fur columns are <= 4 px/column, and their
    clump is 140 px from the text. The old way (all candidate columns in
    the first-to-last group span) counted that fur.
    """
    h, w = gray.shape
    y0, y1 = max(0, int(y0)), min(h, int(y1))
    x0, x1 = max(0, int(x0)), min(w, int(x1))
    if y1 - y0 < 5 or x1 - x0 < 20:
        return None
    sx = w / 1080.0  # width scale vs the 1080x1920 reference frame
    row_min = max(10, int(round(PIXEL_ROW_MIN * sx)))
    band = gray[y0:y1, x0:x1]
    bright = band > 200
    dark = band < 60
    # Glyph edges: bright pixels with a dark pixel within a 6 px radius
    # (the outline). Deliberately NO fill step: filling from the edges
    # also expands outline-halo artifacts below glyphs (tested: a 'g'
    # descender event measured y1255, not the correct y1240) — edges
    # alone were exact on every real event tested.
    cand = bright & _dilate(dark, np, max(1, int(round(PIXEL_DILATE_R * sx))))
    rows = cand.sum(axis=1)
    nz = np.where(rows >= row_min)[0]
    if len(nz) == 0:
        return None
    groups = []
    s = p = int(nz[0])
    for v in (int(v) for v in nz[1:]):
        if v - p <= 3:
            p = v
        else:
            groups.append((s + y0, p + y0))
            s = p = v
    groups.append((s + y0, p + y0))
    # Candidate-pixel total per group; drop small groups (outline halo).
    scored = []
    for a, b in groups:
        total = int(cand[a - y0:b - y0 + 1].sum())
        scored.append((a, b, total))
    biggest = max(t for _, _, t in scored)
    kept = [(a, b, t) for a, b, t in scored if t >= 0.25 * biggest]
    if not kept:
        return None
    a0, b1 = kept[0][0], kept[-1][1]
    # Core height: dense rows (>=50% of the largest group's row peak) —
    # supporting readability evidence (not a verdict decider).
    peak = int(rows.max())
    core_rows = np.where(rows >= 0.5 * peak)[0]
    core_height = int(core_rows.max() - core_rows.min() + 1) if len(core_rows) else 0
    # Contrast: glyph (90th-percentile luma in bbox) vs background (median
    # of a 30 px ring outside the bbox) vs outline (10th percentile).
    # Score = max(glyph/background ratio, background/outline ratio) —
    # text is readable if the glyph OR its outline stands out from the
    # background (that is the black outline's job).
    sub = gray[a0:b1 + 1, x0:x1]
    flat = np.sort(sub.flatten())
    glyph_luma = float(flat[int(0.90 * (len(flat) - 1))]) / 255.0
    outline_luma = float(flat[int(0.10 * (len(flat) - 1))]) / 255.0
    ring_top = gray[max(0, a0 - 30):max(0, a0 - 5), x0:x1]
    ring_bot = gray[b1 + 6:min(h, b1 + 36), x0:x1]
    ring = np.concatenate([ring_top.flatten(), ring_bot.flatten()]) \
        if ring_top.size and ring_bot.size else None
    bg_luma = float(np.median(ring)) / 255.0 if ring is not None and ring.size else 0.5

    def _ratio(l1, l2):
        hi, lo = max(l1, l2), min(l1, l2)
        return (hi + 0.05) / (lo + 0.05)

    contrast = max(_ratio(glyph_luma, bg_luma), _ratio(bg_luma, outline_luma))
    xs = _glyph_x_range(cand, [(a, b) for a, b, _ in kept], y0, x0, np)
    return {
        "groups": [(a, b) for a, b, _ in kept],
        "bottom": int(b1), "top": int(a0),
        "lines": len(kept), "core_height": core_height,
        "x_range": xs,
        "glyph_luma": round(glyph_luma, 3), "outline_luma": round(outline_luma, 3),
        "bg_luma": round(bg_luma, 3), "contrast": round(contrast, 2),
    }


def measure_caption_pixels(video, ass_data, preset, dur):
    """Measure the actual caption pixels in rendered frames.

    Sample max 3 bottom-aligned events (first/middle/last) + 1 hook event
    (if any): extract a frame mid-event, detect the band around the ASS
    estimate, measure the glyph bottom edge. All y returned in
    1080x1920 space (scaled if the video is not 1080x1920).
    Return (measurement, error) — measurement None if PIL/numpy is
    missing or no event can be measured; error = the reason.
    """
    Image, np = _pil_numpy()
    if Image is None:
        return None, "PIL/numpy not installed — pixel measurement skipped"
    events = [e for e in ass_data["events"]
              if e["start"] is not None and e["end"] is not None
              and not e["has_pos_override"]]
    bottom_events = [e for e in events if e["alignment"] not in (7, 8, 9)]
    hook_events = [e for e in events if e["alignment"] in (7, 8, 9)]
    if not bottom_events and not hook_events:
        return None, "no ASS events without position overrides to measure"
    sampled = []
    if bottom_events:
        idx = sorted({0, len(bottom_events) // 2, len(bottom_events) - 1})
        sampled = [bottom_events[i] for i in idx]
    tmpdir = tempfile.mkdtemp(prefix="qa_px_")
    try:
        frame0 = _extract_frame_gray(video, 0.0, tmpdir)
        if frame0 is None:
            return None, "frame extraction failed (ffmpeg cannot read the video)"
        fh, fw = frame0.shape
        # Coordinate scaling: ASS estimates are in 1080x1920 space; frames
        # can be smaller (e.g. 540x960 in tests). to_frame = fh/1920 (not
        # 1920/fh — the inverse puts the band outside the frame!).
        to_frame_y, to_frame_x = fh / 1920.0, fw / 1080.0
        to_1920_y, to_1920_x = 1920.0 / fh, 1080.0 / fw
        results, hook_result = [], None
        for ev in sampled:
            t = min(max((ev["start"] + ev["end"]) / 2, 0.05), max(dur - 0.05, 0.05))
            gray = _extract_frame_gray(video, t, tmpdir)
            if gray is None:
                continue
            est_bottom, block_h = _ass_event_bottom(ev)
            y0 = (est_bottom - block_h - 60) * to_frame_y
            y1 = (est_bottom + 60) * to_frame_y
            res = analyze_caption_band(gray, y0, y1, np,
                                       x0=int(40 * to_frame_x),
                                       x1=int(1040 * to_frame_x))
            if res is None:
                continue
            res["t"] = round(t, 2)
            res["bottom_1920"] = int(round(res["bottom"] * to_1920_y))
            res["top_1920"] = int(round(res["top"] * to_1920_y))
            res["core_height_1920"] = int(round(res["core_height"] * to_1920_y))
            results.append(res)
        if hook_events:
            ev = hook_events[0]
            t = 1.0 if dur > 1.5 else min(max((ev["start"] + ev["end"]) / 2, 0.05), dur - 0.05)
            gray = _extract_frame_gray(video, t, tmpdir)
            if gray is not None:
                est_bottom, block_h = _ass_event_bottom(ev)
                y0 = (ev["marginv"] - 40) * to_frame_y
                y1 = (est_bottom + 40) * to_frame_y
                res = analyze_caption_band(gray, y0, y1, np,
                                           x0=int(40 * to_frame_x),
                                           x1=int(1040 * to_frame_x))
                if res is not None:
                    res["t"] = round(t, 2)
                    res["bottom_1920"] = int(round(res["bottom"] * to_1920_y))
                    res["top_1920"] = int(round(res["top"] * to_1920_y))
                    hook_result = res
        if not results and hook_result is None:
            return None, ("no text detected in pixels on the sampled "
                          "frames — make sure captions are burned into the "
                          "video (render_clip burns the ASS); if the clip "
                          "truly has no burned captions, judge manually "
                          "from the contact sheet")
        bottom_1920 = max((r["bottom_1920"] for r in results), default=None)
        lines_max = max([r["lines"] for r in results] +
                        ([hook_result["lines"]] if hook_result else [0]))
        contrast = next((r["contrast"] for r in results if r.get("contrast")), None)
        return {
            "events": results, "hook": hook_result,
            "bottom_1920": bottom_1920,
            "lines_max": lines_max, "contrast": contrast,
            "method": ("luma threshold (bright >200 near dark <60, radius "
                       "6 px) in the ASS-estimated band — NOT OCR"),
        }, None
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def check_caption_pixels(measurement, preset, error=None):
    """caption_pixels check from pixel-measurement results (or SKIP/WARN)."""
    limit = PRESETS[preset]
    if measurement is None:
        if error and "not installed" in error:
            return Check("caption_pixels", "SKIP", error,
                         "install PIL + numpy, or rely on the ASS estimate "
                         "(caption_ass) + manual frame checks")
        return Check("caption_pixels", "WARN",
                     error or "pixel measurement produced no data",
                     "check contact-sheet frames manually — make sure "
                     "captions are burned into the video (not just an ASS file)")
    bottom = measurement["bottom_1920"]
    if bottom is None:
        return Check("caption_pixels", "WARN",
                     "only hook text detected in pixels; bottom-aligned "
                     "captions not detected — check frames manually",
                     "make sure bottom-aligned caption events exist in the "
                     "clip range and captions are burned in")
    detail = (f"measured glyph bottom edge y{bottom} (preset {preset} "
              f"limit: y{limit}), {measurement['lines_max']} measured lines, "
              f"contrast {measurement['contrast']} — {measurement['method']}")
    if measurement["lines_max"] > 2:
        return Check("caption_pixels", "FAIL",
                     detail + " — >2 text lines measured in pixels",
                     "split captions to max 2 lines (re-chunk "
                     "in make_ass.py)")
    if bottom > limit:
        return Check("caption_pixels", "FAIL", detail,
                     f"measured caption outside the {preset} preset safe "
                     f"zone — raise MarginV (bottom edge = 1920 - MarginV) "
                     f"or use the shorts-only preset if the clip publishes "
                     f"ONLY on Shorts; then re-measure")
    return Check("caption_pixels", "PASS", detail)


def check_readability(ass_data, measurement):
    """Readability check: minimum font size, contrast, max 2 lines.

    Size from ASS (cap height ≈ FontSize x 0,49 — exact with explicit
    PlayRes, same as rendered); contrast from pixels if measured (if
    not, contrast is skipped with a note — status from size + lines only).
    """
    events = [e for e in ass_data["events"] if not e["has_pos_override"]]
    if not events:
        return Check("caption_readability", "SKIP",
                     "no ASS events without position overrides",
                     "judge readability manually from the contact sheet")
    max_lines = max(e["lines"] for e in events)
    min_fs = min(e["fontsize"] for e in events)
    cap_h = min_fs * CAP_HEIGHT_RATIO
    parts = [f"estimated cap height {cap_h:.0f} px (FontSize {min_fs:.0f} "
             f"x 0,49; minimum {CAP_MIN_HEIGHT} px)",
             f"max {max_lines} lines/event"]
    contrast = measurement.get("contrast") if measurement else None
    if contrast is not None:
        parts.append(f"measured contrast {contrast} (pass >= {CONTRAST_PASS})")
    else:
        parts.append("contrast not measured in pixels (captions not "
                     "burned in / no PIL) — check visually on a phone")
    detail = "; ".join(parts)
    fails, warns, fixes = [], [], []
    if max_lines > 2:
        fails.append("an event has >2 lines")
        fixes.append("split captions to max 2 lines / 3-5 words per chunk")
    if cap_h < CAP_MIN_HEIGHT:
        fails.append(f"cap height {cap_h:.0f} px < {CAP_MIN_HEIGHT} px")
        fixes.append(f"raise FontSize (currently {min_fs:.0f}; FontSize 88 "
                     f"-> cap ~43 px [teruji])")
    elif cap_h < CAP_WARN_HEIGHT:
        warns.append(f"cap height {cap_h:.0f} px below {CAP_WARN_HEIGHT} px")
        fixes.append("consider a larger FontSize for small phones")
    if contrast is not None:
        if contrast < CONTRAST_WARN:
            fails.append(f"contrast {contrast} < {CONTRAST_WARN}")
            fixes.append("use a thicker black outline / move captions to a "
                         "dark background area / change the text color")
        elif contrast < CONTRAST_PASS:
            warns.append(f"contrast {contrast} below {CONTRAST_PASS}")
            fixes.append("check readability on a small phone over busy footage")
    if fails:
        return Check("caption_readability", "FAIL", detail + " — " + "; ".join(fails),
                     "; ".join(fixes))
    if warns:
        return Check("caption_readability", "WARN", detail + " — " + "; ".join(warns),
                     "; ".join(fixes))
    return Check("caption_readability", "PASS", detail)


def _mean_abs_diff(a, b, np):
    """Mean luma difference of two frames (numpy arrays) — motion measure."""
    if a is None or b is None or a.shape != b.shape:
        return None
    return float(np.abs(a.astype(np.float32) - b.astype(np.float32)).mean())


def _audio_onset_db(video):
    """First-1s max_volume (dB); None if unmeasurable."""
    rc, out = run(["ffmpeg", "-hide_banner", "-i", video, "-t", "1", "-vn",
                   "-af", "volumedetect", "-f", "null", "-"])
    m = re.search(r"max_volume:\s*(-?[\d.]+|-\s*inf)\s*dB", out)
    if m is None:
        return None
    try:
        return float(m.group(1))
    except ValueError:
        return None


def check_hook_auto(video, ass_data, moments_path, dur, measurement):
    """Automatic hook check (HEURISTIC — result is WARN, not FAIL).

    4 sub-signals in the first 1s: (1) motion/visual change between
    frames 0/0,5/1s; (2) hook text present (ASS 0-3s / moments.json /
    detected in pixels); (3) audio onset <1s; (4) not a black/logo frame
    (0,5s frame luma + motion present — a static logo fails the motion
    signal). PASS if all four are present; otherwise WARN with the list
    of missing signals. The final hook score STAYS manual (SKILL.md §5
    rubric — the heuristic cannot judge whether the hook is interesting,
    only whether something is there in the first second).
    """
    Image, np = _pil_numpy()
    signals = {}
    tmpdir = tempfile.mkdtemp(prefix="qa_hook_")
    try:
        if np is not None:
            f0 = _extract_frame_gray(video, 0.0, tmpdir, width=270)
            f05 = _extract_frame_gray(video, 0.5, tmpdir, width=270)
            f1 = _extract_frame_gray(video, 1.0, tmpdir, width=270)
            d1 = _mean_abs_diff(f0, f05, np)
            d2 = _mean_abs_diff(f05, f1, np)
            diffs = [d for d in (d1, d2) if d is not None]
            signals["motion"] = (max(diffs) > MOTION_MIN) if diffs else None
            signals["motion_detail"] = (
                f"frame-to-frame luma difference {max(diffs):.1f} (threshold {MOTION_MIN})"
                if diffs else "frames could not be extracted")
            signals["luma05"] = float(f05.mean()) if f05 is not None else None
        else:
            signals["motion"] = None
            signals["motion_detail"] = "no PIL/numpy — motion not measured"
            signals["luma05"] = None
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    # (2) hook text: ASS event 0-3s, or moments.json, or pixels.
    hook_text_sources = []
    if ass_data is not None:
        if any(e["start"] is not None and e["start"] < 3.0 and e["text"]
               for e in ass_data["events"]):
            hook_text_sources.append("ASS 0-3s")
    if moments_path and os.path.exists(moments_path):
        try:
            with open(moments_path, encoding="utf-8") as f:
                mdata = json.load(f)
            items = mdata if isinstance(mdata, list) else mdata.get("moments", [])
            if any(isinstance(it, dict) and it.get("hook") for it in items):
                hook_text_sources.append("moments.json")
        except (OSError, json.JSONDecodeError):
            pass
    if measurement and measurement.get("hook"):
        hook_text_sources.append("pixels (detected in the 1s frame)")
    signals["hook_text"] = bool(hook_text_sources)
    # (3) audio onset <1s.
    onset = _audio_onset_db(video)
    signals["onset_audio"] = (onset is not None and onset > AUDIO_ONSET_DB)
    signals["onset_detail"] = (f"first-1s max_volume {onset:.1f} dB"
                               if onset is not None else "first-1s audio unmeasurable")
    # (4) not a black frame (a static logo already fails the motion signal).
    luma05 = signals["luma05"]
    signals["not_black"] = (luma05 is not None and luma05 >= HOOK_LUMA_MIN)
    got = [k for k in ("motion", "hook_text", "onset_audio", "not_black")
           if signals.get(k) is True]
    missing = [k for k in ("motion", "hook_text", "onset_audio", "not_black")
               if signals.get(k) is not True]
    detail = (f"hook signals {len(got)}/4: motion={'yes' if signals.get('motion') else 'no'} "
              f"({signals['motion_detail']}); "
              f"hook text={'yes (' + ', '.join(hook_text_sources) + ')' if hook_text_sources else 'no'}; "
              f"audio onset={'yes' if signals.get('onset_audio') else 'no'} ({signals['onset_detail']}); "
              f"0,5s frame luma {luma05:.0f}" if luma05 is not None else
              f"hook signals {len(got)}/4: motion={'yes' if signals.get('motion') else 'no'} "
              f"({signals['motion_detail']}); "
              f"hook text={'yes (' + ', '.join(hook_text_sources) + ')' if hook_text_sources else 'no'}; "
              f"audio onset={'yes' if signals.get('onset_audio') else 'no'} ({signals['onset_detail']}); "
              f"0,5s frame unmeasurable")
    if len(got) == 4:
        return Check("hook_auto", "PASS", detail + " — heuristic only; final score stays manual (rubric)")
    return Check("hook_auto", "WARN",
                 detail + f" — missing signals: {', '.join(missing)}",
                 "fix the missing signals (start from the strongest moment "
                 "in the first second + muted-readable hook text), then "
                 "re-score manually in the rubric — hook_auto never FAILs")


def _pacing_script_path():
    """Binding location of pacing_report.py (UPGRADE-PLAN G3/G9)."""
    here = os.path.dirname(os.path.abspath(__file__))
    repo_root = os.path.dirname(os.path.dirname(os.path.dirname(here)))
    return os.path.join(repo_root, "skills", "editing-advanced",
                        "scripts", "pacing_report.py")


def check_pacing(video):
    """Pacing check via pacing_report.py --video (binding location).

    WARN (not FAIL) on pacing warnings — the 0,4 scene-detection
    threshold is [perlu-verifikasi] on real footage, so do not make it a
    hard FAIL. Real dead air already FAILs in silencedetect.
    """
    script = _pacing_script_path()
    if not os.path.exists(script):
        return Check("pacing", "SKIP",
                     f"pacing_report.py not found at {script}",
                     "restore the pacing_report.py file (editing-advanced) "
                     "or judge pacing manually from the contact sheet")
    tmpdir = tempfile.mkdtemp(prefix="qa_pacing_")
    try:
        out_json = os.path.join(tmpdir, "pacing.json")
        rc, out = run([sys.executable, script, "--video", video,
                       "--json", out_json], timeout=600)
        if rc != 0 or not os.path.exists(out_json):
            return Check("pacing", "SKIP",
                         f"pacing_report.py failed to run (rc={rc}): {out.strip()[-200:]}",
                         "run pacing_report.py manually; judge pacing from "
                         "the contact sheet meanwhile")
        with open(out_json, encoding="utf-8") as f:
            rep = json.load(f)
    except (OSError, json.JSONDecodeError) as e:
        return Check("pacing", "SKIP", f"pacing report unreadable: {e}",
                     "run pacing_report.py manually")
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)
    detail = (f"{rep.get('num_shots')} shots, {rep.get('cuts_per_minute')} cuts/minute, "
              f"longest shot {rep.get('longest_shot_sec')}s, longest interval "
              f"without visual change {rep.get('longest_gap_no_visual_change_sec')}s "
              f"(scene detection threshold 0,4 [perlu-verifikasi])")
    warnings = rep.get("warnings", [])
    if not warnings:
        return Check("pacing", "PASS", detail + " — no pacing warnings")
    codes = ", ".join(w.get("code", "?") for w in warnings)
    return Check("pacing", "WARN",
                 detail + f" — {len(warnings)} warnings: {codes}",
                 "cut static shots >3s / add a visual change every "
                 "1-3s (cut, punch-in, text) — see pacing_report.py")


def _bbox_overlaps(bbox, zone):
    """Whether bbox (x0,y0,x1,y1) intersects a UI zone dict."""
    x0, y0, x1, y1 = bbox
    zx0, zy0 = zone["x"], zone["y"]
    zx1, zy1 = zone["x"] + zone["w"], zone["y"] + zone["h"]
    return x0 < zx1 and x1 > zx0 and y0 < zy1 and y1 > zy0


def check_ui_overlay(measurement, ass_data, platform):
    """Check caption/hook collisions with platform UI zones.

    Bbox from pixel measurement if present (exact); otherwise from the
    ASS estimate (full caption-area width x40-1040 — conservative) with
    status capped at WARN (an estimate, not certainty). Platform auto
    uses the TikTok overlay (strictest).
    """
    overlay_platform = platform if platform in UI_ZONES else OVERLAY_DEFAULT_PLATFORM
    zones = UI_ZONES[overlay_platform]
    boxes = []  # (name, bbox, source)
    if measurement is not None:
        for r in measurement.get("events", []):
            xs = r.get("x_range")
            if xs:
                boxes.append(("caption", (xs[0], r["top_1920"], xs[1],
                                         r["bottom_1920"] + PIXEL_OUTLINE), "pixels"))
        if measurement.get("hook"):
            h = measurement["hook"]
            xs = h.get("x_range")
            if xs:
                boxes.append(("hook", (xs[0], h["top_1920"], xs[1],
                                      h["bottom_1920"] + PIXEL_OUTLINE), "pixels"))
    if not boxes and ass_data is not None:
        # ASS-estimate fallback: ASS fixes the VERTICAL position exactly
        # (MarginV) but does NOT give text width — use the safe-zone width
        # x120-888 (platform-specs §2.3) so the fallback checks vertical
        # placement only. True width is only measurable from pixels (the
        # button column is only fully checked when a measurement exists).
        for ev in ass_data["events"]:
            if ev["has_pos_override"]:
                continue
            bottom, block_h = _ass_event_bottom(ev)
            if ev["alignment"] in (7, 8, 9):
                top = ev["marginv"]
            elif ev["alignment"] in (4, 5, 6):
                top = 960 - block_h / 2
            else:
                top = bottom - block_h
            name = "hook" if ev["alignment"] in (7, 8, 9) else "caption"
            boxes.append((name, (120, int(top), 888, int(bottom)), "ASS estimate"))
    if not boxes:
        return Check("ui_overlay", "SKIP",
                     "no caption/hook bbox (no ASS and no pixel measurement)",
                     "pass --ass so UI collisions can be checked, or check "
                     "visually in the overlay contact sheet")
    hits = []
    for name, bbox, src in boxes:
        for z in zones:
            if _bbox_overlaps(bbox, z):
                hit = (f"{name} hits {overlay_platform} UI zone "
                       f"'{z['label']}' (y{z['y']}-{z['y'] + z['h']}) [{src}]")
                if hit not in hits:
                    hits.append(hit)
    src_note = "pixels" if measurement is not None else "ASS estimate"
    if hits:
        detail = "; ".join(hits) + f" — bbox source: {src_note}"
        if src_note == "pixels":
            return Check("ui_overlay", "FAIL", detail,
                         "move the caption/hook out of the UI zone (raise "
                         "caption MarginV / raise the hook position) or "
                         "switch the preset to cross-post")
        return Check("ui_overlay", "WARN", detail,
                     "confirm in the overlay contact sheet — the bbox is "
                     "still an ASS estimate, not a pixel measurement")
    return Check("ui_overlay", "PASS",
                 f"no caption/hook bbox collision with {overlay_platform} "
                 f"UI zones (bbox source: {src_note})")


def make_overlay_sheet(video, dur, out_png, platform):
    """Same contact sheet as make_contact_sheet, but each frame gets
    platform UI mock boxes (translucent drawbox + label).

    Platform auto -> TikTok (strictest). Return (path, detail) or
    (None, reason). Zones: UI_ZONES[platform] (RESEARCH-2026-12 §1.2),
    scaled to the video frame size (zones are in 1080x1920 space).
    """
    overlay_platform = platform if platform in UI_ZONES else OVERLAY_DEFAULT_PLATFORM
    zones = UI_ZONES[overlay_platform]
    times = _contact_times(dur, video)
    tmpdir = out_png + ".frames"
    os.makedirs(tmpdir, exist_ok=True)
    frames = []
    try:
        for i, t in enumerate(times):
            fp = os.path.join(tmpdir, f"f{i}.png")
            rc, _ = run(["ffmpeg", "-hide_banner", "-y", "-ss", f"{t:.3f}",
                         "-i", video, "-frames:v", "1", fp])
            if rc != 0 or not os.path.exists(fp):
                return None, f"frame extraction at t={t:.2f}s failed (rc={rc})"
            frames.append(fp)
        # UI_ZONES zones are in 1080x1920 space — SCALE them to the video
        # frame size (540x960 test video: the x940-1080 box falls OUTSIDE
        # the frame if unscaled — the bug that emptied the 540p overlay).
        fw, fh = 1080, 1920
        info, _ = probe(video)
        if info is not None:
            vstream = next((s for s in info.get("streams", [])
                            if s.get("codec_type") == "video"), None)
            if vstream:
                fw = int(vstream.get("width") or 1080)
                fh = int(vstream.get("height") or 1920)
        sx, sy = fw / 1080.0, fh / 1920.0
        # Per-tile filter: draw UI zones over the frame (tile coordinates),
        # then hstack 5 tiles. drawbox only (translucent fill + edge
        # lines) — NO drawtext: font paths contain ':' which breaks
        # filter_complex parsing, and zone labels are already in the
        # text/Markdown report + JSON. Red boxes = platform UI zones.
        tile_filters = []
        for i in range(len(frames)):
            chain = []
            for z in zones:
                x = int(round(z["x"] * sx))
                y = int(round(z["y"] * sy))
                w = int(round(z["w"] * sx))
                h = int(round(z["h"] * sy))
                chain.append(f"drawbox=x={x}:y={y}:w={w}:h={h}:color=red@0.25:t=fill")
                chain.append(f"drawbox=x={x}:y={y}:w={w}:h={h}:color=red:t=3")
            tile_filters.append(f"[{i}:v]" + ",".join(chain) + f"[v{i}]")
        filt = ";".join(tile_filters) + ";" + \
            "".join(f"[v{i}]" for i in range(len(frames))) + \
            f"hstack=inputs={len(frames)}"
        inputs = []
        for fp in frames:
            inputs += ["-i", fp]
        rc, out = run(["ffmpeg", "-hide_banner", "-y", *inputs,
                       "-filter_complex", filt, "-frames:v", "1", out_png])
        if rc != 0 or not os.path.exists(out_png):
            return None, f"overlay join failed (rc={rc}): {out.strip()[-200:]}"
        detail = (f"{overlay_platform} UI mock (red boxes: "
                  f"{', '.join(z['label'] for z in zones)}; zone names are "
                  f"in the report, not in the image)")
        return out_png, detail
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def evaluate_compliance(dur, campaign, clip, required_words_extra, ass_text):
    """Pure core of the compliance check (testable without video).

    clip: clip.json dict (may be None). required_words_extra: set of
    extra words from --required-text. ass_text: joined ASS text (for the
    required-word check) or "".
    Return (status, detail, fix).
    Rules: preflight-checklist.md §2-§5 [dari-repo]; C4 per campaign.
    """
    fails, warns, notes = [], [], []
    if campaign == "slash":
        return ("FAIL",
                "slash campaign: brief LOCKED until the application is "
                "approved (S1) — no checklist can be verified",
                "do not submit Slash clips before approval and reading the brief")
    min_dur = CAMPAIGN_MIN_DUR[campaign]
    if dur < min_dur:
        fails.append(f"duration {dur:.1f}s < campaign minimum {min_dur:.0f}s (C3)")
    elif campaign in CAMPAIGN_RECOMMENDED_MIN_DUR and dur < CAMPAIGN_RECOMMENDED_MIN_DUR[campaign]:
        warns.append(f"duration {dur:.1f}s below the posting-table range "
                     f"{CAMPAIGN_RECOMMENDED_MIN_DUR[campaign]:.0f}s-2min (E5) — "
                     f"passes with a note to check the brief")
    else:
        notes.append(f"duration {dur:.1f}s >= minimum {min_dur:.0f}s (C3)")
    if clip is None:
        warns.append("without --clip-json: watermark / live audio / required "
                     "text from metadata cannot be checked (C4/M1/E1/E3/E4)")
    else:
        wm = str(clip.get("watermark", "none")).lower()
        if wm in CAMPAIGN_WATERMARK_OK[campaign]:
            notes.append(f"watermark '{wm}' allowed for campaign {campaign} (C4)")
        else:
            fails.append(f"watermark '{wm}' NOT allowed for campaign {campaign} "
                         f"(C4: allowed {sorted(CAMPAIGN_WATERMARK_OK[campaign])}) — "
                         f"another platform's watermark / unknown")
        if campaign == "mumford":
            if clip.get("audio_live_kept") is False:
                fails.append("live audio muted/replaced with music — PROHIBITED for Mumford (M1)")
            elif clip.get("audio_live_kept") is True:
                notes.append("live audio kept (M1)")
            # CORRECTION 9 Dec 2026: the live brief does NOT require a
            # hook word count — the old "hook >= 5 words" rule was WRONG
            # and removed. hook_word_count is informational only;
            # NON-LYRIC text is checked manually (C9).
            if clip.get("on_screen_text") is True:
                hw = clip.get("hook_word_count")
                if isinstance(hw, (int, float)):
                    notes.append(f"on-screen text present; hook {hw} words "
                                 f"(informational, M2)")
                else:
                    notes.append("on-screen text present (M2)")
            else:
                fails.append("no on-screen text (M2)")
        if campaign == "ella":
            if clip.get("on_screen_text") is False:
                fails.append("no on-screen text = NOT PAID (E1)")
            elif clip.get("on_screen_text") is True:
                notes.append("on-screen text present (E1)")
            plats = clip.get("platforms")
            if isinstance(plats, list):
                if len(plats) == 1:
                    notes.append(f"1 clip = 1 platform ({plats[0]}) (E4)")
                else:
                    fails.append(f"clip used on {len(plats)} platforms — "
                                 f"cross-platform PROHIBITED for Ella (E4)")
    words = set(CAMPAIGN_REQUIRED_WORDS.get(campaign, set()))
    words |= {w.strip().lower() for w in required_words_extra if w.strip()}
    if words:
        haystack = (ass_text or "")
        if clip is not None:
            haystack += " " + str(clip.get("title", "")) + " " + str(clip.get("caption", ""))
        missing = sorted(w for w in words if w.lower() not in haystack.lower())
        if missing:
            fails.append(f"required text missing: {', '.join(missing)} (E3)")
        else:
            notes.append(f"required text present: {', '.join(sorted(words))} (E3)")
    detail = "; ".join(notes + warns + fails)
    fix = ""
    if fails:
        fix = "fix the FAIL items above before submitting (the campaign brief wins over this gate)"
    elif warns:
        fix = "check the WARN items manually before submitting"
    status = "FAIL" if fails else ("WARN" if warns else "PASS")
    return status, f"campaign {campaign}: {detail}", fix


def check_compliance(dur, campaign, clip_json_path, required_text, ass_text):
    """Campaign compliance check (needs --campaign; --clip-json if any)."""
    if not campaign:
        return Check("compliance", "SKIP",
                     "no --campaign — campaign compliance not checked",
                     "pass --campaign mumford|ella|slash (+ --clip-json "
                     "from preflight) if the clip is for a Whop submission")
    clip = None
    clip_err = ""
    if clip_json_path:
        try:
            with open(clip_json_path, encoding="utf-8") as f:
                clip = json.load(f)
        except (OSError, json.JSONDecodeError) as e:
            clip_err = f"clip.json unreadable ({e}) — metadata check skipped"
    extra = {w.strip() for w in (required_text or "").split(",") if w.strip()}
    status, detail, fix = evaluate_compliance(dur, campaign, clip, extra, ass_text)
    if clip_err:
        detail += f"; {clip_err}"
        if status == "PASS":
            status = "WARN"
    return Check("compliance", status, detail, fix)

def _auto_score(checks):
    """Auto score: PASS=1, WARN=0,5, FAIL=0, SKIP not counted.

    This is NOT the manual 0-30 rubric (SKILL.md §5) — just a machine
    summary.
    """
    scored = [c for c in checks if c.status != "SKIP"]
    if not scored:
        return 0.0, 0
    total = sum(1.0 if c.status == "PASS" else 0.5 if c.status == "WARN" else 0.0
                for c in scored)
    return total, len(scored)


def write_md_report(path, video, verdict, preset, platform, preset_source,
                    campaign, checks, score, score_max, sheet_png, ui_png):
    """Concise Markdown report: verdict + check table + concrete fix
    suggestions per FAIL/WARN + manual rubric (human-filled)."""
    n_fail = sum(1 for c in checks if c.status == "FAIL")
    n_warn = sum(1 for c in checks if c.status == "WARN")
    n_skip = sum(1 for c in checks if c.status == "SKIP")
    n_pass = len(checks) - n_fail - n_warn - n_skip
    lines = [f"# QA Gate — {os.path.basename(video)}",
             "",
             f"**Verdict: {verdict}** — {n_pass} PASS, "
             f"{n_warn} WARN, {n_fail} FAIL, {n_skip} SKIP of {len(checks)} checks "
             f"(counting definition: 1 check = 1 `check` name in JSON).",
             f"Auto score: **{score:g}/{score_max}** (PASS=1, WARN=0,5, "
             f"FAIL=0, SKIP not counted) — not the manual rubric.",
             f"Caption preset: `{preset}` (source: {preset_source}); "
             f"overlay platform: `{platform}`"
             + (f"; campaign: `{campaign}`" if campaign else "; no campaign") + ".",
             "",
             "## Results per check",
             "",
             "| Check | Status | Detail |",
             "|---|---|---|"]
    for c in checks:
        detail = c.detail.replace("|", "/").replace("\n", " ")
        lines.append(f"| {c.name} | {c.status} | {detail} |")
    bad = [c for c in checks if c.status in ("FAIL", "WARN")]
    lines += ["",
              "## Suggested fixes",
              ""]
    if not bad:
        lines.append("No FAIL/WARN — continue to the manual rubric below.")
    for c in bad:
        lines.append(f"- **[{c.status}] {c.name}**: {c.detail}")
        if c.fix:
            lines.append(f"  - Fix: {c.fix}")
    lines += ["",
              "## Manual rubric (human-filled — SKILL.md §5)",
              "",
              "Score while watching the clip muted AND with sound. "
              "Score 0-5 per item + reason. **Total <18/30 or any item 0 → "
              "back to editing.** Total ≥24 AND qa_check PASS → may upload.",
              "",
              "| # | Item | Score (0-5) | Reason |",
              "|---|---|---|---|"]
    for i, item in enumerate(RUBRIC_ITEMS, 1):
        lines.append(f"| {i} | {item} |  |  |")
    lines += ["",
              "**Rubric total: __/30**",
              "",
              "## Files",
              "",
              f"- Text report: `{os.path.basename(path.replace('_qa_report.md', '_qa_report.txt'))}`",
              f"- JSON report: `{os.path.basename(path.replace('_qa_report.md', '_qa_report.json'))}`"]
    if sheet_png and os.path.exists(sheet_png):
        lines.append(f"- Contact sheet: `{os.path.basename(sheet_png)}`")
    if ui_png and os.path.exists(ui_png):
        lines.append(f"- UI-overlay contact sheet: `{os.path.basename(ui_png)}`")
    lines.append("")
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return path


def main(argv=None):
    global MIN_DURATION, TARGET_LUFS, LOUDNESS_TOL
    ap = argparse.ArgumentParser(
        description="Automatic QA gate before uploading a short-form clip.")
    ap.add_argument("video", help="rendered video file (mp4)")
    ap.add_argument("--ass", default=None, help="ASS caption file")
    ap.add_argument("--moments", default=None, help="moments.json file")
    ap.add_argument("--caption-preset", choices=list(PRESETS), default=None,
                    help="caption safe-zone preset (explicit wins over "
                    "--platform; if not given, the preset is chosen from "
                    "--platform, default: cross-post)")
    ap.add_argument("--platform", choices=list(PLATFORM_PRESETS), default="auto",
                    help="target platform for automatic preset selection "
                    "(D6, same as make_ass.py): shorts -> shorts-only, "
                    "tiktok/reels -> cross-post, auto -> cross-post "
                    "(default: auto)")
    ap.add_argument("--campaign", choices=list(CAMPAIGNS), default=None,
                    help="Whop campaign for the compliance check "
                    "(mumford|ella|slash)")
    ap.add_argument("--clip-json", default=None,
                    help="preflight clip.json (campaign metadata: watermark, "
                    "live audio, required text, platforms)")
    ap.add_argument("--required-text", default="",
                    help="extra required text (comma-separated, e.g. STRANGERS) "
                    "that must appear in the ASS/title/caption")
    ap.add_argument("--out-dir", default=None,
                    help="report folder (default: the video's folder)")
    ap.add_argument("--no-contact-sheet", action="store_true")
    ap.add_argument("--no-pacing", action="store_true",
                    help="skip the pacing check (pacing_report.py)")
    ap.add_argument("--no-pixel", action="store_true",
                    help="skip caption pixel measurement (ASS estimate only)")
    ap.add_argument("--min-duration", type=float, default=MIN_DURATION)
    ap.add_argument("--loudness-target", type=float, default=TARGET_LUFS)
    ap.add_argument("--loudness-tol", type=float, default=LOUDNESS_TOL)
    args = ap.parse_args(argv)

    MIN_DURATION = args.min_duration
    TARGET_LUFS = args.loudness_target
    LOUDNESS_TOL = args.loudness_tol

    try:
        preset = resolve_preset(args.caption_preset, args.platform)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    if args.caption_preset is not None:
        preset_source = "--caption-preset (explicit)"
    elif args.platform != "auto":
        preset_source = f"--platform {args.platform}"
    else:
        preset_source = "default (auto -> cross-post)"

    for tool in ("ffmpeg", "ffprobe"):
        if shutil.which(tool) is None:
            print(f"ERROR: {tool} not found on PATH", file=sys.stderr)
            return 2
    if not os.path.exists(args.video):
        print(f"ERROR: video file not found: {args.video}", file=sys.stderr)
        return 2

    out_dir = args.out_dir or os.path.dirname(os.path.abspath(args.video))
    os.makedirs(out_dir, exist_ok=True)
    stem = os.path.splitext(os.path.basename(args.video))[0]
    report_txt = os.path.join(out_dir, f"{stem}_qa_report.txt")
    report_json = os.path.join(out_dir, f"{stem}_qa_report.json")
    report_md = os.path.join(out_dir, f"{stem}_qa_report.md")
    sheet_png = os.path.join(out_dir, f"{stem}_contact_sheet.png")
    ui_png = os.path.join(out_dir, f"{stem}_contact_sheet_ui.png")

    checks: list[Check] = []
    info, err = probe(args.video)
    if info is None:
        print(f"ERROR: {err}", file=sys.stderr)
        return 2
    container_checks, dur = check_container(info)
    checks.extend(container_checks)
    checks.append(check_black(args.video, dur))
    checks.append(check_freeze(args.video, dur))
    checks.append(check_silence(args.video, dur))
    loud, _ = check_loudness(args.video)
    checks.append(loud)
    checks.extend(check_true_peak_and_clipping(args.video))
    # ASS: parse once, reuse in all caption/hook/compliance checks.
    ass_data, ass_err = (None, None)
    ass_text = ""
    if args.ass:
        checks.append(check_ass(args.ass, preset))
        ass_data, ass_err = _load_ass(args.ass)
        if ass_data is not None:
            ass_text = " ".join(e["text"] for e in ass_data["events"])
    else:
        checks.append(Check("caption_ass", "SKIP",
                            "no ASS file (--ass not given)",
                            "include --ass so captions are checked; if the "
                            "clip truly has no captions, judge manually in the rubric"))
    # Pixel measurement + readability (needs ASS; --no-pixel -> SKIP).
    measurement, px_error = None, None
    if args.ass and not args.no_pixel:
        if ass_data is not None:
            measurement, px_error = measure_caption_pixels(
                args.video, ass_data, preset, dur)
        checks.append(check_caption_pixels(measurement, preset, px_error))
        checks.append(check_readability(ass_data, measurement))
    elif args.ass:
        checks.append(Check("caption_pixels", "SKIP",
                            "skipped (--no-pixel)",
                            "drop --no-pixel so captions are measured in pixels"))
        checks.append(check_readability(ass_data, measurement))
    else:
        checks.append(Check("caption_pixels", "SKIP",
                            "no ASS file (--ass not given)",
                            "include --ass + make sure captions are burned into the video"))
        checks.append(Check("caption_readability", "SKIP",
                            "no ASS file (--ass not given)",
                            "include --ass so readability is checked"))
    if args.moments:
        checks.append(check_moments(args.moments, dur))
    else:
        checks.append(Check("moments_json", "SKIP",
                            "no moments.json (--moments not given)",
                            "include --moments if the clip comes from "
                            "youtube-clipping"))
    ui_sheet_path, ui_sheet_detail = "", ""
    if not args.no_contact_sheet:
        path, detail = make_contact_sheet(args.video, dur, sheet_png)
        if path:
            checks.append(Check("contact_sheet", "PASS",
                                f"saved: {path} ({detail})"))
        else:
            checks.append(Check("contact_sheet", "FAIL",
                                f"contact sheet creation failed: {detail}",
                                "check ffmpeg can extract frames (try manually: "
                                "ffmpeg -ss 1 -i klip.mp4 -frames:v 1 tes.png)"))
        # UI overlay on top of the same contact sheet.
        ui_path, ui_detail = make_overlay_sheet(args.video, dur, ui_png,
                                                args.platform)
        if ui_path:
            ui_sheet_path, ui_sheet_detail = ui_path, ui_detail
        else:
            ui_sheet_detail = f"overlay sheet failed: {ui_detail}"
    else:
        sheet_png = ""
        ui_sheet_detail = "overlay skipped (--no-contact-sheet)"
    overlay_check = check_ui_overlay(measurement, ass_data, args.platform)
    if ui_sheet_detail:
        overlay_check.detail += f"; {ui_sheet_detail}"
    checks.append(overlay_check)
    checks.append(check_hook_auto(args.video, ass_data, args.moments, dur,
                                  measurement))
    if args.no_pacing:
        checks.append(Check("pacing", "SKIP", "skipped (--no-pacing)",
                            "drop --no-pacing so pacing is checked"))
    else:
        checks.append(check_pacing(args.video))
    checks.append(check_compliance(dur, args.campaign, args.clip_json,
                                   args.required_text, ass_text))

    n_fail = sum(1 for c in checks if c.status == "FAIL")
    n_warn = sum(1 for c in checks if c.status == "WARN")
    n_skip = sum(1 for c in checks if c.status == "SKIP")
    verdict = "FAIL" if n_fail else ("PASS_WITH_WARNINGS" if n_warn else "PASS")
    score, score_max = _auto_score(checks)

    lines = [f"QA GATE — {os.path.basename(args.video)}",
             f"Verdict: {verdict}  ({len(checks) - n_fail - n_warn - n_skip} PASS, "
             f"{n_warn} WARN, {n_fail} FAIL, {n_skip} SKIP — {len(checks)} checks)",
             f"Auto score: {score:g}/{score_max} (not the manual 0-30 rubric)",
             f"Caption preset: {preset} ({preset_source}; "
             f"max bottom edge y{PRESETS[preset]})",
             f"Overlay platform: {args.platform}"
             + (f"; campaign: {args.campaign}" if args.campaign else ""),
             ""]
    for c in checks:
        lines.append(f"[{c.status}] {c.name}: {c.detail}")
        if c.fix:
            lines.append(f"        Fix: {c.fix}")
    if verdict == "FAIL":
        lines += ["",
                  "DECISION: back to editing, do NOT upload. Fix all "
                  "FAIL items above, re-render, run qa_check.py again."]
    else:
        lines += ["",
                  "DECISION: automatic checks pass. Continue to the manual "
                  "rubric (SKILL.md §5) + view the contact sheet before "
                  "uploading — automatic checks do NOT judge hook, "
                  "retention, or originality."]
    if sheet_png and os.path.exists(sheet_png):
        lines.append(f"Contact sheet: {sheet_png}")
    if ui_sheet_path and os.path.exists(ui_sheet_path):
        lines.append(f"UI-overlay contact sheet: {ui_sheet_path}")
    text = "\n".join(lines) + "\n"
    with open(report_txt, "w", encoding="utf-8") as f:
        f.write(text)
    payload = {"video": os.path.abspath(args.video), "verdict": verdict,
               "caption_preset": preset, "preset_source": preset_source,
               "platform": args.platform,
               "campaign": args.campaign or "",
               "total_checks": len(checks),
               "checks_by_status": {
                   "PASS": len(checks) - n_fail - n_warn - n_skip,
                   "WARN": n_warn, "FAIL": n_fail, "SKIP": n_skip},
               "auto_score": {"score": score, "max": score_max},
               "rubric_manual": {
                   "note": "Human-filled (SKILL.md §5) — the machine does not "
                           "score this rubric. Threshold: total <18/30 or any "
                           "item 0 -> back to editing; >=24 AND qa_check PASS -> upload.",
                   "items": [{"item": item, "score": None, "alasan": ""}
                             for item in RUBRIC_ITEMS]},
               "contact_sheet": sheet_png if os.path.exists(sheet_png or "") else "",
               "contact_sheet_ui": ui_sheet_path if os.path.exists(ui_sheet_path or "") else "",
               "report_txt": report_txt, "report_md": report_md,
               "checks": [c.as_dict() for c in checks]}
    with open(report_json, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=2, ensure_ascii=False)
    write_md_report(report_md, args.video, verdict, preset, args.platform,
                    preset_source, args.campaign, checks, score, score_max,
                    sheet_png, ui_sheet_path)
    print(text)
    print(f"Text report: {report_txt}")
    print(f"JSON report: {report_json}")
    print(f"Markdown report: {report_md}")
    return 0 if verdict != "FAIL" else 1


if __name__ == "__main__":
    sys.exit(main())
