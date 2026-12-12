#!/usr/bin/env python3
"""Measurable-checklist short-form hook scorer (fyp-strategy).

Scores ONE hook text (seconds 0-3 of a clip) on things measurable
without watching the video: spoken duration (estimated from word count),
trigger presence (question / claim / contradiction / number), muted
readability (on-screen text), word count, payoff presence in the clip,
and specificity (not a generic opener). Outputs a 0-100 score,
improvement suggestions, and 3 A/B variants — each variant changes
exactly ONE variable.

Usage:
    python3 score_hook.py --hook "Dia bilang ini mustahil. Sepuluh detik kemudian..."
    python3 score_hook.py --hook "Halo guys, di video kali ini..." --no-payoff
    python3 score_hook.py --hook "..." --duration 2.5 --json
    python3 score_hook.py --demo

Rules and honesty limits:
- This score rates the hook TEXT, not real performance. A high score
  does NOT guarantee FYP/viral reach; what decides is 3-second retention
  from your own channel data (see fyp-strategy/SKILL.md SS5.4).
- Duration estimation uses a speech rate of ~2,5 words/second (150
  words/minute, typical conversational rate) [perlu-verifikasi] —
  measure the real duration with --duration if a timestamped transcript
  exists (faster-whisper).
- Score thresholds (85/60) are repo WORKING thresholds, not official
  platform thresholds — platforms publish no thresholds at all
  (docs/RESEARCH-2026-12.md SS2.4). Calibrate from your own data after
  >=10 recorded clips.
- A/B variants are DRAFTS to fill with the moment's actual words and
  test as single-variable experiments — not ready-to-post text.

Stdlib only - no dependencies.
"""

import argparse
import json
import re
import sys

# Speech rate for hook duration estimation [perlu-verifikasi].
WORDS_PER_SECOND = 2.5
DEFAULT_MAX_WORDS = 10

# Detection wordlists: Indonesian audience-hook patterns are kept and
# English equivalents added, so hooks in either language are scored.
QUESTION_WORDS = (
    "apa", "siapa", "kenapa", "mengapa", "bagaimana", "berapa",
    "kapan", "di mana", "dimana", "yang mana", "bisakah", "mungkinkah",
    "what", "who", "why", "how", "when", "where", "which", "can", "could",
)
CONTRADICTION_MARKERS = (
    "tapi", "ternyata", "padahal", "justru", "malah", "bukan",
    "tidak seperti", "kira", "pikir", "sangka", "nyatanya",
    "bukannya", "malah",
    "but", "actually", "turns out", "instead", "not what", "thought",
    "expected", "in fact", "yet",
)
NUMBER_WORDS = (
    "satu", "dua", "tiga", "empat", "lima", "enam", "tujuh", "delapan",
    "sembilan", "sepuluh", "pertama", "kedua", "ketiga", "ratus", "ribu",
    "juta", "miliar", "persen", "%",
    "one", "two", "three", "four", "five", "six", "seven", "eight",
    "nine", "ten", "first", "second", "third", "hundred", "thousand",
    "million", "billion", "percent",
)
# Generic openers: give no reason to watch. If a hook STARTS with one of
# these phrases, the specificity check fails. (Apostrophes become spaces
# in _norm, hence "don t forget ...".)
GENERIC_OPENERS = (
    "halo guys", "halo semua", "hai guys", "hai semua",
    "selamat datang", "kembali lagi", "di video kali ini",
    "di video ini", "jangan lupa like", "jangan lupa subscribe",
    "jangan lupa follow", "assalamualaikum guys",
    "hey guys", "hello guys", "hello everyone", "hi everyone",
    "welcome back", "welcome to", "in this video", "in today s video",
    "don t forget to like", "don t forget to subscribe",
    "don t forget to follow",
)
WEAK_OPENERS = ("tahukah kamu", "tau nggak", "tahu nggak", "fakta menarik",
                "did you know", "fun fact")
# Clickbait phrases: promises the clip content almost certainly won't pay off.
CLICKBAIT_PATTERNS = (
    "tidak akan percaya", "nggak akan percaya", "tidak bakal percaya",
    "dijamin", "100%", "paling gila di dunia", "terbaik di dunia",
    "rahasia yang tidak pernah", "klik di sini", "biar fyp",
    "komen biar", "tonton sampai habis atau",
    "you won t believe", "guaranteed", "craziest in the world",
    "best in the world", "secret that was never", "click here",
    "watch till the end or", "watch until the end or",
)


