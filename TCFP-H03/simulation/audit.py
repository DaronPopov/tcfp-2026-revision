from pathlib import Path
import json,sys,struct
sys.path.insert(0,'physical')
from records import reference,decode
ref,_=reference()
ids=list(range(32))+list(range(1000))+list(range(1024,1044))*30
v=json.load(open(Path.home()/'TCFP-H02/algorithms/2.json'))
def audit(rows):
 j=0;first=None;state='idle'
 for row in rows:
  op,t,*rest=row.split()
  if op=='M':
   assert state=='finished'
   raw=bytes.fromhex(t)
   if j<len(ids):
    a,b=decode(raw,1,j+1,ref[ids[j]])
    assert a==first and b==d and count==len(v[ids[j]]['steps'])
   else:
    w=struct.unpack('>24I',raw)
    assert w[:4]==(0x48303301,1,1633,13) and w[8:12]==(512,10368,3,1) and d-first==10368+511*4
   state='idle';j+=1;continue
  t=int(t)
  if op=='B':assert state=='idle';state='launch';due=t+3;count=0
  elif op=='I':
   assert state=='launch' and t==due
   if not count:first=t
   mask=0;i=t;state='waiting'
  elif op=='S':assert state=='waiting' and t==i+9;state='running'
  elif op=='P':
   p=int(rest[0],16);assert state=='running' and not(mask&p)
   mask|=p;last=t
  elif op=='D':
   assert state=='running' and mask==15 and t==last+2
   if j<len(ids):assert t-i==v[ids[j]]['steps'][count][0]
   d=t;count+=1;due=d+4;state='launch'
  elif op=='F':assert state=='launch' and count and t==d+1;state='finished'
  else:raise ValueError(op)
 assert state=='idle' and j==1633
rows=Path('results/full.trace').read_text().splitlines()
audit(rows)
for name,old,new in [('missing commit','P',[]),('early barrier','P',['P 10833 7']),('duplicate retirement','D',['D 10835','D 10835']),('off by one','I',['I 10815'])]:
 idx=next(i for i,l in enumerate(rows) if l.startswith(old+' '))
 try:audit(rows[:idx]+new+rows[idx+1:])
 except AssertionError:print('Rejected',name)
 else:raise ValueError(name)
print('PASS 1632 schedules plus 512-word program, all traces and retirement masks')
