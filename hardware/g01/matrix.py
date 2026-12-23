"""Describe the held-out update mix by raw edit, independent of measured cost."""
from collections import defaultdict
from pathlib import Path
import csv,math,sys
from streams import write
from oracle import adj,search,bits

def summarize(b,d):
    records=[]
    for p in sorted((b/'profiles').iterdir()):
        key=p.name;n=int(key[-1]);m=n*n
        h=(p/'verified').read_text().strip()
        graph=[adj(n,key[1:3],key[0],ring) for ring in (0,1)]
        for alg in ['event','early']:
            groups=defaultdict(list)
            for r in csv.DictReader(open(p/alg/'frames.csv')):
                if r['seed']=='303':continue
                assert r['hash']==h
                ring=int(r['ring'])
                raw=int(r['raw'],16);cur=int(r['sources']);x=int(r['map'])
                if r['t']=='0':
                    prev=old=0;last=raw
                    kind='init'
                elif cur==prev:kind='repeat' if raw==last else 'unchanged-threshold'
                elif not (prev&~cur):kind='insert'
                elif cur&~prev:kind='replace'
                else:kind='delete-survivor' if cur else 'delete-last'
                changed=prev^cur
                assert int(r['k'])==changed.bit_count()
                reached=search(graph[ring],{v for v in range(m) if (changed>>v)&1})
                assert len(reached)==int(r['cone']) and (old^x)&~bits(reached)==0
                assert int(r['clear'])==int(ring and bool(prev&~cur))
                groups[ring,kind].append(r)
                prev=cur;old=x;last=raw
            assert sum(map(len,groups.values()))==1089
            for (ring,kind),rs in sorted(groups.items()):
                def total(k):return sum(int(r[k]) for r in rs)
                def peak(k):return max(int(r[k]) for r in rs)
                costs=sorted(int(r['service']) for r in rs)
                def quant(q):return costs[math.ceil(q*len(costs))-1]
                arcs=sum(map(len,graph[ring]))
                edges=sum(sum(map(int,r['ports'].split())) for r in rs)
                rec=dict(profile=key,hash=h,alg=alg,mask='cyclic' if ring else 'ranked',
                    kind=kind,frames=len(rs),arcs=arcs,active_fraction=arcs/(m*int(key[2])),
                    max_fanout=max(map(len,graph[ring])),edited_fraction=total('k')/(m*len(rs)),
                    cone_fraction=total('cone')/(m*len(rs)),changed_fraction=total('changed')/(m*len(rs)),
                    max_depth=peak('depth'),p50=quant(.5),p95=quant(.95),max_service=peak('service'),
                    publications=edges,logical_exposure_bits=2*edges)
                rec.update({k:total(k) for k in 'clear steps service stall eval noop writes metadata senders'.split()})
                records.append(rec)
    write(d/'matrix.csv',records)
if __name__=='__main__':summarize(*map(Path,sys.argv[1:]))
