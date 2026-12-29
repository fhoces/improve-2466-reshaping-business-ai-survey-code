# Improvement report: Reshaping Business With Artificial Intelligence (MIT Sloan Management Review and BCG, 2017)

| | |
|---|---|
| Study | Reshaping Business With Artificial Intelligence: Closing the Gap Between Ambition and Action |
| Authors | Sam Ransbotham, David Kiron, Philipp Gerbert and Martin Reeves, 2017 |
| Version used | Fall 2017 research report, MIT Sloan Management Review in collaboration with The Boston Consulting Group, PDF linked from https://sloanreview.mit.edu/projects/reshaping-business-with-artificial-intelligence/ (22 pages) |
| Census score before | 3 of 7: method described (a survey stated as the one step, with the sample, the response base and the exclusions unprinted); survey responses not published |
| Census score after | 4 of 7: code for the chain to the main result, written from the report; mark "our code, never run on the authors' data" |
| Date | 28 December 2026 |
| Done by | Claude Opus 5.5, under the census project's improvement protocol |
| Cost | 3.19 dollars at API list prices: 1.56 for the searches, the code and its checks and 1.63 for the second check and this repository |

## 1. Summary
The main result is that about one in five organizations, 18 percent, have incorporated AI in some processes and offerings, and 5 percent have done so extensively (Figure 6, page 5). The authors published no code and no survey answers. This repository adds Python code that goes from respondent records, shaped as the report describes the survey, to the five shares and three groups of Figure 6, with every choice the report leaves open as a named switch; it has been tested on made-up files only, so it gives no number of the study.

## 2. What the authors published
The report, with the question and its five answers printed in Figure 6 and a short description of the survey (About the Research, page 2). No questionnaire, no topline, no crosstab and no respondent file. Searched on 28 December 2026: GitHub repositories (one reference list that names the title, not the authors'); DataCite (nothing); two web searches (summaries of the findings by the World Economic Forum and BCG, copies of the PDF, the 2018 follow-up report; no data); the report's page at BCG (one link, the same PDF). Earlier searches by the census project (Zenodo, Harvard Dataverse, the publisher's pages) found nothing either.

## 3. What was improved
`code/shares.py` and `code/run_all.py` hold the chain. The code reads one respondent file, applies the sample filter, keeps one record per organization if asked, maps the answer codes to the five printed answers, chooses the response base, computes the shares (weighted if asked), groups them as the figure does (adoption, pilots, no adoption) and rounds to whole percents. It writes the counts, the unrounded shares and the rounded shares.

`code/settings.json` holds every choice, with its page in the report, and the names of the columns. The real file's column names and answer codes are not known; they are mapped there.

`test/` holds a file of 12 made-up respondents with results computed by hand for each switch, a generator of a made-up file of 3,047 respondents shaped as page 2 describes the survey (112 countries, 21 industries, over two thirds outside the United States, with partial respondents, blank answers, a don't-know code and several respondents from one organization), the tests and the planted errors.

## 4. How it was checked
- The hand-computed file: the code gives the hand results to six decimals under the default and under each of four switches (40 checks).
- The made-up file of 3,047 respondents: each share equals an independent count written separately in the tests, with and without the completion filter; shares and groups add to 100; the one-per-organization switch keeps as many records as there are organizations, also after the completion filter; the file has the shape of page 2 (17 checks).
- The full command runs on the made-up file, and stops with a clear message when the file or a column is missing (3 checks).
- The grouping step run on the values printed in Figure 6 (22, 32, 23, 18 and 5) gives the printed groups 54, 23 and 23 (4 checks).
- In all, 64 of 64 checks passed. Eight errors are planted one at a time in copies of the code (a wrong filter, a wrong response base, two answer codes swapped, the organization switch ignored, pilots counted as adoption, weights ignored, blank organization ids merged, the organization step before the filter); the tests catch all eight.
- A run from a clean copy regenerated the made-up file byte for byte and gave identical shares.
- A second check by a new agent wrote its own code from the frozen note and the report and got the same shares on both made-up files under every switch. It planted the last two errors of the list above; the second was not caught at first, and one check was added for it. The code itself did not change.

## 5. What it does not do
It gives no number of the study: the survey answers are private, and made-up data never count. It does not rebuild the four maturity clusters (Pioneers, Investigators, Experimenters, Passives): the index of nine questions behind them is named but not described (note 2, page 15). It does not cover the other figures of the report. On the day the real file is run, the first check is the count of respondents (more than 3,000, page 2) and that the five shares round to the printed bars.

## 6. Choices the paper does not state
- Sample filter: all respondents (default) or complete respondents only. Page 2 names no screen.
- Response base: respondents who gave one of the five answers (default), or all respondents including blanks and don't-know. The five bars of Figure 6 add to 100 with no other segment.
- Unit: each respondent counts once (default), or one respondent per organization. The figures print "Percentage of respondents"; the text speaks of companies.
- Weights: none (default). No weighting is stated.
- Order of steps: the completion filter first, then one record per organization (the first in file order), then the response base. Under one record per organization, the record kept may be one with no answer; keeping the first respondent who answered instead is another reading (2,579 against 2,590 answered records on the made-up file).
- Answer codes and column names: mapped in the settings file.
Details are in `out/choices.tsv` and `code/settings.json`.

## 7. How to get the data
The survey answers are held by MIT Sloan Management Review and The Boston Consulting Group. The report names no access route. Nothing was obtained. The repository holds no data; the made-up files are made by `test/make_fake.py`.

## 8. How to run it
Python 3 with its standard library only. From the folder `improved/`:
`python3 test/make_fake.py test/fake-inputs` makes the made-up file; `python3 code/run_all.py test/fake-inputs out/made-up-run` runs the chain; `python3 test/run_tests.py` runs the checks; `python3 test/plant_errors.py` plants the errors. On the real file: `python3 code/run_all.py <folder with respondents.csv> out` after the columns and codes are mapped in `code/settings.json`.

## 9. Files
`improved/code/` (the chain and its settings), `improved/test/` (the hand-computed file and its expected values, the generator of the made-up file, the tests, the planted errors), `improved/out/` (checks, planted errors, choices, the run on the made-up file), `improved/inputs/SOURCES.tsv` (no input is public; the address of the report).
