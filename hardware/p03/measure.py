"""Native CPU distributions and projected stream costs. Skip unqualified periods."""
from pathlib import Path
from collections import defaultdict
import csv,math,statistics,sys
from oracle import seeds,cases
d=Path(sys.argv[1])
def numbers():
    groups=defaultdict(list)
    for name,folder in [('primary',d),('repeat',d/'v')]:
        if not (folder/'native3.csv').exists():continue
        for i in range(1,4):
            with open(folder/f'native{i}.csv') as f:
                for line in csv.reader(f):
                    n,j,mode,cold,b,total,reps=map(int,line)
                    groups[n,seeds[j//len(cases)],cases[j%len(cases)],mode,cold,name].append(total/reps)
    return groups
groups=numbers()
best={}
with open(d/'native.csv','w') as f:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('n seed case cached cold run p05_ns median_ns p95_ns'.split())
    for key,a in sorted(groups.items()):
        assert len(a)==93
        a.sort()
        w.writerow([*key,a[4],a[46],a[88]])
        if not key[4]:
            k=key[:3]
            best[k]=min(best.get(k,math.inf),a[46])
if not (d/'timing.csv').exists():sys.exit(0)
with open(d/'timing.csv') as f:
    closed={a['build']:float(a['period']) for a in csv.DictReader(f) if a['status']=='MET'}
with open(d/'costs.csv','w') as f,open(d/'streams.csv') as streams:
    w=csv.writer(f,lineterminator='\n')
    w.writerow('n seed case alg period service stalled ns stalled_ns Mframes_s cpu_ns gap budget_clocks request_bits reply_bits model_1Gbps_ns'.split())
    for e in csv.DictReader(streams):
        n,seed=int(e['n']),int(e['seed'])
        name=e['alg']+str(n)
        if name not in closed:continue
        p=closed[name];total=int(e['service']);ns=total*p
        cpu=best[n,seed,e['case']]
        # 8-bit version, init and mode. Response epoch, ticks, error, configured, clear.
        tx=33*(10+8*n*n);rx=33*(19+n*n+n)
        w.writerow([n,seed,e['case'],e['alg'],p,total,e['stalled'],round(ns,4),round(int(e['stalled'])*p,4),round(32000/ns,5),cpu,round(ns/cpu,4),round(cpu/p,4),tx,rx,round(ns+tx+rx,4)])
