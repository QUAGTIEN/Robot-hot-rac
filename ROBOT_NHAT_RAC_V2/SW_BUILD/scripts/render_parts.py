import numpy as np, struct, os, sys, glob, math
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.collections import PolyCollection
ROOT=os.path.abspath(os.path.join(os.path.dirname(__file__),"..",".."))
def load(f):
    d=open(f,'rb').read(); n=struct.unpack('<I',d[80:84])[0]
    a=np.frombuffer(d[84:84+n*50],dtype=np.dtype([('n','<3f4'),('v','<9f4'),('a','<u2')]))
    return a['v'].reshape(-1,3,3)
def view(ax,T,axes,title):
    i,j=axes; k=3-i-j
    P=T[:,:,[i,j]]
    nz=np.cross(T[:,1]-T[:,0],T[:,2]-T[:,0]); nn=np.linalg.norm(nz,axis=1)+1e-9
    shade=np.abs(nz[:,k])/nn
    order=np.argsort(T[:,:,k].mean(1))
    ax.add_collection(PolyCollection(P[order],facecolors=plt.cm.gray(0.3+0.6*shade[order]),edgecolors='none'))
    ax.set_xlim(P[...,0].min()-2,P[...,0].max()+2); ax.set_ylim(P[...,1].min()-2,P[...,1].max()+2)
    ax.set_aspect('equal'); ax.set_title(title,fontsize=7); ax.tick_params(labelsize=5); ax.grid(alpha=.3)
names=sys.argv[2:]; out=sys.argv[1]
fig,axs=plt.subplots(len(names),3,figsize=(12,3.2*len(names)))
axs=np.atleast_2d(axs)
for r,n in enumerate(names):
    T=load(glob.glob(os.path.join(ROOT,"TOTAL","TOTAL",n+".*"))[0] if glob.glob(os.path.join(ROOT,"TOTAL","TOTAL",n+".*")) else os.path.join(ROOT,n+".STL"))
    for c,(ax_,lbl) in enumerate([((0,1),"XY (top)"),((0,2),"XZ (front)"),((1,2),"YZ (side)")]):
        view(axs[r,c],T,ax_,f"{n} {lbl}")
plt.tight_layout(); plt.savefig(out,dpi=110)
