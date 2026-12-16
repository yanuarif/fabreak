# fabreak

fabreak is a Claude Code plugin with a companion [Codex skill](#codex-and-manual-handoff). The plugin runs the Agentic Development Lifecycle (ADLC) with a team of agents: one command per entry (`/fabreak:new`, `/fabreak:fix`, `/fabreak:release`, and so on) and a router, `/fabreak`, that reads the state of a repository and picks the entry.

The session where you type a `/fabreak` command becomes the **CTO**, the orchestrator. It is the only agent that talks to you. It dispatches five specialists as subagents and holds the gates between them:

| Agent | Role |
|---|---|
| `fabreak:cto` | CTO / VP Engineering: interviews you, writes the brief, recommends the stack, picks the entry, dispatches, reviews, merges, keeps the plan |
| `fabreak:product-manager` | Product Manager: one PRD per sprint with user stories and acceptance criteria, the plan, replans, triage sorting, changelog, docs pages |
| `fabreak:ui-ux-designer` | UI/UX Designer: the design system, each sprint's flows and screens, design review of built screens, accessibility (WCAG 2.1 AA), in Claude Design, Figma or Pencil |
| `fabreak:fullstack-engineer` | Fullstack Engineer: the architecture TRD, one TRD per sprint and their architecture decisions; one task in its own git worktree, test first, verified, as a pull request |
| `fabreak:security-engineer` | Security Engineer: the threat model on each TRD draft, security review of every diff and the dependency audit |
| `fabreak:qa-engineer` | QA Engineer: test ideas on each PRD, test levels on each sprint TRD, the sprint's e2e task, evidence at the sprint review |

Each agent's instructions are in one readable file under `agents/`; fabreak depends on no other skill plugin. `claude --agent fabreak:cto` starts a session as the CTO directly.

fabreak is built for the Code tab of the Claude desktop app, where the plan board opens in the preview pane. In a plain terminal the board is printed as text instead.

![The ADLC as fabreak runs it](docs/adlc.svg)

How to read the chart: the router on top picks an entry. Lane A starts a new product (the brief, then Sprint 0), lane B takes over existing code or migrates an older fabreak repository, and lane C runs work without a plan (one task straight into the task loop, a spike, triage). Every product then runs sprints: planning, build with its task loop, review and retro, until a release. Each box's colour and label name the agent that does the step; dashed pink boxes are your approvals and decisions.

## Install

Tools on `PATH`: `git`; Python 3.9+ for the plan board and handoff (standard library only); `gh`, `glab` or nothing for GitHub, GitLab or Bitbucket, as hosting goes. Code review uses Claude Code's built-in `code-review` and `security-review` skills. A product with screens also needs `npx` (Node.js) for the engineers' screenshots and QA's accessibility check, and, when you pick them, the Figma or Pencil MCP server (Design, below); Claude Design needs nothing extra.

Then:

```bash
claude plugin marketplace add https://github.com/yanuarif/fabreak
claude plugin install fabreak@fabreak --scope user
```

Add one line to the `CLAUDE.md` of every repo that should use it:

```
Every development request starts with /fabreak
```

## Codex and manual handoff

Stop the previous session **and its workers** before switching. Open the same local clone in the other client, in the main checkout or any linked worktree. Run `/fabreak:resume` in Claude Code or `$fabreak resume` in Codex. Either accepts an optional work ID. For multiple items you choose one. With no checkpoint you get local recovery hints. No final export is needed.

### Install the Codex skill

From a trusted checkout of this fabreak release run the following on macOS or Linux. Keep the standalone package outside the Claude plugin directory so Codex discovers the plain name `fabreak`. The install creates a fresh package and keeps any existing skill in place.

```bash
(
  set -eu
  mkdir -p "$HOME/.local/share" "$HOME/.agents/skills"
  link="$HOME/.agents/skills/fabreak"
  if [ -e "$link" ] || [ -L "$link" ]; then
    echo "Existing fabreak skill. Check its location before updating."
    exit 1
  fi
  package=$(mktemp -d "$HOME/.local/share/fabreak.XXXXXXXX")
  cp -R codex agents skills scripts "$package/"
  ln -s "$package/codex/fabreak" "$link"
)
```

Open a fresh Codex session in the project. The supported requests are

```text
$fabreak task docs/plans/sprint-01-todo-api.md 2
$fabreak fix [--release] <bug report>
$fabreak change [refactor|upgrade|docs] <request>
$fabreak resume [work-id]
```

To remove it, verify `readlink "$HOME/.agents/skills/fabreak"` points to this installation. Remove that link with `unlink "$HOME/.agents/skills/fabreak"` and discard only its generated `fabreak.XXXXXXXX` package folder. To update, repeat installation from the updated checkout after removal. Uninstall the Claude plugin separately with `claude plugin uninstall fabreak@fabreak`.

### What carries over

From dispatch, both clients save short checkpoints under `fabreak/handoffs/` in the clone's private Git common directory. Use Git supporting `worktree list --porcelain -z` and `rev-parse --path-format=absolute`, Python 3.9+ and a local Unix filesystem with file locking. Checkpoints coordinate one writer per item. They cannot prevent another session from editing files. They carry no permissions or credentials. Each client needs its own tools, access, specialist dispatch and owner grants.

Plan tasks (including QA), fixes and changes can resume through review, merge and recording. Codex uses its available models and independent reviewers. Both resume commands and Codex task stop after the selected item, reporting eligible work or sprint review. Normal Claude sprint runs still dispatch automatically. Interviews, drafts, spikes and release orchestration stay in Claude. There is no automatic switching or cross-clone sync.

## Entries

`/fabreak` (the router, listed as `/fabreak:fabreak`) reads the repo state and picks an entry, asking one question when two fit. `/fabreak:<entry>` goes straight there; the request can follow it on the same line, as in `/fabreak:fix totals are off by one cent`.

| Entry | Enter when |
|---|---|
| `/fabreak:resume` | continue one interrupted item in this clone before ordinary routing |
| `/fabreak:new` | an empty or nearly empty repo; a product shaped from scratch |
| `/fabreak:feature` | the next sprint, or new behaviour, in a repo that has a brief; while a sprint runs, new behaviour becomes a roadmap row for a later sprint |
| `/fabreak:takeover` | first contact with code that has no brief |
| `/fabreak:migrate` | a repo laid out for fabreak 0.14 or earlier: moves its plans, specs and glossary to the brief, PRD and TRD layout, or splits one `docs/trd.md` into the architecture TRD and one TRD per sprint |
| `/fabreak:spike` | a feasibility question that needs throwaway code, time-boxed |
| `/fabreak:bootstrap` | a repo needs `CLAUDE.md`, pre-commit, branch protection, CI when wanted |
| `/fabreak:fix` | a bug report |
| `/fabreak:change` | one change without a plan: `refactor` (structure changes, behaviour stays), `upgrade` (a dependency, runtime or platform version jump) or `docs` (documentation only) |
| `/fabreak:release` | every plan task is Done and the default branch is green |
| `/fabreak:triage` | open issues, a red default branch or a repository's intake hook to sort into tasks |
| `/fabreak:board` | open the live, read-only plan board in the preview pane; `--all` opens the portfolio of every repository |

Flags: `/fabreak:new --grill` and `/fabreak:feature --grill` make the CTO challenge each Q&A answer before accepting it; `/fabreak:fix --release` lands the fix on the release branch first, then backports it.

## What it enforces

- Plan before code, except for `fix` and `change`.
- Only the CTO talks to you. A specialist that needs an answer returns its questions to the CTO, which asks you and continues the same agent with your words verbatim. A question stops the work, never a guess: an interview round (the brief's Q&A, a PRD approval with its screens, a TRD approval) is plain chat, a discrete choice uses the app's question tool.
- A change with screens is designed by the UI/UX Designer in the product's design tool, from its design system, and approved as part of the sprint's PRD; engineers build those screens against the design, and the designer reviews screenshots of what they built.
- One task = one engineer = one worktree = one PR or MR. Engineers branch as `task-<n>-<slug>`, at most three run at once, and a task waits until the tasks it depends on have merged.
- In Claude Code each agent runs on a model picked from its job (`skills/fabreak/board.md`, Tier). Judgment work (the PRD, the plan, screens, reviews, a task with a design choice left) runs on the CTO's own model; mechanical work (a task whose plan names every file and change, a small security review, the changelog, triage sorting) on Sonnet; a read-only lookup on Haiku. Writing a TRD, a threat model or the design system never runs below Opus, at high effort for the first two; a CTO below Opus asks you whether to switch before a brief, Sprint 0, `takeover` or `migrate`. A cheaper agent that finds the work too hard, or whose task fails its first fix round, is replaced by one on the CTO's model on the same branch, and the task's tier shows both, `sonnet→opus`.
- The engineer never reviews its own work. Every PR or MR gets an independent code review (Claude's built-in `code-review` or a separate Codex reviewer) (findings rated `important` are load-bearing), a spec check against the task text and the PRD and TRD ids it covers, the Security Engineer's review and dependency audit (critical and high are load-bearing), and for a task with screens the designer's review of its screenshots; a docs `change` gets the code review and the spec check only. Load-bearing findings go back to the task's engineer for a fix round; after two rounds the task goes to you.
- The CTO merges when you granted merge, CI is green (or, with no CI or a CI the host never started, the local evidence is in the PR body), the last review had no load-bearing finding and no human review requests changes. Otherwise it asks, naming the gate that does not hold. In Claude Code granting merge adds the host's merge command to the repository's `.claude/settings.local.json` allow list.
- A stack several engineers share (staging, a shared database, a device) is used under a lock in the repository's common git folder.
- Verification evidence is command output: the test runner's summary line and exit code, printed verbatim.
- Steps only a human can take (secrets, deploys, store consoles, branch protection, access) come to you as a checklist: each stage, its URL, what to click, the values and the decisions.
- The plan in git is the durable record, edited by the CTO only: tasks are ticked when their PR merges, each with a `Metrics:` line (lead, work, review rounds, load-bearing findings, tier); replans, archived spikes and wrong task splits are recorded there. The CTO pushes every such commit to the default branch at once (through a short PR when branch protection requires one), so engineers always branch from a default branch that holds the plan.

## Documents and sprints

You read three documents (the brief, the current PRD and its sprint TRD); everything else is for the agents or for reference.

| Document | Path | Written by | What it holds |
|---|---|---|---|
| Brief | `docs/brief.md` | CTO, from a Q&A with you | one per product, living: problem, users, goals, scope, constraints, stack, the sprint roadmap, the decision log and the Terms (the glossary) |
| PRD | `docs/prd/sprint-<NN>-<slug>.md` | Product Manager; flows and screens by the UI/UX Designer; test ideas by QA | one per sprint: user stories with acceptance criteria, flows and screens, scope, test ideas |
| Architecture TRD | `docs/trd/sprint-00-architecture.md` | Fullstack Engineer; security by the Security Engineer | written in Sprint 0, living: "The actual design" is the system design as it is today, the Decisions table, product-wide security controls, the list of sprint TRDs |
| Sprint TRD | `docs/trd/sprint-<NN>-<slug>.md` | Fullstack Engineer; security by the Security Engineer; testing strategy by QA | one per sprint, beside its PRD: what the sprint changes in the system, its doors and seams, new decisions, security and testing strategy; folded into the architecture TRD at the retro, then frozen |

ADRs (`docs/adr/`) are the reference behind the architecture TRD's Decisions table: one per one-way-door decision, never edited, superseded by a newer ADR. The plan (`docs/plans/sprint-<NN>-<slug>.md`) is the agents' task list, shown on the plan board. Your own words are saved verbatim in `docs/inputs/`. The templates are in `skills/fabreak/documents.md`.

A **sprint** is not a time box: it is one PRD, from its approval until you accept the increment, sized so you can review it in one sitting. Its scope locks when you approve the PRD: new behaviour you ask for during the sprint becomes a roadmap row for a later sprint, and only something that blocks the running sprint replans it. `skills/fabreak/sprint.md` runs it:

1. **Planning** — The Product Manager drafts the PRD's user stories, the UI/UX Designer adds the flows and screens when there are any, QA adds test ideas and the Security Engineer abuse cases; you approve. The Fullstack Engineer writes the sprint TRD (drivers, the boring default, one-way and two-way doors, seams); the Security Engineer threat-models it and QA assigns test levels; you approve. The Product Manager writes the plan, each task naming the story, test idea and security ids it covers.
2. **Build** — The permission round, then one Fullstack Engineer per task in its own worktree, up to three at once; each PR gets the code review, the spec check, the security review and, with screens, the design review before the CTO merges and ticks it. QA's e2e task comes last.
3. **Review** — QA brings e2e, exploratory and accessibility evidence; the CTO demos each story and you accept or reject it.
4. **Retro** — The sprint TRD is folded into the architecture TRD, the plan gets a retro note, the brief's roadmap moves on, and you decide whether to release now or with the next sprint.

A new product starts with the brief and **Sprint 0**: the CTO shortlists stacks with a scorecard and you pick one, a template is copied when you own one, a product with a UI picks its design tool and gets its design system, the Fullstack Engineer writes the architecture TRD with ADR `0001-stack`, and `bootstrap` sets up the repository. A repository from fabreak 0.14 or earlier runs `/fabreak:migrate` first; the router sends it there.

## Design

A product with a UI picks its design tool in Sprint 0, like its stack, and the brief's Stack section records it with a link to the design system:

| Tool | Pick it when | Needs |
|---|---|---|
| Claude Design (default) | no other reason applies: nothing to install, you review and comment in the browser | the Design type in your Claude account |
| Figma | the client or the team already works in Figma; easiest to hand over | the Figma MCP server and a paid Figma plan with edit access to the file |
| Pencil | the design should live in the repository as `.pen` files, versioned with the code | the Pencil app and its MCP server, for whoever opens the design too |

In Sprint 0 the designer builds the design system (tokens, base components and their states). In each sprint it writes the user flows and draws the screens from that system, at WCAG 2.1 AA. In review it compares the engineer's screenshots with the artboards: a missing screen or state, a different flow or a broken accessibility rule goes back to the engineer. QA checks each new screen by keyboard and with an automated accessibility check at the sprint review. A product without a tool can keep its design in words: `docs/design-system.md` and the PRD's What section.

## Plan board

`/fabreak:board`, or the router when a plan is open, starts `scripts/plan-board.py` and opens its page in the preview pane: a live, read-only kanban of `docs/plans/*.md` with four columns, Backlog, In progress, Review and Done.

- A task's column comes from three sources: its steps, the worktree on its branch (a commit past the default branch or an uncommitted change is In progress) and its PR (open is Review, merged is Done). PR state needs `gh` and a GitHub remote.
- Steps are read from the plan, from the plan's copy in the task's worktree, and from the progress file the engineer keeps in its worktree's private git folder, so a task in flight shows its steps as they happen. Markers: `- [ ]` open, `- [/]` in progress, `- [x]` done, `- [-]` skipped.
- A branch belongs to a task by its title or by its number (`task-3-editor`).
- Each card shows its metrics: model tier, review rounds, load-bearing findings, lead time (dispatch round to merge) and work time (first step to merge). They come from the plan's `Metrics:` line once the task is ticked, and live from the progress file before that. The header sums them for the plan: Done count, median lead and work, review rounds, load-bearing findings and tier mix.
- Changes reach the page over Server-Sent Events. A card opens its details: dependencies, branch, worktree, PR and the task's plan text. The page has search (`/`), column filters, keyboard navigation, a plan picker when there are several plans, and an activity log.
- The server listens on 127.0.0.1 only, on a port derived from the repository path, and writes nothing. It stops when the session that started it ends, or from the page's Stop button.

## Portfolio

`/fabreak:board --all` starts `scripts/plan-board.py --portfolio` and opens one page across your repositories in the preview pane, a row each: the plan its board would open, Done/total, running tasks (In progress or Review), median lead and load-bearing findings. A row opens that repository's board, served by the same process, with a link back.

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

  In Sprint 0, `/fabreak:new` puts the templates whose Stack and Fits match the product into its stack shortlist, copies the one you pick into the repository without its git history, keeping any file the repository already has, and writes the architecture TRD from there. The brief records the template and its commit in its `## Stack` section.
- `stacks/<stack>.md`, written by `/fabreak:release` after the tag: the stack's commands, folder structure, decisions with the alternatives they beat, and the gotchas from `CLAUDE.md`, merged with what earlier releases wrote. Stack facts only: no product, client or domain names, no secrets, hosts or environment values. The next `new` on the same stack reads it as input to the stack scorecard and the architecture TRD: defaults you can override, never copied code. `bootstrap` starts `CLAUDE.md` from its commands and gotchas.

A profile and a template with the same Stack key belong together.

## Layout

```
agents/<role>.md             one file per agent: the CTO and the five specialists
skills/fabreak/SKILL.md      the router: state detection, entry table, rules for every entry
skills/<entry>/SKILL.md      one skill per entry, the /fabreak:<entry> command; read by the router only when that entry is chosen
skills/fabreak/documents.md  templates: input, brief, PRD, architecture and sprint TRD, ADR, plan
skills/fabreak/sprint.md     the brief's Q&A, Sprint 0, and a sprint's planning, build, replan, review and retro
skills/fabreak/board.md      permission round, tier, dispatch, owner steps, ticking, plan board, CLI fallback
skills/fabreak/loop.md       one task: build, review, fix round, merge, tick
skills/fabreak/design.md     the design tool, the design system, a sprint's screens, design review
skills/fabreak/hosting.md    GitHub, GitLab, Bitbucket: PR or MR, CI status, merge, protection
skills/triage/SKILL.md       the /fabreak:triage entry: issues, red CI and the intake hook sorted into tasks; its log is docs/triage.md
skills/migrate/SKILL.md      the /fabreak:migrate entry: a repo from fabreak 0.14 or earlier moved to the current layout
skills/board/SKILL.md        the /fabreak:board command: starts the plan board, or with --all the portfolio, and opens it in the preview pane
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
- Design review reads screenshots the engineer takes; the designer does not click through the running app. A pass with a real screen reader is yours to do at the demo, when you want one.
- Figma writes need a paid Figma plan with edit access; Pencil needs its app running with the design file open. A tool added during a session may need `/mcp` or a new session before the agents can use it.
- On GitLab the CTO uses `glab`; on Bitbucket it uses the REST API or prints manual steps, and checks CI status itself.
- fabreak is for development work. Business development, hypothesis research and project-specific tooling are out of scope; a repo may name its own verification hook and intake hook in `CLAUDE.md`, and fabreak calls them when they exist.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under the [MIT License](LICENSE).
