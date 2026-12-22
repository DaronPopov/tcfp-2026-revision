from modelcost import *
from measure import template,process
from work import data,chain,trace,oracle
from model import sat
from itertools import combinations_with_replacement

def reject(fn,*args):
    try:fn(*args)
    except ValueError:return
    raise AssertionError
def stats(v):return sum(v),sum(a*a for a in v)
x=(-5,-2,-2); y=(-4,-4,-1)
assert stats(x)==stats(y)
assert stats([i//2 for i in x])!=stats([i//2 for i in y])
u,v=([2147483647+i for i in row] for row in (x,y))
assert stats(u)==stats(v) and stats([sat(i+4) for i in u])!=stats([sat(i+4) for i in v])
assert all(k//2==k for k in (-1,0))
print('equal moments, half shift',x,y,stats(x),stats([i//2 for i in x]),stats([i//2 for i in y]))
print('equal moments, clipped +4',u,v,[sat(i+4) for i in u],[sat(i+4) for i in v])
for n in (2,7):
    j,h,_=chain(n,data(n)[0],'trajectory','joint',1)
    w=j['words'];s=j['seam']
    obs=lambda a:[(p,b) for p,f,u,b in a[-n:]]
    g=[(p,65536,c,b) for p,f,c,b in j['grid']]
    for bad in [dict(j,words=w[:s]+w[s+1:]),dict(j,words=w[:-1]),
                dict(j,words=w+(w[-1],)),dict(j,grid=g),dict(j,weights=(0,0,0,65536))]:
        assert obs(list(trace(bad))[-1])!=obs(h[-1])
    # Unit impulse cannot reach the terminal row before n-1 north steps.
    impulse=[1]+[0]*(n*n-1)
    _,a,_=chain(n,impulse,'trajectory','joint',1)
    assert a[s-1][-n][0]==256 and (a[s-3][-n][0] if n>2 else impulse[-n])==0
    reject(chain,n,[2001]*n**2,'offset','joint',0)
    # Exhaustive shortest north-only transport including idle/self in a fixed grammar.
    for k in range(n):
        seen={(i-k)%n for i in range(k+1)}
        assert len(seen)==k+1 and ((1 in seen)==(k==n-1))
    print('side',n,'first north-only arrival',n-1,'five terminal mutations caught')
for key,rows in streams().items():
    n,op,d,k,route,i=key
    if op!=2 or not d or k!=1:continue
    tmp=template(rows);args=(n,op,d,k,data(n)[i])
    for index in range(len(tmp[-1])):
        bad=[list(g) for g in tmp]
        p,b=bad[-1][index];bad[-1][index]=(p,b[:-1])
        reject(process,*args,bad)
    # Missing event removes an expected command. Freshness needs the transaction ledger.
    short=tmp[:-1]+[tmp[-1][1:]]
    assert process(*args,tmp)[0]!=process(*args,short)[0]
    # Same length reply replay may pass parser but differs under independent comparison.
    stale=[list(g) for g in tmp];stale[-1][-1]=tmp[0][-1]
    if d==n: assert process(*args,tmp)[1]!=process(*args,stale)[1]
print('partial deliveries rejected, dropped requests caught by ledger, stale dense reply only by oracle')
assert budget(F(10),0,2,5)==1 and budget(10,11,1,5)==0
for bad in [(1,0,0,1),(1,0,1,0),(1,-1,1,1)]:reject(budget,*bad)
assert all(budget(F(100),h,5,2)>=budget(F(100),h+1,5,2) for h in range(101))
print('equality, no budget, invalid dimensions and monotone overhead OK')
