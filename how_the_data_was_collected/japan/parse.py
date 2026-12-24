# ja.wikipedia wikitext -> founding and first-listing years with evidence. python3 -I parse.py
import json,re,html,collections
D='work/tmp/jp/dl/'
ERA={'明治':1867,'大正':1911,'昭和':1925,'平成':1988,'令和':2018}
Y=re.compile(r'(?<![\d,.])(1[5-9]\d\d|20[0-2]\d)\s*年(?!代|度|\d*月期|ぶり|間|史)')
def wa(t): # era-only years -> western
    def f(m):
        n=1 if m[2]=='元' else int(m[2]); return f'{ERA[m[1]]+n}年'
    t=re.sub(r'[（(]\s*(明治|大正|昭和|平成|令和)\s*(元|\d+)年[^）)]{0,8}[）)]','',t)
    if not Y.search(t): t=re.sub(r'(明治|大正|昭和|平成|令和)\s*(元|\d+)年',f,t)
    return t
def clean(w):
    w=re.sub(r'<!--.*?-->','',w,flags=re.S);w=re.sub(r'<ref[^>]*?/>','',w);w=re.sub(r'<ref.*?</ref>','',w,flags=re.S|re.I)
    w=re.sub(r'\[\[(?:ファイル|File|画像|Image):[^\n]*?\]\]','',w)
    w=re.sub(r'\[\[(?:[^\]|\n]*\|)?([^\]\n]*)\]\]',r'\1',w);w=re.sub(r"'''?",'',w)
    w=re.sub(r'\{\{(?:R|Refnest|Sfn|efn|要出典)[^{}]*\}\}','',w,flags=re.I)
    w=re.sub(r'\{\{和暦\|\s*(\d{4})[^{}]*\}\}',r'\1年',w)
    w=re.sub(r'\{\{(?:start date(?: and age)?|開始日)\|(?:\w+=\w+\|)?(\d{4})[^{}]*\}\}',r'\1年',w,flags=re.I)
    w=re.sub(r'\{\{(?:by|年)\|(\d{4})\}\}',r'\1年',w,flags=re.I)
    return html.unescape(w)
def field(w,names):
    m=re.search(r'\n\s*\|\s*(?:'+names+r')\s*=[ \t]*(.*?)(?=\n\s*\||\n\s*\}\}|\Z)',w,re.S)
    return m[1].strip() if m else ''
OTH=r'子会社|親会社|関連会社|グループ会社|傘下|関係会社|持分法|投資先'
FORE='NYSE|NASDAQ|ナスダック|LSE|ロンドン|香港|HKEX|SGX|ニューヨーク|フランクフルト|ユーロネクスト|台湾|KRX|KOSDAQ|上海|深'
def events(w):
    out=[];cy=None;stack={};sec='';inh=False
    for l in w.split('\n'):
        h=re.match(r'\s*(=+)\s*(.*?)\s*=+\s*$',l)
        if h:
            sec=h[2];m=Y.match(wa(sec));cy=int(m[1]) if m else None;continue
        if re.search(r'関連会社|グループ|子会社|関係会社|商品|製品|テレビ|番組|事件|不祥事|不正|スポーツ|脚注|外部',sec) and not re.search('沿革|歴史|歩み',sec): continue
        l2=wa(re.sub(r'<br\s*/?>',' ',l)).strip()
        if len(l2)>600 or re.match(r'\|\s*[^|=]{1,20}=',l2) or not re.match(r'[*:;|!#\-]|\(?\d|（?\d',l2): continue
        b=re.sub(r'^[*:;|!#\s]+','',l2);m=Y.match(b) or (Y.search(b[:14]))
        if m: cy=int(m[1])
        elif not re.match(r'\D{0,3}\d{1,2}月|\D{0,3}同',b) and not re.match(r'[*:;#]{2,}|[|:]',l2): cy=None
        ms=list(Y.finditer(b)) # one clause per year mentioned, so a listing is tied to the nearest year before it
        if cy and (not ms or ms[0].start()>14): out.append((cy,b[:ms[0].start() if ms else None][:300],sec))
        for i,m in enumerate(ms): out.append((int(m[1]),re.sub(r'^[^-–—:：。、]{0,14}?(?:\d+月(?:\d+日)?)','',b[m.end():ms[i+1].start() if i+1<len(ms) else None])[:300],sec))
    return out
