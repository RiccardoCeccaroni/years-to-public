"""Validate Wikipedia pages against Ritter rows; pull sector, founding year and passages about an earlier listing."""
import sys,os,json,re;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import pandas as pd,sectors as S
W='work/tmp/us/work/';d=pd.read_pickle(W+'d.pkl')
P=json.load(open(W+'pages.json'));T=json.load(open(W+'titles.json'));P2=json.load(open(W+'pages2.json'));c=pd.read_pickle(W+'cand.pkl').c
def clean(s):
    s=re.sub(r'<!--.*?-->|<ref[^>/]*/>|<ref.*?</ref>|\{\{cite.*?\}\}',' ',s,flags=re.S);s=re.sub(r'\[\[(?:[^|\]]*\|)?([^\]]*)\]\]',r'\1',s);return re.sub(r"'''?|&nbsp;",' ',s)
RX=re.compile(r"(?:went|go|going|gone|goes|taken|became|become|returned to) (?:a )?public|public (?:company|corporation|offering|trading)|\bIPO\b|publicly[- ](?:traded|held|listed|owned)|\b(?:was|were|been|became|company|shares|stock) (?:first )?listed on|began trading|floated|(?:taken?|took|going|went|go)\b[^.]{0,30} private|leveraged buy|re-?listed",re.I)
R=[]
for i,r in d.iterrows():
    t=s=None;v=''
    if isinstance(r.wd,str) and P.get(T.get(r.wd,''),''): t=T[r.wd];s=P[t];v='wikidata link'
    elif i in c.index and P2.get(c[i],['',''])[1]: t,s=P2[c[i]];v='title'
    if not s: continue
    raw=s;s=clean(s)
    if re.search(r'may refer to|\{\{disambig',s[:3000]+s[-1500:],re.I): continue
    m=re.search(r'\|\s*(?:foundation|founded|foundation_date|founding_date)\s*=\s*([^\n]*)',s);ys=[int(x) for x in re.findall(r'\b(1[678]\d\d|19\d\d|20[0-2]\d)\b',m[1])] if m else []
    if not ys:
        m=re.search(r'\b(?:founded|established|started|formed|began)\b[^.\n]{0,80}?\b(1[678]\d\d|19\d\d|20[0-2]\d)\b',s);ys=[int(m[1])] if m else []
    fy=min(ys) if ys else None
    comp=bool(re.search(r'infobox (company|bank|airline|retail|restaurant|brand|broadcast|dot-com|shopping|brewery|record|publisher|casino)',s,re.I)) or bool(re.search(r'\b(company|corporation|manufacturer|retailer|chain|bank|airline|firm)\b',s[:1500],re.I))
    if v=='title':
        near=fy and r.founded==r.founded and abs(fy-r.founded)<=3
        ipo=re.search(r'(public|IPO|listed)[^.\n]{0,80}\b%d\b|\b%d\b[^.\n]{0,80}(public|IPO|listed)'%(r.y,r.y),s) or (len(r.tk)>1 and re.search(r'\|%s\}|: ?%s\b'%(re.escape(r.tk),re.escape(r.tk)),s))
        fyr=r.founded==r.founded and re.search(r'\b%d\b'%int(r.founded),s[:8000]) and r.founded not in(1900,1901)
        if not comp or not(near or ipo or fyr) or (fy and fy>r.y): continue
    ind=re.search(r'\|\s*industry\s*=\s*([^\n]*(?:\n\*[^\n]*)*)',s); sd=re.search(r'\{\{short description\|([^}|]*)',raw,re.I)
    b=s.find('\n==');lead=re.sub(r'\{\{.*?\}\}','',s[max(0,s.find(' is a')-200):][:500],flags=re.S)
    sec=None
    for x in [sd and sd[1],ind and ind[1]]:
        if x: sec=sec or S.text(x)
    ev=[]
    for q in re.split(r'(?<=[.\n])\s+',re.split(r'\n(?:\[\[)?Category:',s)[0]):
        if RX.search(q) and not q.lstrip().startswith('|') and len(q)<900:
            z=[int(x) for x in re.findall(r'\b(1[89]\d\d|20[0-2]\d)\b',q)]
            if z and min(z)<r.y-1: ev.append(q.strip()[:240])
    dc=[int(x) for x in re.findall(r'Category:(\d{4})s initial public',raw)]+[int(x)//10*10 for x in re.findall(r'Category:(\d{4}) initial public',raw)]
    R.append((i,t,v,fy,sec,bool(re.search(r'\b(public offering|IPO|went public)\b',s) and re.search(r'\b%d\b'%r.y,s)),dc,ev[:5]))
w=pd.DataFrame(R,columns=['i','title','via','fy','sec','ipo_ok','dec','ev']).set_index('i');w.to_pickle(W+'wiki.pkl')
k=w.join(d[['name','y','founded','ex','age']]);k=k[k.ex=='']
print(len(k),k.via.value_counts().to_dict(),'sector',k.sec.notna().sum())
if len(sys.argv)>1:
    for i,r in k.iterrows():
        early=[x for x in r.dec if x+9<r.y-1]
        if r.ev or early: print(i,r['name'],r.y,r.founded,'|',r.title,early,'=>',' ## '.join(e[:190] for e in r.ev[:4]).replace('\n',' '))
