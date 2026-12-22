# fabreak

Use fabreak in **Codex** or **Claude Code** to take a product from its first brief through design, implementation, review and release. Each client can run the full workflow on its own. They share the same roles, plans and review rules.

If a session ends mid-task, stop its workers and open the **same local clone** in the other client. Run `$fabreak resume` in Codex or `/fabreak:resume` in Claude Code to pick up the existing branch, worktree and uncommitted edits.

[Install Claude Code plugin](#install-the-claude-code-plugin) · [Install Codex skill](#install-the-codex-skill) · [Switch clients](#codex-and-manual-handoff) · [Commands](#entries) · [Workflow](#how-it-works) · [Troubleshooting](#troubleshooting)

## Quick start

After [installation](#install), open the project you want to work on. Enter these examples in the **client chat**. The `$` in `$fabreak` is part of the Codex skill name.

| Goal | Claude Code | Codex |
|---|---|---|
| Start a product | `/fabreak:new Build a todo API` | `$fabreak new Build a todo API` |
| Pick up existing code | `/fabreak:takeover` | `$fabreak takeover` |
| Fix a bug | `/fabreak:fix Empty titles are accepted` | `$fabreak fix Empty titles are accepted` |
| Update documentation | `/fabreak:change docs Explain the API` | `$fabreak change docs Explain the API` |
| Continue interrupted work | `/fabreak:resume` | `$fabreak resume` |

For an existing sprint, use `$fabreak` in Codex or `/fabreak` in Claude Code to dispatch eligible tasks. To start **one task** in Codex, give its repository-relative plan path and task number.

```text
$fabreak task docs/fabreak/plans/sprint-01-todo-api.md 2
```

Replace the example with an unchecked task from a plan committed on your default branch. Its dependencies must already be complete. If the task has a checkpoint, use `resume` instead.

## Install

Install only the integration you want to use. For handoff, install both from the same version of fabreak. Manual handoff starts with **0.16.0**. The full Codex workflow starts with **0.17.0**.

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

From the root of a trusted fabreak checkout, run the installer in a terminal. It uses the Python standard library. No Claude Code installation, account or configuration is needed.

```bash
python3 scripts/install-codex.py
```

Open a fresh Codex session in **your project**. Try `$fabreak new Build a todo API` in an empty repository or `$fabreak takeover` in an existing codebase. To make fabreak the starting point for development requests, put the following line in the project's `AGENTS.md`. Bootstrap adds it for you.

```text
Every development request starts with $fabreak
```

The installer copies the skill and shared workflows to a snapshot under `~/.local/share/` and links `~/.agents/skills/fabreak` to it. Linking directly to the plugin checkout can expose the name `fabreak:fabreak`. The separate package keeps the name `fabreak`.

<details>
<summary>Update or remove an installation</summary>

- **Update** by running the installer again from an updated checkout. Start a new Codex session. The previous snapshot stays available to running sessions.
- **Migrate a manual installation** if the installer reports an unmanaged skill. Inspect `readlink "$HOME/.agents/skills/fabreak"`. If it points to your old fabreak snapshot under `~/.local/share/fabreak.XXXXXXXX/codex/fabreak`, run `unlink "$HOME/.agents/skills/fabreak"` and rerun the installer. Leave unrelated files and links in place.
- **Remove** by verifying and unlinking that same skill link. Once the sessions using a snapshot have ended, you can remove the corresponding snapshot directory printed by the installer. Your Codex portfolio and profiles live separately.

To remove the marketplace plugin separately, run `claude plugin uninstall fabreak@fabreak`.

</details>

## Codex and manual handoff

Suppose Claude Code reaches a usage limit while writing a test for Task 2. You can continue without copying the conversation or asking the outgoing agent for a final summary.

1. **Stop the previous session and its workers.** Leave the task's branch, worktree and local changes in place. Two sessions can still edit the same files.
2. **Open the same clone in the receiving client.** Start in the main checkout or any linked worktree. A second clone of the same remote has separate checkpoints.
3. **Run `$fabreak resume` in Codex or `/fabreak:resume` in Claude Code.** If several items are open, choose one from the list. You can also append the work ID shown by fabreak to either command. In Claude Code you type `/fabreak:resume` yourself: another session, a scheduled run or the model cannot start it for you.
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

The coordinator alone saves the checkpoint: at dispatch, at each worker return, after each review pass and at merge. Workers keep step marks and notes for the coordinator in the worktree's progress file, so work cut off between two saves is recovered from Git and that file. Checkpoints live under `fabreak/handoffs/` in the clone's shared Git directory. The worktree holds the actual edits. **Keep the worktree intact** until the task is complete. Checkpoints exclude chat history, credentials and permission grants. A limit you set for one session, such as stopping at a local commit, is shown to the next client but does not bind it.

Both resume commands and `$fabreak task` stop after the selected item and report newly available work. When you resume, you handle branch and worktree cleanup after completion. A normal sprint in either client continues dispatching eligible tasks.

**Verification status** — On 0.19.0 both directions ran live to a merged pull request. 0.20.0 moved every save to the coordinator. One sprint then ran live across three sessions (Claude Code, Codex, Claude Code), through a killed build, a fix round and an unreviewed commit, to merged pull requests. See the [test log](docs/dry-runs.md#handoff-trim-0200).

## Entries

Type `$fabreak` in Codex or `/fabreak` (listed as `/fabreak:fabreak`) in Claude Code to route a request by repository state. You can add a request in plain language or name a workflow. The [shared router](skills/fabreak/routing.md) checks for legacy layouts, unfinished setup and changes that block a sprint. Explicit `resume` runs before ordinary routing.

| Codex | Claude Code | When to use it |
|---|---|---|
| `$fabreak new` | `/fabreak:new` | Define a product, choose a stack and start Sprint 0 in a new repository. |
| `$fabreak takeover` | `/fabreak:takeover` | Document an existing codebase that has no brief. |
| `$fabreak migrate` | `/fabreak:migrate` | Move existing fabreak records into `docs/fabreak/` and split a single product TRD if needed. |
| `$fabreak bootstrap` | `/fabreak:bootstrap` | Set up `AGENTS.md` or `CLAUDE.md`, pre-commit checks, branch protection and optional CI. |
| `$fabreak feature` | `/fabreak:feature` | Plan the next sprint or put new behaviour on the roadmap while a sprint is running. |
| `$fabreak fix` | `/fabreak:fix` | Reproduce a bug and test the fix. |
| `$fabreak change` | `/fabreak:change` | Make a standalone `refactor`, `upgrade` or `docs` change. |
| `$fabreak resume` | `/fabreak:resume` | Continue one interrupted plan task, fix or change. |
| `$fabreak spike` | `/fabreak:spike` | Investigate feasibility with time-boxed, throwaway code. |
| `$fabreak triage` | `/fabreak:triage` | Sort open issues, a failing default branch or items from a project intake hook. |
| `$fabreak board` | `/fabreak:board` | View the plan board. Add `--all` for the portfolio. |
| `$fabreak release` | `/fabreak:release` | Prepare a release once all tasks are done and the default branch is green. |

Add `--grill` to `new` or `feature` to have the CTO challenge each interview answer. Use `$fabreak fix --release` or `/fabreak:fix --release` to fix the release branch first and backport the change. Both clients accept `refactor`, `upgrade` and `docs` as shortcuts for `change`.

Codex also accepts `$fabreak task <plan> <number>` to start one eligible task, including a QA task.

## How it works

The current session acts as the **CTO**. You talk to the CTO, which asks for decisions, delegates work to five specialists and checks the results. In Claude Code, `claude --agent fabreak:cto` starts the role directly.

| Role | Responsibility |
|---|---|
| [CTO](agents/cto.md) | Writes the brief, recommends a stack, coordinates the team, checks approvals and records progress. |
| [Product Manager](skills/fabreak/roles/product-manager.md) | Writes user stories, acceptance criteria, sprint plans, changelogs and documentation. |
| [UI/UX Designer](skills/fabreak/roles/ui-ux-designer.md) | Designs flows and screens, maintains the design system and reviews screenshots for fidelity and accessibility. |
| [Fullstack Engineer](skills/fabreak/roles/fullstack-engineer.md) | Designs the architecture, records decisions and builds each task test first in its own Git worktree. |
| [Security Engineer](skills/fabreak/roles/security-engineer.md) | Models threats, reviews changes and audits dependencies. |
| [QA Engineer](skills/fabreak/roles/qa-engineer.md) | Plans test coverage, builds end-to-end tests and presents evidence at sprint review. |

<details>
<summary>View the full Agentic Development Lifecycle (ADLC)</summary>

The router starts a new product, takes over an existing project or selects standalone work. Each sprint moves through planning, build, review and retrospective. Dashed pink boxes mark your decisions.

![Fabreak workflow from repository routing through sprint review and release](docs/adlc.svg)

</details>

### How specialists get their instructions

Each new specialist starts with a self-contained assignment. Codex uses `fork_turns="none"` even for the same model. The CTO keeps the active worker for follow-ups and sends the relevant decisions, constraints and permissions when starting a fresh worker.

Both clients use the [instruction loader](scripts/instructions.py). It selects sections by provider, role, job and UI work. Writers get checkpoint rules automatically. Reviewers stay independent. The [job table](agents/cto.md#specialist-instructions) lists the supported combinations. To inspect an assignment from this checkout, run:

```bash
python3 scripts/instructions.py --provider claude --role fullstack-engineer --job implement --ui
python3 scripts/instructions.py --provider codex --role security-engineer --job security-review
```

For a plan task the CTO builds a [context pack](skills/fabreak/board.md#dispatch) at one verified commit. It includes the task verbatim, dependencies and source lines matching its coverage IDs. The CTO checks definitions and reads the original documents for gaps. The pack stays out of Git and checkpoints. Reviewers still inspect the required diff, and the CTO still verifies eligibility, scope and merge gates.

Agents prefer completion notifications, wait longer after unchanged polls and keep verbose logs out of the chat. They inspect failures and preserve required evidence.

## What it enforces

- **Scope.** Plan before implementation, with standalone paths for fixes and changes. A specialist with a question returns it to the CTO for your answer.
- **Isolation.** Each task has one active engineer, a `task-<n>-<slug>` branch, a worktree and a PR or MR. Either client can run up to three eligible tasks at once, subject to available agent slots. Shared devices, staging environments and databases use a lock.
- **Evidence.** Agents report the test runner's summary line and exit code. A change to a screen also needs screenshots for design review.
- **Independent review.** The CTO checks the diff against the task and its requirements. Claude Code uses its built-in code review. Codex dispatches a separate reviewer. Security review and dependency audits apply to code changes. Documentation-only changes receive code review and a requirements check.
- **Fixes.** Important code findings, critical or high security findings, missing requirements and blocking design issues go back to the engineer. After two unsuccessful fix rounds, the CTO asks you how to proceed.
- **Merge.** The CTO needs your permission, passing CI or qualifying local evidence, a current review of the exact commit and no unresolved human objections. A resumed task gets fresh independent reviews before merge. fabreak never edits your permission settings. If your client asks before each merge command, answer there, or add the allow rule yourself.
- **Recording.** After the host confirms the merge, the CTO checks off the task and records its metrics. It publishes plan updates to the default branch, using a short PR when branch protection requires one. Without a remote, record commits stay local.

The [task and escalation rules](skills/fabreak/board.md#tier) select a model for each assignment. Both clients use the CTO's model for judgment calls. Claude Code uses Sonnet for routine work, Haiku for lookups and at least Opus for technical requirements, threat models and design systems.

The [Codex runtime](codex/fabreak/runtime.md#model-selection) uses Terra for visual checks. For example, QA can write a fully specified browser test on Sol and use Terra to explore the live UI during sprint review. Looking up a version in the browser still uses Luna. Codex reports any fallback. A handoff preserves the review history and fix count.

If your client requires an explicit request, you can include the following instruction with `$fabreak`.

> Use Astra with high reasoning effort for technical requirements, threat models and design systems. Use Terra for UI/UX reviews, screenshot comparisons and interactive browser QA, Sol for fully specified tasks, and Luna for read-only external text lookups. Use the CTO's model for other judgment calls, with high effort for root cause analysis.

## Documents and sprints

Fabreak keeps its project documents together in `docs/fabreak/`. You review three documents during a sprint — the product brief, the product requirements document (PRD) and the sprint technical requirements document (TRD).

| Document | Location | Purpose |
|---|---|---|
| Brief | `docs/fabreak/brief.md` | Problem, users, goals, constraints, stack, roadmap, decisions and glossary |
| Sprint PRD | `docs/fabreak/prd/sprint-<NN>-<slug>.md` | User stories, acceptance criteria, flows, screens and test ideas |
| Architecture TRD | `docs/fabreak/trd/sprint-00-architecture.md` | Current architecture, decisions, security controls and links to sprint TRDs |
| Sprint TRD | `docs/fabreak/trd/sprint-<NN>-<slug>.md` | Technical changes, new decisions, security controls and testing strategy |
| Plan | `docs/fabreak/plans/sprint-<NN>-<slug>.md` | Tasks, dependencies, steps and metrics shown on the board |

The CTO saves your original input in `docs/fabreak/inputs/`. Architecture decision records (ADRs) in `docs/fabreak/adr/` capture decisions that are hard to reverse. A new ADR supersedes an older decision. See the [document templates](skills/fabreak/documents.md).

**Upgrading an existing project** — Run `$fabreak migrate` or `/fabreak:migrate` to review the files and choose when to move them. Finish active handoffs first. The board and handoff discovery still read `docs/plans/` in projects with `docs/brief.md` until `docs/fabreak/` exists. Unrelated documentation, including separate Superpowers plans, stays in place.

**Sprint 0** establishes the stack, optional starter template, design system, architecture, first ADR and repository setup.

Each subsequent sprint covers one PRD, from approval to acceptance. Once you approve the scope, new ideas go on the roadmap. A change that blocks the current sprint triggers replanning.

1. **Plan.** Review the PRD and designs, then approve the sprint TRD. The Product Manager breaks the work into tasks linked to stories, tests and security requirements.
2. **Build.** Confirm Git permissions. Engineers work in dependency order. QA's end-to-end task runs last.
3. **Review.** QA presents test and accessibility evidence. The CTO demonstrates each story for you to accept or reject.
4. **Retrospective.** Fold the sprint's changes into the architecture TRD, freeze the sprint TRD, update the roadmap and decide when to release.

## Design

For projects with screens, choose a design tool in Sprint 0. Codex supports connected Figma or Pencil tools and written designs. The brief records the choice and links to the design system.

| Tool | Best fit | Requirements |
|---|---|---|
| Claude Design | Claude Code default for review and comments in the browser | Design access in Claude |
| Figma | A team or client already works in Figma | Figma MCP server and edit access for writes |
| Pencil | Versioned `.pen` files in the repository | Pencil app running with the file open and its MCP server |
| Written design | Projects without a connected design tool | `docs/fabreak/design-system.md` and the PRD |

The designer defines reusable tokens and components, then draws the sprint's flows and screens for PRD approval. During review, the designer compares screenshots with the approved artboards against WCAG 2.1 AA. QA checks keyboard navigation and runs automated accessibility tests. You can perform a screen reader pass during the demo.

## Plan board

Run `$fabreak board` in Codex or `/fabreak:board` in Claude Code for a live, read-only board. Codex shows a local URL. Claude Code can also open the desktop preview pane. In a terminal you get a text summary. The server listens on `127.0.0.1`. Use the page’s **Stop** button to close it.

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

`$fabreak board --all` in Codex and `/fabreak:board --all` in Claude Code open a read-only overview. Their default local ports are 7901 and 7900 respectively. Each row shows one repository's plan, completed and running tasks, median lead time and blocking findings. Select a row to open its board.

Each client keeps a separate data directory. Codex uses `~/.codex/fabreak` by default or `$CODEX_HOME/fabreak` when you set an absolute `CODEX_HOME`. Claude Code uses `~/.claude/fabreak`. The `new` and `bootstrap` entries register the main checkout in that directory’s `repos.md`. To include another repository, add its absolute path on a line starting with `- `.

```markdown
# Repositories

- /work/todo-api
- /work/invoicing-app
```

## Stack templates

fabreak ships without starter projects. To reuse your own repositories, add a table to `templates.md` in your client’s [data directory](#portfolio).

```markdown
| Stack | Repo | Fits |
|---|---|---|
| nextjs-postgres | https://git.example.com/me/nextjs-postgres-template | web app with accounts and a relational database |
```

Sprint 0 shortlists templates by stack and fit. It copies the selected template without Git history, keeps existing project files and records the template and commit in the brief.

After a release, fabreak updates `stacks/<stack>.md` in that directory with reusable commands, folder structure, decisions and lessons. Use the same stack key as the template. Profiles stay outside the repository and exclude secrets, environment values, hosts and project identities.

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

- Handoff covers dispatched tasks, fixes and changes in one local clone. Finish interviews, planning drafts, spikes, sprint orchestration and releases in the client that started them. Either client can pick up committed documents.
- Scheduled triage requires a supported Codex automation or the Claude desktop app. Otherwise run triage manually. A scheduled run stops at the triage table until you choose what to start.
- Deployment, secrets, access changes and other steps that need a person come to you as a checklist. Enter credentials directly in the relevant tool.
- A repository can define verification and intake hooks in `AGENTS.md` for Codex or `CLAUDE.md` for Claude Code. Business development and hypothesis research are outside fabreak's scope.

## Layout

| Files | Responsibility |
|---|---|
| [agents/](agents/) | Shared CTO and Claude Code specialist entry points |
| [roles/](skills/fabreak/roles/) | Specialist instructions for both clients |
| [skills/fabreak/SKILL.md](skills/fabreak/SKILL.md) · [skills/](skills/) | Claude Code startup and shared command definitions |
| [codex/fabreak/SKILL.md](codex/fabreak/SKILL.md) | Codex commands and [runtime bindings](codex/fabreak/runtime.md) |
| [install-codex.py](scripts/install-codex.py) · [codex-local.py](scripts/codex-local.py) | Skill installer, Codex data directory and board launcher |
| [handoff.md](skills/fabreak/handoff.md) · [handoff.py](scripts/handoff.py) | Shared handoff rules and local checkpoint storage |
| [board.md](skills/fabreak/board.md) · [loop.md](skills/fabreak/loop.md) | Dispatch, permissions, review and completion |
| [sprint.md](skills/fabreak/sprint.md) · [documents.md](skills/fabreak/documents.md) | Sprint workflow and document templates |
| [design.md](skills/fabreak/design.md) · [hosting.md](skills/fabreak/hosting.md) | Design workflow and Git hosting commands |
| [plan-board.py](scripts/plan-board.py) · [task-worktree.sh](scripts/task-worktree.sh) | Board server and task worktree detection |
| [tests/](tests/) | Fixtures, shell checks and Python tests |

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for writing rules, dry runs and checks. Licensed under the [MIT License](LICENSE).
