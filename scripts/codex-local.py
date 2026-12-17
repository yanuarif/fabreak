#!/usr/bin/env python3
"""Locate Codex data, register the main checkout and open a board."""

import argparse
import fcntl
import os
from pathlib import Path
import subprocess
import sys


def git(*args):
    return os.fsdecode(subprocess.check_output(["git", *args])).removesuffix("\n")


def register(repos):
    # Git lists the main worktree first, even from a linked worktree.
    main = git("worktree", "list", "--porcelain", "-z").split("\0\0", 1)[0].split("\0")
    if "bare" in main or not main[0].startswith("worktree "):
        raise ValueError("Expected a main checkout")
    root = Path(main[0].removeprefix("worktree ")).resolve(strict=True)
    line = f"- {root}"
    if line.splitlines() != [line] or line.rstrip() != line:
        raise ValueError("The checkout path cannot be represented in repos.md")
    repos.parent.mkdir(parents=True, exist_ok=True)
    with repos.open("a+", encoding="utf-8") as file:
        fcntl.flock(file, fcntl.LOCK_EX)
        file.seek(0)
        text = file.read()
        if not any(row.rstrip() == line for row in text.splitlines()):
            if text and not text.endswith("\n"):
                file.write("\n")
            file.write(line + "\n")
    print(repos)


def board(args, repos):
    script = Path(__file__).resolve().with_name("plan-board.py")
    command = [sys.executable, str(script)]
    if args.all:
        command.extend(["--portfolio", "--repos", str(repos)])
    else:
        command.extend(["--root", git("rev-parse", "--show-toplevel")])
    if args.port is not None or args.all:
        command.extend(["--port", str(args.port or 7901)])
    if args.watch_pid is not None:
        command.extend(["--watch-pid", str(args.watch_pid)])
    os.execv(sys.executable, command)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("home", help="print the Codex fabreak data directory")
    commands.add_parser("register", help="add this repository to the Codex portfolio")
    view = commands.add_parser("board", help="serve the live plan board")
    view.add_argument("--all", action="store_true", help="serve the portfolio")
    view.add_argument("--port", type=int)
    view.add_argument("--watch-pid", type=int)
    args = parser.parse_args()
    if args.command == "board":
        if args.port is not None and not 1 <= args.port <= 65535:
            parser.error("--port must be between 1 and 65535")
        if args.watch_pid is not None and args.watch_pid < 1:
            parser.error("--watch-pid must be positive")
    codex_home = Path(os.environ.get("CODEX_HOME") or "~/.codex").expanduser()
    if not codex_home.is_absolute():
        parser.error("CODEX_HOME must be an absolute path")
    home = (codex_home / "fabreak").resolve()
    if args.command == "home":
        print(home)
    elif args.command == "register":
        register(home / "repos.md")
    else:
        board(args, home / "repos.md")


if __name__ == "__main__":
    try:
        main()
    except subprocess.CalledProcessError as error:
        sys.exit(error.returncode)
    except (OSError, ValueError) as error:
        sys.exit(str(error))
