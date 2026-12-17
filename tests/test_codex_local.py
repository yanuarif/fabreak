"""Exercise the Codex data directory, portfolio and board from a temporary home."""

import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest


class CodexLocalTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name).resolve()
        self.home = self.root / "user home"
        self.home.mkdir()
        self.env = dict(os.environ, HOME=str(self.home))
        self.env.pop("CODEX_HOME", None)
        self.data = self.home / ".codex/fabreak"
        self.repo = self.root / "sample project"
        self.cli = self.root / "package copy/codex-local.py"
        self.cli.parent.mkdir()
        shutil.copyfile(Path(__file__).resolve().parents[1] / "scripts/codex-local.py", self.cli)
        # Record the arguments the installed sibling receives without binding a port.
        self.cli.with_name("plan-board.py").write_text("import json, sys\nprint(json.dumps(sys.argv[1:]))\n")

    def tearDown(self):
        self.assertFalse((self.home / ".claude").exists())

    def call(self, *args, cwd=None):
        return subprocess.check_output([sys.executable, "-B", self.cli, *args], text=True,
                                       cwd=cwd or self.root, env=self.env).strip()

    def git(self, *args):
        subprocess.check_call(["git", *args], cwd=self.repo, env=self.env)

    def test_home_is_read_only_and_accepts_custom_location(self):
        self.assertEqual(self.call("home"), str(self.data))
        self.env["CODEX_HOME"] = ""
        self.assertEqual(self.call("home"), str(self.data))
        self.env["CODEX_HOME"] = "~/other client"
        self.assertEqual(self.call("home"), str(self.home / "other client/fabreak"))
        self.env["CODEX_HOME"] = str(self.home / "other client")
        self.assertEqual(self.call("home"), str(self.home / "other client/fabreak"))
        self.assertFalse((self.home / ".codex").exists())
        self.assertFalse((self.home / "other client").exists())

    def test_register_new_repository_once(self):
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.call("register", cwd=self.repo)
        self.call("register", cwd=self.repo)
        self.assertEqual((self.data / "repos.md").read_text(), f"- {self.repo}\n")

    def test_worktree_registers_main_but_opens_its_own_board(self):
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.git("-c", "user.name=Test", "-c", "user.email=test@example.org",
                 "commit", "--allow-empty", "-qm", "initial")
        work = self.root / "task work"
        self.git("worktree", "add", "-q", "-b", "task-1", work)
        nested = work / "src"
        nested.mkdir()
        self.env["CODEX_HOME"] = str(self.home / "other client")
        registry = self.home / "other client/fabreak/repos.md"
        registry.parent.mkdir(parents=True)
        original = "# Repositories\n\n- /work/example"
        registry.write_text(original)
        self.call("register", cwd=nested)
        self.call("register", cwd=self.repo)
        self.assertEqual(registry.read_text(), f"{original}\n- {self.repo}\n")
        self.assertFalse(self.data.exists())
        self.assertEqual(json.loads(self.call("board", cwd=nested)), ["--root", str(work)])
        self.assertEqual(json.loads(self.call("board", "--port", "7989", "--watch-pid", "23", cwd=nested)),
                         ["--root", str(work), "--port", "7989", "--watch-pid", "23"])

    def test_portfolio_needs_no_repository_or_configuration(self):
        self.assertEqual(json.loads(self.call("board", "--all")),
                         ["--portfolio", "--repos", str(self.data / "repos.md"), "--port", "7901"])
        self.assertFalse(self.data.exists())
        self.env["CODEX_HOME"] = str(self.home / "my data")
        self.assertEqual(json.loads(self.call("board", "--all", "--port", "8020", "--watch-pid", "42")),
                         ["--portfolio", "--repos", str(self.home / "my data/fabreak/repos.md"),
                          "--port", "8020", "--watch-pid", "42"])

    def assert_rejected(self, *args, cwd=None):
        result = subprocess.run([sys.executable, "-B", self.cli, *args], cwd=cwd or self.root,
                                env=self.env, capture_output=True, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn("Traceback", result.stderr)
        self.assertFalse(self.data.exists())

    def test_no_registration_or_project_board_outside_a_checkout(self):
        self.assert_rejected("register")
        self.assert_rejected("board")

    def test_relative_codex_home_cannot_write_to_a_checkout(self):
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.env["CODEX_HOME"] = "client data"
        for args in [("register",), ("home",), ("board",), ("board", "--all")]:
            with self.subTest(args=args):
                self.assert_rejected(*args, cwd=self.repo)
                self.assertFalse((self.repo / "client data").exists())

    def test_no_extra_portfolio_lines_from_a_checkout_name(self):
        self.repo = self.root / "two\nlines"
        self.repo.mkdir()
        self.git("init", "-q", "-b", "main")
        self.assert_rejected("register", cwd=self.repo)

    def test_invalid_server_arguments(self):
        self.assert_rejected("board", "--all", "--port", "65536")
        self.assert_rejected("board", "--all", "--watch-pid", "-1")
