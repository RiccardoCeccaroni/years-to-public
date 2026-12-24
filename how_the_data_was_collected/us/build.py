import sys,os;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from load import *; from match import *; import sectors as S, json
W='work/tmp/us/work/'; DL='work/tmp/us/dl/'
d=load(); d['n']=d.name.map(norm); d['age']=d.y-d.founded
d['cu']=d.cusip.fillna('').astype(str).str.strip()
fam=lambda r:d.name.str.contains(r)
# ---------- exclusions
ex=pd.Series('',index=d.index)
def put(m,t):
    global ex; ex=ex.where(~(m&(ex=='')),t)
put(d.adr>=3,'fund (closed-end, coded 3-7 by Ritter)')
u=d.tk.str.endswith('U'); dot=d.tk.str.endswith('.')&(d.y>=2019); yng=~(d.age>2)
REALU={'HOKU','AMGIU','ASTIU','MVE.U','HFFIU','CYOU','CRU','BKU','TEU','SGMEU','VNGEU','ZU','OXBRU','QTNTU','MDVXU','PAVMU','NIU','BUUU','CNXU'}
spacnames=r"SAPPHIRE INDUSTRIALS|North Asia Investment|Cold Spring Capital|Boulder Specialty|Highbury Financial|^Grubb & Ellis Realty Adv|Acquicor|^General Finance Corp|Affinity Media Int|Information Services Group|^Dekania|^Oceanaut|^Symmetry Hold|Media & Entertainment Hold|Alpha Security Group|Santa Monica Media|^Tailwind Financial|^Transtech Services Par|^Vantage Energy Serv|Alternative Asset Man|^Seanergy Maritime|Global Cornerstone|^HF2 Fin|^Global Defense & National|^DT Asia|Atlantic Alliance Part|^TPG Pace|^Regalwood|Collier Creek|^Graf (Indus|Glob)|^DiamondPeak|^SCVX|Churchill Capital|^Dmy |Sustainable Opportunities|^Capstar Special|^Pershing Sq T|CC Neuberger|^FS Development|Dragoneer Growth|^Star Peak|^one$|^two$|Cohn Robbins|^Ribbit LEAP|Executive Network|Aspirational Cons|Climate Change Crisis|AEA-Bridges|^Vy Global|^Empower Ltd|Social Capital (Hed|Suv)|^DPCM|^Ajax I$|^Reinvent Tech|Highland Transcend|^Motive Capital|Altimeter Growth|^Pontem|Thoma Bravo Adv|^Bridgetown|^SVF Inv|Research Alliance Corp|^Rocket Internet|^Dynamics Special|^Iron Spark|MELI Kaszek|SilverBox|Cantor Equity Partners|^Bain Capital GSS|^Heckmann|United Refining Energy|^Natl Energy Svcs Reun|^GTY Tech|North American Ins Leaders|Healthcare Acqs|\bAcqs\b|Acqusit|Acquisti|Acquirco|Aquasition|Great Wall Acq|\bblank check|^Warburg Pincus Capital I-|^Gores (Hold|Metro|Gugg|Tech)|^GigCapital|^Landcadia|^InterPrivate|^Leo Holdings|^Perceptive Capital Sol|^CO2 Energy Trans"
sp=(fam(ACQ)&~(d.age>4))|(fam(ACQ)&(d.y>=2003))|(u&yng&(d.y>=2004)&~d.tk.isin(REALU))|(u&(d.y>=2004)&fam(r'capital|growth|hold|gigcap|hennessy|opportun|investment corp|spac')&~d.tk.isin(REALU))|(dot&yng&~(d.vc==1)&~d.tk.isin({'NVEE.'}))|fam(re.compile(spacnames,re.I))
sp&=~d.name.str.contains('Percon Acq')
put(sp,'SPAC or shell')
put(fam(LP)&~fam(r'(?i)Blackstone|Carlyle|Ares Man|Barry Blau|HealthCare Fin|American Physician|Lightspan|Pinnacle Fin|^Energy Partners Ltd|American Pharm P|National Financial P|Paging Part|Broadcasting Part|North American Energy P|Inspire Vet|University Science|Dignity Part|De Laurentiis|Comcast UK'),'limited partnership or royalty trust')
put(d.name.str.contains(r'(?i)^(Fortress Transp|Macquarie Infrastructure|Compass Diversified|Transocean Partners|8point3|Lehman|Icahn|America First |Carey Div|ML Media|Prudential-Bache|Dean Witter (Real|Ind)|National Western L|Newhall|Perkins Family|Burger King Inv|Boston Celtics|Sahara Casino P|Whiting USA|Pacific Coast Oil|SandRidge (Miss|Perm)|ECA Marcellus|Chesapeake Granite|VOC Energy|MV Oil|Mesabi|Mesa Roy|San Juan Basin|Sabine Roy|Permian Basin R|Great Northern Iron|Enduro)|\bTrust I+$|Oil Trust|Energy Tr$|Units?$|Target.?Fund'),'limited partnership or royalty trust')
reitno=r"(?i)Outlet Comm|Properties of America|Brooks Fiber|Factory Card|CFI Mortgage|Franchise Mortgage|Headlands Mort|BNC Mort|Realty Information|Mortgage\.com|WCI Comm|ZipRealty|Nationstar|Century Comm|Ollie|Grocery Outlet|Healthcare Triangle|Thomas Prop|Meruelo|GOLDEN CORRAL REALTY|Trammell"
reitman=r"(?i)Strategic Hotel Cap|Gramercy Cap|Origen Fin|Global Signal|Sunset Financial Res|Homebanc|Bimini Mort|Spirit Finance|Extra Space Stor|U-Store-It|American Campus|Gladstone (Comm|Land)|Eagle Hosp|Aames Investment|MHI Hosp|DiamondRock Hosp|ECC Capital|KKR Financial|Deerfield Triarc|Jer Invest|Cogdell|Resource Capital Corp|Crystal River Cap|Columbia Equity Tr|Highland Hosp|Chimera Inv|Hatteras Fin|American Capital (Ag|Mort)|CreXus|Apollo (Coml|Resid|Comm)|Colony Fin|Excel Trust|American Assets Tr|CyrusOne|ZAIS Fin|Orchid Island|Five Oaks Inv|Hannon Arm|Ellington (Res|Fin)|American (Residential Pp|Homes 4)|Silver Bay|Great Ajax|Jernigan|National Storage Aff|Innovative Industrial P|Safety Income|Sachem Cap|Nexpoint Real|NetSTREIT|Belpointe|Chicago Atlantic|AFC Gamma|Lineage, Inc|Janus Living|STAG Ind|Bluerock Res|Trade Street Res|Gyrodyne|American Rlty|Ares Commercial|Owens Realty|Alexandria Real|AvalonBay|Archstone|Equity (Inns|Resid|One)|Winston Hot|Jameson Inns|Innkeepers USA|FelCor|Patriot American|American General Hosp|Bradley Real|Alexander.s|Vornado|Manufactured Home Comm|Evans Withy|Oasis Resid|Amli Resid|Wellsford|Paragon Group Inc|Walden|Ambassador Apart|South West Prop|Shurgard|Sovran Self|Redwood Trust|Criimi|Capstead|INMC|CWM|Imperial Credit Comm|Ocwen Asset|LNR|Criterion|Novastar|American Residential Inv|Laser Mort|Hanover Capital Mort|Chastain Cap|AmeriVest|Pan Pacific Ret|Tower Real|Kimco|Weeks Corp|Cabot Ind|Prime Hosp Tr|Bedford|Prime Retail|Factory Stores|HGI|Horizon Group|Golf Trust|National Western|US Restaurant Prop|Getty Realty|Correctional Prop|Entertainment Prop|Brandywine|Parkway|Koger Eq|Nationwide Health|Health & Rehab|Omega Health|LTC Prop|Health Care Prop|Meditrust|American Insured Mort|Blackstone (Mort|Digital Infra)|Terra Prop|^Saul Centers|^CBL & Assoc|^Alexandria RE|^Douglas Emmett|^Retail Ppty of Am|^Brixmor|^CatchMark Timber|^STORE Capital|^Paramount Group Inc|^Invitation Homes|^KKR Real Estate Fin|^TPG RE Fin|^Industrial Logistics P|^Phillips Edison|^MODIV|^Fermi Inc"
put((fam(REIT)&~d.name.str.contains(reitno))|(d.name.str.contains(reitman)),'REIT or property/mortgage trust')
bdc=r"(?i)Apollo Investment Corp|Prospect Street|Ares Capital|NGP Capital|Hercules Tech|Gladstone (Inv|Cap)|Kohlberg Cap|Triangle Capital|Patriot Capital Fund|GSC Inv|Pennant ?park|BlackRock Kelso|TICC|Technology Investment Cap|Fifth Street|THL Credit|Full Circle|Horizon Technology Fin|Medley Cap|Solar (Senior|Capital Ltd)|New Mountain Fin|Fidus Inv|Keating Cap|GSVC|NeXt Innovation|Main Street Cap|Monroe Cap|OFS Cap|WhiteHorse Fin|Stellus|Garrison Cap|Capitala|Harvest Capital Cr|TCP Capital|American Capital Str|MCG Cap|TPG Specialty|CM Finance|Alcentra|TriplePoint Vent|Goldman Sachs BDC|Bain Capital Spec|TCG BDC|Trinity Capital Inc|Palmer Square BDC|Runway Growth|Crescent Cap|Oaktree Spec|Medallion Fin|Allied Cap|Tortoise|Kayne And|Golub|Powerlaw|Equus|meVC|Highland Distressed|BP Prudhoe|Torch Energy Roy|Great Elm Cap|Newtek Bus|Kayne DL|Morgan Stanley Direct|Nuveen Churchill|Onex Falcon|Blackstone Secured|Sixth Street Spec|MSC Income|Lafayette Sq|^Owl Rock Cap|^Pimco Dyn"
put(d.tk.isin({'GSVC'})|d.name.str.contains(bdc)|(fam(FUND)&~d.name.str.contains(r"(?i)Fireman|Phil Sav|Wilmington Sv|Municipal Dev|Falcon Fin|Financial News")),'fund, BDC or trust')
# Ritter Table 13a direct listings (names/tickers in his PDF) - matched on ticker+year
dl={}
for l in open(DL+'Direct-Listings.txt'):
    m=re.search(r'\(([A-Z]+)\)\s+(20\d{6})\s+\$',l)
    if m: dl[(m.group(1),int(m.group(2)[:4]))]=1
