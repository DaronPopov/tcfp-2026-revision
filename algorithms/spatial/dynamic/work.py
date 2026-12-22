"""Offline only. Host changes entire tuples, not hidden tile registers."""
from pathlib import Path
from struct import pack,iter_unpack
from events import cases
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import Program,NORTH,U,HI,step,neighbors
from check import raw
ACK=b'\x06'
DONE=bytes.fromhex('00010004')

def rank(n,i):return sum(divmod(i,n))%n

def graph(n,k,flags):
    succ=[[] for _ in flags]
    for j in range(n*n):
        a,_,_,b=neighbors(n,j)
        for i in ([a] if k=='ring' else [a,b]):
            if flags[i]:succ[i].append(j)
    return succ

def closure(adj,starts):
    seen=set(starts)
    q=list(seen)
    for i in q:
        for j in adj[i]:
            if j not in seen:seen.add(j);q.append(j)
    return seen

def oracle(n,k,x,flags):
    g=graph(n,k,flags)
    if k!='flow':
        reached=closure(g,[i for i,v in enumerate(x) if v])
        return [HI if i in reached else 0 for i in range(n*n)]
    out=[0]*len(x)
    clip=lambda v:max(-2147483648,min(v,2147483647))
    for i in sorted(range(len(x)),key=lambda i:rank(n,i)):
        value=sum(out[j] for j in range(len(x)) if i in g[j])
        out[i]=clip(clip(value)+x[i])
    return out

def initialize(n,k):
    return [0]*n**2,[int(k=='ring' or rank(n,i)<n-1) for i in range(n*n)]

def plan(n,k,t,e,x,f):
    ring=k=='ring'
    changes=[i for i,v,a in e if (v,a)!=(x[i],f[i])]
    reset=not t or (ring and any(x[i] and not v for i,v,a in e))
    for i,v,a in e:
        assert 0<=i<n*n and -2**31<=v<=HI and (k=='flow' or v in (0,HI))
        assert a in (0,1) and (a==1 if ring else not a or rank(n,i)<n-1)
        x[i],f[i]=v,a
    ids=list(range(n*n)) if reset else changes
    rounds=max((n if ring else n-rank(n,i) for i in changes),default=0)
    return ids,rounds,reset

def setup(n,k):
    w=NORTH if k=='ring' else (U,0,0,U)
    body=(0x4e8,) if k=='ring' else (0x44a,0x4e8)
    b,_,q,p,*_=Program('',n,w,[(0,0,0,0)]*n**2,body,1).packets()
    return w,body,b,p,q

def packets(n,config,t,x,f,ids,r,read):
    w,body,b,p,q=config
    pk=[b,p] if t==0 else []
    if ids:
        pk.append(b'L'+bytes([len(ids)])+b''.join(pack('>B4i',16*(i//n)+i%n,0,f[i]*U,0,x[i]) for i in ids))
    if r:pk.append(b'Y'+pack('>BBHHHH',1,0,1,0,len(body),r))
    if read:pk.append(q)
    return pk

def consume(n,k,pk,rep):
    out=[]
    if len(pk)!=len(rep):raise ValueError
    for p,b in zip(pk,rep):
        if p[:1]==b'Q':
            if len(b)!=1+16*n*n or b[:1]!=ACK:raise ValueError
            out=[v[0] for v in iter_unpack('>4i',b[1:])]
            if k!='flow' and any(v not in (0,HI) for v in out):raise ValueError
        elif b!=(DONE if p[:1]==b'Y' else ACK):raise ValueError
    return out

def trial(n,k,seed,events,cad):
    x,f=initialize(n,k)
    cfg=setup(n,k)
    w,body=cfg[:2]
    g=[(0,0,0,0)]*n**2
    last=[0]*n**2
    for t,e in enumerate(events):
        old=graph(n,k,f)
        changed=[i for i,v,a in e if (v,a)!=(x[i],f[i])]
        ids,r,reset=plan(n,k,t,e,x,f)
        adj=graph(n,k,f)
        cone=closure([u+v for u,v in zip(old,adj)],changed)
        g=g.copy()
        for i in ids:g[i]=(0,f[i]*U,0,x[i])
        read=(t+1)%cad==0
        pk=packets(n,cfg,t,x,f,ids,r,read)
        words=body*r
        j=dict(n=n,kind=k,route='joint',cold=t==0,grid=g,loads=ids,weights=w,
               words=words,seam=0,memory=body,packets=pk,
               offset=[seed,cad,t,len(changed),len(cone),r,int(reset)])
        states=[]
        for word in words:
            g=step(g,n,w,word);states.append(g)
        expected=oracle(n,k,x,f)
        assert [v[0] for v in g]==expected
        diff={i for i,a in enumerate(last) if a!=expected[i]}
        assert diff<=cone
        j['offset'].append(len(diff));last=expected
        b=[DONE if p[:1]==b'Y' else ACK for p in pk]
        if read:b[-1]+=raw(g)
        assert consume(n,k,pk,b)==(expected if read else [])
        yield j,states,b

def jobs_for_test(n):
    for side,k,seed,e in cases():
        if n==side:
            for cad in (1,4):yield from trial(n,k,seed,e,cad)
