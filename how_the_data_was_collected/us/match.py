import re,unicodedata,pandas as pd,numpy as np
AB={'intl':'international','int':'international','hldgs':'','hldg':'','holdings':'','holding':'','tech':'technology','technologies':'technology','techs':'technology','finl':'financial','fin':'financial','svcs':'services','svc':'services','serv':'services','service':'services','sys':'systems','system':'systems','pharm':'pharmaceuticals','pharma':'pharmaceuticals','pharmaceutical':'pharmaceuticals','pharmaceuticals':'pharmaceuticals','natl':'national','amer':'american','mfg':'manufacturing','grp':'','group':'','comm':'communications','commun':'communications','communication':'communications','ind':'industries','inds':'industries','industry':'industries','labs':'laboratories','lab':'laboratories','therap':'therapeutics','prods':'products','res':'resources','resource':'resources','ent':'entertainment','inst':'institute','assoc':'associates','mgmt':'management','med':'medical','univ':'universal','elec':'electric','ins':'insurance','ctrs':'centers','center':'centers','dev':'development','info':'information','mtg':'mortgage','bancshare':'bancshares','ptnrs':'partners','prtnrs':'partners','sciences':'science','solutions':'solution','&':'','and':'','the':'','of':'','de':''}
SUF={'inc','incorporated','corp','corporation','co','company','cos','companies','ltd','limited','plc','sa','nv','ag','spa','se','ab','as','asa','oyj','llc','lp','l','p','trust','cl','a','class','new','de','com','cayman','usa','us','u','s','bv','n','v','sab','cv','ads','adr','ordinary','shares','common','stock'}
def norm(s):
    if not isinstance(s,str): return ''
    s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    s=re.sub(r"\(.*?\)|/.*$",' ',s); s=s.replace("'",'').replace('.com',' ')
    s=re.sub(r'\b((?:[a-z]\.){2,})',lambda m:m.group(1).replace('.',''),s)
    t=[AB.get(x,x) for x in re.sub(r'[^a-z0-9&]+',' ',s).split()]
    t=[x for x in t if x]
    u=[x for x in t if x not in SUF]
    return ' '.join(u or t)
COMMON=set()
def compat(a,b,strict=False):
    """same-company test for two normalised names that already share a strong key (ticker/CUSIP)"""
    if not a or not b: return False
    if a==b: return True
    A,B=a.split(),b.split()
    if strict: return len(A)>1 and len(B)>1 and A[0]==B[0] and (A[1][:4]==B[1][:4])
    if A[0]==B[0] and ((len(A[0])>=5 and A[0] not in COMMON) or (len(A)>1 and len(B)>1 and A[1][:4]==B[1][:4])): return True
    x,y=a.replace(' ',''),b.replace(' ','')
    return min(len(x),len(y))>=5 and a not in COMMON and b not in COMMON and (x.startswith(y) or y.startswith(x))
