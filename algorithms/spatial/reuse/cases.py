import random
from planner import KINDS,HI,LO

def stream(n,k):
    m=n*n
    b=[0]*m
    def patch(name,updates):
        for i,v in updates.items():
            b[i]=v
        return name,b.copy()
    yield 'init',b.copy()
    if k=='prefix':
        yield 'null',b.copy()
        for r in range(n):
            yield patch('position'+str(r),{r*n:r+1})
        for j,v in enumerate([HI,LO,-1,0,1]):
            yield patch('replace'+str(j),{(n//2)*n:v})
        yield patch('cancel',{0:11,n:-11})
        yield patch('independent',{1:-7,m-1:1})
        if n==7:
            for name,x in [('upper',HI),('lower',LO)]:
                sign=1 if x>0 else -1
                yield patch(name,{2:x,n+2:sign,2*n+2:-sign})
                yield patch(name+'-edit',{n+2:0})
        yield patch('dense',{i:300+i for i in range(m)})
        yield patch('stale-version',{m-1:-1})
        rng=random.Random(20261223+n)
        for j,count in enumerate([1,n,2,m//2]):
            yield patch('held'+str(j),{i:rng.randint(LO,HI) for i in rng.sample(range(m),count)})
    elif k=='split':
        a=1 if n==7 else 0
        d=4 if n==7 else 1
        yield patch('first',{a*n:3})
        yield patch('second',{d*n:5})
        yield patch('undo',{a*n:0,d*n:0})
        yield patch('both',{a*n:3,d*n:5})
        yield patch('terminal',{m-1:HI})
    elif k=='cone':
        for r in range(n):
            yield patch('rank'+str(r),{r*n:1})
        yield patch('join',{1:HI,n:LO})
        yield patch('overlap',{0:-1,1:1,n:1})
    elif k=='reach':
        for name,i,x in [('mark',0,HI),('other',1,HI),('remove',0,0),('last',1,0)]:
            yield patch(name,{i:x})
    else:
        for name,i,x in [('floor',0,-1),('cross',0,1),('minimum',n,LO),
                         ('boundary',n,HI),('end',m-1,-3)]:
            yield patch(name,{i:x})
