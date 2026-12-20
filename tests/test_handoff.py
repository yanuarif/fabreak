"""Exercise the public checkpoint CLI in disposable fixture repositories."""

from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
CLI = HERE.parent / "scripts/handoff.py"
PLAN = "docs/fabreak/plans/sprint-01-todo-api.md"
TASK = dict(title="completeTodo", entry="task", plan=PLAN, task=2, base="main",
            spec="Sprint 01 AC2.2", next="dispatch")
FIX = dict(title="Invoice", entry="fix", brief="Incorrect tax", acceptance=["test tax"],
           base="main", next="dispatch")


class HandoffTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name).resolve()
        self.repo = self.root / "main repo"
        self.work = self.root / "task work"
        self.store = self.repo / ".git/fabreak/handoffs"
        self.fixture("greenfield-with-plan", self.repo)

    def git(self, *args, cwd=None):
        return subprocess.check_output(["git", *args], cwd=cwd or self.repo, text=True).strip()

    def fixture(self, name, repo):
        shutil.copytree(HERE / "fixtures" / name, repo)
        for args in [("init", "-q", "-b", "main"), ("config", "user.name", "Test"),
                     ("config", "user.email", "test@example.org"), ("add", "."),
                     ("commit", "-qm", "initial")]:
            self.git(*args, cwd=repo)

    def call(self, *args, data=None, cwd=None, fail=False):
        result = subprocess.run([sys.executable, CLI, *map(str, args)], cwd=cwd or self.repo,
                                input=json.dumps(data), text=True, capture_output=True)
        self.assertEqual(result.returncode != 0, fail, result.stderr or result.stdout)
        if fail:
            self.assertEqual(result.stdout, "")
            reply = json.loads(result.stderr)
            self.assertTrue(reply["error"])
            return reply
        return json.loads(result.stdout)

    def save(self, rec, fail=False, **patch):
        return self.call("save", rec["id"], rec["rev"], rec["token"], data=patch, fail=fail)

    def bind(self, provider="claude"):
        rec = self.call("start", provider, data=TASK)
        self.git("worktree", "add", "-q", "-b", "task-2-complete", self.work)
        return self.save(rec, worktree=str(self.work), branch="task-2-complete", phase="build",
                         role="fullstack-engineer", step=2, next="test", reviews=1,
                         load_bearing=2, fix_rounds=1, questions=["Unknown ID?"],
                         findings=["Missing test"])

    def test_discovery_and_both_directions_preserve_unreported_edits(self):
        rec = self.bind()
        progress = Path(self.git("rev-parse", "--absolute-git-dir", cwd=self.work)) / "fabreak-steps.md"
        marks = "Metrics: review 1 · load-bearing 2\n- [x] First\n- [/] Second\n"
        progress.write_text(marks)
        test = self.work / "test/todo.test.js"
        test.write_text("first test")
        self.git("commit", "-qam", "first", cwd=self.work)
        test.write_text("staged")
        self.git("add", ".", cwd=self.work)
        test.write_text("unfinished")
        (self.work / "test/new file").write_text("other")
        before = self.git("status", "--porcelain", cwd=self.work)
        for provider in ["codex", "claude"]:
            items = self.call("list", cwd=self.work / "test")["items"]
            self.assertEqual([i["id"] for i in items], [rec["id"]])
            self.assertNotIn("token", items[0])
            shown = self.call("show", rec["id"])
            self.assertNotIn("token", shown["record"])
            live = shown["live"]
            self.assertEqual(live["progress"], str(progress))
            self.assertEqual(live["status"], ['MM test/todo.test.js', '?? "test/new file"'])
            self.assertEqual(live["head"], self.git("rev-parse", "HEAD", cwd=self.work))
            self.assertNotEqual(live["head"], rec["head"])
            rec = self.call("claim", rec["id"], rec["rev"], provider, cwd=self.work)
            self.assertEqual(rec["provider"], provider)
            self.assertEqual((rec["reviews"], rec["load_bearing"], rec["fix_rounds"]), (1, 2, 1))
            self.assertEqual(rec["questions"], ["Unknown ID?"])
            self.assertEqual(progress.read_text(), marks)
            self.assertEqual(self.git("status", "--porcelain", cwd=self.work), before)
            self.assertEqual(self.git("show", ":test/todo.test.js", cwd=self.work), "staged")
            self.assertEqual(test.read_text(), "unfinished")
            self.assertEqual(self.git("status", "--porcelain"), "")
        rec = self.save(rec, questions=[], check=dict(summary="tests", exit_code=0, head=live["head"]))
        self.assertEqual(rec["head"], live["head"])
        self.assertEqual(rec["check"]["exit_code"], 0)

    def test_hints_without_checkpoint_do_not_create_storage(self):
        self.git("worktree", "add", "-q", "-b", "task-2-old", self.work)
        progress = Path(self.git("rev-parse", "--absolute-git-dir", cwd=self.work)) / "fabreak-steps.md"
        progress.touch()
        result = self.call("list", cwd=self.work)
        self.assertEqual(result["items"], [])
        self.assertIn("task-2-old", result["hints"]["branches"])
        self.assertIn(str(progress), result["hints"]["progress"])
        self.assertIn(PLAN, result["hints"]["plans"])
        self.assertFalse(self.store.parent.exists())

    def test_plan_hints_use_only_the_active_layout_on_the_default_branch(self):
        old = "docs/plans/old.md"
        (self.repo / old).parent.mkdir()
        shutil.copy(self.repo / PLAN, self.repo / old)
        (self.repo / "docs/brief.md").touch()
        self.git("add", ".")
        self.git("commit", "-qm", "mixed paths")
        self.assertEqual(self.call("list")["hints"]["plans"], [PLAN])
        self.git("mv", "docs/fabreak", "archive")
        self.git("commit", "-qm", "old layout")
        self.assertEqual(self.call("list")["hints"]["plans"], [old])

    def test_standalone_in_legacy_repo_switches_back(self):
        repo = self.root / "legacy"
        self.fixture("legacy-no-context", repo)
        self.assertEqual(self.call("list", cwd=repo)["hints"]["plans"], [])
        rec = self.call("start", "codex", data=FIX, cwd=repo)
        other = self.call("start", "claude", data=FIX, cwd=repo)
        self.assertNotEqual(rec["id"], other["id"])
        for provider in ["claude", "codex"]:
            rec = self.call("claim", rec["id"], rec["rev"], provider, cwd=repo)
            self.assertEqual(rec["brief"], FIX["brief"])
            self.assertEqual(rec["provider"], provider)

    def test_same_number_in_different_plans_and_duplicate_start(self):
        second = "docs/fabreak/plans/sprint-02.md"
        shutil.copy(self.repo / PLAN, self.repo / second)
        self.git("add", ".")
        self.git("commit", "-qm", "another plan")
        first = self.call("start", "claude", data=TASK)
        self.call("start", "codex", data=TASK, fail=True)
        other = self.call("start", "codex", data=dict(TASK, plan=second))
        items = self.call("list")["items"]
        self.assertEqual({i["id"] for i in items}, {first["id"], other["id"]})

    def test_claim_race_stale_writes_and_private_storage(self):
        old = self.call("start", "codex", data=TASK)
        path = self.store / (old["id"] + ".json")
        self.assertEqual(path.stat().st_mode & 0o777, 0o600)
        self.assertEqual(self.store.stat().st_mode & 0o777, 0o700)

        def compete(provider):
            return subprocess.run([sys.executable, CLI, "claim", old["id"], "1", provider],
                                  cwd=self.repo, text=True, capture_output=True)

        with ThreadPoolExecutor(2) as pool:
            results = list(pool.map(compete, ["claude", "codex"]))
        self.assertEqual(sum(r.returncode == 0 for r in results), 1)
        winner = json.loads(next(r.stdout for r in results if r.returncode == 0))
        self.assertNotEqual(old["token"], winner["token"])
        self.assertEqual(winner["rev"], 2)
        self.save(dict(winner, token=old["token"]), next="late", fail=True)
        self.save(dict(winner, rev=1), next="late", fail=True)
        self.assertEqual(json.loads(path.read_text()), winner)

    def test_interruption_before_replace_leaves_checkpoint_readable(self):
        rec = self.call("start", "codex", data=TASK)
        # Simulate the process dying at the filesystem boundary after writing the temporary.
        script = """import os, runpy, sys
os.replace = lambda *a, **kw: os._exit(42)
sys.argv.pop(0)
runpy.run_path(sys.argv[0], run_name='__main__')
"""
        result = subprocess.run([sys.executable, "-c", script, CLI, "save", rec["id"], "1",
                                 rec["token"]], cwd=self.repo, text=True, input='{"next":"lost"}')
        self.assertEqual(result.returncode, 42)
        self.assertEqual(self.call("list")["items"][0]["rev"], 1)
        self.assertEqual(self.save(rec, next="retry")["rev"], 2)

    def test_bad_data_and_redirected_storage_fail_closed(self):
        rec = self.call("start", "codex", data=TASK)
        other = self.call("start", "codex", data=FIX)
        path = self.store / (rec["id"] + ".json")
        untouched = self.store / (other["id"] + ".json")
        for bad in ["{", "[]", json.dumps(dict(rec, schema=2)), json.dumps(dict(rec, rev=True)),
                    json.dumps(dict(rec, id=other["id"])), json.dumps(dict(rec, merge_grant=True)),
                    json.dumps(dict(rec, questions=[1])), json.dumps(dict(rec, plan="../outside"))]:
            path.write_text(bad)
            self.call("list", fail=True)
            self.call("claim", rec["id"], 1, "claude", fail=True)
            self.assertEqual(path.read_text(), bad)
        path.unlink()
        path.symlink_to(untouched)
        self.call("show", rec["id"], fail=True)
        self.assertEqual(json.loads(untouched.read_text()), other)
        self.store.rename(self.root / "elsewhere")
        self.store.symlink_to(self.root / "elsewhere")
        self.call("start", "codex", data=FIX, fail=True)

    def test_untrusted_input_cannot_set_identity_or_reset_counts(self):
        self.call("show", "../x", fail=True)
        for patch in [dict(task=True), dict(plan="/tmp/path"), dict(plan="./" + PLAN),
                      dict(token="bad"), dict(base="-C"), dict(entry="fix"), dict(title="")]:
            self.call("start", "codex", data=dict(TASK, **patch), fail=True)
        rec = self.bind()
        for patch in [dict(rev=9), dict(reviews=0), dict(fix_rounds=0), dict(plan=PLAN),
                      dict(check={"summary": "ok"}), dict(branch="main"), dict(phase="done")]:
            self.save(rec, fail=True, **patch)

    def test_missing_or_mismatched_worktree_blocks_mutations(self):
        rec = self.bind("codex")
        self.git("switch", "-qc", "elsewhere", cwd=self.work)
        self.call("claim", rec["id"], rec["rev"], "claude", fail=True)
        self.save(rec, fail=True, next="overwrite")
        self.git("worktree", "remove", self.work)
        self.call("claim", rec["id"], rec["rev"], "claude", fail=True)
        self.save(rec, fail=True, next="overwrite")
        self.assertTrue(self.call("show", rec["id"])["live"]["missing"])
        claimed = self.call("claim", rec["id"], rec["rev"], "claude", "--merged", "PR 7")
        self.assertEqual(claimed["phase"], "record")
        self.save(claimed, fail=True, phase="build")
        self.save(claimed, fail=True, pr="second PR")

    def test_only_one_record_may_bind_each_worktree(self):
        first = self.bind()
        other = self.call("start", "codex", data=FIX)
        self.save(other, worktree=str(self.work), branch=first["branch"], fail=True)
        self.assertEqual(self.call("show", other["id"])["live"], {})

    def test_redirected_git_pointer_cannot_mix_two_worktrees_at_binding(self):
        first = self.call("start", "codex", data=FIX)
        checkout = self.root / "fix work"
        self.git("worktree", "add", "-q", "-b", "fix-tax", checkout)
        second = self.bind()
        self.git("commit", "-q", "--allow-empty", "-m", "new head", cwd=self.work)
        files = [self.store / (r["id"] + ".json") for r in (first, second)]
        before = [p.read_bytes() for p in files]
        shutil.copyfile(self.work / ".git", checkout / ".git")
        self.assertEqual(self.git("symbolic-ref", "HEAD", cwd=checkout), "refs/heads/task-2-complete")
        self.save(first, worktree=str(checkout), branch="fix-tax", fail=True)
        self.assertEqual([p.read_bytes() for p in files], before)

    def test_ambiguous_branch_blocks_claim_and_moved_worktree_is_not_missing(self):
        rec = self.bind()
        other = self.root / "other"
        self.git("worktree", "add", "-q", "--force", other, rec["branch"])
        self.call("claim", rec["id"], rec["rev"], "codex", fail=True)
        self.git("worktree", "remove", self.work)
        self.call("claim", rec["id"], rec["rev"], "codex", "--merged", "PR 1", fail=True)

    def test_unbound_record_remains_in_dispatch(self):
        rec = self.call("start", "claude", data=TASK)
        for patch in [dict(phase="build"), dict(step=1), dict(pr="PR 1")]:
            self.save(rec, fail=True, **patch)
        self.save(rec, next="resolve ambiguity", questions=["Which branch?"])

    def test_symlinked_plan_cannot_alias_another_task(self):
        alias = "docs/fabreak/plans/alias.md"
        (self.repo / alias).symlink_to(Path(PLAN).name)
        self.git("add", ".")
        self.git("commit", "-qm", "alias")
        self.call("start", "claude", data=dict(TASK, plan=alias), fail=True)

    def test_merge_cleanup_tick_and_finish(self):
        rec = self.bind()
        self.call("finish", rec["id"], rec["rev"], rec["token"], fail=True)
        rec = self.save(rec, phase="record", pr="PR 8", merge="confirmed PR 8",
                        metrics="lead 1h · work 45m · review 1 · load-bearing 2 · tier x",
                        notes=["tick after recording"], next="tick")
        self.git("worktree", "remove", self.work)
        claimed = self.call("claim", rec["id"], rec["rev"], "codex")
        self.assertEqual(claimed["metrics"], rec["metrics"])
        self.assertEqual(claimed["notes"], rec["notes"])
        done = self.save(claimed, phase="done", next="finish")
        self.call("finish", done["id"], done["rev"], rec["token"], fail=True)
        self.call("finish", done["id"], done["rev"], done["token"])
        self.assertEqual(self.call("list")["items"], [])

    def test_release_stages_are_separate_and_linked(self):
        release = dict(FIX, flags=["--release"])
        rec = self.call("start", "codex", data=release)
        self.git("worktree", "add", "-q", "-b", "release-fix", self.work)
        rec = self.save(rec, branch="release-fix", worktree=str(self.work))
        rec = self.save(rec, phase="record", merge="PR 1")
        backport = dict(release, previous=rec["id"])
        old = rec
        rec = self.call("claim", old["id"], old["rev"], "claude")
        self.call("start", "codex", data=backport, fail=True)
        self.call("start", "codex", old["rev"], old["token"], data=backport, fail=True)
        self.call("start", "claude", old["rev"], rec["token"], data=backport, fail=True)
        self.call("start", "claude", rec["rev"], old["token"], data=backport, fail=True)
        self.call("start", "codex", rec["rev"], rec["token"], data=backport, fail=True)
        self.call("start", "claude", rec["rev"], rec["token"], data=release, fail=True)
        linked = ("start", "claude", rec["rev"], rec["token"])
        nxt = self.call(*linked, data=backport)
        self.assertNotEqual(nxt["id"], rec["id"])
        self.assertEqual(nxt["previous"], rec["id"])
        stored = (self.store / (nxt["id"] + ".json")).read_text()
        self.assertEqual(json.loads(stored), nxt)
        self.assertNotIn(rec["token"], stored)
        self.assertNotIn(old["token"], stored)
        self.assertEqual(set(nxt), set(rec))
        self.call(*linked, data=backport, fail=True)

        # A cutoff after linking leaves both records visible, with the child waiting.
        items = {item["id"]: item for item in self.call("list")["items"]}
        self.assertEqual(set(items), {rec["id"], nxt["id"]})
        self.assertEqual(items[nxt["id"]]["previous"], rec["id"])
        before = self.call("show", nxt["id"])
        blocked = self.call("claim", nxt["id"], nxt["rev"], "codex", fail=True)
        self.assertIn(rec["id"], blocked["error"])
        self.save(nxt, next="Dispatch backport", fail=True)

        rec = self.call("claim", rec["id"], rec["rev"], "claude")
        rec = self.save(rec, phase="done", next="Finish")
        blocked = self.call("finish", nxt["id"], nxt["rev"], nxt["token"], fail=True)
        self.assertIn(rec["id"], blocked["error"])
        self.assertEqual(self.call("show", nxt["id"]), before)
        self.call("finish", rec["id"], rec["rev"], rec["token"])

        claimed = self.call("claim", nxt["id"], nxt["rev"], "codex")
        self.save(claimed, next="Dispatch backport")
        self.assertEqual([item["id"] for item in self.call("list")["items"]], [nxt["id"]])
        self.call(*linked, data=backport, fail=True)

    def test_rejections_name_the_field_and_the_accepted_values(self):
        rec = self.bind()
        error = self.save(rec, fail=True, head="0" * 40, next="push")["error"]
        self.assertIn("head", error)
        self.assertIn("check", error)
        error = self.save(rec, fail=True, phase="verify")["error"]
        self.assertIn("'verify'", error)
        for phase in ("build", "review", "fix", "merge", "record"):
            self.assertIn(phase, error)
        error = self.save(rec, fail=True, check={"summary": "ok"})["error"]
        for key in ("summary", "exit_code", "head"):
            self.assertIn(key, error)
        self.assertEqual(self.call("show", rec["id"])["record"]["rev"], rec["rev"])

    def test_owner_limits_stay_with_the_session_that_received_them(self):
        rec = self.call("start", "codex", data=dict(FIX, limits=["Stop at a local commit"]))
        self.assertEqual(rec["acceptance"], FIX["acceptance"])
        self.assertEqual(self.call("show", rec["id"])["record"]["limits"],
                         ["Stop at a local commit"])
        rec = self.save(rec, limits=["Stop before merge"])
        claimed = self.call("claim", rec["id"], rec["rev"], "claude")
        self.assertEqual(claimed["limits"], [])
        self.assertEqual(claimed["acceptance"], FIX["acceptance"])
        self.save(claimed, fail=True, limits=[1])

    def test_record_from_before_limits_stays_readable(self):
        rec = self.call("start", "codex", data=FIX)
        path = self.store / (rec["id"] + ".json")
        old = dict(rec)
        del old["limits"]
        path.write_text(json.dumps(old))
        self.assertEqual(self.call("show", rec["id"])["record"]["limits"], [])
        self.assertEqual(self.save(rec, next="continue")["limits"], [])

    def test_hints_leave_out_finished_plans_and_integrated_branches(self):
        done = "docs/fabreak/plans/sprint-00-done.md"
        (self.repo / done).write_text("# Done\n\n- [x] **Step 1: Only step**\n")
        self.git("add", ".")
        self.git("commit", "-qm", "finished plan")
        self.git("worktree", "add", "-q", "-b", "task-1-merged", self.work)
        (self.work / "merged.txt").write_text("merged")
        self.git("add", ".", cwd=self.work)
        self.git("commit", "-qm", "first", cwd=self.work)
        (self.work / "merged.txt").write_text("merged twice")
        self.git("commit", "-qam", "second", cwd=self.work)
        merged = Path(self.git("rev-parse", "--absolute-git-dir", cwd=self.work)) / "fabreak-steps.md"
        merged.touch()
        self.git("merge", "-q", "--squash", "task-1-merged")
        self.git("commit", "-qm", "squash")
        other = self.root / "open work"
        self.git("worktree", "add", "-q", "-b", "task-2-open", other)
        (other / "open.txt").write_text("open")
        self.git("add", ".", cwd=other)
        self.git("commit", "-qm", "open", cwd=other)
        unfinished = Path(self.git("rev-parse", "--absolute-git-dir", cwd=other)) / "fabreak-steps.md"
        unfinished.touch()
        self.git("branch", "task-3-new")
        hints = self.call("list")["hints"]
        self.assertEqual(hints["plans"], [PLAN])
        self.assertEqual(hints["branches"], ["task-2-open", "task-3-new"])
        self.assertEqual(hints["progress"], [str(unfinished)])

    def test_hints_leave_out_the_default_branch_and_stale_leftovers(self):
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("symbolic-ref", "refs/remotes/origin/HEAD", "refs/remotes/origin/main")
        self.git("branch", "leftover-behind")
        self.git("worktree", "add", "-q", "-b", "task-1-squashed", self.work)
        (self.work / "shared.txt").write_text("one\n")
        self.git("add", ".", cwd=self.work)
        self.git("commit", "-qm", "first", cwd=self.work)
        (self.work / "shared.txt").write_text("one\ntwo\n")
        self.git("commit", "-qam", "second", cwd=self.work)
        stale = Path(self.git("rev-parse", "--absolute-git-dir", cwd=self.work)) / "fabreak-steps.md"
        stale.touch()
        self.git("merge", "-q", "--squash", "task-1-squashed")
        self.git("commit", "-qm", "squash")
        (self.repo / "shared.txt").write_text("one\ntwo\nthree\n")
        self.git("commit", "-qam", "later change to the same file")
        self.git("update-ref", "refs/remotes/origin/main", "HEAD")
        self.git("branch", "task-2-new")
        hints = self.call("list")["hints"]
        self.assertEqual(hints["branches"], ["task-2-new"])
        self.assertEqual(hints["progress"], [])
