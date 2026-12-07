# Design

The design step puts a sprint's screens on a Claude Design canvas while its PRD is drafted, and the owner approves them with the PRD (`sprint.md`, Planning). It also runs for `spike`'s UI branch, where the artboards are the prototype's variations and the owner's pick goes to the ADR. The `fabreak:ui-ux-designer` builds the canvas; the CTO shows it to the owner. Engineers build the screens against it later.

## Steps

1. **When** — The sprint adds or changes a screen. With no screen, say so in one line and return to the entry. Done when the screens are listed or the line is said.
2. **Canvas** — Dispatch `fabreak:ui-ux-designer` with the product name, the sprint's user stories, the screens and states to draw, any design system the owner named, and, in a repository that already has screens, where its styles and components live (`agents/ui-ux-designer.md`). Done when its result carries the canvas URL and one line per artboard.
3. **Approval** — In a sprint, the canvas is approved in the PRD's approval round (`sprint.md`, Planning, step 3); a spike runs its own interview round (agents/cto.md, Questions). Either shows the canvas URL, one line per artboard, and "approve, or what changes". A change request goes back to the same designer agent (`SendMessage`) with the owner's words verbatim; it updates the same canvas. Done when the owner approves.
4. **Record** — The CTO writes into the PRD draft's What section the Screens: the canvas URL, one line per artboard (name, what it shows), and, after step 3, the approval date. A spike records the canvas URL and the picked artboard for its ADR instead. Done when the entry has that text.

## No canvas

When the designer reports that the canvas was unavailable (a terminal without the app, an account without the Design type), it writes each screen in words, and step 3's round approves the words instead.