def count_words(text):
    """Word count: split on spaces, strip punctuation at word ends."""
    words = [w.strip(".,!?;:\"'()[]-") for w in text.split()]
    return len([w for w in words if w])


def estimate_seconds(text):
    """Estimated hook spoken duration in seconds (words / 2,5)."""
    return count_words(text) / WORDS_PER_SECOND


def _norm(text):
    # Lowercase + punctuation replaced with spaces, so "pertama..." still
    # matches the word "pertama" and "?" does not stick to a word.
    cleaned = re.sub(r"[^\w\s%]", " ", text.lower())
    return " " + re.sub(r"\s+", " ", cleaned.strip()) + " "


def detect_triggers(text):
    """Detected triggers: question / contradiction / number / claim.

    Returns a list of trigger names (may be empty). "Claim" here = a
    statement sentence containing a fact/surprise marker; question and
    contradiction are detected separately because they are stronger.
    """
    low = _norm(text)
    found = []
    if "?" in text or any(w in low.split() for w in QUESTION_WORDS):
        found.append("question")
    if any(" " + m + " " in low or low.startswith(" " + m + " ")
           for m in CONTRADICTION_MARKERS):
        found.append("contradiction")
    if re.search(r"\d", text) or any(" " + w + " " in low for w in NUMBER_WORDS):
        found.append("number")
    if any(w in low for w in ("ternyata", "fakta", "rahasia", "bukti", "hasilnya",
                              "actually", "fact", "secret", "proof", "results")):
        if "contradiction" not in found:
            found.append("claim")
    # A direct warning/prohibition ("Jangan beli...", "Berhenti...",
    # "Don't buy...", "Stop...") is also a trigger: viewers stay to learn
    # WHAT is prohibited.
    if low.startswith((" jangan ", " berhenti ", " don t ", " stop ")):
        found.append("warning")
    return found


def is_generic(text):
    """True if the hook starts with a generic opener or is just small talk."""
    low = _norm(text)
    return any(low.startswith(" " + g) or (" " + g + " ") in low[:40]
               for g in GENERIC_OPENERS)


def is_weak(text):
    """True if the hook relies on a weak opener ('tahukah kamu', etc.).

    Such openers are questions, but too generic: viewers have seen them
    in thousands of clips. Trigger + specificity scores are cut if the
    hook starts with one of these phrases, whatever follows.
    """
    low = _norm(text)
    return any(low.startswith(" " + w + " ") or low.startswith(" " + w + "?")
               for w in WEAK_OPENERS)


def clickbait_flags(text):
    """Detected clickbait phrases (list, may be empty)."""
    low = _norm(text)
    return [p for p in CLICKBAIT_PATTERNS if p in low]


