import json,random,urllib.parse,urllib.request,time,csv,concurrent.futures as cf
random.seed(7)
rows=[json.loads(l) for l in open('/tmp/dolly.jsonl')]
cats={'open_qa':110,'general_qa':110,'brainstorming':70,'creative_writing':50,'classification':40,'summarization':0,'closed_qa':0,'information_extraction':0}
pool={}
for i,r in enumerate(rows):
    if r['context'].strip(): continue
    if not(15<=len(r['instruction'])<=180 and 60<=len(r['response'])<=550): continue
    if 'http' in r['response'] or '[' in r['response']: continue
    pool.setdefault(r['category'],[]).append((i,r))
sel=[]
for c,n in cats.items():
    random.shuffle(pool.get(c,[]));sel+=pool.get(c,[])[:n]
print(len(sel))
import os
CF='cache.json'
cache=json.load(open(CF)) if os.path.exists(CF) else {}
T0=time.time()
def tr(t):
    if t in cache: return cache[t]
    if time.time()-T0>85: return None
    for a in range(4):
        try:
            u="https://translate.googleapis.com/translate_a/single?client=gtx&sl=en&tl=as&dt=t&q="+urllib.parse.quote(t)
            d=json.load(urllib.request.urlopen(u,timeout=30))
            v=''.join(x[0] for x in d[0] if x[0]); cache[t]=v; return v
        except Exception as e: time.sleep(2*(a+1))
    return None
def job(x):
    i,r=x
    return dict(dolly_id=i,category=r['category'],prompt_en=r['instruction'],completion_en=r['response'],prompt=tr(r['instruction']),completion=tr(r['response']))
with cf.ThreadPoolExecutor(12) as ex: out=list(ex.map(job,sel))
json.dump(cache,open(CF,'w'),ensure_ascii=False)
out=[o for o in out if o['prompt'] and o['completion']]
if len(out)<len(sel): print('partial',len(out),len(sel)); raise SystemExit
print(len(out))
random.shuffle(out)
test,train=out[:50],out[50:]
for n,d in(('assamese_seed_train',train),('assamese_heldout_test',test)):
    with open(n+'.csv','w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(d[0]));w.writeheader();w.writerows(d)
print(len(train),len(test))
