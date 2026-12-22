from study import *
from itertools import product
from model import sat

def reject(fn,*args):
    try: fn(*args)
    except ValueError: return
    raise AssertionError('accepted mutation')

for n in (2,7):
    x=[list(range(1,n+1))]
    j=next(jobs(n,x,'joint'))
    w=j['words']
    def works(j):
        p,f,u,b=list(trace(j))[-1][-n]
        return (p,b)==(oracle(x)[0][1],256*sum(x[0]))
    for dst,src,operand,depth in product((0,1,3),range(4),range(4),range(n-2,n+1)):
        words=w[:n-1]+(ADD|(dst<<8),encode(3,src,0))+(encode(0,2,operand),)*depth
        ok=works(dict(j,words=words))
        print(n,dst,src,operand,depth,int(ok))
    for bad in [dict(j,weights=(0,0,0,65536)),dict(j,words=w[1:]),
                dict(j,words=w[:-1]),dict(j,words=w+(w[-1],))]:
        assert not works(bad)
    for k in product((-16384,-1,0,1,16384),repeat=2):
        y=[list(k)]
        h=next(jobs(n,y,'joint'))
        stale=dict(h,grid=[(p,17,-700,b) for p,f,u,b in h['grid']])
        assert list(trace(stale))==list(trace(h))
        assert merge(n,y,'joint',[(h['packets'],replies(h,list(trace(h))))])==oracle(y)
    rep=replies(j,list(trace(j)))
    for i in range(len(rep)):
        bad=rep.copy()
        bad[i]=bad[i][:-1]
        reject(construct,n,x,'joint',[bad],1)
        req=j['packets'].copy()
        req[i]=req[i][:-1]+bytes([req[i][-1]^1])
        reject(merge,n,x,'joint',[(req,rep)])
    for frames in ([],[rep,rep]): reject(construct,n,x,'joint',frames,1)
    reject(list,jobs(n,[[16385]],'joint'))
    reject(list,jobs(n,[[]],'joint'))
    print('controls',n,'OK')
z=serialize([(1,1)],1,1)
for bad in (z[:-1],b'X'+z[1:],z+b'0',serialize([(1,0)],1,1)):
    reject(answer,bad,1,1,1,0)
reject(answer,z,2,1,1,0)
reject(answer,z,1,1,1,32768)
assert answer(z,1,1,1,-32768)==[32769**2]
assert sat(2*32768**2)==2147483647 and (-1*32768)//65536==-1
assert oracle([[1,0]])==oracle([[0,1]]) and oracle([[0,0]])!=oracle([[0,1]])
assert sat(sat(2147483647+1)-1)!=sat(2147483647+(1-1))
print('summary mutations and arithmetic exclusions OK')

# Compare a full rebuild on successive windows. A reset discards the identity.
for n in (2,7):
    old=None
    for version,row in enumerate(([1,0],[0,1],[0,0],[0,0],[16384,-16384]),1):
        x=[list(row)]
        j=next(jobs(n,x,'joint'))
        b=replies(j,list(trace(j)))
        z=construct(n,x,'joint',[b],version)
        assert answer(z,version,1,2,1)==[sum((k-1)**2 for k in row)]
        if old: reject(answer,old,version,1,2,1)
        old=z
    # Well-framed plausible previous data can pass local checks. Independent audit catches it.
    h=next(jobs(n,[[0,0]],'joint'))
    stale=replies(h,list(trace(h)))
    # Use equal last rows so sanity checks cannot infer a changed predecessor.
    y=[[1,0]]
    assert construct(n,y,'joint',[stale],7)!=serialize(oracle(y),7,2)
    print('rebuilds',n,5,'stale reply detected only by independent audit')
