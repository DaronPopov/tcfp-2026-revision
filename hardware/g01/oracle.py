"""Independent receiver construction via translated row/column permutations."""
from collections import deque
def compass(shape):
    return {'S4':'E S W N','H6':'E S W N NE SW','H8':'E S W N NE SW SE NW',
           'S8':'E S W N SE NE SW NW'}[shape].split()
def expected(n,shape,track,boundary='periodic'):
    names=compass(shape)
    rows=[]
    for v in range(n*n):
        row,col=divmod(v,n)
        for p,name in enumerate(names):
            i=row+('N' in name)-('S' in name)
            j=col+('W' in name)-('E' in name)
            wrap=i in (-1,n) or j in (-1,n)
            if wrap and boundary=='open':continue
            u=(i+n if i<0 else 0 if i==n else i)*n+(j+n if j<0 else 0 if j==n else j)
            def rank(k):
                r,c=divmod(k,n)
                return r+c-n if r+c>=n else r+c
            ranked=rank(u)<rank(v) and (track=='N' or name in ('E','S'))
            cyclic=track=='N' or name=='S'
            rows.append([u,p,v,int(wrap),int(ranked),int(cyclic)])
    return sorted(rows)
def check(g,n,shape,track,boundary='periodic'):
    assert g['id']==f'{track}{shape}_{n}_{boundary}'
    assert g['side']==n and g['vertices']==list(range(n*n)) and g['weight']==g['delay']==1
    assert g['arcs']==expected(n,shape,track,boundary)
    assert g['fields']=='sender port receiver wraps ranked cyclic'
    ports=g['ports']
    assert len(ports)==int(shape[1])
    for name,(dx,dy,rev) in zip(compass(shape),ports,strict=True):
        assert dx==('E' in name)-('W' in name) and dy==('S' in name)-('N' in name)
        assert 0<=rev<len(ports)
    arcs={(u,p):v for u,p,v,*_ in g['arcs']}
    for (u,p),v in arcs.items():
        dx,dy,rev=ports[p]
        assert ports[rev]==[-dx,-dy,p] and arcs[v,rev]==u
        assert v==((u//n+dy)%n)*n+(u%n+dx)%n
def adj(n,shape,track,ring):
    out=[[] for i in range(n*n)]
    for u,p,v,_,dag,cyc in expected(n,shape,track):
        if (cyc if ring else dag):out[u].append(v)
    return out
def search(out,roots):
    dist=dict.fromkeys(roots,0)
    q=deque(dist)
    while q:
        u=q.popleft()
        for v in out[u]:
            if v not in dist:
                dist[v]=dist[u]+1
                q.append(v)
    return dist
def bits(indices):
    return sum(1<<i for i in set(indices))
def observe(n,out,raw,init):
    src={i for i,v in enumerate(raw.to_bytes(n*n,'little')) if 10<=v<128 and not init}
    answer=search(out,src)
    trip=bits(c for c in range(n) if all(r*n+c in answer for r in range(n)))
    return src,set(answer),trip

def check_gateways(g):
    """Independent patch partition. Inter-gateway labels refer to cardinal directions."""
    assert g['id']=='HIER_7_periodic'
    plain=dict(g,id='NS4_7_periodic')
    gateways=plain.pop('gateways')
    lanes=plain.pop('express')
    check(plain,7,'S4','N')
    blocks={}
    for v in range(49):
        row,col=divmod(v,7)
        blocks.setdefault((row//3,col//3),[]).append(v)
    assert sorted(map(len,blocks.values()))==[1,3,3,3,3,9,9,9,9]
    assert gateways==[min(s) for s in blocks.values()]
    directions={(0,1):4,(1,0):5,(0,-1):6,(-1,0):7}
    want=[]
    for (row,col),a in blocks.items():
        for (r,c),z in blocks.items():
            if abs(r-row)+abs(c-col)==1:
                want.append([min(a),directions[r-row,c-col],min(z),2])
    assert len(lanes)==24 and sorted(lanes)==sorted(want)
