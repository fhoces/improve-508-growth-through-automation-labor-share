# Improvement of "Understanding Growth Through Automation: The Neoclassical Perspective" (Drozd, Taschereau-Dumouchel and Tavares)

Version of November 2026 (first version: Federal Reserve Bank of Philadelphia, Working Paper 22-25, August 2022).

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy: Python code, written from the paper
by the census project, for the estimate of Section 5. It goes from public automation scores of 701 occupations and their employment to the
labor share. Everything is in `improved/`. It holds none of the authors' materials and no input data.

## Where to get the original materials

- **The paper**: https://www.lukasz-drozd.com/uploads/4/3/1/8/43183209/paper-paper.pdf. It names a replication package and gives no address
  for it. Section 2 of the report lists the places searched.
- **Automation scores** (Frey and Osborne, working paper of 17 September 2013, public):
  https://www.oxfordmartin.ox.ac.uk/downloads/academic/The_Future_of_Employment.pdf. Save it as `frey_osborne_2013.pdf`.
- **Employment by occupation, May 2016** (Bureau of Labor Statistics, public):
  https://www.bls.gov/oes/special-requests/oesm16nat.zip. Take `national_M2016_dl.xlsx` out of the zip file. The site refuses scripts, so
  download it in a browser.
- **The same by state**, only for one variant: https://www.bls.gov/oes/special-requests/oesm16st.zip. Keep it as a zip file.

The hashes of the files are in `improved/inputs/SOURCES.tsv`.

## Running

Python 3.11 with numpy, scipy, openpyxl and PyMuPDF. From `improved/`, with the files in `inputs/`:

    python3 code/run_all.py inputs

It takes about one minute and writes `out/checks.txt`, `out/choices.tsv` and `out/tableA1.tsv`. Without the state file it leaves one variant out.
