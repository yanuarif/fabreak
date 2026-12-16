# Manual handoff between Claude Code and Codex

2026-12-16 · Proposed design for fabreak 0.15.1's successor

## Intent

When a session stops mid-task, the owner opens the other tool in the same local clone and asks fabreak to resume. Either tool can go first. The owner should be able to switch back again without copying chat history, repeating the task description or losing uncommitted work.

The owner chose manual handoff first. Consider automatic switching and concurrent pairing only after this works in both directions. The boundaries and commands below are proposals.

## Approaches

| Option | Trade-off |
|---|---|
| Manual handoff (chosen) | One explicit command in the receiving tool. Works after an abrupt stop without an always-running process. The owner stops the previous writer. |
| Automatic switch | Less intervention. Requires a controller to distinguish retries from exhausted quotas and launch the next tool safely. |
| Concurrent pairing | Enables cross-tool review. Requires coordination of live agents, task ownership and permissions. |

## Owner experience

1. Start a plan task, fix or change in either tool. Fabreak saves progress as part of ordinary work. No final export command is needed.
2. Stop the previous session and its writers. In the main checkout or any linked worktree, use `/fabreak:resume` in Claude Code or `$fabreak resume` in Codex. Both take an optional work ID.
3. For one open item, show the proposed continuation and proceed if the checks below pass. For several, list ID, title, branch, phase and last update. Ask which one, even when one is newer. Resume only the selected item.

Example after a cutoff during the second test in the todo API fixture:

```text
Claude Code → Codex · Sprint 01 · Task 2 · completeTodo
task-2-complete-todo · Build · Step 2 of 4
Step 1 committed. Local changes in test/todo.test.js.
Next I will inspect the unfinished test for an unknown ID and run it.
```

The first release covers work from dispatch through review, fixes, merge and recording completion. It includes QA plan tasks and standalone fixes and changes. Interviews, planning drafts, spikes, release orchestration, cross-clone sync, quota monitoring and live collaboration stay outside this release. Existing Claude entries keep their normal routing.

## Shared work record

Keep the plan authoritative for scope, dependencies and completion. Keep `fabreak-steps.md` in each task's private Git directory for step marks and board metrics. A small Python standard library helper manages one versioned JSON checkpoint per item under the absolute Git common directory, in `fabreak/handoffs/`. No new server, tracked product files or board format.

- Generate an opaque work ID once at dispatch. Match an open plan task by plan path and task number before creating a new record. Standalone work gets its own ID. Keep a release fix's two branches as distinct linked stages.
- Record schema version, ID, revision, UTC update time, provider, entry and flags, role, phase, plan reference or sanitized standalone brief and acceptance checks, base, branch, linked worktree identity, HEAD, current step, next action, unresolved questions, review state, PR reference and last check summary with exit code and tested revision. Preserve references to the original specification, findings, review counts and fix rounds so switching cannot reset escalation.
- Save before dispatch, after binding the branch and worktree, on entering and finishing a step, after verification and at each question, review or PR transition. Save intent before an external action and its confirmed outcome afterwards. Before worktree cleanup, preserve the full metrics, merge confirmation and outstanding plan notes needed for a tick. No reliance on a session-end hook. A failed save is surfaced before advancing further.
- The CTO creates the record and delegates its updates to the active worker during build. The CTO takes over on return. Serialize writes per ID, compare the expected revision and atomically replace the file. On takeover, change the writer token and revision. Reject stale updates and competing claims. This protects the record only. The owner must stop the outgoing writer before invoking resume. If ongoing activity is evident, pause.
- Keep records private to the local user. Store concise, sanitized task facts only. Exclude transcripts, credentials, environment values, raw logs, patches and permission grants. Treat checkpoint data as untrusted. Validate schema, IDs and paths, resolve worktrees through Git and never execute saved text. Remove completed records after confirming the final durable outcome.

## Resume protocol

