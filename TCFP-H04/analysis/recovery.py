from pathlib import Path
import json,csv,statistics,sys
sys.path.insert(0,'physical')
from records import reference
old=Path.home()/'TCFP-H02'
three=Path.home()/'TCFP-H03'
def rows(p):return list(map(json.loads,Path(p).open()))
def frames(p):return [(k,r[k]) for r in rows(p) for k in ('tx','rx') if k in r]
hist=old/'verification/physical/1797884440899978244-test32.jsonl'
now='physical/H02-first.jsonl'
assert frames(now)==frames(hist) and len(frames(now))==12
assert frames(now)[-1][1]==(old/'results/injection.txt').read_text().splitlines()[0]
assert rows(now)[-1]['failure']==rows(hist)[-1]['failure']
for path,request in [('raw/powered1','4d'),('diagnostic','521d')]:
 assert frames(three/f'physical/{path}.jsonl')==[('tx',request),('rx','')]
cases=json.loads((old/'algorithms/2.json').read_text())
ref,_=reference()
historic=list(csv.DictReader((old/'results/program-cycles.csv').open()))
digital=list(csv.DictReader((three/'analysis/digital.csv').open()))
result=[]
for session,offset in [('reset',0),('reopen',32)]:
 data=rows(f'physical/H02-{session}.jsonl')
 assert data[-1]['passed']==32 and data[-1]['epoch']==1
 for i,c in enumerate(cases[:32]):
  group=[r for r in data if r.get('sample')==i+1]
  for key in ('rx','tx'):assert [r[key] for r in group if key in r][:6]==c[key]
  m=bytes.fromhex(next(r['rx'] for r in group if r.get('packet')==6 and 'rx'in r))
  n,total,detail=ref[i]
  assert m[:12]==bytes.fromhex('4830320100000001')+(offset+i+1).to_bytes(4,'big')
  assert m[48:72]==detail
  t=next(r for r in group if r.get('ok'))
  assert t['cycles']==total+4*(n-1)==int(historic[i]['observed_span'])==int(digital[i]['R_I_D'])
  result.append([session,i,c['name'],n,total+4*(n-1),t['cycles'],digital[i]['C_I_D'],t['validated']-t['begin']])
with open('analysis/recovered.csv','w') as f:
 w=csv.writer(f);w.writerow('session fixture family commands prediction H02_physical H03C_simulated host_ns'.split());w.writerows(result)
print(len(result),sum(r[3] for r in result),statistics.median(r[-1] for r in result),sorted(set((r[2],r[5]) for r in result)))
