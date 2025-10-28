# Neon OS Config Center

A simple GTK-based control center for Neon OS (Arch Linux based), providing:

- Appearance: Toggle light/dark mode for XFCE and set a light system theme.
- Updates: Check for and install system updates via pacman with a GUI.

## Requirements

- Python 3.10+
- GTK 4 with PyGObject
- XFCE4 environment (xfconf-query available)
- pacman (Arch-based system)

Install dependencies (Arch):

```bash
sudo pacman -S --needed python python-gobject gtk4 xfconf polkit-gnome
```

Note: polkit agent must be running to authorize system updates.
If pacman prompts for confirmation and you prefer non-interactive updates, enable "No pedir confirmación" in the UI (uses --noconfirm).

## Run

```bash
python -m neon_os_config_center
```

From VS Code:
- Task: run "Run Neon OS Config Center" from the Tasks menu.
- Debug: use the launch configuration "Python: Neon OS Config Center".

## Theme preview images

You can add optional preview images for the theme tiles:
- Place `assets/light.png` for the light mode preview.
- Place `assets/dark.png` for the dark mode preview.
If not present, the UI shows placeholders.

## Packaging (optional)

You can create a desktop entry at `/usr/share/applications/neon-os-config-center.desktop` after installation.

### System-wide install (manual)

Install the launcher and copy the module to a known location that the launcher auto-detects (e.g. /opt):

```bash
sudo install -Dm755 bin/neon-os-config-center /usr/bin/neon-os-config-center
sudo install -Dm644 neon-os-config-center.desktop /usr/share/applications/neon-os-config-center.desktop
sudo install -d /opt/neon-config-center
sudo cp -r neon_os_config_center /opt/neon-config-center/
sudo cp -r assets /opt/neon-config-center/  # optional
```

The launcher script tries multiple locations and sets PYTHONPATH automatically, preventing "No module named neon_os_config_center".

Install custom app icon (optional but recommended):

```bash
sudo install -Dm644 assets/settings.png /usr/share/icons/hicolor/128x128/apps/neon-os-config-center.png
sudo gtk-update-icon-cache -f /usr/share/icons/hicolor 2>/dev/null || true
```
