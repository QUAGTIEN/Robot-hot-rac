import pythoncom, re
tlb = r"C:\Program Files\SOLIDWORKS Corp\SOLIDWORKS\swconst.tlb"
lib = pythoncom.LoadTypeLib(tlb)
out={}
for i in range(lib.GetTypeInfoCount()):
    ti=lib.GetTypeInfo(i); ta=ti.GetTypeAttr(); name=lib.GetDocumentation(i)[0]
    for j in range(ta.cVars):
        vd=ti.GetVarDesc(j); out[name+"."+ti.GetNames(vd.memid)[0]]=vd.value
import json; json.dump(out,open("swconst.json","w"),indent=0)
import sys
for k,v in out.items():
    if re.search(sys.argv[1],k,re.I): print(k,v)
