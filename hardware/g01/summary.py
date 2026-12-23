"""Cost and semantic differentials. No time projections for unimplemented shapes."""
import csv, gzip, json, hashlib, statistics as st, sys
from pathlib import Path
from collections import defaultdict
from streams import write
def read(p):
    return list(csv.DictReader(open(p)))
def cpu(root,out):
    batches=defaultdict(list)
    for path in sorted((root/'cpu').glob('native*.csv.gz')):
        with gzip.open(path,'rt') as f:
            for r in csv.DictReader(f):
                k=tuple(r[a] for a in 'profile hash seed case method cold'.split())
                batches[k].append(int(r['ns'])/int(r['reps']))
    rows=[];lookup={}
    for k,v in batches.items():
        assert len(v)==93
        a=sorted(v)
        med=st.median(v)
        rows.append(dict(zip('profile hash seed case method cold'.split(),k),minimum=a[0],median=med,p95=a[88],maximum=a[-1]))
        sub=k[:4]+k[5:]
        lookup[sub]=min(med,lookup.get(sub,med))
    write(out/'cpu.csv',rows)
    return lookup
def scale(b,out):
    rows=[]
    for path in sorted((b/'logical/scale').glob('*.json')):
        key=path.stem[:4]
        item=json.loads(path.read_text())['modules']['\\g01_live']
        c=item['num_cells_by_type']
        rows.append(dict(profile=key,hash=(b/'profiles'/key/'verified').read_text().strip(),alg=path.stem[4:],
                         pins=item['num_port_bits'],cells=item['num_cells'],lut=sum(v for k,v in c.items() if k.startswith('LUT')),
                         ff=sum(v for k,v in c.items() if k.startswith('FD')),carry=c.get('CARRY4',0)))
    write(out/'scale.csv',rows)
def summary(b,out):
    lookup=cpu(b,out);scale(b,out)
    def frames(k,a='event'):return read(b/'profiles'/k/a/'frames.csv')
    rows=read(b/'streams.csv')
    pools=[];cases=[];choices=[];arrivals=[]
    for p in sorted((b/'profiles').iterdir()):
        key=p.name;n=int(key[-1])
        h=hashlib.sha256((p/'graph.json').read_bytes()).hexdigest()
        base=frames(key[0]+'S4'+key[-1])
        ev=frames(key)
        for x,y,z in zip(ev,frames(key,'early'),base,strict=True):
            assert x['hash']==y['hash']==h
            for k in 'raw sources seed case t trip clear map writes ports'.split():assert x[k]==y[k]
            assert x['raw']==z['raw']
            if x['ring']=='1' or key[0]=='E':assert x['map']==z['map']
        for alg in ('event','early'):
            sub=[r for r in rows if r['profile']==key and r['alg']==alg and r['seed']!='303']
            allframes=frames(key,alg)
            assert len(sub)==33
            for r in sub:
                k=(key,h,r['seed'],r['case'])
                cases.append(dict(**r,hot_ns=lookup[k+('0',)],cold_ns=lookup[k+('1',)]))
            for job in ['pooled','cyclic','ranked']+list(dict.fromkeys(r['case'] for r in sub)):
                seq=[x for x in allframes if x['seed']!='303' and (job in ('pooled',x['case']) or
                     job==('cyclic' if x['ring']=='1' else 'ranked'))]
                assert len(seq)%33==0 and seq
                diff=sum(x['map']!=base[int(x['index'])]['map'] for x in seq)
                a={k:sum(int(x[k]) for x in seq) for k in 'k cone changed clear steps service stall eval noop writes metadata senders'.split()}
                a['edges']=sum(sum(map(int,x['ports'].split())) for x in seq)
                a['stalled']=a['service']+a['stall']
                assert a['service']==sum(5+int(x['steps']) if alg=='event' else 4+max(1,int(x['steps'])) for x in seq)
                pools.append(dict(profile=key,hash=h,alg=alg,job=job,responses=len(seq),different_maps=diff,**a))
            for start in range(0,len(allframes),33):
                group=allframes[start:start+33]
                for period in (1,6,12,20):
                    for stalled in (0,1):
                        end=hold=worst=0;put=-period
                        for item in group:
                            offer=put+period;put=max(offer,end)
                            end=put+int(item['service'])+stalled*int(item['stall'])
                            hold+=put-offer;worst=max(worst,end-offer)
                        arrivals.append(dict(profile=key,hash=h,alg=alg,seed=item['seed'],case=item['case'],
                                             interval=period,stall=stalled,end=end,blocked=hold,worst=worst))
    write(out/'pools.csv',pools);write(out/'costs.csv',cases);write(out/'arrivals.csv',arrivals)
    for x in pools:
        if x['profile'].endswith('7') and x['job'] in ('pooled','loss'):
            print(*(x[k] for k in 'profile alg job service different_maps eval writes metadata edges'.split()))
if __name__=='__main__':summary(*map(Path,sys.argv[1:]))
