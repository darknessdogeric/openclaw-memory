import io, os, sys
sys.stdout.reconfigure(encoding='utf-8')
ROOT = r'D:\\B166ER-openclaw\\workspace'
p = os.path.join(ROOT, 'memory', '2026-12-08.md')
m = io.open(p, encoding='utf-8').read()
lines = [
    '',
    '### 课纠：把「要求建」读成「已经建」',
    '',
    '**我做错的**：把 2026-10-30 纪要里「各子企业基于集团统一大模型开发专属智能体」读成了「集团已有统一大模型」，于是在立项规划里把底座从 80 万里剔了出去。',
    '',
    '**根因**：我在多份材料里同时看到两个句子，却没有区分它们的时态——「要建统一大模型」是部署要求，「尚未形成统一的算力与模型规范」是现状。我取了前者的意图，却当成了后者已经成功。',
    '',
    '**规则**：',
    '1. **「要建」与「已建」必须分清**：任何含「应当、要求、将、须、建议」的句子都是**未来动作**，不能当作现状依据。',
    '2. **下结论前先回溯正本**：如果自己写的正本里有相反的现状描述（如「今拥有一套自持底座」与「尚未形成统一规范」），那就是自己的口径错误，不是需要更新沉陈来调整。',
    '3. **正式件重新定位必须回到正本**：正文开篇写能力现状，不写「不含基座」这类与现状相反的口径。',
    '',
    '<!-- project: github.com/darknessdogeric/openclaw-memory -->',
]
add = chr(10).join(lines)
if '把「要求建」读成' not in m:
    io.open(p, 'a', encoding='utf-8', newline=chr(10)).write(add)
    print('lesson appended')
else:
    print('already')