import sys;sys.path.insert(0,'work/round2/scripts/japan')
from wp import api
d=api(action='query',list='search',srsearch='上場企業',srnamespace=14,srlimit=100)
print([x['title'] for x in d['query']['search']])
d=api(action='query',list='search',srsearch='上場廃止',srnamespace=14,srlimit=50)
print([x['title'] for x in d['query']['search']])
d=api(action='query',list='search',srsearch='intitle:上場 intitle:一覧',srnamespace=0,srlimit=50)
print([x['title'] for x in d['query']['search']])
