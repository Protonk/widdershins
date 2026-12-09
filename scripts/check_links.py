"""Check Markdown file links, heading fragments, and pinned Landfall source paths."""
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
LANDFALL = "0ae637a90ae33828bc557e74b4085e2343cd1427"
LINK = re.compile(r"\[[^\]\n]*\]\(([^)\s]+)\)")
HEADING = re.compile(r"^#{1,6}\s+(.+?)\s*#*$")


def visible_lines(path):
    fence = None
    for line in path.read_text().splitlines():
        marker = re.match(r"^\s*([~]{3,}|\x60{3,})", line)
        if marker:
            if fence is None:
                fence = marker[1]
            elif marker[1].startswith(fence):
                fence = None
        elif fence is None:
            yield line


def anchors(path):
    found = set()
    for line in visible_lines(path):
        m = HEADING.match(line)
        if m:
            stem = re.sub(r"[^\w -]", "", m[1].lower()).replace(" ", "-")
            key, suffix = stem, 0
            while key in found:
                suffix += 1
                key = f"{stem}-{suffix}"
            found.add(key)
    return found


def check(source, destination):
    url = urlsplit(destination)
    if url.netloc == "github.com" and url.path.startswith("/Protonk/landfall/blob/"):
        prefix = "/Protonk/landfall/blob/" + LANDFALL + "/"
        if not url.path.startswith(prefix):
            return "Landfall link uses another revision"
        target = ROOT / "upstream/landfall" / unquote(url.path[len(prefix):])
    elif url.scheme or url.netloc:
        return
    else:
        target = source if not url.path else source.parent / unquote(url.path)
    if not target.exists():
        return "missing file"
    fragment = unquote(url.fragment)
    if fragment and target.suffix == ".md" and fragment not in anchors(target):
        return "missing heading"
    if fragment and target.suffix == ".lean":
        line = re.fullmatch(r"L(\d+)(?:-L(\d+))?", fragment)
        if not line or not 1 <= int(line[1]) <= int(line[2] or line[1]) <= len(target.read_text().splitlines()):
            return "bad source line"


def main():
    paths = subprocess.check_output(["git", "ls-files", "--cached", "--others", "--exclude-standard",
                                     "-z", "--", "*.md"], cwd=ROOT).decode().split("\0")
    errors, count = [], 0
    for name in filter(None, paths):
        source = ROOT / name
        for line in visible_lines(source):
            for destination in LINK.findall(line):
                count += 1
                reason = check(source, destination)
                if reason:
                    errors.append(f"{name} -> {destination} ({reason})")
    if errors:
        raise SystemExit("\n".join(errors))
    print(f"Checked Markdown targets across {len(paths)-1} local documents ({count} links scanned)")


if __name__ == "__main__":
    main()
