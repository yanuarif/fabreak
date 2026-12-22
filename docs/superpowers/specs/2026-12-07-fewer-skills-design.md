# Fewer skills

Date: 2026-12-07. Version 0.14.0. Builds on `2026-12-07-model-tiers-design.md`.

## Why

fabreak had 17 skills. Three entries did the same thing with a different spec, two commands opened the same server, one entry was a step inside the sprint, and one served only client handovers the owner does not do.

## Decisions (owner, in conversation)

| # | Decision |
|---|---|
| 1 | `refactor`, `upgrade` and `docs-only` become one entry, `change`, with three kinds; each kind keeps its own spec for the spec check. `fix` stays apart. |
| 2 | `portfolio` becomes `/fabreak:board --all`. |
| 3 | `replan` becomes a section of `sprint.md`; the router sends a request that changes the running sprint's PRD there. |
| 5 | `closing` is removed, and UAT with it. E2e still runs in every sprint. |

Not taken: removing `migrate` (4); it stays for repositories still on fabreak 0.10 or earlier.

## Decided without a question

- The kind of a `change` is the request's first word (`refactor`, `upgrade`, `docs`) or read from the request, with one question when two fit.
- The plan board page's Stop message names `/fabreak:board` or `/fabreak:board --all`.
- The QA Engineer loses its Closing section; the Product Manager loses the closing note.
- 17 skills become 12.
