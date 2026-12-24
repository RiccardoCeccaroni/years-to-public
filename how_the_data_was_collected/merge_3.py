import pandas as pd
B="work/";R=B+"round2/"
u=pd.read_csv(B+"merged_v2.csv",low_memory=False);u=u[u.fix.isna()]
F={}
for f in("japan","china","europe","brazil-korea-taiwan"):
    d=pd.read_csv(R+f+".csv",low_memory=False);d["region"]="r2-"+f
    d["fy"]=pd.to_numeric(d.founded_year,errors="coerce");d["iy"]=pd.to_numeric(d.ipo_year,errors="coerce");d["age"]=d.iy-d.fy
    ex=d.excluded_reason.fillna("").astype(str).str.strip()!="";F[f]=d;print(f,len(d),d.country.value_counts().head(8).to_dict(),d.ipo_status.value_counts().to_dict(),"extra",[c for c in d.columns if c not in u.columns])
    d["use"]=~ex&(d.ipo_status!="not_ipo")&d.age.ge(0)
rit=u.region.isin(["us","us_pre1975"])
E=["United Kingdom","Germany","France","Switzerland","Netherlands","Italy","Sweden"]
rep={"Japan":"japan","China":"china","Brazil":"brazil-korea-taiwan"};rep.update({e:"europe" for e in E})
drop=pd.Series(False,index=u.index)
for k in rep:
    keep_us=rit|u.region.eq("greater-china")&(k=="Japan")
    drop|=(u.country==k)&(~keep_us if k not in E+["China"] else True)
# Korea and Taiwan: only replace same-name rows
new=pd.concat([d[d.use] for d in F.values()]);new=new[~new.country.isin(["United States"])]
kt=new.country.isin(["South Korea","Taiwan"])
o=u[~drop];key=lambda s:s.fillna("").str.lower().str.replace(r"[^\w]","",regex=True).str.replace(r"(inc|corp|corporation|co|ltd|limited|holdings|sa|kk)$","",regex=True)
a=pd.concat([new,o]);a["kk"]=key(a.name);a["pp"]=(~a.region.str.startswith("r2")).astype(int)
a=a.sort_values("pp");q=a.wikidata_qid.notna()&a.wikidata_qid.duplicated();a=a[~q];q=(a.kk.str.len()>4)&a.duplicated(["kk","country"]);a=a[~q]
a.to_csv(B+"merged_v3.csv",index=False);print("v3",len(a))
s=a[a.iy.between(2001,2026)]
f=lambda s:s.agg(["size","median"])
t=pd.DataFrame({"all_n":s.groupby("country").size(),"all_med":s.groupby("country").age.median(),"proven_n":s[s.ipo_status=="confirmed"].groupby("country").size(),"proven_med":s[s.ipo_status=="confirmed"].groupby("country").age.median(),"p25":s[s.ipo_status=="confirmed"].groupby("country").age.quantile(.25),"p75":s[s.ipo_status=="confirmed"].groupby("country").age.quantile(.75)})
print(t.sort_values("proven_n",ascending=False).head(16))
for k,l in(("Japan",None),("China",None),("Brazil",None),("Germany",None),("United Kingdom",None),("United States",None)):
    x=a[(a.country==k)&((a.ipo_status=="confirmed")|(k=="Japan"))];print(k,x.groupby(pd.cut(x.iy,[1974,1989,2000,2009,2019,2026])).age.agg(["size","median"]).T.to_string())
import os
g=[];
for k in("Japan","China","Brazil"):
    x=a[(a.country==k)&a.region.str.startswith("r2")&a.iy.between(2001,2026)&((a.ipo_status=="confirmed")|(k=="Japan"))];g.append(x.sample(25,random_state=2024))
g=pd.concat(g).assign(row=range(1,76));g[["row","name","name_local","country"]].to_csv(B+"blind/jp-cn-br_questions.csv",index=False);g[["row","name","country","fy","iy","founded_basis"]].to_csv("work/tmp/dl/key_jp-cn-br.csv",index=False)
