"""Chuyen STL -> SLDPRT. Moi file chay trong 1 tien trinh con co timeout.
Neu khong tao duoc khoi dac (luoi ho) thi nhap lai dang surface."""
import os, sys, glob, time, subprocess, json
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
OUT = os.path.join(ROOT, "SW_BUILD", "parts")
TPL_PART = r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2026\templates\MBD\part 0251mm to 1000mm.prtdot"
TPL_ASM = r"C:\ProgramData\SOLIDWORKS\SOLIDWORKS 2026\templates\MBD\assembly 0251mm to 1000mm.asmdot"


def sources():
    src = {}
    for f in glob.glob(os.path.join(ROOT, "TOTAL", "TOTAL", "*")):
        if f.lower().endswith(".stl"):
            src[os.path.splitext(os.path.basename(f))[0]] = f
    for n in ["Ga-che-man-hinh", "truc_quay_day_rut"]:
        src[n] = os.path.join(ROOT, n + ".STL")
    src["2xservo-laivitri1"] = os.path.join(ROOT, "STL_2", "STL_2", "2xservo-laivitri1.STL")
    for f in glob.glob(os.path.join(ROOT, "SW_BUILD", "fixed_stl", "*.STL")):
        src[os.path.splitext(os.path.basename(f))[0]] = f     # luoi da lam sach
    for f in glob.glob(os.path.join(ROOT, "SW_BUILD", "prim_stl", "*.STL")):
        src[os.path.splitext(os.path.basename(f))[0]] = f
    return src


def import_one(name, path, mode):
    from sw_connect import connect
    sw = connect()
    sw.SetUserPreferenceStringValue(8, TPL_PART)
    sw.SetUserPreferenceStringValue(9, TPL_ASM)
    sw.SetUserPreferenceIntegerValue(208, mode)   # 2 solid, 1 surface, 0 graphics
    sw.SetUserPreferenceIntegerValue(210, 0)      # mm
    sw.SetUserPreferenceToggle(679, False)
    sw.CloseAllDocuments(True)
    r = sw.LoadFile2(path, "")
    doc = sw.ActiveDoc
    if not r or doc is None:
        print(json.dumps({"ok": False, "why": "load"})); return
    solids = len(doc.GetBodies2(0, True) or [])
    sheets = len(doc.GetBodies2(1, True) or [])
    if mode == 2 and solids == 0:
        sw.CloseAllDocuments(True)
        print(json.dumps({"ok": False, "why": "nosolid"})); return
    err = doc.SaveAs3(os.path.join(OUT, name + ".SLDPRT"), 0, 1)
    sw.CloseAllDocuments(True)
    print(json.dumps({"ok": err == 0, "solids": solids, "sheets": sheets, "err": err}))


def run(name, path, mode, timeout):
    try:
        p = subprocess.run([sys.executable, __file__, "--one", name, path, str(mode)],
                           capture_output=True, text=True, timeout=timeout, cwd=HERE)
        line = (p.stdout.strip().splitlines() or ["{}"])[-1]
        return json.loads(line) if line.startswith("{") else {"ok": False, "why": p.stderr[-300:]}
    except subprocess.TimeoutExpired:
        return {"ok": False, "why": "timeout"}


def restart_sw():
    """SolidWorks bi treo sau timeout: tat han, lan goi COM sau se tu mo lai."""
    subprocess.run(["taskkill", "/F", "/IM", "SLDWORKS.exe"], capture_output=True)
    time.sleep(8)


def main(only=None):
    os.makedirs(OUT, exist_ok=True)
    for name, path in sorted(sources().items()):
        if only and name not in only:
            continue
        if os.path.exists(os.path.join(OUT, name + ".SLDPRT")):
            continue
        t = time.time()
        res = {}
        for mode, label, tmo in ((2, "solid", 150), (0, "graphics", 240)):
            res = run(name, path, mode, tmo)
            res["mode"] = label
            if res.get("why") == "timeout":
                restart_sw()
            if res.get("ok"):
                break
            print("  %s that bai (%s)" % (label, res.get("why")), name, flush=True)
        print(("ok  " if res.get("ok") else "FAIL"), name, res, "%.1fs" % (time.time() - t), flush=True)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--one":
        import_one(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    else:
        main(sys.argv[1:] or None)
