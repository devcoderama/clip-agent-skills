#!/usr/bin/env bash
# verify-fixtures.sh — cek sha256 + ffprobe semua fixture TANPA mengunduh ulang.
#
#   ./verify-fixtures.sh [--only ID]...
#
# Keluar 0 bila semua fixture yang diminta OK, 1 bila ada yang FAIL / hilang.
# Implementasi: fetch-fixtures.sh --verify-only (satu sumber logika cek).
set -euo pipefail
cd "$(dirname "$0")"
exec ./fetch-fixtures.sh --verify-only "$@"
