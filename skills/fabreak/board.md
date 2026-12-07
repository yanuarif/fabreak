# Board

The CTO runs a plan's tasks by dispatching one `fabreak:fullstack-engineer` per task, each in its own worktree. The plan in git stays the source of truth. The board is the plan board, a live, read-only page of the plan's tasks (Plan board, below).

## Record commits

Every commit the CTO makes (inputs, brief, PRD, TRD, ADRs, plan, ticks, triage log, release notes) is a record commit, and it reaches the remote's default branch at once, so engineers branch from a default branch that holds the plan and squash merges never diverge from local history:

1. Checkout: the main checkout, `main="$(cd "$(git rev-parse --path-format=absolute --git-common-dir)/.." && pwd)"`, used as `git -C "$main"`. It must be on the default branch, clean apart from open drafts (documents a specialist wrote there that are not committed yet); anything else is one question to the owner. A record commit names its paths, `git -C "$main" add -- <paths> && git -C "$main" commit -m "<message>" -- <paths>`, so a tick never takes a draft with it. The CTO's own session folder may be an app worktree on another branch: it commits nothing there.
2. Before: `git -C "$main" pull --ff-only` (with a remote). When it refuses because an incoming commit changes a file that has an open draft: `git -C "$main" stash push -m fabreak-draft-<date> -- <draft paths>`, pull, find the entry's hash with `git -C "$main" stash list --format='%H %gs'`, `stash apply <hash>`, then drop that entry; a conflict goes back to the draft's author with both versions.
3. Commit, then `git -C "$main" push origin <default>`. Without a remote, the commit stays local.
4. A push the host rejects (branch protection): `git -C "$main" switch -c records-<date>-<slug>`, push it, open a PR or MR (hosting.md), merge it once CI is green or never started (loop.md, Merge, gate a; no review: records hold only the owner's approved text and the CTO's ticks), then `git -C "$main" switch <default> && git -C "$main" fetch origin && git -C "$main" reset --keep origin/<default>`.

Done when `git -C "$main" status -sb` shows the default branch neither ahead of nor behind origin.

## Permission round

Before the first dispatch of a plan (or of an entry without a plan: fix, refactor, upgrade, docs-only, spike), one question to the owner in the question tool: the git permissions the engineers get (commit on their branch; push and open the PR or MR) and whether the CTO may merge when every gate in loop.md, Merge, holds. It says what merge permission means: the CTO merges without asking when the gates hold, and asks when one does not. A repository whose `CLAUDE.md` prescribes a branch pattern gets one line: engineers use `task-<n>-<slug>` so the plan board can find them. Done when the owner has answered.

**Merge permission.** When the owner grants merge, add the host's merge command to the repository's `.claude/settings.local.json` allow list through the `update-config` skill: `Bash(gh pr merge:*)` on GitHub, `Bash(glab mr merge:*)` on GitLab. Bitbucket merges through the REST API and keeps asking. Done when the allow rule is in the file, or the recap says why it is not.

**Stale plan.** A plan whose unchecked tasks already exist in the code is stale: before the round, one question, `replan` to tick it or ignore it.

## Tier

The CTO picks each engineer's model from its task. A mechanical task (the plan names every file and every change, and no design choice is left) runs with `model: "sonnet"` on the Agent call. Every other task, and every task when in doubt, omits `model` and inherits the CTO's. A CTO already on Sonnet or below omits it for every task. Done when every dispatch names its tier and the reason in one line.

## Dispatch

Run `date -u +%Y-%m-%dT%H:%MZ` once before the first dispatch of a round: that is `Started` for every task of the round. Then, in plan order, for each unchecked task whose dependencies are all ticked, while fewer than three engineers are running: the Agent tool with `subagent_type: "fabreak:fullstack-engineer"` (`"fabreak:qa-engineer"` for a task with `Agent: qa-engineer`), `isolation: "worktree"`, `description` = the task's title (subagents run in the background; the CTO is notified when each one finishes), `model` as Tier says. The message carries, in this order:

1. The task's full text from the plan, verbatim (steps, files, seam, canvas). For an entry without a plan: the entry's own brief (the bug report with its seam, the module and its seam, the breaking-change list, the page list).
2. The task number, and the paths of the brief, the PRD, the TRD and the plan, when they exist.
3. The entry, the repository root, the default branch, and the fabreak skills folder (for `hosting.md`).
4. The git permissions from the round. Merge is never the engineer's.
5. `Started: <time>` and `Tier: <cheaper (model id), mechanical: <files> | CTO's (model id), <the design choice left>>`.

A task that already has a branch `task-<n>-*` (an earlier run stopped, or its PR is open) is dispatched to continue on that branch: the message names it and the PR, if any. A task whose dependencies are not ticked waits in the plan; the CTO dispatches it when they are (Done). Keep each engineer's agent id: fix rounds and review comments go to the same agent with `SendMessage`. Done when every task that can run has an engineer, and no more than three run.

## Owner steps

A step only a human can take (secrets, deploys, store consoles, branch protection, access, a logged-out host CLI) stops the work until the owner reports it done. The CTO's message lists every stage in order: its purpose, the URL it opens, what to click there, each value it asks for (secret or public, and where the value goes), and each decision with its options. Secrets are entered by the owner, never pasted into chat. Done when the message lists every stage, and later when the owner reports each one done.

## Done

When a task's PR or MR merges (loop.md, Merge):

1. Remove the engineer's worktree and local branch (`git worktree remove <path>`, `git branch -D <branch>`; the host already deleted the remote one). Then, as a record commit, tick the task (`- [x]` on its steps), and add its metrics under the task's last step after one blank line: `Metrics: lead <d> · work <d> · review <n> · load-bearing <n> · tier <model id>` (loop.md, Metrics). Commit message: "Tick <task title>".
2. Dispatch every waiting task whose dependencies are now all ticked, in plan order, while fewer than three engineers run.
3. When the plan's last task is ticked: `sprint.md`, Review, then Retro.

For an entry without a plan the merged PR or MR is the record. Done when every task is ticked or has a running or waiting engineer.

## Plan board

In the desktop app, "Show the board" opens the plan board: a live, read-only page of the plan's tasks in Backlog, In progress, Review and Done. A task's column comes from its steps, the worktree on its branch (a commit past the default branch, an uncommitted change, or a step ticked in the engineer's progress file, `fullstack-engineer.md` step 2, is In progress) and its PR (open is Review, merged is Done; `gh`, GitHub only), and the page updates as any of them changes. A branch belongs to a task by its title or its number (`task-3-editor`). Besides `- [ ]` and `- [x]`, the board reads `- [/]` as a step being worked on and `- [-]` as a skipped step. Each task shows its metrics as chips: from the plan's `Metrics:` line once ticked, live from the progress file before that; the header sums them for the plan. Run the steps of the `board` command, `${CLAUDE_PLUGIN_ROOT}/skills/board/SKILL.md`. Done when the pane shows the board.

## CLI fallback

Without the preview pane (plain `claude` in a terminal), print the board as text from the plan, `git worktree list`, and hosting.md:

```
Backlog       - [ ] tasks with no open PR or MR and no branch past the default branch (waiting)
In progress   - [ ] tasks whose branch has commits past the default branch and no PR or MR
Review        - [ ] tasks whose branch has an open PR or MR
Done          - [x] tasks, each with its Metrics: line
```
