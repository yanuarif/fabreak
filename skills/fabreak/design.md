# Design

When the `fabreak:ui-ux-designer` works, and what the CTO does around it. How the designer works in each tool is in `skills/fabreak/roles/ui-ux-designer.md`.

The brief's Stack section names the design tool and the design system: `Design: <Claude Design | Figma | Pencil | words> · design system <reference>`. Design files the designer writes in the repository (`design/*.pen`, `docs/fabreak/design-system.md`) are documents like the PRD: written in the main checkout, uncommitted until the owner approves, then part of that approval's record commit, so engineers find them on the default branch.

## Tool

1. **When** — Sprint 0 of a product with a UI, or the first sprint with screens in a product whose brief has no `Design:` line (takeover, migrate, a product without a UI until now, a product from before fabreak 0.12). Done when the line exists, or the product has no UI.
2. **Choice** — One question in the question tool, the CTO's recommendation first, each option with its cost:
   - Claude Design — no setup; the owner reviews and comments in the browser; the design lives in the Claude account. The default.
   - Figma — when the client or the team already works in Figma; easiest to hand over. Needs the Figma MCP server and a paid Figma plan with edit access.
   - Pencil — when the design should live in the repository as `.pen` files, versioned with the code. Needs the Pencil app and its MCP server, for whoever opens the design too.
   Done when the owner picked.
3. **Setup** — Claude Design: the artifact tools are listed in this session. Figma or Pencil: `claude mcp list` shows the server connected. Anything missing goes to the owner as owner steps (board.md, Owner steps), from installing the app or adding the server to its sign-in; a server added during the session reaches this session only after `/mcp` (Figma's sign-in) or a new session, and the checklist says so. For Figma, also the file URL to write into, or the owner's yes to a new file in drafts; for Pencil, the owner creates `design/<product>.pen` in Pencil and keeps it open. When the owner cannot set up any tool, the tool is `words`. Done when the tool answers a read call, or the tool is `words`.

## Design system

After Tool, in Sprint 0 beside the architecture TRD (`sprint.md`, Sprint 0), or before the first sprint screens of a product that just got its tool. Dispatch the designer for the design system (`skills/fabreak/roles/ui-ux-designer.md`, Design system) with the brief, the stack's UI library, and in a repository that already has screens where its styles and components live. The owner approves it in that sprint's approval round (Sprint 0's approval, or the PRD approval); the CTO writes its reference into the brief's `Design:` line, an approved brief change, and record-commits it with the design files. Done when the designer's result is `done`.

## Sprint screens

During the PRD draft (`sprint.md`, Planning, step 1), when the sprint adds or changes a screen. With no screen, say so in one line and continue. With no `Design:` line yet, Tool and Design system run first.

1. **Draft** — After the Product Manager's user stories, dispatch the designer for the sprint's flows and screens (`skills/fabreak/roles/ui-ux-designer.md`, Sprint screens) with the PRD draft's path, the design tool and the design system reference. Done when its result carries the references and one line per artboard, and the PRD's What section has the flows and the Screens.
2. **Approval** — The screens are approved in the PRD's approval round (`sprint.md`, Planning, step 3): the reference, one line per artboard, and "approve, or what changes". A change request goes back to the same designer agent (`SendMessage`) with the owner's words verbatim; it updates the same design. After approval the CTO adds the approval date under Screens; the record commit carries the PRD and any design file. Done when the owner approved.

A spike's UI question dispatches the designer with the spike's question and the prototype's variations instead of a PRD: one artboard per variation, in the brief's tool, or in Claude Design when the brief has no `Design:` line yet. The spike runs its own interview round, and the owner's pick goes to its ADR.

## Design review

loop.md, step 2, for a task with a `Canvas:` line whose diff changes a screen, when the brief has a `Design:` line (a plan from before fabreak 0.12 keeps the spec check's comparison with the canvas instead). Dispatch the designer for design review (`skills/fabreak/roles/ui-ux-designer.md`, Design review) with the task, its `Canvas:` line, the engineer's worktree and its screenshot folder. Its findings are sorted with the other reviews' findings (loop.md, Sorting the findings): one whose fix is in the diff goes back to the engineer, whatever its rating. Done when the designer reported.

## Words

With the tool `words`, the designer writes the design system to `docs/fabreak/design-system.md` and each screen in words in the PRD's What section (layout top to bottom, each control and what it does, each state); a task's `Canvas:` line names `words` and the screens; design review compares the screenshots with those words. The recap says the design is in words only.