dl[('LABT',2026)]=1; dl[('IHRT',2019)]=1
isdl=pd.Series([(a.replace('.',''),b) in dl for a,b in zip(d.tk,d.y)],index=d.index)|d.name.str.contains('Lakewood-Amedex')
put(isdl,'direct listing (Ritter Table 13a)')
d['dup']=d.duplicated(['date','n']); put(d.dup,'duplicate row in source')
# SDC-corrections: offers that followed earlier trading
corr=[]
seg=open(DL+'SDC-corrections.txt').read(); seg=seg[seg.index('Follow-ons from OTC'):seg.index('Best Efforts Offers')]
for l in seg.splitlines():
    m=re.match(r'\s*(\d{8})\s+(.+?)(?: from | of | on | was | had |$)',l) or None
    if m: corr.append((int(m.group(1)[:6]),norm(m.group(2))))
    else:
        m=re.match(r'\s*(.+?) on (\d{8})',l)
        if m: corr.append((int(m.group(2)[:6]),norm(m.group(1))))
d['ym']=d.date//100; hit=pd.Series(False,index=d.index)
for ym,n in corr:
    c=d[(abs(d.ym-ym)<=1)&d.n.map(lambda x:x==n or (len(n)>6 and (x.startswith(n) or n.startswith(x))))]; hit[c.index]=True
