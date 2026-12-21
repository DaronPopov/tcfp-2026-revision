import json,struct
from pathlib import Path
def check(ok,msg):
 if not ok: raise ValueError(msg)
def decode(buf,epoch,seq,expect=None):
 w=struct.unpack('>24I',buf)
 check(w[:3]==(0x48303201,epoch,seq) and epoch>0,'ID or epoch')
 check(w[18:]==(1,2,10,100,1000,10000),'calibration')
 if expect is None:
  check(w[3:18]==(8,)+(0,)*14 and seq==0,'reset')
  return
 a,b=struct.unpack('>QQ',buf[16:32])
 span=(b-a)%(1<<64)
 count,total,detail=expect
 check(w[3]==9+4*(count>6) and seq>0,'flags')
 check(w[8:12]==(count,total,3,1) and span==total+4*(count-1),'span or count')
 check(buf[48:72]==detail,'command detail')
 return a,b
def reference():
 cases=json.loads(Path('algorithms/2.json').read_text())
 ref=[];details=[]
 for line in Path('results/base.trace').read_text().splitlines():
  k,t,*m=line.split();t=int(t)
  if k=='B':start=t;rows=[]
  if k=='I':
   check(t==(d+4 if rows else start+3),'launch')
   i=t;mask=0;parts=[]
  if k=='S':s=t
  if k=='P':
   p=int(m[0],16)
   check(not mask&p,'duplicate');mask|=p;parts.append((t-i,p))
  if k=='D':
   d=t
   check(mask==15 and i<s<t and parts[-1][0]<t-i,'participant')
   rows.append([s-i,parts[0][0],parts[-1][0],d-i])
   details.append([len(ref),len(rows),i,s,parts,d])
  if k=='F':
   check(t==d+1 and [r[3] for r in rows]==[r[0] for r in cases[len(ref)]['steps']],'model')
   ref.append((len(rows),sum(r[3] for r in rows),bytes(sum(rows[:6],[])).ljust(24,b'\0')))
 check(len(ref)==len(cases),'coverage')
 return ref,details
if __name__=='__main__':
 import re
 def normalize(p):
  return re.sub(rb'(?m)^\S+:\d+: (\$finish called at)',rb'\1',Path(p).read_bytes())
 assert normalize('results/base.events')==normalize('results/all.events')
 lines=Path('results/all.trace').read_text().splitlines(True)
 assert ''.join(l for l in lines if not l.startswith('M '))==Path('results/base.trace').read_text()
 ref,details=reference()
 snapshots=[bytes.fromhex(l.split()[1]) for l in lines if l.startswith('M ')]
 for j,(buf,want) in enumerate(zip(snapshots,ref,strict=True)):
  a,b=decode(buf,1,j+1,want)
  assert a==details[0][2] and b==details[want[0]-1][-1]
  details=details[want[0]:]
 for offset in [0,7,11,15,19,23,31,35,39,43,47,48,49,50,51,95]:
  m=bytearray(snapshots[0]);m[offset]^=1
  try:decode(m,1,1,ref[0])
  except ValueError:continue
  raise AssertionError(offset)
 print('All snapshots agree with H01 raw edge trace, all model clocks and replies matched. Cases',len(ref),'commands',sum(x[0] for x in ref),'mutations rejected',16)
