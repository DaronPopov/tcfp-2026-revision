"""Independent boundary and protocol controls for the terminal-only schedule."""
from features import *
assert __debug__ and not MASKED

def reject(f):
    try:
        f()
    except ValueError:
        return
    raise AssertionError('validator failed to reject')

for n in (2,7):
    x=dataset(8,8,'fixture')
    data=[(j['packets'],fixture(j,list(trace(j)))) for j in jobs(n,x)]
    for idx,offset in ((0,6),(0,11),(1,6)):
        req,rep=data[0]
        changed=req.copy()
        bad=bytearray(changed[idx])
        bad[offset]^=1
        changed[idx]=bytes(bad)
        reject(lambda:bounds(n,x,[(changed,rep)]+data[1:]))
    reject(lambda:bounds(n,x[::-1],data))
    reject(lambda:bounds(n,x,data[::-1]))
    reject(lambda:bounds(n,x,data[:-1]))
    # Sum of repeated impulse must change when the horizon is too long.
    j=next(jobs(n,[[0]*(n-1)+[1]]))
    j['words']+=(ADD,)
    assert list(trace(j))[-1][-n][0]==2
    # Vary old coupling and the entire unused field without changing the answer.
    for block in jobs(n,x):
        target=[z[0] for z in list(trace(block))[-1]]
        block['grid']=[(p,-U,HI,b) for p,f,c,b in block['grid']]
        assert target==[z[0] for z in list(trace(block))[-1]]
    # Switching taps produces wrong answers, detectable in the independent model.
    # Use a nonterminal impulse to separate orientation unambiguously.
    j=next(jobs(n,[[1]+[0]*(n-1)]))
    g=j['grid']
    for w in j['words']:
        h=step(g,n,(0,0,0,U),w&~768)
        if w==SQUARE:h=[(z[0],f,c,p) for z,(p,f,c,b) in zip(g,h)]
        g=h
    assert g[-n][0]==0 and list(trace(j))[-1][-n][0]==1
    print(n,'mode, north, program, channel reversal, block reversal, dropped block rejected')
    print(n,'overrun impulse 2 vs 1, wrong tap 0 vs 1, nuisance lanes ignored')
