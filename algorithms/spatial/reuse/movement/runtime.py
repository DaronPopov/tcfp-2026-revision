"""Offline only. Caller owns exclusive ordered session and immutable host state."""
import sys
from pathlib import Path
from struct import iter_unpack, pack
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from planner import Cache,Plan,PAIR,config,graph,plan,decode,LO,HI,sat

MODES=('full','plain','seed','fast','wire','both','priced')
ACK=b'\x06'
DONE=bytes.fromhex('00010004')

def require(ok):
    if not ok:
        raise ValueError('reject session or response')

class Prefix:
    def __init__(self,c):
        n=c.n
        require(c==config(n,'prefix') and PAIR==(0x44a,0x4e8))
        rank,parents=graph(c)
        self.ids=tuple(range(n*n))
        self.addr=bytes(16*(i//n)+i%n for i in self.ids)
        self.query=b'Q'+bytes([n*n])+self.addr
        require(all(rank[i]==i//n and parents[i]==([i-n] if i>=n else [])
                    for i in self.ids))
        require(tuple(map(decode,PAIR))==((2,0,1,1),(0,2,3,1)))
        self.c=c
        self.launch=[b'Y'+pack('>BBHHHH',1,0,1,0,2,k) for k in range(n+1)]

    def check(self,g,b):
        # g comes exclusively from signed >4i parsing. Check every local equation.
        n=self.c.n
        require(len(g)==len(b)==n*n)
        for i,(p,f,a,x) in enumerate(g):
            require(x==b[i] and f==self.c.fields[i] and
                    a==(g[i-n][0] if i>=n else 0) and p==sat(a+x))

    def fast(self,b,old,grid,priced):
        n=self.c.n
        require(len(b)==n*n and all(type(x) is int and LO<=x<=HI for x in b))
        slots=[i for i in self.ids if b[i]!=old[i]]
        h=n-slots[0]//n if slots else 0
        # Fixed incremental seed charge in ns. Endpoint avoids an entire launch.
        benefit=(15*10e9/115200 if h==1 else (940 if n==2 else 576))
        seed=not priced or benefit>=250*len(slots)
        k=max(0,h-int(seed))
        g=list(grid)
        load=bytearray([76,len(slots)])
        for i in slots:
            p,f,a,_=g[i]
            g[i]=(sat(a+b[i]) if seed else p,f,a,b[i])
            load.extend(pack('>B4i',self.addr[i],*g[i]))
        packets=([bytes(load)] if slots else [])+([self.launch[k]] if k else [])
        return Plan('seed' if seed else 'plain',slots,[],k,g,packets+[self.query])

    def route(self,p,fuse):
        # Map each returned lane block to its tile. B/P carry no tile data.
        slots=tuple(p.slots)
        if not (fuse and slots and p.rounds):
            return [(x,self.ids if x[0]==81 else ()) for x in p.packets]
        msg={x[0]:x for x in p.packets}
        z=b'Z'+msg[76][1:2]+msg[89][2:]+msg[76][2:]
        used=set(slots)
        rest=tuple(i for i in self.ids if i not in used)
        out=[(msg[k],()) for k in (66,80) if k in msg]+[(z,slots)]
        if rest:
            out.append((b'Q'+bytes([len(rest)])+bytes(self.addr[i] for i in rest),rest))
        return out

    def read(self,route,replies,b):
        result=[None]*len(self.ids)
        for (req,ids),reply in zip(route,replies,strict=True):
            header=DONE if req[0] in (89,90) else ACK
            require(reply.startswith(header) and len(reply)==len(header)+16*len(ids))
            for i,t in zip(ids,iter_unpack('>4i',reply[len(header):]),strict=True):
                require(result[i] is None)
                result[i]=t
        require(None not in result)
        self.check(result,b)
        return tuple(result)

class Session:
    """A failed/abandoned exchange consumes the lease. Reconnect externally."""
    def __init__(self,c,mode):
        require(mode in MODES)
        self.cert=Prefix(c)
        self.mode=mode
        self.state=None
        self.next=0
        self.live=True

    def invalidate(self):
        self.live=False
        self.state=None

    def exchange(self,v,b,transport,stale=False):
        require(self.live)
        self.live=False
        require(v==self.next)
        b=tuple(b)
        c=self.cert.c
        old,cache=self.state or (None,None)
        if stale and cache:
            cache=Cache(c,v-2,cache.grid)
        if self.mode in ('fast','both','priced') and cache and cache.version==v-1 and cache.cfg==c:
            p=self.cert.fast(b,old,cache.grid,self.mode=='priced')
        else:
            policy=self.mode if self.mode in ('full','plain') else 'seed'
            p=plan(c,v-1,old,b,cache,policy)
        route=self.cert.route(p,self.mode in ('wire','both','priced'))
        replies=transport(p,route)
        g=self.cert.read(route,replies,b)
        self.state=b,Cache(c,v,g)
        self.next+=1
        self.live=True
        return g
