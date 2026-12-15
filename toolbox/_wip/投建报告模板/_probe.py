# -*- coding: utf-8 -*-
import io, sys, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
BASE = 'D:/产业发展部/标准与模板'
print('=== 标准与模板 目录树 ===')
for root, dirs, fs in os.walk(BASE):
    rel = root.replace(BASE, '')
    depth = rel.count(os.sep)
    if depth > 2: 
        dirs[:] = []
        continue
    for f in sorted(fs):
        p = os.path.join(root, f)
        print('  %-96s %9d' % (os.path.join(rel, f).replace('\\','/')[:94], os.path.getsize(p)))
print()
print('=== 统一表 V3.1 表清单 ===')
import openpyxl
XL = BASE + '/酒店改造方案标准模板/酒店改造标准测算与基准对标表_统一版V3.1_2026-12-13.xlsx'
print('exists:', os.path.exists(XL))
wb = openpyxl.load_workbook(XL, read_only=True, data_only=False)
print('sheet count:', len(wb.sheetnames))
for i, sn in enumerate(wb.sheetnames, 1):
    print('  %2d  %s' % (i, sn))
