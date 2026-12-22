"""Feed precomputed requests to the unchanged A02 simulator and check all bytes."""
from runtime import Session,config,PAIR,DONE,ACK,Path,sys
from cases import stream
import qualify as q
import json

def fixture(route,y):
    return [(DONE if req[:1] in (b'Z',b'Y') else ACK)+q.raw([y[i] for i in ids])
            for req,ids in route]

def jobs(n):
    c=config(n,'prefix')
    for mode in ('both','priced'):
        s=Session(c,mode)
        for v,(label,b) in enumerate(stream(n,'prefix')):
            y=q.expected(c,b)
            capture=[]
            def exchange(p,route):
                capture.extend((p,route))
                return fixture(route,y)
            assert s.exchange(v,b,exchange,label=='stale-version')==tuple(y)
            p,route=capture
            p.packets=[x for x,_ in route]
            replies=fixture(route,y)
            model=list(q.Program('',n,c.weights,p.start,PAIR,p.rounds).trace())
            assert (model[-1] if model else p.start)==y
            rec=dict(side=n,kind='prefix',mode=mode,version=v,label=label,bias=b,
                     action=p.reason,slots=p.slots,rounds=p.rounds,
                     requests=[x.hex() for x in p.packets],responses=[x.hex() for x in replies],
                     final=q.sha(q.raw(y)))
            yield rec,p,model,replies

if __name__=='__main__':
    assert __debug__
    q.versions=jobs
    q.run(int(sys.argv[1]),Path(sys.argv[2]).resolve())
