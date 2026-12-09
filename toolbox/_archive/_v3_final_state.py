import os, io, sys
sys.stdout.reconfigure(encoding='utf-8')
folder = r'D:\\产业发展部\\项目\\集团企业级AI平台'
print('=== 项目目录主件 ===')
for f in sorted(os.listdir(folder)):
    p = os.path.join(folder, f)
    if os.path.isfile(p):
        print('  %8d  %s' % (os.path.getsize(p), f))
print()
print('=== 归档 ===')
for d in sorted(os.listdir(folder)):
    p = os.path.join(folder, d)
    if os.path.isdir(p) and d.startswith('_归档'):
        print('  %s (%d 份)' % (d, len(os.listdir(p))))
        for x in sorted(os.listdir(p)):
            print('      ', x)