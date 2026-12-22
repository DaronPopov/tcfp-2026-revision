import json,sys,struct
from pathlib import Path
n,num=map(int,sys.argv[1:]);v=json.loads(Path(f'algorithms/{n}.json').read_text())[:num]
with open('stim','w') as f:
 for case in v:
  print(case['id'],file=f)
  for a,b in zip(case['tx'],case['rx'],strict=True):print(len(a)//2,len(b)//2,*bytes.fromhex(a),file=f)
if not Path('events').exists():quit()
def check(log,case):
 assert int(log[0])==case['id']
 packets='';times=[];states=[];mask=0
 for line in log[1:]:
  k,*x=line.split()
  if k=='T':packets+=x[0]
  if k=='I':
   issue=int(x[0])
   if times:assert issue==times[-1]+4
  if k=='P':
   p=int(x[1],16);assert p and not mask&p;mask|=p
  if k=='D':
   assert len(x)==1+n*n and all(len(w)==32 for w in x[1:])
   assert mask==(1<<(n*n))-1;mask=0
   times.append(int(x[0]))
   states.append([times[-1]-issue]+[z for w in x[1:] for z in reversed(struct.unpack('>4i',bytes.fromhex(w)))])
 assert states==case['steps'],(case['id'],states,case['steps'])
 assert packets==''.join(case['rx']),(case['id'],packets,case['rx'])
 return times[-1]-int(next(l.split()[1] for l in log if l.startswith('I ')))
raw=Path('events').read_text();assert 'COMPLETE' in raw
rows=[l.strip().splitlines() for l in raw.split('COMPLETE')[0].split('B ')[1:]]
for c,l in zip(v,rows,strict=True):
 span=check(l,c)
 if c['id']<12:print(c['id'],c['name'],span)
m=rows[0]
for i in range(5):
 q=m.copy();idx=next(z for z,l in enumerate(q) if l.startswith('D '))
 if i==0:q[idx]=' '.join(q[idx].split()[:2]+q[idx].split()[2:][::-1]) if n==2 else q[idx]+' 00'
 if i==1:q[idx]=q[idx][:-1]+('0' if q[idx][-1]!='0' else '1')
 if i==2:q[idx]=q[idx].replace(q[idx].split()[1],str(int(q[idx].split()[1])+1),1)
 if i==3:q.pop()
 if i==4:q[-1]='T xx'
 try:check(q,v[0])
 except (AssertionError,ValueError):continue
 raise RuntimeError(i)
print('PASS cases',len(v),'steps',sum(len(c['steps']) for c in v),'5 negative controls')
