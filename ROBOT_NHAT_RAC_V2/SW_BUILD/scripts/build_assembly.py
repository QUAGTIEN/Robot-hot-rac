"""Dung file lap rap SolidWorks ROBOT_NHAT_RAC.SLDASM tu layout.py.

He truc SolidWorks: Y huong len. Chuyen tu he layout (x tien, y trai, z len):
    X_sw = x,  Y_sw = z,  Z_sw = -y   (don vi met)
"""
import os, sys, time
import numpy as np
import pythoncom
import win32com.client
from sw_connect import connect
import layout, preview

HERE = os.path.dirname(os.path.abspath(__file__))
BUILD = os.path.abspath(os.path.join(HERE, ".."))
PARTS = os.path.join(BUILD, "parts")
OUT = os.path.join(BUILD, "ROBOT_NHAT_RAC.SLDASM")
TPL_ASM = r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2026\templates\MBD\assembly 0251mm to 1000mm.asmdot"
C = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)


def transform_array(R, t):
    Rs = C @ R
    ts = C @ t / 1000.0
    # SolidWorks dung vector hang: p' = p * Rsw + t  =>  Rsw = Rs^T
    rows = Rs.T
    return [float(v) for v in rows.ravel()] + [float(v) for v in ts] + [1.0, 0.0, 0.0, 0.0]


def vt_array(vals):
    return win32com.client.VARIANT(pythoncom.VT_ARRAY | pythoncom.VT_R8, vals)


def main(limit=None):
    inst, prims = layout.build()
    preview.ensure_prims(prims)
    missing = sorted({n for n, *_ in inst if not os.path.exists(os.path.join(PARTS, n + ".SLDPRT"))})
    if missing:
        print("THIEU part:", missing)
        inst = [i for i in inst if i[0] not in missing]
    if limit:
        inst = inst[:limit]
    sw = connect()
    sw.CloseAllDocuments(True)
    mu = sw.GetMathUtility
    mu._FlagAsMethod("CreateTransform")
    asm = sw.NewDocument(TPL_ASM, 0, 0, 0)
    asm_title = asm.GetTitle
    view = asm.ActiveView
    try:
        view.EnableGraphicsUpdate = False
    except Exception:
        pass
    by_part = {}
    for k, (name, R, t, col) in enumerate(inst):
        by_part.setdefault(name, []).append((k, R, t, col))
    t0 = time.time(); n = 0
    for name, items in by_part.items():
        path = os.path.join(PARTS, name + ".SLDPRT")
        sw.DocumentVisible(False, 1)
        pd = sw.OpenDoc(path, 1)
        sw.DocumentVisible(True, 1)
        sw.ActivateDoc(asm_title)
        for k, R, t, col in items:
            comp = asm.AddComponent5(path, 0, "", False, "", 0.0, 0.0, 0.0)
            if comp is None:
                print("  loi them", name); continue
            mt = mu.CreateTransform(vt_array(transform_array(R, t)))
            comp.Transform2 = mt
            rgb = layout.COL.get(col, (0.5, 0.5, 0.5))
            try:
                comp.MaterialPropertyValues = vt_array(list(rgb) + [1.0, 1.0, 0.4, 0.3, 0.0, 0.0])
            except Exception as e:
                pass
            n += 1
        if pd is not None:
            sw.CloseDoc(os.path.basename(path)) if False else None
        print("  %-40s x%d  (%.0fs)" % (name, len(items), time.time() - t0), flush=True)
    try:
        view.EnableGraphicsUpdate = True
    except Exception:
        pass
    asm.ForceRebuild3(False)
    asm.ShowNamedView2("*Isometric", 7)
    asm.ViewZoomtofit2()
    err = asm.SaveAs3(OUT, 0, 1)
    print("Da them %d component, luu %s (err=%s)" % (n, OUT, err))


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else None)
