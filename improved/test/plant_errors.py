"""Plant one error at a time in a copy of code/ and confirm that test/run_tests.py fails.
Usage: python3 test/plant_errors.py [<report file>]"""
import json
import os
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.join(HERE, "..", "code")

PLANTS = [
    ("wrong filter: partial respondents kept under complete_only", "shares.py",
     'return [r for r in rows if r[col].strip() == settings["complete_value"]]', "return rows"),
    ("wrong base: blanks and don't-know kept in the base under 'answered'", "shares.py",
     "base = sum(totals.values())\n    elif", "base = sum(totals.values()) + no_answer_w\n    elif"),
    ("wrong answer coding: codes 1 and 2 swapped", "settings.json",
     '"1": "extensive",\n    "2": "some",', '"1": "some",\n    "2": "extensive",'),
    ("wrong unit: one_per_org ignored", "shares.py",
     'if mode == "respondent":\n        return rows', 'if mode in ("respondent", "one_per_org"):\n        return rows'),
    ("wrong grouping: pilots counted in ADOPTION", "settings.json",
     '"ADOPTION": ["extensive", "some"]', '"ADOPTION": ["extensive", "some", "pilots"]'),
    ("wrong weight: weight column ignored when weighted", "shares.py",
     "return float(w)", "return 1.0"),
    # Added at the second check.
    ("wrong merge key: blank organization ids merged into one organization", "shares.py",
     'key = r[col].strip() or f"__blank_{i}"', "key = r[col].strip()"),
    ("wrong order: one record per organization taken before the completion filter", "shares.py",
     "rows = apply_filter(rows, settings)\n    rows = apply_unit(rows, settings)",
     "rows = apply_unit(rows, settings)\n    rows = apply_filter(rows, settings)"),
]

lines = []
for name, fname, old, new in PLANTS:
    with tempfile.TemporaryDirectory() as t:
        dst = os.path.join(t, "code")
        shutil.copytree(CODE, dst, ignore=shutil.ignore_patterns("__pycache__"))
        p = os.path.join(dst, fname)
        text = open(p).read()
        assert text.count(old) == 1, f"plant site not unique for: {name}"
        open(p, "w").write(text.replace(old, new))
        if fname.endswith(".json"):
            json.load(open(p))
        r = subprocess.run([sys.executable, os.path.join(HERE, "run_tests.py"), dst], capture_output=True, text=True)
        n_fail = sum(1 for l in r.stdout.splitlines() if l.startswith("FAIL"))
        lines.append(f"{'CAUGHT' if r.returncode != 0 else 'MISSED'}\t{name}\t{n_fail} checks failed")
caught = sum(l.startswith("CAUGHT") for l in lines)
lines.append(f"{caught} of {len(PLANTS)} planted errors caught")
out = "\n".join(lines) + "\n"
if len(sys.argv) > 1:
    open(sys.argv[1], "w").write(out)
print(out, end="")
sys.exit(0 if caught == len(PLANTS) else 1)
