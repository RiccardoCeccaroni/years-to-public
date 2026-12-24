# polite ja.wikipedia client: >=3 s between requests, obeys Retry-After, long pause after repeated 429
import json,time,urllib.request,urllib.parse,urllib.error,os
LAST='work/tmp/jp/last'
def api(host='ja.wikipedia.org',**p):
    p=dict(p,format='json',formatversion=2,maxlag=5);n=0
    while True:
        try: w=3.2-(time.time()-os.path.getmtime(LAST))
        except OSError: w=0
        if w>0: time.sleep(w)
        open(LAST,'w').close()
        try:
            r=urllib.request.Request(f'https://{host}/w/api.php',urllib.parse.urlencode(p).encode(),{'User-Agent':'research-script/1.0'})
            d=json.load(urllib.request.urlopen(r,timeout=50))
            if 'error' in d and d['error'].get('code')=='maxlag': time.sleep(6);continue
            return d
        except urllib.error.HTTPError as e:
            n+=1;ra=int(e.headers.get('Retry-After') or 5) if (e.headers.get('Retry-After') or '5').isdigit() else 60
            print(e.code,'retry-after',ra,time.ctime(),flush=True)
            time.sleep(max(ra,62-time.time()%60)+ (150 if n%3==0 else 0)) # limiter resets each minute; long stop after 3 in a row
            if n>=40: raise
        except Exception as e:
            n+=1;print(repr(e)[:100],flush=True);time.sleep(20)
            if n>=40: raise
