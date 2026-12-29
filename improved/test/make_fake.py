"""Made-up respondent file shaped as the report describes the survey (About the Research, page 2):
more than 3,000 respondents, 112 countries, 21 industries, more than two-thirds outside the United States,
executives, managers and analysts, organizations of various sizes. Adds what a real survey export has:
partial respondents, blank answers, a don't-know code (9), and several respondents from one organization.
The answer shares used here are arbitrary and are not the report's. Seed 2466.
Usage: python3 test/make_fake.py <out folder>
"""
import csv
import os
import random
import sys

N = 3047
rng = random.Random(2466)
countries = ["United States"] + [f"Country {i:03d}" for i in range(1, 112)]
industries = [f"Industry {i:02d}" for i in range(1, 22)]
sizes = ["<100", "100-999", "1000-9999", "10000+"]
roles = ["Executive", "Manager", "Analyst"]
probs = [("1", 0.07), ("2", 0.15), ("3", 0.20), ("4", 0.28), ("5", 0.30)]


def draw_answer(partial):
    u = rng.random()
    if u < (0.20 if partial else 0.02):
        return ""
    if u < (0.24 if partial else 0.04):
        return "9"
    v, acc = rng.random(), 0.0
    for code, p in probs:
        acc += p
        if v < acc:
            return code
    return "5"


def main(out):
    os.makedirs(out, exist_ok=True)
    rows, org_n = [], 0
    orgs = []
    for i in range(1, N + 1):
        if orgs and rng.random() < 0.10:
            org, country, industry, size = rng.choice(orgs)
        else:
            org_n += 1
            country = "United States" if rng.random() < 0.30 else rng.choice(countries[1:])
            industry, size = rng.choice(industries), rng.choice(sizes)
            org = "" if rng.random() < 0.03 else f"ORG{org_n:05d}"
            if org:
                orgs.append((org, country, industry, size))
        partial = rng.random() < 0.08
        rows.append({
            "resp_id": str(100000 + i), "org_id": org, "country": country, "industry": industry,
            "org_size": size, "role": rng.choice(roles), "status": "partial" if partial else "complete",
            "q_ai_adoption": draw_answer(partial), "weight": f"{rng.uniform(0.5, 1.5):.4f}",
        })
    with open(os.path.join(out, "respondents.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    print(f"wrote {len(rows)} rows, {len(set(r['country'] for r in rows))} countries, "
          f"{len(set(r['industry'] for r in rows))} industries, "
          f"US share {sum(r['country'] == 'United States' for r in rows) / len(rows):.3f}")


if __name__ == "__main__":
    main(sys.argv[1])
