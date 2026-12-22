"""Small, dependency-free demonstration. Run from repository root."""
from portfolio import check, phases
from model import HI

for side in (2,7):
    for name in ('split','cone','reach'):
        size=side*side
        b=[1]*size if name=='split' else [HI if name=='reach' else 1]+[0]*(size-1)
        jobs=[check(side,name,b,[x]*size,'demo') for x in (-999,12345)]
        a,c=map(phases,jobs)
        assert a==c
        p=jobs[0]
        print(name,side,'body',*(hex(w) for w in p.words),'repeat',p.repeat)
        for r in range(side):
            print(*(int(bool(v)) if name=='reach' else v for v in a[r*side:(r+1)*side]))
