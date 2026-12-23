"""Reduce independently checked RTL frames to service and cost windows."""
import csv,sys,hashlib,math
from pathlib import Path
from collections import defaultdict
def windows(profile,alg):
    root=profile/alg
    h=hashlib.sha256((profile/'graph.json').read_bytes()).hexdigest()
    assert (profile/'verified').read_text().strip()==h
    groups=defaultdict(list)
    for row in csv.DictReader(open(root/'frames.csv')):
        assert row['hash']==h and row['alg']==alg
        groups[row['seed'],row['case']].append(row)
    assert len(groups)==44
    rows=[]
    for (seed,job),a in groups.items():
        assert [int(r['t']) for r in a]==list(range(33))
        n=int(a[0]['n'])
        values={k:sum(int(r[k]) for r in a) for k in
                'k cone changed clear steps service stall eval noop writes metadata senders'.split()}
        ports=[sum(map(int,z)) for z in zip(*(r['ports'].split() for r in a))]
        dist=sorted(int(r['service']) for r in a)
        values.update(stalled=values['service']+values['stall'],p50=dist[16],p95=dist[31],worst=dist[-1],
                      peak=max(int(r['peak']) for r in a),edges=sum(ports),ports=' '.join(map(str,ports)))
        rows.append(dict(profile=profile.name,hash=h,n=n,seed=seed,case=job,alg=alg,**values))
    return rows
def write(path,rows):
    with open(path,'w') as f:
        log=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        log.writeheader();log.writerows(rows)
if __name__=='__main__':
    b=Path(sys.argv[1])
    rows=[]
    for d in sorted((b/'profiles').iterdir()):
        for alg in ['event','early']:
            part=windows(d,alg)
            write(d/alg/'streams.csv',part)
            rows.extend(part)
    write(b/'streams.csv',rows)
