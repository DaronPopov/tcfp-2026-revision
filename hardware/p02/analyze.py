"""Independent aligned accounting. P01 controls determine the per-step masks."""
from pathlib import Path
import sys,csv,statistics,collections
d=Path(sys.argv[1])
r=Path('research/p02')
def read(p):return list(csv.DictReader(open(p)))
jobs=['reach','ring','flow']
old=read('research/p01/events.csv')
cpu=read(d/'cpu/cost.csv')
summary=[]
with open(d/'ledger.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('side job seed version variant edits rebuild eval writes meta publications peak clocks stalled'.split())
 for n in [2,7]:
    base=[e for e in old if int(e['side'])==n]
    vec=iter(open(d/f'v{n}')); md2=[]
    for line in vec:
        k,t,sel,gate,b,h,y,rst=line.split()
        mask=[int(next(vec).split()[0],16) for _ in range(int(h))]+[0]
        md2.append((n*n if t=='0' else (int(sel,16)|mask[0]).bit_count())+
            sum(2*u.bit_count()+(u|v).bit_count() for u,v in zip(mask,mask[1:])))
    for kind in ['B1','B2','FIXED']:
        trace=[list(map(int,line.split()[1:])) for line in open(d/f'{kind}{n}.log') if line.startswith('P ')]
        assert len(trace)==len(base)==999
        groups=collections.defaultdict(list)
        for j,(e,line) in enumerate(zip(base,trace)):
            idx,meta,pub,peak,c,stall=line
            t=int(e['version']);mode=int(e['mode']);job=jobs[mode]
            ev=int(e['eval']);wr=int(e['writes']);h=int(e['clocks'])-2
            assert idx==j
            if kind=='FIXED':
                assert c==n+3
                ev=n**3
                # last ring return cannot change a phase; dense rounds hold fixed values
            else:
                assert c==4+h*(3 if kind=='B2' else 1)
                assert peak==int(e['peak']) and pub==int(e['publications'])
                assert meta==(md2[j] if kind=='B2' else int(e['meta'])),(j,meta,e)
            assert stall==(31 if j%37==0 else (j*17)%5)
            w.writerow([n,job,e['seed'],t,kind,e['edits'],e['rebuild'],ev,wr,meta,pub,peak,c,stall])
            groups[job,e['seed']].append((c,ev,wr,meta,pub,stall))
        for ref in cpu:
            if int(ref['side'])!=n:continue
            job,s,cad=ref['job'],ref['seed'],int(ref['cadence'])
            a=groups[job,s]; assert len(a)==16
            b,ev,wr,md,pub,stall=map(sum,zip(*a))
            p=20 if n==2 else 11.765
            budget=float(ref['cpu_ns'])
            oldc=sum(int(e['clocks']) for e in base if e['seed']==s and jobs[int(e['mode'])]==job)
            out=16//cad*(4*n*n if job=='flow' else (n*n+7)//8)
            summary.append([n,job,s,cad,kind,ref['busy'],oldc,b-32,b,b+16,b+16+stall,statistics.median(x[0] for x in a),max(x[0] for x in a),ev,wr,md,pub,out,budget,ref['p95'],round(budget/(b+16),4),round((b+16)*p,3),round(1.6e4/((b+16)*p),3)])
with open(d/'summary.csv','w') as f:
 w=csv.writer(f,lineterminator='\n')
 w.writerow('side job seed cadence variant A08 P01 inner busy service stalled_service p50 p95 eval writes meta publish useful_bytes cpu_ns cpu95_ns parity_period_ns target_service_ns target_Mversions_s'.split())
 w.writerows(summary)
