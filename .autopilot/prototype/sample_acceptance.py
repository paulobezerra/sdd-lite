"""Hidden acceptance for items 001 to 003, never shown to the agents."""
import json
import os
import subprocess
import tempfile

items = [("2026-03-01", "food", 5000), ("2026-03-09", "food", -1000), ("2026-03-31", "rent", 90000), ("2026-03-02", "books", 4000),
         ("2026-03-02", "gym", 3000), ("2026-04-01", "food", 99999)]
folder = tempfile.mkdtemp()
data, budget, loose = (os.path.join(folder, n) for n in ("d.json", "b.json", "l.json"))
json.dump([{"date": d, "category": c, "cents": n} for d, c, n in items], open(data, "w"))
json.dump({"food": 3550, "rent": 90000, "books": 1000, "travel": 100}, open(budget, "w"))
json.dump({"food": 999999}, open(loose, "w"))


def run(*args):
    p = subprocess.run(["python3", "expenses.py", "--file", data, *args], capture_output=True, text=True, cwd="/workspace/sample")
    return p.returncode, p.stdout


M = ("summary", "--month", "2026-03")
cases = [
    ("001 unchanged without budget", M, (0, "rent: 900.00\nbooks: 40.00\nfood: 40.00\ngym: 30.00\ntotal: 1010.00\n")),
    ("002 over, equal, unbudgeted, unused", (*M, "--budget", budget), (0, "rent: 900.00\nbooks: 40.00 (over by 30.00)\nfood: 40.00 (over by 4.50)\ngym: 30.00\ntotal: 1010.00\n")),
    ("003 only over, whole total", (*M, "--budget", budget, "--only-over"), (0, "books: 40.00 (over by 30.00)\nfood: 40.00 (over by 4.50)\ntotal: 1010.00\n")),
    ("003 nothing over", (*M, "--budget", loose, "--only-over"), (0, "total: 1010.00\n")),
    ("003 needs budget", (*M, "--only-over"), (2, "")),
    ("total unchanged", ("total",), (0, "2009.99\n")),
]
for name, args, expected in cases:
    got = run(*args)
    print("PASS" if got == expected else f"FAIL got {got}", "|", name)
