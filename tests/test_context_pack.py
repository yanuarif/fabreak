import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts/context-pack.py"
PLAN = "docs/fabreak/plans/sprint one.md"
PRD = "docs/fabreak/prd/sprint one.md"
TRD = "docs/fabreak/trd/sprint one.md"
TASK = """### Task 2: Add list
Depends on: Task 1
Covers: US1, T1, S1.2, S0.3
Canvas: List
- [ ] **Step 1: List items**
```
### Task 3: Example
```
- [ ] Step 2: Check list
"""
DOC = "# Plan\n### Task 1: Create\n- [x] Done\n\n" + TASK + "\n### Task 3: Other\n- [ ] Next\n"


class Pack(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.git("init", "-q")
        self.write(PLAN, DOC)
        self.write(PRD, "### US1: List\n- AC1.1 sees own items\n### US10: Other\n"
                        "- AC10.1 unrelated\n## Test ideas\n| T1 | US1 | list |\n| T10 | US10 | unrelated |\n")
        self.write(TRD, "## Security\n| S1.2 | authorize |\n| S1.20 | unrelated |\n")
        (self.root / "docs/link.md").symlink_to("secret")
        self.commit()

    def git(self, *args):
        return subprocess.check_output(["git", "-c", "user.name=Test", "-c", "user.email=test@example.org",
                                        *args], cwd=self.root, text=True).strip()

    def write(self, path, content):
        (self.root / path).parent.mkdir(exist_ok=True, parents=True)
        (self.root / path).write_text(content)

    def commit(self):
        self.git("add", ".")
        self.git("commit", "-qm", "Fixture", "--no-gpg-sign")
        self.sha = self.git("rev-parse", "HEAD")

    def pack(self, *extra, fail=False):
        p = subprocess.run([sys.executable, SCRIPT, "--commit", self.sha, "--plan", PLAN,
                            "--task", "2", *extra], cwd=self.root, text=True, capture_output=True)
        if fail:
            self.assertNotEqual(p.returncode, 0)
            self.assertEqual(p.stdout, "")
        else:
            self.assertEqual(p.returncode, 0, p.stderr)
            return json.loads(p.stdout)

    def test_pinned_task_and_exact_reference_matches(self):
        self.write(PLAN, "uncommitted")
        self.write(PRD, "uncommitted")
        data = self.pack("--source", PRD, "--source", TRD)
        self.assertEqual(data["commit"], self.sha)
        self.assertEqual(data["task"].rstrip(), TASK.rstrip())
        self.assertEqual(data["dependencies"][0]["number"], 1)
        self.assertTrue(data["ui"])
        self.assertEqual(data["unmatched"], ["S0.3"])
        content = json.dumps(data["excerpts"])
        for term in ("AC1.1", "authorize", "T1", PRD, TRD):
            self.assertIn(term, content)
        self.assertNotIn("unrelated", content)
        self.assertNotIn("uncommitted", content)

    def test_bad_paths_and_duplicate_tasks(self):
        for path in ("../outside.md", "/tmp/outside.md", "docs/../outside.md",
                     "docs/link.md", "docs/missing.md", "docs/*.md"):
            self.pack("--source", path, fail=True)
        self.write(PLAN, DOC + TASK)
        self.commit()
        self.pack(fail=True)

    def test_legacy_and_missing_data_cannot_imply_coverage(self):
        self.write(PLAN, "### Task 2: Legacy\n- [ ] Work\n## Notes\nSecret\n")
        self.commit()
        data = self.pack()
        self.assertNotIn("Secret", data["task"])
        self.assertTrue(data["warnings"])
        self.pack("--task", "0", fail=True)
        self.pack("--commit", "HEAD", fail=True)
