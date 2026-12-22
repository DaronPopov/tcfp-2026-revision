"""Generate audit ledger and transient native fixtures. Only the 8x8 uses RTL replies."""
from features import *
import json,subprocess

def sweep(name,x,n,exe,d):
    blocks=list(jobs(n,x))
    lines=[]
    for j in blocks:
        args=[n,6,0,1,len(j['words']),*NORTH,*(v for tile in j['grid'] for v in tile),*j['words']]
        lines.append(' '.join(map(str,args)))
    cpp=iter(subprocess.check_output([exe],input='\n'.join(lines)+'\n',text=True).splitlines())
    rtl=[r for r in map(json.loads,(ROOT/'rtl.jsonl').read_text().splitlines()) if r['n']==n]
    assert len(set(r['outer'] for r in rtl))==1
    frames=[]
    clips=0
    for idx,j in enumerate(blocks):
        states=list(trace(j))
        clocks=0
        for state in states:
            cyc,*v=map(int,next(cpp).split())
            assert raw(state)==pack('>'+str(len(v))+'i',*v)
            clocks+=cyc
        assert clocks+(len(states)-1)*(3 if n==2 else 4)==rtl[0]['spans'][0]
        rep=fixture(j,states)
        if name=='fixture':
            assert [p.hex() for p in j['packets']]==rtl[idx]['requests']
            actual=list(map(bytes.fromhex,rtl[idx]['responses']))
            assert actual==rep
            rep=actual
        frames.append((j['packets'],rep))
        clips+=sum(v[0]==HI for v in iter_unpack('>4i',rep[-1][1:]))
    assert next(cpp,None) is None
    lo,hi=bounds(n,x,frames)
    count,edges=audit(x,lo,hi)
    energy,ans=reference(x)
    D,T=shape(x)
    req,rep=(b''.join(p for pair in frames for p in pair[idx]) for idx in range(2))
    buf=b''.join(pack('>'+str(T)+'h',*col) for col in x)
    k=T*512**2
    file=d/(name+str(n)+'.fixture')
    with file.open('w') as f:
        print(name,n,D,T,file=f)
        for row in x: print(*row,file=f)
        print(*lo,file=f);print(*hi,file=f)
        print(ans.hex(),req.hex(),rep.hex(),file=f)
    return dict(name=name,source='rtl' if name=='fixture' else 'model',side=n,D=D,T=T,K=k,
        X=sha(buf),answer=sha(pack('>'+str(D)+'I',*lo)+ans),request=sha(req),reply=sha(rep),
        input=len(buf),issued=len(blocks),padding=n*n*len(blocks)-D*T,
        request_bytes=len(req),reply_bytes=len(rep),transactions=len(blocks)*3+2,
        useful_energy_bytes=D*4,returned_state_bytes=D*16*((T+n-1)//n),
        clipped_blocks=clips,commands=len(blocks)*len(j['words']),receipts=len(blocks)*len(j['words'])*n*n,
        outer=len(blocks)*rtl[0]['outer'],pairs=D*(D-1)//2,direct=sum(v>0 for v in energy)*(sum(v>0 for v in energy)-1)//2,
        b1=sum(1 for _ in schedule(energy,k)),b2=count,edges=edges)

if __name__=='__main__':
    assert __debug__
    for name,x in cases():
        pair=[sweep(name,x,n,sys.argv[1],Path(sys.argv[2])) for n in (2,7)]
        assert pair[0]['answer']==pair[1]['answer']
        for row in pair: print(json.dumps(row),flush=True)