1. **Discover read-only.** Handle explicit resume before ordinary routing, suite runs or dispatch. List open records for this clone. With no record, show any existing task branches, progress files and open plan as recovery hints. Offer the normal workflow explicitly. Never guess a standalone brief or silently start new work.
2. **Reconcile.** Check the current default-branch plan and dependencies, worktree registration, branch, HEAD, staged and unstaged diff, untracked paths, progress file and actual PR or MR state. Inspect before installing, editing or running tests. Keep unrelated changes intact. Never reset, stash, clean or create a replacement branch on resume. If interruption preceded branch creation, check for an existing branch or worktree first and finish the original dispatch only if unambiguous.
3. **Resolve discrepancies.** A step in progress may have partial edits or a commit newer than the record. Inspect the relevant diff and rerun the affected checks before advancing. A changed spec, mismatched or missing bound worktree, unexplained edits, ambiguous branch, malformed record or unknown schema blocks mutation. Report what differs and the recovery choice. Never mark a task complete from a checkpoint alone.
4. **Continue in place.** Claim the selected revision and recheck the worktree. Return any pending owner question first. Restore the role from shared instructions in a fresh session, using the same worktree, task, metrics and PR. Respect current tool permissions. Obtain missing Git grants through the existing permission round before the corresponding action. Never copy tool allowlists or inherit a merge grant from disk.
5. **Respect gates.** For an existing PR, inspect its head and reviews before continuing. Recheck any evidence whose revision or working state changed. Require independent review and the existing spec, security, design, CI and owner gates where applicable. Before merging on takeover, rerun the applicable independent reviews even on an unchanged head. A checkpoint alone cannot prove a verdict. Count a completed review pass once, carry forward existing findings and fix rounds, and count a fix round only when fixes were attempted. If a required capability is missing, save the pending action and stop there. When the host confirms a merge, skip implementation and merge, reconcile the tick or remaining entry steps even if the worktree was removed. If host status is uncertain, pause before repeating any external action.

## Tool integration

- Claude Code adds a thin `resume` entry. The router, dispatch instructions, worker roles and task loop reference one shared handoff guide. Keep the router within its existing budget.
- Ship a Codex skill named `fabreak` with local install and removal instructions. Resolve shared files relative to the installed package. Expose `resume`, `task <plan> <number>` for an eligible existing task, `fix` and `change`. Use a fresh CTO and specialist dispatches with the shared role instructions, explicit Git worktrees, Codex's available models and independent reviewers. Map Claude-specific calls and settings in the adapter. Never rely on Claude session IDs, model names, settings or built-in skills being available in Codex.
- Both adapters use the same helper and protocol. Preserve the board's timing and review metrics across switches. Keep the receiving provider separate from model tier escalation. For both resume commands and Codex's single-task command, stop after recording the selected item's completion. Report newly eligible work or sprint review and leave dispatch to the owner. Normal sprint runs retain automatic dispatch. Leave packaging details, helper command names and JSON field spelling to implementation.

## Acceptance

Use temporary Git repositories based on `greenfield-with-plan` and `legacy-no-context`. Record routing dry runs in `docs/dry-runs.md`. Run the existing checks and add automated helper tests to CI.

- Interrupt mid-step without a final save. Resume Claude Code → Codex → Claude Code, then start in Codex and reverse the order. Verify the branch, worktree, staged, unstaged and untracked edits, step marks and counts survive discovery. Finish the next test without duplicating a commit or branch.
- Exercise standalone work without a plan, multiple tasks including the same task number in different plans, an unanswered question, stale revisions, competing claims, missing worktrees, corrupt data and an interrupted write. Verify safe stops preserve files and unrelated records.
- Simulate interruption after opening a PR and after merge before ticking. Verify one PR, fresh review on changed and unchanged heads before merge, no inherited permissions, one tick and no second merge. After Task 2 merges, Task 3 stays untouched. Verify recovery hints for older repositories and no checkpoint contents in tracked files.
- Before considering automatic switching or concurrent pairing, run both real clients against a disposable clone. Verify skill discovery, one successful takeover in each direction and continuing an unfinished test with no pasted context. Record live results separately from simulated checks.
