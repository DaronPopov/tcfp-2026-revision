"""Version observations from graph traversal and independent synchronous event steps."""
import json,random,sys,csv
from pathlib import Path
D=Path('research/dynamic')
H=2**31-1
def sat(x):return min(H,max(~H,x))
def pack(x,w=1):return sum((int(b)%2**w)<<(i*w) for i,b in enumerate(x))
def run(n,k,events,seed,fd,out):
    m=n*n
    V=range(m)
    rank=lambda i:sum(divmod(i,n))%n
    def children(i):
        return [(i+n)%m]+([] if k==1 else [i//n*n+(i+1)%n])
    x=[0]*m;b=x[:];g=[int(k==1 or rank(i)<n-1) for i in V]
    for t,e in enumerate(events):
        before=x[:]; dirty=set();reset=False
        for i,v,f in e:
            if b[i]!=v: dirty.add(i)
            if k==1 and b[i] and not v:reset=True
            if g[i]!=f and (len(sys.argv)==2 or x[i]):dirty.update(children(i))
            b[i]=v;g[i]=f
        # Independent graph semantics, no dirty state.
        y=b[:]
        if k==2:
            totals=[0]*m
            for i in sorted(V,key=rank):
                y[i]=sat(sat(totals[i])+b[i])
                if g[i]:
                    for j in children(i):totals[j]+=y[i]
        else:
            q=[i for i in V if b[i]]
            for i in q:
                if g[i]:
                    for j in children(i):
                        if not y[j]:y[j]=H;q.append(j)
        if reset:
            x=[0]*m;dirty={i for i in V if b[i]}
        steps=[]
        while dirty:
            old=x[:];nxt=set();writes=set()
            for i in dirty:
                u=(i-n)%m;w=i//n*n+(i-1)%n
                x[i]=sat(sat(old[u]*g[u]+(k!=1)*old[w]*g[w])+b[i])
                if x[i]!=old[i]:
                    writes.add(i)
                    if g[i]:nxt.update(children(i))
            steps.append((pack([i in dirty for i in V]),pack([i in writes for i in V]),pack(x,32)))
            dirty=nxt
            assert len(steps)<=n+(k==1)
        assert x==y
        sel=sum(1<<i for i,v,f in e)
        masks=[row[0] for row in steps]+[0]
        meta=m if not t else (sel|masks[0]).bit_count()
        meta+=sum((i^j).bit_count() for i,j in zip(masks,masks[1:]))
        pub=sum((row[1]&pack(g)).bit_count() for row in steps)*(1 if k==1 else 2)
        peak=max(i.bit_count() for i in masks)
        print(k,t,hex(sel)[2:],format(pack(g),'x'),format(pack(b,32),'x'),len(steps),format(pack(y,32),'x'),int(reset),file=fd)
        for row in steps:print(*(format(v,'x') for v in row),file=fd)
        out.writerow([n,k,seed,t,len(e),int(reset),len(steps)+2,sum(z[0].bit_count() for z in steps),sum(z[1].bit_count() for z in steps)+m*(reset or t==0),sum(a!=v for a,v in zip(before,y)),format(pack(y,32),'x'),meta,pub,peak])
if __name__=='__main__':
    p=Path(sys.argv[1]);rand=random.Random(101)
    with open(p/'events.csv','w') as f:
        out=csv.writer(f,lineterminator='\n')
        out.writerow('side mode seed version edits rebuild clocks eval writes changed observation meta publications peak'.split())
        for n in (2,7):
            with open(p/f'v{n}','w') as fd:
                for a,name,s,e in map(json.loads,(D/'streams.jsonl').read_text().splitlines()):
                    if a==n:run(n,['reach','ring','flow'].index(name),e,s,fd,out)
                for k in range(3):
                    e=[[]]
                    for t in range(300):
                        e.append([[i,rand.choice([0,H] if k!=2 else [0,H,~H,1,-1,rand.randrange(~H,H)]),1 if k==1 else int(sum(divmod(i,n))%n<n-1 and rand.random()<.8)] for i in rand.sample(range(n*n),rand.choice([1,n,n*n]))])
                    run(n,k,e,101,fd,out)
