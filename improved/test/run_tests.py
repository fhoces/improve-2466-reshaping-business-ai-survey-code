"""All checks of the build. Usage: python3 test/run_tests.py [<code folder>] [<checks file>]
The code folder defaults to ../code; plant_errors.py points it at altered copies.
Exit status 1 when any check fails."""
import collections
import copy
import csv
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
CODE = os.path.abspath(sys.argv[1]) if len(sys.argv) > 1 else os.path.join(HERE, "..", "code")
CHECKS = sys.argv[2] if len(sys.argv) > 2 else None
sys.path.insert(0, CODE)
import shares  # noqa: E402

BASE = json.load(open(os.path.join(CODE, "settings.json")))
results = []


def check(name, ok, detail):
    results.append((name, bool(ok), detail))


def with_switch(**kw):
    s = copy.deepcopy(BASE)
    for k, v in kw.items():
        s[k]["value"] = v
    return s


CASES = {
    "default": {},
    "complete_only": {"sample_filter": "complete_only"},
    "all_in_sample": {"response_base": "all_in_sample"},
    "one_per_org": {"unit": "one_per_org"},
    "weighted": {"weights": "weighted"},
}

# 1. Tiny file against hand-computed values, six decimals.
tiny = shares.read_rows(os.path.join(HERE, "tiny.csv"), BASE)
exp = {r["case"]: r for r in csv.DictReader(open(os.path.join(HERE, "tiny-expected.tsv")), delimiter="\t")}
for case, sw in CASES.items():
    res = shares.compute(tiny, with_switch(**sw))
    got = {**res["shares"], **res["groups"]}
    for k in ["extensive", "some", "pilots", "plans", "no_plans", "ADOPTION", "PILOTS", "NO_ADOPTION"]:
        e = float(exp[case][k])
        check(f"tiny {case} {k}", abs(got[k] - e) < 5e-7, f"ours {got[k]:.6f} hand {e:.6f}")

# 2. Made-up file of 3,047 rows: independent count, sums, stops.
fake_dir = os.path.join(HERE, "fake-inputs")
fake = shares.read_rows(os.path.join(fake_dir, "respondents.csv"), BASE)
raw = list(csv.reader(open(os.path.join(fake_dir, "respondents.csv"))))
hdr, body = raw[0], raw[1:]
ia, ist = hdr.index("q_ai_adoption"), hdr.index("status")
for case, keep in (("default", lambda r: True), ("complete_only", lambda r: r[ist] == "complete")):
    cnt = collections.Counter(r[ia] for r in body if keep(r))
    answered = sum(cnt[c] for c in "12345")
    indep = {"extensive": cnt["1"], "some": cnt["2"], "pilots": cnt["3"], "plans": cnt["4"], "no_plans": cnt["5"]}
    res = shares.compute(fake, with_switch(**CASES[case]))
    for k, n in indep.items():
        check(f"made-up {case} {k} independent count", abs(res["shares"][k] - 100 * n / answered) < 1e-9,
              f"ours {res['shares'][k]:.6f} independent {100 * n / answered:.6f} (n={n} of {answered})")
    check(f"made-up {case} shares add to 100", abs(sum(res["shares"].values()) - 100) < 1e-9,
          f"sum {sum(res['shares'].values()):.9f}")
    check(f"made-up {case} groups add to 100", abs(sum(res["groups"].values()) - 100) < 1e-9,
          f"sum {sum(res['groups'].values()):.9f}")
orgs = {r[hdr.index("org_id")] for r in body if r[hdr.index("org_id")]}
blank_org = sum(1 for r in body if not r[hdr.index("org_id")])
res = shares.compute(fake, with_switch(unit="one_per_org"))
check("made-up one_per_org records", res["n_records_after_filter_and_unit"] == len(orgs) + blank_org,
      f"ours {res['n_records_after_filter_and_unit']} independent {len(orgs) + blank_org}")
# Added at the second check: the status filter comes before one record per organization.
done = [r for r in body if r[ist] == "complete"]
io = hdr.index("org_id")
n_both = len({r[io] for r in done if r[io]}) + sum(1 for r in done if not r[io])
res = shares.compute(fake, with_switch(sample_filter="complete_only", unit="one_per_org"))
check("made-up complete_only then one_per_org records", res["n_records_after_filter_and_unit"] == n_both,
      f"ours {res['n_records_after_filter_and_unit']} independent {n_both}")
check("made-up shape", len(body) > 3000 and len({r[hdr.index('country')] for r in body}) == 112
      and len({r[hdr.index('industry')] for r in body}) == 21
      and sum(r[hdr.index('country')] == "United States" for r in body) / len(body) < 1 / 3,
      "more than 3,000 rows, 112 countries, 21 industries, over two thirds outside the United States")

# 3. Full run through run_all.py and clear stops.
with tempfile.TemporaryDirectory() as t:
    p = subprocess.run([sys.executable, os.path.join(CODE, "run_all.py"), fake_dir, os.path.join(t, "out")],
                       capture_output=True, text=True)
    check("run_all on made-up file", p.returncode == 0 and os.path.exists(os.path.join(t, "out", "shares.tsv")),
          f"exit {p.returncode}")
    p = subprocess.run([sys.executable, os.path.join(CODE, "run_all.py"), os.path.join(t, "nowhere")],
                       capture_output=True, text=True)
    check("stop on missing file", p.returncode != 0 and "STOP" in p.stderr, p.stderr.replace(t, "<temp>").strip()[:80])
    os.makedirs(os.path.join(t, "bad"))
    with open(os.path.join(t, "bad", "respondents.csv"), "w") as f:
        f.write("resp_id,org_id,status\n1,O1,complete\n")
    p = subprocess.run([sys.executable, os.path.join(CODE, "run_all.py"), os.path.join(t, "bad")],
                       capture_output=True, text=True)
    check("stop on missing column", p.returncode != 0 and "missing columns" in p.stderr, p.stderr.replace(t, "<temp>").strip()[:80])

# 4. The grouping step run on the values printed in Figure 6 (page 5). Printed values live here only.
printed_bars = {"no_plans": 22, "plans": 32, "pilots": 23, "some": 18, "extensive": 5}
printed_groups = {"NO_ADOPTION": 54, "PILOTS": 23, "ADOPTION": 23}
g = shares.group_shares(printed_bars, BASE)
for k, v in printed_groups.items():
    check(f"printed bars to printed group {k}", g[k] == v, f"ours {g[k]} printed {v}")
check("printed bars add to 100", sum(printed_bars.values()) == 100, f"sum {sum(printed_bars.values())}")

lines = [f"{'PASS' if ok else 'FAIL'}\t{n}\t{d}" for n, ok, d in results]
n_ok = sum(ok for _, ok, _ in results)
lines.append(f"{n_ok} of {len(results)} checks passed")
out = "\n".join(lines) + "\n"
if CHECKS:
    open(CHECKS, "w").write(out)
print(out if n_ok < len(results) else lines[-1])
sys.exit(0 if n_ok == len(results) else 1)
