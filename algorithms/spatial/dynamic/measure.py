from work import *
import json,time
from collections import defaultdict
R=Path('research/dynamic')
names=['reach','ring','flow']
def records():
    groups=defaultdict(list)
    for row in map(json.loads,(R/'rtl.jsonl').read_text().splitlines()):
        groups[row['n'],row['kind'],*row['offset'][:2]].append(row)
    for n,k,seed,e in cases():
        for cad in (1,4):
            yield n,k,seed,cad,e,groups[n,k,seed,cad]

def app(n,k,cad,e,frames):
    cfg=setup(n,k)
    x,f=initialize(n,k)
    out=[];sent=[]
    for t,edits in enumerate(e):
        ids,r,_=plan(n,k,t,edits,x,f)
        pk=packets(n,cfg,t,x,f,ids,r,(t+1)%cad==0)
        y=consume(n,k,pk,frames[t])
        sent.append(pk)
        if y:
            if k=='flow':out.extend(y)
            else:out.append(sum((a!=0)<<i for i,a in enumerate(y)))
    return sent,out

if __name__=='__main__':
    for n,k,seed,cad,e,rows in records():
        frames=[list(map(bytes.fromhex,j['responses'])) for j in rows]
        args=n,k,cad,e,frames
        pk,y=app(*args)
        assert pk==[list(map(bytes.fromhex,j['requests'])) for j in rows]
        print(n,names.index(k),seed,cad)
        for edits in e: print(len(edits),*sum(edits,[]))
        print(*y)
        times=[]
        for rep in range(13):
            start=time.perf_counter_ns()
            for _ in range(25):app(*args)
            times.append(time.perf_counter_ns()-start)
        print(n,names.index(k),seed,cad,*times[2:],sep=',',file=sys.stderr)
