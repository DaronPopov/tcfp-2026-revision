"""Paired stream ledger and offline CPU measurements. No I/O in timed loop."""
from replay import q,fixture,stream
from runtime import MODES,Session,config,sys,Path,pack
from audit import incremental
from time import perf_counter_ns as now
import json,tracemalloc,statistics,os

root=Path('research/movement')
def rows(path):
    return [json.loads(x) for x in path.read_text().splitlines()]

def prepare(n,mode):
    old=mode in ('full','plain','seed','fast')
    source=Path('research/reuse') if old else root
    key={'fast':'seed','wire':'both'}.get(mode,mode)
    records=[x for x in rows(source/'rtl.jsonl') if x['side']==n and x['kind']=='prefix'
             and x.get('mode',x.get('policy'))==key]
    c=config(n,'prefix')
    s=Session(c,mode)
    frames=[]
    for v,((label,b),r) in enumerate(zip(stream(n,'prefix'),records,strict=True)):
        assert (v,label,b)==(r['version'],r['label'],r['bias'])
        y=q.expected(c,b)
        assert r['final']==q.sha(q.raw(y))
        def inspect(p,route):
            requests=[x for x,_ in route]
            assert [x.hex() for x in requests]==r.get('packets',r.get('requests'))
            replies=fixture(route,y)
            if not old:
                assert [x.hex() for x in replies]==r['responses']
            total=lambda xs:sum(map(len,xs))
            if old:
                assert (total(requests),total(replies))==(r['rx'],r['tx'])
            gap=3 if n==2 else 4
            assert r['span']==max(0,(41+gap*2)*p.rounds-gap)
            assert r['commands']==p.rounds*2 and r['commits']==n*n*r['commands']
            record=dict(n=n,mode=mode,v=v,label=label,plan=p.reason,
                        sequence=''.join(chr(x[0]) for x in requests),
                        loads=len(p.slots),uploads=int(any(x[:1]==b'P' for x in requests)),
                        request=total(requests),reply=total(replies),transactions=len(route),
                        cycles=r['span'],commands=r['commands'],receipts=r['commits'],
                        returned=n*n,digest=r['final'])
            frames.append((pack('>'+str(len(b))+'i',*b),replies,record))
            return replies
        assert s.exchange(v,b,inspect,label=='stale-version')==tuple(y)
    return frames

def bench(n,mode,frames):
    c=config(n,'prefix')
    from struct import Struct
    parse=Struct('>'+str(n*n)+'i').unpack
    def run(detail=False):
        times=[]
        start=now() if detail else 0
        if mode=='cpu':
            old=y=[0]*(n*n)
        else:
            s=Session(c,mode)
        if detail:
            t=now()
            times.append(t-start)
        for v,(buf,answers,row) in enumerate(frames):
            b=parse(buf)
            if mode=='cpu':
                y=incremental(n,old,b,y)
                old=b
                out=tuple(y)
            else:
                def receive(p,route):
                    nonlocal mid
                    if detail:
                        mid=now()
                    return answers
                mid=0
                grid=s.exchange(v,b,receive,row['label']=='stale-version')
                out=tuple(x[0] for x in grid)
            if detail:
                end=now()
                if mode=='cpu':
                    times.append(end-t)
                else:
                    times.append([mid-t,end-mid])
                t=end
        return times if detail else out
    expected=tuple(q.reference(n,parse(frames[-1][0]),'prefix'))
    for _ in range(2):
        assert run()==expected
    tracemalloc.start()
    run()
    peak=tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    samples=[]
    stages=[]
    for _ in range(11):
        t=now()
        for j in range(20):
            run()
        samples.append((now()-t)//20)
        stages.append(run(True))
    return dict(n=n,mode=mode,ns=samples,peak=peak,stages=stages)

def audit(n,frames):
    c=config(n,'prefix')
    from struct import unpack
    def f():
        for buf,_,_ in frames:
            q.expected(c,unpack('>'+str(n*n)+'i',buf))
    f(); f()
    samples=[]
    for _ in range(11):
        t=now(); f()
        samples.append(now()-t)
    return dict(n=n,mode='audit',ns=samples)

if __name__=='__main__':
    assert __debug__
    timing='time' in sys.argv
    if timing:
        assert len(os.sched_getaffinity(0))==1
    for n in (2,7):
        for mode in MODES:
            frames=prepare(n,mode)
            if timing:
                print(json.dumps(bench(n,mode,frames)))
            else:
                for _,_,row in frames:
                    print(json.dumps(row))
        if timing:
            print(json.dumps(bench(n,'cpu',frames)))
            print(json.dumps(audit(n,frames)))
