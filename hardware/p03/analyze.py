"""Independent reconciliation of case counts, CEs, cones and time windows."""
from pathlib import Path
import csv,sys,statistics,collections,math
d=Path(sys.argv[1])
def read(f):
    with open(f) as stream:return list(csv.DictReader(stream))
def traces(f,prefix):
    lines=f.read_text().splitlines()
    assert 'PASS' in lines,f
    return [list(map(int,l.split()[1:])) for l in lines if l.startswith(prefix+' ')]
def writer(name,names):
    f=open(d/name,'w')
    w=csv.writer(f,lineterminator='\n')
    w.writerow(names.split())
    return w
def pc(a):return a.bit_count()
def stats(seq):
    a=sorted(seq)
    return statistics.median(a),a[math.ceil(.95*len(a))-1]
def check(n,alg,rows,output,windows):
    lines=traces(d/f'{alg}{n}.log','T')
    assert len(lines)==len(rows)==1452
    raw=iter(open(d/f'live{n}'))
    M=n*n
    for idx,(row,obs) in enumerate(zip(rows,lines)):
        ring,t,hexraw,goal,h,clear,delta=next(raw).split()
        h,t,ring,clear,delta=int(h),int(t),int(ring),int(clear),int(delta,16)
        p=[int(next(raw).split()[0],16) for _ in range(h)]+[0]
        k=pc(delta)
        bubbles=0
        if alg in ('old','v0','event'):
            steps=h
            ev=int(row['eval'])
            md=int(row['meta'])
            peak=max(map(pc,p))
            if alg=='event':
                md=(M if t==0 else pc(delta|p[0]))+sum(pc(u|v) for u,v in zip(p,p[1:]))
            if alg in ('v0','old') and n==7:
                bubbles=h*2
                md=(M if t==0 else pc(delta|p[0]))+sum(2*pc(u)+pc(u|v) for u,v in zip(p,p[1:]))
            busy=4+steps+bubbles
        else:
            steps=(n if alg=='sweep' else max(1,min(h,n))) if k else 0
            ev=steps*M
            busy=3+max(steps,1)
            md=(steps+1)*M if k or t==0 else 0
            peak=M if k else 0
        # A fixed ring sweep stops at n, omitting only a possible final no-change revisit.
        writes=int(row['writes'])
        clears=M if clear or t==0 else 0
        edges=int(row['notify'])
        stalls=19 if idx%37==0 else idx*13%4
        wanted=[idx,busy,ev,writes-clears,md,edges,peak,stalls]
        assert wanted==obs,(n,alg,idx,wanted,obs)
        output.writerow([n,idx,alg,busy,busy+1,stalls,steps,bubbles,ev,ev-writes+clears,writes,clears,md,edges,peak])
        windows[n,idx//33,alg].append((busy+1,stalls,ev,writes,md,edges))
def aggregate(windows,items):
    f=writer('streams.csv','n seed case alg accepted edits cone changes rebuild busy service stalled p50 p95 eval writes meta edges')
    bursts=writer('arrivals.csv','n seed case alg interval stalled cycles hold_edges worst_lag highwater')
    for (n,j,alg),run in windows.items():
        assert len(run)==33
        a=items[n][j*33:(j+1)*33]
        key=[n,a[0]['seed'],a[0]['case'],alg]
        service,stall,*more=zip(*run)
        total=sum(service)
        f.writerow(key+[33]+[sum(int(i[k]) for i in a) for k in ['k','cone','changed','rebuild']]+
                   [total-33,total,total+sum(stall),*stats(service),*map(sum,more)])
        for spacing in [0,6,12]:
            for blocked in [0,1]:
                finish=hold=worst=0
                for i,(s,b) in enumerate(zip(service,stall)):
                    # One held offer. Following releases delayed by backpressure.
                    offer=0 if i==0 else start+max(1,spacing)
                    start=max(offer,finish)
                    hold+=start-offer
                    finish=start+s+b*blocked
                    worst=max(worst,finish-offer)
                bursts.writerow(key+[spacing,blocked,finish,hold,worst,1])
def replay(n):
    old=[a for a in read(d/'events.csv') if int(a['side'])==n]
    trace=traces(d/f'mixed{n}.log','P')
    assert len(old)==len(trace)==999
    vec=iter(open(d/f'v{n}'))
    for i,(row,obs) in enumerate(zip(old,trace)):
        mode,t,sel,gate,b,length,*_=next(vec).split()
        masks=[int(next(vec).split()[0],16) for _ in range(int(length))]+[0]
        md=(n*n if t=='0' else pc(int(sel,16)|masks[0]))+sum(pc(u|v)+(2*pc(u) if mode=='2' else 0) for u,v in zip(masks,masks[1:]))
        assert md==obs[1],(n,i,md,obs)
        h=int(row['clocks'])-2
        assert obs[0]==i and obs[4]==4+h*(3 if row['mode']=='2' else 1)
        assert obs[2:4]==[int(row[k]) for k in ('publications','peak')]

    for rule in range(3):
        j=[o for a,o in zip(old,trace) if a['mode']==str(rule) and a['seed']=='828']
        assert len(j)==16
        print(n,rule,'busy',sum(q[4] for q in j),'service',sum(q[4]+1 for q in j))
if __name__=='__main__':
    log=writer('activity.csv','n record alg busy service stalls steps bubbles eval noop writes clears meta edges peak')
    items={};windows=collections.defaultdict(list)
    for n in map(int,sys.argv[2:] or [2,7,8]):
        items[n]=read(d/f'new{n}.csv')
        if n!=8:replay(n)
        for alg in (['v0'] if n!=8 else [])+['event','sweep','early']:
            check(n,alg,items[n],log,windows)
    aggregate(windows,items)
