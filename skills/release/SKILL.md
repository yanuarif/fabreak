---
name: release
description: "fabreak entry: the owner chose to release at a sprint review, and the default branch is green."
argument-hint: "[version]"
disable-model-invocation: true
---

# release

Entry `release` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `release` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `documents.md`, `sprint.md`, `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

The owner chose "release now" at a sprint review (`sprint.md`, Review), or asks for a release: every task of the released sprints is ticked and the default branch is green, its CI or a local suite run when it has no CI (state check 2). Otherwise the one question: release anyway, or wait.

## Steps

1. **Release task** — The permission round (board.md), then one `fabreak:fullstack-engineer` with this brief: from a clean checkout of the default branch, run the whole suite, the full e2e suite included, and every target's build and write the summary lines and exit codes to `evidence/<version>/verification.txt`; bump the version where the stack keeps it; add the `CHANGELOG.md` entry `fabreak:product-manager` wrote from the accepted PRDs' user stories and the merged PR or MR titles since the last tag (the CTO dispatches the Product Manager first and passes its text). Then loop.md from step 2; the Security Engineer's audit covers the whole default branch, and any critical or high advisory goes to the owner before the merge. Done when the release PR or MR is merged.
2. **Owner steps** — Store, deploy or publish steps: board.md, Owner steps. The CTO writes what the owner reports into `evidence/<version>/release-notes.md` and commits it. Done when the owner reports each step done.
3. **Tag** — `git tag -a v<version>` on the merged commit, after the owner steps, and push the tag. Done when the tag exists on the remote, or locally without a remote.
4. **Stack profile** — `~/.claude/fabreak/stacks/<stack>.md`, read by the next product's Sprint 0 (`sprint.md`).
   - Name: the template's stack in the brief's Stack section, when that section names a template; otherwise a kebab-case name of language, framework and datastore (`python-django-postgres`). An existing profile there that names the same stack under another spelling is reused. State the name in one line.
   - Read `CLAUDE.md` (commands, the verification hook, every gotcha or warning line), the top two folder levels from `git ls-files`, and `docs/fabreak/adr/` (each decision and the alternative it beat).
   - `mkdir -p ~/.claude/fabreak/stacks`, then write four sections, `## Commands`, `## Structure`, `## Decisions`, `## Gotchas`, under `# Stack profile: <stack>` and a `Sources:` list. An existing profile is merged: its lines stay, a line this repository contradicts is replaced, new lines are added, and `Sources:` gains `<repository folder name> <version>, <date>`, the one line that names a repository.
   - Write only stack facts, true for any product on this stack: a line that names the product, its client or its domain, or holds a secret, a host name, a deployment URL or an environment value, stays out.
   Done when the profile has this release's source line and the release report states the name and how many lines were added and replaced.
5. A hotfix after the tag: the `fix` entry with `--release`.

## Artifacts

`evidence/<version>/`, the changelog entry, the tag, and the stack profile outside the repository.

## Stop asking when

The owner has reported the owner steps done.

## Done when

The tag exists on the default branch, `evidence/<version>/` is committed, the owner's steps are reported done, and the stack profile carries this release's source line.
