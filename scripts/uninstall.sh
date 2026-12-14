#!/usr/bin/env bash
# Uninstall HyperLED-desktop portable install.
# Preserves user settings (~/.config/hyperled) and HyperHDR DB (~/.local/share/hyperled)
# unless --purge is passed.
set -euo pipefail

PURGE=0
if [[ "${1:-}" == "--purge" ]]; then
  PURGE=1
fi

APP_DIR="${XDG_DATA_HOME:-${HOME}/.local/share}/hyperled-app"
BIN_DIR="${HOME}/.local/bin"
UNIT_DIR="${XDG_CONFIG_HOME:-${HOME}/.config}/systemd/user"
DESKTOP_DIR="${XDG_DATA_HOME:-${HOME}/.local/share}/applications"

systemctl --user disable --now hyperled.service 2>/dev/null || true
systemctl --user stop 'hyperled-bridge@*.service' 2>/dev/null || true
systemctl --user disable 'hyperled-bridge@*.service' 2>/dev/null || true
rm -f "${UNIT_DIR}/hyperled.service" "${UNIT_DIR}/hyperled-bridge@.service"
rm -f "${BIN_DIR}/hyperled-desktop" "${BIN_DIR}/hyperled-enable-kms"
rm -f "${DESKTOP_DIR}/hyperled.desktop"
rm -rf "${APP_DIR}"
systemctl --user daemon-reload 2>/dev/null || true

if [[ "${PURGE}" -eq 1 ]]; then
  rm -rf "${XDG_CONFIG_HOME:-${HOME}/.config}/hyperled" \
         "${XDG_DATA_HOME:-${HOME}/.local/share}/hyperled"
  echo "HyperLED-desktop uninstalled and user data purged."
else
  echo "HyperLED-desktop uninstalled. Settings & HyperHDR database preserved."
  echo "Run with --purge to also delete ~/.config/hyperled and ~/.local/share/hyperled."
fi
