#!/usr/bin/env python3
"""make_ass.py — karaoke ASS subtitle generator (word-highlight).

Reads:
  - moments.json (agreed schema; also used by youtube-clipping):
    {"video_id", "video_title", "generated_at",
     "moments": [{"start", "end", "score", "alasan", "hook", "layout",
                  "risiko_hak_cipta"}]}
  - words.json from transcribe_words.py (word timestamps).
    KEY ASSUMPTION: the transcribed audio comes from an ALREADY
    PRE-TRIMMED CLIP, so word timestamps are relative to clip start (t=0).
    Do not transcribe full audio and use its absolute timestamps.

Produces an ASS file with:
  - Explicit PlayResX=1080 + PlayResY=1920 (FontSize = real pixels).
  - Presets from references/caption-preset.md (single source of truth):
    FontSize=88, Outline=12, Shadow=0, MarginL/R=40,
    MarginV=360 (shorts-only) / 672 (cross-post).
    Default preset = cross-post (matched to qa_check.py);
    --platform {shorts,tiktok,reels,auto} picks the preset automatically,
    explicit --preset wins over --platform.
  - Max 4 words per event, max render width 760 px (wide chunks
    split before crossing the TikTok x940 rail — pixel-width-based
    chunking, DEFECT-1, Dec 2026; see chunk_words()).
  - Karaoke word-highlight: {\\k<duration>} tag per word (duration in
    centiseconds); the active word turns SecondaryColour (yellow).
  - --hook-text option: hook-text event 0.00-3.00 s (Hook style,
    top position — [teruji] on the real B1 clip 4 Dec 2026: MarginV=300
    puts text at y~313-383, inside the cross-post safe zone
    y288-1248; the old MarginV=200 put text at y213-283, ABOVE the
    safe zone — do not restore it).

Status: [teruji] 4 Dec 2026 — ASS from synthetic words + example moments
  rendered on 1080x1920 video: Shorts-only glyph bottom edge y~1535
  (target 1500-1560), cross-post y~1223 (target <=1248).
"""
import argparse
import json
import os
import sys

PRESETS = {
    "shorts-only": {"marginv": 360},
    "cross-post": {"marginv": 672},
}
# Automatic preset selection from the target platform (D6; UPGRADE-PLAN §1.1.2):
# default preset matched to qa_check.py (--caption-preset default
# cross-post) so default-rendered clips do not false-FAIL default QA.
# shorts -> shorts-only (safe on Shorts only); tiktok/reels -> cross-post
# (safe cross-platform); auto -> cross-post (safest).
PLATFORM_PRESETS = {
    "shorts": "shorts-only",
    "tiktok": "cross-post",
    "reels": "cross-post",
    "auto": "cross-post",
}
DEFAULT_PRESET = "cross-post"
FONT_SIZE = 88
OUTLINE = 12
HIGHLIGHT = "&H00FFFF"  # yellow (ASS format: &HBBGGRR)

# --- Caption chunk width limit (DEFECT-1 fix, Dec 2026) ---
# The old chunking (max 4 words / 42 chars) did NOT limit pixel width:
# 4 long words ("whiskers because Harry", PIL 1123 px) rendered
# ~722 px wide (xmax ~x901 — 39 px from the TikTok right rail x940);
# a slightly longer chunk FAILs ui_overlay in qa_check.
# New chunking is based on RENDERED pixel width:
#   * render width = PIL advance length (Montserrat ExtraBold,
#     FontSize 88) x RENDER_WIDTH_FACTOR. Measured factor 0.641-0.645
#     on this VM (ffmpeg 8.1.2 + libass: 6 texts x 2 sizes + 14 real
#     A3 events + 3 A3 60-70 clip events — prediction vs qa_check x_range
#     <= 5 px). 0.66 = rounded up + margin (libass HarfBuzz kerning
#     vs PIL, edge anti-aliasing). Do NOT lower it without re-measuring
#     the render (ffmpeg drawtext + PIL give 1036 px for the same text
#     — it is libass rendering at ~0.64x, NOT PIL being wrong).
#   * MAX_CHUNK_RENDER_PX = 760: centered text (Alignment 2, x=540)
#     -> xmax = 540 + 760/2 = 920 < TikTok rail x940 (qa_check's
#     strictest UI_ZONES zone; Shorts x945, Reels x960 are looser),
#     xmin = 160 > MarginL 40, and < 1000 (MarginL/R area width)
#     so libass never wraps a chunk onto 2 lines.
#   * A single word that alone exceeds the limit CANNOT be split
#     (per-word karaoke) — left as-is; words that long do not occur
#     in real transcripts (longest A3 word ~10 chars).
MAX_CHUNK_RENDER_PX = 760
RENDER_WIDTH_FACTOR = 0.66
FALLBACK_MAX_CHARS = 20  # without font metrics (no PIL/font —
# does not happen on this VM): emergency char limit. Measured from real
# A3 renders: chunks <= 22 chars were all <= x901 (qa_check); 20
# gives margin. This is an EMPIRICAL LIMIT, not a guarantee — all-caps /
# 'W'-heavy text can still cross the rail; the guarantee holds only with
# font metrics (the main path above).


