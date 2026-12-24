import difflib
import pathlib
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
OVERLAY = ROOT / "scripts" / "apply-spec-overlay.sh"

UPSTREAM = """Name:           thing
Version:        1.0
Release:        1%{?dist}

%package devel
Summary:        Development files
Requires:       %{name}%{_isa}
Conflicts:      other

%description devel
Files.
"""

OURS = UPSTREAM.replace("Requires:       %{name}%{_isa}\n", "").replace(
    "Conflicts:      other\n", "Conflicts:      other\n# oculus: no Requires\n")
DIFF = "".join(difflib.unified_diff(UPSTREAM.splitlines(True), OURS.splitlines(True), "a/spec", "b/spec"))


class SpecOverlayTest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = pathlib.Path(tmp.name)
        self.spec = self.dir / "thing.spec"
        self.spec.write_text(UPSTREAM)

    def run_overlay(self):
        return subprocess.run([str(OVERLAY), str(self.dir), str(self.spec)], capture_output=True, text=True)

    def test_no_overlay_is_a_no_op(self):
        self.assertEqual(self.run_overlay().returncode, 0)
        self.assertEqual(self.spec.read_text(), UPSTREAM)

    def test_overlay_applies_to_a_newer_upstream(self):
        (self.dir / "spec-overlay.diff").write_text(DIFF)
        # A new upstream version: the version and unrelated lines change, the lines around ours do not
        self.spec.write_text(UPSTREAM.replace("1.0", "1.1") + "More files.\n")
        result = self.run_overlay()
        self.assertEqual(result.returncode, 0, result.stderr)
        text = self.spec.read_text()
        self.assertIn("# oculus: no Requires", text)
        self.assertNotIn("Requires:       %{name}%{_isa}", text)
        self.assertIn("Version:        1.1", text)

    def test_overlay_that_no_longer_applies_fails_and_changes_nothing(self):
        (self.dir / "spec-overlay.diff").write_text(DIFF)
        changed = UPSTREAM.replace("Conflicts:      other", "Conflicts:      another")
        self.spec.write_text(changed)
        result = self.run_overlay()
        self.assertEqual(result.returncode, 1)
        self.assertIn("update the overlay", result.stderr)
        self.assertEqual(self.spec.read_text(), changed)


if __name__ == "__main__":
    unittest.main()
