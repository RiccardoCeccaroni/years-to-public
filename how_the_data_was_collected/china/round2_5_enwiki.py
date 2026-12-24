# English Wikipedia founding text for sampled firms (one batched request)
import subprocess,json,re,time
L=[l.rstrip('\n').split('\t') for l in open('work/tmp/china/en.txt')]
for k in range(6):
    r=subprocess.run(['curl','-sS','-w','\n%{http_code} %header{retry-after}','-A','research-script/1.0','--data-urlencode','titles='+'|'.join(t for _,t in L),'-d','action=query&format=json&formatversion=2&redirects=1&prop=revisions&rvslots=main&rvprop=content','https://en.wikipedia.org/w/api.php'],capture_output=True,text=True)
    b,_,s=r.stdout.rpartition('\n');s=s.split()
    if s[0]=='200':break
    print(s,flush=True);time.sleep(int(s[1])+5 if len(s)>1 else 60)
q=json.loads(b)['query'];P=q['pages'];T={p['title']:p['revisions'][0]['slots']['main']['content'] for p in P if 'revisions' in p}
for d in q.get('redirects',[]):T[d['from']]=T.get(d['to'],'')
for c,t in L:
    x=re.sub(r'<ref[^>/]*/>|<ref.*?</ref>','',T.get(t,''),flags=re.S)
    f=re.search(r'\|\s*(?:foundation|founded)\s*=\s*([^\n]*)',x)
    S=[q.strip()[:220] for q in re.split(r'(?<=[.])\s|\n',x) if re.search(r'found|establish|predecessor|formerly|origin',q) and re.search(r'\b(1[6-9]|20)\d\d',q) and not q.startswith(('|','[[Cat'))]
    print(c,t,'|',f.group(1)[:60] if f else '','|',' // '.join(S[:4]))
