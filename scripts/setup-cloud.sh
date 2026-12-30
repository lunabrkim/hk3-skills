#!/usr/bin/env bash
# Run in the environment preparation phase with package-manager access.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
font_dir="${HK3_FONT_DIR:-/usr/share/fonts/opentype/noto}"
packages=()
for face in NotoSansCJK-Regular.ttc NotoSansCJK-Bold.ttc NotoSerifCJK-Bold.ttc; do
  if [[ ! -f "$font_dir/$face" ]]; then packages+=(fonts-noto-cjk); break; fi
done
if ! command -v libreoffice >/dev/null && ! command -v soffice >/dev/null; then
  packages+=(libreoffice-writer libreoffice-impress)
fi
if ! python3 -c "import ensurepip" >/dev/null 2>&1; then packages+=(python3-venv); fi
if (( ${#packages[@]} )); then
  if ! command -v apt-get >/dev/null; then
    echo "Install required packages manually: ${packages[*]}" >&2; exit 1
  fi
  if [[ "$(id -u)" == 0 ]]; then runner=(); else runner=(sudo -n); fi
  "${runner[@]}" apt-get update
  "${runner[@]}" apt-get install -y --no-install-recommends "${packages[@]}"
fi
for face in NotoSansCJK-Regular.ttc NotoSansCJK-Bold.ttc NotoSerifCJK-Bold.ttc; do
  test -f "$font_dir/$face" || { echo "Missing font: $font_dir/$face" >&2; exit 1; }
done
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python scripts/smoke_test.py
