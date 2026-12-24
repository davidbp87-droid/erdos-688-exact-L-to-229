#!/usr/bin/env python3
"""Exact decision cover(n,q) via branch-and-bound with LP-dual pruning certificates.

Branch on smallest remaining prime (residues in decreasing gain order; reflection
symmetry at root). At each node, solve the dual LP
    minimise  sum_p t_p - sum_x w_x   s.t. sum_x w_x = 1, w>=0,
              t_p >= sum_{x in U, x = a mod p} w_x  for all remaining p, residues a.
If optimum < 0, the weights are scaled to integers and verified exactly:
    sum_p max_a sum_{x in U, x=a mod p} W_x  <  sum_x W_x,
which certifies that no choice of classes for the remaining primes covers U
(each x in U would contribute W_x to the right-hand sum at least once).
The search tree with these leaf certificates is written as JSON; verify.py
checks it with exact integer arithmetic and no LP solver.

LP backend: highspy if importable, else scipy.optimize.linprog (HiGHS).
Usage: lp_cover.py n q out.json [node_limit]
"""
import sys, json, time
import numpy as np

def primes_upto(n):
    s=[True]*(n+1)
    if n>=0: s[0]=False
    if n>=1: s[1]=False
    for i in range(2,int(n**0.5)+1):
        if s[i]:
            for j in range(i*i,n+1,i): s[j]=False
    return [i for i,v in enumerate(s) if v]

try:
    import highspy
    HAVE_HIGHS=True
except Exception:
    HAVE_HIGHS=False

def lp_dual(U, rem):
    """Return (optimum, w array over U)."""
    m=len(U); r=len(rem)
    if HAVE_HIGHS:
        pos={int(x):i for i,x in enumerate(U)}
        col_entries=[[] for _ in range(m+r)]
        row_lower=[]; row_upper=[]; ri=0
        for pi,p in enumerate(rem):
            classes={}
            for x in U: classes.setdefault(int(x)%p,[]).append(pos[int(x)])
            for a,idx in classes.items():
                for j in idx: col_entries[j].append((ri,1.0))
                col_entries[m+pi].append((ri,-1.0))
                row_lower.append(-highspy.kHighsInf); row_upper.append(0.0); ri+=1
        for j in range(m): col_entries[j].append((ri,1.0))
        row_lower.append(1.0); row_upper.append(1.0); ri+=1
        h=highspy.Highs(); h.setOptionValue("output_flag",False); h.setOptionValue("solver","ipm"); h.setOptionValue("run_crossover","off")
        h.addRows(ri,np.array(row_lower),np.array(row_upper),0,
                  np.array([],dtype=np.int32),np.array([],dtype=np.int32),np.array([]))
        starts=[];indices=[];values=[]
        for j in range(m+r):
            starts.append(len(indices))
            for row,val in col_entries[j]: indices.append(row); values.append(val)
        costs=np.concatenate([-np.ones(m),np.ones(r)])
        h.addCols(m+r,costs,np.zeros(m+r),np.full(m+r,highspy.kHighsInf),
                  len(indices),np.array(starts,dtype=np.int32),
                  np.array(indices,dtype=np.int32),np.array(values))
        h.run()
        if str(h.getModelStatus())!="HighsModelStatus.kOptimal":
            raise RuntimeError(f"LP status {h.getModelStatus()}")
        return h.getObjectiveValue(), np.array(h.getSolution().col_value[:m])
    else:
        from scipy.optimize import linprog
        from scipy import sparse
        rows=[];cols=[];data=[];ri=0
        for pi,p in enumerate(rem):
            residues=U%p
            for a in range(p):
                idx=np.nonzero(residues==a)[0]
                if len(idx)==0: continue
                rows+=[ri]*(len(idx)+1); cols+=list(idx)+[m+pi]
                data+=[1.0]*len(idx)+[-1.0]; ri+=1
        A=sparse.csr_matrix((data,(rows,cols)),shape=(ri,m+r))
        c=np.concatenate([-np.ones(m),np.ones(r)])
        Ae=sparse.csr_matrix(([1.0]*m,([0]*m,list(range(m)))),shape=(1,m+r))
        res=linprog(c,A_ub=A,b_ub=np.zeros(ri),A_eq=Ae,b_eq=[1.0],
                    bounds=[(0,None)]*m+[(None,None)]*r,method='highs')
        if res.status!=0: raise RuntimeError(f"LP status {res.status} {res.message}")
        return res.fun, res.x[:m]

