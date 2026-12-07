# fabreak

fabreak is a Claude Code plugin that runs the Agentic Development Lifecycle (ADLC) with a team of agents: one command per entry (`/fabreak:new`, `/fabreak:fix`, `/fabreak:release`, and so on) and a router, `/fabreak`, that reads the state of a repository and picks the entry.

The session where you type a `/fabreak` command becomes the **CTO**, the orchestrator. It is the only agent that talks to you. It dispatches five specialists as subagents and holds the gates between them:

| Agent | Role |
|---|---|
| `fabreak:cto` | CTO / VP Engineering: interviews you, picks the entry, dispatches, reviews, merges, keeps the plan |
| `fabreak:product-manager` | Product Manager: spec, `CONTEXT.md`, ADRs, the plan, replans, triage sorting, changelog, closing note |
| `fabreak:ui-ux-designer` | UI/UX Designer: screens on a Claude Design canvas, one artboard per screen and state |
| `fabreak:fullstack-engineer` | Fullstack Engineer: one task in its own git worktree, test first, verified, as a pull request |
| `fabreak:security-engineer` | Security Engineer: security review of every diff and the dependency audit |
| `fabreak:qa-engineer` | QA Engineer: at handover, e2e scenarios with evidence and the client's UAT scripts |

Each agent's instructions are in one readable file under `agents/`; fabreak depends on no other skill plugin. `claude --agent fabreak:cto` starts a session as the CTO directly.

fabreak is built for the Code tab of the Claude desktop app, where the plan board opens in the preview pane. In a plain terminal the board is printed as text instead.

![The ADLC as fabreak runs it](docs/adlc.svg)

## Install

Tools on `PATH`: `git`; `python3` for the plan board (standard library only); `gh`, `glab` or nothing for GitHub, GitLab or Bitbucket, as hosting goes. Code review uses Claude Code's built-in `code-review` and `security-review` skills.

Then:

```bash
claude plugin marketplace add https://github.com/yanuarif/fabreak
claude plugin install fabreak@fabreak --scope user
```

Add one line to the `CLAUDE.md` of every repo that should use it:

```
Every development request starts with /fabreak
```

## Entries

`/fabreak` (the router, listed as `/fabreak:fabreak`) reads the repo state and picks an entry, asking one question when two fit. `/fabreak:<entry>` goes straight there; the request can follow it on the same line, as in `/fabreak:fix totals are off by one cent`.

| Entry | Enter when |
|---|---|
| `/fabreak:new` | an empty or nearly empty repo; a product shaped from scratch |
| `/fabreak:feature` | a change to a repo that has `CONTEXT.md` |
| `/fabreak:takeover` | first contact with code that has no domain model |
| `/fabreak:spike` | a feasibility question that needs throwaway code, time-boxed |
| `/fabreak:bootstrap` | a repo needs `CLAUDE.md`, pre-commit, branch protection, CI when wanted |
| `/fabreak:fix` | a bug report |
| `/fabreak:refactor` | structure changes, behaviour stays |
| `/fabreak:upgrade` | a dependency, runtime or platform version jump |
| `/fabreak:docs-only` | documentation changes only |
| `/fabreak:replan` | the spec changed while plan tasks remain |
| `/fabreak:release` | every plan task is Done and the default branch is green |
| `/fabreak:closing` | handover to a client: e2e evidence, the client's UAT sign-off, access |
| `/fabreak:triage` | open issues, a red default branch or a repository's intake hook to sort into tasks |
| `/fabreak:board` | open the live, read-only plan board in the preview pane |
| `/fabreak:portfolio` | open the live, read-only portfolio of every repository in the preview pane |

Flags: `/fabreak:feature --grill` makes the CTO challenge each discovery answer before accepting it; `/fabreak:fix --release` lands the fix on the release branch first, then backports it.

## What it enforces

