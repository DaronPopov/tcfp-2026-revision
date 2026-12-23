"""Align one insertion's scored commit masks with independent hop distances."""
from pathlib import Path
import csv,sys,hashlib
from streams import write
from oracle import adj,search,bits

def waves(root,d):
    rows=[]
    for p in sorted((root/'profiles').iterdir()):
        n=int(p.name[-1]);key=p.name
        if key[0]=='E' and not key.startswith('ES4'):continue
        h=hashlib.sha256((p/'graph.json').read_bytes()).hexdigest()
        assert h==(p/'verified').read_text().strip()
        dist=search(adj(n,key[1:3],key[0],1),[0])
        for a in ['event','early']:
            frames=list(csv.DictReader(open(p/a/'frames.csv')))
            f=next(r for r in frames if r['seed']=='311' and r['case']=='loss' and r['t']=='1')
            assert f['sources']=='1' and f['hash']==h and int(f['map'])==bits(dist)
            data=open(p/a/('live'+str(n)))
            for _ in range(int(f['index'])+1):
                ring,epoch,value,goal,length,clear,delta=next(data).split()
                steps=[tuple(int(t,16) for t in next(data).split()) for _ in range(int(length))]
            assert ring==epoch==delta=='1' and clear=='0'
            assert int(goal,16)==bits(dist) and f['raw']==value
            assert len(steps)==max(dist.values())+1+int(a=='event')
            line=next(x for x in (p/a/'rtl.log').read_text().splitlines() if x.startswith('T '+f['index']+' '))
            assert int(line.split()[2])+1==int(f['service'])
            for j,(pending,moved,published) in enumerate(steps):
                expected=bits(i for i,t in dist.items() if t==j)
                assert moved==published==expected and (pending&moved)==moved
                rows.append(dict(profile=key,hash=h,alg=a,index=f['index'],stage=j+1,
                   commit_edge=j+3,take_edge=f['service'],pending=hex(pending),moved=hex(moved),
                   evaluations=pending.bit_count(),changes=moved.bit_count(),
                   cumulative=sum(t<=j for t in dist.values())))
    write(d/'waves.csv',rows)
if __name__=='__main__':waves(*map(Path,sys.argv[1:]))
