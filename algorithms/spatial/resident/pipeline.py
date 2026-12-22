"""Offline A04 descriptors. No driver. Prefix and detail have distinct certificates."""
from pathlib import Path
from struct import pack,iter_unpack
from random import Random
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from model import Program,step,sat,encode,decode,LO,HI,U,NORTH
from check import raw

MASK,ADD,COPY,SUB=0x44a,0x4e8,0x42b,0x4b9
DEPOSIT=ADD | (3<<8)
KINDS=('integrate','detail')
ROUTES=('checkpoint','staged','batch','flat')

def require(ok):
    if not ok: raise ValueError('invalid offline job or frame')

def inputs(n):
    rng=Random(40400+n)
    yield [U]+[0]*(n*n-1)
    yield [[HI,LO,1,0,-1][i%5] for i in range(n*n)]
    yield [rng.randint(LO,HI) for _ in range(n*n)]

def spec(n,kind,x):
    """Independent row serial recurrence or two explicit sweeps."""
    bound=lambda v:max(-2147483648,min(2147483647,v))
    if kind=='integrate':
        v=[]; y=[]
        for i,a in enumerate(x):
            v.append(bound(a+(v[i-n] if i>=n else 0)))
            y.append(bound(v[i]+(y[i-n] if i>=n else 0)))
        return v,y
    def blur(z):
        return [sum(z[(i+di)%n*n+(j+dj)%n]//4
                    for di,dj in ((1,0),(0,-1),(-1,0),(0,1)))
                for i in range(n) for j in range(n)]
    t=blur(x)
    return t,[bound(a-b) for a,b in zip(x,blur(t))]

def stages(n,kind):
    require(n in (2,7) and kind in KINDS)
    if kind=='detail':
        return (COPY,SUB),[(0,1,1)],[(1,1,1)]
    return (MASK,ADD,MASK,DEPOSIT),([(0,2,n-2)] if n>2 else [])+[(2,2,1)],[(0,2,n-1)]

def expand(mem,ds):
    require(1<=len(mem)<=512 and 1<=len(ds)<=16)
    out=[]
    for off,length,k in ds:
        require(0<=off and length>=1 and off+length<=len(mem) and 1<=k<=65535)
        out.extend(mem[off:off+length]*k)
    return tuple(out)

def command(w):
    # A01 encoder is phase-only. Admit exactly one additional destination.
    dst=(w>>8)&3
    op,a,b,m=decode(w&~0x300)
    require(w in (MASK,ADD,DEPOSIT,COPY,SUB) and w==encode(op,a,b,m)+(dst<<8))
    return dst

def trace(job):
    g=job['grid']
    for w in job['words']:
        dst=command(w)
        h=step(g,job['n'],job['weights'],w&~0x300)
        if dst==3:
            h=[(old[0],f,c,y) for old,(y,f,c,_) in zip(g,h)]
        g=h
        yield g

def build(n,kind,x,route,cold):
    mem,a,b=stages(n,kind)
    require(route in ROUTES and len(x)==n*n and all(type(v)==int and LO<=v<=HI for v in x))
    weights=NORTH if kind=='integrate' else (U//4,)*4
    g=[(v,U if kind=='integrate' and i<n*(n-1) else 0,0,v) for i,v in enumerate(x)]
    words=expand(mem,a+b)
    for w in mem: command(w)
    B,L,Q,*_=Program('',n,weights,g,(MASK,),1).packets()
    upload=words if route=='flat' else mem
    require(len(upload)<=512)
    P=b'P'+pack('>H',len(upload))+b''.join(pack('>I',w) for w in upload)
    desc=lambda t:pack('>BHHHH',0,1,*t)
    Y=lambda ds:b'Y'+bytes([len(ds)])+b''.join(map(desc,ds))
    packets=[B,P] if cold else []
    if route=='flat':
        packets+=[b'Z'+L[1:2]+desc((0,len(words),1))+L[2:]]
    elif route=='batch':
        packets+=[L,Y(a+b),Q]
    else:
        packets+=[L,Y(a)]+([Q] if route=='checkpoint' else [])+[Y(b),Q]
    return dict(n=n,kind=kind,route=route,cold=cold,grid=g,weights=weights,
                words=words,seam=len(expand(mem,a)),memory=upload,packets=packets)

def frames(j,states):
    obs=iter(([states[j['seam']-1]] if j['route']=='checkpoint' else [])+[states[-1]])
    return [(bytes.fromhex('00010004') if p[:1] in (b'Z',b'Y') else b'\x06')+
            (raw(next(obs)) if p[:1] in (b'Q',b'Z') else b'') for p in j['packets']]

def observe(j,replies):
    grids=[]
    for p,r in zip(j['packets'],replies,strict=True):
        header=bytes.fromhex('00010004') if p[:1] in (b'Z',b'Y') else b'\x06'
        size=16*j['n']**2 if p[:1] in (b'Q',b'Z') else 0
        require(r.startswith(header) and len(r)==len(header)+size)
        if size:
            g=list(iter_unpack('>4i',r[len(header):]))
            for old,(v,f,c,b) in zip(j['grid'],g):
                require(f==old[1])
                if j['kind']=='detail': require(b==old[3])
            grids.append(g)
    require(len(grids)==1+int(j['route']=='checkpoint'))
    projection=[]
    if len(grids)==2:
        lane=3 if j['kind']=='integrate' else 0
        projection.append([t[lane] for t in grids[0]])
    projection.append([t[0] for t in grids[-1]])
    return projection

class Lease:
    # Offline only. Fresh verified idle ownership is an external precondition.
    def __init__(self,n,kind,route):
        self.target=(n,kind,route)
        self.invalidate()
        self.live=True

    def invalidate(self):
        self.live=False
        self.key=None

    def replay(self,x,replies):
        require(self.live)
        self.live=False
        n,k,r=self.target
        j=build(n,k,x,r,self.key is None)
        key=(self.target,j['weights'],j['memory'],0x04010003)
        require(self.key is None or self.key==key)
        answer=observe(j,replies)
        self.key=key
        self.live=True
        return j,answer

if __name__=='__main__':
    for k in KINDS:
        j=build(7,k,next(inputs(7)),'flat',True)
        gs=list(trace(j))
        out=observe(j,frames(j,gs))[0]
        assert out==spec(7,k,next(inputs(7)))[1]
        print(k,[hex(w) for w in j['words']], 'first column',out[::7])
