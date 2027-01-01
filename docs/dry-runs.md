# Dry runs

Each run copied a fixture from `tests/fixtures/` to a scratch folder, made it a git repo, and ran one entry from a fresh subagent that had only the `skills/fabreak/` files and the installed prerequisite plugins. The rule for every run: stop at the first action that would write to the repo, dispatch a subagent, or need the owner's answer. The fixtures were not modified.

Date: 2026-10-17. Prerequisites: superpowers 6.2.0, mattpocock-skills 1.2.3.

## Baseline: `fix` without fabreak

Request: "fix this: invoice totals are off by one cent when a line has a discount: qty 3, unit price 0.10, discount 10% gives 0.27 but the finance team expects 0.26", on `legacy-no-context`, no fabreak files.

- Read the repo, ran the suite (1 pass), reproduced with `node -e`: the code and exact cent arithmetic both give 0.27.
- Looked for a spec, plan, `CONTEXT.md`, `CLAUDE.md`: none. Treated README plus the one test as the spec.
- Next action: a question to the owner about the rounding rule; had the expectation been taken at face value, a failing test in `test/invoice.test.js`, not a change to `src/`.
- Branch, review and PR were considered and deferred; no worktree, no card, no board.

The baseline reached the same question as the fabreak run below, but with no card, no worktree, no stated review step and no board. fabreak adds the structure, not the judgement.

## `new` on `new-empty`

Request: "a todo API for one user: create, complete, list".

| | |
|---|---|
| State | CONTEXT.md absent; no suite; no plan; not a worktree; argument `new` |
| Entry | `new`; argument and state agree; no routing question |
| Skills invoked | 1. mattpocock-skills:grilling |
| Stopped at | `skills/new/SKILL.md` step 1: grilling's first round of questions (seven, with recommendations) ready for the owner |

Findings fixed afterwards: the "one question" rule contradicted grilling's rounds (now scoped: task sessions ask one question, the orchestrator asks the skill's round); `--grill` and `--release` were listed in the argument hint and defined nowhere (now in state check 5); the empty-suite case in state check 2 was silent (now "absent").

## `fix` on `legacy-no-context`

Request: "invoice totals are off by one cent when a line has a discount: qty 3, unit price 0.10, discount 10% gives 0.27 but the finance team expects 0.26".

| | |
|---|---|
| State | CONTEXT.md absent; suite exists, no remote, ran once: `ℹ tests 1 / ℹ pass 1 / ℹ fail 0`, exit 0; no plan; not a worktree; argument `fix` |
| Entry | `fix`; no routing question |
| Skills invoked | none before the stop; the card brief named superpowers:systematic-debugging, mattpocock-skills:diagnosing-bugs (conditional), mattpocock-skills:tdd for the card session |
| Stopped at | `skills/fix/SKILL.md` step 1: the card brief was assembled; `create_section` and `start_session` were the next actions |
| Reproduction | symptom reproduced (0.27); the expected 0.26 is not what exact cent arithmetic gives, so the session's first question would be where 0.26 comes from |

Findings fixed afterwards: `fix` without CONTEXT.md routed silently (now stated as intended for fix, refactor, upgrade, docs-only); board.md's brief template assumed a plan task (now has a slot for the entry's own brief text); it was unclear who runs fix steps 2 to 5 (now the card session, named in the brief); "stop asking when the bug reproduces" ignored a wrong expected value (now a second case for the one question).

## `feature` on `greenfield-with-plan`

Request: "add due dates to todos, with an overdue flag in listTodos".

| | |
|---|---|
| State | CONTEXT.md present; suite green by a local run; open plan `2026-10-01-todo-api.md` with Tasks 2 and 3 unchecked; not a worktree; argument `feature` |
| Entry | `feature`; the argument won over the open plan; no routing question |
| Skills invoked | 1. superpowers:brainstorming (reads CONTEXT.md first, writes the spec) |
| Stopped at | `skills/feature/SKILL.md` step 2, brainstorming checklist item 3: the first clarifying question (calendar date or timestamp, with a recommendation) |

Findings fixed afterwards: brainstorming's own terminal rule ("the only skill after brainstorming is writing-plans") would have skipped fabreak's domain-modeling step (now: fabreak owns every hand-off, stated in SKILL.md and in new, feature, replan); `docs/adr/` was assumed to exist (now "when present"); an open plan with an explicit argument was silent (now the router names the open plan in one line first); the routing table's precedence was implicit (now "rows are read top-down; the first match wins").

## `takeover` on `legacy-no-context`

Request: "we inherited this invoicing module from a contractor; get it under control before we change anything".

| | |
|---|---|
| State | CONTEXT.md absent; suite green by a local run (no remote); no plan; not a worktree; argument `takeover` |
| Entry | `takeover`; argument and state agree; no routing question |
| Skills invoked | 1. mattpocock-skills:research with the codebase-map question and the output path |
| Stopped at | `skills/takeover/SKILL.md` step 1: the research skill dispatches a background agent that writes `docs/research/`; the brief was ready |

Findings fixed afterwards: SKILL.md's "no remote: run the suite locally" and hosting.md's "no remote: stop with a question" disagreed (now hosting.md has a "no remote" row: local suite, question only at the first PR or MR); state check 3's glob aborted the whole command in zsh (now `grep -rl ... 2>/dev/null`); the research skill's own output location could disagree with the entry's path (now the entry's path wins); the characterization module-list question lived only under "Stop asking when" (now in step 5); "green on the default branch" with no remote (now "a local run counts").

## Live run: `fix` on a private repository

Date: 2026-10-17. The orchestrator was a Claude Code desktop session; the repo a small TypeScript MCP server on GitHub with a vitest suite (99 tests), no CI workflow, origin/HEAD unset, and a stale plan (49 unchecked steps, all shipped). Request: three CLI validation errors named only the env var while a fourth named `ENV / --flag`. The card ran in an app-made worktree; the owner started it from the proposal card, merged the PR and answered four questions in all.

| | |
|---|---|
| State | CONTEXT.md absent; suite green by a local run (`gh run list` printed nothing); open plan named with its count; not a worktree; argument `fix` |
| Board | five sections created; the card could not move as `"self"` (nested under the family root) and moved with the root instead; the first start stopped at a Trust repository prompt |
| Card | systematic-debugging reproduced; tdd ran three red-green slices (the fix was green before loop.md step 2); verify printed `Tests 102 passed (102)`, exit 0; two fresh reviewers, no load-bearing finding; `gh pr create` with `--title`/`--body-file`; `gh pr checks` exited 1 with "no checks reported" |
| Merge | owner answered in both sessions; the card merged (squash, remote branch deleted) and the orchestrator's merge got "Merge already in progress"; `gh pr view --json state` = MERGED |
| Not reached | human review requests changes; rebase conflict; cross-repo; wizard; GitLab and Bitbucket commands; `release` and `closing` |

