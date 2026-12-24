import sys;sys.path.insert(0,'work/tmp/greater-china/scripts')
from pred import predecessor
import pandas as pd,json,glob,re,difflib,os
R='work/tmp/greater-china/dl/';B='work/'
COL='id,name,name_local,country,exchange,founded_year,founded_basis,founded_source,ipo_year,ipo_status,ipo_source,group,sector,sector_basis,failed_or_delisted,grade,excluded_reason,licence_ok_to_republish,wikidata_qid'.split(',')
rows=[];add=lambda **k:rows.append({c:k.get(c,'') for c in COL})
yr=lambda s:int(s[:4]) if s and s[:4].isdigit() else None
nd=lambda s:'-'.join(p.zfill(2) for p in re.split(r'[-/]',s)) if s else ''
SEC=[('Real estate',r'房地产|园区开发|Building Material and Construction|[Rr]eal estate|Properties|property'),
('Banks & insurance',r'货币金融|银行|保险|[Bb]ank|[Ii]nsurance'),('Other finance',r'资本市场|证券|其他金融|金融|Financ|brokerage|asset management|invest'),
('Healthcare',r'医药|卫生|医疗|生物|Biotech|Medical|[Pp]harma|[Hh]ealth|medic'),
('Utilities',r'电力、热力|燃气|水的生产|公用|水务|生态保护|公共设施|Green Energy|Oil, Gas and Electricity|electric utility|water|environment'),
('Energy',r'石油|煤炭|开采辅助|采掘|[Oo]il|petroleum|[Ee]nergy|coal|natural gas'),
('Media & telecoms',r'新闻|出版|广播|电影|影视|录音|文化艺术|电信|传媒|Cultural|[Mm]edia|telecom|Entertainment|film|broadcast|publish'),
('Technology',r'计算机|软件|互联网|电子|信息|通信|Electronic|Semicond|Optoel|Computer|Communications|Information|Digital|software|internet|Internet|technology|Software|E-commerce|video game|semicon'),
('Transport',r'道路运输|铁路运输|水上运输|航空运输|管道运输|多式|装卸|仓储|邮政|交通运输|Shipping|Transportation|transport|airline|logist|aviation|shipping|port\b|rail'),
('Materials & mining',r'化学|橡胶|塑料|非金属|黑色金属|有色金属|造纸|采选|建筑材料|化工|Cement|Plastics|Glass|Paper|Iron and Steel|Rubber|Chemical|mining|steel|metal|chemical|cement|paper|Material'),
('Consumer goods',r'食品|酒|饮料|烟草|纺织|服装|皮革|家具|家用|文教|农业|畜牧|渔业|林业|农副|汽车制造|农林|轻工|Food|Textile|Automobile|Home Life|Agricultur|Sports|automotive|food|beverage|clothing|textile|toy|Household|Clothing|brew|jewel'),
('Retail & services',r'零售|批发|住宿|餐饮|商务服务|租赁|教育|居民|娱乐|体育|商业|休闲|Trading|Tourism|Distribution|retail|hotel|gambling|casino|restaurant|Services|service|education|trade|tourism|Hotels'),
('Industrials',r'制造|建筑|专业技术|研究|机械|设备|综合|国防|Electric Machinery|Electrical|Other|construct|engineer|manufactur|conglomerate|machine|Industrial|industry|electr')]
SEC=[(a,re.compile(b)) for a,b in SEC]
def sec(s):
    for a,b in SEC:
        if b.search(s or ''): return a,'source'
    return 'Unknown','none'
