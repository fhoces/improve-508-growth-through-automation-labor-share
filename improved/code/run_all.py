"""python3 code/run_all.py <inputs folder> [<out folder>]
From the printed automation scores of Frey and Osborne and the BLS employment table of May 2016 to the labor share of Section 5.2."""
import csv
import os
import shutil
import sys

import numpy as np
from scipy.optimize import minimize_scalar
from scipy.stats import invgauss

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import estimate as E  # noqa: E402
import inputs_read as R  # noqa: E402

I = sys.argv[1]
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(os.path.dirname(HERE), "out")
os.makedirs(OUT, exist_ok=True)
SCORES, NATION, STATES = (os.path.join(I, f) for f in ("frey_osborne_2013.pdf", "national_M2016_dl.xlsx", "oesm16st.zip"))
for f in (SCORES, NATION):
    if not os.path.exists(f):
        raise SystemExit("STOP: input missing: %s. Its address is in inputs/SOURCES.tsv." % os.path.basename(f))

table = R.read_scores_pdf(SCORES)
if [r["rank"] for r in table] != list(range(1, len(table) + 1)):
    raise SystemExit("STOP: the score table was not read completely")
conc = {r["historical_code"]: r for r in csv.DictReader(open(os.path.join(HERE, "concordance.tsv")), delimiter="\t")}


def join(jobs, groups):
    """One row for each occupation of the score table, with its employment. jobs: detailed codes. groups: broader codes."""
    rows, lost, used = [], [], []
    for r in table:
        c = conc.get(r["soc"])
        if c is None:
            parts, kind = [r["soc"]], "same code"
        elif c["kind"] == "excluded":
            continue
        elif c["kind"] == "group":
            parts, kind = [], "group"
        else:
            parts, kind = c["parts_2016"].split(), "sum of successors"
        n = groups.get(r["soc"]) if kind == "group" else sum(jobs[x] for x in parts if jobs.get(x) is not None) if any(jobs.get(x) is not None for x in parts) else None
        lost += [x for x in parts if jobs.get(x) is None]
        used += parts
        rows.append(dict(r, jobs=n or 0.0, kind=kind, missing=n is None))
    twice = {x for x in used if used.count(x) > 1}
    return rows, lost, twice


nation = R.read_nation(NATION)
rows, lost, twice = join(nation["detailed"], nation["broad"])
p, w = np.array([r["p"] for r in rows]), np.array([r["jobs"] for r in rows], float)
order, back = np.unique(p, return_inverse=True)
fit = E.Fit(p)
xi = fit.xi(w)
s = E.structure(xi)

lines, fails = [], 0


def check(group, name, ours, target, ok):
    lines.append("%-6s %-5s %-62s ours %-28s paper %s" % ("passed" if ok else "FAILED", group, name, ours, target))


def near(x, target):
    d = len(target.split(".")[1]) if "." in target else 0
    return round(x, d) == float(target)


check("MAIN", "labor share alpha, g = 8 percent (p. 34)", "%.5f" % s["alpha"], "0.663", near(s["alpha"], "0.663"))
check("MAIN2", "xi (p. 34)", "%.5f" % xi, "0.1845", near(xi, "0.1845"))
check("count", "rows of the score table, distinct scores", "%d, %d" % (len(table), len({r["p"] for r in table})), "702, 182", (len(table), len({r["p"] for r in table})) == (702, 182))
check("count", "lowest and highest score", "%s, %s" % (min(r["p"] for r in table), max(r["p"] for r in table)), "0.0028, 0.99", (min(p), max(p)) == (0.0028, 0.99))
check("count", "occupations with employment", str(sum(~np.array([r["missing"] for r in rows]))), "701", sum(not r["missing"] for r in rows) == 701)
check("count", "jobs in these occupations", "{:,.0f} ({:+.3f} percent)".format(w.sum(), 100 * (w.sum() / 135694540 - 1)), "135,694,540 (within 0.05 percent)", abs(w.sum() / 135694540 - 1) <= 5e-4)
lines.append("       note  codes without a number in the BLS table: %s; codes used twice: %s" % (", ".join(lost) or "none", ", ".join(twice) or "none"))
for k, v in dict(sigma="0.547", phi="0.369", zeta="0.337").items():
    check("other", k, "%.5f" % s[k], v, near(s[k], v))
