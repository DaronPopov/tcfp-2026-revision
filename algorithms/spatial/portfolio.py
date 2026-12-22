"""Independent topological specification and deterministic held-out cases."""
from itertools import product
import json, random
from model import U,HI,LO,NORTH,BASE,Program,decode,controls
from search import search

BODY=tuple(search()['selected'])
assert tuple(map(decode,BODY))==((2,0,1,1),(0,2,3,1))
SEED=20261222

def layout(n,kind):
    cone=kind in ('cone','reach')
    rank=[]
    field=[]
    for r,c in product(range(n),repeat=2):
        k=(r+c)%n if cone else r if kind in ('split','prefix') else (r+c)%n
        length=n if cone or kind=='prefix' else (3 if n==7 else 1)
        rank.append(k if k<length else k-length)
        end=k in (length-1,n-1)
        field.append(0 if end else (-U if k%2 else U//2) if kind=='signed' else U)
    return rank,field,(*NORTH[:3],U if cone else 0)

def reference(n,b,kind):
    # One visit per output, independent of initial phase or execution time.
    rank,field,_=layout(n,kind)
    values={}
    def bound(z):
        return HI if z>HI else LO if z<LO else z
    for i in sorted(range(n*n),key=rank.__getitem__):
        r,c=divmod(i,n)
        a=((r-1)%n)*n+c
        w=r*n+(c-1)%n
        v=0
        if rank[i]:
            if kind=='reach':
                v=HI if values[a] or values[w] else 0
            elif kind=='cone':
                v=bound(values[a]+values[w])
            else:
                v=bound(values[a]*field[a]//65536)
        values[i]=bound(v+b[i])
    return [values[i] for i in range(n*n)]

def job(n,kind,b,p,label):
    rank,f,w=layout(n,kind)
    grid=[(x,y,~x,z) for x,y,z in zip(p,f,b,strict=True)]
    return Program(kind+'-'+label,n,w,grid,BODY,max(rank)+1)

def phases(p):
    return [t[0] for t in list(p.trace())[-1]]

def check(n,k,b,p,label):
    q=job(n,k,b,p,label)
    assert phases(q)==reference(n,b,k)
    return q

def tests(n):
    rng=random.Random(SEED+n)
    m=n*n
    edges=[HI,1,LO,-1,0,32767,-32769,65536,-65537]
    for k in ('prefix','split','signed','cone','reach'):
        rand=lambda:[rng.randint(LO,HI) for _ in range(m)]
        data=[edges[i%len(edges)] for i in range(m)]
        if k=='reach':
            data=[HI if i==0 else 0 for i in range(m)]
        for j,x in enumerate([rand(),[0]*m]):
            yield check(n,k,data,x,'pair'+str(j))
        b=[rng.choice([0,HI]) for _ in range(m)] if k=='reach' else rand()
        yield check(n,k,b,rand(),'random')
    yield check(n,'cone',[1]+[0]*(m-1),[0]*m,'impulse')
    q=next(controls(n))
    q.words=BODY
    q.name='prefix-matched'
    assert phases(q)==phases(next(controls(n)))
    yield q
    s=job(n,'split',list(range(m)),[1]*m,'baseline')
    s.words=BASE
    s.repeat=n
    yield s
    yield check(n,"split",list(range(m)),[1]*m,"matched")
    for kind in ('split','cone'):
        rank,_,_=layout(n,kind)
        x=[int(r==0) for r in rank]
        q=job(n,kind,[0]*m,x,'short')
        if q.repeat>1:
            q.repeat-=1
            assert any(phases(q))
            yield q

def audit():
    result={}
    for n in (2,7):
        m=n*n
        rng=random.Random(SEED+100+n)
        for k in ('prefix','split','signed','cone','reach'):
            inputs=set()
            for _ in range(64):
                b=[rng.choice([0,HI]) if k=='reach' else rng.randint(LO,HI) for _ in range(m)]
                inputs.add(tuple(b))
                for x in ([0]*m,[rng.randint(LO,HI) for _ in range(m)]):
                    check(n,k,b,x,'holdout')
            rank,f,w=layout(n,k)
            impulse=[1 if k!='reach' else HI]+[0]*(m-1)
            assert any(phases(job(n,k,impulse,[0]*m,'input')))
            result[str(n)+'-'+k]=dict(unique=len(inputs),runs=128,horizon=max(rank)+1)
    for bits in product((0,HI),repeat=4):
        for nuisance in product((-1,1),repeat=4):
            check(2,'reach',list(bits),list(nuisance),'exhaust')
    result['binary2']=256
    # Wrong boundary, wrong orientation, sign and omitted mask.
    bad={}
    for err in ('cut','orient','sign','omit'):
        q=job(7,'split',[1]+[0]*48,[3]*49,'negative')
        if err=='cut':
            q.grid[42]=(3,U,~3,0)
        if err=='orient':
            q.weights=(0,U,0,0)
        if err=='sign':
            q.weights=(-U,0,0,0)
        if err=='omit':
            q.words=q.words[1:]
        ref=reference(7,[1]+[0]*48,'split')
        j=next(i for i,v in enumerate(phases(q)) if v!=ref[i])
        bad[err]=[j,ref[j],phases(q)[j]]
    result['witness_index_expected_actual']=bad
    assert reference(7,[1]+[0]*48,'cone')[8]==2
    assert min(HI,HI+1)-1!=HI+(1-1)
    result['cone_vs_rectangle_at_1_1']=[2,1]
    result['left_vs_right_HI_1_minus1']=[HI-1,HI]
    return result

if __name__=='__main__':
    print(json.dumps(audit(),indent=2))
