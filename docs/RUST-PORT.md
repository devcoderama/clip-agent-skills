# Rust port plan for clipcore — benchmark first

Status: phase 1 = benchmark + decision only. No script was ported.
Benchmark numbers are `[tested]` (measured 2026-12-12, see method).
Rust speedup estimates are `[needs-verification]` until a port proves them.

## Method [tested]

- Machine: shared VM, 4 vCPU, 7.8 GB RAM, Python 3.12.3, ffmpeg/ffprobe
  on PATH. Other teams were running; CPU pressure `some avg10` reached
  44–90% during runs, so absolute wall times are inflated and noisy.
  The subprocess-vs-Python split is the decision-grade number.
- Every case: 3 runs, median reported. Sequential only, `nice -n 10`,
  `ionice -c3`, `TMPDIR=~/tmp-clip` (disk, not tmpfs). A run waited
  while `MemAvailable < 1200 MB` (gate fired 4 times).
- Split measured by wrapping `subprocess.Popen` wait/communicate time
  inside the script process; `time` wall = outer process wall;
  cProfile used on light candidates (make_ass: PIL import alone was
  ~0.18–0.23 s of 0.40 s profile total).
- Peak RSS via `getrusage` (self / children) — `/usr/bin/time -v` is
  not installed on this VM.
- Fixtures: real clip `ella-folder3-billboard-truck-youtube.mp4`
  (1080x1920, 20.1 s, 30 fps), 150-word words.json, moments.json,
  shots.json, 1000-row metrics CSV (template schema), repo example
  CSVs, fresh-TTL clip.json. Python env: user-site on PYTHONPATH,
  same as `run_tests.sh`.
- Resource log: candidates run started MemAvailable 1395 MB, min
  1395 MB, load 0.77/2.71/2.98, cpu pressure some avg10=90.22,
  memory pressure some avg10=0.02. Rest-of-inventory run started
  MemAvailable 2106 MB, min 1163 MB (gate waited), load
  5.38/7.46/6.39, cpu pressure some avg10=44.07, memory pressure
  some avg10=8.42 / full avg10=7.63. No OOM.

## Port candidates (Rams order) [tested]

Wall = outer median; inner = script-process median; Py = inner minus
subprocess wait. RSS = peak self/children MB.

| Script (case) | Wall s | Inner s | Subproc s | Py s | Py % | Calls | RSS MB | Heavy deps |
|---|---:|---:|---:|---:|---:|---:|---|---|
| qa_check.py full (ella + ASS) | 208.1 | 207.4 | 203.6 | 3.8 | 1.8 | 32 | 55/175 | PIL+numpy (optional) |
| qa_check.py --no-pixel | 90.8 | 90.3 | 88.1 | 2.2 | 2.4 | 12 | 35/112 | — |
| make_ass.py (150 words) | 0.27 | 0.16 | 0.02 | 0.14 | 85 | 1 | 23/21 | PIL (font metrics) |
| pacing_report.py --shots | 0.13 | 0.03 | 0 | 0.03 | 100 | 0 | 14/0 | — |
| pacing_report.py --video | 14.4 | 14.2 | 14.2 | 0.03 | 0.2 | 2 | 14/113 | — |
| score_hook.py --demo | 0.27 | 0.09 | 0 | 0.09 | 100 | 0 | 14/0 | — |
| analyze_metrics.py (1000 rows) | 0.38 | 0.19 | 0 | 0.19 | 100 | 0 | 18/0 | — |
| campaign_calc.py --demo (fresh TTL) | 0.20 | 0.08 | 0 | 0.08 | 100 | 0 | 15/0 | — |
| preflight.py (fresh TTL) | 0.21 | 0.09 | 0 | 0.09 | 100 | 0 | 15/0 | — |

Notes: qa_check full exited 1 (pixel FAIL items on this fixture),
--no-pixel exited 0. campaign_calc/preflight first refused stale
campaign facts (TTL rules working); numbers above use fresh
`--*-verified-at` values so the full path is measured. Python
interpreter startup + imports ≈ outer minus inner ≈ 0.1–0.2 s for
light scripts under load.

## Rest of inventory [tested]

