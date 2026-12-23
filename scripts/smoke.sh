#!/usr/bin/env bash
# CLI smoke test in a fresh temporary folder. Offline; needs no Blender and no secrets.
set -euo pipefail
PY="${PYTHON:-python}"
REPO="$(cd "$(dirname "$0")/.." && pwd)"
WS="$(mktemp -d)"
trap 'rm -rf "$WS"' EXIT
cp -r "$REPO/examples" "$WS/"
cd "$WS"

"$PY" -m ghost_3d_kit doctor
"$PY" -m ghost_3d_kit plan examples/treasure-chest.json > plan1.json
"$PY" -m ghost_3d_kit plan examples/treasure-chest.json > plan2.json
"$PY" -c "import sys; sys.exit(open('plan1.json').read() != open('plan2.json').read())"
echo "plan is deterministic"

"$PY" -m ghost_3d_kit run examples/treasure-chest.json --provider mock
"$PY" -m ghost_3d_kit validate out/treasure-chest/manifest.json

set +e
"$PY" -m ghost_3d_kit run examples/treasure-chest.json --provider mock
code=$?
set -e
[ "$code" -eq 2 ] || { echo "FAIL: overwrite was not refused (exit $code)"; exit 1; }
echo "overwrite refused (exit 2)"

echo "tampered" >> out/treasure-chest/mock-artifact.json
set +e
"$PY" -m ghost_3d_kit validate out/treasure-chest/manifest.json
code=$?
set -e
[ "$code" -eq 1 ] || { echo "FAIL: tampered artifact was not detected (exit $code)"; exit 1; }
echo "tamper detected (exit 1)"
echo "SMOKE OK"
