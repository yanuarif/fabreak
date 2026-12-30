# Shared router

## Read the state

Run these lookups from the repository root, in order, before choosing an entry. Keep the results; entries reuse them.

1. Check committed files with `git cat-file -e <ref>:<path>` against `origin/<default>` after fetch when remote, else `<default>`. Look for `docs/fabreak/brief.md` and `docs/fabreak/trd/sprint-00-architecture.md`. Without the new brief, check for legacy layouts (`migrate`, When) at `docs/brief.md`, `docs/trd.md`, `docs/trd/sprint-00-architecture.md`, `CONTEXT.md`, `docs/superpowers/` and `prd/legacy-*.md` under either docs root. Sprint under review means the newest `docs/fabreak/prd/sprint-*.md` reads `Status: approved` and its plan is all ticked.
2. Test suite absent without a test script or config. Check default-branch CI (hosting.md). With no remote or no CI run listed, run the suite without e2e once at the repository root and keep its summary. Exclude nested task worktrees from test discovery.
3. Open plan: `grep -rl '^- \[ \]' docs/fabreak/plans 2>/dev/null`. For legacy layouts check the source plans in `migrate` instead.
4. Task worktree: `"<package>/scripts/task-worktree.sh" <default>` exits 0 (default branch: hosting.md); any other exit is no match.
5. The entry, when one was named: by its command `/fabreak:<entry>`, or as the first argument of `/fabreak` or `$fabreak`; a first word `refactor`, `upgrade` or `docs` names `change` with that kind. Flags: `--grill` (new, feature): the CTO challenges each Q&A answer before accepting it. `--release` (fix): the release branch first, then a backport.

Rows are read top-down; the first match wins.

| State | Entry |
|---|---|
| Legacy layout | migrate, whatever entry was named (its step 1 may let open tasks finish first). |
| Brief, no architecture TRD, the named entry is not spike or bootstrap | new, resuming at Sprint 0. |
| Open plan, the request blocks the running sprint and changes its PRD | sprint.md, Replan, whatever entry was named, in a task worktree too. |
| Entry named | That entry. Name any open plan in one line first, with its unchecked task count. |
| Task worktree | Check handoff.md for existing work before continuing this branch in loop.md. |
| The request is a bug | fix |
| The request is a refactor, an upgrade or docs only | change |
| Open plan or sprint under review, the request is new behaviour | feature, step 1 only: the request goes to the brief's roadmap for a later sprint. Then the Open plan or Sprint under review row below, so the running sprint keeps its scope. |
| Open plan | Show the board, then the permission round and dispatch for the unchecked tasks (board.md). |
| Sprint under review | sprint.md, Review, then Retro. |
| No brief, no source files | new |
| No brief, source files present | takeover |
| Brief, the request is new behaviour | feature |

When two entries fit, ask the owner to choose. With no match, ask what they want to work on.

Read `<package>/skills/<name>/SKILL.md` for the chosen entry, starting at When if present. Its router step is already done. Keep the original request and flags. Other explicit entries include `spike` (time-boxed feasibility), `bootstrap` (repo setup), `release` (all tasks Done, default green), `triage` (sort issues, red builds or intake) and `board` (show plan).

## Rules for every entry

- Plan before code. Exceptions: fix and change.
- One task = one engineer dispatch = one worktree = one PR or MR.
- The engineer never reviews its own work: review is the CTO's `code-review` run and spec check, the Security Engineer, and the designer for screens (loop.md, Review).
- Only the CTO talks to the owner and edits the plan; specialists return `needs-owner` with their questions (agents/cto.md, Rules).
- Documents: the brief (CTO), one PRD per sprint (Product Manager), the architecture TRD from Sprint 0 and one sprint TRD per sprint (Fullstack Engineer), ADRs for reference, one plan per sprint; templates in `documents.md`. The owner reads the brief, the PRD and the sprint TRD. A sprint is one PRD, not a time box (`sprint.md`).
- Verification evidence is command output: the runner's summary line and its exit code, printed verbatim.
- Steps only a human can take go to the owner as a checklist (board.md, Owner steps).
- The durable record is the plan in git: a task is ticked when its PR merges; replans, archived spikes and wrong task splits are recorded there. Every commit the CTO makes is a record commit (board.md): it lands on the remote's default branch at once.
- Work that belongs to another entry switches to that entry's file. An entry ends only when its "Done when" holds; an unmet line is named to the owner, never skipped.
