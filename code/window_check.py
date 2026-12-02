"""Exact checks of the coupling-uniform growing-window bound (Theorem 4.6).

For many nonnegative inputs t (t_1 > 0), including inputs with zeros, finite support,
huge spikes and arbitrarily small couplings, this script computes in exact rational
arithmetic

  * the variation V_L of h_1 and the bound V_L <= 1 + 2 log(L+1)            (Lemma 4.4)
  * the exact one-birth distance between the effective subset law at a post with n
    ancestors and the originary-percolation subset law with parameter h_1(n), and
    compares it with the per-birth bound of Lemma 4.5
        12 d^2 / L + 4 d^2 |h_1(L-1) - h_1(L-2)| + d * sum_{k=n}^{n+d-3} |h_1(k+1)-h_1(k)|
    (d earlier era vertices, L = n + d - 1)
  * the summed bound sum_{n<N} sum_{d<=H} (one-birth distance) <= 27 H^3 (1 + log(N+H)).

Both subset laws are exchangeable, so their total-variation distance equals that of
their size laws, which is what is computed exactly. Because 12 d^2 / L >= 1 when L is small, the
small-n sweep is a consistency check; a second sweep at n = 256, 1024, 4096 (d = 3, 4, 5) tests the
per-birth bound where it is below one, and the script requires that most of those bounds are < 1.
The comparisons involving log(...) use floating-point logarithms (exact rationals elsewhere). Checks raise SystemExit on failure (valid
under python -O). Standard library only. Run: python3 window_check.py
"""
from fractions import Fraction as F
from math import comb, log
import json
import sys

FAILURES = []


def check(condition, message):
    if not condition:
        FAILURES.append(message)
        raise SystemExit("CHECK FAILED: " + message)


def rows(t, nmax):
    """T_i(n) for 1 <= i, 0 <= n <= nmax, from the Pascal recursion."""
    T = [list(t[1:])]
    for _ in range(nmax):
        prev = T[-1]
        T.append([prev[i] + prev[i + 1] for i in range(len(prev) - 1)])
    return T  # T[n][i-1] = T_i(n)


def h1(T, n):
    return F(T[n][1], T[n + 1][0])


def size_law_actual(T, n, d):
    w = [comb(d, k) * T[n][k - 1] for k in range(1, d + 1)]
    z = sum(w)
    return [F(x, z) for x in w]


def size_law_percolation(v, d):
    if v == 0:
        return [F(1)] + [F(0)] * (d - 1)
    w = [comb(d, k) * v**k * (1 - v)**(d - k) for k in range(1, d + 1)]
    z = sum(w)
    return [x / z for x in w]


def tv(a, b):
    return sum(abs(x - y) for x, y in zip(a, b)) / 2


def inputs():
    out = {}
    out["geometric_3"] = [F(3)**k for k in range(80)]
    out["constant"] = [F(1)] * 80
    out["eps_tail"] = [F(1), F(1)] + [F(1, 2**60)] * 78          # t_1 = 1, t_k = eps
    out["finite_support_gap"] = [F(1), F(1), F(0), F(0), F(0), F(1)] + [F(0)] * 74
    out["tree_only"] = [F(1), F(1)] + [F(0)] * 78
    out["dyadic_spikes"] = [F(1) + (F(16)**j if j & (j - 1) == 0 and j > 0 else 0) for j in range(80)]
    out["powers_of_two_only"] = [F(1) if k == 0 else (F(k) if k & (k - 1) == 0 else F(0)) for k in range(80)]
    out["superexponential"] = [F(2)**(k * k) for k in range(80)]
    out["tiny_then_huge"] = [F(1), F(1, 10**30)] + [F(10)**(3 * k) for k in range(2, 80)]
    out["alternating"] = [F(1), F(1)] + [F(5) if k % 2 else F(0) for k in range(2, 80)]
    # positive-ratio inputs t_{k+1} >= a t_k used for actual posts
    out["noise_b2"] = [sum(F(comb(k, l)) * 2**l for l in range(k + 1) if l == 0 or (l & (l - 1) == 0)) for k in range(80)]
    return out


