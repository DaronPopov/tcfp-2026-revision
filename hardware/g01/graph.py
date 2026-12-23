"""Constant sender-labelled port maps. Receiver pin p consumes sender port p."""
import hashlib, json
from pathlib import Path
cardinal=[(1,0),(0,1),(-1,0),(0,-1)]
axial=[(1,-1),(-1,1)]
extra=[(1,1),(-1,-1)]
offsets=dict(S4=cardinal,H6=cardinal+axial,S8=cardinal+extra[:1]+axial+extra[1:],H8=cardinal+axial+extra)
def encode(obj):
    return (json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n').encode()
def digest(obj):
    return hashlib.sha256(encode(obj)).hexdigest()
def make(n,shape,track,boundary='periodic'):
    assert n>=2 and track in ('E','N') and boundary in ('periodic','open')
    steps=offsets[shape]
    arcs=[]
    for u in range(n*n):
        y,x=divmod(u,n)
        for p,(dx,dy) in enumerate(steps):
            q,r=x+dx,y+dy
            wrap=not(0<=q<n and 0<=r<n)
            if wrap and boundary=='open':continue
            v=r%n*n+q%n
            rank=(x+y)%n
            dag=(rank<n-1 and p<2) if track=='E' else rank<(q+r)%n
            arcs.append([u,p,v,int(wrap),int(dag),int(track=='N' or p==1)])
    return dict(id=f'{track}{shape}_{n}_{boundary}',side=n,vertices=list(range(n*n)),
                ports=[[x,y,steps.index((-x,-y))] for x,y in steps],weight=1,delay=1,
                fields='sender port receiver wraps ranked cyclic',arcs=arcs)
def save(g,path):
    path.write_bytes(encode(g))
    assert json.loads(path.read_bytes())==g
    return digest(g)
