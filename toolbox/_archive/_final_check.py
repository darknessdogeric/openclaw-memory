import os, io, sys
sys.stdout.reconfigure(encoding='utf-8')
folder = r'D:\\产业发展部\\项目\\集团企业级AI平台'
print('=== 正式件场位 ===')
for f in sorted(os.listdir(folder)):
    p = os.path.join(folder, f)
    if f.startswith('安逸集团AHL（企业级AI平台）2027') or f.startswith('安逸集团AHL_AI'):
        print('  %8d  %s' % (os.path.getsize(p), f))
print()
print('=== 归档目录 ===')
for d in sorted(os.listdir(folder)):
    p = os.path.join(folder, d)
    if os.path.isdir(p) and d.startswith('_归档'):
        print(' ', d, '->', len(os.listdir(p)), '份')
print()
print('=== toolbox 根目录下开线脚本 ===')
tb = r'D:\\B166ER-openclaw\\workspace\\toolbox'
left = [fn for fn in os.listdir(tb) if fn.startswith('_') and fn.endswith(('.py','.ps1','.bat','.cmd'))]
print(' ', len(left), '个（均已登记为受保护集合）')
print('=== 登记与清单 ===')
arc = os.path.join(tb, '_archive')
for f in ['_protected_root_scripts.txt','_moved_manifest.json','build_ahl_2027_model_v2.py']:
    p = os.path.join(arc, f)
    print('  %s %s' % ('OK ' if os.path.exists(p) else 'MISS', f))
import json
man = json.load(open(os.path.join(arc,'_moved_manifest.json'), encoding='utf-8'))
print('  归档清单条目 =', len(man))