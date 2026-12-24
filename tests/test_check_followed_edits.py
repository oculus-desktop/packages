import os, subprocess, tempfile, unittest

SCRIPT = os.path.join(os.path.dirname(__file__), "..", "scripts", "check-followed-edits.py")
SPEC = "Name: foo\nVersion: 1.0\nRelease: 1%{?dist}\nBuildRequires: gcc\n\n%changelog\n* Mon Jan 01 2026 A <a@b> - 1.0-1\n- first\n"


class FollowedEdits(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.mkdtemp()
        self.git("init", "-q", "-b", "main")
        os.makedirs(f"{self.dir}/specs/oculus-foo")
        self.write("FEDORA", "package=foo\n")
        self.write("oculus-foo.spec", SPEC)
        self.commit("import", "someone")

    def git(self, *args, author=None):
        env = dict(os.environ, GIT_AUTHOR_NAME=author or "x", GIT_COMMITTER_NAME=author or "x",
                   GIT_AUTHOR_EMAIL="x@x", GIT_COMMITTER_EMAIL="x@x")
        return subprocess.run(["git", "-C", self.dir, *args], check=True, capture_output=True, text=True, env=env).stdout

    def write(self, name, text):
        with open(f"{self.dir}/specs/oculus-foo/{name}", "w") as f:
            f.write(text)

    def commit(self, message, author):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message, author=author)

    def report(self):
        return subprocess.run(["python3", "-I", SCRIPT, self.dir], check=True, capture_output=True, text=True).stdout

    def test_clean(self):
        self.assertEqual(self.report(), "")

    def test_release_and_changelog_edits_are_fine(self):
        self.write("oculus-foo.spec", SPEC.replace("Release: 1", "Release: 2").replace("- first", "- first\n- second"))
        self.commit("release", "me")
        self.assertEqual(self.report(), "")

    def test_a_hand_edit_is_found(self):
        self.write("oculus-foo.spec", SPEC.replace("BuildRequires: gcc", "BuildRequires: gcc\nBuildRequires: extra"))
        self.commit("add a build requirement", "me")
        self.assertIn("foo\t", self.report())

    def test_an_edit_with_an_overlay_is_fine(self):
        self.write("oculus-foo.spec", SPEC.replace("BuildRequires: gcc", "BuildRequires: gcc\nBuildRequires: extra"))
        self.write("spec-overlay.diff", "--- a/spec\n+++ b/spec\n")
        self.commit("add a build requirement, kept by the overlay", "me")
        self.assertEqual(self.report(), "")

    def test_the_bots_follow_closes_the_question(self):
        self.write("oculus-foo.spec", SPEC.replace("BuildRequires: gcc", "BuildRequires: gcc\nBuildRequires: extra"))
        self.commit("add a build requirement", "me")
        self.write("oculus-foo.spec", SPEC.replace("1.0", "1.1"))
        self.commit("feat(foo): follow fedora release 1.1", "oculus-desktop-dispatch[bot]")
        self.assertEqual(self.report(), "")


if __name__ == "__main__":
    unittest.main()
