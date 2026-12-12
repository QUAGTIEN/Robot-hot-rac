import sys, numpy as np, preview, glob, os
from collections import Counter
def check(name):
    T=preview.load(preview.stl_path(name)); V=T.reshape(-1,3)
    key=np.round(V,4); uniq,inv=np.unique(key,axis=0,return_inverse=True); F=inv.reshape(-1,3)
    deg=sum(1 for f in F if len(set(f))<3)
    E=Counter()
    for a,b,c in F:
        for u,v in ((a,b),(b,c),(c,a)): E[(min(u,v),max(u,v))]+=1
    bad=Counter(v for v in E.values() if v!=2)
    return len(F),deg,dict(bad)
names=sys.argv[1:] or sorted(set(os.path.splitext(os.path.basename(f))[0] for f in glob.glob(os.path.join(preview.ROOT,"TOTAL","TOTAL","*"))))
for n in names:
    nf,deg,bad=check(n)
    if deg or bad: print(f"{n:40s} faces={nf} degenerate={deg} nonmanifold_edges={bad}")
print("done")
