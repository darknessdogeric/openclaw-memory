from PIL import Image
import sys
src, dst, w = sys.argv[1], sys.argv[2], int(sys.argv[3])
im = Image.open(src)
h = int(im.height * w / im.width)
im.resize((w, h)).save(dst)
print(dst, w, h)