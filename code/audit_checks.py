"""Independent exact finite checks of Sections 2, 4 and 6 (drift identity, variance identity,
one-birth comparison, four-element shape probabilities, finite post products). Python 3, standard library."""
import itertools
import math
from fractions import Fraction as F

def _check(condition, label):
    """Explicit check that is not removed by python -O."""
    if not condition:
        raise SystemExit("CHECK FAILED: " + label)


def tab(t, n, i):
    return sum(math.comb(n, j)*t[i+j] for j in range(n+1))

def h(t, n, i):
    a,b = tab(t,n,i),tab(t,n,i+1)
    return F(b,a+b)

def audit_drift():
    count = 0
    for t in itertools.product(range(3),repeat=8):
        for i in range(1,3):
            for n in range(0,6-i):
                if not tab(t,n,i) or not tab(t,n,i+1): continue
                g = h(t,n,i)
                d = h(t,n,i+1)-g
                p = h(t,n+1,i)
                _check(p*(1-d)==g and d>=-F(1,n+1), "audit_checks.py check at original line 22")
                M=n+2
                raw = [math.comb(M,k)*t[i+k] for k in range(M+1)]
                z=sum(raw)
                m2=F(sum(k*k*w for k,w in enumerate(raw)), z)
                var = m2-(p*M)**2
                _check(var == M*p*(1-p)*(1+(M-1)*d), "audit_checks.py check at original line 28")
                count+=1
    return count

def audit_tv():
    checks=0
    for d in range(2,6):
        for weights in itertools.product(range(1,4),repeat=d):
            ratios=[F(y,x+y) for x,y in zip(weights,weights[1:])]
            p=ratios[0]
            dists = [[math.comb(d,k)*weights[k-1] for k in range(1,d+1)],
                     [math.comb(d,k)*p**k*(1-p)**(d-k) for k in range(1,d+1)]]
            pmfs=[[F(z,sum(v)) for z in v] for v in dists]
            tv=sum(abs(a-b) for a,b in zip(*pmfs))/2
            _check(tv <= d*(max(ratios)-min(ratios)), "audit_checks.py check at original line 42")
            checks+=1
    return checks

def root_only_diamond():
    for x,y in [(F(19,7),F(63,19)),(F(1),F(1)),(F(1,2),F(3,5))]:
        d=3+3*x+x*y
        root_only=1/((2+x)*d)
        diamond=(x+x*y)*root_only
        # Enumerate selected parent subsets and close reachability recursively.
        probs={}
        for j2,j3 in itertools.product(range(1,4),range(1,8)):
            prob=([1,x][j2.bit_count()-1]/(2+x))*([1,x,x*y][j3.bit_count()-1]/d)
            preds=[0,1]
            for mask in (j2,j3):
                closure=mask
                for k,previous in enumerate(preds):
                    if mask&(1<<k): closure|=previous
                preds.append(closure)
            pattern=tuple(sorted(p.bit_count() for p in preds))
            probs[pattern]=probs.get(pattern,0)+prob
        _check(probs[(0,1,1,1)]==root_only, "audit_checks.py check at original line 63")
        if probs[(0,1,1,3)]!=diamond: raise AssertionError((probs,diamond))
        print('geometries',x,y,root_only,diamond)

def peaks():
    for k in [4,8,16,32,64,128]:
        n=3*k-3
        def tilted(j):
            return 1+sum(math.comb(j,2**a)*2**(2**a) for a in range(j.bit_length()) if 2**a<=j)
        ts=[tilted(j) for j in range(n+4)]
        v=[tab(ts,n,i) for i in range(1,4)]
        print('shoulders',k,float(F(v[1],v[0])),float(F(v[2],v[1])))
        if k == 128:
            _check(abs(F(v[1],v[0])-F(19,7)) < F(1,100) and abs(F(v[2],v[1])-F(63,19)) < F(1,100), 'shoulders approach 19/7 and 63/19')
def posts():
    for j in range(1,5):
        edges=[(k,l) for l in range(1,j+1) for k in range(l)]
        ok=0
        for word in itertools.product([0,1],repeat=len(edges)):
            reached={0}
            for elt,(a,b) in zip(word,edges):
                if elt and a in reached:reached.add(b)
            ok+=len(reached)==j+1
        freq=F(ok,2**len(edges))
        _check(freq==math.prod(1-F(1,2**s) for s in range(1,j+1)), "audit_checks.py check at original line 85")
        print('one-sided windows',j,freq)
if __name__=='__main__':
    print('drift checks',audit_drift())
    print('TV checks',audit_tv())
    root_only_diamond()
    peaks()
    posts()
