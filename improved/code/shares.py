"""From respondent records to the shares of Figure 6 (adoption level of AI).

Steps: read the file, apply the sample filter, keep one record per organization if asked,
map answer codes to the five answers, choose the response base, compute (weighted) shares,
group them as the figure does, round to whole percents.
"""
import csv
from decimal import Decimal, ROUND_HALF_UP

ORDER = ["no_plans", "plans", "pilots", "some", "extensive"]


class InputError(Exception):
    pass


def read_rows(path, settings):
    try:
        f = open(path, newline="", encoding="utf-8")
    except FileNotFoundError:
        raise InputError(f"input file not found: {path}")
    with f:
        reader = csv.DictReader(f)
        need = [settings["columns"][k] for k in ("id", "org", "status", "adoption")]
        if settings["weights"]["value"] == "weighted":
            need.append(settings["columns"]["weight"])
        missing = [c for c in need if c not in (reader.fieldnames or [])]
        if missing:
            raise InputError(f"missing columns in {path}: {missing}")
        return list(reader)


def apply_filter(rows, settings):
    col = settings["columns"]["status"]
    mode = settings["sample_filter"]["value"]
    if mode == "all":
        return rows
    if mode == "complete_only":
        return [r for r in rows if r[col].strip() == settings["complete_value"]]
    raise ValueError(f"unknown sample_filter: {mode}")


def apply_unit(rows, settings):
    mode = settings["unit"]["value"]
    if mode == "respondent":
        return rows
    if mode == "one_per_org":
        col = settings["columns"]["org"]
        seen, out = set(), []
        for i, r in enumerate(rows):
            key = r[col].strip() or f"__blank_{i}"
            if key in seen:
                continue
            seen.add(key)
            out.append(r)
        return out
    raise ValueError(f"unknown unit: {mode}")


def answer_of(row, settings):
    code = row[settings["columns"]["adoption"]].strip()
    return settings["answer_codes"].get(code) if code and not code.startswith("_") else None


def weight_of(row, settings):
    if settings["weights"]["value"] == "none":
        return 1.0
    if settings["weights"]["value"] == "weighted":
        w = row[settings["columns"]["weight"]].strip()
        if not w:
            raise InputError(f"blank weight for respondent {row[settings['columns']['id']]}")
        return float(w)
    raise ValueError(f"unknown weights: {settings['weights']['value']}")


def compute(rows, settings):
    rows = apply_filter(rows, settings)
    rows = apply_unit(rows, settings)
    totals = {a: 0.0 for a in ORDER}
    n_answer = {a: 0 for a in ORDER}
    no_answer_w, no_answer_n = 0.0, 0
    for r in rows:
        a, w = answer_of(r, settings), weight_of(r, settings)
        if a is None:
            no_answer_w += w
            no_answer_n += 1
        else:
            totals[a] += w
            n_answer[a] += 1
    base_mode = settings["response_base"]["value"]
    if base_mode == "answered":
        base = sum(totals.values())
    elif base_mode == "all_in_sample":
        base = sum(totals.values()) + no_answer_w
    else:
        raise ValueError(f"unknown response_base: {base_mode}")
    if base <= 0:
        raise InputError("empty response base")
    shares = {a: 100.0 * totals[a] / base for a in ORDER}
    groups = group_shares(shares, settings)
    return {
        "n_records_after_filter_and_unit": len(rows),
        "n_answered": sum(n_answer.values()),
        "n_no_answer": no_answer_n,
        "counts": n_answer,
        "shares": shares,
        "groups": groups,
        "rounded": {k: round_half_up(v) for k, v in {**shares, **groups}.items()},
    }


def group_shares(shares, settings):
    out = {}
    for g, members in settings["groups"].items():
        if g.startswith("_"):
            continue
        out[g] = sum(shares[m] for m in members)
    return out


def round_half_up(x):
    return int(Decimal(repr(x)).quantize(Decimal("1"), rounding=ROUND_HALF_UP))
