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

## Model selection

For each new specialist, including reviewers, classify the **job** using `board.md`, Tier. Codex adds Visual for work that requires inspecting images or operating a UI. Take the first matching row below. This table replaces Claude's model names, role frontmatter and model-switch prompts.

| Job | Model | Reasoning effort | Work |
|---|---|---|---|
| Floor | Astra | `high` | TRDs, threat models and design systems |
| Visual | Terra | model default | UI/UX review, comparing screenshots with mockups, browser QA including exploratory flows and visible keyboard focus |
| Judgment | CTO | `high` for root cause analysis, otherwise the CTO's effort | Other judgment calls, including test planning and diagnosis |
| Mechanical | Sol | model default | Fully specified work, including writing automated e2e tests |
| Lookup | Luna | model default | Read-only external text lookups, including documentation and dependency versions |

Classify by the requested outcome. Running a test suite from the CLI keeps its shared tier. Reading documentation in a browser stays Lookup. Diagnosing a bug from a report with a screenshot stays Judgment. For Visual, verify access to the required images or browser tools before starting.

- Check `list_agent_models` when available. Pick the current offered ID in each family. If Terra is missing, use the CTO's model for Visual. If Luna is missing, try Sol. If Sol is missing, use the CTO. Keep the CTO's model for Mechanical and Lookup when it is already as cheap or cheaper. For Floor use the most capable available model if Astra is missing.
- Respect the owner's choices and client restrictions. If Codex requires an explicit request for overrides and none was given, offer the proposed models and efforts once before the first affected dispatch, alongside the permission round when possible. If overrides are unavailable or declined, use the client defaults and explain why.
- Pass the selected ID as `model` on `spawn_agent`. Omit it for the CTO's model. Set `reasoning_effort` for high effort when supported. Set `fork_turns="none"` on every new dispatch, including same-model specialists, reviewers, escalations and resumes. Send the complete assignment below, including relevant decisions and constraints, since a fresh worker has no chat history.
- Apply `board.md`, Going up, once for an eligible cheaper model. Keep the same worktree, PR and progress. On resume preserve prior metrics and escalation history per `handoff.md`. Done when each dispatch reports its row, model and effort, including any fallback. Use the actual model ID for Tier when known and mark unverified settings as such.

## Specialists and gates

- Use the question tool or chat. Respect Codex permissions and the permission round. Never edit permission settings or allowlists. Never transfer permissions from a different session. If a required capability or authorization is missing, report the blocked step and pause. Save the pending action per `handoff.md` when holding a checkpoint.
- For each Agent call dispatch a fresh Codex subagent. Follow `agents/cto.md`, Specialist instructions, using the bare role name and `--provider codex`. Send the loader command, absolute package and guide paths, assignment and permissions. The loader supplies the Codex specialist bindings instead of Claude startup files. Use follow-ups to the active specialist instead of SendMessage. After a switch restore the assignment with a fresh specialist. Write record drafts such as the brief, PRD and TRDs in the main checkout. Respect the three-engineer limit and available capacity.
- During replan, replace `TaskStop` with a request to the withdrawn worker to note its state in the progress file and return control, then stop it with the available agent controls. Verify it has stopped before reassigning. Preserve the checkpoint and unmerged branch. Pause if the return or stop cannot be confirmed.
- For every new isolated assignment (including docs changes, QA builds, spikes, bootstrap and release), create one linked worktree with `git worktree add -b <branch> <unused-absolute-path> <verified-base-ref>`. The designated writer does this once. Fetch only when there is a remote. Use the reconciled worktree on continuation. Run all worker commands and edits there, skipping redundant branch creation. Follow the entry's branch naming and checkpoint rules.
- For code review dispatch an independent read-only reviewer of the full PR diff for defects, regressions and missing tests. Require severity (important, nit or pre_existing), file, line, impact and remedy. The CTO checks the spec. For security use a separate Security Engineer's manual checklist and audit. Dispatch a separate designer when required. Apply `loop.md` including its sorting of findings, its docs exception and merge gates. The reviewer reports and never edits: the engineer writes the fixes.
- For design use the integrations listed in Codex and verify access with a read call. Offer Figma, Pencil or written design (`words` in `design.md`) for a new choice, including UI spikes. For words, describe spike variations in the spike report. Keep an approved tool and references. If unavailable, ask the owner to restore access or approve a change before continuing.

## Board

For an explicit board or a sprint's board display, start a background command and read the local URL it prints.

```bash
python3 "<package>/scripts/codex-local.py" board
python3 "<package>/scripts/codex-local.py" board --all
```

Run only the requested mode. The first shows this checkout. The second reads the Codex portfolio, even outside Git. Add `--watch-pid <pid>` only for a known long-lived session process. Check the URL's `/healthz` for API 7 and the resolved checkout root or, for `--all`, the resolved Codex repos file and `portfolio: true`. On collision or mismatch choose another free `--port`, leaving existing processes alone. Show the verified URL and how to stop it with the page's Stop button. Without a browser include the text view from `board.md`, CLI fallback, or the portfolio rows. If serving fails, report why and show that text view only.
