# Contributing

fabreak is a set of Markdown files: agents under `agents/`, the router and entries under `skills/`. Changes are small and reviewable.

## Before a pull request

1. Enable the pre-commit hook once per clone:

   ```bash
   git config core.hooksPath .githooks
   ```

2. Run the same checks CI runs:

   ```bash
   bash scripts/check-forbidden-words.sh --all
   bash tests/forbidden-words.test.sh
   bash tests/task-worktree.test.sh
   python3 -m unittest tests/test_plan_board.py
   claude plugin validate --strict .
   ```

3. Keep `skills/fabreak/SKILL.md` under 1,500 tokens. Anything an entry needs goes into that entry's `skills/<entry>/SKILL.md`, not the router. An entry file keeps the opening paragraph that points at the router, and `disable-model-invocation: true`: only the owner types `/fabreak:<entry>`; the router reaches an entry by reading its file.

## Writing rules

- English only, in every file.
- Examples use fictional generic projects: "a todo API", "a legacy invoicing app". No real project, client, organization or person names, no home paths, no private links.
- One source of truth per rule: how a role works lives in its `agents/<role>.md`; when and in what order lives in the entry or in `skills/fabreak/*.md`. An entry points at an agent's section instead of repeating it.
- fabreak depends on no other skill plugin. Claude Code's built-in skills (`code-review`, `security-review`, `update-config`) are the only skills it invokes.
- Write for a reader on the team: plain words, positive phrasing, and every step ends on a completion criterion ("Done when ...").
- An agent file stays readable in one sitting and ends with its result format.

## The forbidden-word guard

`scripts/forbidden-words.sha256` holds SHA-256 hashes of words that must never appear in this repo. To add one, run the helper with the word on the command line; the word itself is never written to a file:

```bash
scripts/forbidden-words-add.sh "some-private-name"
```

A commit that contains a listed word is rejected by the hook; CI rejects it again.

## Dry runs

Changes to the router or an entry are checked against the fixtures under `tests/fixtures/` (see its README) and recorded in `docs/dry-runs.md`.
