# Design

The design step puts the screens of the chosen approach on a Claude Design canvas, and the owner approves them before the spec is written. It runs for `new` and `feature` once the owner has picked an approach, and for `spike`'s UI branch, where the artboards are the prototype's variations and the owner's pick goes to the ADR instead of a spec. The `fabreak:ui-ux-designer` builds the canvas; the CTO shows it to the owner. Engineers build the screens against it later.

## Steps

1. **When** — The change adds or changes a screen. With no screen, say so in one line and return to the entry. Done when the screens are listed or the line is said.
2. **Canvas** — Dispatch `fabreak:ui-ux-designer` with the feature or product name, the approach the owner picked, the screens and states to draw, any design system the owner named, and, in a repository that already has screens, where its styles and components live (`agents/ui-ux-designer.md`). Done when its result carries the canvas URL and one line per artboard.
3. **Approval** — An interview round (agents/cto.md, Questions): the canvas URL, one line per artboard, and "approve, or what changes". A change request goes back to the same designer agent (`SendMessage`) with the owner's words verbatim; it updates the same canvas. Done when the owner approves.
4. **Record** — The Product Manager's spec gets a **Screens** section: the canvas URL, one line per artboard (name, what it shows), and the approval date. A spike records the canvas URL and the picked artboard for its ADR instead. Done when the entry has that text.

## No canvas

When the designer reports that the canvas was unavailable (a terminal without the app, an account without the Design type), it writes each screen in words, and step 3's round approves the words instead.