def score_hook(hook_text, has_on_screen_text=True, payoff_present=True,
               max_words=DEFAULT_MAX_WORDS, duration_sec=None):
    """Score one hook. Return a dict of score + breakdown + suggestions.

    Parameters:
    - hook_text: the spoken/shown hook text (required, str).
    - has_on_screen_text: True if the hook text shows on screen (readable
      muted). False if the hook is audio only.
    - payoff_present: True if the hook's promise is REALLY paid off in the
      clip. This is a human judgment of clip content — the script cannot
      check it from hook text alone, so default True only if the caller
      states it; the CLI defaults False unless --payoff is given.
    - max_words: hook word limit (default 10 ~ 4 seconds at 2,5 w/s;
      ideal target <=8 words to fit <=3 seconds).
    - duration_sec: real spoken duration (seconds) if known; if None,
      estimated from word count.
    """
    text = (hook_text or "").strip()
    words = count_words(text)
    seconds = duration_sec if duration_sec is not None else estimate_seconds(text)
    triggers = detect_triggers(text)
    generic = is_generic(text)
    weak = is_weak(text)
    clickbait = clickbait_flags(text)

    checks = {}
    suggestions = []

    # 1. Duration <=3 seconds (20 points).
    if seconds <= 3.0:
        checks["durasi<=3dtk"] = 20
    elif seconds <= 4.0:
        checks["durasi<=3dtk"] = 10
        suggestions.append(
            "Hook %.1fs (estimated) — cut to <=3 seconds: drop opener "
            "words or start from the strongest moment." % seconds)
    else:
        checks["durasi<=3dtk"] = 0
        suggestions.append(
            "Hook %.1fs (estimated) — TOO LONG for seconds 0-3. "
            "Cut it to one short sentence, or move context to "
            "seconds 3-5." % seconds)

    # 2. Trigger present: question / claim / contradiction / number (20 pts).
    # A weak opener ("tahukah kamu" / "did you know") cuts the trigger
    # score to 10 — it is a question, but too generic to stop the scroll.
    if weak:
        checks["pemicu"] = 10
        suggestions.append(
            "'Tahukah kamu' / 'did you know' alone is not a strong trigger "
            "— add a contradiction ('ternyata...' / 'turns out...'), a "
            "number, or a specific question only this clip can answer.")
    elif triggers:
        checks["pemicu"] = 20
    else:
        checks["pemicu"] = 0
        suggestions.append(
            "No trigger (question/contradiction/number/claim). "
            "Add one: a specific question, a number, or 'ternyata' / "
            "'turns out'.")

    # 3. Muted-readable: hook text on screen (15 points).
    if has_on_screen_text:
        checks["terbaca_tanpa_suara"] = 15
    else:
        checks["terbaca_tanpa_suara"] = 0
        suggestions.append(
            "Audio-only hook — some viewers watch muted. "
            "Show the hook text on screen (cross-post safe zone).")

    # 4. Word count <= max_words (15 points).
    if words <= max_words:
        checks["jumlah_kata"] = 15
    elif words <= max_words + 4:
        checks["jumlah_kata"] = 7
        suggestions.append(
            "Hook is %d words (limit %d) — trim 2-4 words that do not "
            "change the promise." % (words, max_words))
    else:
        checks["jumlah_kata"] = 0
        suggestions.append(
            "Hook is %d words (limit %d) — too long to read while "
            "scrolling. One sentence, one promise." % (words, max_words))

    # 5. Payoff present in the clip (15 points).
    if payoff_present:
        checks["payoff_di_klip"] = 15
    else:
        checks["payoff_di_klip"] = 0
        suggestions.append(
            "Payoff NOT yet stated as present in the clip. Make sure the "
            "hook promise is CLEARLY paid off before the clip ends — if "
            "there is no payoff, change the moment, do not add effects.")

    # 6. Specific, not generic (15 points).
    if generic:
        checks["spesifik"] = 0
        suggestions.append(
            "Hook starts with a generic opener ('halo guys' / 'di video "
            "kali ini' / 'hey guys' / a subscribe call). Start from the "
            "strongest moment, not from a greeting.")
    elif weak:
        checks["spesifik"] = 7
        suggestions.append(
            "Hook too generic — name the specific name/moment/number from "
            "this clip, not just its topic.")
    else:
        checks["spesifik"] = 15

    total = sum(checks.values())
    if clickbait:
        total = max(0, total - 10)
        suggestions.append(
            "CLICKBAIT detected (%s) — such a promise is almost certainly "
            "not paid off by the clip and violates policy (misleading "
            "title/cover). Rewrite the promise to match the content."
            % ", ".join(clickbait))

    if total >= 85:
        verdict = "Strong"
    elif total >= 60:
        verdict = "Fair - fix the suggestions above before rendering"
    else:
        verdict = "Weak - rewrite the hook"

    return {
        "hook": text,
        "words": words,
        "seconds_est": round(seconds, 1),
        "triggers": triggers,
        "generic": generic,
        "clickbait": clickbait,
        "checks": checks,
        "score": total,
        "verdict": verdict,
        "suggestions": suggestions,
        "variants": suggest_variants(text),
    }


