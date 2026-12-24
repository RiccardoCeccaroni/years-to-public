"""Rebuilds the table of companies and every number on the page from the original sources.

    pip install pandas openpyxl
    python rebuild.py

It downloads three files (about 70 MB) that this repository may not republish, joins them with the files in
data/, writes build/companies.csv and compares the result with data/totals.csv and with index.html.
"""
import hashlib, html, io, json, os, re, subprocess, sys, urllib.request, zipfile
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
DATA, OUT = os.path.join(HERE, "data"), os.path.join(HERE, "build")
GH = "https://raw.githubusercontent.com/"
FILES = {  # name: (address, sha256 of the copy used for the page)
    "ritter_IPO-age.xlsx": ("https://site.warrington.ufl.edu/ritter/files/IPO-age.xlsx", "f9d2878071afb35ecf0adb3a499ef0e498b19b913325da1d15ced3b6779e107f"),
    "cninfo_profiles.csv": (GH + "Yuis1/LLM4Stock/6c78e385cdeaae9c6e632993de539e088ffa2007/data/stock_profile_cninfo.csv", "96514ed3b536417b99c103121ed56665eea970ec5b9fa79221139edca8ec7046"),
    "10jqka_pages.zip": (GH + "lemonhu/stock-knowledge-graph/83d9e2ac5f86893d27c7e0a5cd48307327969e65/data/stockpage.zip", "13154819ab52237aead01052f224243f3ffd8a44aef109ec25dd5bbead59ae1d"),
}


def get(name):
    """Downloads a source once. Put the file in build/ yourself if the address no longer works."""
    url, want = FILES[name]
    path = os.path.join(OUT, name)
    if not os.path.exists(path):
        print("downloading", url)
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "years-to-public/1.0"}), timeout=300) as r:
            body = r.read()
        with open(path, "wb") as f:
            f.write(body)
    with open(path, "rb") as f:
        if hashlib.sha256(f.read()).hexdigest() != want:
            print(f"NOTE: {name} is not the version used for the page, so small differences are normal.")
    return path


def us():
    """Dates come from the Field-Ritter file. data/us_labels.csv says, row by row, what we kept, the country and the sector."""
    d = pd.read_excel(get("ritter_IPO-age.xlsx")).iloc[:, :12]
    d.columns = ["date", "name", "ticker", "cusip", "adr", "vc", "dual", "shares", "internet", "permno", "founded", "rollup"]
    text = lambda v: "" if pd.isna(v) else str(v)
    key = d.date.map(text) + "|" + d.name.map(text) + "|" + d.cusip.map(text)
    key += "|" + key.groupby(key).cumcount().map(str)  # some rows are repeated
    d["key"] = [hashlib.sha256(k.encode()).hexdigest()[:16] for k in key]
    labels = pd.read_csv(os.path.join(DATA, "us_labels.csv"), keep_default_na=False)
    new = ~d.key.isin(labels.key)
    if new.any():
        print(f"NOTE: {new.sum()} rows of the US file are new or changed and have no label here, so they are left out.")
    d = d.merge(labels, on="key", validate="one_to_one")
    d["ipo_year"] = d.date // 10000
    d = d[(d.left_out_because == "") & d.founded.between(1500, d.ipo_year)]
    return d.assign(id="US-" + d.key, name=d.name.str.strip(), founded_year=d.founded, ipo_status="confirmed",
                    source="Field-Ritter dataset of company founding dates")


# ---- China
YEAR = r"(?<!\d)(1[89]\d\d|20[0-2]\d) ?年"
SETUP = r"(?:成立|始建|始创|创建|创立|创办|组建|设立|建厂|建立|兴建|建成|注册成立|筹建)"
PATTERNS = [re.compile(r"前身[^。；]{0,70}?" + SETUP + r"(?:投产)?于? ?" + YEAR),
            re.compile(r"前身[^。；]{0,45}?" + YEAR + r"[^。；]{0,45}?" + SETUP),
            re.compile(r"(?:始建|始创|创建|创办|创立|建厂|筹建|筹办|建成投产)于 ?" + YEAR),
            re.compile(YEAR + r"[^，。；]{0,12}?(?:始建|创办|建厂|创建|筹建)")]
OTHER_FIRM = re.compile(r"控股股东|实际控制人|主发起人|大股东|股东之一|子公司|发起人(?:之一)?[^，。]{0,12}前身|收购|母公司|实验室|商标|品牌|协会|投资者|交易所")


def older_business(text, listed):
    """The earliest year in which the company's own history says that its older business was set up."""
    best = None
    for i, p in enumerate(PATTERNS):
        for m in p.finditer(text):
            y = int(m[1])
            before = re.split(r"[。；]", text[max(0, m.start() - 45):m.end()])[-1]
            if y > listed or OTHER_FIRM.search(before) or OTHER_FIRM.search(m[0]):
                continue
            if i < 2 and re.search(r"(集团|投资|控股)[^，。]{0,14}(的|之)?前身", text[max(0, m.start() - 18):m.start() + 2]) \
                    and not re.search(r"公司”?）?(的|之|，|,)?前身", text[max(0, m.start() - 12):m.start() + 2]):
                continue
            if i < 2 and re.search(r"股份制改组|始进行|始实施|改制|整体变更|发起设立|定向募集方式", m[0]):
                continue
            best = y if best is None else min(best, y)
    return best