check("other", "decline of the frontier, percent a year", "%.4f" % (100 * s["phi_g"]), "2.95", near(100 * s["phi_g"], "2.95"))
check("other", "TFP growth, percent a year (0.337 x 0.0295)", "%.4f" % (100 * s["tfp"]), "0.994", near(100 * s["tfp"], "0.994"))

W = w / w.sum()
cuts = [(p < 0.3), (p >= 0.3) & (p < 0.7), (p >= 0.7)]
F = E.model_cdf(np.array([0.3, 0.7]), xi)
for name, d, m, a, b in zip(("below 0.3", "0.3 to 0.7", "0.7 and more"), [100 * W[c].sum() for c in cuts], [100 * F[0], 100 * (F[1] - F[0]), 100 * (1 - F[1])], ("31.1", "20.2", "48.7"), ("26.2", "26.4", "47.4")):
    check("other", "share of jobs with a score %s, data" % name, "%.3f" % d, a, near(d, a))
    check("other", "share of jobs with a score %s, model" % name, "%.3f" % m, b, near(m, b))
emp = np.array([W[p <= q].sum() for q in order])
mod = E.model_cdf(order, xi)
gap = max(np.abs(emp - mod).max(), np.abs(np.r_[0, emp[:-1]] - mod).max())
check("other", "largest distance between the two distributions", "%.5f" % gap, "0.1069", near(gap, "0.1069"))
g_of = lambda alpha: 100 * ((E.NU + xi ** 2 / 2) / (1 - alpha) - E.NU)
check("other", "labor shares of 0.57 and 0.65 are reached at g, percent", "%.3f, %.3f" % (g_of(.57), g_of(.65)), "5.95, 7.65", near(g_of(.57), "5.95") and near(g_of(.65), "7.65"))
c = fit.curve(w)
peaks = int(((c[1:-1] > c[:-2]) & (c[1:-1] > c[2:])).sum())
check("other", "peaks of the likelihood on the grid", str(peaks), "1", peaks == 1)


def invgauss_loglik(x):
    """Second route: the time to cross a distance z has an inverse Gaussian distribution. Bisection on scipy's function, slope by differences."""
    a = E.NU + x ** 2 / 2
    H = lambda z: invgauss.cdf(E.T, mu=(z / a) / (z ** 2 / x ** 2), scale=z ** 2 / x ** 2)
    lo, hi = np.full_like(order, 1e-9), np.full_like(order, 60.0)
    for _ in range(70):
        m = (lo + hi) / 2
        up = H(m) > order
        lo, hi = np.where(up, m, lo), np.where(up, hi, m)
    z = (lo + hi) / 2
    h = 1e-5 * np.maximum(z, 1e-3)
    return np.bincount(back, W) @ (-z - np.log((H(z - h) - H(z + h)) / (2 * h)))


second = minimize_scalar(lambda x: -invgauss_loglik(x), bounds=(0.1, 0.3), method="bounded", options=dict(xatol=1e-9)).x
check("other", "second route, inverse Gaussian distribution of scipy: xi", "%.6f" % second, "same as the first, %.6f" % xi, abs(second - xi) < 2e-6)

# resampling: 1,000 draws of the occupations
rng = np.random.default_rng(20261110)
n = len(p)
draws = []
for _ in range(1000):
    k = np.bincount(rng.integers(0, n, n), minlength=n) * w
    draws.append(fit.xi(k))
draws = np.array(draws)
check("other", "spread of xi over 1,000 draws", "%.5f" % draws.std(ddof=1), "0.0149 (within 0.003)", abs(draws.std(ddof=1) - .0149) <= .003)
A1 = {4: ("0.582", "0.418", "0.051", "0.307", "0.503"), 5: ("0.493", "0.507", "0.043", "0.413", "0.580"), 6: ("0.427", "0.573", "0.037", "0.492", "0.636"),
      7: ("0.377", "0.623", "0.033", "0.551", "0.679"), 8: ("0.337", "0.663", "0.029", "0.599", "0.712")}