| Script (case) | Wall s | Py % | Py s | Calls | RSS MB | Heavy deps / note |
|---|---:|---:|---:|---:|---|---|
| upload_package.py (ella cover) | 235.2 | 99.6 | 232.9 | 1 | 175/53 | opencv+numpy; cover-frame scoring in-process |
| auto_punch.py (ella render) | 146.8 | 1.1 | 1.6 | 5 | 31/544 | numpy; ffmpeg-bound |
| hook_reorder.py (ella render) | 143.7 | 0.1 | 0.2 | 3 | 14/1501 | ffmpeg-bound |
| loop_ending.py (ella render) | 175.8 | 0.2 | 0.3 | 5 | 14/657 | ffmpeg-bound |
| reframe.py blur-bg (ella) | 123.5 | 0.0 | 0.03 | 2 | 14/563 | opencv lazy (face modes only) |
| remove_deadair.py (ella) | 171.5 | 0.0 | 0.04 | 5 | 14/525 | ffmpeg-bound; exit 1 A/V diff on fixture |
| duck_music.py (20 s wav) | 2.1 | 25.2 | 0.48 | 5 | 30/48 | stdlib PCM math |
| find_moments.py local, no scenes | 1.3 | 39.9 | 0.44 | 2 | 29/52 | yt-dlp/whisper paths not run |
| lint_skills.py (140 md) | 1.1 | 100 | 0.99 | 0 | 15/0 | stdlib |
| import_metrics.py (example CSV) | 0.29 | 100 | 0.13 | 0 | 15/0 | stdlib |
| retention_curve.py (example CSV) | 0.58 | 100 | 0.11 | 0 | 14/0 | stdlib |
| clipkit.py --help | 0.28 | 100 | 0.16 | 0 | 20/0 | orchestrator; heavy path not benchmarked: download/render pipeline |
| transcribe_words.py --help | 0.60 | 100 | 0.43 | 0 | 27/0 | never port (faster-whisper) |
| sync_words.py --help | 0.20 | 100 | 0.04 | 0 | 14/0 | never port (faster-whisper path) |
| smooth_track.py --help | 0.18 | 100 | 0.07 | 0 | 15/0 | never port (OpenCV YuNet) |
| smooth_track_v7.py --help | 0.23 | 100 | 0.10 | 0 | 18/0 | never port (OpenCV YuNet) |
| openverse smoke_test.py --help | 0.27 | 100 | 0.16 | 0 | 21/0 | not benchmarked: network API |
| whisper smoke_test.py --help | 0.20 | 100 | 0.08 | 0 | 14/0 | not benchmarked: model download/inference |
| check_links.py | — | — | — | — | — | not benchmarked: network HEAD checks |

Render-script wall times are dominated by ffmpeg under CPU
contention + nice; do not read them as script quality. Their
Python-side share (≤1.1%) is the point.

## Decision (rule: Py >30% AND Rust ≥2x on that part, or removes a dependency)

Port, in Rams order, one PR each:

1. **qa_check.py pixel/caption checks** — Py only 1.8%, so speed
   alone fails the rule. Justified only by dependency removal
   (PIL+numpy become optional-free) and by batching: full QA spawns
   32 subprocesses vs 12 without pixel; 20 extra ffmpeg frame
   extractions dominate. A Rust port that spawns the same ffmpeg
   calls saves ~2% wall `[needs-verification]`; batching frame
   extraction into fewer ffmpeg calls is the real win and is
   language-neutral — do that first or inside the port.
2. **make_ass.py** — Py 85%, removes PIL (import ≈0.2 s of the run).
   Passes the rule. Risk: byte-identical .ass needs identical font
   metrics; PIL ImageFont vs a Rust font stack + font discovery
   (the 1 subprocess, ~0.02 s) may chunk words differently.
   clipcore `ass` already exists but emits event-per-word, not
   make_ass `\k` karaoke — parity target is make_ass output.
3. **upload_package.py cover scoring** (not in Rams order, found by
   benchmark) — Py 99.6%, 233 s median under load, opencv+numpy,
   175 MB self RSS. Biggest measurable win in the repo. Needs Rams
   decision to add to the queue; YuNet face scoring inside it must
   stay spawn-only or be dropped, per never-port rule.

Defer (Py 100% but absolute ≤0.2 s inner; Rust saves mostly the
~0.1–0.2 s interpreter startup, `[needs-verification]`):
pacing_report.py (video mode is 99.8% subprocess anyway),
score_hook.py, analyze_metrics.py (revisit if metrics files grow
past ~10k rows), campaign_calc.py, preflight.py (already partly in
clipcore `preflight`), import_metrics.py, retention_curve.py,
lint_skills.py (0.99 s; CI-only, port only if lint grows).

Never port: transcribe_words.py, sync_words.py whisper path,
whisper smoke_test, yt-dlp paths (clipkit/find_moments downloads),
ffmpeg calls themselves, Remotion/Node, smooth_track*.py (YuNet).
Rust may only spawn them. Render scripts (auto_punch, hook_reorder,
loop_ending, reframe, remove_deadair) stay Python: Py ≤1.1%.
duck_music.py Py 25% <30% and 0.48 s — defer.
find_moments.py local Py 39.9% but 0.44 s and its heavy paths are
yt-dlp/whisper — defer.

## Parity gate (per port, before deprecating Python)

- Golden tests in tests/fixtures: same input → Rust vs Python.
  Identical PASS/FAIL and exit code; numeric diff within stated
  tolerance per check; make_ass .ass byte-identical.
- Python script stays as fallback until parity passes 20 runs
  (CI + real clips); only then mark deprecated, never delete in
  the same PR.
- CLI contract: clipcore subcommand style, short PASS/FAIL by
  default, `--json` for machines, exit 0/1/2. SKILL.md keeps the
  manual/Python fallback documented.
- Stop and report after each script: speedup number, parity
  result, anything that differed. New command gets `[tested]`
  only after parity + benchmark evidence lands in docs/TESTING.md;
  until then `[needs-verification]`.

## Distribution plan (written plan only, phase 1)

- CI builds release binaries on tags: linux x86_64, linux aarch64,
  macOS, Windows, with SHA-256 checksums published beside assets.
- Agents download a pinned tagged release, verify checksum, and
  never build from main automatically (matches AUTO-UPDATE rule:
  release tags only, never raw main).
- clipcore stays serde-only unless a port proves a new dependency
  pays for itself in the benchmark.
