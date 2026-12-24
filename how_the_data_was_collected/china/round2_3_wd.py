import subprocess,json,csv,time
# Shanghai Q739514, Shenzhen Q517750, Beijing exchange found by label; ticker qualifier P249
q='''SELECT ?i ?t ?ex ?inc ?prec ?zh ?en ?zhl WHERE { VALUES ?ex {wd:Q739514 wd:Q517750} ?i p:P414 ?s. ?s ps:P414 ?ex. OPTIONAL{?s pq:P249 ?t1} OPTIONAL{?i wdt:P249 ?t2} BIND(COALESCE(?t1,?t2) AS ?t)
OPTIONAL{?i p:P571/psv:P571 ?v. ?v wikibase:timeValue ?inc; wikibase:timePrecision ?prec} OPTIONAL{?zh schema:about ?i; schema:isPartOf <https://zh.wikipedia.org/>} OPTIONAL{?en schema:about ?i; schema:isPartOf <https://en.wikipedia.org/>} OPTIONAL{?i rdfs:label ?zhl FILTER(LANG(?zhl)="zh")}}'''
r=subprocess.run(['curl','-sS','-A','research-script/1.0','-H','Accept: application/sparql-results+json','--data-urlencode','query='+q,'https://query.wikidata.org/sparql'],capture_output=True,text=True,timeout=100)
try:b=json.loads(r.stdout)['results']['bindings']
except Exception:print(r.stdout[:400],r.stderr);raise
k=['i','t','ex','inc','prec','zh','en','zhl']
w=csv.writer(open('work/tmp/china/wd.csv','w'));w.writerow(k)
for x in b:w.writerow([x.get(c,{}).get('value','') for c in k])
print(len(b),b[0])