def big_input(name, length):
    if name == "dyadic_spikes":
        return [1 + (16**j if j > 0 and j & (j - 1) == 0 else 0) for j in range(length)]
    if name == "powers_of_two_only":
        return [1 if k == 0 else (k if k & (k - 1) == 0 else 0) for k in range(length)]
    if name == "alternating":
        return [1, 1] + [5 if k % 2 else 0 for k in range(2, length)]
    if name == "finite_support_gap":
        return [1, 1, 0, 0, 0, 1] + [0] * (length - 6)
    if name == "eps_tail":
        return [F(1), F(1)] + [F(1, 2**60)] * (length - 2)
    if name == "noise_b2":
        sig = lambda l: l == 0 or (l & (l - 1) == 0)
        return [sum(comb(k, l) * 2**l for l in range(k + 1) if sig(l)) for k in range(length)]
    raise ValueError(name)


def T_direct(t, i, n):
    return sum(comb(n, j) * t[i + j] for j in range(n + 1))


def h1_direct(t, n):
    return F(T_direct(t, 2, n)) / T_direct(t, 1, n + 1)


def size_law_direct(t, n, d):
    w = [comb(d, k) * T_direct(t, k, n) for k in range(1, d + 1)]
    z = sum(w)
    return [F(x) / z for x in w]


def main():
    N, H = 40, 8
    report = {}
    worst_ratio = F(0)
    for name, t in inputs().items():
        check(t[1] > 0 and all(x >= 0 for x in t), name + ": admissible input")
        T = rows(t, N + H + 2)
        hs = [h1(T, n) for n in range(N + H + 1)]
        V = [F(0)]
        for n in range(N + H):
            V.append(V[-1] + abs(hs[n + 1] - hs[n]))
        for L in range(1, N + H + 1):
            check(float(V[L]) <= 1 + 2 * log(L + 1) + 1e-12, f"{name}: V_{L} bound")
        # decreases at most h_1(n)/(n+2): equivalent to (n+1)h_1(n) nondecreasing
        for n in range(N + H - 1):
            check((n + 2) * hs[n + 1] >= (n + 1) * hs[n], f"{name}: BG monotone mean at n={n}")
        total = F(0)
        for n in range(N):
            for d in range(1, H + 1):
                dist = tv(size_law_actual(T, n, d), size_law_percolation(hs[n], d))
                if d <= 2:
                    check(dist == 0, f"{name}: exact agreement at d={d}, n={n}")
                    continue
                L = n + d - 1
                inc = sum(abs(hs[k + 1] - hs[k]) for k in range(n, n + d - 2))
                bound = F(12 * d * d, L) + 4 * d * d * abs(hs[L - 1] - hs[L - 2]) + d * inc
                check(dist <= bound, f"{name}: per-birth bound at n={n}, d={d}")
                if bound > 0:
                    worst_ratio = max(worst_ratio, dist / bound)
                total += dist
        rhs = 27 * H**3 * (1 + log(N + H))
        check(float(total) <= rhs, f"{name}: summed bound")
        report[name] = {"V_L_at_L=48": round(float(V[N + H]), 6),
                        "bound_1+2log(49)": round(1 + 2 * log(N + H + 1), 6),
                        "sum_n_sum_d_one_birth_TV": round(float(total), 6),
                        "27H^3(1+log(N+H))": round(rhs, 3)}
    # Large-n sweep: bound is nontrivial here.
    large = []
    nontrivial = 0
    for name in ["dyadic_spikes", "powers_of_two_only", "alternating", "finite_support_gap", "eps_tail", "noise_b2"]:
        t = big_input(name, 4096 + 8)
        for n in (256, 1024, 4096):
            hs = {k: h1_direct(t, k) for k in range(n, n + 6)}
            for d in (3, 4, 5):
                L = n + d - 1
                dist = tv(size_law_direct(t, n, d), size_law_percolation(hs[n], d))
                inc = sum(abs(hs[k + 1] - hs[k]) for k in range(n, n + d - 2))
                bound = F(12 * d * d, L) + 4 * d * d * abs(hs[L - 1] - hs[L - 2]) + d * inc
                check(dist <= bound, f"large-n {name}: per-birth bound at n={n}, d={d}")
                nontrivial += bound < 1
                large.append([name, n, d, float(dist), float(bound)])
    check(nontrivial >= len(large) * 3 // 4, "large-n sweep: most bounds below one")
    print(json.dumps({"N": N, "H": H, "inputs": report,
                      "large_n_cases": len(large), "large_n_bounds_below_one": nontrivial,
                      "large_n_max_distance": round(max(x[3] for x in large), 6),
                      "max_ratio_distance_to_per_birth_bound": round(float(worst_ratio), 6),
                      "status": "ALL CHECKS PASSED"}, indent=2))


if __name__ == "__main__":
    main()
    sys.exit(1 if FAILURES else 0)
