"""Read-only replay of saved RTL events. No simulator or external processes."""
import csv, gzip, hashlib
from collections import Counter, defaultdict
from pathlib import Path
from check import validate, tile, pack, s

if not __debug__:
    raise RuntimeError("assertions required")

def traces():
    e = defaultdict(list)
    with gzip.open('results/events.gz', 'rt') as f:
        for line in f:
            if line[:2] not in {x+' ' for x in 'BPIASCDTLE'}:
                continue
            name, *v = line.split()
            e[name].append(v)
            if name == 'E':
                yield e
                e = defaultdict(list)
    assert not e

stim = open('fixtures/stim')
words = open('results/words')
inputs = open('results/lean.in')
safe = grids = count = 0
for idx, e in enumerate(traces()):
    assert e['B'] == [[str(idx)]] and int(next(stim).split()[0]) == idx
    p = [bytes(map(int,next(stim).split()[1:])) for _ in range(5)]
    rows = [tile(p[1][i+1:i+17]) for i in range(2,len(p[1]),17)]
    assert [v[1:] for v in e['L']] == [['%x%x'%(k//7,k%7),pack(t)] for k,t in enumerate(rows)]
    x, field, _, b = map(list,zip(*rows))
    assert field == [65536]*42+[0]*7
    assert list(map(int,next(inputs).split())) == x+b
    states = []
    for j in range(21):
        c = x[-7:]+x[:-7]
        if j%3 == 0:
            x = x[:42]+[0]*7
        elif j%3 == 1:
            x = c
        else:
            x = [s(v+w) for v,w in zip(x,b)]
        assert list(map(int,next(words).split())) == x
        states.append([pack(t) for t in zip(x,field,c,b)])
    validate(e,states)
    tx = bytes(int(a[1],16) for a in e['T'])
    assert tx == bytes.fromhex('0606060001000406') + b''.join(
        v.to_bytes(4,'big',signed=True) for t in zip(x,field,c,b) for v in t)
    all_ok = True
    for col in range(7):
        acc = 0
        ok = True
        for k in range(col,49,7):
            acc += b[k]
            ok &= acc == s(acc)
            safe += ok
            all_ok &= ok
            assert x[k] == s(acc)
            acc = s(acc)
    grids += all_ok
    count += 1
assert not any(f.read(1) for f in (words,inputs,stim))
assert (count,grids,safe) == (1052,440,38120)
digest = hashlib.sha256(Path('results/words').read_bytes()).hexdigest()
assert digest+'  results/words' in Path('results/execute.log').read_text()
print(count,'cases',grids,'exact grids',safe,'safe prefixes',count*49*21,'tile states',count*792,'bytes')
families = Counter()
for i,r in enumerate(csv.DictReader(open('results/algvl.csv'))):
    assert int(r['id']) == i and int(r['max_error']) == 0
    families[r['family']] += 1
assert families == Counter(dict.fromkeys('row reverse segment broadcast filter triangular polynomial'.split(),16))
print('Saved algorithm summaries',families)
