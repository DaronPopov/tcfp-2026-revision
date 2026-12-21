import hashlib,json,statistics,collections,struct
from pathlib import Path
v=json.loads(Path('algorithms/2.json').read_text())
seen={}
for f in sorted(Path('verification/physical').glob('*-test*.jsonl')):
 rows=list(map(json.loads,f.read_text().splitlines()))
 n=rows[-1]['passed']
 assert rows[0]['action']==f'test{n}' and rows[0]['seed']==601
 assert rows[0]['bitstream']=='ffdff27682dd175ae997cf3d87d1347b557795e1ff47b61ac58128e7c8719d36'
 boot=[r for r in rows if r.get('case')==-1]
 assert [r['tx'] for r in boot if 'tx' in r]==['521d','521c','5201','5202','510400011011']
 assert [r['rx'] for r in boot if 'rx' in r]==['04010000','00ff0200','00000000','00000000','06'+'00'*64]
 for r in boot:
  if 'rx' in r: assert r['match'] and hashlib.sha256(bytes.fromhex(r['rx'])).hexdigest()==r['sha']
 assert boot[-1]['lanes']==[0]*16
 print('boot matched, fixture steps',sum(len(c['steps']) for c in v[:n]))
 times=[];names=collections.Counter();rx=[];total=0;changed=0;active=[]
 for j in range(n):
  case=[r for r in rows if r.get('case')==j]
  replies=[r for r in case if 'rx' in r]
  assert [r['tx'] for r in case if 'tx' in r]==v[j]['tx']
  assert [r['rx'] for r in replies]==v[j]['rx']
  for r in replies:assert r['match'] and hashlib.sha256(bytes.fromhex(r['rx'])).hexdigest()==r['sha']
  data=[r['rx'] for r in replies]
  if j in seen:assert seen[j]==data
  seen[j]=data
  sites=list(struct.unpack('>16i',bytes.fromhex(data[-1])[1:]))
  assert sites==v[j]['steps'][-1][1:]
  changed+=sites[::4]!=v[j]['init'][::4]
  times.append(case[-1]['host_ms']);active.append(sum(r['ns'] for r in replies)/1e6)
  names[v[j]['name']]+=1
  total+=sum(map(len,data))//2
 print(f.name,n,'changed phases',changed,'reply bytes',total,'seconds',round(sum(times)/1000,3),dict(names))
 for key,t in [('host_ms',times),('exchange_sum_ms',active)]:
  print(key,'min median p95 max',*[round(x,4) for x in (min(t),statistics.median(t),sorted(t)[(95*n-1)//100],max(t))])
print('distinct case IDs',len(seen))
