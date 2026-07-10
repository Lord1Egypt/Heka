#!/usr/bin/env bash
# Heka one-line installer:
#   curl -fsSL https://raw.githubusercontent.com/Lord1Egypt/Heka/main/install.sh | bash
set -euo pipefail

REPO="https://github.com/Lord1Egypt/Heka"
DEST="${HEKA_HOME:-$HOME/.heka}"

if ! command -v python3 >/dev/null 2>&1; then
    echo "heka: python3 is required" >&2
    exit 1
fi

if [ -d "$DEST/.git" ]; then
    git -C "$DEST" pull --ff-only --quiet
    echo "heka: updated $DEST"
else
    git clone --depth 1 --quiet "$REPO" "$DEST"
    echo "heka: installed to $DEST"
fi

python3 "$DEST/heka.py" inject
echo
echo "Done. Check anytime with:  python3 $DEST/heka.py status"
echo "Undo anytime with:         python3 $DEST/heka.py uninstall"
