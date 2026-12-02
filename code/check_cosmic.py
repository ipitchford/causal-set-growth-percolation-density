"""Exact finite checks of the Pascal identities, the monotone mean, the population variance identity,
the marked (size-biased) sampling law and the spiked witness (Remark 6.4: limit 1/3 for the
unlabelled shape 'diamond below one further element', hence distance >= 1/3 - 3/25 = 16/75). Python 3, standard library."""
from fractions import Fraction as F
from itertools import product, combinations
from math import comb
from collections import Counter
from functools import lru_cache

def _check(condition, label):
    """Explicit check that is not removed by python -O."""
    if not condition:
        raise SystemExit("CHECK FAILED: " + label)



def transform(weights, k, n):
    return sum(comb(n, j) * weights[k+j-1] for j in range(n+1))


def check_identities():
    rows = identities = populations = 0
    for suffix in product(range(3), repeat=6):
        weights = (1,) + suffix
        rows += 1
        for k in range(1, 6):
            for n in range(len(weights)-k-1):
                A, B, C = (transform(weights, k+i, n) for i in range(3))
                if A+B == 0:
                    continue
                p = F(B, A+B)
                p_next = F(B+C, A+2*B+C)
                _check((n+2)*p_next >= (n+1)*p, "check_cosmic.py line 25")
                if B+C:
                    q = F(C, B+C)
                    _check(q-p == 1 - p/p_next, "check_cosmic.py line 28")
                identities += 1
        # Enumerate the full marked population instead of using binomial marginals.
        for M in range(2, 7):
            scores = Counter()
            pair11 = total = 0
            for bits in product((0, 1), repeat=M):
                mass = weights[sum(bits)]
                scores[sum(bits)] += mass
                total += mass
                pair11 += mass * bits[0] * bits[1]
            mean = sum(F(i, M)*v for i, v in scores.items())/total
            variance = sum((F(i,M)-mean)**2*v for i,v in scores.items())/total
            previous = F(transform(weights, 2, M-2), transform(weights, 1, M-1))
            covariance = F(pair11, total) - mean**2
            _check(covariance == (1-mean)*(mean-previous), "check_cosmic.py line 43")
            _check(variance == mean*(1-mean)/M + F(M-1, M)*covariance, "check_cosmic.py line 44")
            populations += 1
    print(f"{rows} coupling vectors, {identities} Pascal checks, {populations} population checks passed.")


@lru_cache(None)
def pointed_subsets(s):
    return [(chosen, j) for j in range(1, s+1) for chosen in combinations(range(s), j)]


def check_marked_law():
    count = 0
    for weights in [(1,)+(0,)*11, (1,0,0,7,0,13,0,0,0,3,19,5),
                    tuple(3**i for i in range(12)), tuple(range(1,13))]:
        for s in range(2, 6):
            for n in range(6):
                M = n+s-1
                unmarked = Counter()
                for bits in product((0,1), repeat=M):
                    unmarked[bits[:s-1]] += weights[sum(bits)]
                masses = {}
                for chosen, j in pointed_subsets(s):
                    marked_mass = 0
                    for mark in chosen:
                        pattern = tuple(int(i in chosen) for i in range(s) if i != mark)
                        marked_mass += unmarked[pattern]
                    masses[chosen] = F(marked_mass, j)  # undo cardinality bias
                    _check(masses[chosen] == transform(weights, j, n), "check_cosmic.py line 71")
                count += 1
    print(f"{count} exact marked-sampling laws agree with direct subset weights.")


def check_spikes():
    print("K, past size, T2/T1, log2(T3/T2) lower integer bound, shape-witness lower bound (limit 16/75 = 0.213333...)")
    for h in range(2, 11):
        K = 2**h
        n = K-3
        def spike(k):
            total = 2**n
            for i in range(h+1):
                index = 2**i
                if 0 <= index-k <= n:
                    total += comb(n, index-k)*16**index
            return total
        A, B, C, D4 = map(spike,(1,2,3,4))
        _check(B <= A and C >= 16**K, "check_cosmic.py line 89")
        _check(A <= 2**n*(1+16**(K//2)), "check_cosmic.py line 90")
        _check(B <= 2**n*(1+16**(K//2)), "check_cosmic.py line 91")
        _check(F(C,B)-F(B,A) > F(1,4), "check_cosmic.py line 92")
        # Remark 6.4: effective probability of the unlabelled shape "diamond below one further element".
        shape = F(A, 2*A+B) * F(B+C, 3*A+3*B+C) * F(A+3*B+3*C+D4, 4*A+6*B+4*C+D4)
        witness = shape - F(3, 25)               # percolation (any p, any mixture) gives < 3/25
        if h >= 4:
            _check(witness > F(16, 75) - F(1, 2**(h-1)), "shape witness within 2^-(h-1) of 16/75")
        print(K, n, round(float(F(B,A)),7), C.bit_length()-B.bit_length()-1, round(float(witness), 12))


def check_percolation_side():
    # diamond ceiling: 3(w+2)(w^2+3w+3) - 25 w(w+1) = (w-2)^2(3w+1) + (w-3)^2 + 5 > 0
    for w in [F(k, 7) for k in range(0, 200)]:
        _check(3*(w+2)*(w*w+3*w+3) - 25*w*(w+1) == (w-2)**2*(3*w+1) + (w-3)**2 + 5, "diamond ceiling identity")
    _check(F(1, 3) - F(3, 25) == F(16, 75), "16/75")
    print("percolation side of the 16/75 witness: checked")


if __name__ == '__main__':
    check_identities()
    check_marked_law()
    check_spikes()
    check_percolation_side()
