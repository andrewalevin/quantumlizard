
#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-python}"

# Ensure pip is available.
if ! "$PYTHON" -m pip --version >/dev/null 2>&1; then
    "$PYTHON" -m ensurepip --upgrade
fi

"$PYTHON" -m pip install --upgrade pip build

rm -rf build dist *.egg-info

"$PYTHON" -m build

"$PYTHON" -m pip install --force-reinstall dist/*.whl

echo "Quantum Lizard built and installed."
