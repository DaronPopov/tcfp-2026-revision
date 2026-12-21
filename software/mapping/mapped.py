from mapping import *
import subprocess as sp,sys
w=Path(sys.argv[1])
ids=[f'W01-{i:03}' for i in range(60,180) if compile_case(manifest['cases'][i])['ops']==[0x401]][:12]+[f'W01-{i:03}' for i in range(60,180) if compile_case(manifest['cases'][i])['ops']==[0x442]][:12]+['W04-030','W03-000','W02-006']
if len(sys.argv)>3 and sys.argv[3]=="directed":
 ids=[]
 for j,self_raw in enumerate([1,-1,0,32768,-32768,65536,-65536]):
  case=dict(manifest["cases"][90],id=f"A04-{j}",seed=404500+j,init="signed",coeff=[4-self_raw/8192,1,1,.125])
  manifest["cases"].append(case);ids.append(case["id"])
else:
 if len(sys.argv)>3:ids=[c["id"] for c in manifest["cases"] if c["group"] not in rejections][int(sys.argv[3])::6]
with (w/'mapped.in').open('w') as f:
 for i,k in enumerate(ids):
  c=next(c for c in manifest['cases'] if c['id']==k)
  if k.startswith("A04") and c["coeff"][0]==4:
   c["force_mul"]=True
  p=export(c,w/(k+'.hex'))
  print(i,file=f)
  for pkt in p['packets']:print(len(pkt),*pkt,file=f)
sp.run([sys.executable,'tools/sim.py',w,'mapped'],check=True)
log=(w/'mapped.out').read_text().split('begin ')[1:]
assert len(log)==len(ids)
print('case,launches,committed_tiles,response_bytes,first_launch_to_final_done,status')
for k,s in zip(ids,log):
 lines=s.splitlines()
 actual=[a.split() for a in lines if a.startswith('done')]
 start=[int(a.split()[1]) for a in lines if a.startswith('launch')]
 response=''.join(a.split()[1] for a in lines if a.startswith('tx'))
 out=sp.check_output([sys.argv[2],'program',w/(k+'.hex')],text=True,timeout=10).splitlines()
 expected=[a.split() for a in out if a.startswith('step')]
 assert len(start)==len(actual)==len(expected)>0
 for j,(a,b) in enumerate(zip(actual,expected)):
  assert a[2:]==b[2:],(k,j,next((i,x,y) for i,(x,y) in enumerate(zip(a[2:],b[2:])) if x!=y))
  assert int(a[1])-start[j]==int(b[1])-(int(expected[j-1][1]) if j else 0)+1
  if j:assert start[j]-int(actual[j-1][1])==4
 reply=''.join(a.split()[1] for a in out if a.startswith('reply'))
 assert response==reply,(k,len(response),len(reply),response[:20],reply[:20])
 print(k,len(start),49*len(start),len(reply)//2,int(actual[-1][1])-start[0], 'MATCHED',sep=',')
