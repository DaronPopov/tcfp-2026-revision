"""Finite counterexamples and independent checks of ideal and constrained graphs."""
from collections import Counter
from itertools import product
from pathlib import Path
import sys,csv
sys.path.insert(0,'hardware/g01')
from graph import make,offsets,digest
from oracle import adj,bits,observe,search,expected
def advance(out,src,x):
    return src|{v for u in x for v in out[u]}
def claims():
    for shape,steps in offsets.items():
        ball={(0,0)}
        for r in range(33):
            assert len(ball)==dict(S4=1+2*r*(r+1),H6=1+3*r*(r+1),
                                   S8=(2*r+1)**2,H8=(2*r+1)**2)[shape]
            ball|={(x+a,y+b) for x,y in ball for a,b in steps}
        print('infinite balls through 32',shape)
    for n in (2,7,8,14):
        for track,shape in product('EN',offsets):
            h=digest(make(n,shape,track))
            dag=adj(n,shape,track,0)
            ranked=sorted(range(n*n),key=lambda i:(i//n+i%n)%n)
            length=[0]*(n*n);count=[1]*(n*n)
            for u in ranked:
                for v in dag[u]:
                    assert (u//n+u%n)%n < (v//n+v%n)%n
                    if length[u]+1>length[v]:
                        length[v]=length[u]+1;count[v]=0
                    if length[u]+1==length[v]:count[v]+=count[u]
            assert max(length)==n-1
            # Old state at 0 alone survives exactly n−1 zero-source steps.
            x={0}
            for i in range(n-1):x=advance(dag,set(),x)
            assert n-1 in x and not advance(dag,set(),x)
            out=adj(n,shape,track,1)
            wrong=set(search(out,[0]))
            assert advance(out,set(),wrong)==wrong and wrong
            assert not advance(out,set(),set())
            for u in range(n*n):
                closure=search(out,[u])
                assert len(closure)==(n*n if track=='N' else n)
                x=set()
                for k in range(max(closure.values())+1):
                    x=advance(out,{u},x)
                    assert x=={v for v,d in closure.items() if d<=k}
            print(n,track,shape,h,'rank horizon',n,'max longest paths',max(count),'unsupported cycle',len(wrong))
        # Explicit segmented independent scans and independent branches.
        for split in [False,True]:
            out=[[] for _ in range(n*n)]
            for c in range(n):
                for r in range(n-1):
                    if split and r+1==n//2:continue
                    u=r*n+c;out[u].append(u+n)
            for c in range(n):
                assert set(search(out,[c]))=={i*n+c for i in range(n//2 if split else n)}
            print(n,'split',split,'horizon',1+max(max(search(out,[u]).values()) for u in range(n*n)))
        if n>2:
            e=search(adj(n,'S4','E',0),[0])
            assert 1 in e and n in e and n+1 in e
            # Multiple ordered paths, both legs of the diamond contribute.
            assert sum(n+1 in adj(n,'S4','E',0)[u] for u in [1,n])==2
            for key in ['S4','H6','S8','H8']:
                assert adj(n,key,'E',0)==adj(n,'S4','E',0)
                assert adj(n,key,'E',1)==adj(n,'S4','E',1)
    # Full reachable-set deletion for every 2-square old/new bitmap pair.
    for shape,track,ring in product(offsets,'EN',[0,1]):
        out=adj(2,shape,track,ring)
        for a,b in product(range(16),repeat=2):
            old,new=({i for i in range(4) if v>>i&1} for v in [a,b])
            x=set() if ring and old-new else set(search(out,old))
            for _ in range(4):x=advance(out,new,x)
            assert x==set(search(out,new))
    print('4096 side-two source transitions checked')
    for n in [7,8,14]:
        a=adj(n,'S4','N',0);b=adj(n,'H8','N',0)
        for i in range(n*n):
            x=set(search(a,[i]));y=set(search(b,[i]))
            if x!=y:
                print(n,'ranked witness',i,'S4',len(x),'H8',len(y),'extra',sorted(y-x))
                break
        else:raise AssertionError('missing changed semantics witness')
    # Clipping is order sensitive, and a negative quantized half-step can stall.
    high=2**31-1
    clip=lambda x:max(-2**31,min(x,high))
    assert clip(clip(high+1)-1)==high-1!=clip(high+clip(1-1))
    assert (-1)//2==-1 and 1//2==0 and 1+1!=1
    print('numeric rejection controls PASS')
if __name__=='__main__':claims()
