"""Independent exact finite tests of the cosmic renormalisation and history laws.

Python >=3.9. No external dependencies. Run: python3 independent.py
"""
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction as F
from itertools import product
from math import comb, prod
import json

def _check(condition, label):
    """Explicit check that is not removed by python -O."""
    if not condition:
        raise SystemExit("CHECK FAILED: " + label)



def check_binary_prefixes(length=11):
    tested = Counter()
    for tail in product((0, 1), repeat=length - 1):
        # Index 0 stands for t_1 in the manuscript.
        t = (1,) + tail
        rows = [t]
        for n in range(1, length):
            previous = rows[-1]
            rows.append(tuple(a+b for a, b in zip(previous, previous[1:])))
        tested["prefixes"] += 1
        for n, row in enumerate(rows):
            for j, a in enumerate(row):
                _check(a == sum(comb(n,k)*t[j+k] for k in range(n+1)), "independent.py line 25")
                tested["recurrence_entries"] += 1
            if n+2 >= length:
                continue
            for j in range(length-n-2):
                # All two-bit probabilities conditional on either value of first bit exist.
                if min(rows[n+1][j:j+2]) == 0:
                    tested["degenerate_conditionals_skipped"] += 1
                    continue
                den = rows[n+2][j]
                u = F(rows[n][j+1], rows[n+1][j])
                w = F(rows[n][j+2], rows[n+1][j+1])
                delta = w-u
                weights = [comb(n+2,k)*t[j+k] for k in range(n+3)]
                marginal = sum(F(k)*h for k,h in enumerate(weights))/((n+2)*sum(weights))
                joint = sum(F(k*(k-1))*h for k,h in enumerate(weights))/((n+2)*(n+1)*sum(weights))
                _check(marginal == F(rows[n+1][j+1], den), "independent.py line 41")
                _check(delta == (joint - marginal**2)/(marginal*(1-marginal)), "independent.py line 42")
                _check(marginal*(1-delta) == u, "independent.py line 43")
                _check(delta >= F(-1,n+1), "independent.py line 44")
                tested["nondegenerate_covariance_cases"] += 1
                tested["lower_bound_equalities"] += delta == F(-1,n+1)
    return dict(tested)


def ideal_for_subset(subset, ancestors):
    """Transitive down-closure as a bitmask of labels."""
    ideal = subset
    for k, past in enumerate(ancestors):
        if subset >> k & 1:
            ideal |= past
    return ideal


def graphs(vertex_count, originary=False):
    choices = [range(1 if originary else 0, 1 << n) for n in range(1,vertex_count)]
    for sets in product(*choices):
        ancestors = [0]
        for subset in sets:
            ancestors.append(ideal_for_subset(subset, ancestors))
        yield sets, tuple(ancestors)


def three_shape_above_root(pasts):
    _check(len(pasts) == 4 and all(p & 1 for p in pasts[1:]), "independent.py line 69")
    lower_counts = [(p & ~1).bit_count() for p in pasts[1:]]
    edges = sum(lower_counts)
    if edges == 2:
        return "two_minima" if max(lower_counts) == 2 else "two_maxima"
    return ("antichain", "one_relation", None, "chain")[edges]


def check_originary_shapes():
    results = {}
    for a,b,c in [(7,19,63), (3,0,0), (2,1,11), (1,1,1), (1,3,9)]:
        weights = [0,a,b,c]
        counts = Counter()
        for parents, pasts in graphs(4, originary=True):
            counts[three_shape_above_root(pasts)] += prod(weights[i.bit_count()] for i in parents)
        # Stage 1 (the first birth after the post) has one option and weight a.
        expected = {"antichain": a*a, "one_relation": 3*a*(a+b),
                    "two_minima": a*(b+c), "two_maxima": (a+b)**2,
                    "chain": (a+b)*(a+2*b+c)}
        _check(all(counts[k] == a*v for k,v in expected.items()), "independent.py line 88")
        den = (2*a+b)*(3*a+3*b+c)
        _check(sum(expected.values()) == den, "independent.py line 90")
        results[",".join(map(str,(a,b,c)))] = {k:str(F(v,den)) for k,v in expected.items()}
    return results


@dataclass(frozen=True)
class Gaussian:
    real: F = F(0)
    imag: F = F(0)

    def __add__(self, value):
        term = as_gaussian(value)
        return Gaussian(self.real+term.real,self.imag+term.imag)

    __radd__ = __add__

    def __mul__(self, value):
        term = as_gaussian(value)
        return Gaussian(self.real*term.real-self.imag*term.imag,
                        self.real*term.imag+self.imag*term.real)

    __rmul__ = __mul__


def as_gaussian(z):
    return z if isinstance(z, Gaussian) else Gaussian(F(z))


def check_complex_lift():
    couplings = [as_gaussian(1), Gaussian(F(1,2),F(1,2)), Gaussian(F(2),F(-1,3)),
                 Gaussian(F(4,3),F(3,5)), Gaussian(F(3,2),F(1))]
    output = []
    for size in range(2,6):
        lumped = defaultdict(Gaussian)
        graph_count = 0
        for incoming, ancestors in graphs(size):
            weight = prod(couplings[s.bit_count()] for s in incoming)
            lumped[ancestors] += weight
            graph_count += 1
        for ancestors,mass in lumped.items():
            predicted = Gaussian(F(1))
            for n in range(1,size):
                down = ancestors[n]
                # Mask the non-maximal members of the actual order ideal.
                nonmaximal = 0
                for y in range(n):
                    if down >> y & 1:
                        nonmaximal |= ancestors[y]
                m = (down & ~nonmaximal).bit_count()
                v = down.bit_count()
                predicted *= sum(comb(v-m,k-m)*couplings[k] for k in range(m,v+1))
            _check(predicted == mass, "independent.py line 141")
        denominators = [sum(comb(n,k)*couplings[k] for k in range(n+1)) for n in range(1,size)]
        _check(all(z != Gaussian() for z in denominators), "independent.py line 143")
        _check(sum(lumped.values()) == prod(denominators), "independent.py line 144")
        output.append({"vertices":size, "microscopic_histories":graph_count,
                       "closure_histories":len(lumped), "gaussian_rational_aggregation":"exact"})
    return output


def check_finite_posts(size=5):
    # All microscopic predecessor graphs under ordinary p=1/2 have equal mass.
    count = Counter()
    total = 0
    for _, pasts in graphs(size):
        for j in range(size):
            if pasts[j] == (1 << j)-1 and all(p >> j & 1 for p in pasts[j+1:]):
                count[j] += 1
        total += 1
    def side(r):
        return prod(1-F(1,2**k) for k in range(1,r+1))
    expected = [side(j)*side(size-1-j) for j in range(size)]
    _check([F(count[j],total) for j in range(size)] == expected, "independent.py line 162")
    return {"vertices":size,"histories":total,"post_probabilities":list(map(str,expected))}


if __name__ == "__main__":
    report = {"binary_prefix_checks":check_binary_prefixes(),
              "originary_four_vertex_shape_probabilities":check_originary_shapes(),
              "complex_lift":check_complex_lift(), "finite_post_product":check_finite_posts()}
    print(json.dumps(report, indent=2, sort_keys=True))
