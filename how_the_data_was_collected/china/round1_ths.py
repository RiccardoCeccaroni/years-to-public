import re,glob,html,json,sys
out=[]
for f in sorted(glob.glob('work/tmp/greater-china/dl/pages/stockpage/*.html')):
    t=open(f,'rb').read().decode('gb18030','replace')
    t=re.sub(r'<script.*?</script>|<style.*?</style>','',t,flags=re.S)
    t=html.unescape(re.sub(r'<[^>]*>',' ',t)); t=re.sub(r'[\s\u3000\xa0]+',' ',t)
    g=lambda k,e=r'(\S+)':(m.group(1) if (m:=re.search(k+r'： ?'+e,t)) else '')
    d=dict(code=f[-11:-5],title=(re.search(r'(\S+)\(\d{6}\)',t) or [0,''])[1],full=g('公司名称'),en=g('英文名称',r'(.*?) (?:所属行业|曾 ?用 ?名|公司网址)'),region=g('所属地域'),ind=g('所属行业'),est=g('成立日期'),lst=g('上市日期'),vol=g('发行数量'),price=g('发行价格'),pe=g('发行市盈率'),raised=g('实际募资'),ctrl=g('最终控制人',r'(.{0,90}?)(?: 董事长|$)')+g('实际控制人',r'((?!旗下).{0,60})'),hist='')
    m=re.search(r'历史沿革： ?(.*)',t)
    if m:
        h=m.group(1); 
        if '查看全部▼' in h: h=h.split('查看全部▼',1)[1].split('收起▲',1)[0]
        else: h=h[:4000]
        d['hist']=h.strip()
    out.append(d)
json.dump(out,open('work/tmp/greater-china/ths.json','w'),ensure_ascii=False)
import collections
print(len(out),{k:sum(1 for d in out if d[k] and d[k]!='-') for k in out[0]})
import random;random.seed(1)
for d in random.sample(out,12): print({k:v[:330] for k,v in d.items()})
