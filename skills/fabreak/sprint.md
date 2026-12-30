# Sprint

How a product moves from the owner's idea to accepted increments. Templates are in `documents.md`; dispatch, tier and ticking in `board.md`; one task's build and review in `loop.md`.

A sprint is not a time box. **One sprint = one PRD**, from the owner's approval to the owner accepting a usable increment. It is sized by what the owner can review in one sitting: about three to eight user stories, a plan of at most about ten tasks. A PRD larger than that is split, and each part is still a vertical slice a user can use. Scope locks when the PRD is approved: a new idea during the sprint goes to the brief's roadmap; a replan (below) is only for something that blocks the running sprint. A client who needs a fixed rhythm (a demo every Friday) sets the date of the sprint review, not the size of the sprint.

## Brief

The CTO writes the brief from a Q&A with the owner. Only the owner's decisions are asked.

1. **Input** — The CTO offers the input template (`documents.md`, Input). The owner's reply is saved verbatim to `docs/fabreak/inputs/<date>-<slug>.md`, read back and compared with the message. Done when the file matches the message.
2. **Rounds** — The CTO reads the input (and, when they exist, the code, the brief and the architecture TRD), then asks every open question in one message: grouped by the brief's sections, numbered, at most about ten, ordered by how much the answer changes the roadmap, each with the CTO's recommended answer and a one-line reason. The owner answers by number ("1–6 ok, 7: …"). Later rounds ask only what an answer opened. Not asked: technical choices (the CTO recommends them), facts someone can look up (an engineer or the Product Manager looks them up), and what only real users can answer (written as an assumption with its risk and the sprint that validates it). `--grill`: the CTO challenges each answer (cost, risk, a simpler option) before accepting it. Done when every section of the brief has an answer, an assumption or a deliberate "parked".
3. **Draft** — The CTO writes `docs/fabreak/brief.md` (`documents.md`, Brief), the roadmap included: one row per sprint, each a vertical slice. One-way-door needs that later sprints bring (multi-tenancy, offline, a second platform) are named in the brief so Sprint 0 designs for them. The Decision log holds every answer verbatim; Terms holds every domain word the answers used. Done when every section is filled.
4. **Approval** — An interview round: the summary, the roadmap, and "approve, or what changes". Record commit. Done when the owner approved and the commit exists.

A brief changes later only through its Changes section, approved by the owner at a sprint review, when a new request extends the roadmap, or when the design tool and design system are picked (`design.md`).

## Sprint 0: foundation

New products only, after the brief is approved.

1. **Stack** — The CTO builds a shortlist of two or three stacks: first the owner's templates (`~/.claude/fabreak/templates.md`) and stack profiles (`~/.claude/fabreak/stacks/`), a new stack only when the brief's constraints rule those out. Each is scored on: fit to the product's shape, the brief's constraints, who maintains it after handover, how well agents work in it (types, a fast test runner, strong conventions, a popular ecosystem, one repository), hosting and operating cost, and whether a template or profile exists. Unsettled facts go to an engineer as a read-only lookup; a question only code answers becomes a `spike`. The owner picks in the question tool: one option per stack with its reason, main risk and template or profile, the CTO's recommendation first. Done when the owner picked.
2. **Template** — When the picked stack has a template: `git clone --depth 1` into a new `mktemp -d` folder, copy every file except `.git` into the repository root, keeping each file the repository already has, delete the folder, and make one record commit `Start from the <stack> template` naming the URL, the cloned commit and each path kept. A failed clone: one line with git's error, then continue without a template. Done when the commit exists or no template applies.
3. **Design tool and design system** — A product with a UI: `design.md`, Tool, then Design system, dispatched beside the architecture TRD. Done when the designer's result is `done`, or the product has no UI.
4. **Architecture TRD** — Dispatch `fabreak:fullstack-engineer` with the brief, the stack, the profile and the instruction to write `docs/fabreak/trd/sprint-00-architecture.md` and ADR `0001-stack` (`skills/fabreak/roles/fullstack-engineer.md`, TRD). Its The actual design covers the whole roadmap's one-way doors and leaves the rest to later sprints. Then `fabreak:security-engineer` adds the system-level threat model to its Security section (`skills/fabreak/roles/security-engineer.md`, Threat model). The CTO reviews it (default kept unless a driver requires otherwise, clear seams, every one-way door with its ADR). Done when both results are `done` and the review has no gap.
5. **Approval** — An interview round: the architecture TRD's summary, the stack and each decision in plain words (what, cost, risk, how hard to reverse), and the design system's reference with its colours, type and components in one line each. Record commit of `docs/fabreak/trd/sprint-00-architecture.md`, `docs/fabreak/adr/0001-stack.md` and any other ADR, the brief with its Stack section filled, its `Design:` line included, and the design files (`design.md`). Done when the owner approved.
6. **Bootstrap** — The `bootstrap` entry; the Security Engineer's audit covers the template's dependencies. Done when bootstrap is done.

## Planning

For sprint `<NN>`, the next roadmap row.

