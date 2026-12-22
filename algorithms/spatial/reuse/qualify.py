"""One continuous byte-level RTL session per side. No device access."""
from planner import Cache,config,graph,plan,validate,PAIR,Program,Path,sys,pack
from cases import stream,KINDS
from portfolio import reference
from check import raw,sha,unpack
import json,subprocess

def expected(c,b):
    n=c.n
    outputs=reference(n,b,c.kind)
    start=[(0,f,0,x) for f,x in zip(c.fields,b)]
    full=list(Program('',n,c.weights,start,PAIR,max(graph(c)[0])+1).trace())[-1]
    assert [x[0] for x in full]==outputs and validate(c,full,b)
    return full

def versions(n):
    for kind in KINDS:
        c=config(n,kind)
        for policy in (('full','plain','seed') if kind=='prefix' else ('full','seed')):
            old=prev=cache=None
            for v,(label,b) in enumerate(stream(n,kind)):
                p=plan(c,v-1,old,b,cache,policy)
                y=expected(c,b)
                model=list(Program('',n,c.weights,p.start,PAIR,p.rounds).trace())
                assert (model[-1] if model else p.start)==y,(kind,label,policy)
                before=prev or [(0,0,0,0)]*(n*n)
                diff=lambda i:[j for j,t in enumerate(y) if before[j][i]!=t[i]]
                rec=dict(side=n,kind=kind,policy=policy,version=v,label=label,action=p.reason,
                         bias=b,changed=[i for i,x in enumerate(b) if old is None or x!=old[i]],
                         depth=p.h,actual=[diff(i) for i in range(4)],rounds=p.rounds,
                         loads=p.slots,packets=[x.hex() for x in p.packets],
                         rx=sum(map(len,p.packets)),transactions=len(p.packets))
                responses={66:b'\x06',76:b'\x06',80:b'\x06',89:bytes.fromhex('00010004'),81:b'\x06'+raw(y)}
                replies=[responses[x[0]] for x in p.packets]
                rec.update(tx=sum(map(len,replies)),final=sha(raw(y)))
                yield rec,p,model,replies
                old,prev=b,y
                # Force a mismatch only immediately before the named version.
                cache=Cache(c,v,tuple(y))
                if label=='dense':
                    cache=Cache(c,v-1,tuple(y))

def verify(rec,p,model,replies,lines,cpp):
    n=rec['side']
    actual=bytes.fromhex(''.join(t[1] for t in lines if t[0]=='T'))
    assert actual==b''.join(replies)
    loads=[(int(t[1],16),unpack(t[2])) for t in lines if t[0]=='L']
    assert loads==[(16*(i//n)+i%n,raw([p.start[i]])) for i in p.slots]
    it=iter(t for t in lines if t[0] in ('I','S','P','D'))
    events=[]
    g=p.start
    for word,out in zip(PAIR*p.rounds,model,strict=True):
        a,t,w,*x=next(it)
        issue=int(t)
        assert a=='I' and int(w,16)==word and b''.join(map(unpack,x))==raw(g)
        if not events:
            origin=issue
        else:
            assert issue-done==(3 if n==2 else 4)
        assert next(it)==['S',str(issue+9)]
        a,u,mask=next(it)
        assert a=='P' and int(mask,16)==(1<<(n*n))-1
        a,z,*x=next(it)
        done=int(z)
        clocks,*vals=map(int,next(cpp).split())
        assert a=='D' and done-issue==clocks and int(u)==done-2
        assert raw(out)==b''.join(map(unpack,x))==pack('>'+str(len(vals))+'i',*vals)
        events.append([w,issue-origin,sha(raw(g)),int(u)-origin,mask,done-origin,sha(raw(out))])
        g=out
    assert next(it,None) is None
    rec.update(events=events,commands=len(events),commits=n*n*len(events),span=events[-1][5] if events else 0)
    return rec

def run(n,d):
    c=config(n,'prefix')
    files=[]
    for path,h in json.loads(Path('hardware/profiles',c.profile+'.json').read_text())['ordered_inputs']:
        assert sha(Path(path).read_bytes())==h
        if path.endswith('.v'):
            files.append(path)
    subprocess.run(['iverilog','-g2012','-s','stream','-o',d/'sim',
                    *(['-DSMALL','-DH01_SIM'] if n==2 else []),*files,
                    'algorithms/spatial/reuse/stream.sv'],check=True,timeout=90)
    jobs=list(versions(n))
    data=[]
    with (d/'stim').open('w') as f:
        for j,(r,p,model,replies) in enumerate(jobs):
            print(j,len(p.packets),file=f)
            for x,y in zip(p.packets,replies,strict=True):
                print(len(x),len(y),*x,file=f)
            if p.rounds:
                args=[n,6,0,p.rounds,2,*config(n,r['kind']).weights,*(x for t in p.start for x in t),*PAIR]
                data.append(' '.join(map(str,args)))
    cpp=iter(subprocess.check_output([d/'oracle'],input='\n'.join(data)+'\n',text=True).splitlines())
    log=d/f'events{n}'
    with log.open('x') as f:
        subprocess.run(['vvp','sim'],cwd=d,stdout=f,check=True,timeout=650)
    s=log.read_text()
    assert 'COMPLETE' in s
    for j,(block,job) in enumerate(zip(('\n'+s).split('\nB ')[1:],jobs,strict=True)):
        lines=[x.split() for x in block.splitlines()]
        assert lines.pop(0)==[str(j)]
        print(json.dumps(verify(*job,lines,cpp),separators=(',',':')))
    assert next(cpp,None) is None

if __name__=='__main__':
    assert __debug__
    run(int(sys.argv[1]),Path(sys.argv[2]).resolve())
