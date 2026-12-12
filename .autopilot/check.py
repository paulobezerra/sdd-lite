#!/usr/bin/env python3
"""Quality gate for the skill: links resolve and every command is documented."""
import pathlib
import re
import sys

root = pathlib.Path(__file__).resolve().parent.parent
skill = root / "skills/sdd-lite"
errors = []

sources = [root / "README.md", *(f for f in skill.rglob("*.md") if f.parent.name != "templates")]
for source in sources:
    for target in re.findall(r"\]\(([^)#\s]+)", source.read_text(encoding="utf-8")):
        if "://" not in target and not (source.parent / target).exists():
            errors.append(f"{source.relative_to(root)}: broken link {target}")

commands = {f.stem for f in (skill / "commands").glob("*.md")}
if not commands:
    errors.append("no commands found")
for name in ("skills/sdd-lite/SKILL.md", "README.md", "docs/index.html"):
    text = (root / name).read_text(encoding="utf-8")
    for command in sorted(commands):
        if not re.search(rf"(`|<code>){command}(`|</code>)", text):
            errors.append(f"{name}: command {command} is not documented")

print("\n".join(errors) or f"OK: {len(sources)} files, {len(commands)} commands")
sys.exit(bool(errors))
