"""Offline paired-body planner. All byte streams terminate in a simulator."""
from dataclasses import dataclass
from pathlib import Path
from struct import pack
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import Program, U, LO, HI, neighbors, sat, decode
from portfolio import layout

PAIR=(0x44a,0x4e8)
KINDS=('prefix','split','cone','reach','signed')

@dataclass(frozen=True)
class Config:
    n:int
    kind:str
    profile:str
    weights:tuple
    fields:tuple
    image:str

def config(n,k):
    if n not in (2,7) or k not in KINDS:
        raise ValueError('unsupported target')
    rank,f,w=layout(n,k)
    return Config(n,k,'H05-C' if n==2 else 'A200T-P1',w,tuple(f),'a1a579b1706ea24da77a3a01c4d69e9df93b2bc7')

def graph(c):
    rank=layout(c.n,c.kind)[0]
    parents=[]
    for i,r in enumerate(rank):
        prev=[j for j,w in zip(neighbors(c.n,i),c.weights) if w and c.fields[j]]
        assert all(rank[j]<r for j in prev)
        parents.append(prev)
    return rank,parents

def depths(c,changed):
    rank,parents=graph(c)
    h=[0]*len(rank)
    for i in sorted(range(len(rank)),key=rank.__getitem__):
        h[i]=max([int(i in changed)]+[h[j]+1 for j in parents[i] if h[j]])
    return h

def domain(c,b):
    if c!=config(c.n,c.kind) or len(b)!=c.n*c.n or not all(
        type(x) is int and LO<=x<=HI and (c.kind!='reach' or x in (0,HI)) for x in b):
        raise ValueError('unsupported layout or bias')

@dataclass(frozen=True)
class Cache:
    cfg:Config
    version:int
    grid:tuple

def validate(c,g,b):
    """Explicit O(n²) host audit. Caller supplies the authoritative old version."""
    domain(c,b)
    if len(g)!=len(b) or any(len(t)!=4 or any(type(x)!=int or not LO<=x<=HI for x in t) for t in g):
        return False
    for i,(p,f,a,v) in enumerate(g):
        acc=0
        for j,w in zip(neighbors(c.n,i),c.weights):
            if w:
                acc=sat(acc+sat(g[j][0]*c.fields[j]//U))
        if (p,f,a,v)!=(sat(acc+b[i]),c.fields[i],acc,b[i]):
            return False
    return True

@dataclass
class Plan:
    reason:str
    slots:list
    h:list
    rounds:int
    start:list
    packets:list

def plan(c,version,old,b,cache,policy='seed'):
    domain(c,b)
    if policy not in ('full','plain','seed'):
        raise ValueError('policy')
    rank,_=graph(c)
    L=max(rank)+1
    trusted=(cache is not None and cache.cfg==c and cache.version==version
             and validate(c,cache.grid,old))
    base=Program('full',c.n,c.weights,[(0,f,0,x) for f,x in zip(c.fields,b)],PAIR,L)
    if not trusted:
        B,load,Q,P,Y,_=base.packets()
        return Plan('initial' if cache is None else 'fallback',list(range(len(b))),
                    [r+1 for r in rank],L,base.grid,[B,load,P,Y,Q])
    slots=[i for i,x in enumerate(b) if old[i]!=x]
    h=depths(c,set(slots))
    H=max(h)
    g=list(cache.grid)
    packets=[]
    for i in slots:
        p,f,a,_=g[i]
        g[i]=(sat(a+b[i]) if policy=='seed' else p,f,a,b[i])
    if slots:
        packets.append(b'L'+bytes([len(slots)])+b''.join(
            pack('>B4i',16*(i//c.n)+i%c.n,*g[i]) for i in slots))
    rounds=L if policy=='full' else max(0,H-int(policy=='seed'))
    if rounds:
        packets.append(b'Y'+pack('>BBHHHH',1,0,1,0,2,rounds))
    packets.append(b'Q'+bytes([len(b)])+bytes(16*(i//c.n)+i%c.n for i in range(len(b))))
    return Plan('full' if rounds==L else policy,slots,h,rounds,g,packets)

def example():
    c=config(7,'prefix')
    b=[0]*49
    cache=Cache(c,0,tuple((0,f,0,0) for f in c.fields))
    for row in range(7):
        new=b.copy()
        new[7*row]=1
        print('row',row,'pairs',*(plan(c,0,b,new,cache,p).rounds for p in ('full','plain','seed')))

if __name__=='__main__':
    print('full / propagation / host-seeded')
    example()
