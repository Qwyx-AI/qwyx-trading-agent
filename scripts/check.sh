#!/usr/bin/env bash
# The gate: the check script's own tests, then the checks on the repo.
set -euo pipefail
cd "$(dirname "$0")/.."
python3 -m pytest -q scripts/tests
python3 scripts/check.py