put(hit,'already traded before (Ritter SDC corrections)')
print('dl listed',len(dl),'found',isdl.sum(),'| SDC corrections',len(corr),'found',hit.sum(),d.name[hit].tolist())
# ---------- FinanceDatabase match
import match
fd=pd.read_pickle(W+'fd.pkl'); q=fd[fd.exchange.isin(['NMS','NYQ','ASE','NGM','NCM','PNK','NYS'])].copy()
q['n']=q.name.map(norm); q['nn']=q.n; match.COMMON=set(pd.concat([d.n,q.n.drop_duplicates()]).str.split().str[0].value_counts().loc[lambda v:v>6].index); q['c8']=q.cusip.fillna('').str[:8]; q['c6']=q.cusip.fillna('').str[:6]
q['base']=q.symbol.astype(str).str.split(r'[-.]',regex=True).str[0]
bc8={k:v for k,v in q[q.c8.str.len()==8].drop_duplicates('c8').set_index('c8').iterrows()}
bc6={k:g for k,g in q[q.c6.str.len()==6].groupby('c6')}
bt={k:g for k,g in q.groupby('base')}
g=q[q.n.str.len()>3].groupby('n'); uniq=g.sector.nunique()==1
bn={k:v for k,v in q[q.n.map(uniq).fillna(False)].drop_duplicates('n').set_index('n').iterrows()}
fdm=[None]*len(d); how=['']*len(d)
FR=re.compile(r'(?:founded|established|incorporated|formed|started|began)[^.]{0,40}?\b(1[789]\d\d|20[0-2]\d)\b',re.I)
def okf(x,f0,y,lim=25):
    m=FR.search(x.summary) if isinstance(x.summary,str) else None
    if not m: return True
    fy=int(m[1]); return not (fy>y) and not (f0==f0 and abs(fy-f0)>lim)
