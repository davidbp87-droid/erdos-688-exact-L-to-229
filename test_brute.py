#!/usr/bin/env python3
"""Cross-check lp_cover solver against brute-force enumeration for small n,q."""
import itertools, sys
sys.path.insert(0,'.')
import numpy as np
from lp_cover import Solver, primes_upto
def brute(n,q):
    ps=[p for p in primes_upto(n) if p>=q]
    for combo in itertools.product(*[range(p) for p in ps]):
        if all(any(x%p==a for p,a in zip(ps,combo)) for x in range(1,n+1)):
            return True
    return False
def has_cover(node):
    if "leaf" in node: return node["leaf"]=="cover"
    return any(has_cover(c) for a,c in node["children"])
cases=[(n,q) for n in range(5,28) for q in (2,3,5) if q<=n]
# limit brute cost: skip large products
cases=[(n,q) for n,q in cases if np.prod([p for p in primes_upto(n) if p>=q])<200_000]
for n,q in cases:
    b=brute(n,q)
    s=Solver(n,q)
    tree=s.solve(np.arange(1,n+1),[p for p in primes_upto(n) if p>=q])
    l=has_cover(tree)
    status="OK" if b==l else "MISMATCH"
    print(f"{status} n={n} q={q} brute={b} lp={l} nodes={s.nodes}",flush=True)
    assert b==l
print("ALL BRUTE TESTS PASS",len(cases),"cases")
