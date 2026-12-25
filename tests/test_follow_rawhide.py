import difflib
import os
import pathlib
import shutil
import subprocess
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent
APPLY = ROOT / "scripts" / "apply-source-rpm.sh"

SPEC = """Name:           fakelib
Version:        {version}
Release:        {release}%{{?dist}}
Summary:        Test package
License:        MIT
Source0:        data.txt
BuildArch:      noarch

%description
Test package.

%files

%changelog
"""


@unittest.skipUnless(shutil.which("rpmbuild") and shutil.which("rpm2archive"), "needs rpm-build")
class ApplySourceRpmTest(unittest.TestCase):
    marker = "RAWHIDE"

    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = pathlib.Path(tmp.name)
        self.dir = self.tmp / "specs" / "oculus-fakelib"
        self.dir.mkdir(parents=True)
        (self.dir / "RAWHIDE").write_text("package=fakelib\nseries=2.91 2.92\n")
        (self.dir / "REBUILD").write_text("")

    def source_rpm(self, version, release="1"):
        top = self.tmp / f"build-{version}-{release}"
        (top / "SOURCES").mkdir(parents=True)
        (top / "SOURCES" / "data.txt").write_text(version)
        spec = top / "fakelib.spec"
        spec.write_text(SPEC.format(version=version, release=release))
        subprocess.run(
            ["rpmbuild", "-bs", "--define", f"_topdir {top}", "--define", "dist .fc46", str(spec)],
            check=True, capture_output=True,
        )
        return next((top / "SRPMS").glob("*.src.rpm"))

    def apply(self, rpm):
        return subprocess.run(
            ["bash", str(APPLY), "fakelib", str(rpm)],
            env={**os.environ, "SPECS_DIR": str(self.tmp / "specs"), "MARKER": self.marker},
            capture_output=True, text=True,
        )

    def spec(self):
        return (self.dir / "oculus-fakelib.spec").read_text()

    def test_first_run_then_update_keeps_our_patches(self):
        (self.dir / "oculus-fix.patch").write_text("patch\n")
        (self.dir / "build-test.patch").write_text("patch\n")
        self.assertEqual(self.apply(self.source_rpm("2.91.0")).returncode, 0)
        self.assertEqual(self.apply(self.source_rpm("2.91.1", "2")).returncode, 0)
        self.assertIn("Version:        2.91.1", self.spec())
        self.assertIn("Release:        2.oculus1%{?dist}", self.spec())
        self.assertIn("Patch:          oculus-fix.patch", self.spec())
        self.assertIn("Patch:          build-test.patch", self.spec())
        self.assertEqual((self.dir / "data.txt").read_text(), "2.91.1")
        self.assertTrue((self.dir / "oculus-fix.patch").exists())
        self.assertTrue((self.dir / "REBUILD").exists())

    def test_current_spec_with_tabs_still_updates(self):
        # Some Rawhide specs (intel-npu-driver) put a tab after "Version:"
        self.apply(self.source_rpm("2.91.0"))
        spec = self.dir / "oculus-fakelib.spec"
        text = self.spec().replace("Version:        ", "Version:\t").replace("Release:        ", "Release:\t")
        spec.write_text(text)
        result = self.apply(self.source_rpm("2.91.1"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Version:        2.91.1", self.spec())

    def test_same_or_older_version_changes_nothing(self):
        self.apply(self.source_rpm("2.91.2"))
        before = self.spec()
        same = next((self.tmp / "build-2.91.2-1" / "SRPMS").glob("*.src.rpm"))
        for rpm in (same, self.source_rpm("2.91.1")):
            result = self.apply(rpm)
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(self.spec(), before)

    def test_version_outside_the_series_is_refused(self):
        self.apply(self.source_rpm("2.91.0"))
        before = self.spec()
        self.assertEqual(self.apply(self.source_rpm("2.93.0")).returncode, 3)
        self.assertEqual(self.spec(), before)

    def test_lists_fedoras_files_and_keeps_every_other_file_of_ours(self):
        (self.dir / "FEDORA").write_text("package=fakelib\n")
        self.marker = "FEDORA"
        self.assertEqual(self.apply(self.source_rpm("2.91.0")).returncode, 0)
        self.assertEqual((self.dir / "FEDORA-FILES").read_text(), "data.txt\n")
        (self.dir / "0001-our-change.patch").write_text("patch\n")
        (self.dir / "our-policy.json").write_text("{}\n")
        # A file Fedora stopped shipping goes
        (self.dir / "gone.txt").write_text("old\n")
        (self.dir / "FEDORA-FILES").write_text("data.txt\ngone.txt\n")
        result = self.apply(self.source_rpm("2.91.1"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue((self.dir / "0001-our-change.patch").exists())
        self.assertTrue((self.dir / "our-policy.json").exists())
        self.assertFalse((self.dir / "gone.txt").exists())
        self.assertEqual((self.dir / "data.txt").read_text(), "2.91.1")

    def test_patch_the_overlay_already_lists_is_not_added_twice(self):
        (self.dir / "oculus-fix.patch").write_text("patch\n")
        ours = SPEC.replace("BuildArch:", "Patch:          oculus-fix.patch\nBuildArch:")
        (self.dir / "spec-overlay.diff").write_text("".join(difflib.unified_diff(
            SPEC.format(version="2.91.0", release="1").splitlines(True),
            ours.format(version="2.91.0", release="1").splitlines(True), "a/spec", "b/spec", n=1)))
        result = self.apply(self.source_rpm("2.91.0"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.spec().count("oculus-fix.patch"), 1)

    def test_rebuild_raised_above_fedoras_version_still_follows(self):
        self.apply(self.source_rpm("2.91.0"))
        spec = self.dir / "oculus-fakelib.spec"
        spec.write_text(self.spec().replace("Version:        2.91.0", "Version:        2.91.5^really2.91.0"))
        result = self.apply(self.source_rpm("2.91.0", "2"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("Release:        2.oculus1%{?dist}", self.spec())

    def test_version_written_with_a_macro_is_compared(self):
        self.apply(self.source_rpm("2.91.1"))
        spec = self.dir / "oculus-fakelib.spec"
        spec.write_text("%global real 2.91.1\n" + self.spec().replace("Version:        2.91.1", "Version:        %{real}"))
        before = self.spec()
        result = self.apply(self.source_rpm("2.91.0"))
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.spec(), before)


if __name__ == "__main__":
    unittest.main()
