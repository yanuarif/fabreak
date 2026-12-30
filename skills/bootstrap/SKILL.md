---
name: bootstrap
description: "fabreak entry: a repo needs CLAUDE.md, pre-commit, branch protection, and CI when wanted."
argument-hint: "[request]"
disable-model-invocation: true
---

# bootstrap

Entry `bootstrap` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `bootstrap` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

A repo needs `CLAUDE.md`, pre-commit and branch protection, and CI when the owner wants it: the first repo of a new product, a takeover, or an existing repo that lacks them. Runs once per repo; a second run fills only what is missing, which also lists a repository set up before the portfolio in `repos.md`. A repo that started from a template (`sprint.md`, Sprint 0) may already have some of these files: each step checks for its file first and fills only what is missing, and the CI question is asked only when no CI file exists.

## Steps

1. **Questions** — The CTO asks, in one message with the question tool: write a CI workflow or not (only when no CI file exists), and a weekday `triage` run (with its time) or none. Done when both are answered.
2. **Files** — The permission round (board.md), then one `fabreak:fullstack-engineer` (board.md, Dispatch) on the branch `bootstrap`, then loop.md from step 2 (without a remote, the CTO runs `git -C "$main" merge --ff-only bootstrap` on the default branch instead, board.md, Record commits). The engineer writes:
   - `CLAUDE.md`, short and plain: build, test, run and lint commands, the host's PR or MR rules, any stack-specific verification hook (named so the engineer's verify step finds it), the exclusion of `.claude/worktrees/` from the test runner, and the line `Every development request starts with /fabreak`. When the brief's Stack section names a stack profile, its Commands and Gotchas are the starting lines, checked against the repo before they are written.
   - An `E2E` section in `CLAUDE.md`, when the repo has e2e tests or its architecture TRD plans them: the command for one file and for the full suite; the rule `On a PR or MR run only the e2e files that cover the change; run all of them when a shared path changes, and always at the sprint review and before a release`; and the shared paths by name, read from the code (the app shell, the core module, global styles, server-wide middleware or headers, templates, the e2e helpers). Without code yet, leave it out: QA's first e2e task writes it.
   - CI, when the owner chose it: one workflow that runs lint, the unit and integration tests and the build on every PR or MR, with the full e2e suite in a separate job started by hand or by a release tag, in the host's format (hosting.md): `.github/workflows/ci.yml`, `.gitlab-ci.yml` or `bitbucket-pipelines.yml`. Without CI: `CLAUDE.md` gets the line `No CI: the engineer's local verify run stands in for CI green`.
   - Pre-commit: a hook that runs the lint and the unit and integration test commands from `CLAUDE.md`, never e2e. With `package.json`, husky plus lint-staged; otherwise `.githooks/pre-commit`, enabled with `git config core.hooksPath .githooks`.
   - Triage none: `CLAUDE.md` gets the line `Triage is manual: run /fabreak:triage`, and a later `bootstrap` does not ask again.
   Done when the branch is merged and the engineer's evidence shows the hook running on a commit.
3. **Owner steps** — board.md, Owner steps: branch protection (hosting.md, Branch protection), CI secrets when CI was written, any store or deploy credential. Done when the owner reports each one done.
4. **Scheduled triage** — When the owner chose a weekday run, in the desktop app: a scheduled task with the app's scheduled-tasks tool, cron `<minute> <hour> * * 1-5` in local time, task id `fabreak-triage-<repository folder name>`, and a prompt that names the repository's absolute path and runs `/fabreak:triage` there. It runs while the app is open, or at its next launch. Without the app: the manual line from step 2 instead. Done when the scheduled task exists or `CLAUDE.md` has the manual line.
5. **CI check** — With CI: a pushed branch shows a status. Done when it does, or when there is no CI.
6. **Portfolio** — Add the repository's main checkout to `~/.claude/fabreak/repos.md`, the list `/fabreak:board --all` reads. The common git folder's parent is the main checkout, also inside a task worktree, and the line is added only once:

   ```bash
   root="$(cd "$(git rev-parse --path-format=absolute --git-common-dir)/.." && pwd)"
   mkdir -p ~/.claude/fabreak && touch ~/.claude/fabreak/repos.md
   grep -qxF -- "- $root" ~/.claude/fabreak/repos.md || printf -- '- %s\n' "$root" >> ~/.claude/fabreak/repos.md
   ```

   Done when `grep -qxF -- "- $root" ~/.claude/fabreak/repos.md` exits 0.

## Artifacts

`CLAUDE.md`, the CI file when the owner chose CI, the pre-commit config, and the repository's line in `~/.claude/fabreak/repos.md`, outside the repository.

## Stop asking when

The CI and triage questions are answered and the owner's checklist has every value it needs.

## Done when

CI runs on a pushed branch (or `CLAUDE.md` records that the repo has none), the hook runs on a commit, a direct push to the default branch is rejected, the triage choice is in place, and `repos.md` lists the repository.
