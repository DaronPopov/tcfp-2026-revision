"""Raw signed frames, independent graph search and event activity model."""
import random,sys,csv
from pathlib import Path
seeds=[303,311,313,317]
cases='stable one two row all cluster leaf root alternate loss ring'.split()
def pack(indices):
    return sum(1<<i for i in indices)
def make(n,d):
    m=n*n
    sites=range(m)
    rank=lambda i:sum(divmod(i,n))%n
    with open(d/f'live{n}','w') as out,open(d/f'new{n}.csv','w') as f:
        log=csv.writer(f,lineterminator='\n')
        log.writerow('n seed case t k cone depth changed rebuild hops eval writes meta notify sources alarm'.split())
        for seed in seeds:
            for job in cases:
                rng=random.Random(seed*100+n)
                ring=job in ['alternate','loss','ring']
                def children(i):
                    if ring:return [(i+n)%m]
                    if rank(i)==n-1:return []
                    return [(i+n)%m,i//n*n+(i+1)%n]
                def search(starts):
                    seen=set(starts);level=seen;depth=0
                    while level:
                        depth+=1
                        level={j for i in level for j in children(i)}-seen
                        seen=seen|level
                    return seen,depth
                src=set();x=set()
                for t in range(33):
                    old=src.copy();initial=x.copy()
                    if t:
                        if job in ['leaf','root']:
                            group=[i for i in sites if rank(i)==(0 if job=='root' else n-1)]
                            src^={rng.choice(group)}
                        elif job=='alternate':src={0,n} if t%2 else {n}
                        elif job=='loss':src={0} if t%2 else set()
                        elif job=='cluster':
                            j=rng.randrange(m);src^={(j+k)%m for k in range(n)}
                        else:src^=set(rng.sample(sites,dict(stable=0,one=1,two=2,row=n,all=m,ring=1)[job]))
                    raw=[rng.choice([10,11,127]) if i in src else rng.choice([-128,-1,0,9]) for i in sites]
                    observed={i for i in sites if raw[i]>=10}
                    target,_=search(observed)
                    delta=old^observed
                    cone,depth=search(delta)
                    clear=bool(ring and old-observed)
                    if clear:x=set()
                    pending=observed.copy() if clear else delta
                    md=m if not t else len(delta|pending)
                    wr=m if not t or clear else 0
                    steps=[]
                    while pending:
                        assert len(steps)<=n
                        recompute=observed|{j for i in x for j in children(i)}
                        move=pending & (x^recompute)
                        fan=[j for i in move for j in children(i)]
                        new=set(fan)
                        steps.append((pack(pending),pack(move),len(fan)))
                        md+=len(pending^new);wr+=len(move)
                        pending=new;x^=move
                    assert target==x and (initial^x)<=cone
                    val=sum((v%256)<<(8*i) for i,v in enumerate(raw))
                    print(int(ring),t,format(val,'x'),format(pack(target),'x'),len(steps),int(clear),format(pack(delta),'x'),file=out)
                    for p,w,c in steps:print(format(p,'x'),format(w,'x'),c,file=out)
                    log.writerow([n,seed,job,t,len(delta),len(cone),depth,len(initial^x),int(clear),len(steps),sum(p.bit_count() for p,w,c in steps),wr,md,sum(c for p,w,c in steps),pack(observed),pack(target)])
if __name__=='__main__':
    for n in [2,7,8]:make(n,Path(sys.argv[1]))
