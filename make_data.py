"""Totals for the glass page. Reads the company table, writes data.js. Cells under 20 companies are left out."""
import pandas as pd, json, itertools, math
import sys
SOURCE = sys.argv[1]  # company table, not in this repository
a = pd.read_csv(SOURCE, low_memory=False)
C = [("United States", "us", 1975), ("China", "cn", 1990), ("Japan", "jp", 1980)]
EDGES = [1975, 1980, 1985, 1990, 1995, 2001, 2005, 2010, 2015, 2020, 2027]  # a period runs from one edge to the next
MIN = 20
SECT = ["Technology", "Healthcare", "Industrials", "Consumer goods", "Materials & mining", "Retail & services", "Real estate",
        "Media & telecoms", "Transport", "Banks & insurance", "Other finance", "Energy", "Utilities"]
FILTERS = ["All sectors", "All except healthcare"] + SECT
def char(v): return "!" if v == 57 else chr(35 + v) if v < 92 else chr(192 + v - 92)  # 0-100 as one safe character
def pick(x, f):
    if f == 0: return x
    if f == 1: return x[x.sector != "Healthcare"]  # companies without a known sector stay in
    return x[x.sector == FILTERS[f]]
out = dict(edges=EDGES, filters=FILTERS, cells={}, known={}, yearly={})
for name, c, start in C:
    x = a[(a.country == name) & ((a.ipo_status == "confirmed") | (name == "Japan")) & (a.iy >= start) & (a.iy <= 2026)]
    for i, j in itertools.combinations(range(len(EDGES)), 2):
        w = x[(x.iy >= EDGES[i]) & (x.iy < EDGES[j])]
        if len(w): out["known"][f"{c}{i}-{j}"] = round(float((w.sector != "Unknown").mean()) * 100)
        for f in range(len(FILTERS)):
            g = pick(w, f).age
            if len(g) < MIN: continue
            # share public after 0..50 years, in whole percent, one character each (see char)
            s = "".join(char(math.floor(float((g <= t).mean()) * 100 + .5)) for t in range(51))
            # then the share in each age group: 0-4, 5-9 ... 45-49, 50 or more
            s += "".join(char(math.floor(float(((g >= t) & ((g < t + 5) | (t == 50))).mean()) * 100 + .5)) for t in range(0, 51, 5))
            out["cells"][f"{c}{i}-{j}.{f}"] = [len(g), float(g.quantile(.25)), float(g.median()), float(g.quantile(.75)), s]
    for f in range(len(FILTERS)):  # window centred on each year: three years, or five for one sector (fewer companies)
        g = pick(x, f); r = []; k = 2 if f > 1 else 1
        for y in range(start, 2027):
            w = g[g.iy.between(y - k, y + k)].age
            r.append([float(w.median()), len(w)] if len(w) >= MIN else 0)
        out["yearly"][f"{c}.{f}"] = r
t = json.dumps(out, separators=(",", ":"), ensure_ascii=False)
open("data.js", "w").write("const DATA = " + t + ";\n")
print(len(t), len(out["cells"]))
for k in ("us5-10.0", "cn5-10.0", "jp5-10.0", "us5-10.1", "us0-10.0", "us4-5.0", "us3-4.1"): print(k, out["cells"][k][:4])

for c, st in (("us", 1975), ("cn", 1990), ("jp", 1980)): print(c, [(st + i, v[0]) for i, v in enumerate(out["yearly"][c + ".0"]) if v and i % 3 == 0])

# totals.csv: the same totals as a table, one row per country, period and sector
import csv, os
def share5(s): v = s[5]; o = ord(v); return 57 if v == "!" else o - 35 if o < 192 else o - 100
LAST = {"cn": 2023}
os.makedirs("data", exist_ok=True)
with open("data/totals.csv", "w", newline="") as h:
    w = csv.writer(h)
    w.writerow(["country", "ipo_years", "sector", "companies", "lower_quarter", "median_years", "upper_quarter", "percent_public_within_5_years"])
    for name, c, start in C:
        for i, j in [(k, k + 1) for k in range(len(EDGES) - 1)] + [(5, 10)]:
            for f, label in enumerate(FILTERS):
                v = out["cells"].get(f"{c}{i}-{j}.{f}")
                if v: w.writerow([name, f"{EDGES[i]}-{min(EDGES[j] - 1, LAST.get(c, 9999))}", label, *v[:4], share5(v[4])])
