#!/usr/bin/env python3
"""Private local checkpoints. The caller reconciles plans, diffs and host state."""

import fcntl
import json
import os
from datetime import datetime, timezone
from pathlib import Path
import re
import secrets
import stat
import subprocess
import sys
import tempfile


# Start describes the assignment. Save patches its progress, never its identity.
ASSIGNMENT = dict(entry="", title="", base="", flags=[], plan=None, task=None, brief=None,
                  acceptance=[], spec=None, previous=None)
PROGRESS = dict(role="cto", phase="dispatch", step=0, next="", questions=[], findings=[],
                notes=[], limits=[], review="pending", reviews=0, load_bearing=0, fix_rounds=0,
                check=None, pr=None, metrics=None, merge=None)
BINDING = dict(worktree=None, branch=None, git_dir=None, head=None)
SYSTEM = {"id", "schema", "rev", "token", "provider", "updated"}
PHASES = ("dispatch", "build", "review", "fix", "merge", "record", "done")
RECORDING = {"record", "done"}
UNBOUND = ("role", "next", "questions", "notes", "limits", "metrics")
CLOSING = ("phase", "next", "questions", "notes", "metrics")
LIMIT = 65536


def require(ok, message):
    if not ok:
        raise ValueError(message)


def text(value):
    return isinstance(value, str) and value.strip() and "\0" not in value


def oid(value):
    return text(value) and re.fullmatch("[a-f0-9]{40}([a-f0-9]{24})?", value)


def work_id(value):
    require(text(value) and re.fullmatch("[a-f0-9]{32}", value), "Invalid ID")
    return value


def git(*args, cwd=None):
    result = subprocess.run(["git", "--no-optional-locks", "--literal-pathspecs", *args],
                            cwd=cwd, capture_output=True, text=True)
    require(result.returncode == 0, f"Cannot verify Git {args[0]}")
    return result.stdout.removesuffix("\n")


def branch_name(value):
    require(text(value) and not value.startswith("-"), "Invalid branch name")
    git("check-ref-format", "refs/heads/" + value)


def names(keys):
    return ", ".join(sorted(map(str, keys)))


def validate(r, name):
    fields = SYSTEM | ASSIGNMENT.keys() | PROGRESS.keys() | BINDING.keys()
    require(r.keys() == fields, "Unknown or incomplete checkpoint: unknown "
            f"{names(r.keys() - fields) or 'none'}; missing {names(fields - r.keys()) or 'none'}")
    require(type(r["schema"]) is int and r["schema"] == 1, "Unsupported schema")
    require(work_id(r["id"]) == name, "Wrong checkpoint ID")
    work_id(r["token"])
    require(r["provider"] in ("claude", "codex"), "Expected claude or codex")
    for key in ("title", "next", "role", "review", "updated"):
        require(text(r[key]), f"Invalid {key}")
    datetime.strptime(r["updated"], "%Y-%m-%dT%H:%M:%SZ")
    for key in ("rev", "step", "reviews", "load_bearing", "fix_rounds"):
        require(type(r[key]) is int and r[key] >= (1 if key == "rev" else 0), f"Invalid {key}")
    for key in ("flags", "acceptance", "questions", "findings", "notes", "limits"):
        require(isinstance(r[key], list) and all(map(text, r[key])), f"Invalid {key}")
    for key in ("spec", "metrics", "merge", "pr"):
        require(r[key] is None or text(r[key]), f"Invalid {key}")
    if r["previous"] is not None:
        require(work_id(r["previous"]) != name, "Cannot link a stage to itself")

    branch_name(r["base"])
    if r["entry"] == "task":
        plan = r["plan"]
        require(text(plan) and not Path(plan).is_absolute() and str(Path(plan)) == plan
                and ".." not in Path(plan).parts and plan.endswith(".md"), "Invalid plan path")
        require(type(r["task"]) is int and r["task"] > 0 and r["brief"] is None
                and not r["previous"], "Invalid plan task")
    else:
        require(r["entry"] in ("fix", "change") and text(r["brief"]) and r["acceptance"]
                and r["plan"] is None and r["task"] is None, "Invalid standalone brief")

    check = r["check"]
    if check is not None:
        require(isinstance(check, dict) and check.keys() == {"summary", "exit_code", "head"}
                and text(check["summary"]) and type(check["exit_code"]) is int
                and oid(check["head"]), "Invalid check: expected an object with summary "
                "(text), exit_code (integer) and head (the full tested commit SHA)")
    if r["worktree"] is None:
        require(all(r[key] is None for key in BINDING), "Incomplete worktree identity")
        require(all(r[k] == v for k, v in PROGRESS.items() if k not in UNBOUND),
                "Bind branch and worktree before leaving dispatch. Until then save only "
                + names(UNBOUND))
    else:
        branch_name(r["branch"])
        for key in ("worktree", "git_dir"):
            path = r[key]
            require(text(path) and Path(path).is_absolute() and ".." not in Path(path).parts
                    and str(Path(path)) == path, f"Invalid {key}")
        require(oid(r["head"]), "Invalid HEAD")
    require(r["phase"] in PHASES,
            f"Invalid phase {r['phase']!r}. Expected one of: {', '.join(PHASES)}")
    require((r["phase"] in RECORDING) == bool(r["merge"]) and
            (not r["merge"] or r["worktree"]), "Recording requires a bound, confirmed merge")


