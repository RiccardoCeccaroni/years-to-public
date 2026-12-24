# pages in market categories that have no "listed in YYYY" category; then enwiki check texts; then pre-1985 year categories (pull.py)
import sys,json,os,csv;sys.path.insert(0,'work/round2/scripts/japan')
from wp import api
D='work/tmp/jp/dl/';ST=D+'state.json';st=json.load(open(ST));f=open(D+'jawiki.jsonl','a')
for c in ['東証グロース上場企業','東証スタンダード上場企業','東証プライム上場企業','名証メイン上場企業','名証ネクスト上場企業','札証本則市場上場企業','福証上場企業','上場廃止となった企業一覧']:
    key='S:'+c;k=st.get(key,{})
    while k!='done':
        d=api(action='query',generator='search',gsrsearch=f'incategory:"{c}" -insource:"年上場の企業"',gsrlimit=50,gsrnamespace=0,prop='revisions|pageprops',rvprop='content',rvslots='main',ppprop='wikibase_item',**k)
        n=0
        for p in d.get('query',{}).get('pages',[]):
            r=p.get('revisions');n+=bool(r)
            f.write(json.dumps({'t':p['title'],'c':key,'q':p.get('pageprops',{}).get('wikibase_item'),'w':r[0]['slots']['main']['content'] if r else None},ensure_ascii=False)+'\n')
        f.flush();k=d.get('continue','done');st[key]=k;json.dump(st,open(ST,'w'),ensure_ascii=False);print(c,n,str(k)[:90],flush=True)
b={r['qid']:r['enwiki'] for r in csv.DictReader(open('work/base/wikidata_listed.csv')) if r['enwiki']}
have={json.loads(l)['q'] for l in open('work/tmp/japankorea_dl/enwiki.jsonl')};E=D+'enwiki2.jsonl'
if os.path.exists(E): have|={json.loads(l)['q'] for l in open(E)}
q=sorted({r['q'] for r in json.load(open('work/tmp/jp/rows.json')) if not r['w'] and r['q'] in b}-have)
for i in range(0,len(q),50):
    T={b[x]:x for x in q[i:i+50]};d=api('en.wikipedia.org',action='query',prop='revisions',rvprop='content',rvslots='main',redirects=1,titles='|'.join(T))
    m={x['from']:x['to'] for a in('normalized','redirects') for x in d['query'].get(a,[])};P={p['title']:p for p in d['query']['pages']}
    with open(E,'a') as g:
        for t,x in T.items():
            u=m.get(t,t);u=m.get(u,u);p=P.get(u,{});g.write(json.dumps({'q':x,'title':u,'w':p['revisions'][0]['slots']['main']['content'] if p.get('revisions') else None})+'\n')
    print('en',len(T),flush=True)
print('PHASE2',flush=True)
import runpy;runpy.run_path('work/round2/scripts/japan/pull.py')
