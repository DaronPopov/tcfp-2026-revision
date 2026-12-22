"""Paired accounting and local CPU comparison. Read-only inputs."""
from planner import config,Cache,validate,plan,Path,sys
from cases import stream
from qualify import expected
from audit import incremental,delta
import json,csv,statistics,time

def versions(rows):
    for n in (2,7):
        prior=None
        for r in rows:
            if r['side']!=n or r['policy']!='seed':
                continue
            k=r['kind']
            same=lambda v: (v['kind'],v['side'],v['version'])==(k,n,r['version'])
            peers={v['policy']:v for v in rows if same(v)}
            assert all(v['final']==r['final'] and v['bias']==r['bias'] for v in peers.values())
            b=r['bias']
            certificate='na'
            if k=='prefix':
                z=[t[0] for t in expected(config(n,k),b)]
                if prior is not None:
                    assert incremental(n,prior,b,y)==z
                    correction=delta(n,prior,b,y)
                    assert correction is None or correction==z
                    certificate='reject' if correction is None else 'safe'
                prior,y=b,z
            if r['version'] and r['action']!='fallback':
                assert all(r['depth'][i] for i in r['actual'][0]+r['actual'][2])
            yield [n,k,r['version'],r['label'],len(r['changed']),sum(bool(h) for h in r['depth']),
                   *map(len,r['actual']),certificate,r['action'],
                   *(peers[p][key] if p in peers else '' for p in ('full','plain','seed')
                     for key in ('commands','commits','span','rx','tx','transactions'))]

def account(rows):
    w=csv.writer(sys.stdout,lineterminator='\n')
    w.writerow('side kind version label edits budget_sites phase_diff field_diff coupling_diff bias_diff delta action'.split()+
               [p+'_'+k for p in ('full','plain','seed') for k in ('cmd','commits','cycles','rx','tx','packets')])
    w.writerows(versions(rows))

def timing(n):
    c=config(n,'prefix')
    frames=[]
    old=cache=None
    for v,(label,b) in enumerate(stream(n,'prefix')):
        g=tuple(expected(c,b))
        frames.append((old,b,cache,v-1))
        cache=Cache(c,v-int(label=='dense'),g)
        old=b
    def host(policy):
        for a,b,s,v in frames:
            plan(c,v,a,b,s,policy)
        assert validate(c,cache.grid,old)
    def serial():
        for _,b,_,_ in frames:
            y=[0]*len(b)
            for i,x in enumerate(b):
                y[i]=min(2147483647,max(-2147483648,x+(y[i-n] if i>=n else 0)))
        return y
    def suffix():
        y=[0]*(n*n)
        for a,b,_,_ in frames:
            y=incremental(n,a if a is not None else [0]*(n*n),b,y)
        return y
    assert serial()==suffix()==[t[0] for t in cache.grid]
    for name,fn in [('serial',serial),('suffix',suffix),*((p,lambda p=p:host(p)) for p in ('full','plain','seed'))]:
        fn()
        runs=[]
        for _ in range(9):
            t=time.perf_counter_ns()
            for _ in range(30):
                fn()
            runs.append(round((time.perf_counter_ns()-t)/30))
        print(json.dumps(dict(side=n,method=name,versions=len(frames),ns_per_stream=runs,median=statistics.median(runs))))

if __name__=='__main__':
    if len(sys.argv)>1:
        for n in (2,7):
            timing(n)
    else:
        account(list(map(json.loads,Path('research/reuse/rtl.jsonl').read_text().splitlines())))
