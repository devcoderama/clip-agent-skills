#!/usr/bin/env python3
"""Lint the clip-agent-skills skill repo.

Checks (exit 1 if any fail):
 1. Every SKILL.md has VALID YAML frontmatter (name, description) —
    parsed strictly with PyYAML — and <= 300 lines.
 2. Relative links (.md) are valid — they point to existing files.
 3. No personal paths/data (/home/, /Users/, real emails).
    Exempt: docs/AUDIT.md (dated audit document — records findings,
    not rules) and generic placeholders (example.com, <...>).
 4. Every campaign in campaign-rules.md has status + last_verified;
    active/candidate campaigns must not have an `expires:` in the past.
 5. Every ffmpeg/yt-dlp/Remotion recipe (fenced code block) has a status
    label [teruji] / [dari-repo] / [perlu-verifikasi] (or the English
    [tested] / [from-repo] / [needs-verification]) nearby (6 lines before
    the fence or 3 lines after it closes).
 6. (v3.0.0) NEW recipes outside check 5 — ffprobe commands, `npx remotion`,
    scenedetect, or ffmpeg/yt-dlp recipes in another language tag — also
    need a status label (the label may be inside the block, e.g. a
    `# [teruji]` comment); no label -> WARN (not FAIL, because new recipe
    formats still vary).
 7. (v3.0.0) Every `last_verified: YYYY-MM-DD` in a .md file older than
    120 days -> WARN: re-check.
 8. (v3.0.0) Banned guarantee claims: a sentence stating a banned
    Indonesian phrase ("pasti FYP", "pasti viral", "pasti masuk FYP",
    "dijamin viral", "dijamin FYP", "menjamin FYP/viral",
    "jaminan FYP/viral") or an English equivalent ("guaranteed viral",
    "guaranteed FYP", "guaranteed to go viral", "guarantee* viral/FYP",
    "will definitely go viral", etc.) as a PROMISE (not as a mention of
    the ban — lines containing a negation word, or whose PREVIOUS line
    contains one because the sentence wraps, are exempt) -> FAIL.

Usage: python3 scripts/lint_skills.py [--root .]
Needs PyYAML for the frontmatter check (pip install pyyaml); rest stdlib.
"""

import os
import re
import sys
from datetime import date

try:
    import yaml  # PyYAML — required for frontmatter validation (see check_frontmatter)
except ImportError:
    yaml = None

LABEL_RE = re.compile(
    r"\[(teruji|dari-repo|perlu-verifikasi|tested|from-repo|needs-verification)\]")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")

# Check 6 (v3.0.0): a recipe = a tool command that is RUN, not just mentioned.
# Pattern: tool at line start / after `$`, `&&`, `;`, `|`. Deliberately does
# NOT use raw word occurrences ("remotion-shorts", path "/path/ke/yt-dlp")
# because those are not run recipes (probe 4 Dec 2026: the raw pattern
# gave false positives in the README flow diagram + YAML config blocks).
RECIPE_CMD_RE = re.compile(
    r"(^|[;&|]\s*|\$\s*)(ffmpeg|ffprobe|yt-dlp|scenedetect|"
    r"npx\s+remotion|remotion\s+(render|studio|lambda)|pip\s+install)\b",
    re.M,
)
LAST_VERIFIED_RE = re.compile(r"last_verified:\s*(\d{4})-(\d{2})-(\d{2})")
LAST_VERIFIED_MAX_AGE_DAYS = 120

