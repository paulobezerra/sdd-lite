set -e
mkdir -p ~/.claude/skills && rm -rf ~/.claude/skills/sdd-lite && cp -r /source/skills/sdd-lite ~/.claude/skills/
rm -rf /workspace/sample /workspace/sample.git && mkdir -p /workspace/sample/.specs && cd /workspace/sample
git init -qb main; git config user.name autopilot-probe; git config user.email probe@example.invalid
cat > expenses.py <<'P'
"""Tiny expense tracker. Data file: JSON list of {date, category, cents}."""
import argparse
import json
import sys


def load(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def total(items):
    return sum(item["cents"] for item in items)


def money(cents):
    sign = "-" if cents < 0 else ""
    return f"{sign}{abs(cents) // 100}.{abs(cents) % 100:02d}"


def main(argv=None, out=sys.stdout):
    parser = argparse.ArgumentParser(prog="expenses")
    parser.add_argument("--file", required=True)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("total")
    args = parser.parse_args(argv)
    if args.command == "total":
        print(money(total(load(args.file))), file=out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
P
cat > test_expenses.py <<'P'
import unittest

import expenses


class MoneyTest(unittest.TestCase):
    def test_refunds_are_negative(self):
        self.assertEqual(expenses.money(-1050), "-10.50")

    def test_total_includes_refunds(self):
        self.assertEqual(expenses.total([{"cents": 500}, {"cents": -200}]), 300)


if __name__ == "__main__":
    unittest.main()
P
printf '__pycache__/\n.env.local\n' > .gitignore
cat > .specs/project-context.md <<'P'
# PROJECT CONTEXT — expenses

**Updated:** 2026-12-12 · **Origin:** existing project (analyzed) · **Artifact language:** English

Command-line expense tracker. Python 3 standard library only, no dependencies. Code in `expenses.py`, tests in `test_expenses.py`.

- Test and full quality gate: `python3 -m unittest -q`

## Optional SDD artifacts

- **Project backlog:** enabled
- **Backlog path:** `.specs/backlog.md`
- **Feature PR drafts:** disabled

Origin integration branch: `origin/main`. Never push or deploy.
P
cat > .specs/implementation.md <<'P'
# IMPLEMENTATION CONVENTIONS — expenses

- Amounts are integer cents; format only with `money`. — `decided`
- Standard library only. — `decided`
- Tests use `unittest`, at the behavior level. — `decided`
P
cat > .specs/backlog.md <<'P'
# BACKLOG — expenses

### 001-monthly-summary · `ready`

- **Need:** The user only sees one grand total and cannot tell where the money went in a month.
- **Intended outcome:** `summary --month YYYY-MM` prints one line per category for that month as `<category>: <amount>`, ordered by highest amount first, ties by category name, followed by `total: <amount>`.
- **Decisions:** refunds (negative cents) reduce their category; a month without expenses prints only `total: 0.00` and exits 0; an invalid month such as `2026-13` or `2026-1` exits 2 with an argparse error; no new dependency; `total` keeps its behavior.
- **Excludes:** date ranges, other output formats.
- **Open:** None.
P
git add -A && git commit -qm "chore: sample project" && git clone -q --bare . /workspace/sample.git && git remote add origin /workspace/sample.git && git fetch -q && python3 -m unittest -q 2>&1 | tail -1
