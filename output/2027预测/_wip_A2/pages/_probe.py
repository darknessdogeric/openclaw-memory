
import sys,re,urllib.request
sys.stdout.reconfigure(encoding='utf-8')
H={'User-Agent':'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'}
for u in ['https://zwgk.mct.gov.cn/zfxxgkml/tjxx/','https://zwgk.mct.gov.cn/zfxxgkml/scgl/']:
    try:
        h=urllib.request.urlopen(urllib.request.Request(u,headers=H),timeout=30).read().decode('utf-8','replace')
        print('==',u,'len',len(h))
        t=re.sub(r'<[^>]+>','|',re.sub(r'<script.*?</script>','',h,flags=re.S))
        t=re.sub(r'[\s|]*\|[\s|]*','|',t)
        i=t.find('统计调查')
        print(t[max(0,i-200):i+1500] if i>0 else t[:1200])
        for x in sorted(set(re.findall(r'/zfxxgkml/\w+/\d{6}/t\d{8}_\d+\.html',h)))[:25]: print('  L:',x)
    except Exception as e:
        print(u,'ERR',str(e)[:100])

