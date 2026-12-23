"""All-pairs positive-delay paths, including equal-cost labelled parallel arcs."""
import csv, heapq, json, math, sys
from pathlib import Path
from collections import Counter
import numpy as np
from graph import offsets, make, digest, save
from oracle import check,check_gateways
def hist(values):
    return ' '.join(f'{k}:{v}' for k,v in sorted(Counter(values).items()))
def hierarchy():
    g=make(7,'S4','N')
    g['id']='HIER_7_periodic'
    g['gateways']=[7*r+q for r in range(0,7,3) for q in range(0,7,3)]
    g['express']=[]
    for u in g['gateways']:
        for p,(dx,dy) in enumerate(offsets['S4']):
            q=u%7+3*dx;r=u//7+3*dy
            if 0<=q<7 and 0<=r<7:g['express'].append([u,4+p,7*r+q,2])
    assert len(g['express'])==24
    return g
def paths(out,start):
    dist={start:0};ways={start:1}
    queue=[(0,start)]
    while queue:
        d,u=heapq.heappop(queue)
        if d!=dist[u]:continue
        for v,w in out[u]:
            alt=d+w
            if alt<dist.get(v,math.inf):
                dist[v]=alt;ways[v]=0
                heapq.heappush(queue,(alt,v))
            if alt==dist[v]:ways[v]+=ways[u]
    return dist,ways
def metrics(g,kind):
    n=g['side'];m=n*n
    edges=[(u,p,v,1) for u,p,v,wrap,r,c in g['arcs'] if kind=='available' or
           (r if kind=='ranked' else c)]
    if 'express' in g:
        edges.extend((u,p,v,w if kind=='weighted' else 1) for u,p,v,w in g['express'])
    out=[[] for _ in range(m)];f=np.full((m,m),10000,dtype=np.int32)
    np.fill_diagonal(f,0)
    for u,p,v,w in edges:
        out[u].append((v,w));f[u,v]=min(f[u,v],w)
    # Matrix elimination, independent of heap ordering and path counters.
    for i in range(m):np.minimum(f,f[:,i,None]+f[i,None,:],out=f)
    ds=[];ways=[];ecc=[];cones=[];scc=set();balls=[];load=Counter()
    for u in range(m):
        d,k=paths(out,u)
        assert d=={int(v):int(f[u,v]) for v in np.flatnonzero(f[u]<10000)}
        ecc.append(max(d.values()));cones.append(len(d))
        scc.add(tuple(v for v in sorted(d) if f[v,u]<10000))
        balls.append(Counter(d.values()))
        for v in d:
            if u!=v:ds.append(d[v]);ways.append(k[v])
        # Ordered source-target pairs admitting this labelled arc on a shortest route.
        for a in d:
            for b,w in out[a]:
                if d[b]==d[a]+w:load[a,b]+=1
    diam=max(ecc)
    ball=' '.join(f'{sum(sum(row[j] for j in range(r+1)) for row in balls)/m:.6g}' for r in range(diam+1))
    degree=[len(row) for row in out]
    unique=[len(set(v for v,_ in row)) for row in out]
    # Two balanced contiguous-strip cuts, count both directions; upper bound only.
    cuts=[sum((perm(u)<m//2)!=(perm(v)<m//2) for u,p,v,w in edges)
          for perm in (lambda u:u,lambda u:u%n*n+u//n)]
    links=sum(abs(u%n-v%n)+abs(u//n-v//n) for u,p,v,w in edges)
    span=''
    if kind=='ranked':
        length=[0]*m;rank=lambda u:(u//n+u%n)%n
        for u in sorted(range(m),key=rank):
            for v,w in out[u]:
                assert rank(v)>rank(u)
                length[v]=max(length[v],length[u]+w)
        span=max(length)
    return dict(id=g['id'],hash=digest(g),mode=kind,n=n,arcs=len(edges),unique_arcs=sum(unique),
        duplicate=len(edges)-sum(unique),self_loops=sum(u==v for u,p,v,w in edges),
        degree=hist(degree),unique=hist(unique),ports=hist(p for u,p,v,w in edges),
        reachable_pairs=len(ds),missing=m*(m-1)-len(ds),scc_sizes=hist(map(len,scc)),cone=hist(cones),
        eccentricity=hist(ecc),diameter=diam,span=span,mean=round(sum(ds)/len(ds),8) if ds else '',
        distances=hist(ds),mean_ball=ball,paths_max=max(ways,default=0),paths_sum=sum(ways),
        cut_row=cuts[0],cut_col=cuts[1],peak_shortest_dag_load=max(load.values(),default=0),
        drawn_L1=links)
def write(path,rows):
    with path.open('w') as f:
        log=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        log.writeheader();log.writerows(rows)
def run(dest):
    dest.mkdir(exist_ok=True)
    graphs=dest/'descriptors'
    graphs.mkdir(exist_ok=True)
    rows=[];directions=[];catalog=[]
    for n in (2,7,8,14):
        for boundary in ['periodic','open']:
            for shape in offsets:
                for track in 'EN':
                    g=make(n,shape,track,boundary)
                    check(g,n,shape,track,boundary)
                    path=graphs/(g['id']+'.json')
                    assert save(g,path)==digest(g)
                    check(json.loads(path.read_bytes()),n,shape,track,boundary)
                    catalog.append(dict(id=g['id'],hash=digest(g),ports=g['ports'],
                                        wraps=sum(a[3] for a in g['arcs'])))
                    for mode in (['available'] if track=='N' else [])+['ranked','cyclic']:
                        rows.append(metrics(g,mode))
                    if track=='N' and boundary=='periodic':
                        out=[[] for _ in range(n*n)]
                        for u,p,v,*_ in g['arcs']:out[u].append((v,1))
                        d,_=paths(out,0)
                        q,r=1,1
                        for i in range(6):
                            directions.append(dict(id=g['id'],hash=digest(g),rotation=i,q=q,r=r,d=d[r%n*n+q%n]))
                            q,r=-r,q+r
    g=hierarchy();check_gateways(g);save(g,dest/'hierarchy.json')
    rows.extend(metrics(g,k) for k in ['unit','weighted'])
    write(dest/'metrics.csv',rows);write(dest/'orientations.csv',directions);write(dest/'catalog.csv',catalog)
    for r in rows:
        if r['n']==7 and r['mode'] in ['available','unit','weighted'] and 'periodic' in r['id']:
            print(*(r[k] for k in ['id','mode','arcs','diameter','mean','mean_ball']))
if __name__=='__main__':run(Path(sys.argv[1]))
