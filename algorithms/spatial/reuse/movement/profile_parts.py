"""Component microprofiles with fixed decoded arguments. Never add to stream times."""
from runtime import Prefix,config,plan,graph,Cache,pack,Path
from replay import q,stream
from planner import validate,domain,depths
from time import perf_counter_ns
from struct import iter_unpack
import json,os
assert __debug__ and len(os.sched_getaffinity(0))==1
for n in (2,7):
    c=config(n,'prefix')
    cert=Prefix(c)
    cases=[]
    old=g=None
    for v,(name,b) in enumerate(stream(n,'prefix')):
        y=tuple(q.expected(c,b))
        if v and name!='stale-version':
            cache=Cache(c,v-1,g)
            p=plan(c,v-1,old,b,cache)
            z=cert.fast(b,old,g,False)
            assert p.packets==z.packets and p.start==z.start
            cases.append((old,g,b,set(p.slots),p,q.raw(y),y))
        old,g=b,y
    for name,fn in [
        ('static',lambda a,g,b,e,p,x,y:Prefix(c)),
        ('domain',lambda a,g,b,e,p,x,y:domain(c,b)),
        ('graph',lambda a,g,b,e,p,x,y:graph(c)),
        ('depths',lambda a,g,b,e,p,x,y:depths(c,e)),
        ('validate',lambda a,g,b,e,p,x,y:validate(c,g,a)),
        ('detect',lambda a,g,b,e,p,x,y:[i for i in cert.ids if a[i]!=b[i]]),
        ('fast_plan',lambda a,g,b,e,p,x,y:cert.fast(b,a,g,False)),
        ('fuse',lambda a,g,b,e,p,x,y:cert.route(p,True)),
        ('decode',lambda a,g,b,e,p,x,y:tuple(iter_unpack('>4i',x))),
        ('equations',lambda a,g,b,e,p,x,y:cert.check(y,b))]:
        samples=[]
        for trial in range(13):
            start=perf_counter_ns()
            for j in range(20):
                for case in cases:
                    fn(*case)
            if trial>=2:
                samples.append((perf_counter_ns()-start)//(20*len(cases)))
        print(json.dumps(dict(n=n,part=name,versions=len(cases),ns=samples)))
