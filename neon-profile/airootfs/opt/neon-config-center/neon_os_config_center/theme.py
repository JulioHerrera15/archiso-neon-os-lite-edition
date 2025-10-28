import subprocess
from pathlib import Path
from gi.repository import Gtk, GLib

XFCONF = "xfconf-query"

LIGHT_THEME = "Orchis-Green-Light"
DARK_THEME = "Orchis-Green-Dark"

# Panel dark mode is typically controlled by 'xfce4-panel' channel and 'dark-mode' property (newer XFCE)
PANEL_CHANNEL = "xfce4-panel"
# Some XFCE versions expose a global dark-mode property, while others require per-panel settings
GLOBAL_PANEL_PROP = "/panels/dark-mode"

APPEARANCE_CHANNEL = "xsettings"
GTK_THEME_PROP = "/Net/ThemeName"
COLOR_SCHEME_PROP = "/Gtk/ColorScheme"  # GTK4 prefers prefer-dark:0/1


def run_cmd(cmd):
    try:
        out = subprocess.check_output(cmd, stderr=subprocess.STDOUT, text=True)
        return out.strip()
    except subprocess.CalledProcessError as e:
        return e.output.strip()


class ThemePage(Gtk.Box):
    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.set_margin_top(16)
        self.set_margin_bottom(16)
        self.set_margin_start(16)
        self.set_margin_end(16)

        header = Gtk.Label(label="Modo de color del sistema")
        header.set_xalign(0)
        header.set_css_classes(["title-2"]) if hasattr(header, "set_css_classes") else None
        self.append(header)

        hint = Gtk.Label(label="Elige una opción:")
        hint.set_xalign(0)
        hint.set_wrap(True)
        self.append(hint)

        self.tiles = Gtk.Box(spacing=16)
        self.append(self.tiles)

        self.status = Gtk.Label(label="")
        self.status.set_xalign(0)
        self.append(self.status)

        self.assets_dir = Path(__file__).resolve().parent.parent / "assets"
        self.btn_light = self._make_tile("Modo claro", self.assets_dir / "light.png", lambda *_: self.apply_light())
        self.btn_dark = self._make_tile("Modo oscuro", self.assets_dir / "dark.png", lambda *_: self.apply_dark())
        self.tiles.append(self.btn_light)
        self.tiles.append(self.btn_dark)

        self.current_is_dark = False
        GLib.idle_add(self.load_state)

    def _make_tile(self, title: str, img_path: Path, on_click):
        btn = Gtk.Button()
        btn.set_hexpand(True)
        inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        inner.set_margin_top(8)
        inner.set_margin_bottom(8)
        inner.set_margin_start(8)
        inner.set_margin_end(8)
        if img_path.is_file():
            try:
                pic = Gtk.Picture.new_for_filename(str(img_path))
                pic.set_content_fit(Gtk.ContentFit.CONTAIN)
                pic.set_size_request(320, 180)
                inner.append(pic)
            except Exception:
                inner.append(Gtk.Label(label="(Imagen no disponible)"))
        else:
            inner.append(Gtk.Label(label="(Sin imagen)"))
        inner.append(Gtk.Label(label=title))
        btn.set_child(inner)
        btn.connect("clicked", on_click)
        return btn

    def load_state(self):
        theme = run_cmd([XFCONF, "-c", APPEARANCE_CHANNEL, "-p", GTK_THEME_PROP])
        prefer_dark = run_cmd([XFCONF, "-c", APPEARANCE_CHANNEL, "-p", COLOR_SCHEME_PROP])
        is_dark = (theme == DARK_THEME) or ("prefer-dark=1" in prefer_dark)
        self.current_is_dark = is_dark
        self._refresh_selection()
        self.status.set_text(f"Modo actual: " + ("Oscuro" if is_dark else "Claro"))
        return False

    def _refresh_selection(self):
        if self.current_is_dark:
            self.btn_dark.set_css_classes(["suggested-action"]) if hasattr(self.btn_dark, "set_css_classes") else None
            self.btn_light.set_css_classes([]) if hasattr(self.btn_light, "set_css_classes") else None
        else:
            self.btn_light.set_css_classes(["suggested-action"]) if hasattr(self.btn_light, "set_css_classes") else None
            self.btn_dark.set_css_classes([]) if hasattr(self.btn_dark, "set_css_classes") else None

    def _set_panel_dark_mode(self, enabled: bool):
        value = "true" if enabled else "false"
        out = run_cmd([XFCONF, "-c", PANEL_CHANNEL, "-p", GLOBAL_PANEL_PROP, "-s", value])
        if "Property" in out and "doesn't exist" in out:
            panels = run_cmd([XFCONF, "-c", PANEL_CHANNEL, "-p", "/panels", "-l"]) or ""
            panel_ids = []
            for line in panels.splitlines():
                line = line.strip()
                if line.startswith("/panels/panel-") and line.endswith(":"):
                    pid = line.split("/panels/panel-")[-1].split(":")[0]
                    if pid.isdigit():
                        panel_ids.append(pid)
            for pid in panel_ids:
                run_cmd([XFCONF, "-c", PANEL_CHANNEL, "-p", f"/panels/panel-{pid}/dark-mode", "-s", value])

    def apply_dark(self):
        run_cmd([XFCONF, "-c", APPEARANCE_CHANNEL, "-p", GTK_THEME_PROP, "-s", DARK_THEME])
        run_cmd([XFCONF, "-c", APPEARANCE_CHANNEL, "-p", COLOR_SCHEME_PROP, "-s", "prefer-dark=1"])
        self._set_panel_dark_mode(True)
        self.current_is_dark = True
        self._refresh_selection()
        self.status.set_text("Se activó el modo oscuro.")

    def apply_light(self):
        run_cmd([XFCONF, "-c", APPEARANCE_CHANNEL, "-p", GTK_THEME_PROP, "-s", LIGHT_THEME])
        run_cmd([XFCONF, "-c", APPEARANCE_CHANNEL, "-p", COLOR_SCHEME_PROP, "-s", "prefer-dark=0"])
        self._set_panel_dark_mode(False)
        self.current_is_dark = False
        self._refresh_selection()
        self.status.set_text("Se activó el modo claro.")
