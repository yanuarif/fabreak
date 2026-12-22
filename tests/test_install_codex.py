"""Exercise the standalone installer without a real user profile or client."""

import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class InstallCodexTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name).resolve() / "test home"
        self.source = self.home / "source checkout"
        self.link = self.home / ".agents/skills/fabreak"
        self.share = self.home / ".local/share"
        for name in ("codex", "agents", "skills", "scripts"):
            shutil.copytree(ROOT / name, self.source / name)

    def install(self, fail=False):
        result = subprocess.run(
            [sys.executable, self.source / "scripts/install-codex.py"], cwd=self.home,
            env=dict(os.environ, HOME=str(self.home), PATH=""),
            text=True, capture_output=True,
        )
        self.assertEqual(result.returncode != 0, fail, result.stderr or result.stdout)
        return result

    def test_installs_all_workflows_without_plugin_or_development_files(self):
        (self.source / "scripts/__pycache__").mkdir(exist_ok=True)
        (self.source / "scripts/__pycache__/example.pyc").touch()
        (self.source / ".claude-plugin").mkdir()
        (self.source / ".claude-plugin/plugin.json").write_text("{}")
        self.install()
        self.assertTrue(self.link.is_symlink())
        package = (self.link / "SKILL.md").resolve(strict=True).parents[2]
        self.assertEqual(package.parent, self.share)
        self.assertEqual(self.link.resolve(), package / "codex/fabreak")
        for pattern in ("agents/*.md", "skills/*/*.md", "skills/fabreak/roles/*.md", "codex/fabreak/*.md"):
            for path in self.source.glob(pattern):
                self.assertEqual((package / path.relative_to(self.source)).read_bytes(),
                                 path.read_bytes())
        self.assertEqual({p.name for p in (package / "scripts").iterdir()},
                         {"codex-local.py", "handoff.py", "plan-board.py", "task-worktree.sh",
                          "instructions.py", "context-pack.py"})
        self.assertTrue(os.access(package / "scripts/task-worktree.sh", os.X_OK))
        self.assertFalse((package / ".claude-plugin").exists())

    def test_advertised_commands_cover_all_shared_entries_and_task(self):
        self.install()
        skill = (self.link / "SKILL.md").resolve(strict=True)
        advertised = set(re.findall(r"\$fabreak ([a-z-]+)", skill.read_text()))
        skills = {path.parent.name for path in skill.parents[2].glob("skills/*/SKILL.md")}
        self.assertEqual(advertised, (skills - {"fabreak"}) | {"task"})

    def test_installed_model_routes_prioritize_visual_review_after_floor(self):
        self.install()
        board = (self.link.resolve().parents[1] / "skills/fabreak/board.md").read_text()
        tier = board.split("## Tier\n", 1)[1].split("\n## ", 1)[0]
        jobs = re.findall(r"^\| \*\*(\w+)\*\*:", tier, re.M)
        runtime = (self.link / "runtime.md").read_text()
        selection = runtime.split("## Model selection\n", 1)[1].split("\n## ", 1)[0]
        rows = re.findall(r"^\| (\w+) \| (\w+) \| [^|]+ \| ([^|]+) \|$", selection, re.M)[1:]
        self.assertEqual([job for job, _, _ in rows if job != "Visual"], jobs)
        self.assertEqual([job for job, _, _ in rows[:2]], ["Floor", "Visual"])
        self.assertEqual({job: model for job, model, _ in rows}, {
            "Floor": "Astra", "Visual": "Terra", "Judgment": "CTO",
            "Mechanical": "Sol", "Lookup": "Luna",
        })
        scope = {job: work.lower() for job, _, work in rows}
        self.assertIn("ui/ux review", scope["Visual"])
        self.assertIn("browser qa", scope["Visual"])
        self.assertIn("text", scope["Lookup"])

    def test_missing_workflow_directory_preserves_working_installation(self):
        self.install()
        original = self.link.resolve()
        shutil.rmtree(self.source / "skills/release")
        self.assertIn("skills/release/SKILL.md", self.install(fail=True).stderr)
        self.assertEqual(self.link.resolve(), original)
        self.assertEqual(set(self.share.iterdir()), {original.parents[1]})

    def test_missing_gate_prevents_snapshot_publication(self):
        self.install()
        active = self.link.resolve()
        path = self.source / "skills/fabreak/roles/security-engineer.md"
        path.write_text(path.read_text().replace("### 2. Dependency audit", "### Missing"))
        self.assertIn("Dependency audit", self.install(fail=True).stderr)
        self.assertEqual(self.link.resolve(), active)
        self.assertEqual(set(self.share.iterdir()), {active.parents[1]})

    def test_update_keeps_previous_snapshot_and_failed_update_keeps_link(self):
        self.install()
        original = self.link.resolve()
        (self.source / "codex/fabreak/SKILL.md").write_text("updated")
        self.install()
        active = self.link.resolve()
        self.assertNotEqual(active, original)
        self.assertNotEqual((original / "SKILL.md").read_text(), "updated")
        self.assertEqual((active / "SKILL.md").read_text(), "updated")
        (self.source / "scripts/handoff.py").unlink()
        self.assertIn("handoff.py", self.install(fail=True).stderr)
        self.assertEqual(self.link.resolve(), active)
        self.assertEqual(set(self.share.iterdir()), {original.parents[1], active.parents[1]})

    def test_refuses_manual_link_even_when_it_looks_like_a_package(self):
        self.link.parent.mkdir(parents=True)
        target = self.share / "fabreak.manual/codex/fabreak"
        self.link.symlink_to(target)
        self.assertIn("unmanaged skill", self.install(fail=True).stderr)
        self.assertEqual(self.link.readlink(), target)
        target.mkdir(parents=True)
        (target / "SKILL.md").write_text("manual")
        self.assertIn("unmanaged skill", self.install(fail=True).stderr)
        self.assertEqual(self.link.readlink(), target)
        self.assertEqual((target / "SKILL.md").read_text(), "manual")

    def test_refuses_existing_file_or_directory(self):
        self.link.parent.mkdir(parents=True)
        self.link.write_text("unrelated")
        self.assertIn("unmanaged skill", self.install(fail=True).stderr)
        self.assertEqual(self.link.read_text(), "unrelated")
        self.link.unlink()
        self.link.mkdir()
        self.assertIn("unmanaged skill", self.install(fail=True).stderr)
        self.assertFalse(self.link.is_symlink())
        self.assertTrue(self.link.is_dir())
