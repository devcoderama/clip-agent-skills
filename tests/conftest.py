"""Shared test helpers for clip-agent-skills.

- REPO_ROOT: repo root (parent of the tests/ folder).
- Local PYTHONPATH: the user-site package dir
  ($HOME/.local/lib/python3.12/site-packages) holds
  pytest/opencv/faster-whisper on this VM — system python3 does NOT
  put it on sys.path, so subprocesses running repo scripts must carry
  this env (see run_script).
"""

import importlib.util
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

USER_SITE = Path.home() / ".local" / "lib" / "python3.12" / "site-packages"


def script_env(extra=None):
    """Env for repo-script subprocesses: PYTHONPATH + user-site if present."""
    env = dict(os.environ)
    parts = [p for p in env.get("PYTHONPATH", "").split(os.pathsep) if p]
    if USER_SITE.is_dir() and str(USER_SITE) not in parts:
        parts.append(str(USER_SITE))
    env["PYTHONPATH"] = os.pathsep.join(parts)
    if extra:
        env.update(extra)
    return env


def load_script(rel_path):
    """Load one repo script (not a package) as a module, to test pure
    functions without a subprocess. Example: load_script("skills/clip-production/scripts/make_ass.py")
    """
    path = REPO_ROOT / rel_path
    name = path.stem + "_mod"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_script(rel_path, args, cwd=None, timeout=60):
    """Run a repo script as a subprocess (like real usage).

    Returns CompletedProcess. env already carries PYTHONPATH + user-site.
    """
    import subprocess

    cmd = [sys.executable, str(REPO_ROOT / rel_path), *args]
    return subprocess.run(
        cmd, capture_output=True, text=True, timeout=timeout,
        cwd=str(cwd or REPO_ROOT), env=script_env(),
    )


def write_json(tmp_path, name, data):
    """Write a dict as JSON in tmp_path, return its Path."""
    import json

    path = Path(tmp_path) / name
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
