import sys
from PIL import Image
src = sys.argv[1]; dst = sys.argv[2]
im = Image.open(src).convert("RGB")
im.thumbnail((800, 800), Image.LANCZOS)
im.save(dst, "PNG")
print("THUMB", im.size)