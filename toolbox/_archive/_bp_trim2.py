import io, os, sys, re
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
md = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-08_安逸集团AI能力平台_内部商业计划书_v1.0.md')
t = io.open(md, encoding='utf-8').read()
print('=== 附件行原文 ===')
for l in t.split(chr(10)):
    if l.strip().startswith('附件：'):
        print(repr(l.strip()[:200]))
print()
print('=== 长段落（可裁的模糊位） ===')
for l in t.split(chr(10)):
    s = l.strip()
    if len(s) > 150 and not s.startswith('|'):
        print('%4d %s' % (len(s), s[:120]))