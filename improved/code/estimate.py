"""The model of Section 5.1: one parameter xi, estimated by employment-weighted likelihood on automation scores."""
import numpy as np
from scipy.optimize import minimize_scalar
from scipy.special import log_ndtr, ndtr

NU, G, T = 0.015, 0.08, 20.0


def reach(z, xi, nu=NU, T=T, second=True):
    """H(z; xi): the chance that a task at distance z is automated within T years, and its derivative in z."""
    a, s = nu + xi ** 2 / 2, xi * np.sqrt(T)
    d1, d2 = (a * T - z) / s, (-a * T - z) / s
    dens = np.exp(-d1 ** 2 / 2) / np.sqrt(2 * np.pi)
    if not second:                                   # wrong variant: only the end point counts
        return ndtr(d1), -dens / s
    tail = np.exp(2 * a * z / xi ** 2 + log_ndtr(d2))
    return ndtr(d1) + tail, -2 * dens / s + 2 * a / xi ** 2 * tail


def distance(p, xi, **k):
    """z with H(z; xi) = p, by bisection."""
    lo, hi = np.zeros_like(p), np.full_like(p, 1.0)
    while (reach(hi, xi, **k)[0] > p).any():
        hi *= 2
    if not k.get("second", True):
        lo = np.full_like(p, -1.0)
        while (reach(lo, xi, **k)[0] < p).any():
            lo *= 2
    for _ in range(80):
        mid = (lo + hi) / 2
        up = reach(mid, xi, **k)[0] > p
        lo, hi = np.where(up, mid, lo), np.where(up, hi, mid)
    return (lo + hi) / 2


def logdens(p, xi, **k):
    z = distance(p, xi, **k)
    return -z - np.log(-reach(z, xi, **k)[1])


class Fit:
    """The likelihood on a grid once for the distinct scores, so that a new set of weights costs little."""

    def __init__(self, scores, g=G, points=400, **k):
        self.k, self.p = k, scores
        self.grid = np.exp(np.linspace(np.log(0.01), np.log(np.sqrt(2 * g)), points + 1)[:-1])
        self.L = np.array([logdens(scores, x, **k) for x in self.grid])

    def curve(self, w):
        return self.L @ (w / w.sum())

    def xi(self, w):
        w = w / w.sum()
        keep = w > 0
        c = self.L[:, keep] @ w[keep]
        i = int(np.nanargmax(c))
        lo, hi = self.grid[max(i - 1, 0)], self.grid[min(i + 1, len(self.grid) - 1)]
        r = minimize_scalar(lambda x: -(w[keep] @ logdens(self.p[keep], x, **self.k)), bounds=(lo, hi), method="bounded", options=dict(xatol=1e-10))
        return r.x


def structure(xi, g=G, nu=NU):
    zeta = (nu + xi ** 2 / 2) / (g + nu)
    phig = nu * (1 - zeta) / zeta
    return dict(zeta=zeta, alpha=1 - zeta, sigma=xi / zeta, phi_g=phig, phi=phig / g, tfp=zeta * phig)


def model_cdf(p, xi, **k):
    """Share of tasks with a score of at most p: distances are exponential with mean one."""
    return np.exp(-distance(np.asarray(p, float), xi, **k))
