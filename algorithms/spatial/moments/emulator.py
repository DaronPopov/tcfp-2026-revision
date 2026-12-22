"""Batch all model retirement states through the historical C++ implementation."""
from moments import *
import subprocess

for name,x in inputs():
    for n in (2,7):
        for route in routes:
            lines=[]
            want=[]
            for j in jobs(n,x,route):
                w=j['words']
                i=j['seam']
                for part in ([w[:i],w[i:]] if route=='fresh' else [w]):
                    lines.append(' '.join(map(str,[n,6,0,1,len(part),*NORTH,
                                                *(v for t in j['grid'] for v in t),*part])))
                want.extend(raw(h) for h in trace(j))
            actual=subprocess.check_output([sys.argv[1]],input='\n'.join(lines)+'\n',
                                           text=True,timeout=120)
            for state,row in zip(want,actual.splitlines(),strict=True):
                assert state==pack('>'+str(4*n*n)+'i',*map(int,row.split()[1:]))
            print(name,n,route,len(want))
