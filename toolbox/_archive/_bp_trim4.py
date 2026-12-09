import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
md = os.path.join(ROOT, 'anyi-ops-kb', '07_战略与改革', '2026-12-08_安逸集团AI能力平台_内部商业计划书_v1.0.md')
lines = io.open(md, encoding='utf-8').read().split(chr(10))

NEW = {
  '行业对照': '行业对照数据均标注来源与年份，全部来自公开报道与行业报告。回本周期区间引用 2026 年权威口径（2 至 4 年）。',
  '本计划结论建立': '本计划结论属未定版。已定版依据有三：',
  '未定版依据包括': '未定版依据包括：集团科创部 2026 年 10 月 30 日讨论纪要；AI-RMS 项目立项请示（2026-11-05，未见批复件）；集团 AI 与数据中台 43.5 万元模块额度；AHL 垂系 Agent 平台内部商业计划书 v3.1（2026-08-14 内部预审稿，仅作范式叙事素材）。',
  '口径结束': '口径结束、测算重出、边界说明为可逆动作，代价为工时；立项批复后按公开招标实施属不可逆投入，须第一道门通过后启动。审批层级判断错误将导致采购方式与授权路径返工，代价至少一个季度。人力以转岗兼岗方式落实，若关键岗不能到位，试点效果风险由产业发展部与集团人力共同承担。底座自建的技术路线选择错误会形成沉没成本，首年以商用 API 打底、私有模型按需演进的方式控制该风险。对外收费模式选择错误会导致客户价值与平台价值错配，须以首年付费客户数与续约率验证。',
}
hits = 0
for i, l in enumerate(lines):
    for k, v in NEW.items():
        if l.strip().startswith(k):
            lines[i] = v
            hits += 1
            print('line %d -> %s' % (i+1, k))
            break
print('hits', hits)
io.open(md, 'w', encoding='utf-8', newline=chr(10)).write(chr(10).join(lines))
print('chars', len(chr(10).join(lines)))