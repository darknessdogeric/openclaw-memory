import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
kb = r'D:\\B166ER-openclaw\\workspace\\anyi-ops-kb\\07_战略与改革'
srcs = {
  '立项报告_v3.0': os.path.join(kb, '2026-11-21_安逸集团企业级AI平台项目立项报告_v3.0.md'),
  '总体建设方案_v0.1': os.path.join(kb, '2026-11-17_安逸集团企业级AI平台（AI与数据中台）总体建设方案_v0.1.md'),
}
needles = ['Qwen3', '43.5 万元', '平台架构/产品 1 人', '大模型微调工程师', '本地大模型构建与迭代', '计量与套餐体系', 'AI 与数据中台', '没有一套自持']
for label, p in srcs.items():
    print('===', label, os.path.exists(p))
    t = io.open(p, encoding='utf-8').read()
    for nd in needles:
        found = [l.strip()[:120] for l in t.split(chr(10)) if nd in l]
        print('  %-22s %d 处' % (nd, len(found)))
        for f in found[:2]:
            print('      ', f)
    print()