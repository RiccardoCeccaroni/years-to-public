"""Adds Wikipedia sectors, grades rows, writes regions/us.csv and regions/us_pre1975.csv."""
import sys,os,re,json;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pandas as pd,numpy as np,sectors as S
from match import norm
W='work/tmp/us/work/';O='work/regions/';os.makedirs(O,exist_ok=True)
COL='id,name,name_local,country,exchange,founded_year,founded_basis,founded_source,ipo_year,ipo_status,ipo_source,group,sector,sector_basis,failed_or_delisted,grade,excluded_reason,licence_ok_to_republish,wikidata_qid'.split(',')
RS='Field-Ritter founding dates, IPO-age.xlsx, https://site.warrington.ufl.edu/ritter/files/IPO-age.xlsx'
d=pd.read_pickle(W+'d.pkl');w=pd.read_pickle(W+'wiki.pkl')
d['wt']=w.title;d['wsec']=w.sec;d['wfy']=w.fy;d['wok']=w.ipo_ok
m=d.wsec.notna()&(d.ssrc!='FinanceDatabase')&~d.ssrc.fillna('').str.startswith('Wikidata')
d.loc[m,'sector']=d.wsec[m];d.loc[m,'sbasis']='source';d.loc[m,'ssrc']='Wikipedia infobox/description'
c19=d.founded.isin([1900,1901]);has=d.founded.notna()
FY=re.compile(r'\b(?:founded|established)\b[^.]{0,40}?\b(1[789]\d\d|20[0-2]\d)\b',re.I)
d['fdfy']=[int(a[1]) if isinstance(s,str) and same and (a:=FY.search(s)) else np.nan for s,same in zip(d.fd_summary,d.fd_same)]
ok=((d.w_fy-d.founded).abs()<=1)|((d.wfy-d.founded).abs()<=1)|((d.fdfy-d.founded).abs()<=1)
grade=np.where(~has|c19|(d.country.str.contains('unclear|Unknown')),'C',np.where(ok&(d.wok==True),'A','B'))
state=d.name.str.contains(r'^(?:Canadian National Railway|Consolidated Rail$|Telkom SA|China Tele|China Mobile|China Unicom|Petrochina|Pohang|Shanghai Petro)',regex=True)
carve=d.name.str.contains(r'\((?!CI|US\)|Cayman|DIY|1994)[A-Z][^)]*\)?$',regex=True)&~state
st=np.where(d.ex=='','confirmed','not_ipo')
T=json.load(open(W+'titles.json'))
out=pd.DataFrame({'id':['US-R%05d'%r for r in d.row],'name':d.name,'name_local':'','country':d.country,'exchange':'US exchange (Nasdaq, NYSE or Amex; not given by source)','founded_year':d.founded.astype('Int64'),
 'founded_basis':np.where(~has,'',np.where(c19,'unclear','business')),
 'founded_source':np.where(~has,'',np.where(c19,RS+' | FLAG coded 1900/1901 = founded no later than this year',RS)),
 'ipo_year':d.y,'ipo_status':st,'ipo_source':RS,'group':np.where(state,'state',np.where(carve,'carveout','normal')),
 'sector':d.sector,'sector_basis':d.sbasis,'failed_or_delisted':[('yes' if x is True or x=='True' else 'no') if s and h.startswith('cusip') and x is not None else 'unknown' for x,s,h in zip(d.fd_delisted,d.fd_same,d.fdhow)],
 'grade':grade,'excluded_reason':d.ex,'licence_ok_to_republish':'no','wikidata_qid':[x.rsplit('/',1)[1] if isinstance(x,str) else '' for x in d.wd]})[COL]
out.to_csv(O+'us.csv',index=False)
d['grade']=grade;d.to_pickle(W+'final.pkl')
k=out[out.ipo_status=='confirmed'];u=k[k.founded_year.notna()]
print('rows',len(out),'IPOs kept',len(k),'usable',len(u),'grades',u.grade.value_counts().to_dict(),'coded1900/1',c19[u.index].sum(),'groups',u.group.value_counts().to_dict())
print(u.failed_or_delisted.value_counts().to_dict())
print((u.sector!='Unknown').groupby(u.ipo_year//10*10).agg(['size','mean']).round(3));print(u.groupby(u.ipo_year//10*10).sector_basis.value_counts(normalize=True).unstack().round(3));print(u.sector.value_counts().to_dict())
# ---- pre-1975, separate
b=pd.read_csv('work/base/wikidata_listed.csv').set_index('qid')
p=pd.read_pickle(W+'pre.pkl');D,P=json.load(open(W+'dec.json'));rows=[]
NON=re.compile(r'\b(Japanese|Dutch|British|German|French|Indian|Pakistani?|Venezuelan|Korean|Finnish|Taiwan|Swedish|Canadian|Australian|Philippine|Mexican|Irish|Swiss|Danish|Norwegian)\b')
for _,r in p.iterrows():
    if pd.isna(r.ipo) or r.ipo>=1975 or r.amb: continue
    ct=b.country.get(r.qid) if r.qid in b.index else None
    txt=re.sub(r'\{\{.*?\}\}|\[\[|\]\]','',P[r.t][1][:9000],flags=re.S);sd=re.search(r'short description\|([^}|]*)',P[r.t][1],re.I)
    if isinstance(ct,str) and 'United States' not in ct: continue
    if not isinstance(ct,str) and (NON.search((sd[1] if sd else '')+txt[:600]) or 'American' not in txt+(sd[1] if sd else '')+'' and 'United States' not in P[r.t][1]): continue
    ind=re.search(r'\|\s*industry\s*=\s*([^\n]*)',P[r.t][1]);sec=(S.text(sd[1]) if sd else None) or (S.text(ind[1]) if ind else None) or S.name(r.t)
    f=r.f if r.f==r.f and r.f<=r.ipo else None
    u_='https://en.wikipedia.org/wiki/'+r.t.replace(' ','_')
    rows.append(['US-P%04d'%len(rows),r.t,'','United States','',f,'unclear' if f else '',u_ if f else '',int(r.ipo),'confirmed' if r.strong else 'listing_only',u_,'normal',sec or 'Unknown','source' if sec else 'none','unknown','B' if r.strong and f else 'C','' ,'yes',r.qid or ''])
seen={x[-1] for x in rows}
for q,r in b[b.first_listed.notna()&(b.first_listed.fillna('9')<'1975')&b.country.fillna('').str.contains('United States')].iterrows():
    if q in seen or not isinstance(r['name'],str): continue
    y=int(r.first_listed[:4]);f=r.founded_min if r.founded_min<=y else None
    sec=S.text(r.industries) if isinstance(r.industries,str) else S.name(r['name'])
    rows.append(['US-P%04d'%len(rows),r['name'],'','United States',r.exchanges,f,'unclear' if f else '','Wikidata P571' if f else '',y,'listing_only','Wikidata P414/P580','normal',sec or 'Unknown','source' if sec and isinstance(r.industries,str) else ('inferred' if sec else 'none'),'unknown','C','','yes',q])
z=pd.DataFrame(rows,columns=COL);z['founded_year']=z.founded_year.astype('Int64');z.to_csv(O+'us_pre1975.csv',index=False)
z['age']=z.ipo_year-z.founded_year;g=z[z.founded_year.notna()]
print('pre1975',len(z),'usable',len(g),z.ipo_status.value_counts().to_dict());print(g.groupby(g.ipo_year//10*10).age.agg(['size','median']))
