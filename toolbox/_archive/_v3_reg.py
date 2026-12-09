import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
p = r'D:\\B166ER-openclaw\\workspace\\anyi-ops-kb\\09_来源材料\\00_定版信息登记表.md'
print('exists', os.path.exists(p))
if os.path.exists(p):
    t = io.open(p, encoding='utf-8').read()
    print('len', len(t))
    print(t[:2600])