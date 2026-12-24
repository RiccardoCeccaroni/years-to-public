import pandas as pd,numpy as np,re
B='work/';O=B+'round2/'
W='zh.wikipedia';F='company or trade page';D='Wikidata P571'
# hand-read evidence for sampled firms: id: (year, source, note). None = the page or FinanceDatabase date is about another business (later reverse merger), or gives only the restructuring date
M={'000895':(1958,W,'Luohe meat plant (category 1958)'),'600619':(1954,'FinanceDatabase','zh.wikipedia dates another predecessor plant to 1957'),'000039':(1980,W+' and en.wikipedia',''),'600718':(1991,W+' and en.wikipedia','university lab from 1988 not counted'),'600854':(1985,W+' and en.wikipedia','older Taizhou refrigeration plant undated'),'000750':(1988,W,'Guangxi Securities'),'600156':(1988,W,'parent group date'),'000540':(1978,W,'city construction office'),'600068':(1970,W,'project 330 command'),'600089':(1974,F+' eeo.com.cn/research_report/future/2007/06/08/69044.html','Changji transformer factory'),'000060':(1984,W+' and en.wikipedia',''),'000509':(1983,W,'Nanchong down factory'),'000568':(1950,W+' and en.wikipedia',''),'000531':(1987,W,'Hengyun power plant'),'600637':(1992,W+' and en.wikipedia',''),'000417':(1959,W,'department store opened'),'000036':(1989,W,''),'900948':(1997,W+' and en.wikipedia','carved out of the Yitai group'),'600710':(1961,W,'Changzhou forestry machinery plant'),'600809':(1949,W,'distillery'),'000566':(1965,W,''),'000502':(1988,W,''),'000541':(1958,W,''),'000823':(1985,F+' gd-goworld.com/fzlc.php','printed-circuit unit 1985; group factory dates from 1957'),'000022':(1982,F+' cmhk.com (group history 1982)','port developer'),
'600000':(1992,W,'new bank, no older business'),'000592':(1993,'','text'),
'200152':(1994,W+' and en.wikipedia','airline'),'002264':(1995,W,'first store'),'000983':(1956,W,'mine'),'600267':(1956,W,'Haimen chemical plant'),'000999':(1985,W,'Nanfang pharma plant'),'600010':(1954,W+' and en.wikipedia','steelworks'),'300024':(2000,W+' and en.wikipedia',''),'601007':(1983,W,'hotel'),'600016':(1996,W+' and en.wikipedia',''),'601872':(2004,W+' and en.wikipedia',''),'600521':(1989,W,''),'002081':(1986,W,'county garden decoration company'),'601009':(1996,W+' and en.wikipedia',''),'600315':(1898,W,'Kwong Sang Hong'),'600518':(1997,W+' and en.wikipedia',''),'300022':(1994,W,''),'600993':(1582,W,'traditional date of the medicine shop'),'601099':(2004,W,''),'002275':(1967,W,'Guilin Chinese medicine plant'),'600270':(1987,W,'air cargo agency'),'002306':(1994,W,'first restaurant'),'000988':(1999,'en.wikipedia','university labs from 1971 not counted'),
'300037':(1996,D,'2002 company'),'300251':(1998,W,''),'002561':(1952,W,'No. 6 department store'),'688010':(1958,W,'college optical factory'),'301048':(1958,W,'railway repair works'),'002563':(1996,W,''),'603308':(2000,W,''),'300221':(1997,W,''),'601519':(2000,W+' and en.wikipedia',''),'300347':(2004,W,''),'688111':(1988,'en.wikipedia','office-software unit of Kingsoft; own company 2011'),'002732':(1956,W,'dairy'),'601818':(1992,W+' and en.wikipedia',''),'300888':(1991,W,''),'688223':(2006,W,''),'688385':(1998,W,''),
'301105':(1999,F+' cnpp.cn/pinpai/130394.html','company registered 2002'),'301159':(1995,F+' cnpp.cn/pinpai/4082307.html',''),'688627':(2011,F+' cnpp.cn/pinpai/4110103.html',''),'301172':(2002,F+' cnpp.cn/pinpai/106975.html','')}
del M['000592']
OTHER={'600757','000686','600299','600983','600556','600228','600699','002036','002047','002607'} # today's name and descriptions belong to a business that came in later
u=pd.read_csv(B+'merged_v2.csv',dtype=str,keep_default_na=False);u=u[(u.country=='China')&(u.fix=='')&(u.ipo_status=='confirmed')&u.exchange.isin(['Shanghai','Shenzhen','Beijing'])].copy()
fd=pd.read_csv('work/tmp/china/fd.csv',dtype=str,keep_default_na=False);u=u.merge(fd[['id','fd_y','fd_b']],on='id',how='left').fillna('')
u['fd']=pd.to_numeric(u.fd_y).where(u.fd_b=='business');u['F']=u.founded_year.astype(int);u['I']=u.ipo_year.astype(int);u['dec']=u.I//10*10
u['cl']=u.founded_source.str.extract(r'CLASS=(\w+)')[0].fillna(u.founded_basis.map({'business':'text'}).fillna('open'))
u.loc[u.id.str[3:].isin(OTHER)|(u.fd>u.I),'fd']=np.nan
smp=set(pd.read_csv('sample_frozen.csv').id);u['s']=u.id.isin(smp)
R=[]
for r in u.itertuples():
    c=r.id[3:]
    if r.s and c in M: y,src,n=M[c];t='A_read';
    else:
        n='';k=[]
        if r.fd==r.fd:k.append((int(r.fd),'FinanceDatabase company description (MIT)'))
        if r.cl=='text':k.append((r.F,r.founded_source))
        if k:
            y,src=min(k);t='B_fd' if 'Fin' in src else 'C_text'
            if r.cl=='reset' and y>=r.F-1: t='U_reset';n='description repeats the restructuring date; an older business is known to exist'
        elif r.cl=='reset':y,src,t,n=r.F,r.founded_source,'U_reset','an older business exists, start not found'
        elif r.cl=='kept':y,src,t,n=r.F,r.founded_source,'L_kept','original company registration'
        else:y,src,t,n=r.F,r.founded_source,'U_open','only a registration date'
    R.append((y,src,t,n))
