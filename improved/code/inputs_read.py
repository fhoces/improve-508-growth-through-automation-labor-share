"""Read the three input files: the score table of Frey and Osborne (printed appendix), and the national and the state employment table.

Nothing of these files is typed here. Codes, titles, scores and employment are read from the files.
"""
import io, re, zipfile
import fitz
import openpyxl

SOC = re.compile(r"^(\d\d-\d{4})$")
RANK = re.compile(r"^(\d{1,3})\.$")
PROB = re.compile(r"^(0?\.\d+|1\.0+|0|1)$")


def _parse(lines):
    """Rows of the appendix: rank, probability, (label), code, title, each on its own line."""
    rows, i = [], 0
    while i < len(lines):
        m = RANK.match(lines[i])
        if not m or i + 3 >= len(lines) or not PROB.match(lines[i + 1]):
            i += 1
            continue
        j = i + 2
        label = ""
        if lines[j] in ("0", "1") and SOC.match(lines[j + 1]):
            label, j = lines[j], j + 1
        if not SOC.match(lines[j]):
            i += 1
            continue
        rows.append(dict(rank=int(m[1]), p=float(lines[i + 1]), label=label, soc=lines[j], title=lines[j + 1]))
        i = j + 2
    return rows


def read_scores_pdf(path):
    d = fitz.open(path)
    lines = []
    for page in d:
        lines += [x.strip() for x in page.get_text().splitlines() if x.strip()]
    return _parse(lines)


def read_scores_text(path):
    with open(path, encoding="utf-8") as f:
        return _parse([x.strip() for x in f if x.strip()])


def read_states(path):
    """Rows of the May 2016 state file as dicts."""
    z = zipfile.ZipFile(path)
    name = [n for n in z.namelist() if n.endswith("state_M2016_dl.xlsx")][0]
    ws = openpyxl.load_workbook(io.BytesIO(z.read(name)), read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True)
    head = [str(h).strip() for h in next(it)]
    return [dict(zip(head, r)) for r in it if r[0] is not None]


def read_nation(path):
    """Employment by code from the national table of May 2016: the detailed codes and the broader codes. None where no number is printed."""
    ws = openpyxl.load_workbook(path, read_only=True).worksheets[0]
    it = ws.iter_rows(values_only=True)
    head = [str(h).strip().upper() for h in next(it)]
    out = {"detailed": {}, "broad": {}}
    for r in it:
        d = dict(zip(head, r))
        kind = str(d["OCC_GROUP"]).strip().lower()
        kind = "broad" if kind == "minor" else kind          # one of the four groups, postsecondary teachers, is a "minor" row
        if kind in out:
            n = d["TOT_EMP"]
            try:
                n = float(str(n).replace(",", ""))
            except ValueError:
                n = None
            out[kind][str(d["OCC_CODE"]).strip()] = n
    return out