def worktrees():
    # Git quotes paths in the line format. NUL framing preserves spaces and quotes.
    for block in git("worktree", "list", "--porcelain", "-z").split("\0\0"):
        if block:
            yield {key: value for key, _, value in
                   (field.partition(" ") for field in block.split("\0"))}


def progress_file(directory):
    path = directory / "fabreak-steps.md"
    require(not path.is_symlink(), "Redirected progress file")
    return str(path) if path.is_file() else None


def probe(*args):
    result = subprocess.run(["git", "--no-optional-locks", *args], capture_output=True, text=True)
    return result.stdout.strip() if result.returncode == 0 else None


def integrated(base, branch):
    """True when the branch holds nothing the base lacks: no open work to hint at."""
    ref = "refs/heads/" + branch
    if branch == re.sub(r"^refs/(heads|remotes/[^/]+)/", "", base):
        return True  # The local copy of the default branch.
    own = probe("rev-list", "--count", f"{base}..{ref}")
    if own is None:
        return False
    if own == "0":  # A branch cut from the current base is new work. One left behind is stale.
        return probe("rev-parse", ref) != probe("rev-parse", base)
    # A squash merge leaves no ancestry: look for the base commit that already held the branch.
    since = probe("rev-list", "--first-parent", "-n", "200", f"{ref}..{base}") or ""
    for commit in [base, *since.splitlines()[1:]]:
        merged = probe("merge-tree", "--write-tree", commit, ref)  # Fails on conflict or old Git.
        if merged and merged == probe("rev-parse", commit + "^{tree}"):
            return True
    return False


def unfinished(text):
    return bool(re.search(r"^\s*- \[[ /]\]", text, re.M)) or not re.search(r"^\s*- \[.\]", text, re.M)


def hints(common):
    """Open work only: finished plans and branches already in the base are left out."""
    branches = git("for-each-ref", "--format=%(refname:strip=2)", "refs/heads").splitlines()
    base = git("for-each-ref", "--format=%(symref)", "refs/remotes/origin/HEAD")
    if not base:
        base = "refs/heads/main" if "main" in branches else next(worktrees()).get("HEAD")
    plans = []
    if base and base.strip("0"):
        markers = git("ls-tree", "-z", "--name-only", "--full-tree", base, "--",
                      "docs/fabreak", "docs/brief.md").split("\0")
        legacy = "docs/fabreak" not in markers and "docs/brief.md" in markers
        folder = "docs/plans" if legacy else "docs/fabreak/plans"
        files = git("ls-tree", "-rz", "--name-only", "--full-tree", base, "--", folder)
        plans = [p for p in files.split("\0")
                 if p.endswith(".md") and unfinished(git("show", f"{base}:{p}"))]
        closed = {b for b in branches if integrated(base, b)}
        branches = [b for b in branches if b not in closed]
    else:
        closed = set()
    linked = common / "worktrees"
    require(not linked.is_symlink(), "Redirected Git worktrees")
    directories = [common] + [p for p in linked.glob("*") if not p.is_symlink()
                              and checked_out(p) not in closed]
    return dict(branches=branches, plans=plans,
                progress=[p for d in directories if (p := progress_file(d))])


def checked_out(directory):
    head = directory / "HEAD"
    if head.is_symlink() or not head.is_file():
        return None
    return head.read_text().strip().removeprefix("ref: refs/heads/")


