"""Offline only. Run with Python assertions enabled from the isolated root."""
from pathlib import Path
import csv,json,hashlib,statistics as st,collections,math,struct,sys
from records import decode,reference
if not __debug__:raise SystemExit('assertions required')
R=Path('results')
def save(name,header,rows):
 with (R/(name+'.csv')).open('w') as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(rows)
def stats(v):
 v=sorted(v)
 return [len(v),v[0],st.median(v),v[math.ceil(.95*len(v))-1],v[math.ceil(.99*len(v))-1],v[-1]]
v=json.load(open('algorithms/2.json'));ref,trace=reference()
expected='c8f6ba7bfd98a48f399cd6c2736f629df089a62734c003c6f3e43f7295cf45f6'
assert hashlib.sha256(Path('hardware/targets/basys3-h02/bitstreams/H02-2X2.bit').read_bytes()).hexdigest()==expected
programs=[];commands=[];transport=[];groups=collections.defaultdict(list);paired=[];modes=collections.defaultdict(list)
deltas=collections.Counter();seen={};failures=0
for path in sorted(Path('verification/physical').glob('*-test*.jsonl')):
 rows=[json.loads(l) for l in path.open()]
 assert rows[0]['bitstream']==expected and rows[0]['device']=='210183BEA297'
 if 'failure' in rows[-1]:
  assert hashlib.sha256(path.read_bytes()).hexdigest()==Path('manifests/rejected.sha256').read_text().split()[0]
  print('Rejected before launch',path.name,rows[-1]['failure']);failures+=1;continue
 if 'passed' not in rows[-1] and '--partial' in sys.argv:continue
 epoch=rows[-1]['epoch'];limit=rows[-1]['passed']
 assert (epoch,limit) in [(1,32),(2,1600)]
 ids=list(range(32)) if epoch==1 else list(range(1000))+list(range(1024,1044))*30
 packets=collections.defaultdict(dict);times={};cases={}
 for r in rows[1:-1]:
  j=r['sample']
  if 'fixture' in r:cases[j]=r['fixture']
  if 'ok' in r:assert r['ok'];times[j]=r
  if 'packet' in r:
   d=packets[j].setdefault(r['packet'],{})
   assert not ('tx' in d and 'tx' in r or 'rx' in d and 'rx' in r)
   d.update(r)
 assert len(times)==len(cases)==limit and len(packets)==limit+1
 boot=packets[0]
 assert [boot[k]['rx'] for k in (29,28,1,2,81)]==['04010000','00ff0200','00000000','00000000','06'+'00'*64]
 assert boot[77]['rx']==boot[78]['rx']
 decode(bytes.fromhex(boot[77]['rx']),epoch,0)
 last=0
 for j,i in enumerate(ids,1):
  p=packets[j];c=v[i];t=times[j]
  assert cases[j]==i and len(p)==7+(j in (1,limit))
  assert [p[k]['tx'] for k in range(6)]==c['tx']
  replies=[p[k]['rx'] for k in range(6)]
  assert replies==c['rx'] and p[6]['tx']=='4d'
  if 7 in p:assert p[7]['rx']==p[6]['rx']
  buf=bytes.fromhex(p[6]['rx']);a,b=decode(buf,epoch,j,ref[i])
  assert last<a<=b and t['cycles']==b-a
  last=b
  count,total,detail=ref[i];model=total+4*(count-1);span=b-a
  assert seen.setdefault(i,(span,replies,detail))==(span,replies,detail)
  deltas[span-model]+=1
  name=c['name']
  ordinary=t['validated']-t['begin'];full=t['complete']-t['begin']
  tx=rx=0
  for k,r in p.items():
   x,y=len(r['tx'])//2,len(r['rx'])//2
   assert r['prepared']<=r['start']<=r['queued']<=r['first']<=r['end']
   transport.append([epoch,j,i,k,x,y,r['queued']-r['start'],r['first']-r['start'],r['end']-r['start'],x*1e7/115200,y*1e7/115200])
   if k<6:tx+=x;rx+=y
  assert t['begin']<=p[0]['start']<p[5]['end']<=t['validated']<=p[6]['start']
  programs.append([epoch,j,i,name,a,b,count,total,span-total,model,span,span+4,ordinary,ordinary-span*20,full-ordinary,tx,rx])
  if epoch==2:
   groups[name].append((count,span,ordinary,full,tx+rx))
   if j<=1000:paired.append((ordinary,span,full,tx+rx))
  ops=bytes.fromhex(c['tx'][3])[3:]
  for z in range(min(count,6)):
   s,f,l,d=buf[48+4*z:52+4*z]
   assert d==c['steps'][z][0]
   pos=(4*z)%len(ops);op=int.from_bytes(ops[pos:pos+4],'big')
   commands.append([epoch,j,i,z,hex(op),op&7,s,f,l,l-f,d-l,d])
   if epoch==2 and j<=1000:modes[op&7].append(d)
 print('epoch',epoch,'verified',limit,'wall seconds',(times[limit]['complete']-times[1]['begin'])/1e9)
 if epoch==2:
  wall=(times[1000]['complete']-times[1]['begin'])/1e9
  print('first 1000 elapsed',wall,'verified/s',1000/wall,'ordinary payload bytes/s including M waiting',sum(r[3] for r in paired)/wall)
if '--partial' in sys.argv:sys.exit()
assert len(programs)==1632 and failures==1 and len(seen)==1020
save('program-cycles','epoch sample fixture family first_I last_D commands sum_DI handoff model_span observed_span runner_span host_ns residual_ns telemetry_ns tx_B rx_B',programs)
save('command-cycles','epoch sample fixture index word opcode start first_commit last_commit skew tail duration',commands)
save('transport','epoch sample fixture packet tx_bytes rx_bytes queue_ns first_ns end_ns ideal_tx_us ideal_rx_us',transport)
save('cycle-delta','observed_minus_predicted count',deltas.items())
print('delta',deltas,'details',len(commands),'total commands',sum(r[6] for r in programs))
for label,x in [('host_ms',[a/1e6 for a,b,c,d in paired]),('telemetry_ms',[(c-a)/1e6 for a,b,c,d in paired]),('compute_percent',[2000*b/a for a,b,c,d in paired])]:print(label,stats(x))
print('aggregate fraction',sum(x[1]*20 for x in paired)/sum(x[0] for x in paired))
for k,x in sorted(modes.items()):print('opcode',k,collections.Counter(x))
out=[]
for name,x in groups.items():
 n,cycles,host,full,size=map(sum,zip(*x))
 sec=cycles/50e6
 out.append([name,len(x),n,cycles,n/sec,4*n/sec,len(x)/sec,len(x)*1e9/host,len(x)*1e9/full,size*1e9/host])
save('throughput','family samples commands sum_issue_span nominal_cmd_s nominal_tile_receipts_s nominal_program_s host_program_s with_M_program_s host_payload_B_s',out)
dist=[]
for name,x in groups.items():
 for unit,col in [('cycles',1),('host_ns',2),('with_M_ns',3)]:dist.append([name,unit,*stats([r[col] for r in x])])
save('distributions','family unit n min median p95 p99 max',dist)
cpu=collections.defaultdict(list)
for i,r,ns in csv.reader(open('results/cpu.csv')):cpu[int(i)].append(int(ns))
assert len(cpu)==1000 and all(len(t)==100 for t in cpu.values())
save('cpu-summary','fixture n min_ns median_ns p95_ns p99_ns max_ns',([i,*stats(t)] for i,t in cpu.items()))
print('CPU per-fixture median ns',stats([st.median(t) for t in cpu.values()]))
