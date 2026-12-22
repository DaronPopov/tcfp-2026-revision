import json,csv,struct
from pathlib import Path
def events(key):
 data=[]
 for line in Path(('../results/' if key=='Rall' else 'results/')+key+'.events').read_text().splitlines():
  k,*x=line.split()
  if k in ['B','T']:data.append(line)
  elif k=='I':i=int(x[0]);data.append('I')
  elif k in ['D','P']:data.append((k,int(x[0])-i,*x[1:]))
 assert 'COMPLETE' in Path(('../results/' if key=='Rall' else 'results/')+key+'.events').read_text()
 return data
def trace(key,gap):
 output=[]
 for line in Path(('../results/' if key=='Rall' else 'results/')+key+'.trace').read_text().splitlines():
  k,x,*tail=line.split()
  if k=='M':
   u=struct.unpack('>24I',bytes.fromhex(x))
   assert u[:4]==(0x48303402,1,len(output)+1,9+4*(count>6))
   assert (u[4]<<32|u[5])==b+3 and (u[6]<<32|u[7])==d
   assert u[8:12]==(count,total,3,1)
   assert d-b-3==total+gap*(count-1)
   output.append((count,total,u[12:],d-b-3,f-b));continue
  t=int(x)
  if k=='B':b=t;count=total=0
  if k=='I':
   assert t==(d+gap if count else b+3)
   i=t
  if k=='D':count+=1;total+=t-i;d=t
  if k=='F':f=t;assert f==d+1
 return output
assert events('Rall')==events('C')
r,c=trace('Rall',4),trace('C',3)
v=json.loads((Path.home()/'TCFP-H02/algorithms/2.json').read_text())
with open('analysis/digital.csv','w') as f:
 w=csv.writer(f);w.writerow('id family commands R_I_D C_predicted C_I_D R_B_F C_B_F saved percent ratio R_nominal_cmd_s C_nominal_cmd_s'.split())
 for j,(a,z,case) in enumerate(zip(r,c,v,strict=True)):
  assert a[:3]==z[:3] and a[0]==len(case['steps'])
  n=a[0];expected=sum(x[0] for x in case['steps'])+3*(n-1)
  assert expected==z[3] and a[3]-z[3]==n-1
  w.writerow([j,case['name'],n,a[3],expected,z[3],a[4],z[4],n-1,100*(n-1)/a[3],a[3]/z[3],n*50e6/a[3],n*50e6/z[3]])
print('PASS',len(c),'programs',sum(x[0] for x in c),'retirements')
def norm(file,gap):
 count=0
 for line in Path(file).open():
  k,*v=line.split()
  if k=='B':first=True
  if k=='I':
   i=int(v[0])
   assert i==(b+3 if first else d+gap)
   first=False
  if k=='B':b=int(v[0])
  if k=='D':d=int(v[0]);count+=1
  if k in ('S','D','P'):yield (k,int(v[0])-i,*v[1:])
  if k=='F':assert int(v[0])==d+1
  if k=='M':
   m=bytes.fromhex(v[0])
   assert int.from_bytes(m[16:24],'big')==b+3 and int.from_bytes(m[24:32],'big')==d
   yield m[:16]+m[32:]
 assert count==64158
for a,b in zip(norm('../results/full.trace',4),norm('results/full.trace',3),strict=True):assert a==b
print('Full normalized trace matched')