u[['S','src','t','note']]=R;u['a']=u.I-u.S;u['lg']=u.I-u.F;assert (u.a>=0).all(),u[u.a<0][['id','S','I']]
rng=np.random.default_rng(20261223)
s=u[u.s].copy();print('evidence\n',pd.crosstab(s.dec,s.t));N=u.groupby('dec').size()
print('CNINFO/10jqka dependent start dates in sample',s.src.str.contains('CNINFO|10jqka').groupby(s.dec).mean().round(2).to_dict())
don=u[u.fd.notna()].assign(g=lambda x:(x.F-x.fd))
def pools(o):
    P={};q=don[don.id.isin(o)] if o is not None else don
    for d in (1990,2000,2010,2020):
        P[d,'U_reset']=q[(q.cl=='reset')&(q.g>1)&((q.dec==d)if d<2010 else (q.dec>=2000))].g.values
        P[d,'U_open']=np.maximum(q[(q.cl=='open')&(q.dec==d)].g.values,0);P[d,'L_kept']=np.maximum(q[(q.cl=='kept')&(q.dec==(d if d>1990 else 2000))].g.values,0)
    return P
P=pools(None);print({k:(len(v),float(np.median(v))) for k,v in P.items()})
def imp(x):
    a=x.a.values.astype(float).copy()
    for k in range(len(x)):
        z=P.get((x.dec.iat[k],x.t.iat[k]))
        if z is not None:a[k]+=rng.choice(z)
    return a
def row(x,l,n=2000):
    kn=x[~x.t.str.startswith('U')&(x.t!='L_kept')];ad=x[~x.t.str.startswith('U')]
    bs=lambda f:np.percentile([f(x.iloc[rng.integers(0,len(x),len(x))]) for _ in range(n)],[2.5,97.5])
    one=lambda v:np.percentile([np.median(rng.choice(v,len(v))) for _ in range(n)],[2.5,97.5])
    im=np.median([np.median(imp(x)) for _ in range(200)]);ci=bs(lambda z:np.median(imp(z)))
    return dict(g=l,n=len(x),legal=x.lg.median(),found_n=len(kn),found=kn.a.median(),f_ci=one(kn.a.values).tolist(),floor=x.a.median(),fl_ci=one(x.a.values).tolist(),imputed=im,i_ci=ci.tolist(),start79=kn[kn.S>=1979].a.median(),n79=int((kn.S>=1979).sum()),pre79=round((kn.S<1979).mean(),2))
