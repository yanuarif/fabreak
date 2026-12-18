"""Install or update the fabreak user skill from a trusted checkout."""

from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
SHARE = Path.home() / ".local/share"
LINK = Path.home() / ".agents/skills/fabreak"
SKILL = Path("codex/fabreak")
MARKER = ".fabreak-codex-install"


def resources():
    yield SKILL / "SKILL.md"
    yield SKILL / "runtime.md"
    yield SKILL / "specialist.md"
    for role in ("cto", "fullstack-engineer", "product-manager", "qa-engineer",
                 "security-engineer", "ui-ux-designer"):
        yield Path("agents") / (role + ".md")
        if role != "cto":
            yield Path("skills/fabreak/roles") / (role + ".md")
    # A sparse checkout must fail before publishing an incomplete skill.
    for entry in ("board", "bootstrap", "change", "fabreak", "feature", "fix",
                  "migrate", "new", "release", "resume", "spike", "takeover", "triage"):
        yield Path("skills") / entry / "SKILL.md"
    for guide in ("board", "design", "documents", "handoff", "hosting", "loop",
                  "routing", "sprint", "specialist"):
        yield Path("skills/fabreak") / (guide + ".md")
    for script in ("codex-local.py", "handoff.py", "plan-board.py", "task-worktree.sh",
                   "instructions.py", "context-pack.py"):
        yield Path("scripts") / script


def current_package():
    if LINK.is_symlink():
        target = LINK.readlink()
        package = target.parent.parent
        if (package.parent == SHARE and package.name.startswith("fabreak.")
                and target == package / SKILL and not package.is_symlink()
                and (package / MARKER).is_file() and target.is_dir()):
            return package
    elif not LINK.exists():
        return None
    raise SystemExit(f"Existing unmanaged skill at {LINK}. Inspect it before installing.")


def install():
    previous = current_package()
    LINK.parent.mkdir(parents=True, exist_ok=True)
    SHARE.mkdir(parents=True, exist_ok=True)
    package = Path(tempfile.mkdtemp(prefix="fabreak.", dir=SHARE))
    try:
        for relative in resources():
            (package / relative).parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(ROOT / relative, package / relative)
        subprocess.run([sys.executable, "-I", package / "scripts/instructions.py",
                        "--provider", "codex", "--check"], check=True)
        (package / MARKER).touch()
        if previous is None:
            LINK.symlink_to(package / SKILL)
        else:
            # Publish only after the entire copy succeeds. Active sessions may
            # still use the previous resolved path, so keep that snapshot.
            with tempfile.TemporaryDirectory(dir=LINK.parent) as staging:
                pending = Path(staging) / "fabreak"
                pending.symlink_to(package / SKILL)
                if current_package() != previous:
                    raise SystemExit(f"Skill changed during installation at {LINK}")
                pending.replace(LINK)
    finally:
        if not LINK.is_symlink() or LINK.readlink() != package / SKILL:
            shutil.rmtree(package)
    print(f"Installed fabreak in {package}")
    if previous:
        print(f"Previous snapshot retained at {previous}")


if __name__ == "__main__":
    if len(sys.argv) != 1:
        sys.exit("Usage: python3 scripts/install-codex.py")
    try:
        install()
    except (OSError, subprocess.CalledProcessError) as error:
        sys.exit(f"Cannot install fabreak: {error}")
