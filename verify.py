#!/usr/bin/env python3
"""Independent exact verifier (stdlib only) for lp_cover.py certificates and
explicit covering assignments.

Usage:
  verify.py cert.json [cert2.json ...]     check search-tree certificates
  verify.py --assignment n q "p:a p:a ..." check an explicit covering of [1,n]
"""
import sys, json

def primes_upto(n):
    s=[True]*(n+1)
    if n>=0: s[0]=False
    if n>=1: s[1]=False
    for i in range(2,int(n**0.5)+1):
        if s[i]:
            for j in range(i*i,n+1,i): s[j]=False
    return [i for i,v in enumerate(s) if v]

def check_assignment(n,q,assign):
    ps=[p for p in primes_upto(n) if p>=q]
    assert sorted(assign.keys())==ps, f"primes mismatch {sorted(assign.keys())} vs {ps}"
    for p,a in assign.items(): assert 0<=a<p, (p,a)
    uncovered=[x for x in range(1,n+1) if all(x%p!=assign[p] for p in ps)]
    assert not uncovered, f"uncovered {uncovered[:20]}"
    return True

def check_tree(n,q,node,U,rem,path,stats):
    # U: set of uncovered points; rem: list of remaining primes; path: dict p->a
    if "leaf" in node:
        stats[node["leaf"]]=stats.get(node["leaf"],0)+1
        if node["leaf"]=="cover":
            assert len(U)==0, "cover leaf with uncovered points"
            assign=dict(path)
            for p in rem: assign[p]=0
            check_assignment(n,q,assign)
            stats["cover_assignment"]=assign
        elif node["leaf"]=="nocover":
            assert rem==[] and len(U)>0
        elif node["leaf"]=="union":
            caps=0
            for p in rem:
                from collections import Counter
                c=Counter(x%p for x in U)
                caps+=max(c.values()) if c else 0
            assert caps<len(U), f"union bound fails caps={caps} |U|={len(U)}"
        elif node["leaf"]=="lp":
            W={}
            for x,w in node["weights"]:
                assert x in U and isinstance(w,int) and w>0, (x,w)
                assert x not in W; W[x]=w
            total=sum(W.values()); s=0
            for p in rem:
                class_sums={}
                for x,w in W.items():
                    a=x%p; class_sums[a]=class_sums.get(a,0)+w
                s+=max(class_sums.values()) if class_sums else 0
            assert s<total, f"LP certificate fails {s} !< {total} at path {path}"
        else:
            raise AssertionError(f"unknown leaf {node['leaf']}")
        return
    p=node["branch"]
    assert p in rem, f"branch prime {p} not in remaining {rem}"
    children=node["children"]
    residues=[a for a,c in children]
    if node.get("root_reflection"):
        assert path=={}, "reflection only at root"
        expected=sorted({min(a,(n+1-a)%p) for a in range(p)})
        assert sorted(residues)==expected, f"reflection reps {sorted(residues)} vs {expected}"
    else:
        assert sorted(residues)==list(range(p)), f"children residues {sorted(residues)} != 0..{p-1}"
    rem2=[r for r in rem if r!=p]
    for a,child in children:
        U2={x for x in U if x%p!=a}
        path2=dict(path); path2[p]=a
        check_tree(n,q,child,U2,rem2,path2,stats)

def check_cert(path):
    doc=json.load(open(path))
    n,q=doc["n"],doc["q"]
    ps=[p for p in primes_upto(n) if p>=q]
    stats={}
    check_tree(n,q,doc["tree"],set(range(1,n+1)),ps,{},stats)
    cover=stats.get("cover",0)>0
    assert cover==doc["cover"], f"cover mismatch {cover} vs {doc['cover']}"
    print(f"OK {path}: n={n} q={q} cover={'YES' if cover else 'NO'} leaves={ {k:v for k,v in stats.items() if k!='cover_assignment'} }")
    if cover:
        assign=stats["cover_assignment"]
        print("  ASSIGNMENT "+" ".join(f"{p}:{assign[p]}" for p in ps))
    return cover

def main():
    if sys.argv[1]=="--assignment":
        n,q=int(sys.argv[2]),int(sys.argv[3])
        assign={}
        for tok in sys.argv[4].split():
            p,a=tok.split(":"); assign[int(p)]=int(a)
        check_assignment(n,q,assign)
        print(f"OK assignment covers [1,{n}] with primes >={q}")
    else:
        for path in sys.argv[1:]: check_cert(path)
        print("ALL CHECKS PASS")
if __name__=="__main__": main()