T=pd.DataFrame([row(g,d) for d,g in s.groupby('dec')]);print(T.to_string())
# former state factories: legal class reset, or a source start before 1979 (no private firms then), or flagged state
old=s[(s.S<1979)|(s.group=='state')|(s.cl=='reset')]
print('factory rule, sampled restructured/state firms');print(pd.DataFrame([dict(d=d,n=len(g),restruct=g.lg.median(),factory_floor=g.a.median(),n_found=(~g.t.str.startswith('U')).sum(),factory_found=g[~g.t.str.startswith('U')].a.median(),restruct_same=g[~g.t.str.startswith('U')].lg.median(),imputed=np.median([np.median(imp(g)) for _ in range(200)])) for d,g in old.groupby('dec')]+[dict(d='all',n=len(old),restruct=old.lg.median(),factory_floor=old.a.median(),n_found=(~old.t.str.startswith('U')).sum(),factory_found=old[~old.t.str.startswith('U')].a.median(),restruct_same=old[~old.t.str.startswith('U')].lg.median(),imputed=np.median([np.median(imp(old)) for _ in range(200)]))]).to_string())
new=s[~s.id.isin(old.id)];print('other firms',new.groupby('dec').agg(n=('a','size'),start=('a','median'),legal=('lg','median')))
# weighted overall
def wmed(v,w):
    i=np.argsort(v);return v[i][np.searchsorted(np.cumsum(w[i]),w.sum()/2)]
w=s.dec.map(N/85).values;print('overall weighted: legal',wmed(s.lg.values,w),'floor',wmed(s.a.values,w),'imputed',np.median([wmed(imp(s),w) for _ in range(200)]))
print('whole set 3808, FD+text only: ');print(pd.DataFrame([(lambda g:dict(dec=d,N=len(g),legal=g.lg.median(),floor=g.a.median(),fd_n=g.fd.notna().sum(),fd=(g.I-g.fd).median(),imputed=np.median([np.median(imp(g)) for _ in range(5)])))(g) for d,g in u.groupby('dec')]))
# independent check: Wikidata or infobox year v FinanceDatabase and v ours
z=pd.read_csv('work/tmp/china/zhm.csv',dtype=str,keep_default_na=False);z=z[z.nid=='1'].drop_duplicates('id')
z['wy']=[min([int(q) for q in re.findall(r'\b(1[5-9]\d\d|20[0-2]\d)(?=年|\b)',b.replace('年',' '))]+([int(d)] if d.isdigit() else []),default=0) for b,d in zip(z.box,z.wd)]
c=u.merge(z[z.wy>0][['id','wy']],on='id');c=c[(c.wy<=c.I)&~c.id.str[3:].isin(OTHER)]
def cmp(x,a,l):
    d=x[a]-x.wy;return print(l,len(x),'within1',round((d.abs()<=1).mean(),2),'later',round((d>1).mean(),2),'earlier',round((d<-1).mean(),2),'median ours',(x.I-x[a]).median(),'wiki',(x.I-x.wy).median())
cmp(c[c.fd.notna()],'fd','FD v wiki');cmp(c,'F','first round v wiki');cmp(c,'S','round2 v wiki (sample rows partly from wiki)')
ns=c[~c.s];
for d,g in ns.groupby('dec'):cmp(g,'S',f'round2, non-sample {d}')
r30=c[~c.s&~c.t.str.startswith('U')].sample(60,random_state=7);cmp(r30,'S','random 60 resolved, non-sample');cmp(c[~c.s].sample(60,random_state=7),'S','random 60 any')
# outputs
g=lambda t,src:'B' if t in('A_read','B_fd') else 'C'
o=u.copy();o['founded_year']=o.S.astype(str);un=o.t.str.startswith('U')|(o.t=='L_kept');o['founded_basis']=np.where(un,'legal','business');o['founded_source']=o.src+np.where(o.note!='','; '+o.note,'')
o['grade']=[('A' if ' and ' in x and t=='A_read' else 'B' if t in('A_read','B_fd') else 'C') for x,t in zip(o.src,o.t)]
o['licence_ok_to_republish']='unknown'
cols='id,name,name_local,country,exchange,founded_year,founded_basis,founded_source,ipo_year,ipo_status,ipo_source,group,sector,sector_basis,failed_or_delisted,grade,excluded_reason,licence_ok_to_republish,wikidata_qid'.split(',')
o[cols].to_csv(O+'china.csv',index=False)
k=o[o.s][['id','name','name_local','dec','ipo_year','F','cl','fd_y','S','t','src','note','group','lg','a']].rename(columns=dict(dec='ipo_decade',F='legal_or_round1_year',cl='round1_class',fd_y='financedatabase_year',S='business_start',t='evidence',src='start_source',lg='years_round1',a='years_business_start'))
k['found']=np.where(k.evidence.str.startswith('U'),'not_found',np.where(k.evidence=='L_kept','original_company_only','found'));k.to_csv(O+'china_check.csv',index=False);T.to_csv(O+'scripts/china/medians.csv',index=False)
print(k.found.value_counts(),pd.crosstab(k.ipo_decade,k.found))
