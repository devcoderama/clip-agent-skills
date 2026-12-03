#!/usr/bin/env python3
"""Lint skill repo clip-agent-skills.

Checks (exit 1 bila ada yang gagal):
 1. Setiap SKILL.md punya YAML frontmatter (name, description) yang VALID —
    di-parse ketat dengan PyYAML — dan <= 300 baris.
 2. Tautan relatif (.md) valid — mengarah ke file yang ada.
 3. Tidak ada path/data pribadi (/home/, /Users/, email asli).
    Dikecualikan: docs/AUDIT.md (dokumen audit bertanggal — mencatat temuan,
    bukan aturan) dan placeholder generik (example.com, <...>).
 4. Setiap campaign di campaign-rules.md punya status + last_verified;
    campaign aktif/kandidat tidak boleh punya `expires:` yang sudah lewat.
 5. Setiap resep ffmpeg/yt-dlp/Remotion (fenced code block) punya label status
    [teruji] / [dari-repo] / [perlu-verifikasi] di dekatnya (6 baris sebelum
    fence atau 3 baris sesudah fence ditutup).

Penggunaan: python3 scripts/lint_skills.py [--root .]
Butuh PyYAML untuk cek frontmatter (pip install pyyaml); selebihnya stdlib.
"""

import os
import re
import sys
from datetime import date

try:
    import yaml  # PyYAML — wajib untuk validasi frontmatter (lihat check_frontmatter)
except ImportError:
    yaml = None

LABEL_RE = re.compile(r"\[(teruji|dari-repo|perlu-verifikasi)\]")
EMAIL_RE = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
LINK_RE = re.compile(r"\[[^\]]*\]\(([^)\s]+)\)")
DATE_RE = re.compile(r"(\d{4})-(\d{2})-(\d{2})")

# File yang dikecualikan dari cek path pribadi (dokumen historis bertanggal).
PERSONAL_EXEMPT = {"docs/AUDIT.md", "docs/TESTING.md"}
# Pola email yang diizinkan (placeholder generik + alamat pengirim SISTEM
# publik yang memang diizinkan di repo: no-reply@whop.com,
# noreply@contentrewards.com — bukan email pribadi).
EMAIL_ALLOW = ("@example.com", "@example.org", "@example.net", "@example.invalid")
EMAIL_ALLOW_EXACT = {"no-reply@whop.com", "noreply@contentrewards.com"}

errors: list[str] = []
warnings: list[str] = []


def rel(path: str, root: str) -> str:
    return os.path.relpath(path, root)


def check_frontmatter(path: str, lines: list[str], r: str) -> None:
    if not lines or lines[0].strip() != "---":
        errors.append(f"{r}: tidak ada YAML frontmatter (baris 1 harus '---')")
        return
    end = None
    for i in range(1, min(len(lines), 30)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        errors.append(f"{r}: frontmatter tidak ditutup '---'")
        return
    head = "\n".join(lines[1:end])
    # Parse YAML secara ketat — JANGAN hanya cek keberadaan 'name:'/'description:'
    # dengan regex: deskripsi tanpa kutip yang mengandung ': ' lolos regex tapi
    # gagal di-parse GitHub ("mapping values are not allowed") — bug 4 Des 2026
    # yang merusak 4 dari 8 frontmatter (clip-production, editing-advanced,
    # fyp-strategy, clip-performance-loop).
    if yaml is None:
        errors.append(f"{r}: PyYAML tidak terpasang — frontmatter tidak bisa divalidasi (pip install pyyaml)")
    else:
        try:
            data = yaml.safe_load(head)
        except yaml.YAMLError as e:
            errors.append(f"{r}: frontmatter YAML tidak valid: {e}")
            data = None
        if data is not None:
            if not isinstance(data, dict):
                errors.append(f"{r}: frontmatter harus mapping YAML (name/description)")
            else:
                if not data.get("name"):
                    errors.append(f"{r}: frontmatter tidak punya 'name:'")
                if not data.get("description"):
                    errors.append(f"{r}: frontmatter tidak punya 'description:'")
    if len(lines) > 300:
        errors.append(f"{r}: {len(lines)} baris — SKILL.md harus <= 300 baris")
    elif len(lines) > 280:
        warnings.append(f"{r}: {len(lines)} baris — mendekati batas 300")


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
                errors.append(f"{r}:{i}: tautan relatif rusak -> {target}")


def check_personal(path: str, lines: list[str], r: str) -> None:
    if r in PERSONAL_EXEMPT:
        return
    for i, line in enumerate(lines, 1):
        if re.search(r"/home/[^/\s]+", line) or re.search(r"/Users/[^/\s]+", line):
            errors.append(f"{r}:{i}: path pribadi terdeteksi: {line.strip()[:90]}")
        if "C:\\Users" in line:
            errors.append(f"{r}:{i}: path pribadi Windows terdeteksi")
        for m in EMAIL_RE.finditer(line):
            addr = m.group(0)
            if addr in EMAIL_ALLOW_EXACT:
                continue
            if addr.startswith("<") or any(addr.endswith(s) for s in EMAIL_ALLOW):
                continue
            if "<" in line[max(0, m.start() - 1):m.start()]:
                continue
            errors.append(f"{r}:{i}: email asli terdeteksi: {addr}")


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
                    f"{r}:{i + 1}: resep tanpa label status "
                    "[teruji]/[dari-repo]/[perlu-verifikasi]"
                )
        i = j + 1


def check_campaigns(root: str) -> None:
    path = os.path.join(root, "skills/whop-clip-ship/campaign-rules.md")
    r = "skills/whop-clip-ship/campaign-rules.md"
    if not os.path.exists(path):
        errors.append(f"{r}: file tidak ditemukan")
        return
    with open(path, encoding="utf-8") as f:
        text = f.read()
    # Bagi per campaign: heading level 2/3 yang menyebut nama campaign.
    sections = re.split(r"(?m)^#{2,3}\s+", text)
    today = date.today()
    found = 0
    for sec in sections:
        head = sec.split("\n", 1)[0].strip().lower()
        if not any(k in head for k in ("mumford", "ella", "slash")):
            continue
        # Abaikan bagian arsip (heading mengandung 'arsip').
        if "arsip" in head:
            continue
        found += 1
        if "status:" not in sec:
            errors.append(f"{r} [{head}]: tidak ada 'status:'")
        m = re.search(r"last_verified:\s*(\d{4})-(\d{2})-(\d{2})", sec)
        if not m:
            errors.append(f"{r} [{head}]: tidak ada 'last_verified: YYYY-MM-DD'")
        else:
            d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            if (today - d).days > 120:
                warnings.append(
                    f"{r} [{head}]: last_verified {d} sudah >120 hari — cek live"
                )
        m2 = re.search(r"expires:\s*(\d{4})-(\d{2})-(\d{2})", sec)
        if m2:
            d2 = date(int(m2.group(1)), int(m2.group(2)), int(m2.group(3)))
            status = re.search(r"status:\s*(\w+)", sec)
            st = status.group(1) if status else "?"
            if d2 < today and st in ("aktif", "kandidat"):
                errors.append(
                    f"{r} [{head}]: expires {d2} sudah lewat tapi status '{st}'"
                )
    if found == 0:
        warnings.append(f"{r}: tidak ada blok campaign (Mumford/Ella/Slash)")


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
    check_campaigns(root)
    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"FAIL: {e}")
    print(f"\n{len(md_files)} file .md diperiksa: "
          f"{len(errors)} gagal, {len(warnings)} peringatan")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
