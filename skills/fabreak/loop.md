# Loop

One task, from the engineer's dispatch to its tick in the plan. The CTO runs this loop; the Fullstack Engineer and the Security Engineer do their parts in it. Several tasks run the loop at once, up to three (board.md, Dispatch).

For plan tasks, fixes and changes use `handoff.md` throughout: the CTO saves at dispatch, each worker return, each completed review pass, merge confirmation and done. Its Resume and Recording rules override fresh dispatch, limited re-review, cleanup and automatic follow-ups on takeover.

For other entries such as bootstrap and release, run the requested review and merge steps without creating a checkpoint or ticking a plan task. Return to the calling entry after merge.

## Steps

1. **Build** — The engineer dispatched as board.md, Dispatch, says (the Fullstack Engineer, or QA for the e2e task) works its task in its own worktree: branch, progress file, test first, verify, pull request (`skills/fabreak/roles/fullstack-engineer.md`). The CTO waits for its result; a `needs-owner` result goes to the owner and back to the same agent. Done when the result is `done` with a PR or MR URL and every evidence line has exit code 0, or is an e2e failure shown to occur on the default branch too, which the CTO turns into its own `fix` (QA's e2e task: a failing idea is marked as an expected failure naming its finding, and after the merge the CTO turns each finding into a `fix`).
2. **Review** — Three checks on the same diff, four with a design review, each by someone other than the engineer:
   - **Code review**: the CTO invokes Claude Code's built-in `code-review` skill with the PR number as the target (the branch name where the host has no PR numbers), never with `--fix` or `--comment`: the engineer writes the fixes. Each finding keeps its rating (`important`, `nit`, `pre_existing`).
   - **Spec check**: the CTO reads the diff against the task text (or the bug report, or the spec of a `change`: "`tests/` unchanged", the breaking-change list, the page list): every step is there, every id on the task's `Covers:` line has its test and that test is green in the evidence (a task without `Covers:`, from a plan written before fabreak 0.11, is read against the PRD its plan names, as a whole), nothing outside the task changed, the e2e files the engineer ran cover the diff (`skills/fabreak/roles/fullstack-engineer.md`, E2e scope), a task with a canvas matches its artboards, and a diff that changes the architecture updates the sprint TRD's Design, with an ADR and a New decisions row for a one-way door (a `fix` or `change`, which is not a plan task: the architecture TRD's The actual design and Decisions table; a task from a plan written before fabreak 0.15: the TRD its plan names). A gap is load-bearing.
   - **Design review**: for a task with a `Canvas:` line whose diff changes a screen, `fabreak:ui-ux-designer` (`design.md`, Design review); it runs beside the others. Each finding keeps its rating (`load-bearing`, `cosmetic`).
   - **Security**: `fabreak:security-engineer` with the engineer's worktree path, the branch, the PR, the merge-base, the task's `Covers:` line and the paths of the architecture TRD and the sprint TRD (`git merge-base origin/<default> <branch>`) (`skills/fabreak/roles/security-engineer.md`); it runs beside the code review. Each finding keeps its rating (`critical`, `high`, `medium`, `low`).

   **Sorting the findings.** A rating tells the owner how serious a finding is; it does not decide who acts on it. Every finding whose fix is a change on this task's branch (a line of its diff, or a test it lacks) is load-bearing, whatever its rating: `nit`, `medium`, `low` and `cosmetic` included. The CTO closes a finding without the engineer only for one of these reasons, written beside it in the PR or MR body (hosting.md, the body):
   - **Wrong**: the CTO read the code at its file and line, and the failure scenario cannot happen there.
   - **Asked for**: the PRD or a TRD asks for exactly this behaviour. A cost it does not name yet (a log volume, a slower path) is added to the TRD as a record commit.
   - **Outside the diff**: rated `pre_existing`, or about code this task did not touch. It becomes a follow-up `fix` or `change`, or a task for the plan, recorded when the task is ticked.
   - **Nothing to change**: a note with no code to change (a release order, a dependency between tasks). It goes into the plan when it constrains a release.

   A finding that fits none of these, or that the CTO is unsure about, is load-bearing.

   A docs `change` runs the code review and the spec check only. Every reviewer's model and effort come from board.md, Tier. Each completed run of this step adds 1 to the task's review count and its load-bearing findings to its load-bearing count; the CTO writes both into the engineer's progress file (`git -C <worktree> rev-parse --git-path fabreak-steps.md`) so the board shows them live. Done when every check has reported and each finding is load-bearing or closed with its reason.
3. **Fix round** — Load-bearing findings go to the same engineer (`SendMessage` to its agent id) in one message, each with file and line (a design finding: artboard and screenshot), its rating and the reviewer's words. The engineer fixes, verifies and pushes; then step 2 again, limited to the changed files. An engineer that shows a finding is wrong (the reason with file and line, in its result) leaves that code as it is; the CTO checks the reason and closes the finding as Wrong, or sends it back once with its own reading. After the last run the CTO adds the review section to the PR or MR body (hosting.md, the body; `gh pr edit <number> -R <repo> --body-file <body>`, or the host's equivalent), with or without a fix round. A task on a model cheaper than the CTO's gets its second fix round as a new dispatch on the CTO's model (board.md, Tier, Going up). A task with load-bearing findings after two fix rounds goes to the owner (agents/cto.md, Escalate). Done when the last run of step 2 has no load-bearing finding and no commit is newer than it.
4. **Merge** — The gates: (a) CI green, with the engineer's e2e lines when CI leaves e2e out; or, on a repository without CI or whose CI never started (hosting.md), the engineer's evidence lines in the PR or MR body, with the host's annotation quoted for CI that never started; (b) the last review run had no load-bearing finding and no commit of the branch is newer; (c) no human review requests changes and no review comment is unanswered (hosting.md, Review state). With the owner's merge permission (board.md) and every gate holding, the CTO merges with hosting.md's command; otherwise it asks the owner, naming the gate that does not hold. Done when the host reports the PR or MR merged (hosting.md, confirm line), not when the merge command exits 0.
5. **Tick** — board.md, Done: record a plan task with its `Metrics:` line or confirm the standalone outcome. Follow handoff.md's stopping rule before any new dispatch. Done when the durable record exists.

## Rules inside the loop

### The plan file

The plan belongs to the CTO. An engineer never edits it: parallel branches that each edit the plan conflict at merge. A finding about the plan (a wrong split, a surprise in the code, a follow-up task) comes back under `for_the_plan` and in the PR or MR body under "For the plan"; the CTO records it when it ticks the task. Done when `git diff <merge-base> <branch> --stat -- docs/fabreak/plans` is empty.

### Metrics

One line per task, keys in this order, separated by ` · `:

| Key | Value |
|---|---|
| `lead` | `Started` (the dispatch round) to the merge confirmation. |
| `work` | The engineer's `began` to the merge confirmation. |
| `review` | Runs of step 2, the ones after a fix, a rebase or a human review comment included. |
| `load-bearing` | The load-bearing findings of every run, added up. |
| `tier` | The engineer's model id; `<first>→<second>` when the task went up a tier. |

Times are UTC, `date -u +%Y-%m-%dT%H:%MZ`. A duration is days, hours and minutes rounded down, zero units left out: `2d3h`, `3h10m`, `45m`, `0m`. Done when the ticked task carries all five keys.

### Rebase conflict

Another task merged first and the branch no longer merges cleanly. The CTO pulls the default branch and sends the engineer a rebase message (`skills/fabreak/roles/fullstack-engineer.md`, step 7); then step 2 on the files that conflicted. The CTO records the split as wrong in the plan ("Task splits that were wrong", with the two tasks) and adds the shared seam to `CLAUDE.md`. Done when the branch is rebased, green and re-reviewed.

### Human review comment

A comment on the PR or MR goes to the same engineer with the comment verbatim. The engineer checks it against the code and either replies with reasoning or fixes it (a PRD or sprint TRD note, then the test, then the code); then step 2 on the changed files. Done when every comment has a commit or a reasoned reply.

### Lessons

A gotcha a task taught goes into `CLAUDE.md` in that task's PR or MR, or in a docs `change` when it surfaced after the merge. A repository without `CLAUDE.md` gets one through `bootstrap`.

### Cross-repo

One brief, one PRD and plan per sprint, tasks in several repos, each task naming the tasks it depends on. A task waits until its dependency has merged in the other repository; the CTO of that repository tells this one, which dispatches it. Verification that needs a specific machine (a mobile end-to-end run) stays on that machine; the task names it. Done when the waiting task's dependency is Done.
