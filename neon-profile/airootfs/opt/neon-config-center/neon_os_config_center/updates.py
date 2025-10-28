import subprocess
import threading
from gi.repository import Gtk, GLib
import shutil

PACMAN = "pacman"


def run_cmd_live(cmd, line_cb, done_cb):
    def worker():
        try:
            with subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True) as p:
                for line in p.stdout:
                    GLib.idle_add(line_cb, line.rstrip())
                code = p.wait()
        except Exception as e:
            GLib.idle_add(line_cb, f"Error: {e}")
            code = 1
        finally:
            GLib.idle_add(done_cb, code)
    threading.Thread(target=worker, daemon=True).start()


class UpdatesPage(Gtk.Box):
    def __init__(self, parent_window):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=12)
        self.set_margin_top(16)
        self.set_margin_bottom(16)
        self.set_margin_start(16)
        self.set_margin_end(16)

        header = Gtk.Label(label="Actualizaciones del sistema (pacman)")
        header.set_xalign(0)
        header.set_css_classes(["title-2"]) if hasattr(header, "set_css_classes") else None
        self.append(header)

        btn_box = Gtk.Box(spacing=8)
        self.check_btn = Gtk.Button(label="Buscar actualizaciones")
        self.check_btn.connect("clicked", self.on_check)
        btn_box.append(self.check_btn)

        self.noconfirm = Gtk.CheckButton(label="No pedir confirmación")
        btn_box.append(self.noconfirm)

        self.update_btn = Gtk.Button(label="Actualizar ahora")
        self.update_btn.connect("clicked", self.on_update)
        btn_box.append(self.update_btn)

        self.append(btn_box)

        self.output = Gtk.TextView(editable=False, monospace=True)
        self.output.set_vexpand(True)
        self.scroller = Gtk.ScrolledWindow()
        self.scroller.set_child(self.output)
        self.append(self.scroller)

        self.buffer = self.output.get_buffer()

    def _append(self, text):
        end = self.buffer.get_end_iter()
        self.buffer.insert(end, text + "\n")

    def set_busy(self, busy: bool):
        self.check_btn.set_sensitive(not busy)
        self.update_btn.set_sensitive(not busy)

    def on_check(self, _):
        self.buffer.set_text("")
        self._append("Comprobando actualizaciones…")
        self.set_busy(True)
        # Use checkupdates if available (pacman-contrib), else fallback to pacman -Qu
        if shutil.which("checkupdates"):
            run_cmd_live(["checkupdates"], self._append, self._done_check)
        else:
            run_cmd_live([PACMAN, "-Qu"], self._append, self._done_check)

    def on_update(self, _):
        self.buffer.set_text("")
        self._append("Actualizando el sistema (pacman -Syu)… Se puede requerir autenticación de administrador.")
        self.set_busy(True)
        args = ["pkexec", PACMAN, "-Syu"]
        if self.noconfirm.get_active():
            args.append("--noconfirm")
        run_cmd_live(args, self._append, self._done)

    def _done_check(self, code):
        self.set_busy(False)
        # checkupdates returns 2 when pacman database is out-of-date; 1 may be no updates or an error.
        if code == 0:
            text = self.buffer.get_text(self.buffer.get_start_iter(), self.buffer.get_end_iter(), False)
            if not text.strip() or text.strip() == "Comprobando actualizaciones…":
                self._append("No hay actualizaciones disponibles.")
            else:
                self._append("Listado completado.")
        else:
            # Try to hint at typical causes
            self._append(f"Finalizó con código {code}. Si no se muestran paquetes, puede que no haya actualizaciones.")

    def _done(self, code):
        self.set_busy(False)
        if code == 0:
            self._append("Completado.")
            # After update, show remaining updates (if any)
            # Do not block UI; best-effort
            if shutil.which("checkupdates"):
                run_cmd_live(["checkupdates"], self._append, lambda _c: None)
        else:
            self._append(f"Finalizado con errores (código {code}).")
