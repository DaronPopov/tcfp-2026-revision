from moments import *
from hashlib import sha256
from tempfile import TemporaryDirectory
import subprocess,json
from query import answer

root=Path('research/moments')
def serialize(m,ident,t):
    return pack('>4sIHH',b'M061',ident,len(m),t)+b''.join(pack('>iq',*v) for v in m)

def construct(n,x,route,rep,ident):
    frames=[(j['packets'],row) for j,row in zip(jobs(n,x,route),rep,strict=True)]
    return serialize(merge(n,x,route,frames),ident,len(x[0]))

def query_check(z,x,ident):
    d,t=shape(x)
    queries=[0,1,-1,-32768,32767]+[i*251-32000 for i in range(252)]
    with TemporaryDirectory() as wd:
        got=subprocess.check_output([sys.executable,'-I',Path(__file__).with_name('query.py').resolve(),
             *map(str,[ident,d,t,*queries])],cwd=wd,input=z,env={})
    expect=b''.join(pack('>q',sum((k-c)**2 for k in row)) for c in queries for row in x)
    assert got==expect
    return sha256(got).hexdigest()

def run():
    rtl=list(map(json.loads,(root/'rtl.jsonl').read_text().splitlines()))
    for ident,(name,x) in enumerate(inputs(),1):
        d,t=shape(x)
        z=serialize(oracle(x),ident,t)
        for n in (2,7):
            for route in routes:
                matches=[v for v in rtl if (v['n'],v['route'])==(n,route)]
                busy,=set(v['outer'] for v in matches)
                req=rx=tx=0
                stream=sha256()
                frames=[]
                for j in jobs(n,x,route):
                    states=list(trace(j))
                    p=j['packets']
                    b=replies(j,states)
                    if name=='fixture':
                        rec=matches[len(frames)]
                        assert [v.hex() for v in p]==rec['requests']
                        assert [v.hex() for v in b]==rec['responses']
                        b=list(map(bytes.fromhex,rec['responses']))
                    col,a=j['offset']
                    want=oracle([row[a:a+n] for row in x[col:col+n]])
                    end=states[-1][-n:]
                    saved=states[n-2][-n:] if route=='fresh' else end
                    assert [(u[0 if route=='fresh' else 3],v[0]) for u,v in zip(saved,end)][:len(want)]==[(256*s,e) for s,e in want]
                    frames.append(b)
                    req+=sum(map(len,p)); rx+=sum(map(len,b)); tx+=len(p)
                    for h,k in zip(p,b,strict=True): stream.update(h+k)
                got=construct(n,x,route,frames,ident)
                if len(sys.argv)>1:
                    stem=Path(sys.argv[1],f"{name}.{n}.{route}")
                    Path(str(stem)+".rx").write_bytes(b"".join(sum(frames,[])))
                    Path(str(stem)+".tx").write_bytes(b"".join(p for j in jobs(n,x,route) for p in j["packets"]))
                    Path(sys.argv[1],name+".z").write_bytes(got)
                assert got==z
                out=query_check(got,x,ident)
                print(json.dumps(dict(name=name,n=n,route=route,D=d,T=t,blocks=len(frames),
                    request=req,reply=rx,transactions=tx,busy=len(frames)*busy,
                    summary=len(z),frames_sha=stream.hexdigest(),summary_sha=sha256(z).hexdigest(),
                    answers_sha=out),sort_keys=True),flush=True)
        if len(sys.argv)>1:
            Path(sys.argv[1],name+'.in').write_text(' '.join(map(str,[ident,d,t,*sum(x,[])])))
if __name__=='__main__': run()
