"""A program installed while ozi-shell runs shows up in its menu."""
import os
import runpy
import sys
import tempfile
import unittest

ROOT = os.path.join(os.path.dirname(__file__), "..")


class NewPrograms(unittest.TestCase):
    def test_a_program_installed_later_appears(self):
        tmp = tempfile.mkdtemp()
        env = {"XDG_DATA_HOME": os.path.join(tmp, "data"), "XDG_CONFIG_HOME": os.path.join(tmp, "config"),
               "XDG_DATA_DIRS": os.path.join(tmp, "system"), "QT_QPA_PLATFORM": "offscreen"}
        old = {k: os.environ.get(k) for k in list(env) + ["OZIWM_SOCKET", "WAYLAND_DISPLAY"]}
        os.environ.update(env)
        os.environ.pop("OZIWM_SOCKET", None)
        os.environ.pop("WAYLAND_DISPLAY", None)
        try:
            mod = runpy.run_path(os.path.join(ROOT, "shell", "ozi-shell"), run_name="ozi_shell_test")
            from PyQt6.QtCore import QTimer
            from PyQt6.QtGui import QGuiApplication
            app = QGuiApplication.instance() or QGuiApplication(sys.argv[:1])
            apps_dir = os.path.join(tmp, "data", "applications")
            os.makedirs(apps_dir)
            shell = mod["Shell"]()
            self.assertEqual(shell.search("deneme"), [])

            def install():
                with open(os.path.join(apps_dir, "deneme-yeni.desktop"), "w") as f:
                    f.write("[Desktop Entry]\nType=Application\nName=Deneme Yeni\nExec=true\n")
            QTimer.singleShot(300, install)
            QTimer.singleShot(3500, app.quit)
            app.exec()
            self.assertEqual([a["id"] for a in shell.search("deneme")], ["deneme-yeni"])
        finally:
            for k, v in old.items():
                if v is None:
                    os.environ.pop(k, None)
                else:
                    os.environ[k] = v


if __name__ == "__main__":
    unittest.main()