def resolve_preset(preset, platform="auto"):
    """Pick the final preset: explicit --preset wins over --platform.

    preset=None (not given) -> platform preset (default auto ->
    cross-post). A valid explicit preset -> used as-is.
    """
    if preset is not None:
        if preset not in PRESETS:
            raise ValueError(f"unknown preset: {preset}")
        return preset
    if platform not in PLATFORM_PRESETS:
        raise ValueError(f"unknown platform: {platform}")
    return PLATFORM_PRESETS[platform]


def fmt_time(t: float) -> str:
    t = max(0.0, t)
    h = int(t // 3600)
    m = int((t % 3600) // 60)
    s = t % 60
    return f"{h}:{m:02d}:{s:05.2f}"


def _find_font_file():
    """Find the Montserrat ExtraBold file — the font libass renders with.

    Order: (1) fc-match (fontconfig — the same source libass uses
    to pick a font from the ASS Fontname); (2) common paths on this VM.
    Returns a path or None.
    """
    import shutil
    import subprocess
    fc = shutil.which("fc-match")
    if fc:
        try:
            out = subprocess.run(
                [fc, "-f", "%{file}", "Montserrat ExtraBold"],
                capture_output=True, text=True, timeout=10)
            path = out.stdout.strip()
            if path and os.path.exists(path):
                return path
        except (OSError, subprocess.SubprocessError):
            pass
    home = os.path.expanduser("~")
    for cand in (os.path.join(home, ".fonts", "Montserrat-ExtraBold.ttf"),
                 "/usr/share/fonts/truetype/montserrat/Montserrat-ExtraBold.ttf",
                 "/usr/local/share/fonts/Montserrat-ExtraBold.ttf"):
        if os.path.exists(cand):
            return cand
    return None


def _build_measurer():
    """Callable(text) -> estimated render width (px) or None.

    (1) PIL + Montserrat ExtraBold (RENDER_WIDTH_FACTOR) —
        main path. (2) PIL + DejaVu Sans Bold (factor 0.90) — a
        conservative proxy if Montserrat is absent: DejaVu is WIDER than
        Montserrat for the same text (PIL ratio 1.02-1.13 over 10 test
        texts; lowest 0.94 for 'WWWW WWWW') and its render factor is
        measured 0.856 — the 0.90 x PIL-DejaVu estimate is always >= the
        Montserrat render (0.94 x 0.90 = 0.85 > 0.645). (3) None -> chunk_words
        uses the emergency FALLBACK_MAX_CHARS char limit.
    PIL is imported lazily so this script still runs without PIL (stdlib
    only) — only width measurement is lost, not its function.
    """
    try:
        from PIL import ImageFont
    except ImportError:
        return None
    path = _find_font_file()
    if path:
        try:
            font = ImageFont.truetype(path, FONT_SIZE)
            return lambda text: font.getlength(text) * RENDER_WIDTH_FACTOR
        except (OSError, ValueError):
            pass
    for cand in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",):
        if os.path.exists(cand):
            try:
                font = ImageFont.truetype(cand, FONT_SIZE)
                return lambda text: font.getlength(text) * 0.90
            except (OSError, ValueError):
                pass
    return None


_MEASURER_CACHE = {"done": False, "fn": None}


def _text_render_width(text):
    """Estimated render width of one text line (px, 1080 space) or None
    if font metrics are unavailable (see _build_measurer)."""
    if not _MEASURER_CACHE["done"]:
        _MEASURER_CACHE["fn"] = _build_measurer()
        _MEASURER_CACHE["done"] = True
    fn = _MEASURER_CACHE["fn"]
    return fn(text) if fn is not None else None


def chunk_words(words, size=4, max_chars=42, max_width_px=MAX_CHUNK_RENDER_PX):
    """Group words into chunks: max `size` words, max `max_chars`
    chars, AND max `max_width_px` render width (px).

    Width is measured by _text_render_width (PIL + Montserrat ExtraBold,
    libass render factor); without font metrics, the width limit is
    replaced by the emergency FALLBACK_MAX_CHARS. A word that alone
    exceeds the width limit stays one chunk (cannot split mid-
    word — per-word karaoke).
    """
    chunks, cur, cur_text = [], [], ""
    for w in words:
        word = w["word"].strip()
        trial = f"{cur_text} {word}".strip() if cur_text else word
        width = _text_render_width(trial)
        if width is not None:
            too_wide = width > max_width_px
        else:
            too_wide = len(trial) >= FALLBACK_MAX_CHARS
        if cur and (len(cur) >= size or len(trial) >= max_chars or too_wide):
            chunks.append(cur)
            cur, cur_text = [], ""
            trial = word
        cur.append(w)
        cur_text = trial
    if cur:
        chunks.append(cur)
    return chunks


def karaoke_text(chunk):
    """One event: {\\k<cs>}word per word (cs = centiseconds)."""
    parts = []
    for w in chunk:
        cs = max(1, int(round((w["end"] - w["start"]) * 100)))
        parts.append("{\\k%d}%s" % (cs, w["word"].strip()))
    return " ".join(parts)


def build_ass(moment, words, preset, hook_text=None, words_basis="clip"):
    mv = PRESETS[preset]["marginv"]
    head = f"""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Montserrat ExtraBold,{FONT_SIZE},&H00FFFFFF,{HIGHLIGHT},&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,{OUTLINE},0,2,40,40,{mv},1
Style: Hook,Montserrat ExtraBold,100,&H00FFFFFF,{HIGHLIGHT},&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,{OUTLINE},0,8,40,40,300,1
[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    events = []
    if hook_text:
        events.append(
            f"Dialogue: 0,0:00:00.00,0:00:03.00,Hook,,0,0,0,,{hook_text}")
    start, end = float(moment["start"]), float(moment["end"])
    if words_basis == "clip":
        # Words already relative to clip start (t=0) — use directly.
        in_window = [w for w in words if 0 <= w["start"] < (end - start)]
        shifted = in_window
    else:
        # Words absolute to the source — subtract the clip start.
        in_window = [w for w in words if start <= w["start"] < end]
        shifted = [dict(w, start=w["start"] - start, end=w["end"] - start)
                   for w in in_window]
    if not shifted:
        print("WARNING: no words inside the moment window "
              f"[{start}-{end}] (basis={words_basis}) — check pre-trim/transcription.",
              file=sys.stderr)
    for chunk in chunk_words(shifted):
        # Event timestamps = clip-relative time (ASS is 0-based).
        events.append(
            f"Dialogue: 0,{fmt_time(chunk[0]['start'])},"
            f"{fmt_time(chunk[-1]['end'])},Default,,0,0,0,,"
            f"{karaoke_text(chunk)}")
    return head + "\n".join(events) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--words", required=True,
                    help="words.json from transcribe_words.py")
    ap.add_argument("--moments", required=True, help="moments.json")
    ap.add_argument("--moment-index", type=int, default=0,
                    help="Moment index to use (default 0)")
    ap.add_argument("--preset", default=None,
                    choices=list(PRESETS),
                    help="Caption preset (see references/caption-preset.md). "
                    "Explicit wins over --platform; if not given, "
                    "the preset is picked from --platform (default: cross-post)")
    ap.add_argument("--platform", default="auto",
                    choices=list(PLATFORM_PRESETS),
                    help="Target platform for automatic preset selection: "
                    "shorts -> shorts-only, tiktok/reels -> cross-post, "
                    "auto -> cross-post (default)")
    ap.add_argument("--hook-text", default=None,
                    help="Hook text (0-3 s event, Hook style)")
    ap.add_argument("--words-basis", default="clip", choices=["clip", "source"],
                    help="clip: word timestamps relative to clip start "
                    "(default, pre-trim pipeline); source: absolute to the "
                    "source (moment start subtracted)")
    ap.add_argument("--out", required=True, help="Output ASS file")
    args = ap.parse_args()

    with open(args.moments, encoding="utf-8") as f:
        moments = json.load(f)["moments"]
    moment = moments[args.moment_index]
    with open(args.words, encoding="utf-8") as f:
        wdata = json.load(f)
    words = [w for s in wdata["segments"] for w in s["words"]]
    hook = args.hook_text if args.hook_text is not None else moment.get("hook")
    preset = resolve_preset(args.preset, args.platform)
    ass = build_ass(moment, words, preset, hook_text=hook,
                    words_basis=args.words_basis)
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(ass)
    n_events = ass.count("Dialogue:")
    print(f"OK: {args.out} — preset={preset} (platform={args.platform}), moment "
          f"[{moment['start']}-{moment['end']}], {n_events} events, "
          f"hook={'yes' if hook else 'no'}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
