"""Replay only simulated byte streams, never a serial device."""
import json, subprocess, sys, hashlib
from pathlib import Path
from model import controls, historical, pack

def sha(b):
    return hashlib.sha256(b).hexdigest()

def raw(g):
    return b''.join(pack('>4i',*t) for t in g)

def unpack(s):
    return bytes.fromhex(s)[12:]+bytes.fromhex(s)[8:12]+bytes.fromhex(s)[4:8]+bytes.fromhex(s)[:4]

def run(n,cases,d):
    key='H05-C' if n==2 else 'A200T-P1'
    profile=json.loads(Path('hardware/profiles',key+'.json').read_text())
    sources=[]
    for path,h in profile['ordered_inputs']:
        assert sha(Path(path).read_bytes())==h
        if path.endswith('.v'):
            sources.append(path)
    subprocess.run(['iverilog','-g2012','-s','spatial','-o',d/'sim',
                    *(['-DSMALL','-DH01_SIM'] if n==2 else []),*sources,
                    'algorithms/spatial/bench.sv'],check=True,timeout=90)
    expected=[]
    with (d/'stim').open('w') as f:
        for idx,p in enumerate(cases):
            trace=list(p.trace())
            rx=[b'\x06',b'\x06',b'\x06'+raw(p.grid),b'\x06',bytes.fromhex('00010004'),b'\x06'+raw(trace[-1])]
            print(idx,file=f)
            for tx,r in zip(p.packets(),rx,strict=True):
                print(len(tx),len(r),*tx,file=f)
            expected.append(b''.join(rx))
    with (d/'events').open('w') as f:
        subprocess.run(['vvp','sim'],stdout=f,cwd=d,timeout=240,check=True)
    lines=(d/'events').read_text().splitlines()
    assert 'COMPLETE' in lines
    groups=('\n'+'\n'.join(lines)).split('\nB ')[1:]
    for idx,(p,s) in enumerate(zip(cases,groups,strict=True)):
        events=[l.split() for l in s.splitlines()]
        assert events.pop(0)==[str(idx)]
        received=bytes.fromhex(''.join(l[1] for l in events if l[0]=='T'))
        assert received==expected[idx],(p.name,len(received),received[:6],received[-10:],expected[idx][-10:])
        it=iter(l for l in events if l[0] in ('I','S','P','D'))
        params=[n,6,0,p.repeat,len(p.words),*p.weights,*(x for t in p.grid for x in t),*p.words]
        cpp=subprocess.check_output([d/'oracle'],text=True,input=' '.join(map(str,params))+'\n').splitlines()
        timing=[]
        for w,g,line in zip(p.words*p.repeat,p.trace(),cpp,strict=True):
            clocks,*v=map(int,line.split())
            assert raw(g)==pack('>'+str(len(v))+'i',*v)
            a,t,word=next(it)
            assert a=='I' and int(word,16)==w
            issue=int(t)
            if timing:
                assert issue-done==(3 if n==2 else 4)
            else:
                first=issue
            assert next(it)==['S',str(issue+9)]
            mask=0
            pulses=[]
            e=next(it)
            while e[0]=='P':
                m=int(e[2],16)
                assert m and not mask&m
                mask|=m
                pulses.append((int(e[1])-issue,m))
                e=next(it)
            done=int(e[1])
            assert e[0]=='D' and done-issue==clocks and mask==2**(n*n)-1
            assert pulses[-1][0]==clocks-2 and pulses[0][0]>9
            assert b''.join(map(unpack,e[2:]))==raw(g)
            timing.append([word,issue-first,pulses,done-first,sha(raw(g))])
        assert next(it,None) is None
        yield dict(profile=key,id=p.name,side=n,weights=p.weights,grid=p.grid,body=p.words,
                   repeat=p.repeat,rx=sum(map(len,p.packets())),tx=len(received),span=done-first,
                   events=timing,replies=sha(received))

if __name__=='__main__':
    assert __debug__
    d=Path(sys.argv[1]).resolve()
    n=int(sys.argv[2])
    jobs=list(controls(n))+list(historical(n))
    if len(sys.argv)>3:
        from portfolio import tests
        jobs.extend(tests(n))
    for rec in run(n,jobs,d):
        print(json.dumps(rec,separators=(',',':')))
