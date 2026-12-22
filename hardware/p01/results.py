import csv,statistics,sys
from pathlib import Path
r=Path('research/p01')
def read(path):return list(csv.DictReader(open(path)))
old=read('research/dynamic/events.csv')
events=read(r/'events.csv')
w=csv.writer(sys.stdout,lineterminator='\n')
w.writerow('side job seed cadence legacy busy drain p50 p95 worst eval writes meta_tile_edges messages peak legacy_receipts sparse_writes sparse_legacy CPU_ns CPU_p95 ticks_budget projected_ns service_ns speedup'.split())
for c in read(r/'cpu/cost.csv'):
    n=int(c['side']);job=c['job'];seed=c['seed']
    z=[e for e in old if all(e[k]==c[k] for k in ['side','job','seed','cadence'])]
    metrics=[list(map(int,s.split()[2:])) for s in open(r/f'log{n}') if s.startswith('P ')]
    ids=[j for j,e in enumerate(x for x in events if int(x['side'])==n) if e['seed']==seed and int(e['mode'])==['reach','ring','flow'].index(job)]
    a=[e for e in events if int(e['side'])==n]
    assert len(ids)==len(z)==16
    logs=[metrics[j] for j in ids]
    for j,b in zip(ids,z):
        assert a[j]['clocks']==str(metrics[j][3]) and a[j]['changed']==b['phase_changes']
    def total(key):return sum(int(a[j][key]) for j in ids)
    busy=total('clocks');legacy=int(c['busy'])
    ticks=sorted(m[3] for m in logs)
    p=20 if n==2 else 11.765
    sparse=[(a[j],b) for j,b in zip(ids,z) if b['changed_inputs']=='1']
    w.writerow([n,job,seed,c['cadence'],legacy,busy,busy+16,statistics.median(ticks),ticks[15],max(ticks),total('eval'),total('writes'),sum(m[0] for m in logs),sum(m[1] for m in logs),max(m[2] for m in logs),c['receipts'],sum(int(e['writes']) for e,b in sparse),sum(int(b['receipts']) for e,b in sparse),c['cpu_ns'],c['p95'],c['cpu_ticks'],round(p*busy,3),round(p*(busy+16),3),round(legacy/busy,2)])
