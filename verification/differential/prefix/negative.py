"""Adversarial packets on a disposable run, controlled separately from scoring."""
from gen import packet,emit
from check import groups
from pathlib import Path
import sys
U=65536
zero=[0]*49
bias=zero.copy()
bias[35]=1
one=zero.copy()
one[0]=1
small=[0]*42+[1]*7
vectors=[
 ('scratch',packet(bias,zero)),
 ('north',packet(one,zero)),
 ('south',packet(one,zero,w=[0,U,0,0])),
 ('sign',packet(one,zero,w=[-U,0,0,0])),
 ('legacy',packet(one,zero)),
 ('order',packet(one,zero,ops=[0x42b,0x44a,0x4c8])),
 ('saturation',packet([2**31-1]+[0]*6+[1]+[0]*6+[-1]+[0]*34,zero))]
vectors[4][1][0]=vectors[4][1][0][:6]+bytes([2])+vectors[4][1][0][7:]
if len(sys.argv)==1:
 with open('fixtures/negative','w') as f:
    for i,(_,v) in enumerate(vectors):emit(f,i,v)
else:
 rows=list(groups(Path(sys.argv[1])))
 for (name,v),e in zip(vectors,rows,strict=True):
    raw=e['D'][-1][1:]
    phase=[int(x[-8:],16) for x in raw]
    if name=='scratch':
        assert int(raw[0][8:16],16)==1 and not phase[0]
        print(name,'row zero tile',raw[0])
    elif name=='saturation':
        assert phase[14]==2147483646
        print(name,'row2',phase[14],'mathematical',2147483647)
    elif name=='north':expected=phase
    else:
        assert phase!=expected
        print(name,'phase mismatches',sum(a!=b for a,b in zip(phase,expected)))
