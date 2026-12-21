import subprocess as sp,sys,tempfile,gzip
from pathlib import Path
work=Path(tempfile.mkdtemp())
emu=Path('../NER-04/emulator').resolve()
word=lambda x:(x%2**32).to_bytes(4,'big')
half=lambda x:x.to_bytes(2,'big')
addr=bytes(16*(i//7)+i%7 for i in range(49))
cases=[]
def create(key,x,w,ops,reps,prefix=False):
    regs=[(29,0x04010003),(7,w),(8,0),(9,0),(10,0),(11,0),(13,0)]
    field=[65536 if prefix and i<42 else 0 for i in range(49)]
    bias=[i-24 if prefix else 0 for i in range(49)]
    raw=zip(x,field,[0]*49,bias)
    packets=[b'B'+bytes([7])+b''.join(bytes([i])+word(y) for i,y in regs),
             b'L1'+b''.join(bytes([i])+b''.join(map(word,t)) for i,t in zip(addr,raw)),
             b'P'+half(len(ops))+b''.join(map(word,ops)),
             b'Y\x01\x00'+half(1)+half(0)+half(len(ops))+half(reps),b'Q1'+addr]
    path=Path('fixtures')/(key+'.hex')
    path.write_text(''.join(p.hex()+'\n' for p in packets))
    expected=[]
    for _ in range(reps):
        if prefix:
            x=x[:42]+[0]*7
            expected.append(x)
        x=[v*w//65536 for v in x[-7:]+x[:-7]]
        expected.append(x)
        if prefix:
            x=[a+b for a,b in zip(x,bias)]
            expected.append(x)
    if prefix: assert x==[sum(bias[i%7:i+1:7]) for i in range(49)]
    cases.append((path,packets,expected))
create('north',list(range(-24,25)),65536,[0x401],7)
for k in range(6):
    create('half'+str(k),[i if i<=128 else 0 for i in range(k*49-128,k*49-79)],32768,[0x401],16)
for init in [17,-77]:
    create('prefix'+str(init),[init]*49,65536,[0x44a,0x42b,0x4c8],7,True)
with (work/'mapped.in').open('w') as f:
    for j,(_,packets,_) in enumerate(cases):
        print(j,file=f)
        for p in packets: print(len(p),*p,file=f)
sp.run([sys.executable,emu/'tools/sim.py',work,'mapped'],check=True,timeout=160)
data=(work/'mapped.out').read_bytes()
Path('results/grid.gz').write_bytes(gzip.compress(data,mtime=0))
for (path,packets,expected),log in zip(cases,data.decode().split('begin ')[1:],strict=True):
    rows=log.splitlines()
    actual=[s.split() for s in rows if s.startswith('done')]
    start=[int(s.split()[1]) for s in rows if s.startswith('launch')]
    ref=sp.check_output([sys.argv[1],'program',path],text=True).splitlines()
    reply=''.join(s.split()[1] for s in rows if s.startswith('tx'))
    assert reply==''.join(s.split()[1] for s in ref if s.startswith('reply'))
    for a,b,y in zip(actual,[s.split() for s in ref if s.startswith('step')],expected,strict=True):
        assert a[2:]==b[2:]
        assert [int(v[-8:],16) for v in a[2:]]==[v%2**32 for v in y]
    assert len(start)==len(actual)
    print(path,len(start),sum(map(len,packets)),len(reply)//2,int(actual[-1][1])-start[0],'PASS')
