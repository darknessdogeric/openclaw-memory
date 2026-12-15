import sys
from PIL import Image
src, dst, w = sys.argv[1], sys.argv[2], int(sys.argv[3])
im = Image.open(src)
h = int(im.height * w / im.width)
im.convert('RGB').resize((w, h)).save(dst)
print('ok', dst, w, h)