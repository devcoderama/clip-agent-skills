# Test clip-agent-skills

Pytest framework (D9, UPGRADE-PLAN G13). Fast, RAM-light tests: no
network, no model downloads, no video rendering. Rendering/Whisper/real
video fixtures are Phase 3 work, not here.

## Running tests

On the local VM, pytest + opencv + faster-whisper live in user-site and
system python3 does NOT include it in sys.path — you **must** set PYTHONPATH
first (or use the wrapper script):

```bash
./run_tests.sh              # all tests except the network marker
./run_tests.sh -v           # verbose
./run_tests.sh -m network   # network tests only (live link checks)
./run_tests.sh -k frontmatter
```

Manual equivalent (local-use example — adjust `$HOME` if needed):

```bash
export PYTHONPATH="$HOME/.local/lib/python3.12/site-packages:$PYTHONPATH"
python3 -m pytest
```

On GitHub Actions this step is unnecessary: CI runs
`pip install pytest pyyaml opencv-python-headless` into regular site-packages.

## Marker conventions

| Marker | Meaning | Runs by default? |
|---|---|---|
| (no marker) | Fast, no network | Yes |
| `network` | Needs internet (live link checks; later: model/fixture downloads) | No — run `pytest -m network` |

`pytest.ini` sets `addopts = -m "not network"`, so plain `pytest`
always excludes network tests; a command-line `-m` flag overrides this.

## Contents of tests/

| File | What it tests |
|---|---|
| `conftest.py` | `REPO_ROOT`, `load_script()` (import a repo script as a module), `run_script()` (subprocess + correct PYTHONPATH env), `write_json()` |
| `test_lint.py` | `scripts/lint_skills.py` 0 failures; new warnings beyond the baseline (2 warnings: clip-production 300 lines, clip-performance-loop 294 lines) fail the test |
| `test_frontmatter.py` | 8 SKILL.md: strict YAML + required fields (`name`, `description`, `version`, `last_verified`) + descriptions containing `: ` must be quoted (regression test for the 4 Dec 2026 bug) |
| `test_scripts_smoke.py` | Light smoke test of each Python script: `--help`, imports, pure functions + synthetic data. Scripts needing heavy models/fixtures are SKIPPED with a clear reason |
| `test_links.py` | Unit tests for `scripts/check_links.py` (no network) + live link checks (`network`) |

## Adding a test

1. Put it in `tests/test_*.py`; `test_*` functions, no network unless
   marked `@pytest.mark.network`.
2. Need a repo script? Use `load_script("skills/.../scripts/nama.py")`
   for pure functions, or `run_script(...)` for the CLI (subprocess).
3. Need a temporary file? Use the built-in `tmp_path` fixture — do not write
   into the repo.
4. Need synthetic data (CSV/JSON/ASS/WAV)? Create it in `tmp_path` inside the test
   (see examples in `test_scripts_smoke.py`); do not commit large fixtures.
5. Need real video? See `tests/fixtures/README.md` — video is NOT
   committed; use manifest + checksum (Phase 2/3).

## Hard rules

- Campaign & platform policy beat growth tactics
  (`references/policies.md`).
- Do not write personal data (email, account names, personal paths) in repo files.
- Failing test = report the steps + state; do not retry blindly.
