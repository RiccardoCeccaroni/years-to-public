# parsed.json -> work/tmp/jp/rows.json (all fields) and round2/japan.csv (RULES columns)
import json,re,csv,collections,statistics as st
P=json.load(open('work/tmp/jp/dl/parsed.json'));OUT='work/round2/japan.csv'
MASS={'2013年7月16日':'OSE merged into TSE','2004年12月13日':'JASDAQ became an exchange','2010年4月1日':'JASDAQ merged into OSE','2010年10月12日':'JASDAQ/Hercules merger','2022年4月4日':'TSE segments','2000年3月1日':'Hiroshima/Niigata merged into TSE','2001年3月1日':'Kyoto merged into OSE','2002年12月16日':'Nasdaq Japan became Hercules'}
MK=re.compile('グロース|スタンダード|プライム|東証|大証|名証|札証|福証|JASDAQ|ジャスダック|マザーズ|ヘラクレス|ナスダック・?ジャパン|セントレックス|アンビシャス|Q-?Board|店頭|広証|京証|新証|東京|大阪|名古屋|札幌|福岡|広島|京都|新潟|神戸')
FM=re.compile('NYSE|NASDAQ|ナスダック(?!・?ジャパン)|香港|シンガポール|SGX|台湾|LSE')
SEC=[('Real estate','不動産|マンション|住宅販売|賃貸'),('Healthcare','医薬|製薬|医療|バイオ|創薬|再生医|診断薬|調剤|ドラッグ|介護|病院'),('Banks & insurance','銀行|保険'),('Other finance','証券|リース|消費者金融|その他金融|投資|金融|信販'),
('Transport','陸運|海運|空運|鉄道|運輸|運送|物流|倉庫|バス会社|航空会社|タクシー'),('Utilities','電気・ガス|電気ガス|電力会社|ガス会社|ガス事業|発電'),('Energy','石油|石炭|燃料'),
('Technology','情報・通信|情報通信|ソフトウェア|IT|システム|インターネット|半導体|電気機器|精密機器|電子|ゲーム|コンピュ|SaaS|AI|アプリ|ウェブ|クラウド'),
('Media & telecoms','放送|新聞|出版|広告|映画|通信|芸能|音楽|アニメ'),('Materials & mining','化学|鉄鋼|非鉄|金属|ガラス|土石|ゴム|繊維|パルプ|紙|鉱業|セメント|樹脂|鋳'),
('Consumer goods','食料|食品|飲料|水産|農林|化粧品|アパレル|衣料品メ|玩具|家具|菓子|酒|自動車メーカー|輸送用機器|自動車部品|製造.*(?:靴|鞄|楽器)|パン'),
('Industrials','建設|機械|工業|製作所|プラント|土木|工事|商社|卸売|造船|設備|計測|住宅メーカー'),
('Retail & services','小売|サービス|外食|飲食|スーパー|百貨店|人材|教育|ホテル|旅行|警備|専門店|通信販売|学習塾|居酒屋|コンサル|冠婚|娯楽|レストラン|派遣')]
def sector(r):
    for src,b in((r['ind'],'source'),(' '.join(r['cats']),'inferred'),(r['biz'],'inferred')):
        for s,p in SEC:
            if src and re.search(p,src): return s,b
    return 'Unknown','none'
def day(x): return re.sub(r'\s','',x)
MU={} # independent IPO list, 1990-99: used where it shows an earlier year
for l in open('work/round2/scripts/japan/ref/mufg'):
    y,*cs=l.split();MU.update({c:int(y) for c in cs})
REF={}
for f in('ipokiso2014','ipokiso2015','matsui2004','matsui2006'):
    for c in open('work/round2/scripts/japan/ref/'+f).read().split(): REF[c]=(int(f[-4:]),f)