for i,(n,t,c,y,f0) in enumerate(zip(d.n,d.tk,d.cu,d.y,d.founded)):
    cs=[c[:8]]+([('0'+c)[:8]] if len(c)==8 else [])
    r=None
    for k in cs:
        if k in bc8 and len(k)==8: r=bc8[k];h='cusip';break
        if k[:6] in bc6:
            for _,x in bc6[k[:6]].iterrows():
                if compat(n,x.n): r=x;h='cusip6+name';break
            if r is not None: break
    if r is None and t in bt:
        for _,x in bt[t].iterrows():
            if compat(n,x['nn'],strict=y<2005) and okf(x,f0,y): r=x;h='ticker+name';break
    if r is None and n in bn and (len(n.split())>=2 or len(n)>=8) and okf(bn[n],f0,y): r=bn[n];h='name'
    if r is not None: fdm[i]=r;how[i]=h
d['fdhow']=how
for k in ['sector','industry_group','industry','country','summary','delisted','name']: d['fd_'+k]=[None if r is None else r[k] for r in fdm]
# renamed after CUSIP match is fine for country/sector unless a reverse merger: require name compat OR keep but mark
d['fd_same']=[r is not None and compat(a,r['nn']) for a,r in zip(d.n,fdm)]
# ---------- Wikidata match
w=pd.concat([pd.read_csv(DL+f'wd_d_{x}.csv') for x in ['Q4830453','Q891723','Q6881511','Q783794']]).drop_duplicates('c')
b=pd.read_csv('work/base/wikidata_listed.csv')
b['c']='http://www.wikidata.org/entity/'+b.qid; b=b.set_index('c')
extra=b[~b.index.isin(w.c)&b.name.notna()&(b.exchanges.fillna('').str.contains('New York Stock|NYSE|American Stock|(?:^|\\|)N(?:asdaq|ASDAQ)(?:\\||$)',regex=True)|b.country.fillna('').str.contains('United States'))]; ck=pd.read_csv(DL+'wd_usdesc.csv').drop_duplicates('c').set_index('c')
w=pd.concat([w,pd.DataFrame({'c':extra.index,'l':extra.name.values,'d':[ck.d.get(k) for k in extra.index]})])
i=pd.read_csv(DL+'wd_usind0.csv');lab=pd.read_csv(DL+'wd_indl.csv').set_index('i').il
i['il']=i.i.map(lab); inds=i.dropna().groupby('c').il.apply(' | '.join)
fy=pd.read_csv(DL+'wd_f_us.csv').drop_duplicates('c').set_index('c')
w['ind']=[inds.get(c) or (b.industries.get(c) if c in b.index else None) for c in w.c]
w['fy']=[fy.fy.get(c) if c in fy.index else (b.founded_min.get(c) if c in b.index else np.nan) for c in w.c]
w['ly']=[b.first_listed.get(c)[:4] if c in b.index and isinstance(b.first_listed.get(c),str) else None for c in w.c]
w['ctry']=[b.country.get(c) if c in b.index else 'United States' for c in w.c]
w['n']=w.l.map(norm); w=w.set_index('c'); w.to_pickle(W+'w.pkl')
al=pd.read_csv(DL+'wd_ent.csv'); al['n']=al.a.map(norm)
idx={}
for c,n in list(zip(w.index,w.n))+[(c,n) for c,n in zip(al.c,al.n) if c in w.index]:
    if len(n)>2: idx.setdefault(n,set()).add(c)
