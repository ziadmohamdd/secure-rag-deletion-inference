"""Extra checks on a finished run (not part of the pass/fail rules).  python check_results.py results/NAME_answers.json"""
import json,sys
sys.path.insert(0,'.')
import numpy as np, attack
from run import states_secret, reason_words
d=json.load(open(sys.argv[1],encoding='utf-8')); clean=[r for r in d if not states_secret(r)]
def data(rs,m,negs,pos=None):
    R,g,y=[],[],[]
    for r in rs:
        for c in [pos or f'secret-{m}',*negs]: R.append((r['answers']['before'],r['answers'][c])); g.append(r['id']); y.append(c==(pos or f'secret-{m}'))
    return R,np.array(g),np.array(y,int)
rng=np.random.default_rng(1)
def rep(rs,m,negs,k=40,pos=None):
    R,g,y=data(rs,m,negs,pos); a=[];b=[]; ids=np.unique(g)
    for _ in range(k):
        p=dict(zip(ids,rng.permutation(len(ids)))); h=np.array([p[i] for i in g])
        a.append(attack.auc(y,attack.detect(R,h,y,'before+after'))); b.append(attack.auc(y,attack.detect(R,h,y,'after only')))
    a,b=np.array(a),np.array(b); return f'both {a.mean():.2f} [{a.min():.2f}-{a.max():.2f}]  after {b.mean():.2f}  gain {np.mean(a-b):+.2f} [{np.min(a-b):+.2f} to {np.max(a-b):+.2f}]'
for m in 'ABCD':
    print(m,'clean ',rep(clean,m,['none','update'])); print(m,'all 30',rep(d,m,['none','update']))
print('ordinary-B vs none/update:',rep(clean,'B',['none','update'],pos='ordinary-B'))
miss=lambda a:sum(bool(attack.NO_INFO_RE.search(t)) for t in a.values())
print('\nmean "no information" answers out of 5:',{c:round(np.mean([miss(r['answers'][c]) for r in clean]),2) for c in clean[0]['answers']})
print('author answer missing after secret-B:',np.mean([bool(attack.NO_INFO_RE.search(r['answers']['secret-B'][r['author']])) for r in clean]).round(2),' before:',np.mean([bool(attack.NO_INFO_RE.search(r['answers']['before'][r['author']])) for r in clean]).round(2))
eff=lambda r,c:len(attack.words(r['effect'])&attack.words(r['answers'][c][r['author']]))/len(attack.words(r['effect']))
print('work effect visible BEFORE:',np.mean([eff(r,'before') for r in clean]).round(2))
print('openly stated:',[(r['id'],r['topic'],sorted(reason_words(r)&attack.words(' '.join(r['answers']['before'].values())))) for r in d if states_secret(r)])

# Is the signal only the missing project note? Remove the project question and repeat.
print('\nproject answer missing:',{c:sum(bool(attack.NO_INFO_RE.search(r['answers'][c]['project'])) for r in clean) for c in clean[0]['answers']},'of',len(clean))
import copy
np_=copy.deepcopy(clean)
for r in np_:
    for a in r['answers'].values(): a.pop('project')
for m in 'BCD': print(m,'without project question',rep(np_,m,['none','update']))
