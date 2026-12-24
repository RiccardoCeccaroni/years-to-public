# One request = up to 50 pages with text, straight from each "YYYY listing" category. Resumable.
import sys,json,os;sys.path.insert(0,'work/round2/scripts/japan')
from wp import api
D='work/tmp/jp/dl/';ST=D+'state.json';st=json.load(open(ST)) if os.path.exists(ST) else {}
cats=['再上場した企業']+[f'{y}年上場の企業' for y in [*range(2026,1974,-1),*range(1974,1948,-1)]]+['東証グロース上場企業','東証スタンダード上場企業','東証プライム上場企業','名証ネクスト上場企業','名証メイン上場企業','札証上場企業','福証上場企業','上場廃止となった企業一覧']
f=open(D+'jawiki.jsonl','a')
for c in cats:
    k=st.get(c,{})
    while k!='done':
        d=api(action='query',generator='categorymembers',gcmtitle='Category:'+c,gcmlimit=50,gcmnamespace=0,prop='revisions|pageprops',rvprop='content',rvslots='main',ppprop='wikibase_item',**k)
        n=0
        for p in d.get('query',{}).get('pages',[]):
            r=p.get('revisions');n+=bool(r)
            f.write(json.dumps({'t':p['title'],'c':c,'q':p.get('pageprops',{}).get('wikibase_item'),'w':r[0]['slots']['main']['content'] if r else None},ensure_ascii=False)+'\n')
        f.flush();k=d.get('continue','done');st[c]=k;json.dump(st,open(ST,'w'),ensure_ascii=False);print(c,n,str(k)[:90],flush=True)
print('DONE',flush=True)
