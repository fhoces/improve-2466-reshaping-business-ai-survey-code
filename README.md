# Improvement of "Reshaping Business With Artificial Intelligence: Closing the Gap Between Ambition and Action" (Ransbotham, Kiron, Gerbert and Reeves)

MIT Sloan Management Review and The Boston Consulting Group, research report, Fall 2017.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the report
by the census project, that goes from survey respondent records to the shares of Figure 6 (the level of AI adoption), with tests on made-up files.
Everything is in `improved/`. It holds none of the authors' materials and no data.

## Where to get the original materials

- **The report**: https://sloanreview.mit.edu/projects/reshaping-business-with-artificial-intelligence/ (the PDF is linked from that page). The authors
  published no code and no data. Section 2 of the report lists the places searched.
- **The survey answers** (spring 2017, more than 3,000 respondents): held by MIT Sloan Management Review and The Boston Consulting Group. The report
  names no way to obtain them.

## Running

Python 3 with its standard library only. From `improved/`:

    python3 test/make_fake.py test/fake-inputs                 # the made-up file of 3,047 respondents
    python3 code/run_all.py test/fake-inputs out/made-up-run   # the chain on the made-up file
    python3 test/run_tests.py                                  # the checks
    python3 test/plant_errors.py                               # planted errors, each must be caught

On the real file: map its column names and answer codes in `code/settings.json`, then `python3 code/run_all.py <folder with respondents.csv> out`.
