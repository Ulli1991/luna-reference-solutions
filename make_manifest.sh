#!/bin/bash
# Regenerate or verify MANIFEST.json portably on macOS and Linux:
#   ./make_manifest.sh            # regenerate MANIFEST.json
#   ./make_manifest.sh --check    # verify MANIFEST.json and N-body/hydro schemas without modifying files
# Backed by zero-dependency Python 3 stdlib script make_manifest.py (replaces Linux-only sha256sum / stat -c).
set -euo pipefail
cd "$(dirname "$0")"
exec python3 ./make_manifest.py "$@"