NOLIST=re.compile(r'予定|延期|時価総額|上海|に上場した東|取り?消し|ぶり|公開買付|TOB|承認|グリーンシート|未上場|非上場|上場(?:会社|規則|市場|基準|維持|契約|している|していた|来|後|前|時)|登録(?:を)?取り?消|韓国|KOSDAQ|香港|ナスダック・?ジャパンの|目標|を目指|に向け|上場(?:を)?廃止(?!基準)|指定替|市場変更|鞍替|市場第?[一1]部(?:銘柄)?(?:に|へ|銘柄に)?(?:指定|変更|昇格)|上場(?:を)?(?:中止|延期|申請|取り?消|目指|計画|予定|準備)|再上場|管理銘柄|社債|投資法人|上場企業(?!と|に)|市場再編|移行|市場統合|経営統合に伴|テクニカル')
LIST=re.compile(r'上場|店頭(?:市場|売買|登録|公開|銘柄|株式)|株式(?:を)?(?:店頭)?(?:公開|登録)|ジャスダック.{0,12}(?:登録|公開)|日本証券業協会.{0,20}登録|JASDAQ.{0,10}(?:登録|公開)')
F1=re.compile(r'創業|創立|開業|開店|発足|発祥|個人(?:商店|経営|事業|企業)|の?商号で|として(?:独立)?開|商店を|製作所を開|工場を開|事業を(?:開始|始め|興)|営業を?開始|販売を(?:開始|始)|製造を(?:開始|始)|始まり|始める|はじめ')
F2=re.compile(r'設立|創設|会社を興|起業')
def rec(o):
    w0=o['w'] or '';w=clean(w0);t=o['t'];cat=re.findall(r'\[\[Category:\s*([^\]|]+)',w0)
    r={'t':t,'q':o['q'],'cats':cat}
    r['cat_l']=sorted({int(m[1]) for c in cat if (m:=re.match(r'(\d{4})年上場の企業',c))})
    r['cat_f']=sorted({int(m[1]) for c in cat if (m:=re.match(r'(\d{4})年設立の',c))})
    r['relist']='再上場した企業' in cat
    mk=[]
    for m in re.finditer(r'\{\{\s*上場情報\s*\|(.*?)\}\}',re.sub(r'<ref.*?</ref>|<!--.*?-->','',w0,flags=re.S),re.S):
        p=[x.strip() for x in m[1].split('|')]
        y=re.search(r'(1[89]\d\d|20[0-2]\d)',wa(p[2])) if len(p)>2 else None
        mk.append((re.sub(r'\[\[(?:[^\]|]*\|)?|\]\]','',p[0]),p[1] if len(p)>1 else '',int(y[1]) if y else None,wa(p[2])[:24] if len(p)>2 else ''))
    r['mk']=mk;r['code']=next((m[1] for m in mk if re.match(r'\d{3}[\dA-Z]$',m[1])),'')
    s=wa(re.sub(r'<br\s*/?>|\n',' ',field(w,'設立(?:年月日|年|日)?|foundation|founded|設立日')));u=wa(re.sub(r'<br\s*/?>|\n',' ',field(w,'創業(?:年|日)?|創立(?:年|日)?')))
    r['setsu']=s[:160];r['sogyo']=u[:160]
    ys=lambda x:[int(v) for v in Y.findall(x)]
    r['setsu_y']=ys(s);r['sogyo_y']=ys(u)
    # founding note inside the infobox
    r['box_sogyo']=[int(m[1]) for m in re.finditer(r'(?:創業|創立|開業)[^\d]{0,12}(\d{4})年|(\d{4})年[^）)]{0,22}(?:創業|創立|開業)',s) if m[1]]+[int(m[2]) for m in re.finditer(r'(?:創業|創立|開業)[^\d]{0,12}(\d{4})年|(\d{4})年[^）)\d]{0,22}(?:創業|創立|開業)',s) if m[2]]
    n=field(w,'特記事項|備考|note[s]?');n=wa(n)
    r['box_sogyo']+=[int(a) for a in re.findall(r'(?:創業|創立)[はが：:年日月（(\s]{0,6}(\d{4})年',n)]
    ev=events(w)
    LS=[(y,e) for y,e,_ in ev if LIST.search(e) and not re.search(OTH,e) and not re.search('PRO',e)]
    r['hist_l']=[(y,e[:140]) for y,e in LS if not NOLIST.search(e)]
    r['tech']=[(y,e[:140]) for y,e in LS if re.search('テクニカル',e)]
    r['hist_delist']=[(y,e[:140]) for y,e in LS if re.search('上場(?:を)?廃止|再上場',e)]
    H=[(y,e[:160]) for y,e,sec in ev if re.search('沿革|歴史|歩み|年表|略歴|概要|概略|経緯|History',sec)] or [(y,e[:160]) for y,e,_ in ev]
    r['h0']=H[:3];first=None
    for i,(y,e) in enumerate(H[:4]):
        if (F1.search(e) or F2.search(e)) and not re.search(OTH+'|公社民営化',e): first=(y,e,'sogyo' if F1.search(e) else 'setsu',i);break
    r['first']=first
    lead=wa(re.sub(r'\{\{.*?\}\}','',w.split('\n==')[0],flags=re.S))
    r['lead_f']=[int(a or b) for a,b in re.findall(r'(\d{4})年[^。\d]{0,25}(?:創業|創立|開業)|(?:創業|創立)[^。\d]{0,8}(\d{4})年',lead)]
    r['ipo_text']=[x.strip()[:200] for x in re.split(r'[。\n]',w) if re.search(r'新規公開|新規株式公開|公募価格|公開価格|IPO|株式公開|売り?出し価格|初値',x)][:3]
    r['pro']=bool(re.search(r'PRO Market|東証PRO|東証ＰＲＯ|PRO上場|プロマーケット',w0))
    r['bio']=bool(re.search('持株会社|ホールディングス|HD',t) or re.search(r'純粋持株会社|持株会社',lead[:600]))
    r['holdev']=[(y,e[:140]) for y,e,_ in ev if re.search(r'株式移転|共同(?:株式)?移転|持株会社(?:体制|制)?',e)][:4]
    r['foreign']=bool(re.search(FORE,' '.join(m[0] for m in mk))) and not r['code']
    r['jp']=bool(re.search(r'国籍\s*=\s*\{\{\s*(?:JPN|日本|Flagicon\|JPN|flag\|(?:JPN|日本))',w0)) or any(c.endswith('年設立の日本企業') or c.startswith('日本の') for c in cat)
    ind=field(w,'業種|industry');r['ind']=re.sub(r'\s+',' ',ind)[:80];r['biz']=re.sub(r'\s+',' ',field(w,'事業内容|products'))[:160]
    m=re.search(r'\{\{\s*en(?:-short)?\s*\||英文社名\s*=\s*([^\n]+)',w0);r['en']=re.sub(r'<[^>]+>|\{\{.*?\||\}\}|\'','',m[1] or '')[:80].strip() if m and m[1] else ''
    return r
if __name__=='__main__':
    S={}
    for l in open(D+'jawiki.jsonl'):
        o=json.loads(l)
        if o['w']: S[o['t']]=o
    R=[rec(o) for o in S.values()]
    json.dump(R,open(D+'parsed.json','w'),ensure_ascii=False);print(len(R))
    c=collections.Counter()
    for r in R: c['jp']+=r['jp'];c['hist_l']+=bool(r['hist_l']);c['mk']+=any(m[2] for m in r['mk']);c['first']+=bool(r['first']);c['sogyo']+=bool(r['sogyo_y'] or r['box_sogyo']);c['setsu']+=bool(r['setsu_y']);c['ipo_text']+=bool(r['ipo_text'])
    print(c)
