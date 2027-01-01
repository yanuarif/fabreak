"""Check real packaged instructions, including cross-role obligations."""
import runpy
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "scripts/instructions.py"


class Instructions(unittest.TestCase):
    def test_every_section_is_reachable_on_both_clients(self):
        loader = runpy.run_path(str(SCRIPT))
        cto = (ROOT / "agents/cto.md").read_text()
        for provider in ("codex", "claude"):
            subprocess.run([sys.executable, SCRIPT, "--provider", provider, "--check"], check=True)
            for role, jobs in loader["JOBS"].items():
                if role == "code-reviewer":
                    continue
                shell = (ROOT / "agents" / (role + ".md")).read_text()
                self.assertIn("--provider claude --role " + role, shell)
                rendered = []
                for job in jobs:
                    self.assertIn(job, cto)
                    for ui in ([False, True] if job in loader["UI_JOBS"] else [False]):
                        text = loader["compose"](provider, role, job, ui)
                        self.assertTrue(text.endswith("<!-- end of fabreak instructions -->"))
                        self.assertEqual("2. Progress file" in text, job in loader["WRITERS"])
                        for private in ("save ID REV", "## Checkpoints", "### Transfer"):
                            self.assertNotIn(private, text)
                        self.assertEqual(text.count("## Result"), 1)
                        self.assertEqual("## Isolation" in text,
                                         provider == "codex" and job in loader["ISOLATED"])
                        rendered.append(text)
                path = ROOT / "skills/fabreak/roles" / (role + ".md")
                for section in loader["sections"](path).values():
                    if provider == "codex":
                        section = section.replace("CLAUDE.md", "AGENTS.md")
                    self.assertIn(section, "\n".join(rendered), role)

    def test_dispatch_and_coordinator_gates(self):
        runtime = (ROOT / "codex/fabreak/runtime.md").read_text()
        self.assertIn('fork_turns="none"` on every new dispatch', runtime)
        guides = ROOT / "skills/fabreak"
        self.assertIn("context-pack.py", (guides / "board.md").read_text())
        loop = (guides / "loop.md").read_text()
        for rule in ("**Code review**", "**Spec check**", "**Security**", "**Design review**",
                     "CI green", "no human review", "owner's merge permission", "docs `change`"):
            self.assertIn(rule, loop)
        self.assertIn("all applicable independent reviews on the full diff",
                      (guides / "handoff.md").read_text())

    def run_job(self, role, job, *flags, provider="codex", fail=False):
        p = subprocess.run([sys.executable, SCRIPT, "--provider", provider, "--role", role,
                            "--job", job, *flags], capture_output=True, text=True)
        if fail:
            self.assertNotEqual(p.returncode, 0)
            self.assertEqual(p.stdout, "")
        else:
            self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout

    def test_both_clients_receive_worker_gates(self):
        for provider in ("claude", "codex"):
            text = self.run_job("fullstack-engineer", "implement", provider=provider)
            self.assertEqual(text, self.run_job("fullstack-engineer", "implement", provider=provider))
            for rule in ("failing test first", "Every id", "After three fix attempts",
                         "whole unit and integration suite", "Human review comment", "force-with-lease",
                         "Never run `handoff.py`", "Note: question:", "tested commit",
                         "Shared stack", "for_the_plan", "exit code"):
                self.assertIn(rule, text)
            for section in ("## TRD", "## Resume", "## Recording", "## Model selection",
                            "## Board", "playwright screenshot"):
                self.assertNotIn(section, text)
            self.assertEqual("AGENTS.md" in text, provider == "codex")
            self.assertEqual(text.count("## Result"), 1)
            self.assertIn("playwright screenshot", self.run_job(
                "fullstack-engineer", "implement", "--ui", provider=provider))

    def test_e2e_scope_reaches_everyone_who_runs_e2e(self):
        for provider in ("claude", "codex"):
            for role, job in (("fullstack-engineer", "implement"), ("fullstack-engineer", "fix"),
                              ("fullstack-engineer", "change"), ("fullstack-engineer", "release"),
                              ("qa-engineer", "e2e")):
                text = self.run_job(role, job, provider=provider)
                for rule in ("only the e2e files that cover the change", "Run the full e2e suite when",
                             "documents only", "also fails on the default branch",
                             "A release has no such exception"):
                    self.assertIn(rule, text)
            self.assertIn("full e2e suite", self.run_job("qa-engineer", "sprint-review", provider=provider))

    def test_reviewers_are_independent(self):
        for provider in ("claude", "codex"):
            review = self.run_job("security-engineer", "security-review", provider=provider)
            for term in ("injection", "ownership check", "npm audit", "pip-audit",
                         "missing test is a high", "whatever its rating", "read-only"):
                self.assertIn(term, review)
            design = self.run_job("ui-ux-designer", "design-review", provider=provider)
            for term in ("WCAG 2.1", "missing is a load-bearing", "when the fix is in the diff", "Do not edit"):
                self.assertIn(term, design)
            for text in (review, design):
                self.assertNotIn("save ID REV", text)
                self.assertNotIn("2. Progress file", text)
        code = self.run_job("code-reviewer", "code-review")
        self.assertIn("full PR diff", code)
        self.assertIn("pre_existing", code)

    def test_related_steps(self):
        for role, job in (("product-manager", "docs"), ("qa-engineer", "e2e")):
            text = self.run_job(role, job)
            self.assertIn("1. Worktree and branch", text)
            self.assertIn("Note: question:", text)
            self.assertIn("never run `handoff.py`", text)
            self.assertNotIn("## TRD", text)
        self.assertIn("expected failure", self.run_job("qa-engineer", "e2e"))
        self.assertIn("began", self.run_job("qa-engineer", "e2e"))
        self.assertIn("axe-core", self.run_job("qa-engineer", "sprint-review"))
        self.assertIn("withdrawn task", self.run_job("product-manager", "replan"))
        self.assertIn("abuse cases", self.run_job("security-engineer", "threat-model").lower())
        architecture = self.run_job("fullstack-engineer", "trd")
        self.assertIn("Fold", architecture)
        self.assertNotIn("2. Progress file", architecture)
        self.assertNotIn("git push", architecture)

    def test_invalid_requests_fail_without_partial_output(self):
        self.run_job("security-engineer", "implement", fail=True)
        self.run_job("fullstack-engineer", "trd", "--ui", fail=True)
        self.run_job("../agents/cto", "lookup", fail=True)
        self.run_job("code-reviewer", "code-review", provider="claude", fail=True)
