import gi
import sys
import subprocess

gi.require_version("Gtk", "4.0")
from gi.repository import Gtk, Gio, GLib, Gdk

from .theme import ThemePage
from .updates import UpdatesPage

# Keep a valid application ID (DBus naming). WM_CLASS is handled via exec -a and prgname.
APP_ID = "com.neon.ConfigCenter"


class MainWindow(Gtk.ApplicationWindow):
    def __init__(self, app: Gtk.Application):
        super().__init__(application=app)
        self.set_title("Neon OS Config Center")
        self.set_default_size(820, 560)

        notebook = Gtk.Notebook()
        notebook.set_tab_pos(Gtk.PositionType.TOP)

        theme_page = ThemePage()
        updates_page = UpdatesPage(self)

        notebook.append_page(theme_page, Gtk.Label(label="Apariencia"))
        notebook.append_page(updates_page, Gtk.Label(label="Actualizaciones"))

        self.set_child(notebook)


class ConfigCenterApp(Gtk.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID, flags=Gio.ApplicationFlags.FLAGS_NONE)

    def do_activate(self):
        # Ensure WM_CLASS is set to match .desktop StartupWMClass on X11
        try:
            from gi.repository import GdkX11  # type: ignore
            display = Gdk.Display.get_default()
            if display is not None and isinstance(display, GdkX11.X11Display):
                display.set_program_class("neon-os-config-center")
        except Exception:
            pass
        win = self.props.active_window
        if not win:
            win = MainWindow(self)
        win.present()


def main(argv=None):
    # Set a stable program name so WM_CLASS maps predictably in X11
    try:
        GLib.set_prgname("neon-os-config-center")
    except Exception:
        pass
    # Also set X11 program class when running on X11 so StartupWMClass in the .desktop matches
    try:
        # Only available under X11
        from gi.repository import GdkX11  # type: ignore
        display = Gdk.Display.get_default()
        if display is not None and isinstance(display, GdkX11.X11Display):
            display.set_program_class("neon-os-config-center")
    except Exception:
        pass
    app = ConfigCenterApp()
    return app.run(argv or sys.argv)


if __name__ == "__main__":
    raise SystemExit(main())