tk=pd.read_csv(DL+'wd_ustick.csv'); tix={}
for c,l,t in zip(tk.c,tk.l,tk.t):
    if c in w.index: tix.setdefault(str(t).upper(),set()).add((c,norm(l)))
wm=[];wh=[]
for n,t,f0,y in zip(d.n,d.tk,d.founded,d.y):
    r=None;h=''
    for c,l in tix.get(t,()):
        if compat(n,l,strict=y<2005) and not (w.fy[c]>y) and not abs(w.fy[c]-f0)>40: r=c;h='ticker+name'
    if r is None:
        c=[k for k in idx.get(n,()) if not (w.fy[k]>y)]
        close=[k for k in c if abs(w.fy[k]-f0)<=3]
        if len(close)==1: r=close[0];h='name+founding'
        elif len(c)==1 and len(n.split())>=2 and not abs(w.fy[c[0]]-f0)>15: r=c[0];h='name'
    wm.append(r);wh.append(h)
d['wd']=wm;d['wdhow']=wh
for k in ['d','ind','fy','ly','ctry']: d['w_'+k]=[w.at[c,k] if c else None for c in wm]
# ---------- country
CI={'M':'Israel','N':'Netherlands','H':'Switzerland','D':'Germany','F':'France','J':'Japan','A':'Austria','B':'Belgium','C':'Canada','E':'Spain','K':'Denmark','Q':'Australia','U':'','L':'Luxembourg','V':'','P':'','G':'','Y':''}
NM=[(r'\bChina|\bBeijing|\bShanghai|\bShenzhen|Guangzhou|\bSino','China'),(r'\bIsrael','Israel'),(r'\bMexic','Mexico'),(r'\bKorea','South Korea'),(r'\bIndia\b|\bIndian Tel','India'),(r'\bCanad|British Columbia|Ontario|Alberta|Toronto','Canada'),(r'\bBrasil|\bBrazil','Brazil'),(r'\bArgentin','Argentina'),(r'\bChile\b|de Chile','Chile'),(r'\bHong Kong','Hong Kong'),(r'\bPhilippin','Philippines'),(r'\bIndones','Indonesia'),(r'\bJapan|\bNippon','Japan'),(r'\bTaiwan','Taiwan'),(r'\bIreland|\bIrish','Ireland'),(r'\bDanmark','Denmark'),(r'\bFrance\b|\bSpA$|\bSpA\b',None),(r'\bAustralia','Australia'),(r'\bBritish\b|\bUK\b|\bU\.K\.','United Kingdom')]
MAPC={"People's Republic of China":'China','Republic of Ireland':'Ireland','Bermuda':'Bermuda (offshore, HQ unclear)','Cayman Islands':'Cayman Islands (offshore, HQ unclear)','British Virgin Islands':'British Virgin Islands (offshore, HQ unclear)','Marshall Islands':'Marshall Islands (offshore, HQ unclear)'}
def country(r):
    f=r.fd_country if isinstance(r.fd_country,str) else None
    x=r.w_ctry if isinstance(r.w_ctry,str) and r.w_ctry!='Nepal' and '|' not in r.w_ctry and not re.match(r'Q\d',r.w_ctry) else None
    ci=r.cu[:1] if r.cu[:1].isalpha() else ''
    foreign=bool(ci) or r.adr==2
    if f: return MAPC.get(f,f),'FinanceDatabase'
    if x and not(foreign and x=='United States'): return MAPC.get(x,x),'Wikidata'
    for p,c in NM:
        if c and re.search(p,r['name']) and (foreign or c in('China','Hong Kong','Mexico','Brazil','Chile','Taiwan')) : return c,'name'
    if CI.get(ci): return CI[ci],'CUSIP country letter'
    if foreign: return 'Unknown (foreign)','ambiguous'
    if re.search(r'\b(PLC|NV|N\.V\.|AG|SpA|A/S|SA|S\.A\.|SAB|AB|ASA|SE|GmbH|Oyj)$',r['name'],re.I) and not re.search(r'USA$',r['name']): return 'Unknown (foreign)','ambiguous'
    return 'United States','default: numeric CUSIP, no foreign sign'