- Plan before code, except for `fix`, `refactor`, `upgrade` and `docs-only`.
- Only the CTO talks to you. A specialist that needs an answer returns its questions to the CTO, which asks you and continues the same agent with your words verbatim. A question stops the work, never a guess: an interview round (discovery, spec approval, canvas approval) is plain chat, a discrete choice uses the app's question tool.
- A change with screens is designed on a Claude Design canvas by the UI/UX Designer and approved before its spec is written; engineers build those screens against the canvas.
- One task = one engineer = one worktree = one PR or MR. Engineers branch as `task-<n>-<slug>`, at most three run at once, and a task waits until the tasks it depends on have merged.
- Each engineer runs on a model tier picked from its task: a mechanical task on Sonnet, a task with a design choice left on the CTO's own.
- The engineer never reviews its own work. Every PR or MR gets the built-in `code-review` skill (findings rated `important` are load-bearing), a spec check against the task text, and the Security Engineer's review and dependency audit (critical and high are load-bearing); docs-only gets the code review alone. Load-bearing findings go back to the same engineer for a fix round; after two rounds the task goes to you.
- The CTO merges when you granted merge, CI is green (or, with no CI or a CI the host never started, the local evidence is in the PR body), the last review had no load-bearing finding and no human review requests changes. Otherwise it asks, naming the gate that does not hold. Granting merge adds the host's merge command to the repository's `.claude/settings.local.json` allow list.
- A stack several engineers share (staging, a shared database, a device) is used under a lock in the repository's common git folder.
- Verification evidence is command output: the test runner's summary line and exit code, printed verbatim.
- Steps only a human can take (secrets, deploys, store consoles, branch protection, access) come to you as a checklist: each stage, its URL, what to click, the values and the decisions.
- The plan in git is the durable record, edited by the CTO only: tasks are ticked when their PR merges, each with a `Metrics:` line (lead, work, review rounds, load-bearing findings, tier); replans, archived spikes and wrong task splits are recorded there. The CTO pushes every such commit to the default branch at once (through a short PR when branch protection requires one), so engineers always branch from a default branch that holds the plan.

## How a plan runs

1. The CTO interviews you until no decision is open; the Product Manager writes the spec and the plan, the UI/UX Designer the canvas when there are screens; you approve; the CTO commits.
2. Permission round: one question settles the git permissions the engineers get (commit; push and open the PR or MR) and whether the CTO may merge when the gates hold.
3. The CTO dispatches one Fullstack Engineer per task whose dependencies are merged, each in the background in its own worktree, up to three at once.
4. Each engineer builds its task test first, verifies, and opens the PR or MR. The CTO runs the code review and the spec check, the Security Engineer reviews the same diff, and findings go back for a fix round.
5. When the gates hold, the CTO merges, ticks the task in the plan with its metrics, and dispatches the tasks that were waiting on it.

## Plan board

`/fabreak:board`, or the router when a plan is open, starts `scripts/plan-board.py` and opens its page in the preview pane: a live, read-only kanban of `docs/superpowers/plans/*.md` (the folder keeps its name so existing repositories still work) with four columns, Backlog, In progress, Review and Done.

- A task's column comes from three sources: its steps, the worktree on its branch (a commit past the default branch or an uncommitted change is In progress) and its PR (open is Review, merged is Done). PR state needs `gh` and a GitHub remote.
- Steps are read from the plan, from the plan's copy in the task's worktree, and from the progress file the engineer keeps in its worktree's private git folder, so a task in flight shows its steps as they happen. Markers: `- [ ]` open, `- [/]` in progress, `- [x]` done, `- [-]` skipped.
- A branch belongs to a task by its title or by its number (`task-3-editor`).
- Each card shows its metrics: model tier, review rounds, load-bearing findings, lead time (dispatch round to merge) and work time (first step to merge). They come from the plan's `Metrics:` line once the task is ticked, and live from the progress file before that. The header sums them for the plan: Done count, median lead and work, review rounds, load-bearing findings and tier mix.
- Changes reach the page over Server-Sent Events. A card opens its details: dependencies, branch, worktree, PR and the task's plan text. The page has search (`/`), column filters, keyboard navigation, a plan picker when there are several plans, and an activity log.
- The server listens on 127.0.0.1 only, on a port derived from the repository path, and writes nothing. It stops when the session that started it ends, or from the page's Stop button.

## Portfolio

`/fabreak:portfolio` starts `scripts/plan-board.py --portfolio` and opens one page across your repositories in the preview pane, a row each: the plan its board would open, Done/total, running tasks (In progress or Review), median lead and load-bearing findings. A row opens that repository's board, served by the same process, with a link back.

The list is `~/.claude/fabreak/repos.md`, one `- /path/to/repo` line per repository; other lines are ignored.

