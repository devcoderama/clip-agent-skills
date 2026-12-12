#!/usr/bin/env bash
# verify-fixtures.sh — check sha256 + ffprobe for all fixtures WITHOUT re-downloading.
#
#   ./verify-fixtures.sh [--only ID]...
#
# Exit 0 if all requested fixtures are OK, 1 if any FAIL / are missing.
# Implementation: fetch-fixtures.sh --verify-only (single source of check logic).
set -euo pipefail
cd "$(dirname "$0")"
exec ./fetch-fixtures.sh --verify-only "$@"
