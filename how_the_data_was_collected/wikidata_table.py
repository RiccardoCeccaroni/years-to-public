import pandas as pd,re,sys
W="work/tmp/dl/w/";r=lambda n:pd.read_csv(W+n+".csv",dtype=str).apply(lambda s:s.str.replace("http://www.wikidata.org/entity/","",regex=False))
lab={}
for n in("indl","xl","kl"):
    d=r(n);lab.update(zip(d.i,d.l))
j=lambda s:"|".join(sorted({lab.get(x,x) for x in s.dropna()}))
m=r("main");y=lambda s:pd.to_numeric(s.str.extract(r"^(\d{4})-")[0])
m["ok"]=m.start.where(pd.to_numeric(m.sp)>=9)
o=m.groupby("c").agg(exchanges=("x",j),tickers=("tick",j),listed_all=("ok",lambda s:"|".join(sorted({v[:10] for v in s.dropna()}))),delisted=("end",lambda s:"|".join(sorted({v[:4] for v in s.dropna()}))))
o["first_listed"]=o.listed_all.str.split("|").str[0]
f=r("founded");f=f[pd.to_numeric(f.fp)>=9];f["y"]=y(f.f);f=f.dropna(subset="y")
g=f.groupby("c").y;o["founded_min"]=g.min();o["founded_all"]=g.agg(lambda s:"|".join(str(int(v)) for v in sorted(set(s))))
for n,c,t in(("country","k","country"),("hq","h","hq_country"),("industry","i","industries")): o[t]=r(n).groupby("c")[c].agg(j)
o["dissolved"]=r("dissolved").groupby("c").d.agg(lambda s:s.iloc[0][:4])
o["name"]=r("en").groupby("c").l.first();o["enwiki"]=r("wiki").groupby("c").t.first()
o.index.name="qid";o.to_csv(sys.argv[1])
o=o.replace("",pd.NA);o["k0"]=o.hq_country.fillna(o.country).fillna("?").str.split("|").str[0];o["both"]=(o.founded_min.notna()&o.first_listed.notna()).astype(int)
print(len(o));print(o.groupby("k0").agg(listed=("country","size"),founded=("founded_min","count"),date=("first_listed","count"),both=("both","sum"),enwiki=("enwiki","count")).sort_values("listed",ascending=False).head(48).to_string())
