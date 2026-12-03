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
 6. (v3.0.0) Resep BARU di luar cakupan cek 5 — perintah ffprobe, `npx remotion`,
    scenedetect, atau resep ffmpeg/yt-dlp dalam tag bahasa lain — juga wajib
    berlabel status (label boleh di dalam blok, mis. komentar `# [teruji]`);
    tanpa label -> WARN (bukan FAIL, karena format resep baru masih beragam).
 7. (v3.0.0) Setiap `last_verified: YYYY-MM-DD` di file .md yang sudah
    >120 hari -> WARN: cek ulang.
 8. (v3.0.0) Larangan klaim jaminan: kalimat yang menyatakan "pasti FYP",
    "pasti viral", "pasti masuk FYP", "dijamin viral", "dijamin FYP",
    "menjamin FYP/viral", atau "jaminan FYP/viral" sebagai JANJI (bukan
    sebagai penyebutan larangan — baris yang mengandung "tidak"/"tanpa"/
    "jangan"/"bukan"/"dilarang"/"larangan"/"menolak"/"tolak"/"0 klaim",
    atau baris SEBELUMNYA mengandung kata itu karena kalimat terbungkus,
    dikecualikan) -> FAIL.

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

# Cek 6 (v3.0.0): resep = perintah tool yang DIJALANKAN, bukan sekadar disebut.
# Pola: tool di awal baris / sesudah `$`, `&&`, `;`, `|`. Sengaja TIDAK
# memakai kemunculan kata mentah ("remotion-shorts", path "/path/ke/yt-dlp")
# karena itu bukan resep yang dijalankan (probe 4 Des 2026: pola mentah
# memberi false positive di diagram alur README + blok config YAML).
RECIPE_CMD_RE = re.compile(
    r"(^|[;&|]\s*|\$\s*)(ffmpeg|ffprobe|yt-dlp|scenedetect|"
    r"npx\s+remotion|remotion\s+(render|studio|lambda)|pip\s+install)\b",
    re.M,
)
LAST_VERIFIED_RE = re.compile(r"last_verified:\s*(\d{4})-(\d{2})-(\d{2})")
LAST_VERIFIED_MAX_AGE_DAYS = 120

# Cek 8 (v3.0.0): klaim jaminan FYP/viral — pola janji positif.
CLAIM_RE_LIST = [
    re.compile(r"pasti\s+(masuk\s+|jadi\s+)?(fyp|viral)\b", re.I),
    re.compile(r"dijamin\s+(masuk\s+)?(fyp|viral)\b", re.I),
    re.compile(r"menjamin\s+(fyp|viral)\b", re.I),
    re.compile(r"jaminan\s+(fyp|viral)\b", re.I),
]
# Baris yang MENYEBUT frasa itu sebagai larangan/penolakan, bukan janji —
# dikecualikan (semua kemunculan frasa itu di repo v2.0.0 adalah penyebutan
# larangan semacam ini; probe 4 Des 2026: 21 kemunculan, 0 janji positif).
CLAIM_NEGATION_WORDS = (
    "tidak", "tanpa", "jangan", "bukan", "dilarang", "larangan",
    "menolak", "tolak", "0 klaim",
)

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
        # Cek 6 (v3.0.0): resep BARU di luar cakupan FAIL di atas — perintah
        # ffprobe / npx remotion / scenedetect, atau ffmpeg/yt-dlp dalam tag
        # bahasa lain. Label boleh di dalam blok (mis. komentar `# [teruji]`,
        # seperti remotion-shorts/SKILL.md:149). Tanpa label -> WARN.
        # Jendela sebelum/sesudah DIPOTONG di batas fence: label milik blok
        # tetangga (yang tutup/buka dalam jendela) tidak boleh diwarisi —
        # tanpa pemotongan ini, blok tanpa label yang berdiri tepat sebelum
        # blok berlabel lolos diam-diam (ditemukan saat uji negatif).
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
                    f"{r}:{i + 1}: resep baru tanpa label status "
                    "[teruji]/[dari-repo]/[perlu-verifikasi]"
                )
        i = j + 1


def check_last_verified(path: str, lines: list[str], r: str) -> None:
    """Cek 7 (v3.0.0): `last_verified:` yang sudah >120 hari -> WARN.
    Berlaku untuk SEMUA file .md, bukan hanya campaign — tanggal
    verifikasi yang basi menyesatkan pembaca sama bahayanya di skill
    mana pun. Placeholder `YYYY-MM-DD` tidak cocok dengan regex.
    Sengaja TIDAK ada peringatan tanggal "masa depan": jam VM berjalan
    UTC sementara tanggal repo memakai WIB (4 Des 2026 03:xx WIB =
    3 Des 2026 20:xx UTC), sehingga tanggal hari ini di WIB terbaca
    "besok" oleh date.today() UTC — itu bukan kesalahan isi."""
    today = date.today()
    for i, line in enumerate(lines, 1):
        for m in LAST_VERIFIED_RE.finditer(line):
            d = date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
            age = (today - d).days
            if age > LAST_VERIFIED_MAX_AGE_DAYS:
                warnings.append(
                    f"{r}:{i}: last_verified {d} sudah {age} hari "
                    f"(>120 hari) — cek ulang"
                )


def check_guarantee_claims(path: str, lines: list[str], r: str) -> None:
    """Cek 8 (v3.0.0): larangan klaim jaminan FYP/viral -> FAIL.
    Hanya janji positif yang ditangkap; baris yang menyebut frasa itu
    sebagai larangan/penolakan (mengandung kata di CLAIM_NEGATION_WORDS)
    dikecualikan — lihat daftar di atas. Penolakan boleh berada di baris
    SEBELUMNYA: kalimat penolakan sering terbungkus dua baris (mis.
    "...Tidak ada teknik di sini" / "> yang menjamin FYP/viral." di
    clipkit.md) — tanpa jendela ini, penolakan yang terbungkus ikut FAIL.
    Jendela HANYA ke belakang (1 baris), bukan ke depan: janji positif
    tidak boleh diselamatkan oleh penolakan di baris berikutnya."""
    for i, line in enumerate(lines, 1):
        if not any(p.search(line) for p in CLAIM_RE_LIST):
            continue
        context = line.lower()
        if i >= 2:
            context = lines[i - 2].lower() + " " + context
        if any(w in context for w in CLAIM_NEGATION_WORDS):
            continue
        errors.append(
            f"{r}:{i}: klaim jaminan FYP/viral dilarang: {line.strip()[:90]}"
        )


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
        check_last_verified(path, lines, r)
        check_guarantee_claims(path, lines, r)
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
