import numpy as np, layout, preview, build_assembly as B
from sw_connect import connect
sw=connect(); asm=sw.ActiveDoc
inst,_=layout.build()
comps=asm.GetComponents(True)
print("components:",len(comps))
bad=0
for c in comps[:400]:
    box=np.array(c.GetBox(False,False)).reshape(2,3)*1000
    # tim instance gan nhat cung ten
    nm=c.Name2.rsplit('-',1)[0]
    best=None
    for name,R,t,col in inst:
        if name!=nm: continue
        P=preview.load(preview.stl_path(name)).reshape(-1,3)@R.T+t
        P=P@B.C.T
        exp=np.array([P.min(0),P.max(0)])
        d=np.abs(exp-np.sort(box,0)).max()
        best=d if best is None else min(best,d)
    if best is None or best>15: bad+=1; print("  lech", nm, best)
print("lech >15mm:",bad)