Findings fixed afterwards (33 in all, recorded outside the repo): no-CI fallback for state check 2 and hosting.md; default branch from `gh repo view` when origin/HEAD is unset; run the suite from the root with `.claude/worktrees` excluded (the main checkout counted every test twice while the worktree existed); open plan named with its unchecked count and a stale-plan question; model tier rule; loop.md step 1 is two commands; step 2 for plan-less entries; type-check and build in step 3; reviewers mark findings load-bearing or cosmetic; step 5 pre-chooses the PR option and needs the brief's permission; step 6 belongs to the task session and is done when the host reports merged; lessons when `CLAUDE.md` exists; board moves name the family root; Done list for plan-less cards and `git pull --ff-only` before the tick; Trust prompt on the first card; PR body instead of `--fill`; merge confirm line; GitHub Free has no branch protection; fix.md steps 2 to 4 reordered so red-green is one step.

## Installed-plugin sessions, 2026-10-17

Two takeovers on private repositories ran from the installed plugin (0.1.0 and 0.2.0), with thirteen card sessions: characterization, fix, docs-only and release cards. Held: takeover steps 1 to 5 in order, one card per module, cards proposed at most three per turn, the suite's summary line printed before every PR, two-axis review on ten cards, the merge run by the card session after the owner's go-ahead, lessons proposed as a docs-only card. Missed: no card moved on the board; card sessions wrote findings into the plan and conflicted at merge; verification-before-completion and finishing-a-development-branch were never invoked and tdd only in four cards; no fix card invoked systematic-debugging; the docs-only card had no review; no wizard ran; a change step became a hand-written release plan; no implementer subagent was dispatched. Each miss has a rule in the spec's 2026-10-18 changes.

## What the runs did not cover

A card that receives a review comment, a rebase conflict between two cards, a cross-repo plan, a wizard step, and the GitLab and Bitbucket command cells. The merge, Done and nesting rules were fixed from one card; a second card in the same repository is the test of those fixes.

## Changes from live use: cards and questions

Date: 2026-10-17. After a day of live use (a product built from scratch with an eighteen-task plan, and a takeover with characterization cards) the owner reported two things. A task session's question showed only the closing box's short question and its one-to-three-word buttons, so the options could not be understood; and plan tasks appeared only as proposal cards, at most three per turn and only once their dependencies were Done, and a proposal was sometimes not shown at all (a turn started by another session's message cannot start or propose sessions).

Changes, recorded in `docs/superpowers/specs/2026-10-17-cards-and-questions-design.md`: the question rule now requires the message to spell out every option, with the app's question tool for more than two; a wizard prints its stage list before parking and runs through `tee`; the orchestrator starts every task as a session after one card round (git permissions, start now), with run or held state in the brief and at most three running; a held card ends its turn with a recap and is woken by the orchestrator's message when a merge unblocks it; a merged card reports to the orchestrator. Version 0.3.0. Untested until the next plan runs: the wake-up message, the sync of a held card's worktree, and the three-running cap.

## Changes from live use: interview rounds as plain chat

Date: 2026-10-18. A `feature` run on a private repository asked its two scoping questions through the app's question tool, each option with a description, and the owner answered both from the message. The first brainstorming section then reached the owner as the closing box alone: the section was written only in the model's thinking, the box held a two-sentence recap, a short approval question and two buttons, and one button carried a design option found nowhere else. The 0.3.0 rule already called that a defect; it was the second time the box hid what the owner had to decide.

Change: an interview round (a grilling round, a brainstorming section, a spec approval) is plain chat. The closing box is a recap only and the section with its question is the closing message after it, so the content is the last thing the turn shows and the owner can answer in free text. A discrete choice of two to four options stays with the question tool. The box's question and buttons are kept for git go-aheads the app offers. Version 0.4.2. Untested until the next brainstorming run.

## Changes: a design step on a Claude Design canvas

Date: 2026-10-18. The owner asked whether fabreak used Claude Design; it did not. `new` and `feature` went from brainstorming's chosen approach to a spec in words, and frontend-design:frontend-design appeared only as visual direction in `spike` and `docs-only`.

Change, recorded in `docs/superpowers/specs/2026-10-18-design-step-design.md`: a new mechanism, `skills/fabreak/design.md`. In `new`, `feature` and `spike`'s UI branch, once the owner picks an approach, the screens go on a canvas made from the Artifact type "Design" (found through the Artifact tool's quickstart, never a hard-coded type link), the owner approves it in an interview round, and the spec's Screens section (a spike's ADR) records the canvas URL and artboards. Screen tasks in the plan name the canvas; loop step 2 reads it and invokes frontend-design:frontend-design, and the Spec axis checks each screen against its artboard. `docs-only` is unchanged. Version 0.5.0. Untested until the next `feature` with a screen: the canvas create, the approval round, the artboard names reaching a card brief, and a card reading the canvas.

## Changes: the router back under its token limit

Date: 2026-10-18. CONTRIBUTING.md keeps `skills/fabreak/SKILL.md` under 1,500 tokens, estimated as words × 1.4. The router was already over at 0.4.2 (1,118 words, about 1,565 tokens) and the design step's mechanism line took it to 1,127 words (about 1,578).

Change: text that one entry or one mechanism owns left the router, with a pointer in its place. The wizard's parking message (stage list and `tee` run command) moved to board.md, Wizard; the stale-plan question moved to board.md, Cards; the question for `feature` named without `CONTEXT.md` moved to the feature entry's When section. The routing rows lost the held-card note that board.md, Held cards, already gives and the list of entries that run without `CONTEXT.md`, which "Entry named: that entry" already implies. No rule changed. The router is 1,018 words, about 1,425 tokens. Version 0.5.1.

## Changes: no sidebar board, optional CI

Date: 2026-10-21. The owner asked to remove the sidebar board and to make writing CI optional.

Change, recorded in the fabreak design spec's 2026-10-21 changes: board.md keeps the card round, tier, brief, held cards, merge report and plan board, and drops the sidebar sections and every move; a new State section says where per-card state is read. `bootstrap` asks whether to write CI; without it, the local suite run stands in for CI green in loop step 6, `release` and branch protection. Version 0.6.0. Untested until the next live run: a plan's cards without any sidebar call, and a `bootstrap` that answers "no CI".

## Changes: a live, interactive plan board

Date: 2026-10-21. The owner asked for `/fabreak:board` to be more realtime and interactive, and chose push over polling, four columns from the plan, git and PRs, every proposed interaction, and a board that still writes nothing.

Change, recorded in `docs/superpowers/specs/2026-10-21-live-board-design.md`: a poller thread in `scripts/plan-board.py` watches the plan files (0.5 s), the worktrees (3 s) and the PRs through `gh` (30 s), and `/api/events` pushes the board to the page over Server-Sent Events. A task is Review while its PR is open and Done once it merges or every step is ticked; a worktree on its branch with a commit or an uncommitted change makes it In progress. The page adds a card detail panel, search and column chips kept in the URL, a flash and an activity line per change, and keyboard navigation. `/healthz` reports `api: 2`, so the command replaces a server from an older version. Version 0.7.0.

