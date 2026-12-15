# -*- coding: utf-8 -*-
import sys, io, os, glob
sys.stdout.reconfigure(encoding='utf-8')
D = r'C:\Users\ericz\Desktop\RemarkAI_波浪新文化_合资商业计划'
p = glob.glob(os.path.join(D, '01_技术资产三类清单_v1.0*.md'))[0]
t = io.open(p, encoding='utf-8').read()
for a, b in [
 ('为本合资体专门构建、由合资体或受托团队形成的技术', '为项目公司专门构建、由项目公司或受托团队形成的技术'),
 ('| 项目公司自建（依三因子定股分配权益） | 合资体 + 各方权益 |', '| 项目公司自建（依三因子分配权益） | 项目公司 + 各方权益 |'),
 ('仅在合资体自有产品内调用', '仅在项目公司自有产品内调用'),
 ('部署在合资体自有环境', '部署在项目公司自有环境'),
 ('AI 二次创作、合资体使用、再许可、全球分发', 'AI 二次创作、项目公司使用、再许可、全球分发'),
 ('合规由合资体承担', '合规由项目公司承担'),
 ('AHL 既有资产进入合资体只有一种形式', 'AHL 既有资产进入项目公司只有一种形式'),
 ('**B 类归项目公司。** 由合资体资金或各方交付形成的 B 类资产，登记在合资体名下',
  '**B 类归项目公司。** 由项目公司资金或各方交付形成的 B 类资产，登记在项目公司名下'),
 ('| 合资体（成立后） |', '| 项目公司（成立后） |'),
]:
    if a in t:
        t = t.replace(a, b)
    else:
        print('MISS', a[:40])
io.open(p, 'w', encoding='utf-8').write(t)
left = [ln.strip()[:110] for ln in t.split('\n') if '合资体' in ln]
print('remaining:', len(left))
for l in left: print('  ', l)
