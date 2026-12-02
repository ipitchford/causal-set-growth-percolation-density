"""Reproduce the sharp example, its figure, and the winding-amplitude check."""
import argparse
import json
from fractions import Fraction
from math import comb
from pathlib import Path

import mpmath as mp

def _check(condition, label):
    """Explicit check that is not removed by python -O."""
    if not condition:
        raise SystemExit("CHECK FAILED: " + label)



def choose(n, k):
    return comb(n, k) if 0 <= k <= n else 0


def support(largest):
    return [0] + [1 << j for j in range(largest.bit_length()) if 1 << j <= largest]


def transformed_rows(n):
    """Return T_i(n)/2**n for i = 0,...,3, as integers."""
    indices = support(n + 3)
    coefficients = [sum(choose(n, ell - j) for ell in indices) for j in range(4)]
    return [sum(comb(i, j) * 2**j * coefficients[j] for j in range(i + 1))
            for i in range(4)]


def row_statistics(n):
    _, first, second, third = transformed_rows(n)
    x = Fraction(second, first)
    y = Fraction(third, second)
    h1, h2 = x / (1 + x), y / (1 + y)
    diamond = x * (1 + y) / ((2 + x) * (3 + 3*x + x*y))
    return x, y, h1, h2, diamond


def amplitude(stages, precision):
    mp.mp.dps = precision
    phases = [mp.exp(mp.j * mp.log(mp.log(mp.e+j)) / 4) for j in range(stages + 1)]
    products = [mp.mpc(1), mp.mpf(1)]
    for n in range(1, stages + 1):
        normaliser = mp.fsum(comb(n, k) * phases[k] for k in range(n + 1))
        products[0] *= 1 - 1 / normaliser
        products[1] *= 1 - mp.mpf(2)**(-n)
    lower = mp.sqrt(1 - (1 + 1/mp.e)/16)
    tail = abs(products[0]) * mp.expm1(mp.mpf(2)**(-stages) / lower)
    return {"amplitude_real": mp.nstr(products[0].real, 30),
            "amplitude_imag": mp.nstr(products[0].imag, 30),
            "quantum_measure": mp.nstr(abs(products[0])**2, 30),
            "absolute_truncation_bound": mp.nstr(tail, 10),
            "classical_originary_probability": mp.nstr(products[1], 30)}


def plot(destination):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    matplotlib.rcParams.update({"font.family": "DejaVu Sans", "font.size": 9,
                                "pdf.fonttype": 42, "axes.spines.top": False,
                                "axes.spines.right": False})
    times = range(14, 801)
    values = [row_statistics(n) for n in times]
    fig, (top, bottom) = plt.subplots(2, 1, sharex=True, figsize=(7.1, 3.9),
                                     gridspec_kw={"height_ratios": [1.1, 1]})
    top.plot(times, [float(v[2]) for v in values], color="#16665e", label="First coordinate", lw=1.9)
    top.plot(times, [float(v[3]) for v in values], color="#ab4a79", ls="--", label="Second coordinate", lw=1.2)
    top.set_ylabel("Compact ratio")
    top.legend(loc="upper right", frameon=False, ncol=2, fontsize=8)
    bottom.plot(times, [float(v[3]-v[2]) for v in values], color="#6c5089", lw=1.3)
    bottom.axhline(0, color="#898383", lw=.6)
    for j in range(3, 9):
        n = 3 * 2**j - 3
        value = row_statistics(n)
        bottom.scatter(n, float(value[3]-value[2]), color="#bc662a", s=16, zorder=3)
    bottom.set_ylabel("Second minus first")
    bottom.set_xlabel("Number of past elements, n")
    fig.tight_layout()
    fig.savefig(destination, bbox_inches="tight", metadata={"CreationDate": None})
    plt.close(fig)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plot", type=Path)
    args = parser.parse_args()
    # Compare a direct construction with the sparse, factored formula.
    couplings = [sum(choose(k, ell) * 2**ell for ell in support(k)) for k in range(90)]
    for n in range(75):
        for i, row in enumerate(transformed_rows(n)):
            _check(2**n * row == sum(comb(n, j)*couplings[i+j] for j in range(n+1)), "reproduce.py line 89")
    limits = [Fraction(19, 7), Fraction(63, 19), Fraction(19, 26), Fraction(63, 82),
              Fraction(574, 4653)]
    _check(limits[-1] - Fraction(3, 25) == Fraction(391, 116325), "reproduce.py line 92")
    output = {"direct_transform_checks": 300,
              "columns": ["r1", "r2", "h1", "h2", "diamond"],
              "crossings": {str(3*2**j-3): [round(float(x), 10) for x in row_statistics(3*2**j-3)]
                            for j in [3, 5, 7, 9, 11, 13]},
              "analytic_limits": [str(x) for x in limits],
              "80_births_65_digits": amplitude(80, 65),
              "120_births_90_digits": amplitude(120, 90)}
    a80, a120 = output["80_births_65_digits"], output["120_births_90_digits"]
    for key in ("amplitude_real", "amplitude_imag", "quantum_measure"):
        _check(abs(mp.mpf(a80[key]) - mp.mpf(a120[key])) < mp.mpf(10)**-20, "amplitude agreement " + key)
    _check(mp.mpf(a120["absolute_truncation_bound"]) < mp.mpf("2.3e-37"), "truncation bound below 2.3e-37")
    _check(abs(mp.mpf(a120["amplitude_real"]) - mp.mpf("0.288537645184")) < mp.mpf("5e-13"), "printed real part")
    _check(abs(mp.mpf(a120["amplitude_imag"]) - mp.mpf("0.023654625413")) < mp.mpf("5e-13"), "printed imaginary part")
    _check(abs(mp.mpf(a120["quantum_measure"]) - mp.mpf("0.083813513992")) < mp.mpf("5e-13"), "printed quantum measure")
    last = row_statistics(3*2**13-3)
    _check(abs(last[0] - Fraction(19, 7)) < Fraction(1, 100) and abs(last[1] - Fraction(63, 19)) < Fraction(1, 100), "crossings approach 19/7, 63/19")
    _check(last[3] - last[2] > Fraction(1, 30), "compact gap stays positive")
    print(json.dumps(output, indent=2))
    if args.plot:
        plot(args.plot)
