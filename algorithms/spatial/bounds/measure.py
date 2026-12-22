"""Derive native fixtures from actual Q frames. Time only application host work."""
from work import *
from collections import defaultdict
from time import perf_counter_ns
import json
R=Path('research/bounds')
names=['offset','trajectory','delay']

def streams():
    by=defaultdict(list)
    for j in map(json.loads,(R/'rtl.jsonl').read_text().splitlines()):
        o=j['offset']
        i,d,k,_=o if isinstance(o,list) else (o,0,0,0)
        by[j['n'],names.index(j['kind']),d,k,j['route'],i].append(j)
    return by

def process(n,op,d,k,x,template):
    # B/P, launch descriptors and Q coordinates precompiled for the workload.
    out=[]; sent=[]
    for t,group in enumerate(template):
        for p,b in group:
            if p[:1]==b'L':
                load=bytearray(b'L')
                ids=range(n*n) if not t else [t%n] if d==1 else range(n)
                load.append(len(ids))
                for i in ids:
                    v=x[i]
                    if op==2 and i<n and (d==n or d==1 and i==t%n):
                        v=137*(t+1)-91*i
                    u=v*256
                    load.extend(pack('>B4i',16*(i//n)+i%n,u,65536 if op==1 and i<n*(n-1) else 0,
                                     0,(768 if op==0 else u if op==1 else 0)))
                p=bytes(load)
            sent.append(p)
            if p[:1]==b'Q':
                require(len(b)==1+16*n and b[:1]==ACK)
                vals=list(iter_unpack('>4i',b[1:]))
                if op==2:
                    require(all(p%256==0 for p,f,u,v in vals))
                    out.extend(p//256 for p,f,u,v in vals)
                else:
                    require(all(v%256==0 and 0<=u and p==f+u<=n*16384**2
                                and 0<=f and v*v<=n*p*65536 for p,f,u,v in vals))
                    out.extend(v//256 for p,f,u,v in vals)
                    out.extend(p for p,f,u,v in vals)
            else: require(b==(DONE if p[:1]==b'Y' else ACK))
    return sent,out

def template(jobs):
    return [list(zip(map(bytes.fromhex,j['requests']),map(bytes.fromhex,j['responses']),strict=True)) for j in jobs]

if __name__=='__main__':
    groups=defaultdict(list)
    for (n,op,d,k,route,i),jobs in sorted(streams().items()):
        x=data(n)[i]; tmp=template(jobs)
        sent,y=process(n,op,d,k,x,tmp)
        assert sent==[p for g in tmp for p,_ in g]
        groups[n,op,d,k,route].append((x,tmp))
        if route=='joint':
            if not i: print(n,op,d,k)
            print(*x,*y)
    for key,items in groups.items():
        loops=80
        times=[]
        for rep in range(13):
            tic=perf_counter_ns()
            for _ in range(loops):
                for x,tmp in items: process(*key[:4],x,tmp)
            times.append(perf_counter_ns()-tic)
        print(*key,3*loops,*times[2:],sep=',',file=sys.stderr)
