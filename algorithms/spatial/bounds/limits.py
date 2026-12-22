"""Exact ring dependency, measured-clock budgets and finite-buffer sanity checks."""
from modelcost import *
from work import data,chain,trace
from itertools import product
from math import ceil
for n in (2,7):
    # Distances from observer to source along directed predecessor arcs.
    def dist(i,j):return (i-j)%n
    assert all(dist(i,k)<=dist(i,j)+dist(j,k) for i,j,k in product(range(n),repeat=3))
    for k in range(n):
        reach={sum(path)%n for path in product((0,1),repeat=k)}
        assert reach=={a for a in range(n) if dist(a,0)<=k}
    # Fixed grammar: vary # of initialized prefix rounds and final energy adds.
    x=[1]+[0]*(n*n-1)
    j,h,_=chain(n,x,'trajectory','joint',0)
    w=j['words']
    def observe(g):return [(u[0],u[3]) for u in g[-n:]]
    good=[]
    for l,m in product(range(n+1),repeat=2):
        words=(0x44a,0x4e8)*l+w[j['seam']:-(n-1)]+(0x468,)*m
        if observe(list(trace(dict(j,words=words)))[-1])==observe(h[-1]):
            good.append((len(words),l,m))
    print('impulse survivors',n,(n+1)**2,good)
    assert min(good)[0]==len(w)
    print('ring',n,'max north distance',n-1,'two-way',n//2)
def ticks(B,latency,ii,parallel):
    if min(B,latency,ii,parallel)<1:raise ValueError
    return latency+(ceil(F(B,parallel))-1)*ii
assert ticks(185,337,337,1)==62345
assert ticks(185,6,1,1)==190
assert ticks(1,6,1,4)==6
assert ticks(185,6,6,5)==222
for p in (1,2,4,5,6):
    print('engines',p,'6-clock serial jobs',ticks(185,6,6,p))
for path in (R/'fast.csv',R/'repeat/fast.csv'):
    row=next(csv.reader(path.open()))
    ns=distribution(row[3:],row[2])[1]
    period=profile(7)[0]
    print(path,'ns',float(ns),'clocks',float(ns/period),'GB/s input, output',
          float(14906/ns),float(3096/ns),'million blocks/s',float(185000/ns))
    for lat,ii in [(6,1),(6,6),(14,14),(337,337)]:
        p=next(p for p in range(1,186) if ticks(185,lat,ii,p)*period<=ns) if lat*period<=ns else None
        print('latency',lat,'II',ii,'min independent engines under free I/O',p)
# Queue depth includes the one in service. Arrival just at completion can use the slot.
def backlog(arrivals,service):
    q=0;peak=0
    for a in arrivals:
        q+=a; peak=max(q,peak); q=max(0,q-service)
    return peak,q
assert backlog([3,0,0]*8,1)==(3,0)
assert backlog([2]*8,1)==(9,8)
assert backlog([1]*8,1)==(1,0)
print('queue checks burst 3, overload 2 per slot, equality 1 per slot')
