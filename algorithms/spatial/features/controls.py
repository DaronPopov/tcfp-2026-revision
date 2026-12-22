from features import *
from itertools import product
from copy import deepcopy

def reject(fn):
    try: fn()
    except ValueError: return
    raise AssertionError('unexpected acceptance')

def model(n,x):
    return [(j['packets'],fixture(j,list(trace(j)))) for j in jobs(n,x)]

def accept(n,x):
    lo,u=bounds(n,x,model(n,x))
    return audit(x,lo,u)

def checks(n):
    a=[-32768,-32768]+[0]*6
    x=[a,[-32,-32]+[0]*6,[-31,-31]+[0]*6]
    lo,u=bounds(n,x,model(n,x))
    k=8*512**2
    assert lo[0]*lo[1]<k*k and u[0]*u[1]>=k*k and reference(x)[1][1]
    count,edges=audit(x,lo,u)
    assert edges==1
    print(n,'unsafe saturation',lo,u,'candidates',count,'edges',edges)
    assert sum([1,-1])==0 and sum(v*v for v in [1,-1])==2
    assert (-1)//4==-1 and 1*1//65536==0
    x=dataset(8,8,'fixture')
    frames=model(n,x)
    lo,u=bounds(n,x,frames)
    tasks=list(schedule(u,k))
    audit(x,lo,u,tasks[::-1])
    for change in ([],tasks[:-1],tasks+[tasks[0]],[(1,1)]+tasks[1:]):
        reject(lambda:audit(x,lo,u,change))
    # One local input edit, dense replacement, repeat. Always fresh jobs.
    y=deepcopy(x);y[0][0]=32767
    reject(lambda:bounds(n,y,frames))
    reject(lambda:audit(y,lo,u))
    for z in (x,y,dataset(8,8,'dense'),x):accept(n,z)
    bad=0
    for i,(req,rep) in enumerate(frames):
        for j in range(len(req)):
            mutated=deepcopy(frames)
            mutated[i][0][j]=req[j][:-1]+bytes([req[j][-1]^1])
            reject(lambda:bounds(n,x,mutated))
            for msg in (rep[j][:-1],bytes([rep[j][0]^1])+rep[j][1:]):
                mutated=deepcopy(frames)
                mutated[i][1][j]=msg
                reject(lambda:bounds(n,x,mutated))
                bad+=1
    # An internally consistent lie on an earlier contribution passes transport.
    forged=deepcopy(frames)
    msg=forged[0][1][-1]
    forged[0][1][-1]=msg[:1]+pack('>4i',1,0,1,0)+msg[17:]
    l,h=bounds(n,x,forged)
    reject(lambda:audit(x,l,h))
    # One fewer pair leaves the only nonzero sample outside the final cone.
    x=[[1]+[0]*(n-1)]
    j=next(jobs(n,x))
    j['words']=j['words'][:(-2 if MASKED else -1)]
    assert list(trace(j))[-1][-n][0]==0
    j=next(jobs(n,[[1]*n]))
    j['grid']=[(p,U,c,b) for p,f,c,b in j['grid']]
    # n−1 rounds do not cross a wrap at the terminal. Check interior instead.
    assert list(trace(j))[-1][0][0]!=1
    print(n,'bad reply mutations',bad,'cold reload and task mutants detected, forged summary needs audit')

assert __debug__
for z in ([],[[]],[[32768]],[[-32769]],[[1],[2,3]],[[None]],[[True]],[[0.25]]):
    reject(lambda:shape(z))
for n in (2,7):
    checks(n)
for vs in product((-512,0,512),repeat=4):
    accept(2,[list(vs[:2]),list(vs[2:])])
print('81 ternary two-channel windows, 8 invalid shapes or values')
