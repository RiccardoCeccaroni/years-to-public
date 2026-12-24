# resumable: python3 4_zhwiki.py ; Chinese Wikipedia text for sample first, then all proven mainland IPOs
import pandas as pd,re,json,subprocess,time,os,urllib.parse as up,sys
B='work/';OUT='work/tmp/china/w/zh.jsonl';DONE='work/tmp/china/w/done.txt'
s=pd.read_csv('sample_frozen.csv',dtype=str,keep_default_na=False)
u=pd.read_csv(B+'merged_v2.csv',dtype=str,keep_default_na=False);u=u[(u.country=='China')&(u.fix=='')&(u.ipo_status=='confirmed')&u.exchange.isin(['Shanghai','Shenzhen','Beijing'])]
w=pd.read_csv('work/tmp/china/wd.csv',dtype=str,keep_default_na=False)
CITY='北京 上海 天津 重庆 广东 江苏 浙江 山东 河南 河北 湖南 湖北 安徽 福建 江西 四川 贵州 云南 陕西 甘肃 青海 山西 辽宁 吉林 黑龙江 海南 广西 内蒙古 宁夏 新疆 西藏 深圳 广州 杭州 南京 苏州 武汉 成都 西安 厦门 青岛 大连 宁波 无锡 沈阳 长春 哈尔滨 济南 郑州 长沙 合肥 福州 昆明 珠海 中山 东莞 佛山'.split()
def var(n):
    n=n.replace('（','(').replace('）',')');o=[n]
    a=re.sub(r'(股份|控股)?有限(责任)?公司$','',n);o.append(a)
    b=re.sub(r'\(集团\)|集团$|实业$|科技$|\(.*?\)','',a);o.append(b);o.append(b+'集团')
    for c in CITY:
        if b.startswith(c):
            d=re.sub('^(省|市|自治区)','',b[len(c):]); 
            if len(d)>=3:o.append(d)
            break
    return [x for x in dict.fromkeys(o) if len(x)>=3]
T=[up.unquote(z.rsplit('/',1)[1]).replace('_',' ') for z in w.zh if z]
for n in list(s.name_local)+[n for n in u.name_local if n not in set(s.name_local)]: T+=var(n) if n else []
T=list(dict.fromkeys(T));done=set(open(DONE).read().split('\n')) if os.path.exists(DONE) else set()
T=[t for t in T if t not in done and '|' not in t];t0=time.time();print('left',len(T),flush=True)
while T and time.time()-t0<float(sys.argv[1]):
    k=T[:50];T=T[50:]
    r=subprocess.run(['curl','-sS','-m','40','-w','\n%{http_code} %header{retry-after}','-A','research-script/1.0','--data-urlencode','titles='+'|'.join(k),'-d','action=query&format=json&formatversion=2&redirects=1&converttitles=1&prop=revisions|pageprops&ppprop=wikibase_item&rvslots=main&rvprop=content&maxlag=5','https://zh.wikipedia.org/w/api.php'],capture_output=True,text=True)
    body,_,st=r.stdout.rpartition('\n');st=st.split()
    if not st or st[0]!='200' or '"error"' in body[:200]:
        print('stop',st,body[:150]);
        if st and st[0]=='429': time.sleep((int(st[1]) if len(st)>1 else 60)+5)
        else: time.sleep(5)
        T=k+T;continue
    j=json.loads(body);q=j.get('query',{});cont='continue' in j
    got=[p for p in q.get('pages',[]) if 'revisions' in p]
    with open(OUT,'a') as f:
        for p in got: f.write(json.dumps({'title':p['title'],'qid':p.get('pageprops',{}).get('wikibase_item',''),'text':p['revisions'][0]['slots']['main']['content']},ensure_ascii=False)+'\n')
    miss=[p['title'] for p in q.get('pages',[]) if 'revisions' not in p and not p.get('missing') and not p.get('invalid')]
    if cont and got: # some texts left out for size
        T=miss+T
    open(DONE,'a').write('\n'.join(x for x in k if x not in miss)+'\n');time.sleep(6)
print('left',len(T),'pages',sum(1 for _ in open(OUT)))
