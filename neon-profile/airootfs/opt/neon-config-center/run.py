#!/usr/bin/env python3
import sys

# Set program name before importing GTK so WM_CLASS maps to StartupWMClass
try:
    import gi
    from gi.repository import GLib
    GLib.set_prgname("neon-os-config-center")
except Exception:
    pass

# Try to set X11 program class if running under X11
try:
    from gi.repository import Gdk
    from gi.repository import GdkX11  # type: ignore
    display = Gdk.Display.get_default()
    if display is not None and isinstance(display, GdkX11.X11Display):
        display.set_program_class("neon-os-config-center")
except Exception:
    pass

# Now import and run the real application
from neon_os_config_center.__main__ import main

if __name__ == "__main__":
    sys.exit(main())
