import json, re, csv, statistics as st, sys

# Usage: python3 eval_v2.py <v2_export.csv>
# Computes before/after stats for the strict v2 Adaption run, split into
# train (330) and held-out (50) subsets, with number retention vs English refs.

exp_path = sys.argv[1]
asm = lambda c: 'ঀ' <= c <= '৿'
lat = lambda c: ('a' <= c.lower() <= 'z')

def stats(t):
    letters = [c for c in t if asm(c) or lat(c)]
    n = len(letters) or 1
    return dict(words=len(t.split()),
                asm=sum(map(asm, letters)) / n,
                lat=sum(map(lat, letters)) / n,
                gloss=len(re.findall(r'\([^()]*[A-Za-z]{2,}[^()]*\)', t)),
                md=len(re.findall(r'(\*\*|^#+ |^\* |^- )', t, re.M)))

def digits(t):
    t = t.translate(str.maketrans('০১২৩৪৫৬৭৮৯', '0123456789'))
    return set(re.findall(r'\d+', t))

seed = {r['prompt']: r for r in csv.DictReader(open('pub/seed_machine_translated_with_english.csv', encoding='utf-8'))}
held = {r['prompt']: r for r in csv.DictReader(open('pub/heldout_test_50.csv', encoding='utf-8'))}

exp = list(csv.DictReader(open(exp_path, encoding='utf-8')))
print('export rows:', len(exp), 'cols:', list(exp[0].keys()))
# Adaption export columns: figure out the adapted prompt/completion names
cols = list(exp[0].keys())
pcol = 'prompt'  # original prompt: exact key into seed/heldout
ccol = 'enhanced_completion'  # adapted answer
print('using columns:', pcol, '/', ccol)

def subset_eval(rows, refmap, label):
    # rows: list of (before_completion, after_completion, ref)
    out = {}
    for key, pick in [('before', 0), ('after', 1)]:
        S = [stats(r[pick]) for r in rows]
        m = lambda k: st.mean(s[k] for s in S)
        d = {k: round(m(k), 3) for k in S[0]}
        d['high_latin_rows(>10%)'] = sum(s['lat'] > 0.10 for s in S)
        d['empty'] = sum(not r[pick].strip() for r in rows)
        # number retention vs English reference
        h = t = 0
        for r in rows:
            ref = refmap.get(r[2])
            if ref:
                dd = digits(ref)
                t += len(dd)
                h += len(dd & digits(r[pick]))
        d['numbers_kept'] = f'{h}/{t}'
        out[key] = d
    return out

train_rows, held_rows, unmatched = [], [], []
for r in exp:
    p = r[pcol].strip()
    if p in held:
        held_rows.append((held[p]['completion'], r[ccol], held[p]['completion_en']))
    elif p in seed:
        train_rows.append((seed[p]['completion'], r[ccol], seed[p]['completion_en']))
    else:
        unmatched.append(p[:60])

res = {
    'train_330': subset_eval(train_rows, {r[2]: r[2] for r in train_rows}, 'train'),
    'heldout_50': subset_eval(held_rows, {r[2]: r[2] for r in held_rows}, 'heldout'),
    'matched': {'train': len(train_rows), 'heldout': len(held_rows), 'unmatched': len(unmatched)},
}
print(json.dumps(res, indent=1, ensure_ascii=False))
if unmatched:
    print('UNMATCHED SAMPLES:', unmatched[:5])

# write split CSVs for the repo
for name, rows, refmap in [('assamese_adapted_v2_train_330.csv', train_rows, seed),
                           ('assamese_adapted_v2_heldout_50.csv', held_rows, held)]:
    with open('pub/' + name, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        w.writerow(['prompt', 'before_completion', 'after_completion_v2'])
        # recover prompt: match back via refmap values
        inv = {}
        for p, ref in refmap.items():
            inv[ref['completion']] = p
        for before, after, refen in rows:
            w.writerow([inv.get(before, ''), before, after])
    print('wrote pub/' + name, len(rows))
