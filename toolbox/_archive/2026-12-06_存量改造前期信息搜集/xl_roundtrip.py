import sys, time, zipfile, openpyxl
src = sys.argv[1]; dst = sys.argv[2]
t0 = time.time()
z = zipfile.ZipFile(src)
names = z.namelist()
print("ZIP entries:", len(names))
media = [n for n in names if "media" in n or "chart" in n or "drawing" in n]
print("MEDIA/CHART:", len(media), media[:10])
wb = openpyxl.load_workbook(src, data_only=False)
print("LOAD %.1fs" % (time.time()-t0))
t1 = time.time()
wb.save(dst)
print("SAVE %.1fs" % (time.time()-t1))
import os
print("orig %d -> new %d" % (os.path.getsize(src), os.path.getsize(dst)))