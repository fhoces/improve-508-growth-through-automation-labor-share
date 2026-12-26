"""National employment of each occupation from the state file of the same release: every published cell bounds it, by its rounded number of jobs and its rounded location quotient."""
import numpy as np

AWAY = {"GU", "PR", "VI"}


def national_from_states(rows):
    num = lambda x: float(x) if isinstance(x, (int, float)) else (float(x.replace(",", "")) if isinstance(x, str) and x.replace(",", "").replace(".", "", 1).isdigit() else None)
    key = lambda r, *names: next(r[k] for k in names if k in r)
    total, cells = {}, {}
    for r in rows:
        st = str(key(r, "ST", "PRIM_STATE")).strip()
        if st in AWAY:
            continue
        code, e = str(r["OCC_CODE"]).strip(), num(r["TOT_EMP"])
        group = str(key(r, "OCC_GROUP", "GROUP")).strip().lower()
        group = "broad" if group == "minor" else group
        if code == "00-0000":
            total[st] = e
        elif group in ("detailed", "broad"):
            lq = num(key(r, "LOC_QUOTIENT", "LOC_Q", "LOC QUOTIENT"))
            cells.setdefault((group, code), []).append((st, e, lq))
    N = sum(total.values())
    out = {"detailed": {}, "broad": {}}
    for (group, code), c in cells.items():
        lo, hi = 0.0, np.inf
        for st, e, lq in c:
            if e is None or lq is None:
                continue
            k = N / total[st]
            lo = max(lo, (e - 5) * k / (lq + .005))
            if lq > .005:
                hi = min(hi, (e + 5) * k / (lq - .005))
        out[group][code] = (lo + hi) / 2 if np.isfinite(hi) else None
    # postsecondary teachers have no row of their own in this file: the sum of their detailed codes
    out["broad"].setdefault("25-1000", sum(v for k, v in out["detailed"].items() if k.startswith("25-1") and v))
    return out["detailed"], out["broad"], N
