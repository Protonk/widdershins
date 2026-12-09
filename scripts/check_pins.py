"""Check the gitlink, both manifests, and (after Lake resolves) the actual checkouts."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
UP = ROOT / "upstream/landfall"
FORMAL = ROOT / "formal"
FROZEN = "0ae637a90ae33828bc557e74b4085e2343cd1427"
MATHLIB = "0df444a360eaa60ab8c11dca51a86af692955474"
LEAN = "leanprover/lean4:v4.33.1"


def require(ok, reason):
    if not ok:
        raise SystemExit(reason)


def git(directory, *args):
    return subprocess.check_output(["git", "--no-optional-locks", "-C", str(directory), *args],
                                   text=True).strip()


def packages(directory):
    manifest = json.loads((directory / "lake-manifest.json").read_text())
    return {p["name"]: p for p in manifest["packages"]}


def main():
    link = git(ROOT, "ls-files", "--stage", "upstream/landfall").split()
    require(link[:3] == ["160000", FROZEN, "0"], "wrong indexed Landfall gitlink")
    require((UP / ".git").exists(), "initialize upstream/landfall with git submodule update --init")
    require(git(UP, "rev-parse", "HEAD") == FROZEN, "Landfall checkout differs from pin")
    require(not git(UP, "status", "--porcelain", "--untracked-files=all"), "modified Landfall checkout")
    url = git(ROOT, "config", "-f", ".gitmodules", "--get", "submodule.upstream/landfall.url")
    require(url == "https://github.com/Protonk/landfall.git", "wrong submodule source")
    for directory in (FORMAL, UP / "formal"):
        require((directory / "lean-toolchain").read_text().strip() == LEAN, "Lean pin differs")
    frozen = packages(UP / "formal")
    local = packages(FORMAL)
    path = local.pop("landfall")
    require(path["type"] == "path" and (FORMAL / path["dir"]).resolve() == UP / "formal",
            "Landfall dependency does not resolve to the submodule package")
    require(frozen["mathlib"]["rev"] == MATHLIB, "unexpected Mathlib revision")
    require(local.keys() == frozen.keys(), "lockfile dependency set differs from Landfall")
    for name, source in frozen.items():
        expected = dict(source, inherited=True)
        require(local[name] == expected, "lockfile mismatch for " + name)
        if sys.argv[1:] == ["--resolved"]:
            checkout = ROOT / ".build/formal/.lake/packages" / name
            require(git(checkout, "rev-parse", "HEAD") == source["rev"], "wrong checkout for " + name)
            require(not git(checkout, "status", "--porcelain", "--untracked-files=no"),
                    "modified tracked dependency files in " + name)
    print("Verified Landfall", FROZEN, "and", len(local), "locked Git dependencies")


if __name__ == "__main__":
    main()
