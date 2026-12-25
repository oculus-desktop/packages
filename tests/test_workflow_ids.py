import re
import unittest
from pathlib import Path

WORKFLOWS = Path(__file__).resolve().parent.parent / ".github" / "workflows"


class StepIdTest(unittest.TestCase):
    def test_every_step_id_is_one_github_accepts(self):
        # One bad id and GitHub rejects the whole workflow: nothing builds
        for workflow in WORKFLOWS.glob("*.yml"):
            for step_id in re.findall(r"^\s+(?:- )?id: (\S+)$", workflow.read_text(), re.M):
                with self.subTest(workflow=workflow.name, id=step_id):
                    self.assertRegex(step_id, r"^[A-Za-z_][A-Za-z0-9_-]*$")


if __name__ == "__main__":
    unittest.main()
