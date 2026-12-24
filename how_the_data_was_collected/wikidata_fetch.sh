g(){ curl -s -m 62 -G https://query.wikidata.org/sparql -H 'Accept: text/csv' -A 'research-script/1.0' --data-urlencode "query=$2" -o work/tmp/dl/w/$1.csv -w "$1 %{http_code} %{time_total}\n"; }
L='?c wdt:P414 ?x.'
g founded "SELECT DISTINCT ?c ?f ?fp {$L ?c p:P571/psv:P571 ?v. ?v wikibase:timeValue ?f; wikibase:timePrecision ?fp}" &
g country "SELECT DISTINCT ?c ?k {$L ?c wdt:P17 ?k}" &
g hq "SELECT DISTINCT ?c ?h {$L ?c wdt:P159 ?p. ?p wdt:P17 ?h}" &
wait
g industry "SELECT DISTINCT ?c ?i {$L ?c wdt:P452 ?i}" &
g dissolved "SELECT DISTINCT ?c ?d {$L ?c wdt:P576 ?d}" &
g wiki "SELECT DISTINCT ?c ?t {$L ?w schema:about ?c; schema:isPartOf <https://en.wikipedia.org/>; schema:name ?t}" &
wait
g en "SELECT DISTINCT ?c ?l {$L ?c rdfs:label ?l FILTER(lang(?l)='en')}" &
g indl "SELECT DISTINCT ?i ?l {$L ?c wdt:P452 ?i. ?i rdfs:label ?l FILTER(lang(?l)='en')}" &
g xl "SELECT DISTINCT ?i ?l {?c wdt:P414 ?i. ?i rdfs:label ?l FILTER(lang(?l)='en')}" &
wait
g kl "SELECT DISTINCT ?i ?l {?i wdt:P31/wdt:P279* wd:Q6256. ?i rdfs:label ?l FILTER(lang(?l)='en')}"
