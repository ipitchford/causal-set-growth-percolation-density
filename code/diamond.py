"""Exact arithmetic for a covariant diamond and its limiting frequency."""
import argparse
from fractions import Fraction as F
from math import comb, prod

def _check(condition, label):
    """Explicit check that is not removed by python -O."""
    if not condition:
        raise SystemExit("CHECK FAILED: " + label)



def row_limits(base, k, v=F(1, 2)):
    probabilities = [F(1, base+1), F(base, base+1)]
    return sum((1-c)**3 * ((v+(1-v)*c) / ((1-v)*(1-c)))**k for c in probabilities)


def normaliser(d):
    return 512*F(9, 4)**d + 18**d - 513


def result(cut=64):
    rows = [row_limits(8, k) for k in (1, 2, 3)]
    x, y = rows[1]/rows[0], rows[2]/rows[1]
    initial = x*(1+y) / ((2+x)*(3+3*x+x*y))
    _check(initial == F(56794, 330813), "diamond.py line 20")
    for d in range(2, 12):
        z = sum(comb(d, k)*row_limits(8, k) for k in range(1, d+1))
        _check(729*z == normaliser(d), "diamond.py line 23")
    upper = initial * prod(1 - normaliser(3)/normaliser(d) for d in range(4, cut+1))
    lower = upper*(1-F(2)**(3-cut))
    _check(F(1544423180749142,10**16) < lower < upper < F(1544423180749143,10**16), "diamond.py line 26")
    return lower, upper


def figure(path, theta):
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter
    import numpy as np
    fig, (diagram, curve) = plt.subplots(1,2, figsize=(7.2, 2.55),
                                        gridspec_kw={"width_ratios":[.95,2.5]})
    points = [(0,0),(-.52,.65),(.52,.65),(0,1.3)]
    for a,b in ((0,1),(0,2),(1,3),(2,3)):
        diagram.plot([points[a][0],points[b][0]], [points[a][1],points[b][1]],
                     color="#586765", lw=1.5, zorder=1)
    for i,(x,y) in enumerate(points):
        diagram.scatter(x,y,s=52,color="#ad612e" if i in (0,3) else "#61547b",zorder=2)
    diagram.text(0,-.17,"starting post",ha="center",va="top",fontsize=9)
    diagram.text(0,1.49,"next post",ha="center",va="bottom",fontsize=9)
    diagram.set(xlim=(-.86,.86),ylim=(-.43,1.9),aspect="equal")
    diagram.axis("off")
    p = np.linspace(0,1,501)
    curve.plot(p,p**4*(1-p),lw=2,color="#0e675f")
    curve.scatter(.8,.08192,color="#0e675f",s=24)
    curve.axhline(theta,ls="--",lw=1.6,color="#935178")
    curve.text(.05,theta+.007,"Exceptional posts   15.44%",color="#794561",fontsize=9)
    curve.text(.18,.077,"Percolation maximum   8.192%",color="#155f58",fontsize=9)
    curve.set(xlim=(0,1),ylim=(0,.196),xlabel="Percolation parameter",ylabel="Diamond probability")
    curve.yaxis.set_major_formatter(PercentFormatter(1,0))
    curve.spines[["right","top"]].set_visible(False)
    curve.tick_params(labelsize=8)
    fig.tight_layout(w_pad=2)
    fig.savefig(path,bbox_inches="tight",metadata={"CreationDate":None})
    plt.close(fig)


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plot")
    args=parser.parse_args()
    lower,upper=result()
    scale = 10**16
    lo16 = (lower.numerator*scale)//lower.denominator          # floor(lower * 10^16)
    hi16 = -((-upper.numerator*scale)//upper.denominator)      # ceil(upper * 10^16)
    _check(F(lo16, scale) <= lower and upper <= F(hi16, scale), "enclosure rounding")
    print("Exact rational enclosure using d=4,...,64 (computed, rounded outward):")
    print(f"0.{lo16:016d} < theta < 0.{hi16:016d}")
    print("Interval width <",float(upper-lower)*(1+1.e-12))
    if args.plot:
        figure(args.plot, float(lower))
