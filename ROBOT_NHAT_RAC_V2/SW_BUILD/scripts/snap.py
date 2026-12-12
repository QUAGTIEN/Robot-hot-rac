import os, sys
from sw_connect import connect
sw=connect(); asm=sw.ActiveDoc
out=os.path.abspath(os.path.join("..","images")); os.makedirs(out,exist_ok=True)
sw.FrameState=1  # maximize
for v,f in [("*Isometric","iso"),("*Front","ben_trai"),("*Top","tren"),("*Right","truoc"),("*Trimetric","trimetric")]:
    asm.ShowNamedView2(v,-1); asm.ViewZoomtofit2(); asm.GraphicsRedraw2()
    p=os.path.join(out,f+".jpg"); e=asm.SaveAs3(p,0,1); print(f,e)
asm.ShowNamedView2("*Isometric",-1); asm.ViewZoomtofit2()
