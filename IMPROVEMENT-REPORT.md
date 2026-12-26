# Improvement report: the labor share implied by automation scores

| | |
|---|---|
| Study | Understanding Growth Through Automation: The Neoclassical Perspective |
| Authors | Lukasz A. Drozd, Mathieu Taschereau-Dumouchel and Marina M. Tavares, 2022, revised 2026 |
| Version used | Version of November 2026, 68 pages, https://www.lukasz-drozd.com/uploads/4/3/1/8/43183209/paper-paper.pdf . Page numbers are the printed ones |
| Census score before | 4 of 7: code not published |
| Census score after | 6 of 7: code written by the census project runs from public files and gives the main number; the automation scores are those that another study published, and two rates are taken as printed; mark "our code" |
| Date | 25 December 2026 |
| Done by | Claude Opus 5.6 (search, code, checks, report, and a second check by a separate agent), under the census project's improvement protocol |
| Cost | 3.34 dollars at API list prices: 1.19 for the searches, the code and its checks and 2.15 for the second check and this repository |

## 1. Summary
The paper estimates one parameter of its model on automation scores of 701 occupations and derives from it the share of labor in income. The authors name a replication package, but no address for it. This work adds code for this estimate. It
gives a labor share of 0.663, as printed (page 34).

## 2. What the authors published
- The paper, on the site of one author, and slides of April 2026. The paper gives the model, the estimator and its settings in full. It speaks of a replication package (page A-27) and gives no address.
- The Federal Reserve Bank of Philadelphia published the first version, Working Paper 22-25 of August 2022. That version does not have this estimate. It names two Mathematica notebooks for algebra in its proofs and gives no address for them.
- Searched on 18 and 20 November and 25 December 2026: the pages of the bank and of one author, GitHub, the archives that DataCite covers, and the web. No code was found.

## 3. What was improved
- **The estimator** (`code/estimate.py`). A task is automated when falling costs reach it, so each score is the chance to cross a distance within 20 years. The program finds the distance behind each score and the one parameter that makes the scores
  of all jobs most likely.
- **The inputs** (`code/inputs_read.py`). The program reads the 702 scores from the table that Frey and Osborne printed, and employment from the federal table of May 2016.
- **The match of old and new occupation codes** (`code/concordance.tsv`). The paper says how many codes change and does not list them. The list is ours.
- **Checks, wrong versions and variants** (`code/run_all.py`).

## 4. How it was checked
The target, the match rule and the choices were written down before any estimate was computed (`log/frozen.txt`). All checks are in `out/checks.txt`.

| Check | Ours | Paper | Result |
|---|---|---|---|
| Labor share (main) | 0.6629 | 0.663 | passed |
| Estimated parameter | 0.1845 | 0.1845 | passed |
| Occupations in the estimate | 701 | 701 | passed |
| Jobs in these occupations | 135,694,540 | 135,694,540 | passed |
| Shares of jobs with a low, middle and high score, data and model, 6 numbers | equal at the printed decimal | | passed |
| Largest distance between data and model | 0.1069 | 0.1069 | passed |
| Labor share for four other rates of innovation (Table A1) | 0.418, 0.507, 0.573, 0.623 | 0.418, 0.507, 0.573, 0.623 | passed |
| Spread of the labor share over 1,000 draws of occupations | 0.031 | 0.029 | within the limit set before (0.003) |
| 95 percent range over the draws | 0.593 to 0.713 | 0.599 to 0.712 | within the limit set before (0.010) |

One check falls short: the lower end of one range of Table A1 (0.297 against 0.307), which hangs on the draws. The paper gives the seed of its draws and not the software.

**An error of ours in the first run.** The first run gave 0.6570, with 700 occupations and 134,124,340 jobs. The program had read no jobs for postsecondary teachers (1,530,010 jobs), because the federal table marks this group in another way than
the other three groups. With the row read, the result was 0.6627, with 701 occupations and 135,654,350 jobs. The choices written down before the run name this group as one of the four, so no choice was changed.