# Check 8 (v3.0.0): FYP/viral guarantee claims — positive-promise patterns.
# Indonesian patterns are kept (they still catch Indonesian prose) and
# English equivalents are added so translated prose is caught too. These
# are DETECTION patterns for banned claims, not claims themselves.
CLAIM_RE_LIST = [
    re.compile(r"pasti\s+(masuk\s+|jadi\s+)?(fyp|viral)\b", re.I),
    re.compile(r"dijamin\s+(masuk\s+)?(fyp|viral)\b", re.I),
    re.compile(r"menjamin\s+(fyp|viral)\b", re.I),
    re.compile(r"jaminan\s+(fyp|viral)\b", re.I),
    re.compile(r"guaranteed\s+(to\s+(go|hit|reach)\s+)?(fyp|viral)\b", re.I),
    re.compile(r"guarantee[sd]?\s+(to\s+(go|hit|reach)\s+)?(fyp|viral)\b", re.I),
    re.compile(r"guaranteeing\s+(fyp|viral)\b", re.I),
    re.compile(r"(fyp|viral)\s+guarantee[sd]?\b", re.I),
    re.compile(r"will\s+(definitely|certainly|surely)\s+(go\s+)?(fyp|viral)\b", re.I),
    re.compile(r"(sure|certain)\s+to\s+(go\s+)?(fyp|viral)\b", re.I),
    re.compile(r"100%\s+(fyp|viral)\b", re.I),
]
# Lines that MENTION the phrase as a ban/rejection, not a promise — exempt
# (every occurrence of the phrase in repo v2.0.0 is such a ban mention;
# probe 4 Dec 2026: 21 occurrences, 0 positive promises). Indonesian and
# English negation words; English ones are space-padded where a bare
# substring would match inside other words ("no" in "now").
CLAIM_NEGATION_WORDS = (
    "tidak", "tanpa", "jangan", "bukan", "dilarang", "larangan",
    "menolak", "tolak", "0 klaim",
    " not ", " no ", "never", "don't", "do not", "without", "prohibit",
    "banned", "ban on", "reject", "0 claim", "no guarantee",
    '0 "', "zero claims", "no claims",
)

# Files exempt from the personal-path check (dated historical documents).
PERSONAL_EXEMPT = {"docs/AUDIT.md", "docs/TESTING.md"}
# Allowed email patterns (generic placeholders + public SYSTEM sender
# addresses that are allowed in the repo: no-reply@whop.com,
# noreply@contentrewards.com — not personal emails).
EMAIL_ALLOW = ("@example.com", "@example.org", "@example.net", "@example.invalid")
EMAIL_ALLOW_EXACT = {"no-reply@whop.com", "noreply@contentrewards.com"}

errors: list[str] = []
warnings: list[str] = []


def rel(path: str, root: str) -> str:
    return os.path.relpath(path, root)


