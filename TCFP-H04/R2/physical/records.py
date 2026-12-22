import json,struct
from pathlib import Path
def check(ok,msg):
 if not ok: raise ValueError(msg)
def decode(buf,epoch,seq,expect=None):
 w=struct.unpack('>24I',buf)
 check(w[:3]==(0x48303402,epoch,seq) and epoch>0,'ID or epoch')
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
 cases=json.loads(Path('/home/daron/TCFP-H02/algorithms/2.json').read_text())
 ref=[];details=[]
 for line in Path('/home/daron/TCFP-H02/results/base.trace').read_text().splitlines():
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
