# draws the frozen random sample once: 85 per IPO decade, seed 20261223, mainland exchanges, proven IPOs
import pandas as pd,os
B='work/';o=B+'round2/scripts/china/sample_frozen.csv'
u=pd.read_csv(B+'merged_v2.csv',dtype=str,keep_default_na=False)
u=u[(u.country=='China')&(u.fix=='')&u.exchange.isin(['Shanghai','Shenzhen','Beijing'])&(u.ipo_status=='confirmed')].copy()
u['dec']=u.ipo_year.str[:3]+'0'
print(len(u),u.dec.value_counts().to_dict())
assert not os.path.exists(o)
s=pd.concat([g.sample(85,random_state=20261223) for _,g in u.groupby('dec')])
s[['id','dec','name','name_local','exchange','founded_year','founded_basis','founded_source','ipo_year','group','wikidata_qid','sector','grade']].to_csv(o,index=False)
