import pandas as pd
B="work/";u=pd.read_csv(B+"merged.csv",low_memory=False)
n=len(u)
bad={"Royal Doulton":"spin-off 1993","Imperial Brands":"spin-off 1996","Haleon":"spin-off 2022","Wickes":"spin-off 2021","Daimler Truck":"spin-off 2021","Lotto24":"spin-off 2012","Burlington Industries Equity":"re-listing","Houston Wire & Cable Co":"re-listing","Mesa Air Group Inc":"re-listing","KWS Saat":"earlier listing","Veganz":"ipo year unclear"}
u["fix"]=u.name.map(bad)
t=u.ipo_source.fillna("").str.lower().str.contains(r"demerg|spun off|spun-off|spin-off from|direct listing",regex=True)&(u.ipo_status=="confirmed")
print("source text mentions demerger etc:",u[t].groupby("country").size().to_dict());print(u[t][["name","country","iy","ipo_source"]].head(12).to_string())
u.loc[t&u.fix.isna(),"fix"]="source sentence mentions spin-off or demerger, IPO not certain"
u.to_csv(B+"merged_v2.csv",index=False);u=u[u.fix.isna()];c=u[(u.ipo_status=="confirmed")&u.iy.between(1975,2026)]
print("removed",n-len(u),"confirmed since 1975",len(c),"all confirmed",(u.ipo_status=="confirmed").sum())
A=c[c.country=="United States"]
q=lambda s:s.quantile(.25);h=lambda s:s.quantile(.75)
f=dict(n=("age","size"),p25=("age",q),med=("age","median"),p75=("age",h),mean=("age","mean"),le5=("age",lambda s:(s<=5).mean()),ge30=("age",lambda s:(s>=30).mean()))
bins=[1974,1982,1989,1998,2000,2009,2019,2026];print(A.groupby(pd.cut(A.iy,bins)).agg(**f).round(2))
print(A.groupby("iy").age.agg(["size","median"]).T.to_string())
S=A[A.iy>=1983];x=S.groupby(["sector",pd.cut(S.iy,[1982,1998,2009,2026])]).age.agg(["size","median"]).unstack();print(x.to_string())
print(S.groupby("sector").agg(**f).sort_values("med").round(2))
nb=S[~S.sector.isin(["Banks & insurance","Other finance"])];print("no finance",nb.groupby(pd.cut(nb.iy,bins)).age.median().to_dict())
hc=S[S.sector!="Healthcare"];print("no healthcare",hc.groupby(pd.cut(hc.iy,bins)).age.median().to_dict())
print("founding decade",S.groupby((S.fy//10)*10).age.agg(["size","median"]).tail(9))
C=c[c.country=="China"];print("China",C.groupby(pd.cut(C.iy,[1989,1999,2009,2019,2026])).agg(**f).round(2));print(C.groupby("founded_basis").agg(**f).round(2))
print(c[c.iy>=2000].groupby("country").agg(**f).query("n>=60").round(2))
A.sort_values("age").tail(5)[["name","fy","iy"]].pipe(print)