def check_frontmatter(path: str, lines: list[str], r: str) -> None:
    if not lines or lines[0].strip() != "---":
        errors.append(f"{r}: no YAML frontmatter (line 1 must be '---')")
        return
    end = None
    for i in range(1, min(len(lines), 30)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        errors.append(f"{r}: frontmatter not closed with '---'")
        return
    head = "\n".join(lines[1:end])
    # Parse YAML strictly — do NOT just regex-check for 'name:'/'description:'
    # presence: an unquoted description containing ': ' passes the regex but
    # fails to parse on GitHub ("mapping values are not allowed") — the
    # 4 Dec 2026 bug that broke 4 of 8 frontmatters (clip-production,
    # editing-advanced, fyp-strategy, clip-performance-loop).
    if yaml is None:
        errors.append(f"{r}: PyYAML not installed — frontmatter cannot be validated (pip install pyyaml)")
    else:
        try:
            data = yaml.safe_load(head)
        except yaml.YAMLError as e:
            errors.append(f"{r}: invalid frontmatter YAML: {e}")
            data = None
        if data is not None:
            if not isinstance(data, dict):
                errors.append(f"{r}: frontmatter must be a YAML mapping (name/description)")
            else:
                if not data.get("name"):
                    errors.append(f"{r}: frontmatter has no 'name:'")
                if not data.get("description"):
                    errors.append(f"{r}: frontmatter has no 'description:'")
    if len(lines) > 300:
        errors.append(f"{r}: {len(lines)} lines — SKILL.md must be <= 300 lines")
    elif len(lines) > 280:
        warnings.append(f"{r}: {len(lines)} lines — approaching the 300 limit")


def check_links(path: str, lines: list[str], r: str, root: str) -> None:
    base = os.path.dirname(path)
    for i, line in enumerate(lines, 1):
        for m in LINK_RE.finditer(line):
            target = m.group(1)
            if target.startswith(("http://", "https://", "#", "mailto:")):
                continue
            target = target.split("#")[0]
            if not target:
                continue
            full = os.path.normpath(os.path.join(base, target))
            if not os.path.exists(full):
                errors.append(f"{r}:{i}: broken relative link -> {target}")


def check_personal(path: str, lines: list[str], r: str) -> None:
    if r in PERSONAL_EXEMPT:
        return
    for i, line in enumerate(lines, 1):
        if re.search(r"/home/[^/\s]+", line) or re.search(r"/Users/[^/\s]+", line):
            errors.append(f"{r}:{i}: personal path detected: {line.strip()[:90]}")
        if "C:\\Users" in line:
            errors.append(f"{r}:{i}: Windows personal path detected")
        for m in EMAIL_RE.finditer(line):
            addr = m.group(0)
            if addr in EMAIL_ALLOW_EXACT:
                continue
            if addr.startswith("<") or any(addr.endswith(s) for s in EMAIL_ALLOW):
                continue
            if "<" in line[max(0, m.start() - 1):m.start()]:
                continue
            errors.append(f"{r}:{i}: real email detected: {addr}")


def check_recipes(path: str, lines: list[str], r: str) -> None:
    i = 0
    n = len(lines)
    while i < n:
        line = lines[i]
        fence = re.match(r"^```(\w*)\s*$", line.strip())
        if not fence:
            i += 1
            continue
        lang = fence.group(1).lower()
        j = i + 1
        body = []
        while j < n and not lines[j].strip().startswith("```"):
            body.append(lines[j])
            j += 1
        text = "\n".join(body)
        needs_label = False
        if lang in ("bash", "sh", "zsh", "shell", "") and re.search(
            r"\b(ffmpeg|yt-dlp)\b", text
        ):
            needs_label = True
        if lang in ("tsx", "ts", "jsx", "js") and "remotion" in text.lower():
            needs_label = True
        if needs_label:
            before = "\n".join(lines[max(0, i - 6):i])
            after = "\n".join(lines[j + 1:j + 4]) if j + 1 < n else ""
            if not (LABEL_RE.search(before) or LABEL_RE.search(after)):
                errors.append(
                    f"{r}:{i + 1}: recipe without a status label "
                    "[teruji]/[dari-repo]/[perlu-verifikasi] "
                    "(or [tested]/[from-repo]/[needs-verification])"
                )
        # Check 6 (v3.0.0): NEW recipes outside the FAIL scope above —
        # ffprobe / npx remotion / scenedetect commands, or ffmpeg/yt-dlp in
        # another language tag. The label may be inside the block (e.g. a
        # `# [teruji]` comment, as in remotion-shorts/SKILL.md:149).
        # No label -> WARN.
        # The before/after window is CUT at fence boundaries: a neighbouring
        # block's label (closing/opening inside the window) must not be
        # inherited — without this cut, an unlabeled block standing right
        # before a labeled block passes silently (found in negative testing).
        if not needs_label and RECIPE_CMD_RE.search(text):
            before_lines = lines[max(0, i - 6):i]
            cut = [k for k, ln in enumerate(before_lines)
                   if ln.strip().startswith("```")]
            if cut:
                before_lines = before_lines[cut[-1] + 1:]
            after_lines = lines[j + 1:j + 4]
            cut2 = [k for k, ln in enumerate(after_lines)
                    if ln.strip().startswith("```")]
            if cut2:
                after_lines = after_lines[:cut2[0]]
            before = "\n".join(before_lines)
            after = "\n".join(after_lines)
            if not (LABEL_RE.search(before) or LABEL_RE.search(after)
                    or LABEL_RE.search(text)):
                warnings.append(
                    f"{r}:{i + 1}: new recipe without a status label "
                    "[teruji]/[dari-repo]/[perlu-verifikasi] "
                    "(or [tested]/[from-repo]/[needs-verification])"
                )
        i = j + 1


def check_last_verified(path: str, lines: list[str], r: str) -> None:
    """Check 7 (v3.0.0): `last_verified:` older than 120 days -> WARN.
    Applies to ALL .md files, not just campaigns — a stale verification
    date misleads readers just as much in any skill. The `YYYY-MM-DD`
    placeholder does not match the regex.
    Deliberately NO "future date" warning: the VM clock runs UTC while
    repo dates use WIB (4 Dec 2026 03:xx WIB = 3 Dec 2026 20:xx UTC), so
    today's WIB date reads as "tomorrow" to UTC date.today() — that is
    not a content error."""
    today = date.today()
    for i, line in enumerate(lines, 1):
        for m in LAST_VERIFIED_RE.finditer(line):
            d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            age = (today - d).days
            if age > LAST_VERIFIED_MAX_AGE_DAYS:
                warnings.append(
                    f"{r}:{i}: last_verified {d} is {age} days old "
                    f"(>120 days) — re-check"
                )


def check_guarantee_claims(path: str, lines: list[str], r: str) -> None:
    """Check 8 (v3.0.0): banned FYP/viral guarantee claims -> FAIL.
    Only positive promises are caught; lines mentioning the phrase as a
    ban/rejection (containing a CLAIM_NEGATION_WORDS word) are exempt —
    see the list above. The rejection may be on the PREVIOUS line:
    rejection sentences often wrap over two lines (e.g.
    "...Tidak ada teknik di sini" / "> yang menjamin FYP/viral." in
    clipkit.md) — without this window, a wrapped rejection would FAIL.
    The window looks BACK only (1 line), not forward: a positive promise
    must not be rescued by a rejection on the next line."""
    for i, line in enumerate(lines, 1):
        if not any(p.search(line) for p in CLAIM_RE_LIST):
            continue
        # Space-padded so " no "/" not " also match at line start/end.
        context = " " + line.lower() + " "
        if i >= 2:
            context = " " + lines[i - 2].lower() + " " + context
        if any(w in context for w in CLAIM_NEGATION_WORDS):
            continue
        errors.append(
            f"{r}:{i}: banned FYP/viral guarantee claim: {line.strip()[:90]}"
        )


def check_campaigns(root: str) -> None:
    path = os.path.join(root, "skills/whop-clip-ship/campaign-rules.md")
    r = "skills/whop-clip-ship/campaign-rules.md"
    if not os.path.exists(path):
        errors.append(f"{r}: file not found")
        return
    with open(path, encoding="utf-8") as f:
        text = f.read()
    # Split per campaign: level 2/3 headings naming a campaign.
    sections = re.split(r"(?m)^#{2,3}\s+", text)
    today = date.today()
    found = 0
    for sec in sections:
        head = sec.split("\n", 1)[0].strip().lower()
        if not any(k in head for k in ("mumford", "ella", "slash")):
            continue
        # Ignore archive sections (heading contains 'arsip'/'archive').
        if "arsip" in head or "archive" in head:
            continue
        found += 1
        if "status:" not in sec:
            errors.append(f"{r} [{head}]: no 'status:'")
        m = re.search(r"last_verified:\s*(\d{4})-(\d{2})-(\d{2})", sec)
        if not m:
            errors.append(f"{r} [{head}]: no 'last_verified: YYYY-MM-DD'")
        else:
            d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            if (today - d).days > 120:
                warnings.append(
                    f"{r} [{head}]: last_verified {d} is >120 days old — check live"
                )
        m2 = re.search(r"expires:\s*(\d{4})-(\d{2})-(\d{2})", sec)
        if m2:
            d2 = date(int(m2.group(1)), int(m2.group(2)), int(m2.group(3)))
            status = re.search(r"status:\s*(\w+)", sec)
            st = status.group(1) if status else "?"
            if d2 < today and st in ("aktif", "kandidat", "active", "candidate"):
                errors.append(
                    f"{r} [{head}]: expires {d2} has passed but status is '{st}'"
                )
    if found == 0:
        warnings.append(f"{r}: no campaign blocks (Mumford/Ella/Slash)")


def main() -> int:
    root = sys.argv[sys.argv.index("--root") + 1] if "--root" in sys.argv else "."
    root = os.path.abspath(root)
    md_files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in (".git", "node_modules")]
        for fn in filenames:
            if fn.endswith(".md"):
                md_files.append(os.path.join(dirpath, fn))
    md_files.sort()
    for path in md_files:
        r = rel(path, root)
        with open(path, encoding="utf-8", errors="strict") as f:
            lines = f.read().splitlines()
        if os.path.basename(path) == "SKILL.md":
            check_frontmatter(path, lines, r)
        check_links(path, lines, r, root)
        check_personal(path, lines, r)
        check_recipes(path, lines, r)
        check_last_verified(path, lines, r)
        check_guarantee_claims(path, lines, r)
    check_campaigns(root)
    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"FAIL: {e}")
    print(f"\n{len(md_files)} .md files checked: "
          f"{len(errors)} failed, {len(warnings)} warnings")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
