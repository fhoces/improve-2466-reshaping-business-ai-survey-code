# Code for Figure 6 of "Reshaping Business With Artificial Intelligence" (2017)

What was done and how it was checked: see [the report](../IMPROVEMENT-REPORT.md).

The code goes from a file of survey respondents to the five shares of Figure 6 ("What is the level of AI adoption in your organization?", page 5) and its three groups (adoption, pilots, no adoption). The survey answers are not public, so it has run on made-up files only.

- `code/shares.py`: the steps (sample filter, one record per organization if asked, answer codes, response base, weights if asked, shares, groups, rounding).
- `code/run_all.py`: one command, `python3 code/run_all.py <inputs folder> [<out folder>] [<settings.json>]`. It stops with a message when the file or a column is missing.
- `code/settings.json`: every choice the report leaves open, with its page, and the map of column names and answer codes. Change values here, never in the code.
- `test/make_fake.py`: the made-up file of 3,047 respondents (seed 2466). `test/tiny.csv` and `test/tiny-expected.tsv`: 12 made-up respondents with results computed by hand.
- `test/run_tests.py`: the checks (results in `out/checks.txt`). `test/plant_errors.py`: errors planted one at a time (results in `out/planted.txt`).
- `out/choices.tsv`: the choices with their place in the report.
