from gen import packet,emit
from random import Random
from math import comb
from pathlib import Path
import csv,sys,subprocess,tempfile
from check import groups
rng=Random(60602)
U=65536
def cases():
 for t in range(16):
    b=[rng.randint(-4096,4096) for _ in range(49)]
    x=[rng.randint(-4096,4096) for _ in range(49)]
    idx=range(49)
    mask=[U]*42+[0]*7
    def std(field=mask,w=[U,0,0,0]):
        return packet(b,x,field,w,[0x44a,0x42b,0x4c8])
    yield 'row',std([U*(i%7<6) for i in idx],[0,0,0,U]),[sum(b[i-i%7:i+1]) for i in idx]
    yield 'reverse',std([0]*7+[U]*42,[0,U,0,0]),[sum(b[i::7]) for i in idx]
    yield 'segment',std([U*(i//7 not in (2,6)) for i in idx]),[sum(b[i%7+(21 if i>=21 else 0):i+1:7]) for i in idx]
    yield 'broadcast',packet(b[:7]+[0]*42,[0]*49,[0]*49,[U,0,0,0],[0x401]),b[:7]*7
    yield 'filter',packet([0]*49,x,[U]*49,[0,0,U,0],[0x442],3),[sum(comb(3,j)*x[i-i%7+(i+j)%7] for j in range(4)) for i in idx]
    y=b.copy()
    for i in range(7,49):y[i]+=y[i-7]//2
    yield 'triangular',std([v//2 for v in mask]),y
    f=[(-2,-1,0,1,2)[i%5] for i in idx]
    yield 'polynomial',packet(b,[0]*49,[v*U for v in f],[0]*4,[0x442],4),[v*(1+a+a*a+a**3) for v,a in zip(b,f)]
if len(sys.argv)==1:
 with open('fixtures/alg','w') as out:
    for j,(name,p,y) in enumerate(cases()):
        emit(out,j,p)
        if j<7:
            with open('fixtures/'+name,'w') as w:emit(w,0,p)
else:
 with tempfile.TemporaryDirectory() as d:
    writer=csv.writer(sys.stdout)
    writer.writerow(['id','family','launches','span','rx','tx','max_error'])
    for j,((name,p,y),e) in enumerate(zip(cases(),groups(Path(sys.argv[2])),strict=True)):
        path=Path(d)/'ops.hex'
        path.write_text(''.join(q.hex()+'\n' for q in p))
        cli=subprocess.check_output([sys.argv[1],'program',path],text=True).splitlines()
        assert [v[1:] for v in e['D']]==[r.split()[2:] for r in cli if r.startswith('step')]
        assert ''.join(a[1] for a in e['T'])==''.join(r.split()[1] for r in cli if r.startswith('reply'))
        phase=[int.from_bytes(bytes.fromhex(v[-8:]),'big',signed=True) for v in e['D'][-1][1:]]
        assert phase==y,(j,name,phase[:4],y[:4])
        writer.writerow([j,name,len(e['I']),int(e['D'][-1][0])-int(e['I'][0][0]),sum(map(len,p)),len(e['T']),0])