def secname(n):
    for a,b in [('Banks & insurance',r'\bBank|Insurance|银行'),('Other finance',r'Securities|Financ|Capital'),('Healthcare',r'Pharm|Medic|Health|Bio(?!t?mass)|Hospital'),('Real estate',r'Propert|Real Estate|Land\b'),('Technology',r'Technolog|Software|Electronic|Semicond|Digital|Internet|Network|Tech\b|Info'),('Energy',r'Energy|Petrol|Oil\b|Coal|Solar'),('Utilities',r'Gas\b|Water|Power|Environment'),('Transport',r'Airline|Airport|Shipping|Logistics|Port\b|Express|Expressway|Railway'),('Materials & mining',r'Mining|Steel|Cement|Chemical|Gold|Metal|Paper|Copper|Alumin|Resources'),('Media & telecoms',r'Media|Telecom|Entertainment|Film|Culture'),('Consumer goods',r'Food|Beverage|Garment|Textile|Apparel|Toys|Motor|Auto|Dairy|Beer|Brew|Tea\b|Jewel|Furniture'),('Retail & services',r'Education|Retail|Department|Hotel|Restaurant|Catering|Services|Stores'),('Industrials',r'Construction|Engineering|Machinery|Heavy|Industr|Equipment|Building')]:
        if re.search(b,n): return a,'inferred'
    return 'Unknown','none'
# ---- wikidata
w=pd.read_csv(B+'base/wikidata_listed.csv',dtype=str).fillna('')
hq={}
for f in('hk','us'):
    for r in pd.read_csv(f'work/tmp/greater-china/wd_{f}.csv',dtype=str).itertuples(): hq.setdefault(r.c.split('/')[-1],[]).append((r.hl,r.ink=='true'))
zh=pd.read_csv('work/tmp/greater-china/wd_zh.csv',dtype=str);zh=zh.assign(c=zh.c.str.split('/').str[-1]).groupby('c').l.first().to_dict()
wt={}
for r in w.itertuples():
    for t in re.split(r'[|]',r.tickers):
        t=re.sub(r'\D','',t) if not re.search(r'[A-Za-z]{2}',t) else ''
        if t:
            if 'Hong Kong' in r.exchanges: wt.setdefault(('HK',t.lstrip('0')),[]).append(r)
            if re.search('Shanghai|Shenzhen|Beijing',r.exchanges) and len(t)==6: wt.setdefault(('CN',t),[]).append(r)
            if re.search('Taiwan|Taipei',r.exchanges) and len(t)==4: wt.setdefault(('TW',t),[]).append(r)
used=set()
# ---- mainland
T={d['code']:{k:(v.strip() if isinstance(v,str) else v) for k,v in d.items()} for d in json.load(open('work/tmp/greater-china/ths.json'))}
C=pd.read_csv(R+'r3/Yuis1_LLM4Stock/data/stock_profile_cninfo.csv',dtype=str).fillna('')
live=set(pd.read_csv(R+'r/pwu0125_Serenity-ChainKnowledgegraph/all_astocks_details.csv',dtype=str).code)
consent=set()
for f in('ipo_data','issuance_data'):
    q=json.load(open(R+f'r2/GaoHuaTJ_ipoflow/data/{f}.json'));q=q if isinstance(q,list) else max((v for v in q.values() if isinstance(v,list)),key=len)
    consent|={x['company'] for x in q if x.get('stage')=='注册同意' or x.get('issue_price')}
P=pd.read_csv(R+'r/GZ-November_urop-hk-ipo/analysis/out/overview_1994_2026/hkex_all_candidates_1994_2026.csv',dtype=str).fillna('')
E=pd.read_csv(R+'r/GZ-November_urop-hk-ipo/analysis/out/overview_1994_2026/clean_33y_hkipo_panel_1994_2026_enriched.csv',dtype=str).fillna('')
hkkey=lambda s:s.replace('.HK','').lstrip('0')
hkd={};on={}
for r in E.itertuples():
    hkd[hkkey(r.stock_code),r.listing_date]=r
    if r.onshore_code: on[r.onshore_code[:6]]=r
hcode={}
for r in E.itertuples():
    if r.is_prc_h_share=='True' or 'H Share' in r.company_name: hcode[hkkey(r.stock_code)]=r
