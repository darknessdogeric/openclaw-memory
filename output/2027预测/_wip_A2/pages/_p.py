
import sys,re,os
sys.stdout.reconfigure(encoding='utf-8')
base=os.path.join(r'D:\B166ER-openclaw\workspace','output','2027预测','_wip_A2','pages')
d=open(os.path.join(base,'zwgk_list.txt'),encoding='utf-8',errors='replace').read()
d2=re.sub(r'<script.*?</script>','',d,flags=re.S)
t=re.sub(r'<[^>]+>','|',d2); t=re.sub(r'[\s|]*\|[\s|]*','|',t)
print(t[:3000])
print('=== links with 2026/2025 ===')
for u in sorted(set(re.findall(r'/zfxxgkml/[\w/]+\d{6}/t\d{8}_\d+\.html',d)))[:40]: print(u)