with open(os.path.join(OUT, "tableA1.tsv"), "w") as f:
    f.write("g_percent\tzeta\talpha\tsd\tlow\thigh\tpaper_zeta\tpaper_alpha\tpaper_sd\tpaper_low\tpaper_high\n")
    for g, t in A1.items():
        q = E.structure(xi, g / 100)
        a = E.structure(draws, g / 100)["alpha"]
        lo, hi = np.percentile(a, [2.5, 97.5])
        f.write("%d\t%.4f\t%.4f\t%.4f\t%.4f\t%.4f\t%s\n" % (g, q["zeta"], q["alpha"], a.std(ddof=1), lo, hi, "\t".join(t)))
        check("other", "Table A1, g = %d: zeta, alpha" % g, "%.4f, %.4f" % (q["zeta"], q["alpha"]), t[0] + ", " + t[1], near(q["zeta"], t[0]) and near(q["alpha"], t[1]))
        check("other", "Table A1, g = %d: spread, range (own draws)" % g, "%.4f, %.4f to %.4f" % (a.std(ddof=1), lo, hi), "%s, %s to %s" % t[2:],
              abs(a.std(ddof=1) - float(t[2])) <= .003 and max(abs(lo - float(t[3])), abs(hi - float(t[4]))) <= .010)

lines.append("")
lines.append("TESTS THAT MUST MISS 0.663")
alpha = lambda x, g=.08: E.structure(x, g)["alpha"]
perm = np.random.default_rng(1).permutation(n)
flip = 1 - p
tests = {"T1 equal weights": alpha(fit.xi(np.ones(n))), "T2 T = 10": alpha(E.Fit(p, T=10.0).xi(w)), "T3 only the end point, no first passage": alpha(E.Fit(p, second=False).xi(w)),
         "T4 g = 7 percent": alpha(xi, .07), "T5 scores given to other occupations at random": alpha(fit.xi(w[perm])), "T6 scores replaced by 1 - score": alpha(E.Fit(flip).xi(w))}
for k, a in tests.items():
    lines.append("%-6s %-50s %.4f" % ("passed" if not near(a, "0.663") else "FAILED", k, a))

lines.append("")
lines.append("VARIANTS")
if os.path.exists(STATES):
    from states import national_from_states
    j, b, total = national_from_states(R.read_states(STATES))
    r2, l2, _ = join(j, b)
    w2 = np.array([r["jobs"] for r in r2])
    x2 = fit.xi(w2)
    lines.append("employment put together from the state file (first form of choice C1): alpha %.4f, xi %.5f, jobs %s" % (alpha(x2), x2, "{:,.0f}".format(w2.sum())))
plain = [i for i, r in enumerate(rows) if r["kind"] == "same code"]
wp = np.zeros(n); wp[plain] = w[plain]
x3 = fit.xi(wp)
lines.append("only the %d occupations whose code did not change: alpha %.4f, xi %.5f" % (len(plain), alpha(x3), x3))
w4 = w.copy()
w4[[r["soc"] for r in rows].index("25-3999")] -= nation["detailed"]["25-2059"]
x4 = fit.xi(w4)
lines.append("the first list of codes, without special education teachers, all other (25-2059): alpha %.5f, xi %.5f, jobs %s" % (alpha(x4), x4, "{:,.0f}".format(w4.sum())))
# second diagnostic, added by the second check: the same seed, and the generator's "multinomial" function for how often each occupation is drawn
rng = np.random.default_rng(20261110)
d2 = np.array([fit.xi(rng.multinomial(n, np.full(n, 1 / n)) * w) for _ in range(1000)])
lines.append("DIAGNOSTIC, made after the result: with the printed seed, and the number of times each occupation is drawn taken from numpy's multinomial function, the spread of xi is %.4f (paper 0.0149)" % d2.std(ddof=1))
for g, t in A1.items():
    a = E.structure(d2, g / 100)["alpha"]
    lo, hi = np.percentile(a, [2.5, 97.5])
    lines.append("           Table A1, g = %d: spread, range  ours %.4f, %.4f to %.4f   paper %s, %s to %s" % ((g, a.std(ddof=1), lo, hi) + t[2:]))
if w.sum() and any(r["missing"] for r in rows):
    lines.append("occupations without a number: " + ", ".join(r["soc"] for r in rows if r["missing"]))

shutil.copy(os.path.join(HERE, "choices.tsv"), os.path.join(OUT, "choices.tsv"))
with open(os.path.join(OUT, "checks.txt"), "w") as f:
    f.write("\n".join(lines) + "\n")
print("\n".join(lines))
