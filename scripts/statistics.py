'''
Updates the completion badges in the README from `glacier-sweet hashes stats --json`.

Set GLACIER_SWEET to the CLI's path if `glacier-sweet` isn't on PATH.
'''

import json
import os
import subprocess
import sys
from pathlib import Path
from urllib.parse import quote

ROOT = Path(__file__).resolve().parent.parent
README = ROOT / "README.md"
START_MARKER = "<!-- BADGES_START -->"
END_MARKER = "<!-- BADGES_END -->"

KIND_LABELS = {"soundtags": "Soundtag", "cases": "Case", "lines": "LINE"}

def run_stats():
    cli = os.environ.get("GLACIER_SWEET", "glacier-sweet")
    result = subprocess.run(
        [cli, "hashes", "stats", str(ROOT), "--json"],
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        sys.stderr.write(result.stderr)
        sys.exit(f"{cli} hashes stats failed")

    return json.loads(result.stdout)

def shields_escape(text):
    return quote(text.replace("-", "--").replace("_", "__"))

def colour(percentage):
    if percentage >= 90:
        return "green"
    if percentage >= 70:
        return "yellow"
    return "red"

def badge(label, named, total):
    if total == 0:
        value, badge_colour = "n/a", "lightgrey"
    else:
        percentage = named / total * 100
        value, badge_colour = f"{percentage:.2f}%", colour(percentage)

    url = (
        f"https://img.shields.io/badge/"
        f"{shields_escape(label)}-{shields_escape(value)}-{badge_colour}.svg"
    )
    return f"![{label} Completion - {value}]({url})"

def generate_badges(stats):
    # Group by folder in the order the CLI gives them (sorted by path).
    groups = {}
    for entry in stats:
        folder = Path(entry["path"]).parent.as_posix()
        groups.setdefault(folder, []).append(entry)

    sections = []
    for folder, entries in groups.items():
        lines = []
        for entry in entries:
            kind = KIND_LABELS.get(entry["kind"], entry["kind"])
            label = f"{folder} {kind}" if folder not in ("", ".") else kind
            lines.append(badge(label, entry["named"], entry["total"]))
        sections.append("\n".join(lines))

    # Blank line between folders so each folder's badges sit on one line.
    return "\n\n".join(sections)

def update_readme(badges):
    content = README.read_text(encoding="utf-8")
    start = content.find(START_MARKER)
    end = content.find(END_MARKER)
    if start == -1 or end == -1:
        sys.exit(f"{README} has no {START_MARKER} ... {END_MARKER} section")

    content = content[: start + len(START_MARKER)] + "\n" + badges + "\n" + content[end:]
    README.write_text(content, encoding="utf-8", newline="\n")

update_readme(generate_badges(run_stats()))
print("Updated README badges.")