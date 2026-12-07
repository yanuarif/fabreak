---
name: new
description: "fabreak entry: an empty or nearly empty repo; a product shaped from scratch."
argument-hint: "[product idea]"
disable-model-invocation: true
---

# new

Entry `new` of fabreak. The router, `${CLAUDE_PLUGIN_ROOT}/skills/fabreak/SKILL.md`, runs first: its state read with `new` as the argument, then its rules for every entry. This session is the CTO (`${CLAUDE_PLUGIN_ROOT}/agents/cto.md`). `board.md`, `loop.md`, `design.md` and `hosting.md` are in the router's folder. Another entry is `${CLAUDE_PLUGIN_ROOT}/skills/<name>/SKILL.md`. Request and flags: $ARGUMENTS

## When

An empty or nearly empty repo; a product shaped from scratch. State: no `CONTEXT.md`, no source files.

## Steps

1. **Discovery** — The CTO interviews the owner about the product idea in plain chat, in rounds, until no decision is open: who it is for, the problem, the core flows, what is out of scope, platforms, constraints, and the stack when the owner has one in mind. Each round asks every open question at once, numbered, with the CTO's recommended answer beside each. Done when the owner's answers leave no open question.
2. **Stack start**, from the owner's own files in `~/.claude/fabreak/`: `templates.md`, a table with the columns Stack (a kebab-case key), Repo (a URL `git clone` accepts) and Fits (the kind of product it is for), and `stacks/<stack>.md`, profiles written by `release`. Neither exists: one line, "No templates or stack profiles in ~/.claude/fabreak: starting empty", and the step is done. A resumed run whose `git log` has a `Start from the` commit, or whose spec already has a `## Stack` section, goes straight to the profile.
   - Template: match the stack discovery settled, or else the product it described, against each row's Stack and Fits. Up to three rows that fit become one discrete-choice question: one option per row (label: the stack; description: its Fits and URL) plus "Start empty". No row fits: one line saying so.
   - Copy: `git clone --depth 1` into a new `mktemp -d` folder, copy every file except `.git` into the repository root, keeping each file the repository already has, then delete the folder. One commit on the default branch, `Start from the <stack> template`, its body naming the URL, the cloned commit and each path kept. A failed clone: one line with git's error, then continue as "Start empty".
   - Profile, with or without a template: the profile with the picked template's stack name, or else with the name of the stack discovery settled. When discovery settled no stack, every profile is a candidate in step 3, and the approach the owner picks names the one that applies.
   - Resume: after the copy the repository has source files and no `CONTEXT.md`, which the router reads as `takeover`, so a later session resumes this run with `/fabreak:new`.
   Done when the question is answered or no fit is said, the template commit exists when one was picked, and the profile, or the candidate profiles, are ready for step 3.
3. **Approach** — The CTO proposes two or three approaches with a recommendation, built on step 2: the template's files are the starting structure, the profile's Commands, Structure and Decisions are defaults, its Gotchas are constraints; the owner may override any of them. With candidate profiles, each approach names the one it builds on. A factual question goes to the Product Manager or an engineer to look up (findings to `docs/research/`); a question only code answers goes to the `spike` entry. Done when the owner picks an approach.
4. **Design** — `design.md` when the product has screens. Done when the owner approved the canvas, or no screens was said.
5. **Spec and domain** — Dispatch `fabreak:product-manager` with the owner's answers verbatim, the picked approach, step 2's result for the `## Stack` section (the template's stack, URL and cloned commit, or "none"; the profile's name and the lines adopted, or "no profile"), and the Screens from step 4. It writes `docs/superpowers/specs/<date>-<topic>-design.md`, `CONTEXT.md` and `docs/adr/`. The CTO shows the owner the spec as an interview round (approve, or what changes); changes go back to the same agent. Commit spec, `CONTEXT.md` and ADRs on the default branch. `release` and `bootstrap` read the earliest spec, by its date prefix, that has a `## Stack` section. Done when the owner approved and the commit exists.
6. **Plan** — The same Product Manager writes `docs/superpowers/plans/<date>-<topic>.md`: small tasks, each naming its dependencies, files and seam, and for a screen the canvas URL and artboards. Commit it. Done when the plan is committed.
7. **Portfolio and bootstrap** — Add this repository to `~/.claude/fabreak/repos.md` with the commands in `bootstrap` step 6, for every repo of the product, then the `bootstrap` entry, for the first repo only. Done when `repos.md` lists the repository and, for the first repo, bootstrap is done.
8. **Build** — board.md: the permission round, then dispatch; each task runs loop.md.

## Artifacts

The template commit when one was picked, the spec (with its Stack section, and its Screens section and canvas when the product has screens), `CONTEXT.md`, `docs/adr/`, the plan, bootstrap's files, and the repository's line in `~/.claude/fabreak/repos.md`.

## Stop asking when

Discovery has no open question, the stack-start question is answered, an approach is picked, and the spec is approved.

## Done when

The plan is committed on the default branch, bootstrap is done, and every task is ticked or has a running or waiting engineer. Code is written only by an engineer.