def inspect(common, r):
    if not r["worktree"]:
        return {}
    path = Path(r["worktree"])
    branch = "refs/heads/" + r["branch"]
    trees = list(worktrees())
    require(all(w["worktree"] == str(path) for w in trees if w.get("branch") == branch),
            "Branch registered in a different worktree")
    registered = [w for w in trees if w["worktree"] == str(path)]
    if not path.exists() and not path.is_symlink():
        return {"missing": True}
    require(len(registered) == 1 and path.resolve() == path, "Unregistered or redirected worktree")
    tree = registered[0]
    require(tree.get("branch") == branch, "Worktree branch changed")
    pointer = path / ".git"
    require(pointer.is_file() and not pointer.is_symlink(), "Invalid worktree pointer")
    root, directory, top, head = git("rev-parse", "--path-format=absolute", "--git-common-dir",
                                     "--absolute-git-dir", "--show-toplevel", "HEAD", cwd=path).splitlines()
    private = Path(directory)
    require(Path(root) == common and private.parent == common / "worktrees"
            and private.resolve() == private and Path(top) == path
            and r["git_dir"] in (None, directory), "Worktree identity changed")
    # Before first binding there is no saved private directory to compare.
    backlink = private / "gitdir"
    require(backlink.is_file() and not backlink.is_symlink()
            and (private / backlink.read_text().removesuffix("\n")).resolve() == pointer,
            "Worktree pointer and Git backlink disagree")
    require(git("symbolic-ref", "HEAD", cwd=path) == branch and head == tree["HEAD"],
            "Checkout branch or HEAD differs from registration")
    status = git("-c", "core.fsmonitor=false", "status", "--porcelain=v1", "-uall", cwd=path)
    return dict(worktree=str(path), git_dir=directory, branch=r["branch"], head=tree["HEAD"],
                progress=progress_file(private), status=status.splitlines())


def decode(raw):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs), "Duplicate field")
        return obj

    require(len(raw) <= LIMIT, "Checkpoint too large")
    obj = json.loads(raw, object_pairs_hook=unique)
    require(isinstance(obj, dict), "Expected a JSON object")
    return obj


def read(path):
    info = path.lstat()
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.getuid()
            and not info.st_mode & 0o077, "Expected a private checkpoint file")
    with os.fdopen(os.open(path, os.O_RDONLY | os.O_NOFOLLOW), "rb") as source:
        record = decode(source.read(LIMIT + 1))
    record.setdefault("limits", [])  # Records written before 0.20.0 have none.
    validate(record, path.stem)
    return record


def write(path, record):
    validate(record, path.stem)
    data = json.dumps(record).encode()
    require(len(data) <= LIMIT, "Checkpoint too large")
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as tmp:
        try:
            tmp.write(data)
            tmp.flush()
            os.fsync(tmp.fileno())
            os.replace(tmp.name, path)
        finally:
            Path(tmp.name).unlink(missing_ok=True)
    return record


def start(store, provider, patch, parent_rev=None, parent_token=None):
    require(patch.keys() <= ASSIGNMENT.keys() | PROGRESS.keys(), "Invalid start fields")
    require(patch.get("phase", "dispatch") == "dispatch", "Start before dispatch")
    r = dict(ASSIGNMENT, **PROGRESS, **BINDING)
    r.update(patch)
    r.update(provider=provider, id=secrets.token_hex(16), rev=1, schema=1,
             token=secrets.token_hex(16), updated=now())
    validate(r, r["id"])
    records = [read(p) for p in store.glob("*.json")]
    if r["plan"]:
        entry = git("ls-tree", "-z", "--full-tree", "refs/heads/" + r["base"], "--", r["plan"])
        require(entry.startswith(("100644 blob ", "100755 blob "))
                and entry.endswith("\t" + r["plan"] + "\0"), "Expected a regular plan on the base branch")
        for old in records:
            require((r["plan"], r["task"]) != (old["plan"], old["task"]),
                    f"Resume existing task {old['id']}")
    if r["previous"]:
        parent = next((o for o in records if o["id"] == r["previous"]), None)
        require(parent and parent["entry"] == r["entry"] and parent["merge"],
                "Expected a merged previous stage")
        require(parent_rev == str(parent["rev"]), "Stale or missing parent revision")
        require(provider == parent["provider"] and parent_token == parent["token"],
                "Expected current parent writer")
        require(all(o["previous"] != r["previous"] for o in records), "Stage already started")
    else:
        require(parent_rev is None and parent_token is None, "Unexpected parent credentials")
    return write(store / (r["id"] + ".json"), r)


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def save(common, store, r, patch):
    allowed = PROGRESS.keys() | {"branch", "worktree"}
    require(patch, "Empty patch. Fields: " + names(allowed))
    require(patch.keys() <= allowed, f"Unknown patch fields: {names(patch.keys() - allowed)}. "
            f"Fields: {names(allowed)}. HEAD is read from the bound worktree and test "
            "evidence goes in check")
    if r["phase"] in RECORDING:
        require(patch.keys() <= set(CLOSING), f"Only recording remains: {names(CLOSING)}")
    phase = patch.get("phase", r["phase"])
    require(phase != "done" or r["phase"] == "record", "Record the merge before finishing")
    for key in ("reviews", "load_bearing", "fix_rounds"):
        if key in patch:
            require(type(patch[key]) is int and patch[key] >= r[key], f"Cannot reduce {key}")
    if {"worktree", "branch"} & patch.keys():
        require(not r["worktree"] and text(patch.get("worktree")) and text(patch.get("branch")),
                "Bind branch and worktree together once")
        require(Path(patch["worktree"]).is_absolute(), "Expected an absolute worktree")
        for old in map(read, store.glob("*.json")):
            require(old["worktree"] != patch["worktree"] and old["branch"] != patch["branch"],
                    f"Already bound to {old['id']}")
        r.update(worktree=patch["worktree"], branch=patch["branch"])
        live = inspect(common, r)
        require(not live.get("missing"), "Missing worktree")
        r["git_dir"] = live["git_dir"]
        r["head"] = live["head"]
    r.update(patch)


