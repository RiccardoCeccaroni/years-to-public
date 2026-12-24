import pandas as pd,sys,re
sys.path.insert(0,'work/scripts/asia-pacific')
from founded import founded
f=pd.read_csv('work/tmp/china/fd/equities.bz2',dtype=str,low_memory=False)
f=f[f.symbol.fillna('').str.match(r'^\d{6}\.(SS|SZ|BJ)$')&f.summary.notna()].copy()
f['id']='CN-'+f.symbol.str[:6];f=f.drop_duplicates('id')
r=[founded(s,str(n)) for s,n in zip(f.summary,f.name)]
for i,k in enumerate(('y','b','q')): f['fd_'+k]=[x[i] if x else '' for x in r]
f[['id','name','fd_y','fd_b','fd_q','summary']].to_csv('work/tmp/china/fd.csv',index=False)
print(len(f),(f.fd_y!='').sum(),f.fd_b.value_counts().to_dict())
s=pd.read_csv('sample_frozen.csv',dtype=str,keep_default_na=False).merge(f[['id','fd_y','fd_b','fd_q']],on='id',how='left')
print(s.groupby('dec').agg(fd=('fd_y',lambda x:(x.fillna('')!='').sum()),qid=('wikidata_qid',lambda x:(x!='').sum())))
print(s.sample(12,random_state=1)[['name','founded_year','ipo_year','fd_y','fd_q']].to_string())
