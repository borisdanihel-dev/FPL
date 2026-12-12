#!/bin/bash
# FPL Edge - the cloud environment's Setup script (prereg/cloudready.md, ruling 9a).
# Paste this file's text into the environment's "Setup script" box. It installs the Python minor version the
# nightly pins and nothing else, and links it as python and python3. Keep PY_MINOR equal to python-version in
# .github/workflows/nightly.yml; worklog/cloudready/check.py checks that they agree.
# It always exits 0. If Python cannot be downloaded (Limited network), the session keeps the image's Python and
# says so; the nightly stays the reference for the pinned version.
set -u
PY_MINOR=3.14
say() { echo "cloud setup: $*"; }
if ! command -v uv >/dev/null 2>&1; then
  say "uv: not found; Python $PY_MINOR not installed; python3 is $(python3 --version 2>&1)"
  exit 0
fi
if timeout 240 uv python install "$PY_MINOR"; then
  PY="$(uv python find "$PY_MINOR")"
  BIN=/usr/local/bin
  if [ ! -w "$BIN" ]; then BIN="$HOME/.local/bin"; mkdir -p "$BIN"; fi
  ln -sf "$PY" "$BIN/python"
  ln -sf "$PY" "$BIN/python3"
  say "Python $PY_MINOR at $PY, linked as $BIN/python and $BIN/python3; python3 is now $(python3 --version 2>&1)"
else
  say "Python $PY_MINOR could not be installed (network or timeout); python3 stays $(python3 --version 2>&1); the nightly is the $PY_MINOR reference"
fi
exit 0
