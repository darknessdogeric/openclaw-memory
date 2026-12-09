import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
kb = r'D:\\B166ER-openclaw\\workspace\\anyi-ops-kb'
p = os.path.join(kb, '01_集团文件', '2026-10-21_安逸集团与成都自在云_小红书本地生活入驻合作沟通会_内化笔记_v1.0.md')
lines = io.open(p, encoding='utf-8').read().split(chr(10))
print('--- 43.5 上下文 ---')
for i, l in enumerate(lines):
    if '43.5' in l:
        for j in range(max(0,i-14), min(len(lines), i+8)):
            print('%4d %s' % (j+1, lines[j][:190]))
        break
print()
print('=== 总体建设方案 v0.1 底座归集表 ===')
p2 = os.path.join(kb, '07_战略与改革', '2026-11-17_安逸集团企业级AI平台（AI与数据中台）总体建设方案_v0.1.md')
l2 = io.open(p2, encoding='utf-8').read().split(chr(10))
for i in range(68, 100):
    print('%4d %s' % (i+1, l2[i][:200]))