M={}
for r in C.itertuples():
    M.setdefault(r.公司名称,[]).append(dict(code=r.证券完整代码[:6],mk=r.所属市场,en=r.英文名称,est=nd(r.成立日期),lst=nd(r.上市日期),ind=r.所属行业,txt=re.sub(r'\s','',r.机构简介),h=r.H股代码.split('.')[0]))
for c,d in T.items():
    if not any(c==x['code'] for v in M.values() for x in v) and d['lst'][:4].isdigit():
        mk='上交所' if c[0] in'69' else '深交所'
        M.setdefault(d['full'],[]).append(dict(code=c,mk=mk,en=d['en'],est='',lst=d['lst'],ind=d['ind'],txt='',h=''))
hkused=set();mlcount=0
for name,L in M.items():
    L.sort(key=lambda x:x['lst']);f=L[0];codes=[x['code'] for x in L];th=[T[c] for c in codes if c in T]
    ests=[x['est'] for x in L if x['est']];ths=[t['est'] for t in th if t['est'][:4].isdigit()]
    lst=min([x['lst'] for x in L]+[t['lst'] for t in th if t['lst'][:4].isdigit() and t['lst']>='1984']);ly=yr(lst)
    tl=[t['lst'] for t in th if t['lst'][:4].isdigit()];two=bool(tl) and any(x['est'] for x in L) and min(tl)[:4]==min(x['lst'] for x in L)[:4]
    txt='。'.join(x['txt'] for x in L)+'。'+'。'.join(re.sub(r'\s','',t['hist']) for t in th)
    ex='Shanghai' if '上交' in f['mk'] else 'Beijing' if '北交' in f['mk'] else 'Shenzhen';status='listing_only';why='';src='CNINFO profile (listing date)' if ests else '10jqka F10 company page'
    if two: src='CNINFO profile and 10jqka F10 page agree'
    price=any(re.match(r'\d',t['price']) and re.match(r'[\d.]+',t['vol']) and float(re.match(r'[\d.]+',t['price'])[0])>0 for t in th)
    raised=any(re.match(r'\d',t['raised']) and not re.match(r'0(\.0+)?万元',t['raised']) for t in th)
    if price and raised: status='confirmed';src+='; 10jqka issue price and proceeds'
    elif re.search(r'首次公开发行|首次向社会公(?:众|开)|公开发行(?:人民币)?普通股',txt): status='confirmed';src+='; company history states public offering'
    elif name in consent: status='confirmed';src+='; IPO registration/issue record (GaoHuaTJ/ipoflow from exchanges)'
    if '吸收合并' in txt and not raised and ly>=2004 and re.search(r'换股吸收合并',txt) and any(c[0]=='6' or c[:3] in('000','001','002') for c in codes) and th: status,why='not_ipo','listed through share-swap merger, no cash offering shown'
    if ex=='Beijing' and lst<='2021-11-15': status='listing_only';src+='; bulk transfer when the Beijing exchange opened, public offer was earlier on NEEQ'
    if (ex=='Shanghai' and lst<='1990-12-31') or (ex=='Shenzhen' and lst<='1991-07-07'): status,why='not_ipo','traded before the exchange opened (opening-day listing)'
    # first listing elsewhere
    hk=None
    for x in L:
        if x['h'] and x['h'] in hcode: hk=hcode[x['h']]
    for c in codes: hk=on.get(c,hk)
    if hk is not None:
        hkused.add((hkkey(hk.stock_code),hk.listing_date))
        if hk.listing_date<lst: lst=hk.listing_date;ly=yr(lst);ex='Hong Kong';status='confirmed';why='';src='HKEX new-listing record via GZ-November/urop-hk-ipo (Hong Kong IPO before the A-share listing)'
    legal=min(ests+ths) if ests+ths else '';ey=yr(legal);pr=predecessor(txt,ly)
    basis='';fs='';fy=''
    if pr and (ey is None or pr[0]<=ey): fy,basis,fs=pr[0],'business','company history text ('+('CNINFO profile' if predecessor('。'.join(x['txt'] for x in L),ly) else '10jqka F10 page')+')'+(f'; register date {ey}' if ey else '')
    elif ey and ey<=ly:
        reset=bool(re.search(r'前身[^。]{0,60}(厂|商店|商场|大楼|研究[所院]|局|总公司|集团|合作社|信用社|中心|站)|独家发起|募集(方式)?设立|募集方式|(主要?)?发起人[^。]{0,40}(经营性)?(净)?资产|改组|改制|(净资产|资产)[^。]{0,12}折(为|成)?(国家股|国有|发起)',txt)) and not re.search(r'整体变更',txt)
        keep=bool(re.search(r'整体变更|整体改制|变更设立',txt)) and ly-ey>=2
        fy,basis,fs=ey,'legal','register date, '+('CNINFO profile' if ests else '10jqka F10 page')
        if ests and ths and min(ests)[:4]!=min(ths)[:4]: fs='register date, earlier of CNINFO and 10jqka (they differ: original company vs share-company conversion)'
        fs+='; CLASS=' +('reset: an older business is named, start year not given' if reset or ly-ey<=1 else 'kept: company converted from its original limited company' if keep else 'open: text does not settle it')
    elif ey: fs=f'register date {ey} is later than the listing, not used'
    ctrl=' '.join(t['ctrl'][:120] for t in th);g='state' if re.search(r'国资委|国有资产|人民政府|财政部|教育部|国务院|中央汇金|财政厅|财政局',ctrl) or re.search(r'国家股|国有法人股|国资委|国有独资|全民所有制',txt) else 'normal'
    s,sb=sec(f['ind']); 
    if s=='Unknown': s,sb=secname(f['en'])
    grade='B'
    if basis=='business' and two and pr[0]==ey: grade='A'
    if basis=='legal' and 'CLASS=reset' in fs: grade='C'
    if not fy: grade='C'
    q=next((x for c in codes for x in wt.get(('CN',c),[])),None)
    if q is None:
        for x in L:
            q=q or next((z for z in wt.get(('HK',x['h']),[]) if re.search('Shanghai|Shenzhen',z.exchanges)),None) if x['h'] else q
    if q is not None: used.add(q.qid)
    fail='no' if any(c in live for c in codes) else 'yes'
    add(id='CN-'+codes[0],name=f['en'] or (q.name if q is not None else ''),name_local=name,country='China',exchange=ex,founded_year=fy,founded_basis=basis,founded_source=fs,ipo_year=ly,ipo_status=status,ipo_source=src,group=g,sector=s,sector_basis=sb,failed_or_delisted=fail,grade=grade,excluded_reason=why,licence_ok_to_republish='unknown',wikidata_qid=q.qid if q is not None else '')
