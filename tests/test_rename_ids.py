import importlib.util
import pathlib
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("rename_ids", ROOT / "scripts" / "rename-ids.py")
rename = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rename)


class RenameIdsTest(unittest.TestCase):
    def test_app_ids_follow_the_oculus_namespace(self):
        t = rename.rename_text('application_id: "io.elementary.files", Icon=io.elementary.terminal')
        self.assertEqual(t, 'application_id: "com.oculusdesktop.files", Icon=com.oculusdesktop.terminal')

    def test_appcenter_becomes_software(self):
        self.assertEqual(rename.rename_text("io.elementary.appcenter.desktop"), "com.oculusdesktop.software.desktop")
        self.assertEqual(rename.rename_text("io.elementary.AppCenter"), "com.oculusdesktop.Software")

    def test_schema_ids_stay_even_when_they_equal_an_app_id(self):
        for line in ('var s = new Settings ("io.elementary.dock");',
                     'lookup ("io.elementary.notifications", true)',
                     'new GLib.Settings.with_path ("io.elementary.mail.accounts", "/io/elementary/mail/accounts/x/")'):
            self.assertEqual(rename.rename_text(line), line)

    def test_other_schema_ids_are_protected_everywhere(self):
        for line in ('settings["io.elementary.settings-daemon.a11y"]',
                     'if (s.schema_id == "io.elementary.settings-daemon.a11y")',
                     "gsettings set io.elementary.dock launchers []",
                     "io.elementary.desktop.wm.keybindings", "io.elementary.stylesheet.blueberry"):
            self.assertEqual(rename.rename_text(line), line)

    def test_resource_and_object_paths(self):
        self.assertEqual(rename.rename_text("/io/elementary/monitor/icons"), "/com/oculusdesktop/monitor/icons")
        self.assertEqual(rename.rename_text("/io/elementary/settings_daemon"), "/com/oculusdesktop/settings_daemon")
        self.assertEqual(rename.rename_text("/io/elementary/shortcut-overlay/a"), "/com/oculusdesktop/shortcut-overlay/a")

    def test_contracts_that_are_not_app_ids_are_untouched(self):
        for line in ("io_elementary_pantheon_shell_v1", "org.pantheon.desktop.gala", "io.elementary.pantheon.AccountsService",
                     "io.elementary.vala-lint", "io.elementary.Platform", "io.elementary.settings_daemon.SystemUpdate"):
            self.assertEqual(rename.rename_text(line), line)

    def test_schema_files_only_follow_desktop_ids(self):
        # exercised through rename_basename for file names
        self.assertEqual(rename.rename_basename("io.elementary.files.desktop.in"), "com.oculusdesktop.files.desktop.in")
        self.assertEqual(rename.rename_basename("io.elementary.files.gschema.xml"), "com.oculusdesktop.files.gschema.xml")
        self.assertEqual(rename.rename_basename("90_x.gschema.override"), "90_x.gschema.override")

    def test_idempotent(self):
        once = rename.rename_text('Exec=io.elementary.files %U\nIcon=io.elementary.files')
        self.assertEqual(rename.rename_text(once), once)


if __name__ == "__main__":
    unittest.main()
