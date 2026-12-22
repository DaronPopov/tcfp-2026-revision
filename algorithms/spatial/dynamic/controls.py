"""Adversarial comparisons, bounded Boolean obligations and equality rejection."""
from measure import *
from model import sat
from itertools import product
import hashlib, subprocess

def fail(fn,*args):
    try:fn(*args)
    except (ValueError,AssertionError):return
    raise AssertionError('accepted invalid case')

def check(n):
    x,f=initialize(n,'reach')
    x[0]=HI
    g=[(0,U*a,0,b) for a,b in zip(f,x)]
    def sim(g,w,t):
        for _ in range(t):
            g=step(step(g,n,w,0x44a),n,w,0x4e8)
        return [v[0] for v in g]
    w=setup(n,'reach')[0]
    want=oracle(n,'reach',x,f)
    assert sim(g,w,n)==sim(g,w,n+1)==want and sim(g,w,n-1)!=want
    assert sim(g,NORTH,n)!=want
    assert sim([(p,0,u,b) for p,a,u,b in g],w,n)!=want
    assert sim([(p,a,-999,b) for p,a,u,b in g],w,n)==want
    # Removing a sole source from an established ring by just zeroing one site.
    old=[(HI if i%n==0 and i else 0,U,0,0) for i in range(n*n)]
    for _ in range(n):old=step(old,n,NORTH,0x4e8)
    assert any(p for p,*_ in old)
    assert not any(oracle(n,'ring',[0]*n**2,[1]*n**2))
    print(n,'stale after local delete',sum(p!=0 for p,*_ in old),'true, reference zero')
    assert sat(HI+1)==HI and sat(sat(HI+1)-1)!=sat(HI+(1-1))
    assert all(k//2==k for k in [-1,0])
    assert neighbors(n,0)[0]==n*(n-1) and ((neighbors(n,0)[0]==neighbors(n,0)[1])==(n==2))
    fail(plan,n,'reach',1,[(0,1,1)],x,f)
    fail(plan,n,'reach',1,[(n-1,0,1)],x,f)
    # Two sources with alternate justifications. Losing one preserves the merge.
    if n==7:
        z=[0]*49;z[1]=z[n]=HI
        h=oracle(n,'reach',z,f);z[1]=0
        assert h[n+1]==oracle(n,'reach',z,f)[n+1]==HI
    print(n,'short, excess, weights, cut, stale coupling, range and alias controls OK')

def smt(n):
    # Boolean north ring. New arbitrary seeds from cleared phases.
    lines=['(set-logic QF_UF)','(set-option :timeout 10000)']
    for i in range(n):lines.append(f'(declare-const b{i} Bool)')
    for t in range(n+1):
        for i in range(n):
            term='false' if not t else f'(or b{i} x{t-1}_{(i-1)%n})'
            lines.append(f'(define-fun x{t}_{i} () Bool {term})')
    anysrc='(or '+' '.join('b'+str(i) for i in range(n))+')'
    for t in [n,n-1]:
        lines+=['(push)',f'(assert (xor x{t}_0 {anysrc}))','(check-sat)']
        if t<n:lines+=['(get-value ('+' '.join('b'+str(i) for i in range(n))+'))']
        lines+=['(pop)']
    source='\n'.join(lines)
    result=subprocess.check_output(['z3','-in'],input=source,text=True,timeout=15)
    assert result.splitlines()[:2]==['unsat','sat']
    print(n,hashlib.sha256(source.encode()).hexdigest(),result.strip())

def equality(labels,cycle,pin):
    # Edge i means p[next] - p[i] = label. p0 = 0. Optional terminal pin.
    out=[0]
    for v in labels[:len(labels)-int(cycle)]:out.append(out[-1]+v)
    if cycle and out[-1]+labels[-1]!=0 or pin is not None and pin!=out[-1]:return None
    return out

for n in (2,7):
    check(n);smt(n)
    for cycle in (False,True):
        label=[1]*(n-1)+([-n+1] if cycle else [])
        for change,pin in [(0,None),(1,n-1),(1,None),(0,n-1),(0,n-1)]:
            label[0]=1+change
            got=equality(label,cycle,pin)
            ok=(not cycle or sum(label)==0) and (pin is None or pin==sum(label[:n-1]))
            assert (got is not None)==ok
            print('equality',n,cycle,change,pin,got)
for n,k,seed,cad,e,rows in records():
    frames=[list(map(bytes.fromhex,r['responses'])) for r in rows]
    expected=app(n,k,cad,e,frames)
    for t,row in enumerate(frames):
        for i,b in enumerate(row):
            row[i]=b[:-1];fail(app,n,k,cad,e,frames);row[i]=b
    if cad==1:
        # Plausible stale observations can pass parser. Independent ledger catches them.
        frames[1][-1]=frames[0][-1]
        assert app(n,k,cad,e,frames)[1]!=expected[1]
        fail(app,n,k,cad,e[:1]+[[]]+e[2:],frames)
print('All truncated replies rejected. Stale Q passes parser and fails oracle. Dropped update fails response ledger.')
