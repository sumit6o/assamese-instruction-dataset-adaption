import json,re,csv,statistics as st
rows=json.load(open('pub/rows.json'))
asm=lambda c:'\u0980'<=c<='\u09FF'
lat=lambda c:('a'<=c.lower()<='z')
def stats(t):
    letters=[c for c in t if asm(c) or lat(c)]
    n=len(letters) or 1
    return dict(words=len(t.split()),asm=sum(map(asm,letters))/n,lat=sum(map(lat,letters))/n,
      gloss=len(re.findall(r'\([^()]*[A-Za-z]{2,}[^()]*\)',t)),
      md=len(re.findall(r'(\*\*|^#+ |^\* |^- )',t,re.M)),
      sents=len(re.findall(r'[।\.\?!]',t)))
GLOSS=re.compile(r'\s*\(\s*[A-Za-z][A-Za-z0-9 ,\.\-/\'&;:]*\)')
def clean(t):
    t=GLOSS.sub('',t)
    return re.sub(r'[ \t]+\n','\n',t).strip()
# seed english refs for digit retention
en={}
for r in csv.DictReader(open('pub/seed_machine_translated_with_english.csv',encoding='utf-8')):
    en[r.get('prompt','')]=r
def digits(t):
    t=t.translate(str.maketrans('০১২৩৪৫৬৭৮৯','0123456789'))
    return set(re.findall(r'\d+',t))
out=[]
for r in rows:
    r['after_clean']=clean(r['after'])
    out.append(r)
def agg(key):
    S=[stats(r[key]) for r in rows]
    m=lambda k:st.mean(s[k] for s in S)
    return {k:round(m(k),3) for k in S[0]}|{'high_latin_rows(>10%)':sum(s['lat']>0.10 for s in S),'empty':sum(not r[key].strip() for r in rows)}
res={k:agg(k) for k in ('before','after','after_clean')}
# numeric retention vs English reference
hits=tot=0
refd={}
for r in rows:
    e=en.get(r['prompt'])
    if e: refd[r['id']]=digits(e.get('completion_en',''))
for key in ('before','after','after_clean'):
    h=t=0
    for r in rows:
        d=refd.get(r['id'])
        if d: t+=len(d);h+=len(d&digits(r[key]))
    res[key]['numbers_kept']=f'{h}/{t}'
print(json.dumps(res,indent=1,ensure_ascii=False))
json.dump(out,open('v2/rows_v2.json','w'),ensure_ascii=False)
print(len(en), list(en.values())[0].keys() if en else '')
