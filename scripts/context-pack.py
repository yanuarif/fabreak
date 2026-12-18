"""Print a task and matching source lines from one verified Git commit as JSON."""

import argparse
import json
from pathlib import Path
import re
import runpy
import subprocess

IDENTIFIER = re.compile(r"\b(?:US|T|AC|S)\d+(?:\.\d+)?\b")
STORY = re.compile(r"^### (US\d+)\b")


def git(*args):
    return subprocess.check_output(["git", "--no-replace-objects", "--literal-pathspecs", *args])


def document(commit, name):
    path = Path(name)
    if (not name.startswith("docs/") or str(path) != name or path.suffix != ".md"
            or ".." in path.parts or any(ord(c) < 32 for c in name)):
        raise ValueError(f"Expected a repository-relative Markdown file in docs/: {name!r}")
    entry = git("ls-tree", "-z", "--full-tree", commit, "--", name)
    if not entry.startswith((b"100644 blob ", b"100755 blob ")) or entry.count(b"\0") != 1:
        raise ValueError(f"Expected a single regular file at the supplied commit: {name}")
    blob = entry.split(b"\t", 1)[0].split()[-1].decode("ascii")
    return git("cat-file", "blob", blob).decode("utf-8")


def unique_task(tasks, number):
    matches = [task for task in tasks if task["number"] == number]
    if len(matches) != 1:
        raise ValueError(f"Expected one Task {number}, found {len(matches)}")
    return matches[0]


def excerpts(text, wanted):
    """Select exact ID hits and whole matching user stories, retaining line numbers."""
    story = False
    for number, line in enumerate(text.splitlines(), 1):
        if re.match(r"^#{1,3} ", line):
            heading = STORY.match(line)
            story = bool(heading and heading[1] in wanted)
        if story or wanted.intersection(IDENTIFIER.findall(line)):
            yield number, line


def pack(commit, plan, number, sources):
    if number < 1 or not re.fullmatch(r"[a-f0-9]{40}(?:[a-f0-9]{24})?", commit):
        raise ValueError("Supply a positive task number and a full verified commit SHA")
    if git("cat-file", "-t", commit).strip() != b"commit":
        raise ValueError("Expected a commit")
    parse = runpy.run_path(str(Path(__file__).with_name("plan-board.py")))["parse_plan"]
    original = document(commit, plan)
    tasks = parse(original, include_source=True)["tasks"]
    task = unique_task(tasks, number)
    raw = "".join(original.splitlines(keepends=True)[task["line"] - 1:task["end"]])
    warnings = []
    dependencies = []
    for dep in task["depends"]:
        other = unique_task(tasks, dep)
        dependencies.append({key: other[key] for key in ("number", "title", "status", "line")})
    covers = re.findall(r"^Covers:[ \t]*(.*)$", task["body"], re.M)
    wanted = set(IDENTIFIER.findall(" ".join(covers)))
    if len(covers) != 1 or not wanted:
        warnings.append("Missing or nonstandard Covers. Read the full referenced PRD and TRDs.")
    if not sources:
        warnings.append("No source documents supplied. Read the referenced specs directly.")
    hits = {}
    matched = set()
    for path in dict.fromkeys(sources):
        hits[path] = list(excerpts(document(commit, path), wanted))
        for _, line in hits[path]:
            matched.update(IDENTIFIER.findall(line))
    if wanted - matched:
        warnings.append("Resolve unmatched IDs in the original documents before proceeding.")
    return dict(commit=commit, plan=plan, line=task["line"], task=raw,
                ui=bool(re.search(r"^Canvas:", task["body"], re.M)), dependencies=dependencies,
                excerpts=hits, unmatched=sorted(wanted - matched), warnings=warnings)


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--commit", required=True)
    parser.add_argument("--plan", required=True)
    parser.add_argument("--task", type=int, required=True)
    parser.add_argument("--source", action="append", default=[], help="repeat for each PRD, TRD or ADR")
    args = parser.parse_args()
    try:
        data = pack(args.commit, args.plan, args.task, args.source)
    except (ValueError, OSError, subprocess.CalledProcessError) as error:
        parser.error(str(error))
    print(json.dumps(data, ensure_ascii=False))


if __name__ == "__main__":
    main()
