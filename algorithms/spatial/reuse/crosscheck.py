"""Check A01 final C against fresh state and verify new policy pairings."""
from planner import config, validate, Cache, plan, PAIR, Program, Path, HI, LO
from qualify import expected, raw, sha
from audit import execute
from cases import KINDS
import json,collections

def records(file):
    return list(map(json.loads,Path(file).read_text().splitlines()))

controls=collections.Counter()
for r in records('research/spatial/rtl.jsonl'):
    k=r['id'].split('-')[0]
    if k not in KINDS or r['body']!=list(PAIR) or r['id'].endswith('short'):
        continue
    c=config(r['side'],k)
    b=[t[3] for t in r['grid']]
    assert tuple(t[1] for t in r['grid'])==c.fields and tuple(r['weights'])==c.weights
    y=expected(c,b)
    assert sha(raw(y))==r['events'][-1][-1]
    assert list(Program('',c.n,c.weights,y,PAIR,1).trace())[-1]==y
    controls[(c.n,k)]+=1
print('A01 full-state hashes and extra-pair stability',sum(controls.values()),sorted(controls.items()))

# A changed field is a new graph. Only carry across a verified compatible graph.
for k in ('split','cone','signed'):
    new=config(7,k)
    base=config(7,'prefix')
    b=[1]*49
    prev=expected(base,b)
    p=plan(new,0,b,b,Cache(base,0,tuple(prev)))
    assert p.reason=='fallback' and execute(new,p)==expected(new,b)!=prev
print('layout switches forced reload: 3')

# A single odd input and a unit delta need not compose after arithmetic shift.
c=config(7,'signed')
def child(x):
    return expected(c,[x]+[0]*48)[7][0]
assert (child(1),child(2))==(0,1) and child(1)+child(1)!=child(2)
print('signed floor shortcut fails: 0 + 0 versus 1')
rows=records('research/reuse/rtl.jsonl')
for n in (2,7):
    group=[r for r in rows if r['side']==n]
    for k in KINDS:
        filtered=[r for r in group if r['kind']==k]
        seeds=[r for r in filtered if r['policy']=='seed']
        for r in filtered:
            assert r['final']==seeds[r['version']]['final']
            assert len(r['events'])==r['commands']==2*r['rounds']
            assert r['commits']==r['commands']*n*n
            assert r['span']==(41*r['rounds']+(3 if n==2 else 4)*(r['commands']-1) if r['commands'] else 0)
        if k=='split':
            assert seeds[2]['final']==seeds[4]['final']
        if k=='reach':
            assert seeds[-1]['final']==seeds[0]['final']
        if k=='prefix' and n==7:
            assert not any(r['actual'][0] for r in seeds if r['label'].endswith('-edit'))
    print(n,'versions',len(group),'unique layout+bias',len({(r['kind'],tuple(r['bias'])) for r in group}),
          'retirements',sum(r['commands'] for r in group),'tile receipts',sum(r['commits'] for r in group))
