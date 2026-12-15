# HyperLED for Linux Desktop

Standalone Linux Desktop packaging for **HyperLED** - zero-copy ambilight screen capture, `systemd --user` service, KDE/SNI system tray, and authenticated Local Web UI (`http://127.0.0.1:8095`) wrapping a bundled, stripped-down headless **HyperHDR** engine ([`wholee/HyperLED-hyperhdr`](https://github.com/wholee/HyperLED-hyperhdr), derived from upstream [HyperHDR](https://github.com/awawa-dev/HyperHDR) without its built-in WebUI or grabbers) for **Bazzite, CachyOS, Arch, Fedora, Ubuntu/Debian, and Decky-free SteamOS**.

> **Full Documentation, Screenshots, LED Setup Guide & FAQ:**
> See the [**HyperLED Master Docs & Hub (`wholee/HyperLED`)**](https://github.com/wholee/HyperLED).
>
> **Bug Reports & Support:**
> Please file all issues on [**HyperLED Issues (`wholee/HyperLED/issues`)**](https://github.com/wholee/HyperLED/issues).

---

## Installation

Download the package for your distro from [**Releases**](https://github.com/wholee/HyperLED-desktop/releases) (or the unified [**HyperLED Releases**](https://github.com/wholee/HyperLED/releases)):

- **Bazzite / SteamOS Immutable / Any Linux (Portable `.tar.gz` - survives OS updates):**
  ```bash
  tar -xzf HyperLED-desktop-<ver>-linux-x86_64.tar.gz
  cd HyperLED-desktop-<ver>
  ./install.sh
  ```
- **Ubuntu / Debian / Mint / Pop!_OS (`.deb`):**
  ```bash
  sudo apt install ./hyperled-desktop_<ver>_amd64.deb
  systemctl --user enable --now hyperled.service
  ```
- **Fedora (`.rpm`):**
  ```bash
  sudo dnf install ./hyperled-desktop-<ver>-1.x86_64.rpm
  systemctl --user enable --now hyperled.service
  ```
- **Arch / CachyOS (AUR `PKGBUILD` & `.SRCINFO`):**
  See `packaging/aur/PKGBUILD` (or the release-attached `PKGBUILD` and `.SRCINFO` with verified SHA-256 checksums).

### Optional: Silent DRM/KMS Capture (No Wayland Prompts)
By default on Wayland, `HyperLED-desktop` uses unprivileged `xdg-desktop-portal` ScreenCast (with a persistent restore token). To enable silent zero-copy DRM/KMS capture with zero permission dialogs:
```bash
hyperled-enable-kms
systemctl --user restart hyperled.service
```

### Uninstall (Portable Install)
```bash
~/.local/share/hyperled-app/uninstall.sh          # keeps settings & HyperHDR DB
~/.local/share/hyperled-app/uninstall.sh --purge  # deletes all user data
```

## License
MIT License - see [LICENSE](LICENSE). Bundled HyperHDR licenses are included in every package.