def scale_certificate(U, rem, w):
    """Scale float weights to integers and verify the strict inequality exactly.
    Return list of [x,W] nonzero, or None."""
    for D in (10**6,10**7,10**8,10**9,10**10):
        W=[int(round(float(wi)*D)) for wi in w]
        if any(v<0 for v in W): continue
        total=sum(W)
        if total<=0: continue
        s=0
        pos={int(x):i for i,x in enumerate(U)}
        for p in rem:
            class_sums={}
            for x in U:
                a=int(x)%p
                class_sums[a]=class_sums.get(a,0)+W[pos[int(x)]]
            s+=max(class_sums.values()) if class_sums else 0
            if s>=total: break
        if s<total:
            return [[int(x),W[pos[int(x)]]] for x in U if W[pos[int(x)]]>0]
    return None

class Solver:
    def __init__(self,n,q,node_limit=100000):
        self.n=n; self.q=q; self.node_limit=node_limit
        self.nodes=0; self.lp_leaves=0; self.union_leaves=0; self.max_depth=0
    def solve(self,U,rem,depth=0):
        self.nodes+=1; self.max_depth=max(self.max_depth,depth)
        if self.nodes>self.node_limit: raise RuntimeError("node limit")
        if len(U)==0: return {"leaf":"cover"}
        if not rem: return {"leaf":"nocover"}
        # union bound
        caps=0
        for p in rem: caps+=int(np.max(np.bincount(U%p,minlength=p)))
        if caps<len(U):
            self.union_leaves+=1; return {"leaf":"union"}
        opt,w=lp_dual(U,rem)
        if opt < -1e-9:
            cert=scale_certificate(U,rem,w)
            if cert is not None:
                self.lp_leaves+=1
                return {"leaf":"lp","weights":cert}
        p=rem[0]
        gains=[(int(np.sum(U%p==a)),a) for a in range(p)]
        children=[]
        for g,a in sorted(gains,reverse=True):
            if depth==0:
                ar=(self.n+1-a)%p
                if a>ar: continue
            child=self.solve(U[U%p!=a],rem[1:],depth+1)
            children.append([a,child])
        return {"branch":p,"root_reflection":depth==0,"children":children}

def main():
    n,q,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
    node_limit=int(sys.argv[4]) if len(sys.argv)>4 else 100000
    ps=[p for p in primes_upto(n) if p>=q]
    solver=Solver(n,q,node_limit)
    t0=time.time()
    tree=solver.solve(np.arange(1,n+1),ps)
    sec=time.time()-t0
    # cover exists iff some leaf is "cover"
    def has_cover(node):
        if "leaf" in node: return node["leaf"]=="cover"
        return any(has_cover(c) for a,c in node["children"])
    cover=has_cover(tree)
    doc={"n":n,"q":q,"cover":cover,"nodes":solver.nodes,
         "lp_leaves":solver.lp_leaves,"union_leaves":solver.union_leaves,
         "max_depth":solver.max_depth,"seconds":round(sec,3),
         "backend":"highspy" if HAVE_HIGHS else "scipy","tree":tree}
    with open(out,'w') as f: json.dump(doc,f)
    print(f"RESULT n={n} q={q} cover={'YES' if cover else 'NO'} nodes={solver.nodes} "
          f"lp_leaves={solver.lp_leaves} union_leaves={solver.union_leaves} "
          f"max_depth={solver.max_depth} seconds={sec:.2f} backend={doc['backend']}")
if __name__=="__main__": main()
