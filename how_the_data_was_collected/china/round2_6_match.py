# match wiki pages to firms (stock code or full legal name in the page, or Wikidata code) and pull infobox founding + founding sentences
import pandas as pd,json,re,urllib.parse as up
B='work/'
u=pd.read_csv(B+'merged_v2.csv',dtype=str,keep_default_na=False);u=u[(u.country=='China')&(u.fix=='')&(u.ipo_status=='confirmed')&u.exchange.isin(['Shanghai','Shenzhen','Beijing'])]
w=pd.read_csv('work/tmp/china/wd.csv',dtype=str,keep_default_na=False);w['q']=w.i.str.rsplit('/',n=1).str[1];w['c']=w.t.str.extract(r'(\d{6})')[0].fillna('')
q2c=dict(zip(w.q[w.c!=''],w.c[w.c!='']));inc=w[(w.inc!='')&(w.prec.astype(str)>='9')].groupby('q').inc.min().str[:4].to_dict()
P=[json.loads(l) for l in open('work/tmp/china/w/zh.jsonl')];P={p['title']:p for p in P}.values()
nm={};
for i,n in zip(u.id,u.name_local): nm[n.replace('（','(').replace('）',')')]=i
cs=set(u.id.str[3:]);q2id=dict(zip(u.wikidata_qid,u.id))
cln=lambda t:re.sub(r"'''?|\[\[(?:[^|\]]*\|)?([^\]]*)\]\]|<ref[^>/]*/>|<ref.*?</ref>|<!--.*?-->|-\{|\}-",lambda m:m.group(1) or '',t,flags=re.S)
R=[]
for p in P:
    t=p['text'];ids=set()
    if p['qid'] in q2c and q2c[p['qid']] in cs: ids.add('CN-'+q2c[p['qid']])
    if p['qid'] in q2id and p['qid']: ids.add(q2id[p['qid']])
    head=t[:6000].replace('（','(').replace('）',')')
    if not ids:
        for m in re.finditer(r'(?:SSE|SZSE|上交所|深交所|SEHK|代[码碼号號]|\|)\D{0,12}(\d{6})\b',head):
            if m.group(1) in cs: ids.add('CN-'+m.group(1))
        for n,i in nm.items():
            if n in head[:3000]: ids.add(i)
    if not ids: continue
    c=cln(t);ib=re.search(r'\|\s*(?:foundation|founded|成立日期|成立时间|成立時間|创立|成立|創立|established|founding_date)\s*=\s*([^\n]*)',c)
    s=[x.strip() for x in re.split(r'[。\n；]',c) if re.search(r'(1[6-9]|20)\d\d年?',x) and re.search('前身|始建|创建|創建|创办|創辦|创立|創立|成立|建厂|建廠|起源|创始|創始|筹建|組建|组建|投产|投產',x) and not x.strip().startswith(('|','*[','{{'))]
    for i in ids:R.append(dict(id=i,title=p['title'],qid=p['qid'],nid=len(ids),box=(ib.group(1).strip()[:120] if ib else ''),wd=inc.get(p['qid'],''),sents=' || '.join(x[:170] for x in s[:7])))
d=pd.DataFrame(R);d.to_csv('work/tmp/china/zhm.csv',index=False)
s=pd.read_csv('sample_frozen.csv',dtype=str,keep_default_na=False)
print(len(P),d.id.nunique(),d[d.id.isin(s.id)].groupby(d.id.map(dict(zip(s.id,s.dec)))).id.nunique().to_dict())
