import pandas as pd,re,glob,sys
B="work/";R=B+"regions/"
L=[]
for f in["us","us_pre1975","europe","japan-korea","greater-china","asia-pacific","rest-and-history","history"]:
    d=pd.read_csv(R+f+".csv",dtype=str);d["region"]=f;L.append(d);print(f,len(d),[c for c in d.columns if c not in L[0].columns][:6])
a=pd.concat(L,ignore_index=True)
a["fy"]=pd.to_numeric(a.founded_year,errors="coerce");a["iy"]=pd.to_numeric(a.ipo_year,errors="coerce");a["age"]=a.iy-a.fy
ex=a.excluded_reason.fillna("").str.strip()!="";a["use"]=~ex&(a.ipo_status!="not_ipo")&a.age.ge(0)
print("usable raw",a.use.sum())
N=r"\b(inc|incorporated|corp|corporation|co|company|ltd|limited|plc|ag|sa|spa|nv|ab|asa|oyj|holdings?|group|the|se|kk|tbk|pt|pcl|public|and|international)\b"
a["nn"]=a.name.fillna("").str.lower().str.replace(r"[^\w ]"," ",regex=True).str.replace(N," ",regex=True).str.replace(r"\s+"," ",regex=True).str.strip()
u=a[a.use].copy();u["pr"]=u.ipo_status.map({"confirmed":0,"listing_only":1}).fillna(2)*10+u.grade.map({"A":0,"B":1,"C":2}).fillna(3)
# same company = same qid, or same normalised name with IPO year within 1
u=u.sort_values(["pr","iy"]);q=u.wikidata_qid.notna()&u.wikidata_qid.duplicated();print("dup qid",q.sum());u=u[~q]
drop=[];seen={}
for i,n,y in zip(u.index,u.nn,u.iy):
    if len(n)<4: continue
    if any(abs(y-z)<=1 for z in seen.get(n,[])): drop.append(i)
    else: seen.setdefault(n,[]).append(y)
print("dup name",len(drop));u=u.drop(drop)
lat=u[u.nn.str.len()>=6].groupby(["nn","country"]).iy.agg(["size","min"]);print("same name and country, different IPO year (possible re-IPO)",(lat["size"]>1).sum())
print("merged",len(u),"confirmed",(u.ipo_status=="confirmed").sum())
u.to_csv(B+"merged.csv",index=False)
c=u[u.ipo_status=="confirmed"]
g=c.groupby("country").agg(ipos=("age","size"),business=("founded_basis",lambda s:(s=="business").sum()),legal=("founded_basis",lambda s:(s=="legal").sum()),med=("age","median"),mean=("age","mean"),first=("iy","min"),same=("age",lambda s:(s==0).mean()))
g["med_since2000"]=c[c.iy>=2000].groupby("country").age.median();g["n2000"]=c[c.iy>=2000].groupby("country").size()
g["any_listing"]=u.groupby("country").size();print(g.sort_values("ipos",ascending=False).head(28).round(2).to_string())
print(c.region.value_counts())