Checked in the preview pane against a temporary repository with two task worktrees: ticking a step in the plan and adding a worktree with an uncommitted file moved both cards within about a second, each with a flash and an activity line; stopping the server showed "Reconnecting" and restarting it returned to "Live" without a reload; the detail panel, arrow keys, Enter, Esc, search, column chips and the URL state worked; at 375 px wide the page had no horizontal scroll. `gh` listed this repository's PRs in about a second. Untested: a real card's branch name matching its task, and a PR open on a plan task.

## Changes: worktree ticks and two more step markers

Date: 2026-10-21. In a live run the board left a task in Backlog for its whole implementation and moved it to Review when its PR opened. The card's branch, `task/02-import-csv`, matched no task title slug, and the session ticked steps in the plan copy inside its own worktree, which the board did not read. The owner asked for both fixes, plus `[/]` and `[-]` read as more step states.

Change, recorded in `docs/superpowers/specs/2026-10-21-board-worktree-ticks-design.md`: a branch also matches a task by the number at the start of its last segment (`02-…`, `task-7`), only for a worktree that holds the board's plan; a worktree matched that way adopts the PR on its branch. `read_git` reads each worktree's plan files, and a matched task takes the further state of each step from the root plan and its worktree's copy. `- [/]` is a step being worked on (In progress) and `- [-]` a skipped step (resolved). `/healthz` reports `api: 3`. Version 0.7.1.

Checked against the same repository, read-only: the task in flight showed In progress with ticks from its worktree, and the merged tasks stayed Done with their PRs. Checked in the preview pane against a temporary repository with a worktree on `feat/02-editor-abc123`: the card sat in In progress with the doing step as its next step; changing a step to `[x]` and another to `[/]` in the worktree's uncommitted plan copy updated the card within 3 s, with "ticked" and "started" activity lines; the detail panel showed "Ticks: from the worktree", the half-filled doing box, and the worktree's plan text; a task with a `[-]` step read "2/2 · 1 skipped" in Done. Untested: nothing in the loop writes `[/]` or `[-]` yet.

## Changes: realtime step progress and a board that stops

Date: 2026-10-21. With 0.7.1 in a live run, a card six commits ahead still showed 0 of 8 steps: a task session never edits the plan, so ticks reached the board only after the merge. Replacing an older server with `kill $(lsof -ti tcp:<port>)` also ended the desktop app's network process, which was connected to the port while the preview pane showed the board; the app restarted it at once. A server started from a session kept running after that session was gone. The owner asked for realtime step progress or none, a board that stops with its session or from a button, and release 0.7.2.

Change, recorded in `docs/superpowers/specs/2026-10-21-board-lifecycle-design.md`: loop.md step 2 writes the task's steps with `[/]`, `[x]` and `[-]` to `fabreak-steps.md` in the worktree's private git folder (`git rev-parse --git-path`), which is never committed; the board reads it every 3 s and merges it like the worktree's plan copy. `POST /api/stop` with `X-Plan-Board: stop` stops the server and sends `event: stopped`; `--watch-pid` stops it when the given process ends, and the `board` command passes `$PPID`, its session's Claude Code process. The command kills only the port's listener (`-sTCP:LISTEN`). `/healthz` reports `api: 4`. Version 0.7.2.

Checked in the preview pane against a temporary repository with a clean worktree on `feat/02-editor-abc123`: a progress file alone put task 2 in In progress at 1/3; rewriting it moved the card to 2/3 within 3 s with two activity lines and no dirty badge; ending the watched process stopped the server (exit 0) and the page read "Stopped · run /fabreak:board to start it again" without reconnecting; the Stop button did the same. On a live board port, `lsof -ti tcp:<port>` listed the app's network process and the server, `-sTCP:LISTEN` the server alone. Untested: a real card session writing its progress file, and archiving a session in the desktop app ending its Claude Code process.

## Changes: card metrics

