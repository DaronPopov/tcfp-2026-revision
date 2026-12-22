"""Raw-word command model, restricted to the admitted templates."""
from dataclasses import dataclass
from struct import pack

U, LO, HI = 65536, -2**31, 2**31-1
MASK, COPY, INC, DIRECT, SWAP = 0x44a, 0x42b, 0x4c8, 0x4e8, 0x4b8
BASE = (MASK, COPY, INC)
NORTH = (U,0,0,0)
WEST = (0,0,0,U)

def sat(x):
    return min(HI,max(LO,x))

def encode(op,a,b,micro=1):
    if op not in range(5) or not (0 <= a < 4 and 0 <= b < 4 and micro in (0,1)):
        raise ValueError('operand')
    return 1024 | b<<6 | a<<4 | micro<<3 | op

def decode(w):
    op,a,b,m = w&7,(w>>4)&3,(w>>6)&3,(w>>3)&1
    if encode(op,a,b,m)!=w or (not m and w not in (0x401,0x442)):
        raise ValueError('outside subset')
    return op,a,b,m

def neighbors(n,i):
    r,c=divmod(i,n)
    return ((i-n)%(n*n),(i+n)%(n*n),r*n+(c+1)%n,r*n+(c-1)%n)

def step(g,n,weights,w):
    op,a,b,m=decode(w)
    out=[]
    for i,(p,f,c,bias) in enumerate(g):
        if any(weights) or not m:
            c=0
            for j,k in zip(neighbors(n,i),weights,strict=True):
                c=sat(c+sat(g[j][0]*k//U))
        t=p,f,c,bias
        x,y=t[a],t[b]
        if op==4:
            q=(abs(x)*U//abs(y))*(-1 if (x<0) != (y<0) else 1) if y else (LO if x<0 else HI)
        else:
            q=(x+y,x-y,x*y//U,x)[op]
        q=sat(q)
        if not m:
            q=sat(sat(q+c)+bias)
            if w!=0x442:
                f=p
        out.append((q,f,c,bias))
    return out

@dataclass
class Program:
    name: str
    n: int
    weights: tuple
    grid: list
    words: tuple
    repeat: int

    def trace(self):
        g=self.grid
        for w in self.words*self.repeat:
            g=step(g,self.n,self.weights,w)
            yield g

    def packets(self):
        assert self.n in (2,7) and len(self.grid)==self.n**2
        assert 1<=len(self.words)<=512 and 1<=self.repeat<=65535
        for word in self.words:
            decode(word)
        regs=[(29,0x04010003),*enumerate(self.weights,7),(11,0),(13,0)]
        addr=bytes(16*r+c for r in range(self.n) for c in range(self.n))
        read=b'Q'+bytes([len(addr)])+addr
        return [b'B\x07'+b''.join(pack('>Bi',a,x) for a,x in regs),
                b'L'+bytes([len(addr)])+b''.join(pack('>B4i',i,*t) for i,t in zip(addr,self.grid)),
                read,b'P'+pack('>H',len(self.words))+b''.join(pack('>I',w) for w in self.words),
                b'Y'+pack('>BBHHHH',1,0,1,0,len(self.words),self.repeat),read]

def controls(n):
    for name in ('prefix','row','broadcast','half','mixed','alias'):
        g=[]
        for i in range(n*n):
            r,c=divmod(i,n)
            k=c if name=='row' else r
            t=(17,U if k<n-1 else 0,-33,(HI,1,-1,LO,3)[i%5])
            if name=='broadcast':
                t=(0,0,19,c+1 if not r else 0)
            if name=='half':
                t=(-(i%2),U//2,11,0)
            if name=='mixed':
                t=(i-1,0 if i%2==0 else U,0,0)
            if name=='alias':
                t=(i,0,0,0)
            g.append(t)
        weights={'row':WEST,'half':(0,)*4,'alias':(U,-U,0,0)}.get(name,NORTH)
        words={'broadcast':(0x401,),'half':(0x442,),'mixed':(0x44c,),'alias':(COPY,)}.get(name,BASE)
        p=Program(name,n,weights,g,words,1 if name in ('mixed','alias') else n)
        y=list(p.trace())[-1]
        if name in ('prefix','row'):
            for i,t in enumerate(y):
                j=i%n if name=='row' else i//n
                s=0
                for k in range(j,-1,-1):
                    s=sat(s+g[i-k*(1 if name=='row' else n)][3])
                assert t[0]==s
        if name=='broadcast':
            assert all(t[0]==i%n+1 for i,t in enumerate(y))
        if name=='half':
            assert all(t[0]==g[i][0] for i,t in enumerate(y))
        if name=='alias':
            assert all(t[0]==0 for t in y)==(n==2)
        yield p

def historical(n):
    from pathlib import Path
    from struct import iter_unpack
    import json
    def decode_packets(name,packets):
        regs,load,read,upload,launch,query=packets
        weights=tuple(v for a,v in iter_unpack('>Bi',regs[2:]) if 7<=a<=10)
        grid=[tuple(t[1:]) for t in iter_unpack('>B4i',load[2:])]
        words=tuple(x for x, in iter_unpack('>I',upload[3:]))
        p=Program('archive-'+name,n,weights,grid,words,int.from_bytes(launch[-2:]))
        assert p.packets()==packets
        return p
    if n==7:
        for name in ('golden','row','broadcast','segment','triangular'):
            lines=Path('algorithms/programs/current',name).read_text().splitlines()
            for i in range(0,len(lines),6):
                r,l,p,y,q=[bytes(map(int,x.split()[1:])) for x in lines[i+1:i+6]]
                yield decode_packets(name+str(i//6),[r,l,q,p,y,q])
    else:
        data=json.loads(Path('TCFP-H02/algorithms/2.json').read_text())
        for name in ('prefix','row','broadcast'):
            j=next(j for j,c in enumerate(data) if c['name']==name)
            c=data[j]
            p=decode_packets(name+str(j),list(map(bytes.fromhex,c['tx'])))
            assert [list(t for cell in g for t in cell) for g in p.trace()]==[r[1:] for r in c['steps']]
            yield p
