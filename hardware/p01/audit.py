import csv,json,struct,sys
from pathlib import Path
p=Path(sys.argv[1])
jobs={}
for n in (2,7):
    logs=[list(map(int,s.split()[1:])) for s in open(p/f'log{n}') if s.startswith('P ')]
    rows=[e for e in csv.DictReader(open(p/'events.csv')) if int(e['side'])==n]
    assert len(logs)==len(rows)==999
    for j,(e,row) in enumerate(zip(rows,logs)):
        assert row==[j]+[int(e[k]) for k in ('meta','publications','peak','clocks')]+[j%3],(row,e)
        jobs[n,['reach','ring','flow'][int(e['mode'])],int(e['seed']),int(e['version'])]=int(e['observation'],16)
count=0
for l in open('research/dynamic/rtl.jsonl'):
    a=json.loads(l);s,c,t=a['offset'][:3]
    if (t+1)%c:continue
    raw=bytes.fromhex(a['responses'][-1]);assert raw[0]==6
    x=sum(v[0]<<(32*i) for i,v in enumerate(struct.iter_unpack('>4I',raw[1:])))
    assert jobs[a['n'],a['kind'],s,t]==x
    count+=1
print(count,'A08 observations matched')
