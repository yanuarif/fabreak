# Codex runtime

These bindings apply to the CTO and every specialist. They take precedence over client-specific instructions in the shared guides. Keep the same work, evidence, approvals and gates.

## Project

- Work from the owner's project. Resolve all role, guide and script paths against the installed package. Read `${CLAUDE_PLUGIN_ROOT}` as that absolute path, `$ARGUMENTS` as the request, `/fabreak` as `$fabreak` and `/fabreak:<entry>` as `$fabreak <entry>`. Pass paths as quoted arguments.
- For an empty folder outside Git, confirm the project root and permission to initialize before `git init -b main`. Check for a parent repository first. In an unborn repository use the symbolic HEAD branch, inspect the working files, count committed state as absent and skip lookups requiring commits. Make the first approved record commit before branching. Without a remote use the verified default branch of the main checkout, even if named something other than `main`. Ask if it is ambiguous. With a remote, check its actual default branch first. Never overwrite existing history.
- Use `AGENTS.md` wherever the guides name `CLAUDE.md`, including bootstrap, verification, intake, lessons, takeover and release. Preserve existing instructions and scoped rules. During handoff also respect project checks recorded by the previous client. Surface conflicting instructions to the owner. Never require a Claude installation, account or settings.
- The data directory replacing `~/.claude/fabreak` is the output of `python3 "<package>/scripts/codex-local.py" home`. Use its `templates.md` and `stacks/` for Sprint 0 and release. Missing files mean no templates or profiles yet. Keep these files outside the project.

## Bootstrap and new

Follow the shared entry steps with these substitutions.

- Write `Every development request starts with $fabreak` in `AGENTS.md`. Put new worktrees outside the checkout. Preserve exclusions for any existing nested worktrees.
- For manual triage record `Triage is manual: run $fabreak triage`. Only schedule an explicitly requested weekday run using an available Codex automation tool, the main checkout, local time and `$fabreak triage`. Check for an existing schedule first. If unavailable, explain and record manual triage. A scheduled run stops at the triage table.
- For bootstrap step 6 and new step 3, use `python3 "<package>/scripts/codex-local.py" register` in each repository instead of the shell block. Done when its main checkout appears once in the Codex data directory's `repos.md`.

## Specialists and gates

- Use the question tool or chat. Respect Codex permissions and the permission round. Skip Claude's `update-config` and allowlists. Never transfer permissions from a different session. If a required capability or authorization is missing, report the blocked step and pause. Save the pending action per `handoff.md` when holding a checkpoint.
- For each Agent call dispatch a fresh Codex subagent. Map `fabreak:<role>` to `<package>/agents/<role>.md`. Provide that file, this runtime, the absolute package and guide paths, provider, assignment and permissions from the CTO's dispatch message. Use follow-ups to the active specialist instead of SendMessage. After a switch restore the assignment with a fresh specialist. Write record drafts such as the brief, PRD and TRDs in the main checkout. Respect the three-engineer limit and available capacity.
- During replan, replace `TaskStop` with a request to the withdrawn worker to save and return control, then stop it with the available agent controls. Verify it has stopped before reassigning. Preserve the checkpoint and unmerged branch. Pause if the return or stop cannot be confirmed.
- Apply the job and escalation rules in `board.md` with available Codex models. Inherit by default, use high effort for Floor and root cause work when supported, and skip Claude model prompts. Report the actual tier. Preserve prior metrics on continuation.
- For every new isolated assignment (including docs changes, QA builds, spikes, bootstrap and release), create one linked worktree with `git worktree add -b <branch> <unused-absolute-path> <verified-base-ref>`. The designated writer does this once. Fetch only when there is a remote. Use the reconciled worktree on continuation. Run all worker commands and edits there, skipping redundant branch creation. Follow the entry's branch naming and checkpoint rules.
- For code review dispatch an independent read-only reviewer of the full PR diff for defects, regressions and missing tests. Require severity (important, nit or pre_existing), file, line, impact and remedy. The CTO checks the spec. For security use a separate Security Engineer's manual checklist and audit. Dispatch a separate designer when required. Apply `loop.md` including its docs exception and merge gates.
- For design use the integrations listed in Codex and verify access with a read call. Offer Figma, Pencil or written design (`words` in `design.md`) for a new choice, including UI spikes. For words, describe spike variations in the spike report. Keep an approved tool and references. If unavailable, ask the owner to restore access or approve a change before continuing.

## Board

For an explicit board or a sprint's board display, start a background command and read the local URL it prints.

```bash
python3 "<package>/scripts/codex-local.py" board
python3 "<package>/scripts/codex-local.py" board --all
```

Run only the requested mode. The first shows this checkout. The second reads the Codex portfolio, even outside Git. Add `--watch-pid <pid>` only for a known long-lived session process. Check the URL's `/healthz` for API 6 and the resolved checkout root or, for `--all`, the resolved Codex repos file and `portfolio: true`. On collision or mismatch choose another free `--port`, leaving existing processes alone. Show the verified URL and how to stop it with the page's Stop button. Without a browser include the text view from `board.md`, CLI fallback, or the portfolio rows. If serving fails, report why and show that text view only.
