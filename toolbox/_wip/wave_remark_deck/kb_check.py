# -*- coding: utf-8 -*-
"""知识库新增「代理关系与披露边界」域（11）"""
import sys, io, os, glob
sys.stdout.reconfigure(encoding='utf-8')
KB = r'D:\\B166ER-openclaw\\workspace\\kb_wave_platform'
print('KB exists', os.path.isdir(KB))
for f in sorted(glob.glob(os.path.join(KB, '*.md'))):
    print(' -', os.path.basename(f), os.path.getsize(f))
for d in sorted(os.listdir(KB)):
    print('  dir:', d)