# ---- Taiwan
S=pd.read_csv('work/tmp/greater-china/tw26.csv',dtype=str).fillna('')
roc=lambda v:f"{int(v.split('/')[0])+1911}-{v.split('/')[1]}-{v.split('/')[2]}" if '/' in v else ''
otc={};old=[]
for f,cn in(('otc','上櫃日期'),('sii','上市日期')):
    d=pd.read_csv(R+f+'.csv',dtype=str,encoding='utf-8-sig').fillna('')
    for r in d.to_dict('records'):
        if f=='otc': otc[r['股票代碼']]=roc(r[cn])
        old.append(dict(code=r['股票代碼'],full_name=r['公司名稱'],english_short=r['英文簡稱'],incorporated=roc(r['成立日期']),listed=roc(r[cn]),market='tpex' if f=='otc' else 'twse',foreign_registration=r['外國企業註冊地國'].replace('－','').replace('－',''),ind=r['產業類別'],addr=r['住址']))
j=pd.concat([pd.read_csv(f,dtype=str) for f in sorted(glob.glob(R+'r3/Jac*/*清單.csv'))]).fillna('')
for r in j[j.market.isin(['上市股票','上櫃股票'])].drop_duplicates('symbol_id').to_dict('records'):
    if r['market']=='上櫃股票': otc[r['symbol_id']]=min(r['listing'],otc.get(r['symbol_id'],'9'))
    old.append(dict(code=r['symbol_id'],full_name=r['name'],english_short=r['abb_enname'],incorporated=r['found'],listed=r['listing'],market='tpex' if r['market']=='上櫃股票' else 'twse',foreign_registration=r['registration'],ind=r['industry'],addr=''))
