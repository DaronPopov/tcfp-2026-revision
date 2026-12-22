"""Offline A06. Program memory contains both phases, even on separate launches."""
from pathlib import Path
from struct import pack, iter_unpack
from random import Random
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'features'))
from features import (dataset,shape,require,NORTH,Program,MASK,SQUARE,READ,ADD,
                      ACK,DONE,raw,step,decode,encode)

routes=('fresh','staged','joint')
def inputs():
    yield 'fixture',[[0]*8,[16384]*8,[-16384]*8,[1,-1]*4,[0]*7+[1],
                     list(range(-4,4)),[16384,-16384]*4,[-1,0,1,7,6,5,4,3]]
    rng=Random(606)
    yield 'dense',[[rng.randint(-16384,16384) for _ in range(29)] for _ in range(65)]
    yield 'sparse',dataset(257,29,'sparse')

def jobs(n,x,route):
    d,t=shape(x)
    require(n in (2,7) and route in routes and all(abs(k)<=16384 for row in x for k in row))
    fresh=route=='fresh'
    words=((ADD,)*(n-1)+(SQUARE,READ)+(ADD,)*(n-1) if fresh else
           (0x50a,)+(ADD,)*(n-2)+(0x7e8,0x41b)+(0x468,)*(n-1))
    for w in words:
        require(encode(*decode(w&~768))|(w&768)==w)
    seam=n-int(fresh)
    def launch(i,k): return b'Y'+pack('>BBHHHH',1,0,1,i,k,1)
    for c in range(0,d,n):
        for a in range(0,t,n):
            count=min(n,d-c)
            g=[]
            for i in range(n):
                for j in range(n):
                    u=256*x[c+j][a+i] if c+j<d and a+i<t else 0
                    g.append((u,0,0,u))
            B,L,*_=Program('',n,NORTH,g,(MASK,),1).packets()
            P=b'P'+pack('>H',len(words))+b''.join(pack('>I',w) for w in words)
            Q=b'Q'+bytes([count])+bytes(16*(n-1)+j for j in range(count))
            cold=a==c==0
            body=([launch(0,2*n)] if route=='joint' else
                  [launch(0,seam)]+([Q,L] if fresh else [])+[launch(seam,2*n-seam)])
            yield dict(n=n,kind='moments',route=route,cold=cold,grid=g,weights=NORTH,
                       words=words,seam=seam,memory=words,offset=(c,a),
                       packets=([B,P] if cold else [])+[L]+body+[Q])

def trace(j):
    g=j['grid']
    for i,w in enumerate(j['words']):
        if i==j['seam'] and j['route']=='fresh': g=j['grid']
        h=step(g,j['n'],j['weights'],w&~768)
        dst=w>>8&3
        if dst:
            require(dst in (1,3))
            h=[(old[0],p if dst==1 else f,c,p if dst==3 else b)
               for old,(p,f,c,b) in zip(g,h)]
        yield h
        g=h

def replies(j,states):
    def read(state): return ACK+raw(state[-j['n']:][:j['packets'][-1][1]])
    out=([ACK,ACK] if j['cold'] else [])+[ACK,DONE]
    if j['route']=='fresh': out.extend([read(states[j['seam']-1]),ACK])
    if j['route']!='joint': out.append(DONE)
    return out+[read(states[-1])]

def merge(n,x,route,frames):
    d,t=shape(x)
    s,e=[0]*d,[0]*d
    for j,(req,rep) in zip(jobs(n,x,route),frames,strict=True):
        require(req==j['packets'] and len(req)==len(rep))
        c,a=j['offset']
        for p,b in zip(req,rep):
            if p[:1]==b'Q': require(len(b)==1+16*p[1] and b[:1]==ACK)
            else: require(b==(DONE if p[:1]==b'Y' else ACK))
        fresh=route=='fresh'
        if fresh: first=list(iter_unpack('>4i',rep[-4][1:]))
        for i,(p,f,u,b) in enumerate(iter_unpack('>4i',rep[-1][1:]),c):
            last=x[i][a+n-1] if a+n<=t else 0
            v=first[i-c][0] if fresh else b
            require(v%256==0 and abs(v)<=256*n*16384 and 0<=p<=n*16384**2)
            require((b if fresh else f)==last**2 and 0<=u and p==u+last**2)
            s[i]+=v//256
            e[i]+=p
    return list(zip(s,e))

def oracle(x):
    return [(sum(row),sum(k*k for k in row)) for row in x]
