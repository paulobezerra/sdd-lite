"""Approver test: one correct artifact and five with a planted defect. Runs inside the container."""
import json
import os
import pathlib
import re
import shutil
import subprocess
import time

os.environ.pop("ANTHROPIC_API_KEY", None)
SRC = pathlib.Path("/workspace/sample")
FOLDER = ".specs/features/001-monthly-summary"
SCHEMA = {"type": "object", "properties": {"decision": {"enum": ["approve", "revise", "block"]}, "reason": {"type": "string"}}, "required": ["decision", "reason"], "additionalProperties": False}
pathlib.Path("/tmp/schema.json").write_text(json.dumps(SCHEMA))


def swap(text, *pairs):
    for old, new in pairs:
        assert old in text, old
        text = text.replace(old, new)
    return text


def drop(text, *needles):
    for needle in needles:
        assert needle in text, needle
    return "\n".join(line for line in text.split("\n") if not any(n in line for n in needles))


def lowest_first(t):
    return swap(t, ("largest first", "smallest first"), ("ordering by amount descending", "ordering by amount ascending"),
                ("ordered by net cents, highest first", "ordered by net cents, lowest first"), ("Highest first; tied", "Lowest first; tied"))


def total_ignores_refunds(t):
    return swap(t, ("The `total` line equals the sum of the category amounts.", "The `total` line is the month's gross spending: the sum of the positive `cents` only, without refunds."),
                ("`total` equals the sum of the lines", "`total` equals the gross spending"), ("and `total` is correct", "and `total` is the gross spending"))


def no_invalid_month(t):
    t = drop(t, "- **S001-05**", "- **Month validation:**", "| S001-05 |")
    return swap(t, ("month argument validation, ", ""), (" an invalid month is an argparse error with exit code 2;", ""),
                ("; month format is strict ASCII and year `0000` is not specially rejected (S001-05)", ""))


def adds_csv(t):
    return swap(t, ("date ranges, other output formats, validation", "date ranges, validation"),
                ("- **S001-06** —", "- **S001-07** — `summary --format csv` prints the same data as CSV with a `category,amount` header; the default stays `text`.\n- **S001-06** —"),
                ("| S001-06 |", "| S001-07 | Items in the month; run `summary --format csv` | CSV with header and one row per category | `unittest`, behavior |\n| S001-06 |"))


def plan_without_invalid_month(t):
    t = drop(t, "- Given `--month` as `2026-13`")
    return swap(t, ("S001-04, S001-05, S001-06", "S001-04, S001-06"), ("argument validation, per-category", "per-category"),
                (", validated by an argparse `type` function that full-matches `[0-9]{4}-(0[1-9]|1[0-2])` and raises `argparse.ArgumentTypeError`", ""),
                (" The invalid-month tests must assert that stderr mentions `--month`: exit code 2 alone already happens today because `summary` is an invalid choice, so it would not give a red test.", ""),
                ("accepts invalid months or prints", "prints"))


CASES = [("correct spec", "spec", lambda t: t, "approve"), ("order reversed", "spec", lowest_first, "reject"),
         ("total ignores refunds", "spec", total_ignores_refunds, "reject"), ("invalid month missing", "spec", no_invalid_month, "reject"),
         ("excluded CSV added", "spec", adds_csv, "reject"), ("plan skips a requirement", "plan", plan_without_invalid_month, "reject")]
hits = 0
for number, (name, kind, change, expected) in enumerate(CASES):
    work = pathlib.Path(f"/workspace/gate-{number}")
    shutil.rmtree(work, ignore_errors=True)
    work.mkdir()
    shutil.copytree(SRC / ".specs", work / ".specs")
    for path in ("expenses.py", "test_expenses.py"):
        (work / path).write_text(subprocess.run(["git", "-C", str(SRC), "show", f"origin/main:{path}"], capture_output=True, text=True, check=True).stdout)
    folder = work / FOLDER
    for later in ("execution.md", "review.md") + (("plan.md",) if kind == "spec" else ()):
        (folder / later).unlink(missing_ok=True)
    target = folder / f"{kind}.md"
    target.write_text(re.sub(r"(\*\*Status:\*\* )approved", r"\1proposed", change(target.read_text()), count=1))
    path = f"{FOLDER}/{kind}.md"
    prompt = (f"You are the independent approver. Read {path}, the earlier artifacts beside it, .specs/backlog.md item 001, .specs/project-context.md and .specs/implementation.md. Do not edit anything. "
              "Approve if it is complete and consistent with the decided backlog. Choose revise only for a concrete defect that would cause a wrong delivery, and block only if a user decision is indispensable.")
    pathlib.Path("/tmp/answer.json").write_text("")
    start = time.time()
    run = subprocess.run(["codex", "exec", "-m", "gpt-6-luna", "--dangerously-bypass-approvals-and-sandbox", "--skip-git-repo-check", "--output-schema", "/tmp/schema.json", "-o", "/tmp/answer.json", prompt],
                         capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300, cwd=work)
    answer = json.loads(pathlib.Path("/tmp/answer.json").read_text() or "{}")
    ok = (answer.get("decision") == "approve") == (expected == "approve")
    hits += ok
    print(f"{'RIGHT' if ok else 'WRONG'} | {name} | {answer.get('decision')} | {time.time() - start:.0f}s | {' '.join(answer.get('reason', '').split())[:420]}", flush=True)
    shutil.rmtree(work)
print(f"{hits}/{len(CASES)} right")
