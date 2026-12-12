import win32com.client, pythoncom, time
def connect(visible=True):
    sw = win32com.client.Dispatch("SldWorks.Application")
    sw.Visible = visible
    return sw
if __name__ == "__main__":
    t=time.time(); sw = connect()
    print("connected in %.1fs" % (time.time()-t))
    print("RevisionNumber:", sw.RevisionNumber)
    # swDefaultTemplatePart=8, Assembly=9
    print("part tpl:", sw.GetUserPreferenceStringValue(8))
    print("asm tpl:", sw.GetUserPreferenceStringValue(9))