O={}
for r in old:
    if r['code'] not in O: O[r['code']]=r
now=set(S.code);tw=S.to_dict('records')+[r for c,r in O.items() if c not in now]
TWI={'半導體':'Technology','光電':'Technology','電腦':'Technology','通信':'Technology','電子':'Technology','資訊':'Technology','生技':'Healthcare','金融':'Banks & insurance','建材':'Real estate','航運':'Transport','食品':'Consumer goods','紡織':'Consumer goods','觀光':'Retail & services','貿易':'Retail & services','化學':'Materials & mining','鋼鐵':'Materials & mining','塑膠':'Materials & mining','電機':'Industrials','電器':'Industrials','油電':'Utilities','文化':'Media & telecoms','汽車':'Consumer goods'}
for r in tw:
    l=r['listed'];src='TWSE/TPEx official open data (company basic data)';why='';st='listing_only';ly=yr(l);ey=yr(r['incorporated'])
    if not ly: continue
    ot=otc.get(r['code'],'')
    if r['market']=='twse' and ot and ot<l: l=ot;ly=yr(l);src+='; earlier over-the-counter date from an older snapshot';moved=True
    else: moved=False
    if r['market']=='twse' and l<='1962-02-09': st,why='not_ipo','listed on the day the Taiwan exchange opened'
    fr=r['foreign_registration'];nm=r['full_name']
    if 'Depositary' in str(r.get('ind')) or '存託憑證' in str(r.get('ind')) or r['code'][:2]=='91' and len(r['code'])>=4 and fr: st,why='not_ipo','depositary receipt of a firm listed elsewhere'
    fs='official register date (open data)';gr='A';fy=ey
    if r['market']=='twse' and not moved and '1989'<=l[:4]<='2020': gr='B';src+='; an earlier over-the-counter listing cannot be ruled out'
    if fr: gr='C';fs+='; offshore holding company, not the business'
    if ey and ey>ly: fy='';fs=f'register date {ey} is later than the listing, not used';gr='C'
    elif ey and not why and ly-ey<=1: st,why,gr='not_ipo','register date within a year of listing: share-swap holding company or reorganisation, not a new offering (inferred)','C'
    i=str(r.get('ind'));s=next((v for k,v in TWI.items() if k in i),None);s,sb=(s,'source') if s else sec(i)
    if i=='Financial and Insurance':s='Banks & insurance'
    if i=='Building Material and Construction':s='Real estate'
    q=next(iter(wt.get(('TW',r['code']),[])),None)
    if q is not None: used.add(q.qid)
    add(id='TW-'+r['code'],name=(q.name if q is not None else r['english_short']),name_local=nm,country='Taiwan',exchange='Taiwan Stock Exchange' if r['market']=='twse' and not moved else 'Taipei Exchange',founded_year=fy or '',founded_basis='legal' if fy else '',founded_source=fs,ipo_year=ly,ipo_status=st,ipo_source=src,group='normal',sector=s,sector_basis=sb,failed_or_delisted='no' if r['code'] in now else 'yes',grade=gr,excluded_reason=why,licence_ok_to_republish='yes',wikidata_qid=q.qid if q is not None else '')
