import sys, re, numpy as np, matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, layout, preview
inst,prims=layout.build(); preview.ensure_prims(prims)
pat=re.compile(sys.argv[2]); ysel=sys.argv[3] if len(sys.argv)>3 else None
sel=[i for i in inst if pat.search(i[0]) and (ysel is None or (i[2][1]>0)==(ysel=='L'))]
T,C=preview.world_tris(sel)
fig,axs=plt.subplots(1,3,figsize=(21,7))
preview.draw(axs[0],T,C,'side','side'); preview.draw(axs[1],T,C,'top','top'); preview.draw(axs[2],T,C,'front','front')
for a in axs: a.minorticks_on(); a.grid(which='minor',alpha=.1)
plt.tight_layout(); plt.savefig(sys.argv[1],dpi=80)
