"""Compose specialist instructions from trusted package sections. Python 3.9+."""

import argparse
from functools import lru_cache
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
GUIDES = ROOT / "skills/fabreak"
ENGINEER = "fullstack-engineer"
DESIGNER = "ui-ux-designer"
WORKTREE = "1. Worktree and branch"
PROGRESS = "2. Progress file (plan tasks)"
VERIFY = "5. Verify"
PR = "6. Pull request"
FOLLOW_UP = "7. Later messages from the CTO"
BUILD = (WORKTREE, PROGRESS, "3. Build it test first",
         "4. When something fails unexpectedly", VERIFY, PR, FOLLOW_UP)
OPERATIONS = (WORKTREE, VERIFY, PR, FOLLOW_UP, "Bootstrap, release or cherry-pick")
JOBS = {
    ENGINEER: {
        "implement": BUILD,
        "fix": BUILD,
        "change": BUILD,
        "backport": (*BUILD, "Bootstrap, release or cherry-pick"),
        "trd": ("TRD",),
        "code-map": ("Code map or lookup", "TRD"),
        "lookup": ("Code map or lookup",),
        "spike": ("Spike",),
        "bootstrap": OPERATIONS,
        "release": OPERATIONS,
    },
    "product-manager": {
        "prd": ("Before writing", "PRD"),
        "plan": ("Before writing", "Plan"),
        "replan": ("Before writing", "PRD", "Plan", "Replan"),
        "triage": ("Triage sort",),
        "changelog": ("Before writing", "Changelog"),
        "docs": ("Before writing", "Docs pages"),
    },
    "qa-engineer": {
        "test-ideas": ("Test ideas (PRD draft)",),
        "test-levels": ("Test levels (sprint TRD draft)",),
        "e2e": ("E2e (your plan task)",),
        "sprint-review": ("Sprint review",),
    },
    "security-engineer": {
        "threat-model": ("Threat model",),
        "security-review": ("Pull request review", "1. Security review",
                            "2. Dependency audit", "3. Rate"),
        "audit": ("2. Dependency audit",),
    },
    DESIGNER: {
        "design-system": ("Input", "Tools", "Design system"),
        "screens": ("Input", "Tools", "Sprint screens (PRD draft)", "Accessibility", "Screen checks"),
        "design-review": ("Input", "Tools", "Accessibility", "Design review (pull request)"),
        "docs-design": ("Input", "Tools", "Docs sites"),
    },
    "code-reviewer": {"code-review": ()},
}
WRITERS = {"implement", "fix", "change", "backport", "e2e", "docs"}
ISOLATED = WRITERS | {"bootstrap", "release", "spike", "sprint-review"}
UI_JOBS = {"implement", "fix", "change", "backport"}


@lru_cache(None)
def sections(path):
    """Use exact headings, keeping the heading itself in the rendered text."""
    source = path.read_text(encoding="utf-8")
    parts = re.split(r"(?=^#{2,3} )", source, flags=re.M)
    result = {}
    for index, part in enumerate(parts):
        heading, _, body = part.strip().partition("\n")
        key = heading.lstrip("# ") if index else ""
        if key in result or not body.strip():
            raise ValueError(f"Duplicate or empty section {key!r} in {path}")
        result[key] = part.strip()
    return result


def compose(provider, role, job, ui=False):
    if job not in JOBS.get(role, {}) or (job == "code-review" and provider != "codex"):
        raise ValueError(f"Unsupported assignment: {provider} {role} {job}")
    if ui and job not in UI_JOBS:
        raise ValueError(f"UI implementation does not apply to {job}")
    blocks = {}

    def add(path, *names):
        for name in names:
            try:
                blocks[path, name] = sections(path)[name]
            except KeyError:
                raise ValueError(f"Missing section {name!r} in {path}") from None

    def add_role(name, *headings):
        add(GUIDES / "roles" / (name + ".md"), *headings)

    add(GUIDES / "specialist.md", "")
    if provider == "codex":
        adapter = ROOT / "codex/fabreak/specialist.md"
        add(adapter, "")
        if job in ISOLATED:
            add(adapter, "Isolation")
        if job == "code-review":
            add(adapter, "Code review")
    if job != "code-review":
        add_role(role, "")
        if job in WRITERS:
            add(GUIDES / "handoff.md", "", "Checkpoints", "Transfer", "Worker")
        if job in {"docs", "e2e"}:
            add_role(ENGINEER, WORKTREE)
        if job == "e2e":
            add_role(ENGINEER, PROGRESS)
        add_role(role, *JOBS[role][job])
        if ui:
            add_role(ENGINEER, "UI")
            add_role(DESIGNER, "Tools")
        if role == ENGINEER or job in {"sprint-review", "e2e"}:
            add_role(ENGINEER, "Shared stack")
        add_role(role, "Result")
    text = "\n\n".join(blocks.values())
    if provider == "codex":
        text = text.replace("CLAUDE.md", "AGENTS.md")
    return text + "\n\n<!-- end of fabreak instructions -->"


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--provider", choices=("claude", "codex"), required=True)
    parser.add_argument("--role", choices=JOBS)
    parser.add_argument("--job")
    parser.add_argument("--ui", action="store_true")
    parser.add_argument("--check", action="store_true", help="validate every job for this client")
    args = parser.parse_args()
    try:
        if args.check:
            if args.role or args.job or args.ui:
                parser.error("--check only takes --provider")
            for role, jobs in JOBS.items():
                for job in jobs:
                    if job == "code-review" and args.provider == "claude":
                        continue
                    compose(args.provider, role, job, job in UI_JOBS)
        else:
            print(compose(args.provider, args.role, args.job, args.ui))
    except (OSError, ValueError) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