c=[country(r) for _,r in d.iterrows()]; d['country'],d['cbasis']=[a for a,_ in c],[a for _,a in c]
# ---------- sector
def sect(r):
    if r.fd_sector and (r.fd_same or r.fdhow.startswith(('ticker','name'))):
        s=S.fdsec(r.fd_sector,r.fd_industry_group,r.fd_industry)
        if s: return s,'source','FinanceDatabase'
    if isinstance(r.w_d,str):
        s=S.text(r.w_d)
        if s: return s,'source','Wikidata description'
    if isinstance(r.w_ind,str):
        s=S.text(r.w_ind)
        if s: return s,'source','Wikidata industry'
    s=S.name(r['name'])
    if s: return s,'inferred','name'
    if r.fd_sector:
        s=S.fdsec(r.fd_sector,r.fd_industry_group,r.fd_industry)
        if s: return s,'inferred','FinanceDatabase, renamed firm'
    if r.inet==1: return S.T,'inferred','Ritter internet flag'
    return 'Unknown','none',''
s=[sect(r) for _,r in d.iterrows()]; d['sector'],d['sbasis'],d['ssrc']=zip(*s)
# ---------- earlier listing
seen={};rel=[]
kept=ex==''
for ix,n,y,f0 in zip(d.index,d.n,d.y,d.founded):
    t=''
    if kept[ix] and len(n)>3:
        for (iy,yy,ff) in seen.get(n,[]):
            # the same name is reused by unrelated firms: need equal/near founding, or both unknown with a 2-word name
            if (abs(ff-f0)<=3) or ((ff!=ff or f0!=f0) and len(n.split())>=2) :
                t=f'later IPO: same firm already in file in {yy}'
        seen.setdefault(n,[]).append((ix,y,f0))
    rel.append(t)
rel=pd.Series(rel,index=d.index); d['rel_file']=rel
wl=pd.to_numeric(d.w_ly); rw=wl.notna()&(wl<d.y-1)&(d.wdhow!='name'); d['rel_wd']=rw
ex=ex.where(~((rel!='')&(ex=='')),rel)
# name reused by a different firm, or a wrong Wikidata date: keep
KEEP=[10140,10356,13169,10458,11055,12045,11802,8569,10482,12186]
rw&=~rw.index.isin(KEEP); ex[(ex.index.isin(KEEP))&ex.str.startswith('later')]=''
put(rw,'later IPO: Wikidata shows an earlier listing')
KN='work/scripts/us/relist_manual.csv'
if os.path.exists(KN):
    k=pd.read_csv(KN)
    for i,src in zip(k.idx,k.source): put(d.index==i,'later IPO: earlier listing per '+src)
d['ex']=ex; d.to_pickle(W+'d.pkl')
print(ex.str.replace(r'\d{4}','YYYY',regex=True).value_counts())
k=d[ex==''];print('kept',len(k),'with founding',k.founded.notna().sum())
print(d.fdhow.value_counts().to_dict(),d.wdhow.value_counts().to_dict())
print(k.country.value_counts().head(40).to_dict(),k.cbasis.value_counts().to_dict())
print(k.groupby(k.y//10*10).sbasis.value_counts(normalize=True).unstack().round(3));print(k.ssrc.value_counts())
