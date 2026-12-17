# fabreak

fabreak coordinates a team of coding agents in **Claude Code** and **Codex**. The Claude Code plugin takes a product from a brief through design, implementation, review and release. The Codex skill shares the same task plans, worktrees and review rules.

If a session ends mid-task, stop its workers and open the **same local clone** in the other client. Run `$fabreak resume` in Codex or `/fabreak:resume` in Claude Code to pick up the existing branch, worktree and uncommitted edits.

[Install Claude Code plugin](#install-the-claude-code-plugin) · [Install Codex skill](#install-the-codex-skill) · [Switch clients](#codex-and-manual-handoff) · [Commands](#entries) · [Workflow](#how-it-works) · [Troubleshooting](#troubleshooting)

## Quick start

After [installation](#install), open the project you want to work on. Enter these examples in the **client chat**. The `$` in `$fabreak` is part of the Codex skill name.

| Goal | Claude Code | Codex |
|---|---|---|
| Start a product | `/fabreak:new Build a todo API` | Plan in Claude Code |
| Pick up existing code | `/fabreak:takeover` | Use an existing plan, fix or change |
| Fix a bug | `/fabreak:fix Empty titles are accepted` | `$fabreak fix Empty titles are accepted` |
| Update documentation | `/fabreak:change docs Explain the API` | `$fabreak change docs Explain the API` |
| Continue interrupted work | `/fabreak:resume` | `$fabreak resume` |

For an existing sprint, Claude Code can dispatch eligible tasks with `/fabreak`. To start **one task** in Codex, give its repository-relative plan path and task number.

```text
$fabreak task docs/plans/sprint-01-todo-api.md 2
```

Replace the example with an unchecked task from a plan committed on your default branch. Its dependencies must already be complete. If the task has a checkpoint, use `resume` instead.

## Install

Install the integration for your client. For handoff, install both from the same version of fabreak. Manual handoff starts with **0.16.0**.

- **Local tools** — Git with worktree support and Python 3.9+ as `python3`. Checkpoints use the Python standard library and Unix file locking on macOS or Linux. Git must support `git worktree list --porcelain -z` and `git rev-parse --path-format=absolute`.
- **Agents** — Each client needs permission to dispatch specialists and access the project, linked worktrees and shared Git directory.
- **Hosting** — Use `gh` for GitHub or `glab` for GitLab. Bitbucket uses the REST API or manual steps. Local work can start without a remote. Publishing a pull request (PR) or merge request (MR) requires a host.
- **Projects with screens** — Install Node.js with `npx` for screenshots and accessibility checks. See [Design](#design) for tool access.

### Install the Claude Code plugin

For the published version, run these commands in a terminal.

```bash
claude plugin marketplace add https://github.com/yanuarif/fabreak
claude plugin install fabreak@fabreak --scope user
```

To try a **local checkout** before publication, start Claude Code from your project directory with the absolute path to the fabreak checkout.

```bash
claude --plugin-dir "/absolute/path/to/fabreak"
```

Check that `/fabreak:resume` appears in the command list. To route development requests through fabreak by default, add this line to the project's `CLAUDE.md`.

```text
Every development request starts with /fabreak
```

### Install the Codex skill

Run the following in a terminal from the **root of a trusted fabreak checkout**, where `codex/`, `agents/`, `skills/` and `scripts/` are siblings. The installer copies those directories into a standalone package and links the skill into your user skills directory. It leaves any existing installation in place.

```bash
(
  set -eu
  for file in codex/fabreak/SKILL.md agents/cto.md skills/fabreak/handoff.md scripts/handoff.py; do
    if [ ! -f "$file" ]; then
      echo "Missing $file. Run this from the fabreak checkout with Codex support." >&2
      exit 1
    fi
  done
  mkdir -p "$HOME/.local/share" "$HOME/.agents/skills"
  link="$HOME/.agents/skills/fabreak"
  if [ -e "$link" ] || [ -L "$link" ]; then
    echo "Existing fabreak skill. Check its location before updating." >&2
    exit 1
  fi
  package=$(mktemp -d "$HOME/.local/share/fabreak.XXXXXXXX")
  cp -R codex agents skills scripts "$package/"
  ln -s "$package/codex/fabreak" "$link"
  printf 'Installed fabreak in %s\n' "$package"
)
```

Open a fresh Codex session in **your project** and type `$fabreak` to find the skill. Linking directly into the Claude plugin checkout can expose the name `fabreak:fabreak`. The separate copy keeps the name `fabreak`.

<details>
<summary>Update or remove an installation</summary>

The Codex package is a snapshot. Pulling new commits into the fabreak checkout leaves that copy unchanged.

1. Run `readlink "$HOME/.agents/skills/fabreak"`. Confirm it points to the generated package under `~/.local/share/fabreak.XXXXXXXX/codex/fabreak`.
2. If the target matches your installation, run `unlink "$HOME/.agents/skills/fabreak"`. You can then remove that specific generated package directory.
3. To update, repeat the installation from the new checkout and open a fresh Codex session.

To remove the marketplace plugin separately, run `claude plugin uninstall fabreak@fabreak`.

</details>

## Codex and manual handoff

Suppose Claude Code reaches a usage limit while writing a test for Task 2. You can continue without copying the conversation or asking the outgoing agent for a final summary.

1. **Stop the previous session and its workers.** Leave the task's branch, worktree and local changes in place. Two sessions can still edit the same files.
2. **Open the same clone in the receiving client.** Start in the main checkout or any linked worktree. A second clone of the same remote has separate checkpoints.
3. **Run `$fabreak resume` in Codex or `/fabreak:resume` in Claude Code.** If several items are open, choose one from the list. You can also append the work ID shown by fabreak to either command.
4. **Check the proposed next step.** fabreak compares the checkpoint with Git, the plan and any existing PR or MR. It reports the branch, unfinished step and local edits, then continues when the checks pass. It brings back pending questions and asks for any missing permissions.

For example, a handoff might look like this.

```text
Claude Code → Codex · Sprint 01 · Task 2 · completeTodo
Branch      task-2-complete-todo
Progress    Build · Step 2 of 4
Local edit  test/todo.test.js
Next        Finish the unknown-ID test and run it.
```

To switch back, stop the current workers and repeat the same steps in the other client. Switching is manual. fabreak never starts the other client when a quota runs out.

### What carries over

| Source | What the receiving client uses |
|---|---|
| Git and the task worktree | Branch, commits, staged and unstaged edits, untracked files and the existing test suite |
| Sprint plan or standalone brief | Scope, dependencies, acceptance checks and references to the original requirements |
| Local checkpoint and progress file | Current step, next action, open questions, test summary, PR reference, findings, review counts and timing |
| Hosting service | Current PR or MR status, head commit, review threads, CI results and merge confirmation |

The worker and coordinator save checkpoints as work progresses, starting at dispatch. They live under `fabreak/handoffs/` in the clone's shared Git directory. The worktree holds the actual edits. **Keep the worktree intact** until the task is complete. Checkpoints exclude chat history, credentials and permission grants.

Both resume commands and `$fabreak task` stop after the selected item and report newly available work. When you resume, you handle branch and worktree cleanup after completion. A normal Claude Code sprint continues dispatching eligible tasks.

**Verification status** — Both directions passed local simulations. Codex CLI also resumed a prepared Claude checkpoint in a live trial. See the [test log](docs/dry-runs.md#live-takeover) for the status of the return to Claude Code.

## Entries

### Claude Code

`/fabreak` (listed as `/fabreak:fabreak`) reads the repository and selects a workflow. Use a named command when you already know what you need. The router checks for legacy layouts, unfinished setup and changes that block the sprint. Explicit `resume` runs before ordinary routing.

| Command | When to use it |
|---|---|
| `/fabreak:new` | Define a product, choose a stack and start Sprint 0 in a new repository. |
| `/fabreak:takeover` | Document an existing codebase that has no brief. |
| `/fabreak:migrate` | Move older plans, specs and glossaries into the current layout or split a single `docs/trd.md` into architecture and sprint documents. |
| `/fabreak:bootstrap` | Set up `CLAUDE.md`, pre-commit checks, branch protection and optional CI. |
| `/fabreak:feature` | Plan the next sprint or put new behaviour on the roadmap while a sprint is running. |
| `/fabreak:fix` | Reproduce a bug and test the fix. |
| `/fabreak:change` | Make a standalone `refactor`, `upgrade` or `docs` change. |
| `/fabreak:resume` | Continue one interrupted plan task, fix or change. |
| `/fabreak:spike` | Investigate feasibility with time-boxed, throwaway code. |
| `/fabreak:triage` | Sort open issues, a failing default branch or items from a project intake hook. |
| `/fabreak:board` | View the plan board. Add `--all` for the portfolio. |
| `/fabreak:release` | Prepare a release once all tasks are done and the default branch is green. |

Add `--grill` to `new` or `feature` to have the CTO challenge each interview answer. Use `/fabreak:fix --release` to fix the release branch first and backport the change to the default branch.

### Codex

| Command | Scope |
|---|---|
| `$fabreak task <plan> <number>` | Start one eligible task from a committed plan, including a QA task. |
| `$fabreak fix <report>` | Investigate a bug and add a regression test. Supports `--release` before the report. |
| `$fabreak change <kind> <request>` | Refactor without changing behaviour, upgrade a dependency or runtime, or update docs. Use `refactor`, `upgrade` or `docs` as the kind. |
| `$fabreak resume [work-id]` | Continue one interrupted item from either client. |

## How it works

The current session acts as the **CTO**. You talk to the CTO, which asks for decisions, delegates work to five specialists and checks the results. In Claude Code, `claude --agent fabreak:cto` starts the role directly.

| Role | Responsibility |
|---|---|
| [CTO](agents/cto.md) | Writes the brief, recommends a stack, coordinates the team, checks approvals and records progress. |
| [Product Manager](agents/product-manager.md) | Writes user stories, acceptance criteria, sprint plans, changelogs and documentation. |
| [UI/UX Designer](agents/ui-ux-designer.md) | Designs flows and screens, maintains the design system and reviews screenshots for fidelity and accessibility. |
| [Fullstack Engineer](agents/fullstack-engineer.md) | Designs the architecture, records decisions and builds each task test first in its own Git worktree. |
| [Security Engineer](agents/security-engineer.md) | Models threats, reviews changes and audits dependencies. |
| [QA Engineer](agents/qa-engineer.md) | Plans test coverage, builds end-to-end tests and presents evidence at sprint review. |

<details>
<summary>View the full Agentic Development Lifecycle (ADLC)</summary>

The router starts a new product, takes over an existing project or selects standalone work. Each sprint moves through planning, build, review and retrospective. Dashed pink boxes mark your decisions.

![Fabreak workflow from repository routing through sprint review and release](docs/adlc.svg)

</details>

## What it enforces

- **Scope.** Plan before implementation, with standalone paths for fixes and changes. A specialist with a question returns it to the CTO for your answer.
- **Isolation.** Each task has one active engineer, a `task-<n>-<slug>` branch, a worktree and a PR or MR. Claude Code can run up to three eligible tasks at once. Shared devices, staging environments and databases use a lock.
- **Evidence.** Agents report the test runner's summary line and exit code. A change to a screen also needs screenshots for design review.
- **Independent review.** The CTO checks the diff against the task and its requirements. Claude Code uses its built-in code review. Codex dispatches a separate reviewer. Security review and dependency audits apply to code changes. Documentation-only changes receive code review and a requirements check.
- **Fixes.** Important code findings, critical or high security findings, missing requirements and blocking design issues go back to the engineer. After two unsuccessful fix rounds, the CTO asks you how to proceed.
- **Merge.** The CTO needs your permission, passing CI or qualifying local evidence, a current review of the exact commit and no unresolved human objections. A resumed task gets fresh independent reviews before merge. In Claude Code, granting merge permission adds the host command to `.claude/settings.local.json` where supported.
- **Recording.** After the host confirms the merge, the CTO checks off the task and records its metrics. It publishes plan updates to the default branch, using a short PR when branch protection requires one. Without a remote, record commits stay local.

Model selection follows the [task and escalation rules](skills/fabreak/board.md#tier). Claude Code uses the CTO's model for judgment calls, Sonnet for routine work and Haiku for lookups when appropriate. Technical requirements, threat models and design systems require at least Opus. Codex selects from its available models. A handoff preserves the review history and fix count.

## Documents and sprints

You review three documents during a sprint — the product brief, the product requirements document (PRD) and the sprint technical requirements document (TRD).

| Document | Location | Purpose |
|---|---|---|
| Brief | `docs/brief.md` | Problem, users, goals, constraints, stack, roadmap, decisions and glossary |
| Sprint PRD | `docs/prd/sprint-<NN>-<slug>.md` | User stories, acceptance criteria, flows, screens and test ideas |
| Architecture TRD | `docs/trd/sprint-00-architecture.md` | Current architecture, decisions, security controls and links to sprint TRDs |
| Sprint TRD | `docs/trd/sprint-<NN>-<slug>.md` | Technical changes, new decisions, security controls and testing strategy |
| Plan | `docs/plans/sprint-<NN>-<slug>.md` | Tasks, dependencies, steps and metrics shown on the board |

The CTO saves your original input in `docs/inputs/`. Architecture decision records (ADRs) in `docs/adr/` capture decisions that are hard to reverse. A new ADR supersedes an older decision. See the [document templates](skills/fabreak/documents.md).

**Sprint 0** establishes the stack, optional starter template, design system, architecture, first ADR and repository setup. For repositories using fabreak 0.14 or earlier, the router offers migration first.

Each subsequent sprint covers one PRD, from approval to acceptance. Once you approve the scope, new ideas go on the roadmap. A change that blocks the current sprint triggers replanning.

1. **Plan.** Review the PRD and designs, then approve the sprint TRD. The Product Manager breaks the work into tasks linked to stories, tests and security requirements.
2. **Build.** Confirm Git permissions. Engineers work in dependency order. QA's end-to-end task runs last.
3. **Review.** QA presents test and accessibility evidence. The CTO demonstrates each story for you to accept or reject.
4. **Retrospective.** Fold the sprint's changes into the architecture TRD, freeze the sprint TRD, update the roadmap and decide when to release.

## Design

For projects with screens, choose a design tool in Sprint 0. The brief records the choice and links to the design system.

| Tool | Best fit | Requirements |
|---|---|---|
| Claude Design | Default for review and comments in the browser | Design access in Claude |
| Figma | A team or client already works in Figma | Figma MCP server and edit access for writes |
| Pencil | Versioned `.pen` files in the repository | Pencil app running with the file open and its MCP server |
| Written design | Projects without a connected design tool | `docs/design-system.md` and the PRD |

The designer defines reusable tokens and components, then draws the sprint's flows and screens for PRD approval. During review, the designer compares screenshots with the approved artboards against WCAG 2.1 AA. QA checks keyboard navigation and runs automated accessibility tests. You can perform a screen reader pass during the demo.

## Plan board

In Claude Code, `/fabreak:board` opens a live, read-only board in the desktop preview pane. In a terminal, fabreak prints a local URL and a text summary. The server listens on `127.0.0.1` and stops with the session or the page's **Stop** button.

| Column | Evidence |
|---|---|
| Backlog | Work has yet to start. |
| In progress | A step has started, the worktree has local changes or the branch has new commits. |
| Review | A PR is open on GitHub. |
| Done | The plan steps are complete or GitHub reports a merged PR. |

The board combines the plan, its worktree copy and the engineer's private `fabreak-steps.md` file. Step markers are `[ ]` open, `[/]` in progress, `[x]` done and `[-]` skipped. GitHub PR status requires `gh`. On GitLab and Bitbucket the board uses steps and worktrees.

Press `/` to search, filter by column or open a card for dependencies, branch, worktree and PR. Cards show model tier, review rounds, blocking findings, lead time and work time. The header summarises the plan, including median times and tier mix.

**Shared task numbers.** The board matches branches by title or number. If two plans contain Task 2, a card can display the wrong branch or none. Handoff checks the exact plan path and task number. Use the work ID from `resume` to select the right item.

## Portfolio

`/fabreak:board --all` opens a read-only overview at `127.0.0.1:7900`. Each row shows one repository's plan, completed and running tasks, median lead time and blocking findings. Select a row to open its board.

`/fabreak:new` and `/fabreak:bootstrap` register projects in `~/.claude/fabreak/repos.md`. To include another repository, add its absolute path on a line starting with `- `.

```markdown
# Repositories

- /work/todo-api
- /work/invoicing-app
```

## Stack templates

fabreak ships without starter projects. To reuse your own repositories, add a table to `~/.claude/fabreak/templates.md`.

```markdown
| Stack | Repo | Fits |
|---|---|---|
| nextjs-postgres | https://git.example.com/me/nextjs-postgres-template | web app with accounts and a relational database |
```

Sprint 0 shortlists templates by stack and fit. It copies the selected template without Git history, keeps existing project files and records the template and commit in the brief.

After a release, fabreak updates `~/.claude/fabreak/stacks/<stack>.md` with reusable commands, folder structure, decisions and lessons. Use the same stack key as the template. Profiles stay outside the repository and exclude secrets, environment values, hosts and project identities.

## Troubleshooting

| Symptom | What to check |
|---|---|
| Codex cannot find `$fabreak` | Open a fresh session. Check the link with `readlink "$HOME/.agents/skills/fabreak"` and confirm the package contains `codex/fabreak/SKILL.md`. |
| Claude Code has no `/fabreak:resume` | Check that the loaded plugin includes `skills/resume/SKILL.md`. For an unpublished version, use the local checkout instructions above. |
| No checkpoint appears | Confirm both sessions use the same clone with `git rev-parse --path-format=absolute --git-common-dir`. Work started before checkpoint support or interrupted before dispatch may have only a branch, plan or progress file. |
| Several items appear | Choose the matching title and branch. Append its work ID to `resume` to select it directly. A linked backport waits for the original fix to finish recording. |
| The worktree changed or a writer is still active | Stop the previous workers and inspect `git worktree list` and `git status` in the task checkout. Preserve local edits. Resolve the mismatch before retrying. |
| A check, reviewer or host is unavailable | Restore access in the receiving client. fabreak pauses at the missing step and checks the actual request before continuing. |

## Limits

- Handoff covers dispatched tasks, fixes and changes in one local clone. Product interviews, planning drafts, spikes, sprint orchestration and releases stay in Claude Code.
- Scheduled triage uses the Claude desktop app while it is open. A scheduled run stops at the triage table until you choose what to start.
- Deployment, secrets, access changes and other steps that need a person come to you as a checklist. Enter credentials directly in the relevant tool.
- A repository can define verification and intake hooks in `CLAUDE.md`. Business development and hypothesis research are outside fabreak's scope.

## Layout

| Files | Responsibility |
|---|---|
| [agents/](agents/) | CTO and specialist roles shared by both clients |
| [skills/fabreak/SKILL.md](skills/fabreak/SKILL.md) · [skills/](skills/) | Claude Code router and command definitions |
| [codex/fabreak/SKILL.md](codex/fabreak/SKILL.md) | Codex commands and tool mapping |
| [handoff.md](skills/fabreak/handoff.md) · [handoff.py](scripts/handoff.py) | Shared handoff rules and local checkpoint storage |
| [board.md](skills/fabreak/board.md) · [loop.md](skills/fabreak/loop.md) | Dispatch, permissions, review and completion |
| [sprint.md](skills/fabreak/sprint.md) · [documents.md](skills/fabreak/documents.md) | Sprint workflow and document templates |
| [design.md](skills/fabreak/design.md) · [hosting.md](skills/fabreak/hosting.md) | Design workflow and Git hosting commands |
| [plan-board.py](scripts/plan-board.py) · [task-worktree.sh](scripts/task-worktree.sh) | Board server and task worktree detection |
| [tests/](tests/) | Fixtures, shell checks and Python tests |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for writing rules, dry runs and checks. Licensed under the [MIT License](LICENSE).
