---
name: board
description: "fabreak: open the live, read-only plan board in the preview pane; --all opens the portfolio of every repository."
argument-hint: "[--all]"
disable-model-invocation: true
---

# board

Opens the plan board: a live, read-only kanban of `docs/fabreak/plans`, served by `${CLAUDE_PLUGIN_ROOT}/scripts/plan-board.py` on 127.0.0.1. Each task's column comes from its steps (ticked in the plan, in the task's own worktree, or in the engineer's progress file; `[/]` is a step in progress, `[-]` a skipped one), its worktree (git) and its PR (`gh`, GitHub only), and the page receives every change as it happens. Each card shows its metrics (tier, review rounds, load-bearing findings, lead and work time) and the header sums them for the plan. Engineers work the tasks in their own worktrees (`${CLAUDE_PLUGIN_ROOT}/skills/fabreak/board.md`, Dispatch); this page is the live view of the plan.

With `--all` in the arguments ($ARGUMENTS), run Portfolio below instead of Steps.

## Steps

1. Root: `git rev-parse --show-toplevel`. In a task worktree that is the worktree, and the board shows the plan on its branch.
2. Port: `python3 -c 'import zlib,sys,pathlib; print(7800 + zlib.crc32(str(pathlib.Path(sys.argv[1]).resolve()).encode()) % 100)' "<root>"`. Then `curl -s http://127.0.0.1:<port>/healthz`. A reply whose `root` equals the root and whose `api` is 7 means the server is up; go to step 4. A reply with this root and any other `api`, or none, is an older server: stop only its listener, `kill $(lsof -ti tcp:<port> -sTCP:LISTEN)` (without `-sTCP:LISTEN`, `lsof` also lists the clients connected to the port, the desktop app's own network process among them), and go to step 3.
3. Start it in the background: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/plan-board.py" --root "<root>" --watch-pid $PPID`. `$PPID` is this session's Claude Code process, so the board stops when the session ends; the page's Stop button stops it sooner. Probe `/healthz` again, up to 10 times 0.3 s apart. Exit 1 from the script means another process owns the port: rerun with `--port <port+100>` and use that port from here on. No `python3` on PATH: say so in one line and go to step 5.
4. Open the pane: `navigate` to `http://127.0.0.1:<port>/`. When `navigate` reports that no pane is open, `preview_start` with the same URL, once. One screenshot. Done when the header, the four columns (Backlog, In progress, Review, Done) and the live dot reading "Live" are visible.
5. Without browser tools (plain `claude` in a terminal): print the URL and the CLI fallback from `board.md`.

## Done when

Without `--all`: the pane shows the board, or the URL and the CLI fallback are printed.

## Portfolio

`--all`: one live, read-only page across the repositories listed in `~/.claude/fabreak/repos.md`, served by the same script with `--portfolio`. Each repository is a row: the plan its board would open, Done/total, running tasks (In progress or Review), median lead and load-bearing findings. A row opens that repository's board, served by the same process. `bootstrap` and `new` add the repository they set up to `repos.md`; the owner adds others as `- /path/to/repo` lines.

1. Port 7900. `curl -s http://127.0.0.1:7900/healthz`. A reply with `"portfolio": true`, `api` 7 and a `root` that is the resolved path of `~/.claude/fabreak/repos.md` means the server is up; go to step 3. A reply with that root and any other `api`, or without `portfolio`, is an older server: stop only its listener, `kill $(lsof -ti tcp:7900 -sTCP:LISTEN)`, and go to step 2. No reply, or a reply with another `root` (a board that fell back to this port): go to step 2.
2. Start it in the background: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/plan-board.py" --portfolio --watch-pid $PPID`. Probe `/healthz` again, up to 10 times 0.3 s apart. Exit 1 from the script means another process owns the port: rerun with `--port 8000` and use that port from here on. No `python3` on PATH: say so in one line and stop. A missing `repos.md` gives an empty page that says how to fill it.
3. Open the pane as Steps, step 4, says. Done when the "Portfolio" header, the live dot reading "Live" and one row per listed repository (or the empty-list message) are visible.
4. Without browser tools: print the URL; the page opens in any browser on this machine.

Done when the pane shows the portfolio, or the URL is printed.
