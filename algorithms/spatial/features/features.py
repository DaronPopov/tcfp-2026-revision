"""A05 v1. Offline signed channel screening. Requires Python assertions for audits."""
from pathlib import Path
from random import Random
from struct import pack,iter_unpack
import os,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'resident'))
from pipeline import require,Program,NORTH,U,MASK,ADD,HI,step,encode,decode,raw
from check import sha

MASKED=os.environ.get('A05_MASKED','0')=='1'
ROOT=Path('research/features')/('masked' if MASKED else '.')
SQUARE=encode(2,0,0)|768
READ=encode(3,3,0)
ACK=b'\x06'
DONE=bytes.fromhex('00010004')

def dataset(d,t,kind):
    r=Random(50500+d*100+t)
    if kind=='fixture':
        require((d,t)==(8,8))
        return [[0]*8,[512]*8,[-512]*8,[512,-512]*4,[-32768]*8,
                [32767,-32768,32767]+[0]*5,[0]*7+[-1],[1,0,-1,0]*2]
    if kind=='dense':
        return [[r.randint(-32768,32767) for _ in range(t)] for _ in range(d)]
    require(kind in ('sparse','mixed'))
    wave=[r.choice([-2048,2048]) for _ in range(t)]
    stride=8 if kind=='sparse' else 2
    return [[(wave[j]*(-1 if c%3 else 1)+r.randint(-50,50) if c%stride==0
             else (0 if c%5==0 or j%7==0 else r.randint(-8,8)))
             for j in range(t)] for c in range(d)]

def cases():
    yield 'fixture',dataset(8,8,'fixture')
    for d,t in [(15,13),(65,29),(257,29)]:
        for k in ('sparse','mixed','dense'):
            yield k+str(d),dataset(d,t,k)

def shape(x):
    require(x and all(type(col) is list and len(col)==len(x[0]) for col in x))
    require(1<=len(x)<=257 and 1<=len(x[0])<=29 and
            all(type(v) is int and -32768<=v<=32767 for col in x for v in col))
    return len(x),len(x[0])

def jobs(n,x):
    d,t=shape(x)
    require(n in (2,7))
    words=(SQUARE,READ)+((MASK,ADD) if MASKED else (ADD,))*(n-1)
    assert tuple(map(decode,[w&~768 for w in words]))[:2]==((2,0,0,1),(3,3,0,1))
    for c in range(0,d,n):
        for a in range(0,t,n):
            count=min(n,d-c)
            g=[(256*x[c+j][a+i] if c+j<d and a+i<t else 0,
                U if MASKED and i<n-1 else 0,0,0) for i in range(n) for j in range(n)]
            B,L,_,_,Y,_=Program('',n,NORTH,g,(MASK,),1).packets()
            P=b'P'+pack('>H',len(words))+b''.join(pack('>I',w) for w in words)
            Y=b'Y'+pack('>BBHHHH',1,0,1,0,len(words),1)
            Q=b'Q'+bytes([count])+bytes(16*(n-1)+j for j in range(count))
            cold=(a==c==0)
            p=([B,P] if cold else [])+[L,Y,Q]
            yield dict(n=n,kind='energy',route='flat',cold=cold,grid=g,weights=NORTH,
                       words=words,seam=2,memory=words,packets=p,offset=(c,a))

def trace(j):
    g=j['grid']
    for w in j['words']:
        h=step(g,j['n'],NORTH,w&~768)
        if w==SQUARE:
            h=[(prev[0],f,c,v) for prev,(v,f,c,_) in zip(g,h)]
        yield h
        g=h

def fixture(j,states):
    count=j['packets'][-1][1]
    n=j['n']
    return ([ACK,ACK] if j['cold'] else [])+[ACK,DONE,ACK+raw(states[-1][-n:][:count])]

def bounds(n,x,frames):
    d,t=shape(x)
    lo=[0]*d
    hi=[0]*d
    for j,(req,rep) in zip(jobs(n,x),frames,strict=True):
        require(req==j['packets'])
        c,a=j['offset']
        count=min(d-c,n)
        require(rep[:-1]==([ACK,ACK] if j['cold'] else [])+[ACK,DONE])
        require(rep[-1][:1]==ACK and len(rep[-1])==1+16*count)
        for i,(p,f,u,b) in enumerate(iter_unpack('>4i',rep[-1][1:]),c):
            last=x[i][a+n-1] if a+n<=t else 0
            require(f==0 and b==last**2 and 0<=u and p==min(HI,u+b))
            lo[i]=min(HI,lo[i]+p)
            hi[i]+=p if p<HI else min(t-a,n)*2**30
    return lo,hi

def reference(x):
    d,t=shape(x)
    energies=[sum(v*v for v in col) for col in x]
    k=t*512**2
    ans=bytes(int(i<j and abs(sum(a*b for a,b in zip(u,v)))>=k)
              for i,u in enumerate(x) for j,v in enumerate(x))
    return energies,ans

def schedule(u,k):
    order=sorted(range(len(u)),key=lambda i:(-u[i],i))
    end=len(u)
    for a,i in enumerate(order):
        while end>a+1 and u[i]*u[order[end-1]]<k*k: end-=1
        if end<=a+1: break
        for b in range(a+1,end):
            yield tuple(sorted((i,order[b])))

def audit(x,lo,u,tasks=None):
    d,t=shape(x); k=t*512**2
    energy,oracle=reference(x)
    require(lo==[min(HI,e) for e in energy] and all(e<=v for e,v in zip(energy,u,strict=True)))
    if tasks is None: tasks=list(schedule(u,k))
    want={(i,j) for i in range(d) for j in range(i+1,d) if u[i]*u[j]>=k*k}
    require(len(tasks)==len(want) and set(tasks)==want)
    result=bytearray(d*d)
    for i,j in tasks:
        result[i*d+j]=sum(a*b for a,b in zip(x[i],x[j]))**2>=k*k
    require(result==oracle)
    return len(tasks),sum(result)

if __name__=='__main__':
    x=dataset(8,8,'fixture')
    for n in (2,7):
        f=[(j['packets'],fixture(j,list(trace(j)))) for j in jobs(n,x)]
        l,u=bounds(n,x,f)
        print(n,'side, energy',l,'candidate pairs and accepted edges',audit(x,l,u))
