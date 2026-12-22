"""Bounded search over exact handoff templates and offline failure tests."""
from pipeline import *
import json,subprocess
from itertools import product
from hashlib import sha256

def reject(f):
    try: f()
    except ValueError: return
    raise AssertionError('mutation escaped check')

def search(n):
    # Deliberately adversarial sensitivity probe. No held grids used for selection.
    x=[U]+[0]*(n*n-1)
    v,y=spec(n,'integrate',x)
    hit=[]
    for a,b,way in product(range(1,n+1),range(1,n+1),('deposit','copy','drop')):
        j=build(n,'integrate',x,'flat',True)
        j['words']=(MASK,ADD)*(a-1)+(MASK,DEPOSIT if way=='deposit' else ADD)
        g=list(trace(j))[-1]
        if way=='copy':
            # 070b = copy phase to bias, with the normal fresh coupling sample.
            g=[(p,f,c,p) for p,f,c,_ in step(g,n,NORTH,0x40b)]
        if [t[3] for t in g]!=v: continue
        j.update(grid=g,words=(MASK,ADD)*b)
        if [t[0] for t in list(trace(j))[-1]]==y:
            hit.append((2*(a+b)+int(way=='copy'),a,b,way))
    assert min(hit)==(4*(n-1),n-1,n-1,'deposit')
    print(n,'impulse search',3*n*n,'accepted',sorted(hit))

def trials(n):
    xs=list(inputs(n))+[[u]*n**2 for u in (LO,HI,0,1,-1)]
    if n==2: xs.extend(list(x) for x in product((-1,0,1),repeat=4))
    for kind in KINDS:
        for x in xs:
            j=build(n,kind,x,'flat',True)
            gs=list(trace(j))
            z,t=spec(n,kind,x)
            lane=3 if kind=='integrate' else 0
            assert [u[lane] for u in gs[j['seam']-1]]==z
            assert [u[0] for u in gs[-1]]==t
            # Stale injected coupling is overwritten immediately.
            j['grid']=[(p,f,HI,b) for p,f,_,b in j['grid']]
            assert list(trace(j))==gs
        print(n,kind,'model cases',len(xs),'distinct',len(set(map(tuple,xs))))
    # Sign, orientation and destruction controls.
    x=xs[0]
    for change in ('short','lost','west','wrap','bias'):
        j=build(n,'integrate',x,'flat',True)
        if change=='short': j['words']=j['words'][:-2]
        if change=='lost': j['words']=tuple(ADD if w==DEPOSIT else w for w in j['words'])
        if change=='west': j['weights']=(0,0,0,U)
        if change=='wrap':
            x2=[U]*len(x)
            j=build(n,'integrate',x2,'flat',True)
            j['grid']=[(p,U,c,b) for p,f,c,b in j['grid']]
        if change=='bias': j['grid']=[(p,f,c,0) for p,f,c,b in j['grid']]
        got=[t[0] for t in list(trace(j))[-1]]
        want=spec(n,'integrate',x2 if change=='wrap' else x)[1]
        assert got!=want
        i=next(i for i in range(len(x)) if got[i]!=want[i])
        print(n,change,'site',i,'expected/actual',want[i],got[i])
    assert spec(n,'detail',[-1]*n**2)[1]==[3]*n**2
    assert all(z//2==z for z in (-1,0))
    assert sat(sat(HI+1)-1)==HI-1!=sat(HI+sat(1-1))
    assert len(expand((ADD,)*512,[(511,1,1)]*16))==16
    for count,ds in [(513,[(0,1,1)]),(1,[(0,1,1)]*17),(1,[(1,1,1)]),
                     (1,[(0,0,1)]),(1,[(0,1,0)]),(1,[(0,1,65536)])]:
        reject(lambda:expand((ADD,)*count,ds))
    reject(lambda:command(ADD|256))

def check_replies():
    records=list(map(json.loads,Path('research/resident/rtl.jsonl').read_text().splitlines()))
    count=0
    for n,k,r in product((2,7),KINDS,ROUTES):
        session=Lease(n,k,r)
        jobs=[z for z in records if (z['n'],z['kind'],z['route'])==(n,k,r)]
        for x,z in zip(inputs(n),jobs,strict=True):
            replies=list(map(bytes.fromhex,z['responses']))
            j,out=session.replay(x,replies)
            assert [p.hex() for p in j['packets']]==z['requests']
            assert out==list(spec(n,k,x))[-len(out):]
            for i,a in enumerate(replies):
                for broken in [a[:-1],bytes([a[0]^1])+a[1:]]:
                    reject(lambda:observe(j,replies[:i]+[broken]+replies[i+1:]))
                    count+=1
        session.key=('stale',)
        reject(lambda:session.replay(x,replies))
        reject(lambda:session.replay(x,replies))
        s=Lease(n,k,r)
        reject(lambda:s.replay(x,[]))
        assert not s.live
        s=Lease(n,k,r)
        s.invalidate()
        reject(lambda:s.replay(x,replies))
        first=jobs[0]
        s=Lease(n,k,r)
        fresh=list(map(bytes.fromhex,first['responses']))
        j,_=s.replay(next(inputs(n)),fresh)
        assert j['cold']
        # A well-framed wrong phase is outside transport assurance. Audit catches it.
        t=bytearray(fresh[-1]); t[-13]^=1
        assert observe(j,fresh[:-1]+[bytes(t)])[-1]!=spec(n,k,next(inputs(n)))[1]
    print('bad frame checks',count,'lease failure and cold restart groups',16)

def symbolic():
    # 35 bits encompass four widened signed words. Can any partial sum clip?
    terms=['((_ sign_extend 3) (bvashr x%d (_ bv2 32)))'%i for i in range(4)]
    v='(_ bv0 35)'
    checks=[]
    for x in terms:
        v=f'(bvadd {v} {x})'
        checks.append(f'(or (bvslt {v} ((_ sign_extend 3) #x80000000)) (bvsgt {v} (_ bv2147483647 35)))')
    query='(set-logic QF_BV)\n'+''.join(f'(declare-const x{i} (_ BitVec 32))\n' for i in range(4))
    query+='(assert (or '+' '.join(checks)+'))\n(check-sat)\n'
    ans=subprocess.check_output(['z3','-T:10','-in'],input=query,text=True,timeout=15).strip()
    print('quarter prefix overflow',sha256(query.encode()).hexdigest(),ans)
    assert ans=='unsat'

assert __debug__
for n in (2,7): search(n); trials(n)
check_replies()
symbolic()
