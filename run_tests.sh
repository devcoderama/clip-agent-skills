#!/usr/bin/env bash
# Jalankan test clip-agent-skills di VM lokal.
# WAJIB: pytest + opencv + faster-whisper hidup di user-site, dan python3
# sistem TIDAK memasukkannya ke sys.path — skrip ini men-set PYTHONPATH dulu.
# Di GitHub Actions langkah ini tidak diperlukan (pip install ke site-packages
# biasa). Pemakaian:
#   ./run_tests.sh            # semua test kecuali marker network
#   ./run_tests.sh -m network # hanya test jaringan (cek tautan live)
#   ./run_tests.sh -v         # verbose
set -euo pipefail
cd "$(dirname "$0")"
USER_SITE="$HOME/.local/lib/python3.12/site-packages"
if [ -d "$USER_SITE" ]; then
  export PYTHONPATH="${PYTHONPATH:+$PYTHONPATH:}$USER_SITE"
fi
exec python3 -m pytest "$@"