EXTRA={'ZOZO':'minkabu','M&Aキャピタルパートナーズ':'minkabu','イントラマート':'minkabu','鉄人化ホールディングス':'minkabu','カネ美食品':'MUFG','ハウスギャバン':'MUFG','美樹工業':'MUFG','JBイレブン':'MUFG','JPMC (企業)':'MUFG','東北新社':'matsui 2000-2002','Hiクラテス':'ipokiso 2020','サイバーセキュリティクラウド':'ipokiso 2020','ウイルテック':'ipokiso 2020','AZ-COM丸和ホールディングス':'ipokiso 2014','エターナルホスピタリティグループ':'ipokiso 2014','ホットランドホールディングス':'ipokiso 2014','ベルシステム24ホールディングス':'ipokiso 2015','テラドローン':'matsui 2024'}
import os
OLD={x['wikidata_qid']:int(float(x['iy'])) for x in csv.DictReader(open('work/merged_v2.csv')) if x['country']=='Japan' and x['ipo_status']=='confirmed' and not x['fix'] and x['wikidata_qid']}
STATE='日本郵政|ゆうちょ銀行|かんぽ生命|旅客鉄道$|^日本電信電話|^NTT$|日本たばこ|^JT$|東京地下鉄|東京メトロ|^電源開発|^J-POWER'
R=[]
for r in P:
    if r['t'].endswith('一覧'): continue
    mk=[m for m in r['mk'] if MK.search(m[0]) and 'PRO' not in m[0] and not FM.search(m[0])]
    pro=[m for m in r['mk'] if 'PRO' in m[0]];fo=[m for m in r['mk'] if FM.search(m[0])]
    if not r['jp'] or (fo and not r['code'] and not mk): r['why']='foreign or foreign-listed only' ; r['x']=1
    h=min([y for y,_ in r['hist_l']],default=None);mg=[m for m in mk if m[2] and not any(day(m[3]).startswith(d) for d in MASS)]
    ma=[m for m in mk if m[2] and m not in mg];m=min([x[2] for x in mg],default=None)
    massy={x[2] for x in ma};c=min([y for y in r['cat_l'] if y not in massy or y==h],default=None)
    py={m[2] for m in pro if m[2]};mainc=[y for y in r['cat_l'] if y not in py and y not in massy] # the professional-only market does not count
    if c in py and c not in (h,m): c=min(mainc,default=None)
    if r['pro'] and not mk and not h: c=None
    v=[y for y in(h,m,c) if y];L=min(v) if v else None
    r['L']=L;r['Lev']='/'.join(n for n,y in(('history',h),('infobox',m),('category',c)) if y==L and L);r['Lagree']=sum(y==L for y in(h,m,c)) if L else 0
    codes=[m[1] for m in r['mk']]
    for c0 in codes:
        if c0 in MU and L and L-15<MU[c0]<L: L=r['L']=MU[c0];r['Lev']='MUFG Capital IPO list';r['Lagree']=1
    r['conf']=''
    if L:
        for c0 in codes:
            if c0 in REF and REF[c0][0]==L: r['conf']=REF[c0][1]
            if c0 in MU and abs(MU[c0]-L)<=1: r['conf']='MUFG Capital IPO list'
        if r['t'] in EXTRA: r['conf']=EXTRA[r['t']]
        if not r['conf'] and OLD.get(r['q'])==L: r['conf']='round 1'
        if not r['conf'] and any(str(L)+'年' in x and re.search('新規公開|新規株式公開|公募価格|公開価格|初値|IPO',x) for x in r['ipo_text']): r['conf']='ja.wikipedia text'
    r['Ltxt']=next((e for y,e in r['hist_l'] if y==L),'')
    # founding
    S=[y for y in r['setsu_y'] if y<=2026] or [];legal=min(S) if S else (min(r['cat_f']) if r['cat_f'] else None)
    ex=[y for y in r['sogyo_y']+r['box_sogyo']+r['lead_f'] if 1500<y<=(L or 2026)];f=r['first'];b=None;bb='';why=''
    if ex: b=min(ex);bb='business';why='sogyo stated'
    if f and f[0]<=(L or 2026) and (b is None or f[0]<b) and (legal is None or f[0]<=legal):
        if f[2]=='sogyo' or f[0]<(legal or 9999): b=f[0];bb='business';why='history: '+f[1][:60]
        elif b is None: b=f[0];bb='legal';why='history: '+f[1][:60]
    if b is None or (legal and legal<b): b=legal;bb='legal';why='infobox/category establishment date'
    if legal and b and L and legal>L: legal=None
    r['F'],r['Fb'],r['Fwhy'],r['legal']=b,bb,why,legal
    # exclusions
    rel=r['relist'] or any('再上場' in e for _,e in r['hist_delist']);w=''
    newest=max(S) if S else legal
    if r.get('x'): w=r['why']
    elif re.search('投資法人|投資信託',r['t']) : w='fund or REIT'
    elif not L: w='TOKYO PRO only' if pro or any('PRO' in c for c in r['cats']) else 'market reorganisation date only' if ma else 'no first-listing year found'
    elif L<=1949: w='listed by 1949 (mass reopening of the exchanges or earlier)'
    elif L==1961 and re.search('2部|二部|第二|^$',r['Ltxt']) : w='mass date: Second Sections opened Oct 1961'
    elif L==1950 and '札' in r['Ltxt']+''.join(m[0] for m in mk): w='mass date: Sapporo exchange reopened 1950'
    elif rel and h is None: w='relisting: first listing year not found'
    elif any(y==L for y,_ in r['tech']): w='holding-company or technical re-listing'
    elif not b: w=''
    elif b>L: w='founded after listing: dates conflict'
    elif b==L or (S and min(S)==L) or (S and max(S)==L and r['Lagree'] and h!=L and len(set(S))>1): w='holding-company, successor or merger re-listing (formed in listing year)'
    elif S and max(S)==L and r['bio'] and not re.search('新規|公募|IPO',r['Ltxt']): w='holding-company, successor or merger re-listing (formed in listing year)'
    elif r['bio'] and any(L-1<=y<=L for y,e in r['holdev']) and not re.search('マザーズ|グロース|JASDAQ|ジャスダック|店頭',r['Ltxt']): w='holding-company re-listing suspected'
    r['w']=w
    r['off']=any(re.search(str(L)+'年',t) or re.search('公募|公開価格|初値|新規公開|IPO',t) for t in r['ipo_text']) if L else False
    r['sec'],r['secb']=sector(r);R.append(r)