# ---- Hong Kong
nrm=lambda s:re.sub(r'\b(ltd|limited|co|company|holdings?|group|the|international|inc|corporation|corp|plc|h shares|class [a-z]|and)\b|[^a-z0-9]','',re.sub(r'[^a-z0-9 ]',' ',s.lower()))
sim=lambda a,b:difflib.SequenceMatcher(None,nrm(a),nrm(b)).ratio()
MP=pd.read_csv(R+'r/GZ-November_urop-hk-ipo/pipeline/exports/HKIPO-MB-MASTER_clean.csv',dtype=str).fillna('');mp={hkkey(r['Stock Code']):r for r in MP.to_dict('records')}
g=json.load(open(R+'r2/GaoHuaTJ_ipoflow/data/hk_ipo_data.json'));g=g if isinstance(g,list) else max((v for v in g.values() if isinstance(v,list)),key=len)
gh={x['stock_code'].lstrip('0'):x for x in g if x['stock_code']}
def place(q):
    h=hq.get(q.qid,[])
    if any(k for _,k in h): return 'Hong Kong'
    if any(a in('Macau','Macao') for a,_ in h) : return 'Macau'
    hc=(q.hq_country or '').split('|')[0]
    if h and "People's Republic" in q.hq_country: return 'China'
    return {'Q8646':'Hong Kong','Q23635':'','Q5785':'','Q14773':'Macau',"People's Republic of China":''}.get(hc,hc) if not re.match(r'Q\d',hc) or hc in('Q8646','Q14773') else ''
for r in P.itertuples():
    k=hkkey(r.stock_code);e=hkd.get((k,r.listing_date))
    if (k,r.listing_date) in hkused or r.listing_route=='Transfer from GEM': continue
    if r.inclusion_status!='INCLUDED': st,why='not_ipo',r.exclusion_reason
    else: st,why='confirmed',''
    ly=yr(r.listing_date);ven=e.first_listing_venue if e is not None else 'HKEX'
    if why=='' and 'HKEX' not in ven: st,why='not_ipo',f'already listed on {ven}'
    q=None
    for z in wt.get(('HK',k),[]):
        near=z.first_listed and abs(yr(z.first_listed)-ly)<=1
        if near or sim(z.name,r.company_name)>=.75: q=z;break
    m=mp.get(k);m=m if m and nd('') is '' and m['Date of Listing (dd/mm/yy)'][:4]==str(ly) else None
    fy=basis=fs='';gr='C';country='';lic='unknown'
    if q is not None:
        used.add(q.qid);country=place(q)
        if q.founded_min and float(q.founded_min)<=ly: fy,basis,fs,gr=int(float(q.founded_min)),'unclear','Wikidata P571'+(f' (several dates: {q.founded_all})' if '|' in q.founded_all else ''),'B' if '|' not in q.founded_all else 'C'
    if not fy and m and yr(m['Incorporation date']) and yr(m['Incorporation date'])<=ly: fy,basis,fs,gr=yr(m['Incorporation date']),'legal','incorporation date in the HKEX prospectus via GZ-November/urop-hk-ipo','B' if 'PRC' in m['Place of incorporation'] or 'China' in m['Place of incorporation'] else 'C'
    if not country and (r.security_type=='H Shares' or 'H Share' in r.company_name or (e is not None and e.is_prc_h_share=='True')): country='China'
    if not country and m:
        pb=m['Principal place of business'];country='China' if re.search('PRC|China|Shenzhen|Shanghai|Beijing|Guangdong|Zhejiang|Jiangsu',pb) and not re.search('Hong Kong',pb.split(';')[0]) else 'Hong Kong' if 'Hong Kong' in pb else ''
    if not country and k in gh and gh[k]['headquarters'] not in('香港','') : country='China' if gh[k]['headquarters']!='新加坡' else 'Singapore'
    s,sb=sec(q.industries) if q is not None and q.industries else sec(r.gem_industry) if r.gem_industry else ('Unknown','none')
    if s=='Unknown': s,sb=secname(r.company_name)
    fail='unknown'
    if e is not None and e.flag_delisted_or_acquired=='True': fail='yes'
    add(id=f'HK-{k}-{ly}',name=re.sub(r' - H Shares$','',r.company_name),name_local=zh.get(q.qid,'') if q is not None else '',country=country,exchange='Hong Kong',founded_year=fy,founded_basis=basis,founded_source=fs,ipo_year=ly,ipo_status=st,ipo_source='HKEX new-listing report via GZ-November/urop-hk-ipo',group='normal',sector=s,sector_basis=sb,failed_or_delisted=fail,grade=gr,excluded_reason=why,licence_ok_to_republish=lic,wikidata_qid=q.qid if q is not None else '')
