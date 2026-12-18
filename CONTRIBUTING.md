# Contributing

Claude role entry points and the shared CTO live under `agents/`, specialist instructions under `skills/fabreak/roles/`, the shared router in `skills/fabreak/routing.md`, entries under `skills/`, and the Codex adapter in `codex/fabreak/`. Keep client-specific setup in the adapter. Include new runtime resources in `scripts/install-codex.py`. Keep the protocol in `skills/fabreak/handoff.md` and Git storage in `scripts/handoff.py`. Changes are small and reviewable.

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
   python3 -B -m unittest discover -s tests
   claude plugin validate --strict .
   (cd tests/fixtures/legacy-no-context && node --test)
   ```

3. Keep `skills/fabreak/SKILL.md` and `routing.md` together under 1,500 tokens. Anything an entry needs goes into that entry's `skills/<entry>/SKILL.md`, not the router. A Claude entry file keeps the opening paragraph that points at the router, and `disable-model-invocation: true`: only the owner types `/fabreak:<entry>`; the router reaches an entry by reading its file.

## Writing rules

- English only, in every file.
- Examples use fictional generic projects: "a todo API", "a legacy invoicing app". No real project, client, organization or person names, no home paths, no private links.
- One source of truth per rule: how a role works lives in its `skills/fabreak/roles/<role>.md`; when and in what order lives in the entry or in `skills/fabreak/*.md`. An entry points at an agent's section instead of repeating it.
- fabreak depends on no other skill plugin. Claude Code's built-in skills (`code-review`, `security-review`, `update-config`) are the only skills it invokes.
- Write for a reader on the team: plain words, positive phrasing, and every step ends on a completion criterion ("Done when ...").
- Each specialist guide ends with its Result format. Register each new section and its dependencies in `scripts/instructions.py`. Keep the job table in `agents/cto.md` in sync and test both providers.

## The forbidden-word guard

`scripts/forbidden-words.sha256` holds SHA-256 hashes of words that must never appear in this repo. To add one, run the helper with the word on the command line; the word itself is never written to a file:

```bash
scripts/forbidden-words-add.sh "some-private-name"
```

A commit that contains a listed word is rejected by the hook; CI rejects it again.

## Dry runs

Changes to the router or an entry are checked against the fixtures under `tests/fixtures/` (see its README) and recorded in `docs/dry-runs.md`. For handoff changes, check the README installation from a path with spaces. Test both directions in disposable fixture clones, including mid-step edits and the single-item stop. Record simulated host actions and real client sessions separately.
