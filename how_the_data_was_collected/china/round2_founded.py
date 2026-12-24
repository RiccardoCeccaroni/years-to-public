"""Extract founding year from FinanceDatabase company summaries. Returns (year, basis, sentence) or None."""
import re
VB=r'\b(founded|incorporated|established|set up|began operations|commenced operations|commenced business|started operations|began trading|created|formed|dates back|origins)\b'
HEAD=re.compile(r'\b(company|bank|group|limited|ltd|tbk|berhad|bhd|pcl|corporation|corp|inc|plc|trust|firm|organi[sz]ation|enterprise|business|entity|it|insurer|holdings?|lender|developer|producer|manufacturer|provider|retailer)\b',re.I)
BAD=re.compile(r'\b(subsidiar|division|plant|joint venture|fund|programme?|office|branch|brand|factory|formerly established|partnership with|acquired|reverse|segment|mill|hospital was|school)\w*',re.I)
def sents(s):
    s=re.sub(r'\b(Tbk|Ltd|Inc|Corp|Co|Pte|Pty|Bhd|Pvt|No|St|Dr|Mr|plc|S\.A|N\.V)\.',r'\1',s)
    return re.split(r'(?<=[.;])\s+(?=[A-Z0-9])',s)
def founded(s,name=''):
    if not s:return None
    toks=[t for t in re.findall(r'[A-Za-z]{3,}',name.lower()) if t not in('ltd','limited','the','public','company','tbk','plc','inc','group')]
    c=[]
    for t in sents(s):
        for m in re.finditer(VB,t,re.I):
            pre=t[:m.start()];post=t[m.end():m.end()+110]
            y=re.search(r'\b(?:in|on|since|to|by)\b[^;]{0,60}?\b(1[6-9]\d\d|20[0-2]\d)\b|^\s*,?\s*(1[6-9]\d\d|20[0-2]\d)\b',post)
            if not y: continue
            yr=int(y.group(1) or y.group(2))
            mid=post[:y.end()]
            if re.search(r'\b(listed|listing|acquired|renamed|changed its|public|ipo)\b',mid,re.I): continue
            lead=pre.strip()
            ok= lead=='' or (len(lead)<160 and (HEAD.search(lead) or any(k in lead.lower() for k in toks[:2])))
            if not ok or (BAD.search(lead) and not lead=='' and not any(k in lead.lower() for k in toks[:2])): continue
            if re.search(r'\bas a (wholly|subsidiary)|its (?!origins)',lead[-40:],re.I): continue
            v=m.group(1).lower()
            c.append((yr,'legal' if v=='incorporated' else 'business',t.strip()[:300]))
    if not c:return None
    b=[x for x in c if x[1]=='business'] or c
    return min(b,key=lambda x:x[0])