1. **PRD draft** — Dispatch `fabreak:product-manager` with the brief, the roadmap row and the owner's words for this sprint (`skills/fabreak/roles/product-manager.md`, PRD). When the sprint has screens, the designer then writes the flows and the Screens into the draft's What section (`design.md`, Sprint screens). Done when the draft exists, with its flows and Screens when there are any.
2. **Test ideas** — Dispatch `fabreak:qa-engineer` on the PRD draft (`skills/fabreak/roles/qa-engineer.md`, Test ideas). Acceptance criteria it finds ambiguous or untestable go back to the Product Manager, or to the owner through the CTO. Done when every story has test ideas and no criterion is flagged.
3. **PRD approval** — An interview round: the PRD's summary, the stories, the design reference and its artboards when there are screens (and a new design system with its brief line), and "approve, or what changes". Record commit of the PRD, the brief when it changed, the architecture TRD when QA moved abuse cases out of it, and the design files. Done when the owner approved.
4. **Sprint TRD** — Dispatch `fabreak:fullstack-engineer` to write `docs/fabreak/trd/sprint-<NN>-<slug>.md`, the PRD's slug, with ADRs for any one-way door (`skills/fabreak/roles/fullstack-engineer.md`, TRD). Done when the result is `done`.
5. **Security, then test levels** — One after the other, since both write the sprint TRD and QA needs the abuse cases: first `fabreak:security-engineer` threat-models the sprint's design, adds abuse cases to the PRD's Test ideas and the list of what must be tested to the sprint TRD's Security section; a design problem it finds goes back to the engineer. Then `fabreak:qa-engineer` gives every test idea, abuse cases included, a level and a seam in the sprint TRD's Testing strategy. Done when both are `done`.
6. **TRD approval** — The CTO reviews the sprint TRD, then an interview round with the owner on its summary, any new decision in plain words, and the abuse cases added to the approved PRD. The sprint TRD's Status becomes `approved <date>`; record commit of the sprint TRD, its ADRs, the architecture TRD (its new Sprint TRDs row) and the PRD. Done when the owner approved.
7. **Plan** — Dispatch `fabreak:product-manager` to write `docs/fabreak/plans/sprint-<NN>-<slug>.md` (`documents.md`, Plan): every task with its `Covers:` line, and QA's e2e task last with `Agent: qa-engineer`. Record commit. Done when the plan is committed.

## Build

board.md: the permission round, then dispatch; each task runs loop.md. QA's e2e task is dispatched like any other once the tasks it depends on have merged, to `fabreak:qa-engineer` (board.md, Dispatch; `skills/fabreak/roles/qa-engineer.md`, E2e). When the last task is ticked, Review starts (board.md, Done). Done when every task is ticked.

## Replan

During Build, when something blocks the sprint and changes its PRD while plan tasks remain: a decision reversed, a story that cannot be built as written, a spike's ADR that reshapes tasks. A new idea that does not block the sprint is not a replan: it goes to the brief's roadmap (`feature`, step 1).

1. **Q&A** — The CTO asks the owner about the change only, in plain chat, until no decision is open. Done when no question is open.
2. **PRD, TRD and plan** — Dispatch `fabreak:product-manager` with the owner's answers verbatim (`skills/fabreak/roles/product-manager.md`, Replan): a dated Changes section in the PRD, the unchecked tasks rewritten, ticked ones kept, and a "Replan <date>" section listing each withdrawn task and its replacement. When the change touches the design, `fabreak:fullstack-engineer` updates the sprint TRD (an ADR for a reversed one-way door), `fabreak:security-engineer` threat-models it again when a trust boundary changes, and QA updates the test ideas and their levels in the sprint TRD's Testing strategy. The CTO shows the owner the changed sections as an interview round. Done when the owner approved.
3. **Running engineers** — An engineer still working on a withdrawn task gets one question to the owner, finish or stop; a stopped one is ended with `TaskStop` and its branch left unmerged. Done when no engineer works on a withdrawn task.
4. **Commit and continue** — Record commit of the PRD, the sprint TRD and the plan, then board.md, Dispatch, for the new tasks. Done when the commit exists and the new tasks are dispatched or waiting.

## Review

1. **Evidence** — A sprint whose TRD Testing strategy has no `e2e` and no `exploratory` idea needs no dispatch, branch or PR: the CTO runs the whole suite, every existing e2e test included, on the default branch and its summary line and exit code are the evidence. Otherwise dispatch `fabreak:qa-engineer` with `isolation: "worktree"`: it runs the full e2e suite and an exploratory session against the default branch and reports each test idea passed or failed with its evidence, committed on `sprint-<NN>-evidence` in a PR or MR (`skills/fabreak/roles/qa-engineer.md`, Sprint review). The CTO merges that PR at gate (a) alone, as a record (board.md, Record commits, step 4). Done when every e2e and exploratory test idea has a result and the evidence is merged, or the suite line stands in for them.
2. **Demo** — The CTO shows the owner, as one interview round: per user story, what was built, the evidence (e2e lines, screenshots, a preview URL when one exists), and the test ideas that failed. The owner accepts or rejects each story. A rejected story becomes a `fix` or goes back to the roadmap. Done when the owner answered for every story.

## Retro

The CTO, after the review:

1. **TRD fold** — Dispatch `fabreak:fullstack-engineer` to fold the sprint TRD into the architecture TRD (`documents.md`, Sprint TRD, the fold). Done when the result is `done`.
2. **Retro note** — Under the plan's last task, a `## Retro` section: the sprint's metrics summed from the tasks' `Metrics:` lines, what went wrong (review rounds, escalations, failed test ideas), and each lesson with where it went: `CLAUDE.md`, the stack profile at release, or a change to an agent file proposed to the owner.
3. **Brief** — Changes the sprint taught (an assumption proved wrong, a roadmap row to move) go into the brief's Changes section and are approved by the owner with the next PRD.
4. **Commit** — The PRD's and the sprint TRD's Status lines become `accepted <date>`; record commit of both TRDs, the plan, the brief and the PRD; one line to the owner naming the architecture TRD sections the fold changed. Done when the commit exists.
5. **Release** — One question in the question tool: release now (the `release` entry), or bundle with the next sprint. Done when the owner chose.
