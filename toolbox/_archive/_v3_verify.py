import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
kb = r'D:\\B166ER-openclaw\\workspace\\anyi-ops-kb\\07_战略与改革'
src = os.path.join(kb, '2026-11-21_安逸集团企业级AI平台项目立项报告_v3.0.md')
new = r'D:\\B166ER-openclaw\\workspace\\anyi-ops-kb\\07_战略与改革\\2026-12-08_集团企业级AI平台_2027年建设规划方案_v3.0.md'
t = io.open(src, encoding='utf-8').read()
n = io.open(new, encoding='utf-8').read()

def key_line(text, needle):
    for l in text.split(chr(10)):
        if needle in l:
            return l.strip()
    return None

checks = [
    ('没有一套自持', '没有一套自持'),
    ('没有沉淀集团自己', '没有沉淀集团自己'),
    ('基座模型可选 Qwen3', '基座模型可选 Qwen3'),
    ('本地大模型构建与迭代', '本地大模型构建与迭代'),
    ('算力与模型服务', '算力与模型服务'),
    ('计量与套餐体系', '计量与套餐体系'),
    ('归「AI 与数据中台」', '归「AI 与数据中台」'),
    ('43.5 万元模块', '43.5 万元模块'),
    ('平台架构/产品 1 人', '平台架构/产品 1 人'),
    ('大模型微调工程师', '大模型微调工程师'),
]
for label, needle in checks:
    a = key_line(t, needle)
    b = key_line(n, needle)
    print('%-24s 正本: %s' % (label, (a[:95] if a else 'NOT FOUND')))
    print('%-24s v3.0: %s' % ('', (b[:95] if b else 'NOT FOUND')))
    print()