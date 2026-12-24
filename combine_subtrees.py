#!/usr/bin/env python3
"""Assemble depth-2 subtree certificates (prefixes 5:a,7:b) into a full
certificate for n,q=5. Usage: combine_subtrees.py n subdir out.json"""
import json,os,sys
n=int(sys.argv[1]); subdir=sys.argv[2]; out=sys.argv[3]
def primes_upto(m):
    s=[True]*(m+1);s[0]=s[1]=False
    for i in range(2,int(m**0.5)+1):
        if s[i]:
            for j in range(i*i,m+1,i):s[j]=False
    return [i for i,v in enumerate(s) if v]
root_children=[];nodes=1;lp=0;union=0;maxd=0;cover=False;secs=0.0
reps=sorted({min(a,(n+1-a)%5) for a in range(5)})
for a in reps:
    children=[];nodes+=1
    for b in range(7):
        doc=json.load(open(os.path.join(subdir,f"n{n}_5-{a}_7-{b}.json")))
        assert doc["n"]==n and doc["q"]==5 and doc["prefix"]==f"5:{a},7:{b}"
        children.append([b,doc["tree"]]);nodes+=doc["nodes"];lp+=doc["lp_leaves"]
        union+=doc["union_leaves"];maxd=max(maxd,doc["max_depth"])
        cover=cover or doc["cover"];secs+=doc["seconds"]
    root_children.append([a,{"branch":7,"root_reflection":False,"children":children}])
tree={"branch":5,"root_reflection":True,"children":root_children}
doc={"n":n,"q":5,"cover":cover,"nodes":nodes,"lp_leaves":lp,"union_leaves":union,
     "max_depth":maxd,"seconds":round(secs,3),"backend":"highs-cpp-subtrees","tree":tree}
json.dump(doc,open(out,'w'))
print(f"COMBINED n={n} cover={cover} nodes={nodes} lp_leaves={lp} max_depth={maxd}")
