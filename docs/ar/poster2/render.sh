#!/usr/bin/env bash
# Build and print the poster: data -> HTML -> PDF + PNG. Run from anywhere.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"
ROOT="$(cd "$HERE/../../.." && pwd)"
PW_ROOT="${PW_ROOT:-/tmp/claude-20785/-u-student-2023-es23btech11010-ReTabSyn/c7523cf8-8aaf-41ed-868b-d2e71f90ac85/scratchpad}"
PY="${PY:-$HOME/.conda/envs/retabsyn_ar/bin/python}"
cd "$ROOT"
[ "${SKIP_COLLECT:-0}" = 1 ] || "$PY" "$HERE/collect.py" > /dev/null
"$PY" "$HERE/build.py"
PLAYWRIGHT_BROWSERS_PATH="$PW_ROOT/pwbrowsers" LD_LIBRARY_PATH="$PW_ROOT/libenv/lib" \
  "$PW_ROOT/pwenv/bin/python" "$HERE/render.py" "${1:-1}"
