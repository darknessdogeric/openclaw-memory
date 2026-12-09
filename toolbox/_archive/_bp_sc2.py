import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
md = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-08_安逸集团AI能力平台_内部商业计划书_v1.0.md')
t = io.open(md, encoding='utf-8').read()
for k in ['国家文旅与省域平台', '作为云租户分别定级和测评', '第三级', '三级孵化']:
    print('%-32s %s' % (k, 'OK' if k in t else 'MISS'))