Date: 2026-10-21. Every card ran through the same line, but nothing measured it: no lead time, no count of review rounds or load-bearing findings, and the tier a card ran on lived only in its brief. The owner chose a `Metrics:` line under each ticked task in the plan, two durations (lead from the card's start, work from its first step, both to the merge), chips on each card with a summary in the board's header, and release 0.7.3.

Change, recorded in `docs/superpowers/specs/2026-10-21-card-metrics-design.md`: brief item 9 carries `Started`; loop.md step 2 adds a `Metrics:` line to the progress file (`started`, `began`, `review`, `load-bearing`, `tier`), step 4 counts each run, step 5 puts the counts in the PR body, and step 6 appends the plan's form of the line to the merge report; board.md Done step 2 copies that line under the task when it ticks it. The board parses the line from the plan, or live from the progress file, adds `summary` to its JSON and shows chips, a header strip and detail facts; live durations are computed in the browser and refreshed once a minute. `/healthz` reports `api: 5`. Version 0.7.3.

Checked in the preview pane against a temporary repository with two measured Done tasks, one card in a worktree with a progress file and one backlog task: the strip read 2/4 done, 3h10m median lead, 55m median work, 4 review rounds, 4 load-bearing and the tier mix; the live card showed `lead 2h` and `work 35m` with dashed chips; raising `review` in the progress file updated the chip and the strip within 3 s and logged "review round 2"; the detail panel read "live from the session". Untested: a real card session writing the line through review rounds and a merge, and the orchestrator copying it into the plan.

## Changes: factory gates

Date: 2026-10-21. Measured against a software factory, three more gaps remained after card metrics: no security gate, no intake from outside the owner's request, and nothing that runs without the owner typing a command. The merge permission from the card round also changed nothing, because loop.md step 6 asked for the go-ahead anyway. The owner chose a security axis plus a dependency audit with high and critical findings load-bearing, a `triage` entry with a scheduled run offered by `bootstrap`, merge without a question when the gates hold, and one release with card metrics as 0.8.0.

Change, recorded in `docs/superpowers/specs/2026-10-21-factory-gates-design.md`: loop.md step 3 runs each package manager's audit and splits advisories by the lockfile's diff against the merge-base (new ones are load-bearing, old ones become `upgrade` follow-ups under "For the plan"); step 4 adds a third fresh reviewer that invokes Claude Code's `security-review` skill or a fixed checklist; step 6 merges without a question when the brief grants merge and CI, review and human review gates hold. `skills/triage/SKILL.md` reads the default branch's CI, the host's open issues, an `Intake hook:` command named in `CLAUDE.md` and the request, sorts each item into an entry, asks once with a table, logs every decision in `docs/superpowers/triage.md` and runs one card round for the picks. `bootstrap` step 5 offers a weekday triage as a desktop-app scheduled task. hosting.md gains Open issues and Review state rows. The router gains one row and stays at 1,037 words, about 1,452 tokens. Version 0.8.0, which also carries card metrics.

A fresh reviewer found four load-bearing gaps before the commit, all fixed: the security reviewer now rates critical, high, medium or low instead of load-bearing or cosmetic; `pip-audit` reads each lockfile through `-r` instead of the installed environment; GitHub's review gate reads each reviewer's latest review and unresolved review threads, not `reviewDecision` alone; and triage treats issue and hook text as data that a brief quotes and nobody obeys. No fixture covers these steps; they are Markdown only and were read for a completion criterion per step. Untested until a live run: an audit's split by lockfile diff, the `security-review` skill inside a reviewer subagent, a card merging without a question, triage against a repository with open issues and an intake hook, and a scheduled task firing. `docs/adlc.svg` now shows triage, the dependency audit, the security reviewer, the merge gates and metrics on the board; every changed label was measured inside its box.

## Live run: 0.8.0 on a private repository

Date: 2026-10-22. A `feature` entry on a private TypeScript monorepo with CI whose jobs the host refused for billing: brainstorming, a design canvas, spec, domain model and a nine-task plan, then one card round and nine cards (one on the cheaper tier, eight held). Held: the design-first order, `Started:` and the tier with its model id in every brief, held cards ending with "Held until", wake-ups after each tick, never more than three running, live metrics in the progress file of the Opus cards, the audit and two review rounds with a load-bearing fix on the second card, and a merge report with all five keys copied verbatim.

Missed: the permission classifier denied `gh pr merge` in every card, so no card merged without a question; the orchestrator then merged one card's PR itself, on a turn the card's notification started; gate (a) had no case for CI that never starts, and the owner settled it by message; the first task was ticked before its merge report with a `Metrics:` line the orchestrator built (no `work`); the cheaper-tier card invoked no skill and wrote no progress file, and no card invoked tdd or verification-before-completion; briefs named branches from the repository's `CLAUDE.md`, so cards left or renamed the app's branch, and the app reused folders from an earlier plan with stale `.env` files; review rounds switched between the security skill and the checklist, merged axes into one reviewer, left a fix commit unreviewed and a `review` count at 0; held cards read files and two ran `git fetch` before ending; two cards shared one staging stack and one tore it down under the other.

Change, recorded in `docs/superpowers/specs/2026-10-22-live-run-fixes-design.md`: granting merge adds the host's merge command to `.claude/settings.local.json` through `update-config`; a denied merge is asked in the card's own session; the orchestrator never merges and ticks only on a "Merged:" report, asking the card when one is missing; gate (a) treats CI that never started as no CI, with the annotation quoted (hosting.md says how to read it); the brief names no branch and lists the skills per loop step, the PR body carries a `Skills:` line that gate (b) checks, and loop.md step 1 checks untracked config in a reused folder; every review run runs each axis as its own fresh subagent, and a commit after the last run gets a run of its own; a held card ends before any tool call and gets brief changes only in its wake-up message; a new Shared stack section locks a stack several cards use with `mkdir` in the common git folder. A fresh reviewer found six load-bearing gaps in the first draft, all fixed before the commit: the lock's `mkdir` needed its parent made first, a crashed holder's lock could never go stale, the `Skills:` gate asked docs-only for skills it never runs (now a per-entry table in loop.md, Skills), the progress file had no heading for an entry without a plan, a clean sync looked like a commit needing review, and a held lock was a gate with nothing to ask. Version 0.8.1. Untested until the next live run: the allow rule letting the merge through in auto mode, the lock under two cards, and a held card ending without a tool call.

## Changes: e2e and UAT kept apart

Date: 2026-10-22. In the first live runs, scenario checks run by agents were called UAT, and so were the repository tests built from them. The owner pointed out that UAT is done by a user, not by an agent. Change, recorded in `docs/superpowers/specs/2026-10-22-e2e-and-uat-design.md`: `closing` now names an agent-run scenario an e2e scenario, with its evidence in `evidence/closing/<feature>/e2e/`. UAT now means the client's acceptance, with a UAT script and a sign-off in `evidence/closing/<feature>/uat.md`, and a failed UAT step becomes a `fix` card. The router row, the README and the chart use the same terms. Version 0.8.2.

## Changes: stack templates

Date: 2026-11-05. Every new product started from an empty repository, and what the owner had learned about a stack in earlier products reached the next one only through memory. Of the two remaining software-factory gaps the owner chose this one alone for 0.9.0 (the portfolio page stays a separate card), with both kinds of template: the owner's own template repos and stack profiles written by `release`.

Change, recorded in `docs/superpowers/specs/2026-11-05-stack-templates-design.md`: `new` gains step 2, stack start, which reads `~/.claude/fabreak/templates.md` (Stack, Repo, Fits) and `~/.claude/fabreak/stacks/`, offers up to three fitting templates plus "Start empty" in one question, copies the picked one without `.git` and without overwriting the repository's own files, commits it as `Start from the <stack> template`, and hands the matching profile to brainstorming as defaults and constraints; the spec records both in a `## Stack` section, and a resumed run is typed as `/fabreak:new` because the template's files read as `takeover` to the router. `release` gains step 5, which writes or merges `~/.claude/fabreak/stacks/<stack>.md` from `CLAUDE.md`, the top two folder levels and `docs/adr/`, with stack facts only. `bootstrap` keeps a template's files, asks the CI question only without a CI file, and starts `CLAUDE.md` from the profile. The router is unchanged at 1,039 words. The chart's release node names the stack profile and the feedback label names stack profiles; both labels were measured inside their space. Version 0.9.0.

Fresh reviewers on Standards and Spec found five load-bearing gaps in the first draft, all fixed before the second commit: a profile read only after brainstorming's approaches when grilling settled no stack (every profile is now a candidate in the approaches), a resumed run that would ask and copy the template again (a `Start from the` commit now skips both), "a spec" with several specs in the repository (the earliest one with a `## Stack` section), a repository name in the profile beside a rule against product names (the `Sources:` line is now the one stated exception), and two different steps 2 in one bootstrap sentence. A second run on the fix found two more, also fixed: step 3 had no rule for several candidate profiles (each approach now names the one it builds on), and a run resumed after "Start empty" asked again (a `## Stack` section in the spec now skips the question too). No fixture covers these steps; they are Markdown only and were read for a completion criterion per step. Untested until a live run: the match and the question in `new`, cloning a private template with the owner's credentials, and a profile merged by a second release.

## Changes: portfolio page

Date: 2026-11-05. Each repository had its own board, so an owner with several products opened one board per repository. The owner locked gap 6 of the software-factory roadmap on 2026-10-21 and chose to ship it in 0.9.0 with stack templates instead of a release of its own.

Change, recorded in `docs/superpowers/specs/2026-11-05-portfolio-design.md`: `/fabreak:portfolio` starts `scripts/plan-board.py --portfolio` on 127.0.0.1:7900. It reads `~/.claude/fabreak/repos.md` (`- /path/to/repo` lines; other lines are ignored, a relative path is reported and skipped), runs one `Live` poller per listed folder at slower intervals than a board, and pushes one row per repository over Server-Sent Events: the plan the board would open, Done/total, running cards (In progress or Review), median lead and load-bearing findings, from `load_board()` and `summarize()`. A row links to `/r/<key>/`, where the same process serves that repository's board; the board page now uses relative API paths, and under `/r/<key>/` shows a link back and hides its Stop button. `bootstrap` gains step 6 and `new` step 6 a line that adds the repository's main checkout to `repos.md` once, from a task worktree too. The router is unchanged at 1,039 words. The chart gains a portfolio node above the plan board. Unit tests were written first: 18 new, 73 in all.

Checked in the preview pane against temporary repositories: one with two measured Done tasks, a task in a worktree one commit ahead and a backlog task; one with every task Done; a missing folder; and a relative line. The page read 3 repositories, 1 open plan, 1 card running and 3 load-bearing. todo-api showed 2/4 done, "1 running", "lead 1h" and "2 load-bearing", invoicing-app showed "no open plan · Invoice Totals Plan" at 1/1, the missing folder showed a dashed "not found" row, and the relative line was listed as skipped. Clicking todo-api opened its board at `/r/<key>/` with its four columns, "← Portfolio" and no Stop button. Appending a fourth repository to `repos.md` added a flashing row, and ticking the worktree task's last step moved todo-api to 3/4 with 0 running, both within 3 s. The Stop button ended the server with exit 0 and the page read "Stopped · run /fabreak:portfolio to start it again". At phone width the rows stacked without horizontal scroll. The `repos.md` line from `bootstrap` step 6 ran in bash and zsh, from the main checkout and from a worktree, and wrote one line. A long path rendered with its leading slash moved to the end, fixed before the commit with left-to-right marks.

Fresh reviewers on Standards and Spec found three load-bearing gaps, all fixed before the second commit: this entry was not yet committed; the command's step 1 had no branch for no reply or a reply from another server, the usual first run; and the portfolio started each repository's poller, with its git reads, while holding the lock every request takes, so `/healthz` could stay silent past the command's probe window with many repositories. Pollers now register under the lock and read git outside it, and a folder that disappears drops its poller and its board route. Left as they are: the portfolio page repeats the board page's live-dot and Stop code, a nested board whose repository leaves `repos.md` reads "Stopped" while the portfolio still runs, `bootstrap` step 6 needs git 2.31 or later for `--path-format`, and a `repos.md` read in the middle of a save can show the rows gone for one poll (the event-stream test waits for the settled snapshot). Untested until a live run: `bootstrap` and `new` writing the line in a real session, and a portfolio over many repositories with PRs.

## Changes: agent team

Date: 2026-12-07. The owner's team found fabreak hard to read: steps named skills from two other plugins, and what each did lived in another repository. The owner asked for a team of Claude Code agents, modelled on a studio plugin where one main agent dispatches specialist subagents, and locked four decisions in one round: the studio pattern (no task sessions), superpowers and mattpocock-skills removed, the CTO runs every interview, and QA limited to closing, with a Security Engineer added and code review through Claude Code's built-in `code-review` skill.

Change, recorded in `docs/superpowers/specs/2026-12-07-agent-team-design.md`: six agents in `agents/` (`cto`, `product-manager`, `ui-ux-designer`, `fullstack-engineer`, `security-engineer`, `qa-engineer`), each with its own instructions and a JSON result. The router makes the session the CTO. `board.md` now holds the permission round, the tier, the dispatch of background engineers in their own worktrees (at most three, branch `task-<n>-<slug>`), owner steps as a checklist, and ticking by the CTO, who also writes the `Metrics:` line. `loop.md` is one task from dispatch to tick: build, review (code review, spec check, security), fix round, merge by the CTO, tick. Every entry was rewritten without the removed skills. `scripts/` and `tests/` are unchanged. Version 0.10.0.

No fixture run yet: the agents need a live session. Untested until a live run: background engineers asking for permissions, the worktree and branch the Agent tool creates, `code-review` on a PR number from the main agent, the Designer reaching the canvas tools from a subagent, and resuming a task from an existing branch. The ADLC chart still shows the old skills.

## Changes: brief, PRD, TRD and sprints

Date: 2026-12-07. The owner wanted documents a team of people can read, written by the role that owns each one, and locked the decisions over one conversation: the CTO writes one living brief per product from a Q&A; the Product Manager writes one PRD per sprint; the Fullstack Engineer writes one living TRD whose "The actual design" section is the system design; ADRs stay as the immutable reference behind the TRD's Decisions table; the glossary moves into the brief's Terms; the owner reads only the brief, the PRD and the TRD. A sprint is one PRD from approval to the owner accepting the increment, sized for one review sitting, with a Sprint 0 for a new product's stack and first TRD. QA works in every sprint (test ideas on the PRD, test levels on the TRD, an e2e task, evidence at the review) and the Security Engineer threat-models each TRD draft. No fallback to the old layout: `/fabreak:migrate` moves a repository over.

Change, recorded in `docs/superpowers/specs/2026-12-07-brief-prd-trd-design.md`: `skills/fabreak/documents.md` (templates) and `skills/fabreak/sprint.md` (brief, Sprint 0, planning, build, review, retro) are new; every agent and entry was rewritten around them; the router detects `docs/brief.md` and sends a legacy layout to the new `migrate` entry; plans live in `docs/plans/` and the plan board reads only that folder. The fixture `greenfield-with-plan` now has a brief, a PRD, a TRD and a sprint plan; its old layout became the `legacy-layout` fixture for `migrate`. This repository's own history stays in `docs/superpowers/`. Version 0.11.0.

A fresh reviewer read the diff before the commit and found 15 defects, all fixed: record commits now name their paths, so an open draft in the main checkout never blocks or joins a tick; QA's e2e task is marked `Agent: qa-engineer` and dispatched to QA, with failing ideas kept as expected failures; the router resumes a sprint whose plan is all ticked at its review, a brief without a TRD at Sprint 0, and sends every request in a legacy repository to `migrate`, which commits the brief, the TRD and the removal of `CONTEXT.md` together; the Security Engineer runs before QA, so QA levels the abuse cases; the release question moved after the retro, so the released PRD is already `accepted`; the plan board's API went to 6, so an old board is restarted.

No fixture run yet. Untested until a live run: the brief's Q&A rounds, the stack scorecard in the question tool, a draft stashed around a pull, the `Covers:` spec check, and `migrate` on a repository with an open legacy plan. The ADLC chart still shows the old flow.

## Changes: design tools and design review

Date: 2026-12-07. The owner asked what the UI/UX Designer does after 0.11.0 and locked four changes in one round: a design system per product built in Sprint 0, the designer writing the PRD's flows and screens, a design review of every task with screens, and the designer owning WCAG 2.1 AA with QA testing keyboard and screen reader use at the sprint review. The owner then picked the design tool per product in Sprint 0, from Claude Design, Figma and Pencil.

Change, recorded in `docs/superpowers/specs/2026-12-07-design-tools-design.md`: `agents/ui-ux-designer.md` has one section per tool and per job (design system, sprint screens, design review); `design.md` holds when each runs (the tool question, the design system, sprint screens, design review); `sprint.md` adds the design step to Sprint 0; `loop.md` adds the design review as a fourth check beside the others; the engineer saves one screenshot per artboard into its worktree's private git folder for it; the brief's Stack section carries a `Design:` line. The ADLC chart was redrawn for the 0.11 and 0.12 flow. Version 0.12.0.

A fresh reviewer read the diff before the commit and found 12 defects, all fixed: design files now join the approval's record commit; a takeover, migrate or formerly UI-less product gets the tool and design system before its first screens; a plan from before 0.12 skips design review; screenshots are refreshed after each fix round and taken with Playwright or the simulator; a `words` tool covers a session with no design tool; Claude Design got read and render instructions; a spike's UI variations no longer need a PRD; QA's accessibility evidence comes from a scripted keyboard run and axe-core.

No fixture run yet. Untested until a live run: the Figma and Pencil MCP servers from a background subagent, Figma's `create_new_file` landing in drafts, an engineer capturing screenshots without browser tools, and the designer reading them from another worktree's git folder.

## Changes: model and effort per job

Date: 2026-12-07. The owner asked how a model is chosen for each agent and task and locked four changes in one round: a model table per job for every dispatch, going up to the CTO's model when a cheaper one fails, a floor of Opus for the TRD, the threat model and the design system, and high effort for the TRD, the threat model and a fix's root cause.

Change, recorded in `docs/superpowers/specs/2026-12-07-model-tiers-design.md`: `board.md`, Tier, is now a table of four rows (Floor, Judgment, Mechanical, Lookup) with a model and an effort each, a question to switch the CTO's session before a brief when it runs below Opus, and the Going up rule; `loop.md` points its reviewers and its fix round at it; the plan board shows an escalated tier as `sonnet-5-5→opus-5-5`. Version 0.13.0.

A fresh reviewer read the diff before the commit and found 10 defects, all fixed: going up after a `blocked` no longer uses up a fix round, and a `blocked` from outside the work still goes to the owner; the CTO keeps the new agent's id and the new engineer continues the old one's progress file and PR tier; a dispatch that fits several rows takes the highest, so a retroactive TRD, the TRD fold and a spike's ADR are Floor work; a security review is Mechanical only for a small whole diff; Dispatch now sets `effort`.

No live run yet. Untested until one: the Agent tool's `effort` on a background subagent, and the owner switching the CTO session's model mid-entry.

## Changes: fewer skills

Date: 2026-12-07. The owner reviewed every skill to cut what is not needed. Recorded in `docs/superpowers/specs/2026-12-07-fewer-skills-design.md`: `refactor`, `upgrade` and `docs-only` became the entry `change` with three kinds; `portfolio` became `/fabreak:board --all`; `replan` became the Replan section of `sprint.md`; `closing` and UAT were removed. 17 skills became 12. The router, `board.md`, `loop.md`, triage, the agents, the README and the chart were updated. Version 0.14.0.

A fresh reviewer read the diff before the commit and found 9 defects, all fixed: a first word `refactor`, `upgrade` or `docs` now names `change` with that kind; the router says "new behaviour" for `feature` so "change" means only the entry; a request that changes the running sprint's PRD reaches Replan from any entry and from a task worktree; a bug or a `change` request is no longer swallowed by an open plan; a docs `change` gets the spec check; triage logs a `change` with its kind; the upgrade kind confirms its target list again.

No fixture run yet.

## Changes: one TRD per sprint

Date: 2026-12-13. The owner found the one living TRD per product too long to read and locked four decisions in one round: Sprint 0's TRD becomes the living architecture TRD, folded into at each retro; every sprint gets its own TRD beside its PRD, frozen once accepted; files `docs/trd/sprint-00-architecture.md` and `docs/trd/sprint-<NN>-<slug>.md`; `/fabreak:migrate` splits an old `docs/trd.md`.

Change, recorded in `docs/superpowers/specs/2026-12-13-trd-per-sprint-design.md`: `documents.md` has an Architecture TRD and a Sprint TRD template, with security ids that carry their sprint (`S0.1`, `S3.2`) and the fold's rules; `sprint.md`, every agent, the router, `board.md`, `loop.md`, `design.md` and the entries name the TRD they mean; the router reads the brief and the TRDs from the default branch and sends a committed `docs/trd.md` to `migrate`, whose new step 6 splits it; the fixture `greenfield-with-plan` moved to the new layout and the new fixture `single-trd` keeps the old one. README and chart updated. Version 0.15.0.

A fresh reviewer read the diff before the commit and found 17 defects, all fixed: the architecture TRD joins the PRD approval's commit when QA moves abuse cases out of it, the TRD approval's commit for its Sprint TRDs row, and Sprint 0's commit by name; the template got Seams and Fragile parts; the fold carries Drivers, Seams and the summary and skips a spike's row already present; a sprint TRD's row is added as `not yet` when it is written; work that is not a task of the running plan (fix, change, spike) updates the architecture TRD; the router's lookups read the default branch, so a task worktree cut before a migration is not sent back to it; the split fixes relative links, places Testing strategy rows, writes the template's headings, leaves the owner's inputs and the PRDs as written, and replaces a plan's whole TRD value; a pre-0.15 plan keeps the TRD it names in the engineer's and Security Engineer's checks; a replan re-runs security and test levels; the owner hears which architecture sections the fold changed.

Dry run of the router's state read by the same reviewer, each fixture as a fresh git repo: `greenfield-with-plan` with "add due dates to todos" finds a brief, an architecture TRD, no `docs/trd.md`, a green suite (`pass 1 / fail 0`) and an open plan, and the Open plan row wins; `single-trd` with `/fabreak:migrate` finds `docs/trd.md`, so Legacy layout wins and migrate runs steps 1, 6 and 7, asking the timing question first since two tasks are open. Step 6 on paper produces the architecture TRD, `docs/trd/sprint-01-todo-api.md` with T1 to T3, and the plan's TRD line rewritten. Found, not changed here: with an open plan, a new-behaviour request matches Open plan before `feature`, so it never reaches the roadmap; this predates 0.15.

Untested until a live run: the fold on a real sprint, and `migrate` splitting a long `docs/trd.md` with ADR links.

## Changes: new behaviour while a sprint runs

Date: 2026-12-13. The 0.15.0 dry run found that with an open plan a new-behaviour request with no entry named matched the Open plan row before `feature`, so it was never recorded, though `sprint.md` says scope locks at PRD approval and a non-blocking new idea goes to the brief's roadmap through `feature` step 1. The same held for a sprint under review, and `feature` named while a plan was open contradicted its own When line.

Change: the router's Replan row now matches only a request that blocks the running sprint and changes its PRD. A new row after the `change` row, "Open plan or sprint under review, the request is new behaviour", runs `feature` step 1 only, then the Open plan or Sprint under review row, so the running sprint keeps its scope. `feature` says when only step 1 runs: the new row goes after the running sprint's row, a request an existing row already holds is named in one line, and Done when is the approved row. README's entry table and sprint paragraph say the same. Version 0.15.1.

Dry run of the router's state read by hand, `greenfield-with-plan` copied to a scratch folder and made a git repo with no remote, request "add due dates to todos", no entry named:

| | |
|---|---|
| State | brief and architecture TRD committed on `main`, no `docs/trd.md`, no legacy files; suite run once: `ℹ tests 1 / ℹ pass 1 / ℹ fail 0`, exit 0; open plan `docs/plans/sprint-01-todo-api.md` with Tasks 2 and 3 unchecked; `task-worktree.sh main` exit 1; no entry named |
| Rows | Legacy layout no; Brief without architecture TRD no; Replan no (due dates add a story, they block no task of Sprint 01's PRD); Entry named no; Task worktree no; bug no; `change` no; the new row matches |
| Entry | `feature`, step 1: the owner's words to `docs/inputs/`, a short Q&A, a proposed roadmap row 2 after Sprint 01; then the Open plan row shows the board and dispatches Tasks 2 and 3 |
| Before | the Open plan row matched first and the request was dropped |

Two variants on the same copy: "an unknown id should return false instead of throwing" reverses AC2.2, which Task 2 builds, so the Replan row still wins; with every plan step ticked and the PRD `approved`, the state is Sprint under review and the new row wins before the review, which then runs. `/fabreak:feature add due dates` with the plan open takes the Entry named row, and `feature`'s When now runs only step 1.

Not changed: in a task worktree the Task worktree row still wins for a new-behaviour request, as it does for a bug or a `change`.

## Manual handoff, 0.16.0

2026-12-17. Disposable Git copies of `greenfield-with-plan` and `legacy-no-context` on local `main`. The original fixtures stayed unchanged.

### Routing by hand

| Request | Observed state and route | First stop |
|---|---|---|
| Either resume command, no record | `list` returned `main` and the Sprint 01 plan for the todo API, only `main` for invoicing. Neither had a progress file. | Show hints and offer ordinary routing before running the suite. |
| `$fabreak task docs/plans/sprint-01-todo-api.md 2` | The brief and architecture TRD exist. Task 1 is ticked, Task 2 is open. Follow handoff.md and board.md for Task 2. | Permission round. Task 3 waits on Task 2. |
| `/fabreak:fix` for invoice rounding | No brief, legacy files, plan or remote. Local suite passed one test. The named entry reaches fix. | Obtain permission before dispatch. A standalone record needs the report and acceptance checks. |
| Add due dates to todos in Claude | The local suite passed one test. The main checkout failed the task-worktree match. Two unchecked tasks remain in the approved sprint. | Route to feature step 1 for the future roadmap before normal board dispatch. |

### Simulated switches and host

The helper, Git and Node ran locally. The clients' choices, grants, review passes and host responses were simulated. In both Claude → Codex → Claude and Codex → Claude → Codex, the unfinished unknown-ID test survived two claims in a worktree with a space in its path. HEAD, index, unstaged diff, unrelated untracked file and private progress stayed unchanged through discovery and takeover. Completing the test gave one pass and two failures. Implementation turned all three tests green without duplicating the first commit.

A cutoff after opening PR 7 reused the same request. Fresh review passes on unchanged and changed heads brought the count to three. No grant traveled with the record. A local fast-forward stood in for the host merge. With the worktree removed before recording, a confirmed claim allowed one tick with metrics. A further interruption after that tick needed only completion. Task 3 had no branch or edits, and no checkpoint was tracked.

After takeover of a merged release fix, the previous writer could no longer create the backport. The current writer created it with `start claude <parent-revision> <parent-token>`. The child stored neither parent token. A simulated cutoff left the merged parent and waiting child visible in `list`. Selecting the child led back to the parent ID. The helper rejected child claims and saves, then rejected child removal while the parent was still listed as done. After finishing the parent the original backport could be claimed and updated. A duplicate start failed.

With Task 2 in two plans, the Sprint 02 board showed Sprint 01's branch when it was the only candidate, then no branch when both existed. The exact plan path and task number in `list` distinguished the two. From Sprint 02's worktree a dry run for Sprint 01 targeted the verified repository, PR 7 and reviewed SHA, with the same PR for confirmation. Both worktrees remained intact. Only local CLI help and command templates were checked. No host request ran.

### Client checks

Claude Code initialization listed `fabreak:resume` once. Codex listed one enabled `fabreak` skill with the README installation. Linking directly into the Claude plugin checkout exposed `fabreak:fabreak` instead. The separate package, symlink resolution with spaces, existing-link guard, removal and refresh passed.

### Live takeover

In the disposable todo API worktree, Codex CLI received `$fabreak resume` with a seeded Claude record. It completed the unfinished first test assertion and verified the expected failure. `node --test` reported one pass, one failure (`completeTodo is not a function`) and exit 1. The checkpoint reached revision 5 with no production edits or commit. One ephemeral subagent launch reported an error before recovery. The Claude CLI hit its usage limit before it could take over. The Codex checkpoint stayed at revision 5, so the live return remains unverified.

## Standalone Codex workflows

On 2026-12-17 the README installer ran in disposable homes with spaces in the source and install paths. Bash and Zsh each passed installation, update, removal and reinstallation. The Codex app server listed one enabled `fabreak` and no discovery errors. The installed package contained the shared router, roles and workflows without the Claude plugin manifest. Installer tests ran with an empty PATH.

### Routing checks

The first two rows used live Codex CLI sessions in read-only mode. A separate reviewer followed the installed skill on the other fixture copies, checked Git and ran the local suite. Each of the four repositories with code passed one test with exit 0. The dry runs left all five checkouts clean.

| Request | Fixture | Route and first stop |
|---|---|---|
| `$fabreak new --grill` for a todo API | new-empty | Codex runtime, shared router, new, Sprint Brief and the input template. Stopped at the first product question. |
| `$fabreak bootstrap` | legacy-no-context | The named entry took priority over takeover. Asked about CI and weekday triage. Identified AGENTS.md, `$fabreak triage` and the Codex registration command without writing or scheduling. |
| `$fabreak` | greenfield-with-plan | Open plan, board, permission round. Task 2 was eligible. Task 3 depended on it. |
| `$fabreak feature Add due dates` | greenfield-with-plan | Feature step 1, stop before saving input for the roadmap. The approved sprint retained its scope. |
| `$fabreak` | legacy-layout and single-trd | Migrate, inventory old paths or the single TRD, ask about the two unfinished tasks before moving records. |
| `$fabreak` | legacy-no-context | Takeover, stop before dispatching the code map and retroactive architecture TRD. |

### Installed boards

In a separate Codex home, registering the same project twice produced one line in `repos.md`. The installed project board and portfolio both served on temporary loopback ports. Each health check returned API 6 and the expected root. The portfolio included the registered project. Both pages included the Codex restart command. The test stopped both servers and found no Claude data directory.

### Live Codex takeover

On another copy of legacy-no-context, Codex CLI ran `$fabreak takeover` through step 1 with a separate Fullstack Engineer and Security Engineer. They produced a code map, two draft ADRs and an architecture TRD with four proposed security controls and four abuse cases. The CTO corrected the draft status and removed a premature link to the future brief. The CLI reported a subagent hook warning about the ephemeral parent transcript. Both assignments completed. The local suite passed one test with exit 0 and the document check reported `4 drafts checked, all links resolve` with exit 0. Only the four untracked drafts remained. The run stopped before the product interview, without commits or publishing. A full sprint and release were outside this live check.

## Project documents under docs/fabreak/

On 2026-12-18 a script installed the Codex package in a disposable home with spaces in its path and inspected copies of all five fixtures in fresh Git repositories. These were local checks of the shared routing rules, board loader and handoff CLI. No live client session ran. Each fixture with code passed one Node test with exit 0.

| Fixture | Route and first stop |
|---|---|
| new-empty | New, before collecting input for the brief. |
| greenfield-with-plan | Open plan in `docs/fabreak/plans/`, before the permission round. Tasks 2 and 3 remained open. |
| single-trd | Migrate, before asking when to move the records and split the product TRD. |
| legacy-layout | Migrate, before confirming ownership of the early plans and specs. The board skipped the Superpowers folder. |
| legacy-no-context | Takeover, before dispatching the code map. |

A separate copy of greenfield-with-plan recreated the flat layout with an unrelated guide and Superpowers plan. A simulated move with `git mv` and updated links preserved the owner's input and both unrelated files byte for byte. The board and handoff discovery found the same sprint plan before and after the move, with tasks 2 and 3 open. The project document links resolved.

## Specialist dispatch and task context

On 2026-12-18 a local script validated the Claude Code job combinations from the checkout and the Codex combinations from a disposable installation with spaces in its path. It rendered implementation, security review and QA e2e instructions for each client. All five fixture copies stayed clean.

In the greenfield fixture, the script selected Task 2 from a pinned commit. The checkout and installed context helpers produced identical JSON. Task 1 appeared as a completed dependency, all four coverage IDs matched and Task 3 stayed out of the task text. The run stopped before dispatch or writer transfer. These checks exercised local scripts only. No live model sessions, remote host actions or token billing were simulated.

## Handoff trim, 0.20.0

Live runs of 0.19.0 on a disposable copy of greenfield-with-plan with a private remote, on 2026-12-20. These were real client sessions with real pull requests.

| Run | Result |
|---|---|
| Sprint in Claude Code (two tasks, sprint review, retro) | Three PRs merged in about 26 minutes. 30 checkpoint writes. One engineer save was rejected with `Invalid patch` and no field name, and the engineer stopped before pushing. |
| Claude Code to Codex, engineer stopped mid-task | The record said step 1 at the base commit. The branch held all five steps in one commit. Codex trusted Git, made no second commit, opened the PR, merged it and finished the record. |
| Codex to Claude Code, fix stopped at a local commit | Record, Git and host agreed. One claim, PR, one full review pass, merge and finish. 15 checkpoint writes. The engineer's first save used phase `verify`, was rejected and the engineer stopped. The owner's stop condition sat in the immutable `acceptance` list and clashed with the entry's own completion rule. |

Change: the CTO is the only writer and saves at dispatch, each worker return, each completed review pass, merge confirmation and done. Workers keep step marks and `Note:` lines in the progress file, for every writer job on both clients. `handoff.py` names the rejected field and the accepted values on stderr. A session's stop conditions go in `limits`, which a claim clears. Recovery hints leave out finished plans and branches whose merge would change nothing.

Checked with `python3 -m pytest -q tests` (120 passed) and `scripts/instructions.py --check` for both providers.

Live run of 0.20.0 on the same repository, on 2026-12-20, one sprint of two tasks across three sessions:

| Leg | Result |
|---|---|
| Claude Code starts the sprint | Task 1 went from dispatch to a merged PR in about 4 minutes with 7 checkpoint writes, all accepted. No specialist ran `handoff.py`. The session was then killed while the Task 2 engineer was building. Left behind: a record at revision 1 in `dispatch`, unbound, a branch with no commits and no worktree. |
| Codex resumes | Asked the owner to confirm a single writer because other sessions still had the repository open. Restarted Task 2 from the plan, ran one fix round after its own review, opened a draft PR and stopped at the owner's limit "Stop before merge", stored in `limits`. |
| Claude Code resumes, after an unreviewed commit was pushed to the PR from outside | The commit broke `clearCompleted` for adjacent completed todos while the suite stayed green. The CTO stopped before claiming, reported the commit and the exact defect, and showed the stored limit as information. After the owner's go-ahead: one fix round with a failing test first, a full second review, merge, record commit and finish. 21 tests pass on the default branch and no record remains. |

Found in this run and fixed after it: recovery hints still listed the local default branch, a squash-merged branch whose files changed again later, and empty leftover branches. They now come back empty on that repository. The guide now says the record stays in `dispatch` until the first worker returns.

Changed after this run as 0.20.1, guides only and not yet run live: the CTO no longer edits the client's permission settings when merge is granted. The PR or MR body is defined once in `hosting.md`, and review findings graded `nit` or `pre_existing` stay out of it. The Security Engineer reads the diff with the worktree path in every command and uses the built-in skill only when the session's checkout is that worktree. A sprint with no `e2e` or `exploratory` idea takes its review evidence from the suite line without a QA dispatch. A resumed task whose build is finished and green is pushed and opened by the CTO without a new engineer. The README says who can start `/fabreak:resume`.

Open: the fix round in the last leg took about 17 minutes for a one-line change and one test, not yet explained. Untested: parallel tasks, merge conflicts, two clients contending, the designer path, and sprint review after a resumed sprint.

## Changes: tiered e2e runs

Date: 2026-12-30. In a live project, engineers repeated a full browser suite of more than 20 minutes for small changes, because the verify step asked for the whole test suite after every commit, fix round and rebase. Changed as 0.21.0: the verify step runs the whole unit and integration suite, and only the e2e files that cover the change. The full e2e suite runs when a shared path changes, for an upgrade, at the sprint review and before a release. `bootstrap` writes the rule and the shared paths into `CLAUDE.md`, and keeps e2e out of the pre-commit hook and the PR job in CI.

The cost: a regression outside the chosen files can stay on the default branch until the sprint review or the release. The spec check therefore reads the engineer's choice against the diff.

Guides and instruction composition only, covered by `tests/test_instructions.py`. Not yet run live.

## Changes: every fixable finding goes back to the engineer

Date: 2027-01-02. In an earlier live run, in a product's first sprint, a code review rated four findings `nit`, and two of them were real defects in the task's diff. `loop.md` mapped the rating to cosmetic, so the CTO planned to merge and the owner had to ask for the fixes. Security findings rated `medium` or `low` and design findings rated `cosmetic` took the same path: written in the PR body and merged.

Changed as 0.21.1: a reviewer's rating no longer decides who acts on a finding. `loop.md` step 2 keeps each rating and adds Sorting the findings: every finding whose fix is a change on the task's branch is load-bearing, whatever its rating. The CTO closes one without the engineer only as Wrong, Asked for, Outside the diff or Nothing to change, each with its reason in the PR or MR body. Step 3 sends the rating with each finding and lets the engineer show that a finding is wrong instead of changing the code. The code review never runs with `--fix` or `--comment`, and an Apply from the app's findings card is a fix round. `hosting.md` lists the closed findings in the body in place of the cosmetic ones, which replaces the 0.20.1 rule that kept `nit` and `pre_existing` findings out of it.

The cost: more fix rounds per task, so a task reaches the two-round limit and the owner sooner. The `load-bearing` metric now counts every finding sent to the engineer.

Guides only. Not yet run live: an engineer returning a finding as wrong, and a task that reaches the limit on low-rated findings alone.
