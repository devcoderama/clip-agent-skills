#!/usr/bin/env bash
# Run clip-agent-skills tests on the local VM.
# REQUIRED: pytest + opencv + faster-whisper live in user-site, and system
# python3 does NOT put it on sys.path — this script sets PYTHONPATH first.
# On GitHub Actions this step is not needed (pip installs into regular
# site-packages). Usage:
#   ./run_tests.sh            # all tests except the network marker
#   ./run_tests.sh -m network # network tests only (live link checks)
#   ./run_tests.sh -v         # verbose
set -euo pipefail
cd "$(dirname "$0")"
USER_SITE="$HOME/.local/lib/python3.12/site-packages"
if [ -d "$USER_SITE" ]; then
  export PYTHONPATH="${PYTHONPATH:+$PYTHONPATH:}$USER_SITE"
fi
exec python3 -m pytest "$@"
