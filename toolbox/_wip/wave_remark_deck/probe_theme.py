# -*- coding: utf-8 -*-
import zipfile, re, collections, sys, io
sys.stdout.reconfigure(encoding='utf-8')
PPTX = r"C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划\Remark AI × 波浪新文化｜全球儿童 IP 与 AI 内容合资商业计划书.pptx"
z = zipfile.ZipFile(PPTX)
th = z.read('ppt/theme/theme1.xml').decode('utf8')
print('theme colors', re.findall(r'srgbClr val="([0-9A-Fa-f]{6})"', th)[:14])
print('theme fonts', sorted(set(re.findall(r'typeface="([^"]+)"', th)))[:10])
for n in (2, 5, 16):
    x = z.read('ppt/slides/slide%d.xml' % n).decode('utf8')
    print('slide%d fills' % n, collections.Counter(re.findall(r'srgbClr val="([0-9A-Fa-f]{6})"', x)).most_common(8))
    print('slide%d fonts' % n, collections.Counter(re.findall(r'typeface="([^"]+)"', x)).most_common(6))
    print('slide%d sizes' % n, sorted(collections.Counter(re.findall(r'sz="(\d+)"', x)).items(), key=lambda kv: -kv[1])[:8])
from pptx import Presentation
from pptx.util import Emu
p = Presentation(PPTX)
print('slide size', p.slide_width, p.slide_height)
for idx in (1, 4, 15):
    s = p.slides[idx]
    print('--- slide', idx + 1, 'layout', s.slide_layout.name)
    for sh in list(s.shapes)[:10]:
        txt = sh.text_frame.text[:26].replace(chr(10), '/') if sh.has_text_frame else ''
        print('   ', sh.shape_id, sh.name, int(sh.left), int(sh.top), int(sh.width), int(sh.height), repr(txt))