json.dump(R,open('work/tmp/jp/rows.json','w'),ensure_ascii=False)
C='id,name,name_local,country,exchange,founded_year,founded_basis,founded_source,ipo_year,ipo_status,ipo_source,group,sector,sector_basis,failed_or_delisted,grade,excluded_reason,licence_ok_to_republish,wikidata_qid,legal_year'.split(',')
W=csv.writer(open(OUT,'w',newline=''));W.writerow(C)
for r in R:
    if r.get('x'): continue
    live=any(re.search('(東証|名証|札証|福証).*上場企業',c) for c in r['cats']);w=r['w']
    n=re.sub(r' \(.*?\)$','',r['t']);u='ja.wikipedia: '+r['t']
    W.writerow([ 'japan-'+(r['q'] or r['t']),r['en'] or n,n,'Japan','; '.join(dict.fromkeys(m[0] for m in r['mk']))[:80],r['F'] or '',r['Fb'] or 'unclear',f"{u} ({r['Fwhy']})",r['L'] or '','not_ipo' if w else 'confirmed' if r['conf'] else 'listing_only',f"{u} ({r['Lev']}){' '+r['Ltxt'][:60] if r['Ltxt'] else ''}{' | IPO check: '+r['conf'] if r['conf'] else ''}",'state' if re.search(STATE,n) else 'normal',r['sec'],r['secb'],'no' if live else 'unknown','A' if r['conf'] and r['Lagree']>1 else 'B' if r['Lagree']>1 or r['conf'] else 'C',w,'yes',r['q'] or '',r['legal'] or ''])
if __name__=='__main__':
    U=[r for r in R if not r['w'] and r['F']];print(len(R),'usable',len(U));print(collections.Counter(r['w'] for r in R).most_common())
    import sys
    RT=dict(zip(range(1997,2026),[42,86,106,203,169,124,121,175,158,188,121,49,19,22,36,46,54,77,92,83,90,90,86,93,125,91,96,86,65]))
    for y in range(2026,1949,-1):
        a=[r for r in U if r['L']==y];
        if a: print(y,len(a),RT.get(y,''),'biz',st.median(r['L']-r['F'] for r in a),'legal',st.median([r['L']-r['legal'] for r in a if r['legal']] or [0]))
    for a,b in((2001,2025),(2001,2012),(2013,2025),(1997,2000),(1989,1996),(1980,1988),(1962,1979)):
        z=[r for r in U if a<=r['L']<=b]
        if z:print(a,b,len(z),'of',sum(RT.get(y,0) for y in range(a,b+1)),'biz',st.median(r['L']-r['F'] for r in z),'legal',st.median(r['L']-r['legal'] for r in z if r['legal']))