def pages_10jqka():
    out = {}
    with zipfile.ZipFile(get("10jqka_pages.zip")) as z:
        for f in z.namelist():
            if "__MACOSX" in f or not f.endswith(".html"):
                continue
            t = z.read(f).decode("gb18030", "replace")
            t = re.sub(r"<script.*?</script>|<style.*?</style>", "", t, flags=re.S)
            t = re.sub(r"[\s\u3000\xa0]+", " ", html.unescape(re.sub(r"<[^>]*>", " ", t)))
            def field(k):
                m = re.search(k + r"： ?(\S+)", t)
                return m[1] if m else ""
            m, history = re.search(r"历史沿革： ?(.*)", t), ""
            if m:
                history = m[1].split("查看全部▼", 1)[1].split("收起▲", 1)[0] if "查看全部▼" in m[1] else m[1][:4000]
            out[f[-11:-5]] = dict(company=field("公司名称"), founded=field("成立日期"), listed=field("上市日期"), text=re.sub(r"\s", "", history))
    return out


def china():
    """Listing dates and registration dates come from CNINFO and 10jqka, better founding years from data/china.csv."""
    day = lambda s: "-".join(p.zfill(2) for p in re.split(r"[-/]", s)) if s else ""
    c = pd.read_csv(get("cninfo_profiles.csv"), dtype=str).fillna("")
    pages, firms = pages_10jqka(), {}
    for r in c.itertuples():
        firms.setdefault(r.公司名称, []).append(dict(code=r.证券完整代码[:6], en=r.英文名称, founded=day(r.成立日期), listed=day(r.上市日期),
                                                 text=re.sub(r"\s", "", r.机构简介)))
    known = {s["code"] for v in firms.values() for s in v}
    for code, p in pages.items():  # companies that only 10jqka has, mostly delisted
        if code not in known and p["listed"][:4].isdigit():
            firms.setdefault(p["company"], []).append(dict(code=code, en="", founded="", listed=p["listed"], text=""))
    found = {}
    for name, shares in firms.items():
        shares.sort(key=lambda s: s["listed"])  # one company can have two classes of shares
        p = [pages[s["code"]] for s in shares if s["code"] in pages]
        listed = int(min([s["listed"] for s in shares] + [x["listed"] for x in p if x["listed"][:4].isdigit() and x["listed"] >= "1984"])[:4])
        registered = min([s["founded"] for s in shares if s["founded"]] + [x["founded"] for x in p if x["founded"][:4].isdigit()], default="")
        registered = int(registered[:4]) if registered else None
        older = older_business("。".join(s["text"] for s in shares) + "。" + "。".join(x["text"] for x in p), listed)
        year = older if older and (registered is None or older <= registered) else registered
        found["CN-" + shares[0]["code"]] = (shares[0]["en"] or name, year, listed)
    d = pd.read_csv(os.path.join(DATA, "china.csv"), keep_default_na=False)
    missing = d[~d.id.isin(found)]
    if len(missing):
        print("NOTE: no listing date found for", len(missing), "Chinese companies")
    d = d[d.id.isin(found)].copy()
    d["name"] = [found[i][0] for i in d.id]
    d["ipo_year"] = [found[i][2] for i in d.id]
    own = pd.to_numeric(d.founded_year)
    d["founded_year"] = own.fillna(pd.Series([found[i][1] for i in d.id], index=d.index))
    return d.assign(country="China", ipo_status="confirmed", source=d.founded_source)


def japan():
    d = pd.read_csv(os.path.join(DATA, "japan.csv"), keep_default_na=False)
    return d.assign(country="Japan", source=d.founded_source)


def main():
    os.makedirs(OUT, exist_ok=True)
    cols = ["id", "name", "country", "founded_year", "ipo_year", "ipo_status", "sector", "source"]
    a = pd.concat([us(), china(), japan()], ignore_index=True)[cols]
    a["founded_year"] = a.founded_year.astype(int)
    a["iy"], a["age"] = a.ipo_year.astype(float), (a.ipo_year - a.founded_year).astype(float)
    table = os.path.join(OUT, "companies.csv")
    a.to_csv(table, index=False)
    subprocess.run([sys.executable, os.path.join(HERE, "make_data.py"), table], cwd=OUT, check=True, stdout=subprocess.DEVNULL)

    # the page counts US IPOs since 1980, Chinese ones since 2001 (older dates are not reliable) and Japanese ones since 1980
    first = {"United States": 1980, "China": 2001, "Japan": 1980}
    p = a[[y >= first.get(c, 9999) for c, y in zip(a.country, a.iy)]]
    print(f"\n{len(p):,} companies:", ", ".join(f"{c} {n:,}" for c, n in p.country.value_counts().items()))
    print("Median years from founding to IPO since 2001:",
          ", ".join(f"{c} {m:.0f}" for c, m in a[a.country.isin(first) & (a.iy >= 2001)].groupby("country").age.median().items()))
    same = lambda x, y: open(x, encoding="utf-8").read().split() == open(y, encoding="utf-8").read().split()
    ok1 = same(os.path.join(OUT, "data", "totals.csv"), os.path.join(DATA, "totals.csv"))
    ok2 = open(os.path.join(OUT, "data.js"), encoding="utf-8").read().strip() in open(os.path.join(HERE, "index.html"), encoding="utf-8").read()
    print("Same totals as data/totals.csv:", "yes" if ok1 else "NO")
    print("Same numbers as the page:", "yes" if ok2 else "NO")
    return 0 if ok1 and ok2 else 1


if __name__ == "__main__":
    sys.exit(main())
