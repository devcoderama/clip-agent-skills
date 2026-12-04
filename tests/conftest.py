"""Helper umum test clip-agent-skills.

- REPO_ROOT: root repo (induk folder tests/).
- PYTHONPATH lokal: paket user-site ($HOME/.local/lib/python3.12/site-packages)
  berisi pytest/opencv/faster-whisper di VM ini — python3 sistem TIDAK
  memasukkannya ke sys.path, jadi subprocess yang menjalankan skrip repo
  harus membawa env ini (lihat run_script).
"""

import importlib.util
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

USER_SITE = Path.home() / ".local" / "lib" / "python3.12" / "site-packages"


def script_env(extra=None):
    """Env untuk subprocess skrip repo: PYTHONPATH + user-site bila ada."""
    env = dict(os.environ)
    parts = [p for p in env.get("PYTHONPATH", "").split(os.pathsep) if p]
    if USER_SITE.is_dir() and str(USER_SITE) not in parts:
        parts.append(str(USER_SITE))
    env["PYTHONPATH"] = os.pathsep.join(parts)
    if extra:
        env.update(extra)
    return env


def load_script(rel_path):
    """Muat satu skrip repo (bukan paket) sebagai modul, untuk uji fungsi
    murni tanpa subprocess. Contoh: load_script("skills/clip-production/scripts/make_ass.py")
    """
    path = REPO_ROOT / rel_path
    name = path.stem + "_mod"
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def run_script(rel_path, args, cwd=None, timeout=60):
    """Jalankan skrip repo sebagai subprocess (seperti pemakaian nyata).

    Kembalikan CompletedProcess. env sudah membawa PYTHONPATH + user-site.
    """
    import subprocess

    cmd = [sys.executable, str(REPO_ROOT / rel_path), *args]
    return subprocess.run(
        cmd, capture_output=True, text=True, timeout=timeout,
        cwd=str(cwd or REPO_ROOT), env=script_env(),
    )


def write_json(tmp_path, name, data):
    """Tulis dict sebagai JSON di tmp_path, kembalikan Path-nya."""
    import json

    path = Path(tmp_path) / name
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path
