#!/usr/bin/env bash
# Assemble the static web bundle (marketing site + self-contained demo) into dist/web/.
# The demo includes an embedded deterministic engine, so the static bundle is fully
# functional without the Python API (which remains available via Docker / /v1/* when served
# by `python3 -m roamgate.server`).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="$ROOT/dist/roamgate"
rm -rf "$OUT"
mkdir -p "$OUT/demo"
cp -R "$ROOT/site/." "$OUT/"
cp -R "$ROOT/demo/." "$OUT/demo/"
echo "Built $OUT"