def suggest_variants(text):
    """3 A/B variants — each variant changes exactly ONE variable.

    V1: opening words (replace a generic/weak opener with a contradiction).
    V2: point of view (statement <-> question).
    V3: visual order (show the result/payoff first, process later).
    Variant text is a DRAFT — replace placeholders with the moment's
    actual words, in the hook's own language.
    """
    clean = text.strip().rstrip(".")
    variants = []

    # V1 — opening words: strip greetings/generic openers (repeatedly if
    # needed), start from a contradiction. If the hook already has a
    # contradiction, swap its opening word for a fact marker so V1 really
    # differs. Draft wording follows the hook's language (rough heuristic).
    low = _norm(clean)
    v1 = clean
    stripped = True
    while stripped:
        stripped = False
        low_v1 = _norm(v1)
        for opener in GENERIC_OPENERS + WEAK_OPENERS:
            if low_v1.startswith(" " + opener):
                v1 = v1[len(opener):].strip(" ,-").capitalize()
                stripped = True
                break
    english = bool(re.search(
        r"\b(the|you|this|what|why|how|he|she|they|it|turns out)\b", low))
    if v1 == clean:
        if low.startswith(" ternyata"):
            v1 = "Faktanya," + clean[len("Ternyata"):]
        elif low.startswith(" turns out"):
            v1 = "In fact," + clean[len("Turns out"):]
        elif english and "turns out" not in low:
            v1 = "Turns out, " + clean[0].lower() + clean[1:]
        elif english:
            v1 = "In fact, " + clean[0].lower() + clean[1:]
        elif "ternyata" not in low:
            v1 = "Ternyata, " + clean[0].lower() + clean[1:]
        else:
            v1 = "Faktanya, " + clean[0].lower() + clean[1:]
    variants.append({
        "label": "V1 - opening words",
        "variable_changed": "opening words only (content + point of view same)",
        "text": v1,
        "note": "Compare 3-second retention vs the original hook; if V1 "
                "wins, the generic opener was the problem.",
    })

    # V2 — point of view: statement becomes question, or vice versa.
    if "?" in text:
        suffix = " - here's the answer." if english else " - ini jawabannya."
        v2 = clean.replace("?", "").strip() + suffix
    else:
        v2 = clean + "?"
    variants.append({
        "label": "V2 - point of view",
        "variable_changed": "statement <-> question (core words same)",
        "text": v2,
        "note": "Test whether this channel's viewers respond more to a "
                "question or a direct claim. Change no other words.",
    })

    # V3 — visual order: result first.
    variants.append({
        "label": "V3 - visual order",
        "variable_changed": "visual order only (same text, result frame first)",
        "text": clean,
        "note": "Text unchanged — only the EDIT changes: at second 0 show "
                "the RESULT/payoff frame, then rewind to the process. "
                "If V3 wins, the problem was order, not words.",
    })
    return variants


def format_report(result):
    """Human-readable text report."""
    lines = [
        "Hook: %s" % result["hook"],
        "Words: %d | Estimated duration: %.1fs | Triggers: %s"
        % (result["words"], result["seconds_est"],
           ", ".join(result["triggers"]) or "none"),
        "Score: %d/100 - %s" % (result["score"], result["verdict"]),
        "Breakdown: " + ", ".join(
            "%s=%d" % (k, v) for k, v in result["checks"].items()),
    ]
    if result["clickbait"]:
        lines.append("WARNING clickbait: " + ", ".join(result["clickbait"]))
    if result["suggestions"]:
        lines.append("Suggestions:")
        lines.extend("  - " + s for s in result["suggestions"])
    lines.append("A/B variants (change ONE variable per variant):")
    for v in result["variants"]:
        lines.append("  %s [%s]: %s" % (v["label"], v["variable_changed"], v["text"]))
        lines.append("    -> " + v["note"])
    return "\n".join(lines)


DEMO_HOOKS = [
    "Dia bilang ini mustahil. Sepuluh detik kemudian...",
    "Halo guys, di video kali ini kita akan membahas sesuatu yang menarik.",
    "Gagal sekali = kehilangan semuanya. Hari pertama...",
    "Kamu kira hewan ini lemah. Ternyata dia...",
    "Tahukah kamu fakta menarik tentang luar angkasa?",
]


def main(argv=None):
    parser = argparse.ArgumentParser(
        description="Score one hook text (seconds 0-3) with a measurable "
                    "checklist + 3 A/B variants.")
    parser.add_argument("--hook", help="hook text to score")
    parser.add_argument("--duration", type=float, default=None,
                        help="real spoken duration (seconds); if empty, "
                             "estimated from word count")
    parser.add_argument("--no-on-screen-text", action="store_true",
                        help="hook does NOT appear as on-screen text")
    parser.add_argument("--payoff", action="store_true",
                        help="the hook promise is REALLY paid off in the clip")
    parser.add_argument("--max-words", type=int, default=DEFAULT_MAX_WORDS,
                        help="hook word limit (default %(default)s)")
    parser.add_argument("--json", action="store_true",
                        help="output the result as JSON")
    parser.add_argument("--demo", action="store_true",
                        help="score 5 example hooks (good + bad)")
    args = parser.parse_args(argv)

    if args.demo:
        results = [score_hook(h, payoff_present=True) for h in DEMO_HOOKS]
        if args.json:
            print(json.dumps(results, ensure_ascii=False, indent=2))
        else:
            for r in results:
                print(format_report(r))
                print("-" * 60)
        return 0
    if not args.hook:
        parser.error("--hook is required (or use --demo)")
    result = score_hook(
        args.hook,
        has_on_screen_text=not args.no_on_screen_text,
        payoff_present=args.payoff,
        max_words=args.max_words,
        duration_sec=args.duration,
    )
    if args.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        print(format_report(result))
    return 0


if __name__ == "__main__":
    sys.exit(main())