**The list of codes was drawn up twice.** Tables of 2010 and 2012 had helped with the first list. They were copies from a web archive, which the rules of this work do not allow, so the list could not stand on them. A new agent drew up the list again. It got the titles
of the 18 old codes, the rows of the table of 2016 and what the paper says about the list. It did not see the first list, the archive files, any total or any estimate. Its list equals the first one but for one entry: it adds special education teachers, all other, to
teachers and instructors, all other, and says that it is not sure of this. This list is the one used now. With it the labor share moves from 0.6627 to 0.6629, and the number of jobs, the parameter and all of Table A1 except the draws come out as printed. We already knew
that this occupation closes the gap to the printed number of jobs when the new list came; the agent that drew it up did not. With either list the main number rounds to 0.663. The steps are in the dated notes of `log/frozen.txt`.

**What explains the spread.** Our spread of 0.031 is above the printed 0.029, and chance hardly explains it: of 400 sets of 1,000 draws, fewer than 1 in 100 have a spread as low as the printed one. After the result was known, the second check tried ten ways to
make the draws from the printed seed, with nine orders of the occupations. One gives the printed numbers: numpy's function "multinomial", with the occupations in the order of the score table. With it the spread is 0.0293 and the range 0.599 to 0.712, as
printed, and the spreads and ranges for the other four rates agree within 0.001. This speaks for the same estimator and the same data, with other draws. With 100,000 draws the spread is 0.032 and the range 0.590 to 0.713.

Six wrong versions were run, and all miss 0.663: equal weights (0.690), a horizon of 10 years (0.409), only the end point counts (0.528), an innovation rate of 7 percent (0.623), scores given to other occupations at random (0.700), and scores turned
around (0.729). A second route, with the distribution that a statistics package offers for crossing times, gives the same parameter. A run from a clean copy gave the same files.

**The second check.** A separate agent computed the labor share with its own program, before it saw this code, from the written choices, the list of codes and the inputs. It used another way to get the density: the slope of the distribution of
scores, by differences. With the first list of codes it got a labor share of 0.66270 and a parameter of 0.184626. This program gave 0.66270 and 0.184625. Two errors put into a copy on purpose were caught by the checks. The second check changed no result. It added the explanation of the spread.

## 5. What it does not do
- It does not judge the automation scores. They are those of Frey and Osborne, as printed.
- It does not compute the two rates again that the paper sets: 8 percent for innovation and 1.5 percent for growth. The labor share depends on them: with 6 percent for innovation it is 0.573.
- It does not cover the theory or the other figures of the paper.

## 6. Choices the paper does not state
The full list is in `out/choices.tsv`. Those that matter:

- **The list of codes.** Thirteen old codes take the sum of their successors, four groups keep their broader row, and one occupation is left out. The paper gives these numbers, and our list has the same ones. The paper cites a page of the Bureau of Labor Statistics that refuses scripts, so we could not compare with it. Without the 17 occupations the labor share is
  0.630.
- **The source of employment.** The estimate was first planned with the state file of the same survey, because the national file was not at hand. It came before any estimate was made. The state file gives 0.661.

## 7. How to get the data
All inputs are public and need no account. The addresses, dates and hashes are in `inputs/SOURCES.tsv`.

- `frey_osborne_2013.pdf`: the working paper of Frey and Osborne, with the table of scores.
- `national_M2016_dl.xlsx`: the national employment table of May 2016 of the Bureau of Labor Statistics. The site refuses scripts, so a person has to download it.
- `oesm16st.zip`: the state file of the same survey, for one variant. Without it the program leaves the variant out.

## 8. How to run it
Python 3.11 with numpy 1.26.4, scipy 1.13.1, openpyxl 3.1 and PyMuPDF 1.27.2. From the folder `improved/`, with the files in `inputs/`:

    python3 code/run_all.py inputs

It takes about one minute, most of it for the draws.

## 9. Files
There is no folder with files of the authors.

- `code/run_all.py`: the whole computation. It uses `estimate.py` (the model), `inputs_read.py` and `states.py` (the inputs), and `concordance.tsv` (the list of codes).
- `inputs/SOURCES.tsv`: the inputs and where they come from.
- `log/frozen.txt`: the target, the match rule and the choices, with dated additions.
- `out/`: `checks.txt`, `choices.tsv`, and `tableA1.tsv` (our Table A1 beside the printed one).
