#!/usr/bin/env bash
# Portable user-space installer for HyperLED-desktop (survives Bazzite rpm-ostree & SteamOS updates).
set -euo pipefail

SRC_DIR="$(cd "$(dirname "$0")" && pwd)"
APP_DIR="${XDG_DATA_HOME:-${HOME}/.local/share}/hyperled-app"
BIN_DIR="${HOME}/.local/bin"
UNIT_DIR="${XDG_CONFIG_HOME:-${HOME}/.config}/systemd/user"
DESKTOP_DIR="${XDG_DATA_HOME:-${HOME}/.local/share}/applications"

mkdir -p "${APP_DIR}" "${BIN_DIR}" "${UNIT_DIR}" "${DESKTOP_DIR}"

echo "Installing HyperLED-desktop into ${APP_DIR}..."
systemctl --user stop hyperled.service 2>/dev/null || true
rm -rf "${APP_DIR}/bin" "${APP_DIR}/py_modules"
cp -a "${SRC_DIR}/bin" "${APP_DIR}/bin"
cp -a "${SRC_DIR}/py_modules" "${APP_DIR}/py_modules"
cp -f "${SRC_DIR}/package.json" "${APP_DIR}/package.json"
cp -f "${SRC_DIR}/LICENSE" "${APP_DIR}/LICENSE"
install -m 755 "${SRC_DIR}/hyperled-desktop" "${BIN_DIR}/hyperled-desktop"
install -m 755 "${SRC_DIR}/hyperled-enable-kms" "${BIN_DIR}/hyperled-enable-kms"
install -m 755 "${SRC_DIR}/uninstall.sh" "${APP_DIR}/uninstall.sh"

python3 - "${SRC_DIR}/systemd/hyperled.service" "${UNIT_DIR}/hyperled.service" "/usr/bin/hyperled-desktop" "${BIN_DIR}/hyperled-desktop" <<'PY'
import sys
from pathlib import Path
src, dst, old, new = sys.argv[1:5]
quoted = f'"{new}"' if " " in new else new
Path(dst).write_text(Path(src).read_text(encoding="utf-8").replace(old, quoted), encoding="utf-8")
PY
python3 - "${SRC_DIR}/systemd/hyperled-bridge@.service" "${UNIT_DIR}/hyperled-bridge@.service" "/usr/lib/hyperled/bin/hyperled-bridge" "${APP_DIR}/bin/hyperled-bridge" <<'PY'
import sys
from pathlib import Path
src, dst, old, new = sys.argv[1:5]
quoted = f'"{new}"' if " " in new else new
Path(dst).write_text(Path(src).read_text(encoding="utf-8").replace(old, quoted), encoding="utf-8")
PY
install -m 644 "${SRC_DIR}/xdg/hyperled.desktop" "${DESKTOP_DIR}/hyperled.desktop"

if systemctl --user daemon-reload 2>/dev/null; then
  systemctl --user enable hyperled.service
  systemctl --user restart hyperled.service
else
  echo "Note: systemd --user session not active; run 'systemctl --user enable --now hyperled.service' after login."
fi

echo ""
echo "HyperLED-desktop installed and started!"
echo "  - System tray icon: active on KDE Plasma / SNI-compatible desktops"
echo "  - Local Web UI:     http://127.0.0.1:8095"
echo "  - Optional silent KMS capture (no Wayland prompts):"
echo "      ${BIN_DIR}/hyperled-enable-kms ${APP_DIR}/bin/hyperled-bridge"
