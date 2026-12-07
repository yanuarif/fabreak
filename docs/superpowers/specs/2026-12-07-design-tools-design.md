# Design tools, design system and design review

Date: 2026-12-07. Version 0.12.0. Builds on `2026-12-07-brief-prd-trd-design.md`.

## Why

After 0.11.0 the UI/UX Designer drew a sprint's screens on a Claude Design canvas and did nothing else. Each sprint started its look from scratch, the Product Manager wrote the user flows, nobody but the CTO compared a built screen with its artboard, and nobody owned accessibility.

## Decisions (owner, in conversation)

| # | Topic | Decision |
|---|---|---|
| 1 | Design system | Sprint 0 of a product with a UI: the designer builds one design system per product (colours, type, spacing, base components). It is living: a sprint that adds a component adds it there. The brief's Stack section links it in one line, so the owner still reads three documents. |
| 2 | PRD | The designer writes the user flows and the Screens in the PRD's What section; the Product Manager keeps the user stories and acceptance criteria. Order: stories, then flows and screens, then QA's test ideas. |
| 3 | Design review | A task with a `Canvas:` line gets a fourth review from the designer: screenshots of the built screens against the artboards. A missing screen or state, or a flow that differs, is load-bearing; a small visual difference is cosmetic. |
| 4 | Accessibility | The designer owns WCAG 2.1 AA on the design system, the canvas and in design review. QA tests keyboard and screen reader use at the sprint review. |
| 5 | Tool | Chosen per product in Sprint 0, like the stack: Claude Design (the default, no setup), Figma (when the client or the team already works in Figma), or Pencil (when the design should live in the repository as `.pen` files). |

Not taken: the designer preparing a before-and-after demo at the sprint review.

## Decided without a question

- `skills/fabreak/design.md` holds when each design step runs; `agents/ui-ux-designer.md` holds how, with one short section per tool. Nothing else names a tool.
- The design tool is a line in the brief's Stack section: `Design: <tool> · design system <URL or path>`. A product whose brief has no such line (takeover, migrate, a product built before 0.12.0) gets the tool question the first time a sprint has screens.
- A design reference is the tool's own: a canvas URL and artboard name (Claude Design), a file URL and frame name (Figma), a `design/<name>.pen` path and frame name (Pencil). The plan's `Canvas:` line carries it.
- Design files in the repository (`design/*.pen`, `docs/design-system.md`) are written in the main checkout, uncommitted until the owner approves, like the other documents; the approval's record commit carries them, so engineers find them on the default branch.
- Figma writes need a paid Figma plan with edit access to the file. Connecting Figma or Pencil is an owner step (board.md, Owner steps).
- For design review the engineer saves one screenshot per artboard's screen and state into the worktree's private git folder (`git rev-parse --git-path fabreak-screens`), never committed; the designer reads them there.
- The design review runs in parallel with the code review, the spec check and the security review. A diff with no screen change skips it.
- A fourth value, `words`, covers a session where no tool can be set up: the design system in `docs/design-system.md`, the screens in words in the PRD.
- A plan from before 0.12 (no `Design:` line in the brief) keeps the spec check's comparison with the canvas; design review starts with the first sprint after the tool is picked.
- Screenshots come from Playwright (`npx playwright screenshot`, or a short script for a state) or the simulator; QA's accessibility evidence comes from a scripted keyboard run and axe-core, and a real screen reader pass is an optional owner check.

## Not covered

- A designer reviewing a built screen in a real browser itself: it reads the engineer's screenshots.
- Exporting a design system to code tokens automatically. The engineer reads the tokens from the tool.
