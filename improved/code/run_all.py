"""One command: python3 code/run_all.py <inputs folder> [<out folder>] [<settings.json>]

Reads the respondent file named in settings.json from the inputs folder and writes out/shares.tsv
and out/run.txt. Never run on the authors' data: their file is not public.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import shares  # noqa: E402


def main(argv):
    if len(argv) < 2:
        sys.exit("usage: python3 code/run_all.py <inputs folder> [<out folder>] [<settings.json>]")
    here = os.path.dirname(os.path.abspath(__file__))
    inputs = argv[1]
    out = argv[2] if len(argv) > 2 else os.path.join(here, "..", "out")
    settings_path = argv[3] if len(argv) > 3 else os.path.join(here, "settings.json")
    with open(settings_path) as f:
        settings = json.load(f)
    path = os.path.join(inputs, settings["input_file"])
    try:
        rows = shares.read_rows(path, settings)
        res = shares.compute(rows, settings)
    except shares.InputError as e:
        sys.exit(f"STOP: {e}")
    os.makedirs(out, exist_ok=True)
    labels = settings["answer_labels"]
    with open(os.path.join(out, "shares.tsv"), "w") as f:
        f.write("item\tlabel\tcount\tshare_percent\trounded\n")
        for a in shares.ORDER:
            f.write(f"{a}\t{labels[a]}\t{res['counts'][a]}\t{res['shares'][a]:.6f}\t{res['rounded'][a]}\n")
        for g, v in res["groups"].items():
            f.write(f"{g}\tgroup of Figure 6\t\t{v:.6f}\t{res['rounded'][g]}\n")
    with open(os.path.join(out, "run.txt"), "w") as f:
        f.write(f"input: {settings['input_file']}\n")
        for k in ("sample_filter", "response_base", "unit", "weights"):
            f.write(f"{k}: {settings[k]['value']}\n")
        f.write(f"records after filter and unit: {res['n_records_after_filter_and_unit']}\n")
        f.write(f"answered: {res['n_answered']}; no answer (blank or outside the code map): {res['n_no_answer']}\n")
        f.write(f"incorporated in some: {res['shares']['some']:.6f} percent; extensively: {res['shares']['extensive']:.6f} percent\n")
    print(open(os.path.join(out, "run.txt")).read(), end="")


if __name__ == "__main__":
    main(sys.argv)
