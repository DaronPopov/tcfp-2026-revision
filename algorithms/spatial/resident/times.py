"""Timing from warm decoded inputs. Python and native intervals never overlap."""
from pipeline import *
import json,os,subprocess
from time import perf_counter_ns as now

def bench(f):
    samples=[]
    for trial in range(13):
        start=now()
        for _ in range(40): f()
        if trial>=2: samples.append(now()-start)
    return samples

assert __debug__ and len(os.sched_getaffinity(0))==1
data=' '.join(str(v) for n in (2,7) for k in KINDS for x in inputs(n) for v in x)
lines=iter(subprocess.check_output([sys.argv[1]],input=data,text=True).splitlines())
records=list(map(json.loads,Path('research/resident/rtl.jsonl').read_text().splitlines()))
for n in (2,7):
    xs=list(inputs(n))
    for kind in KINDS:
        expected=[spec(n,kind,x) for x in xs]
        def emit(method,den,t):
            print(json.dumps(dict(n=n,kind=kind,method=method,calls=den,ns=t)))
        for contract in ('final','checkpoint'):
            for method in ('simple','fast'):
                v=list(map(int,next(lines).split()))
                assert v[:-11]==[q for s,y in expected for q in y+(s if contract=='checkpoint' else [])]
                emit(contract+'-'+method,60000,v[-11:])
        for route in ROUTES:
            rec=[r for r in records if (r['n'],r['kind'],r['route'])==(n,kind,route)]
            saved=[[bytes.fromhex(b) for b in r['responses']] for r in rec]
            for cold in (True,False):
                frames=[s if cold or i else s[2:] for i,s in enumerate(saved)]
                if cold: frames=[saved[0]]
                session=Lease(n,kind,route)
                session.replay(xs[0],saved[0])
                def host():
                    for x,replies in zip(xs,frames):
                        j,out=(Lease(n,kind,route) if cold else session).replay(x,replies)
                    return out
                assert host()[-1]==expected[len(frames)-1][1]
                emit(route+('-cold' if cold else '-warm'),40*len(frames),bench(host))
        def audit():
            for x in xs:
                job=build(n,kind,x,'flat',True)
                states=list(trace(job))
                assert observe(job,frames_fn(job,states))[-1]==spec(n,kind,x)[1]
        from pipeline import frames as frames_fn
        emit('python-audit',120,bench(audit))
assert next(lines,None) is None
