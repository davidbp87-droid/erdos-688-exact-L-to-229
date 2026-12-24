#!/usr/bin/env python3
"""Verify all shipped claims for Erdős #688 (stdlib only):
 1. LP-certificate trees in certs/ (exact integer arithmetic, verify.py);
 2. q=3 covering witnesses for every n with a q=5 NO certificate
    (hence L(n)=3 exactly for those n);
 3. explicit q=5 covering witnesses in witnesses.json (hence L(n)>=5);
 4. negative controls: mutated certificate / dropped branch / bad
    assignment must be rejected.
Prints a summary table. Exit 0 iff all checks pass.
"""
import json, os, sys, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from verify import check_cert, check_assignment, check_tree, primes_upto

def main():
    base=os.path.dirname(os.path.abspath(__file__))
    certdir=os.path.join(base,'certs')
    files=sorted(f for f in os.listdir(certdir) if f.endswith('_q5.json'))
    q7_files=sorted(f for f in os.listdir(certdir) if f.endswith('_q7.json'))
    for f in q7_files:
        cover=check_cert(os.path.join(certdir,f))
        assert cover is False, f"expected q=7 NO certificate in {f}"
    if q7_files:
        print(f"q=7 NO certificates: {q7_files}")
    assert files, "no certificates"
    no_ns=[]
    for f in files:
        cover=check_cert(os.path.join(certdir,f))
        n=int(f[1:].split('_')[0])
        assert cover is False, f"expected NO certificate, got cover at n={n}"
        no_ns.append(n)
    no_ns.sort()
    # contiguous prefix from 180
    prefix=[]
    for n in range(180,1000):
        if n in no_ns: prefix.append(n)
        else: break
    print(f"q=5 NO certificates: n={no_ns}")
    print(f"contiguous from 180: 180..{prefix[-1]} ({len(prefix)} values)")
    wit=json.load(open(os.path.join(base,'witnesses.json')))
    for n in no_ns:
        entry=wit[str(n)]
        assert entry['q']==3
        assign={int(p):a for p,a in entry['assignment'].items()}
        check_assignment(n,3,assign)
    print(f"q=3 witnesses verified for all {len(no_ns)} NO-certificate n; hence L(n)=3 there")
    q5=[]
    for key,entry in sorted(wit.items()):
        if entry['q']==5:
            n=int(key.split('_')[0])
            assign={int(p):a for p,a in entry['assignment'].items()}
            check_assignment(n,5,assign)
            q5.append(n)
    print(f"q=5 witnesses verified at n={sorted(q5)}; hence L(n)>=5 there, first such n <= {min(q5)}")
    # negative controls
    doc=json.load(open(os.path.join(certdir,files[0])))
    n0,q0=doc['n'],doc['q']
    def expect_reject(mut,label):
        stats={}
        try:
            check_tree(n0,q0,mut['tree'],set(range(1,n0+1)),
                       [p for p in primes_upto(n0) if p>=q0],{},stats)
        except AssertionError as e:
            print(f"negative control OK ({label} rejected: {e})")
            return
        raise SystemExit(f"negative control FAILED: {label} was accepted")
    # equal weights (union bound) at first LP leaf
    d=copy.deepcopy(doc)
    def first_lp(node):
        if 'leaf' in node: return node if node['leaf']=='lp' else None
        for a,c in node['children']:
            r=first_lp(c)
            if r is not None: return r
    leaf=first_lp(d['tree'])
    leaf['weights']=[[x,1] for x,w in leaf['weights']]
    expect_reject(d,'equal-weights mutation')
    d=copy.deepcopy(doc); d['tree']['children']=d['tree']['children'][:-1]
    expect_reject(d,'dropped root branch')
    try:
        check_assignment(272,5,{5:0,7:0})
        raise SystemExit("negative control FAILED: bad assignment accepted")
    except AssertionError:
        print("negative control OK (incomplete assignment rejected)")
    print("ALL CHECKS PASS")
    print(f"SUMMARY L(n)=3 for 180<=n<={prefix[-1]}; q=5 NO also at "
          f"{[n for n in no_ns if n>prefix[-1]]}; L(n)>=5 at n={sorted(q5)}")
    if 251 in q5 and 'n251_q7.json' in q7_files:
        print("SUMMARY L(251)=5 exactly (q=5 witness + q=7 NO certificate)")
if __name__=='__main__': main()
