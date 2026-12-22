"""A07 v1 deterministic resident programs. No device APIs."""
from pathlib import Path
from random import Random
from struct import pack,iter_unpack
import sys,subprocess
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'moments'))
from moments import Program,NORTH,ACK,DONE,raw,trace,oracle,require,jobs

def data(n):
    r=Random(707+n)
    return [list(range(-n*n//2,-n*n//2+n*n)),
            [r.randint(-2000,2000) for _ in range(n*n)],
            [[2000,-2000,0][i%3] for i in range(n*n)]]

def launch(a,k):
    return b'Y'+pack('>BBHHHH',1,0,1,a,k,1)

def record(n,kind,route,index,g,words,seam,edits,cold,observe):
    b,l,q,p,y,_=Program('',n,NORTH,g,(0x42b,),1).packets()
    p=b'P'+pack('>H',len(words))+b''.join(pack('>I',w) for w in words)
    q=b'Q'+bytes([n])+bytes(16*(n-1)+i for i in range(n))
    pk=[b,p,l] if cold else []
    loads=list(range(n*n)) if cold else []
    if edits:
        pk.append(b'L'+bytes([len(edits)])+b''.join(pack('>B4i',i,*g[i]) for i in edits))
        loads+=edits
    pk+=([launch(0,seam),launch(seam,len(words)-seam)] if route=='staged'
         else [launch(0,len(words))])
    if observe: pk.append(q)
    j=dict(n=n,kind=kind,route=route,offset=index,grid=g,words=words,seam=seam,
           cold=cold,memory=words,weights=NORTH,packets=pk,loads=loads)
    states=list(trace(j))
    rep=[DONE if t[:1]==b'Y' else ACK for t in pk]
    if observe: rep[-1]+=raw(states[-1][-n:])
    return j,states,rep

def chain(n,x,kind,route,idx):
    require(len(x)==n*n and all(abs(v)<=2000 for v in x))
    prefix=kind=='trajectory'
    grid=[(256*v,65536 if prefix and i<n*(n-1) else 0,0,256*(v if prefix else 3))
          for i,v in enumerate(x)]
    pre=(0x44a,0x4e8)*(n-1) if prefix else (0x4c8,)
    body=next(jobs(n,[[0]],'joint'))['words']
    result=record(n,kind,route,idx,grid,pre+(0x70b,)+body,len(pre),[],True,True)
    j,h,b=result
    cols=[[sum(x[c:i*n+c+1:n]) if prefix else x[i*n+c]+3 for i in range(n)] for c in range(n)]
    assert [a[0] for a in h[len(pre)-1]]==[256*v for row in zip(*cols) for v in row]
    pairs=[(s//256,e) for e,f,u,s in iter_unpack('>4i',b[-1][1:])]
    assert pairs==oracle(cols)
    z=pack('>4sIHH',b'M061',idx,n,n)+b''.join(pack('>iq',*v) for v in pairs)
    targets=[0,-17,32767]
    out=subprocess.check_output([sys.executable,'-I',Path(__file__).resolve().parents[1]/'moments/query.py',
                   str(idx),str(n),str(n),*map(str,targets)],input=z)
    assert out==b''.join(pack('>q',sum((v-t)**2 for v in col)) for t in targets for col in cols)
    return result

def delay(n,x,density,cadence,idx):
    g=[(v*256,0,0,0) for v in x]
    # Independent tagged ring. Slot (row-tick) mod n corresponds to logical row.
    ring=x.copy()
    for t in range(8):
        edits=[] if not density else [t%n] if density==1 else list(range(n))
        for i in edits:
            v=137*(t+1)-91*i
            g[i]=(256*v,0,0,0)
            ring[(-t%n)*n+i]=v
        # At tick zero the full L includes the first replacements.
        j,h,b=record(n,'delay','joint',[idx,density,cadence,t],g,(0x42b,),0,
                     edits if t else [],t==0,(t+1)%cadence==0)
        expected=[ring[((i-t-1)%n)*n+c]*256 for i in range(n) for c in range(n)]
        assert [a[0] for a in h[-1]]==expected
        if (t+1)%cadence==0:
            assert [a[0] for a in iter_unpack('>4i',b[-1][1:])]==expected[-n:]
        yield j,h,b
        g=h[-1].copy()

def jobs_for_test(n):
    for idx,x in enumerate(data(n)):
        for kind in ['offset','trajectory']:
            for route in ['staged','joint']:
                yield chain(n,x,kind,route,idx)
        for density in (0,1,n):
            for cadence in (1,4,8):
                yield from delay(n,x,density,cadence,idx)