```markdown
# Repositories

- /work/todo-api
- /work/invoicing-app
```

`/fabreak:bootstrap` and `/fabreak:new` add the repository they set up. A repository set up before 0.9.0 gets its line from you, or from running `/fabreak:bootstrap` again, which fills only what is missing. The server listens on 127.0.0.1:7900, polls each repository more slowly than a board does (plans every 2 s, git every 10 s, PRs every minute), writes nothing, and stops with the session that started it or from the page's Stop button.

## Stack templates

Two files in your own folder, `~/.claude/fabreak/`, carry what one product teaches the next. fabreak ships no templates; both files stay out of every repository, as `repos.md` does.

- `templates.md`, written by you: one table row per template repo you own.

  ```markdown
  | Stack | Repo | Fits |
  |---|---|---|
  | nextjs-postgres | https://git.example.com/me/nextjs-postgres-template | web app with accounts and a relational database |
  ```

  After discovery, `/fabreak:new` offers the templates whose Stack and Fits match the product (up to three, plus "Start empty"), copies the one you pick into the repository without its git history, keeping any file the repository already has, and proposes approaches from there. The spec records the template and its commit in a `## Stack` section.
- `stacks/<stack>.md`, written by `/fabreak:release` after the tag: the stack's commands, folder structure, decisions with the alternatives they beat, and the gotchas from `CLAUDE.md`, merged with what earlier releases wrote. Stack facts only: no product, client or domain names, no secrets, hosts or environment values. The next `new` on the same stack reads it as input to the approaches: defaults you can override, never copied code. `bootstrap` starts `CLAUDE.md` from its commands and gotchas.

A profile and a template with the same Stack key belong together.

## Layout

```
agents/<role>.md             one file per agent: the CTO and the five specialists
skills/fabreak/SKILL.md      the router: state detection, entry table, rules for every entry
skills/<entry>/SKILL.md      one skill per entry, the /fabreak:<entry> command; read by the router only when that entry is chosen
skills/fabreak/board.md      permission round, tier, dispatch, owner steps, ticking, plan board, CLI fallback
skills/fabreak/loop.md       one task: build, review, fix round, merge, tick
skills/fabreak/design.md     the design step: the designer's canvas, approved before the spec
skills/fabreak/hosting.md    GitHub, GitLab, Bitbucket: PR or MR, CI status, merge, protection
skills/triage/SKILL.md       the /fabreak:triage entry: issues, red CI and the intake hook sorted into tasks; its log is docs/superpowers/triage.md
skills/board/SKILL.md        the /fabreak:board command: starts the plan board and opens it in the preview pane
skills/portfolio/SKILL.md    the /fabreak:portfolio command: starts the portfolio and opens it in the preview pane
scripts/plan-board.py        the plan board server: plan ticks, metrics, worktrees and PRs pushed live to one read-only page, 127.0.0.1; --portfolio serves a row per repository
tests/                       fixtures for dry runs, shell tests, plan board unit tests
scripts/task-worktree.sh     router state check 4: is this checkout a task worktree
```

## Limits

- Specialists are subagents, so they never ask you anything directly and do not appear as sessions in the sidebar: a task's state is in the plan, on the plan board and in the CTO's messages. The board is read-only; in the terminal CLI, fabreak prints it as text from the plan and `git worktree list`.
- Engineers run in the background of the CTO's session: closing that session stops them. Their branches stay, and the next dispatch continues a task on its existing branch.
- The plan board and the portfolio read PR state from GitHub only; on GitLab and Bitbucket their columns and counts come from steps and worktrees.
- Scheduled triage needs the desktop app: `bootstrap` offers a weekday `/fabreak:triage` as one of the app's scheduled tasks, which runs while the app is open. A scheduled run stops at the triage table; work starts only on your answer. Without the app, triage is run by hand.
- CI is optional. `bootstrap` asks whether to write a CI workflow; without CI, the local suite run's summary lines and exit codes stand in for CI green and go in the PR or MR body.
- On GitLab the CTO uses `glab`; on Bitbucket it uses the REST API or prints manual steps, and checks CI status itself.
- fabreak is for development work. Business development, hypothesis research and project-specific tooling are out of scope; a repo may name its own verification hook and intake hook in `CLAUDE.md`, and fabreak calls them when they exist.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under the [MIT License](LICENSE).
