# run after build.py: mainland firms whose first listing was in Hong Kong. The self-check sample was drawn before this step.
import pandas as pd
O='work/'
D=pd.read_csv(O+'regions/greater-china.csv',dtype=str,keep_default_na=False)
b=pd.read_csv(O+'base/wikidata_listed.csv',dtype=str).fillna('').set_index('qid')
hk=D[D.id.str.startswith('HK-')&(D.wikidata_qid!='')].groupby('wikidata_qid').ipo_year.min().to_dict()
n=0
for i,r in D[D.id.str.startswith('CN-')&(D.wikidata_qid!='')&(D.ipo_status!='not_ipo')].iterrows():
    e=[int(hk[r.wikidata_qid])] if r.wikidata_qid in hk else []
    f=b.first_listed.get(r.wikidata_qid,'')
    if f and 'Hong Kong' in b.exchanges[r.wikidata_qid]: e.append(int(f[:4]))
    if e and min(e)<int(r.ipo_year):
        n+=1;D.at[i,'ipo_status']='not_ipo';D.at[i,'excluded_reason']=f'first listed in Hong Kong in {min(e)}; the mainland listing is a later one';print(r.id,r['name'],r.ipo_year,min(e))
D.loc[D.id=='TW-2038','wikidata_qid']=''
print(n);D.to_csv(O+'regions/greater-china.csv',index=False)
u=D[(D.founded_year!='')&(D.ipo_status!='not_ipo')].copy();u['a']=u.ipo_year.astype(int)-u.founded_year.astype(int)
print(u.groupby('country').agg(n=('a','size'),med=('a','median'),conf=('ipo_status',lambda s:(s=='confirmed').sum())));print(len(D),len(u),u.group.value_counts().to_dict())
c=u[u.country=='China'];k=c.founded_source.str.extract(r'CLASS=(\w+)')[0].fillna(c.founded_basis);print(c.groupby(k).a.agg(['size','median']))
s=pd.read_csv(O+'checks/greater-china_selfcheck.csv',dtype=str);print(len(set(s.id)-set(u.id)))