# ---- Wikidata leftovers with a listing date
GC=re.compile(r"People's Republic of China|Taiwan|Q8646|Q14773");n=0
for q in w.itertuples():
    if q.qid in used or not q.first_listed: continue
    if not(GC.search(q.country+q.hq_country) or re.search('Hong Kong|Shanghai|Shenzhen|Taiwan Stock|Taipei',q.exchanges)): continue
    ly=yr(q.first_listed);c=place(q)
    if not c:
        if 'Taiwan' in q.country+q.hq_country: c='Taiwan'
        elif 'Q8646' in q.country+q.hq_country: c='Hong Kong'
        elif 'Hong Kong' not in q.exchanges and "People's" in q.country+q.hq_country: c='China'
    if c not in('China','Hong Kong','Taiwan','Macau',''): continue
    if re.search(r'\bETF|\bFund\b|Trust$|REIT|Tracker|iShares',q.name): st,why='not_ipo','fund or trust'
    else: st,why='listing_only',''
    if 'Hong Kong' in q.exchanges and ly>=1994 and st!='not_ipo': st,why='not_ipo','no matching new-offer record in the 1994-2026 HKEX list (introduction, transfer, re-listing or wrong date)'
    if re.search('Shanghai|Shenzhen',q.exchanges) and 'Hong Kong' not in q.exchanges and re.fullmatch(r'\d{6}',q.tickers): st,why='not_ipo','duplicate or code not matched to a mainland profile'
    fy=int(float(q.founded_min)) if q.founded_min and float(q.founded_min)<=ly else ''
    s,sb=sec(q.industries) if q.industries else secname(q.name)
    add(id='WD-'+q.qid,name=q.name,name_local=zh.get(q.qid,''),country=c,exchange=q.exchanges.replace(' Stock Exchange',''),founded_year=fy,founded_basis='unclear' if fy else '',founded_source='Wikidata P571' if fy else '',ipo_year=ly,ipo_status=st,ipo_source='Wikidata listing date (P414/P580)',group='normal',sector=s,sector_basis=sb,failed_or_delisted='yes' if q.dissolved or q.delisted else 'unknown',grade='C',excluded_reason=why,licence_ok_to_republish='yes',wikidata_qid=q.qid)
D=pd.DataFrame(rows,columns=COL);D=D.drop_duplicates('id')
D.to_csv('work/tmp/greater-china/greater-china.csv',index=False)
D['src']=D.id.str[:2];D['ok']=(D.founded_year!='')&(D.ipo_status!='not_ipo')
print(D.groupby(['src','ipo_status']).agg(n=('id','size'),both=('ok','sum')))
u=D[D.ok].copy();u['age']=u.ipo_year.astype(int)-u.founded_year.astype(int)
print(u.groupby(['country','ipo_status']).age.agg(['size','median']));print(u.groupby(['country','founded_basis']).age.agg(['size','median']))
print(D.sector.value_counts());print(u.grade.value_counts(),u.group.value_counts());print(D[D.ipo_status=='not_ipo'].excluded_reason.str[:60].value_counts());print((u.age<0).sum(), (u.founded_basis=='legal')[u.age<=1].sum())
u=D[(D.founded_year!='')&(D.ipo_status!='not_ipo')]
pd.concat([u[u.country==c].sort_values('id').sample(n,random_state=20261223) for c,n in(('China',40),('Taiwan',20),('Hong Kong',20))]).to_csv('work/tmp/greater-china/sample.csv',index=False)