def execute(common, store, cmd, args):
    if cmd == "list":
        fields = ("id", "rev", "entry", "title", "plan", "task", "branch", "phase",
                  "updated", "provider", "previous")
        items = [{k: r[k] for k in fields} for r in map(read, sorted(store.glob("*.json")))]
        return dict(items=items, hints={} if items else hints(common))
    if cmd == "start":
        return start(store, args[0], decode(sys.stdin.buffer.read(LIMIT + 1)), *args[1:])

    path = store / (work_id(args[0]) + ".json")
    r = read(path)
    live = inspect(common, r)
    if cmd == "show":
        del r["token"]
        return dict(record=r, live=live)
    # The child is the only durable link until its parent has been finished.
    if r["previous"]:
        parent = store / (r["previous"] + ".json")
        require(not os.path.lexists(parent), f"Finish previous stage {r['previous']} first")
    require(args[1] == str(r["rev"]), "Stale revision")
    if cmd == "claim":
        if len(args) == 5:
            require(args[3] == "--merged" and not r["merge"] and r["worktree"],
                    "Expected --merged CONFIRMATION for an unrecorded merge")
            r.update(phase="record", merge=args[4], next="Reconcile completion", role="cto")
        # The owner's limits bind the session that received them, like its grants.
        r.update(provider=args[2], token=secrets.token_hex(16), limits=[])
    else:
        require(args[2] == r["token"], "Stale writer")
    require(not live.get("missing") or r["phase"] in RECORDING, "Missing bound worktree")
    if cmd == "finish":
        require(r["phase"] == "done", "Confirm durable completion first")
        path.unlink()
        return dict(finished=r["id"])
    if cmd == "save":
        if live and not r["merge"]:
            r["head"] = live["head"]
        save(common, store, r, decode(sys.stdin.buffer.read(LIMIT + 1)))
    r.update(rev=r["rev"] + 1, updated=now())
    return write(path, r)


def main(cmd="", *args):
    counts = {"list": [0], "show": [1], "start": [1, 3], "save": [3], "claim": [3, 5], "finish": [3]}
    require(len(args) in counts.get(cmd, []), "Invalid handoff command or arguments")
    common = Path(git("rev-parse", "--path-format=absolute", "--git-common-dir"))
    store = common / "fabreak" / "handoffs"
    for directory in (store.parent, store):
        if cmd == "start":
            directory.mkdir(mode=0o700, exist_ok=True)
        if cmd == "list" and not os.path.lexists(directory):
            return dict(items=[], hints=hints(common))
        info = directory.lstat()
        require(stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid()
                and not info.st_mode & 0o077, "Expected a private handoff directory")

    # One short lock across records also serializes the duplicate-task check.
    fd = os.open(store, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fcntl.flock(fd, fcntl.LOCK_SH if cmd in ("list", "show") else fcntl.LOCK_EX)
        return execute(common, store, cmd, args)
    finally:
        os.close(fd)


if __name__ == "__main__":
    try:
        print(json.dumps(main(*sys.argv[1:])))
    except (ValueError, OSError, RecursionError) as error:
        print(json.dumps({"error": str(error)}), file=sys.stderr)
        sys.exit(1)
