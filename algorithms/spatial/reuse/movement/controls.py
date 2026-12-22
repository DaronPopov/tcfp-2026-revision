"""Independent negative cases, ledger validation and held-out model sequences."""
from runtime import Session,Prefix,config,PAIR,HI,LO,Cache,MODES,Path
from replay import fixture,q
from measure import prepare,rows,root
from audit import incremental
from itertools import product
from random import Random
from dataclasses import replace

def reject(fn):
    try:
        fn()
    except ValueError:
        return
    raise AssertionError('unexpected acceptance')

def controls(n):
    c=config(n,'prefix')
    for bad in [replace(c,fields=(0,)*n**2),replace(c,weights=(0,)*4),
                replace(c,profile='other'),replace(c,image='other'),config(n,'signed')]:
        reject(lambda:Prefix(bad))
    b=[0]*n**2
    y=q.expected(c,b)
    good=lambda p,r:fixture(r,y)
    for fault in ('missing','short','extra','ack','status','stale-C','bias','field','phase'):
        s=Session(c,'both')
        def bad(p,r):
            ans=good(p,r)
            if fault=='missing':return ans[:-1]
            if fault=='short':return ans[:-1]+[ans[-1][:-1]]
            if fault=='extra':return ans+[b'']
            j=0 if fault=='ack' else -1
            pos={'ack':0,'status':3,'phase':7,'field':11,'stale-C':15,'bias':19}[fault]
            t=bytearray(ans[j]); t[pos]^=1; ans[j]=bytes(t)
            return ans
        reject(lambda:s.exchange(0,b,bad))
        reject(lambda:s.exchange(0,b,good))
    for event in ('reset','disconnect','abort','external','unknown-completion'):
        s=Session(c,'both')
        s.exchange(0,b,good)
        s.invalidate()
        reject(lambda:s.exchange(1,b,good))
    for wrong in (-1,1,2):
        reject(lambda:Session(c,'both').exchange(wrong,b,good))
    for invalid in (b[:-1],[LO-1]*n**2,[HI+1]*n**2,[False]*n**2):
        reject(lambda:Session(c,'both').exchange(0,invalid,good))
    # An opaque, silent program replacement can produce the same all-zero reply.
    # Observer cannot detect it. Offline byte audit MUST reject the mutated request.
    s=Session(c,'both')
    def cold(p,r):
        assert [x[:1] for x,_ in r]==[b'B',b'P',b'Z']
        cfg,upload,*_=q.Program('',n,c.weights,p.start,PAIR,n).packets()[::3]
        assert r[0][0]==cfg and r[1][0]==upload
        for altered in (cfg[:-5],upload[:-1]+b'\x00',b'P\x02\x01'):
            reject(lambda: check_request(altered,cfg,upload))
        return good(p,r)
    s.exchange(0,b,cold)
    def reload(p,r):
        assert p.reason=='fallback'
        reject(lambda:check_request(b'',r[0][0],r[1][0]))
        return cold(p,r)
    s.exchange(1,b,reload,True)
    # Corrupt the private shadow in violation of the trusted-memory contract.
    # A wrong terminal seed reaches the response validator even without launch.
    grid=list(y); grid[-1]=(0,0,1,0)
    s.state=(tuple(b),Cache(c,1,tuple(grid)))
    reject(lambda:s.exchange(2,b[:-1]+[7],lambda p,r:fixture(r,p.start)))
    print(n,'faults rejected, fallback confirmed, silent device identity outside contract')

def check_request(x,cfg,upload):
    if x not in (cfg,upload):
        raise ValueError()

def held(n):
    rng=Random(30300+n)
    c=config(n,'prefix')
    b=[0]*n**2
    seq=[]
    for v in range(64):
        for i in rng.sample(range(n*n),[0,1,2,n,n*n][v%5]):
            b[i]=rng.choice([LO,HI,-1,0,1,rng.randint(LO,HI)])
        seq.append(tuple(b))
    if n==2:
        seq.extend(product((-1,0,1),repeat=4))
    sessions=[Session(c,k) for k in ('priced','both')]
    old=z=[0]*n**2
    for v,b in enumerate(seq):
        y=q.expected(c,b)
        z=incremental(n,old,b,z)
        assert z==[t[0] for t in y]
        old=b
        def execute(p,r):
            trace=list(q.Program('',n,c.weights,p.start,PAIR,p.rounds).trace())
            end=trace[-1] if trace else p.start
            assert end==y
            return fixture(r,end)
        for s in sessions:
            assert s.exchange(v,b,execute)==tuple(y)
    print(n,'model versions',len(seq),'distinct',len(set(seq)),'policies',len(sessions))

for n in (2,7):
    controls(n)
    held(n)
    base=[x for x in rows(Path('research/reuse/rtl.jsonl')) if x['side']==n
          and x['kind']=='prefix' and x['policy']=='seed']
    new=[x for x in rows(root/'rtl.jsonl') if x['side']==n and x['mode']=='both']
    for a,b in zip(base,new,strict=True):
        assert a['events']==b['events'] and a['final']==b['final']
    for mode in MODES:
        assert [x[2]['digest'] for x in prepare(n,mode)]==[x['final'] for x in base]
    print(n,'matched complete seed event histories and seven answer streams')

# Stronger mutation audit against the retained complete per-version frames.
def audit_stream(n,records):
    s=Session(config(n,'prefix'),'both')
    versions=list(q.stream(n,'prefix'))
    if len(versions)!=len(records):
        raise ValueError('coalesced versions')
    for v,((label,b),rec) in enumerate(zip(versions,records,strict=True)):
        def exchange(p,route):
            if (v!=rec['version'] or [x.hex() for x,_ in route]!=rec['requests']
                or (label=='stale-version' and p.reason!='fallback')):
                raise ValueError('request identity or recovery')
            return list(map(bytes.fromhex,rec['responses']))
        s.exchange(v,b,exchange,label=='stale-version')

for n in (2,7):
    records=[r for r in rows(root/'rtl.jsonl') if r['side']==n and r['mode']=='both']
    audit_stream(n,records)
    reject(lambda:audit_stream(n,records[:2]+records[3:]))
    for v,r in enumerate(records):
        for key in ('requests','responses'):
            for j,frame in enumerate(r[key]):
                for cut in (0,2):
                    bad=r[key].copy()
                    bad[j]=frame[cut:] if cut else ''
                    altered=records.copy()
                    altered[v]={**r,key:bad}
                    reject(lambda:audit_stream(n,altered))
    print(n,'missing/truncated frame mutations',4*sum(len(r['requests']) for r in records),'and coalesced version rejected')
