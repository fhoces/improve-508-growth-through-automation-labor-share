# Understanding Growth Through Automation (Drozd, Taschereau-Dumouchel and Tavares, 2026): code written from the paper

The report is in [../IMPROVEMENT-REPORT.md](../IMPROVEMENT-REPORT.md). Section 7 says how to get the data and section 8 how to run the code.

- `code/run_all.py`: the whole computation. `estimate.py` is the model, `inputs_read.py` and `states.py` read the inputs.
- `code/concordance.tsv`: our list of old and new occupation codes. `code/choices.tsv`: the choices.
- `inputs/SOURCES.tsv`: the inputs, their addresses and hashes. The files are not here.
- `log/frozen.txt`: the target, the match rule and the choices, written before the estimate, with dated additions.
- `out/`: the results.
