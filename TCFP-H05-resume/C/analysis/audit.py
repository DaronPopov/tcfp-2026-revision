"""Audit raw physical sessions. Stop if missing or failed. Never transmits."""
import sys,csv,hashlib,json,statistics,collections
from pathlib import Path
sys.path.insert(0,'physical')
from records import decode,reference
H=Path.home()/'TCFP-H02'
sha=lambda b:hashlib.sha256(b).hexdigest()
corpus=json.loads((H/'algorithms/2.json').read_text())
pred,_=reference()
h02=list(csv.DictReader((H/'results/program-cycles.csv').open()))
image=Path('manifest/image.sha256').read_text().split()[0]
assert sha(Path('profiles/H05-C/bitstreams/H05-C.bit').read_bytes())==image
runs=[];programs=[];oprows=[];previous=None
files=sorted(Path('physical/raw').glob('*.jsonl'),key=lambda p:p.stat().st_mtime_ns)
assert files
for path in files:
 rows=list(map(json.loads,path.open()))
 head,end=rows[0],rows[-1]
 kind=head['category'];tag=head['tag']
 assert head['bitstream']==image and head['device']=='210183BEA297' and head['clock']==50000000
 if tag=='warm1':
  assert end.get('failure')=='passive deadline' and any('awaiting_reset' in r for r in rows)
  assert not any({'tx','rx','passive','command','ok'} & r.keys() for r in rows)
  runs.append([tag,kind,path,head['utc'],'ABORTED',end['failure'],'',head['delay_ms'],'',0,'',sha(path.read_bytes())])
  continue
 if tag=='postreset':
  assert end.get('failure')=='length or value mismatch'
  assert [r['tx'] for r in rows if 'tx'in r]==['521d','76','65']
  assert [r['rx'] for r in rows if 'rx'in r]==['04010000','d22e2737','00000003']
  runs.append([tag,kind,path,head['utc'],'REJECTED','expected 2 received 3',3,head['delay_ms'],'',0,'',sha(path.read_bytes())])
  continue
 if kind=='warm':
  assert tag=='tworeset' and any(r.get('owner_resets_before_open')==2 for r in rows)
 fresh=kind in ('powered','cold','warm')
 mode='04010000' if fresh else corpus[last_fixture]['tx'][0][6:14]
 assert [r['rx'] for r in rows if r.get('packet')==29 and 'rx'in r]==[mode]
 assert end.get("passed")
 epoch=end['epoch'];ids=list(range(32))+list(range(1000))+list(range(1024,1044))*30 if kind=="replay" else (list(range(12)) if tag=="powered1" else [0])
 assert len(ids)==end['passed']
 packets=collections.defaultdict(dict);samples={};meta={}
 for row in rows:
  if 'packet' in row:
   k=row['packet'];d=packets[row['sample']].setdefault(k,{})
   assert not any(x in row and x in d for x in ('tx','rx'))
   d.update(row)
  if 'ok' in row:samples[row['sample']]=row
  if 'fixture' in row:meta[row['sample']]=row
 assert len(samples)==len(ids)==len(meta)==len(packets)-1
 assert packets[0][86]['rx']=='48340501' and packets[0][29]['rx']==mode
 assert packets[0][118]['rx']=='d22e2737' and int(packets[0][101]['rx'],16)==epoch
 m=packets[0][77]['rx']
 assert packets[0][78]['rx']==m
 seq=last=0
 if kind in ('powered','cold','warm'):
  assert epoch==(previous['epoch']+2 if kind=='warm' else 1)
  if kind!='warm':
   assert [r['rc'] for r in rows if 'rc' in r]==[0,0,0]
   assert 'No ID error' in [r['output'] for r in rows if 'output' in r][-1]
  decode(bytes.fromhex(m),epoch,0)
  assert [packets[0][k]['rx'] for k in (29,28,1,2,81)]==['04010000','00ff0200','00000000','00000000','06'+'00'*64]
 else:
  assert m==previous['snapshot'] and epoch==previous['epoch'] and packets[0][81]['rx']==previous['grid']
  seq=previous['seq'];last=previous['last']
 observed=next(r['since_anchor_ns'] for r in rows if 'since_anchor_ns' in r)
 for j,i in enumerate(ids,1):
  seq+=1;p=packets[j];t=samples[j];c=corpus[i]
  assert meta[j]['fixture']==i and meta[j]['seq']==seq and meta[j]['epoch']==epoch
  assert [p[k]['tx'] for k in range(6)]==c['tx']
  assert [p[k]['rx'] for k in range(6)]==c['rx']
  assert p[6]['tx']=='4d'
  if j in (1,len(ids)):assert p[7]['rx']==p[6]['rx']
  record=bytes.fromhex(p[6]['rx']);a,b=decode(record,epoch,seq,pred[i])
  n,total,_=pred[i];span=b-a;model=total+3*(n-1)
  assert last<a<=b and span==t['cycles']==model
  if kind=='replay':
   r=h02[j-1];assert int(r['fixture'])==i and int(r['commands'])==n
   old=int(r['observed_span']);assert old-span==n-1
  else:old=None
  last=b
  dig=lambda x:sha(bytes.fromhex(x))
  programs.append([tag,kind,j,epoch,seq,i,c['name'],dig(c['tx'][3]+c['tx'][4]),dig(c['tx'][1]),dig(p[5]['rx']),a,b,n,total,span,model,old,span-old if old else None,span*20,n*50000000/span,span+4,t['validated']-t['begin'],t['complete']-t['validated'],path])
  ops=bytes.fromhex(c['tx'][3])[3:]
  for l in range(min(n,6)):
   s,f,g,d=record[48+4*l:52+4*l];offset=(4*l)%len(ops)
   op=int.from_bytes(ops[offset:offset+4],'big')
   assert c['steps'][l][0]==d
   oprows.append([tag,j,i,l,hex(op),op&7,s,f,g,d])
 assert seq==end['seq'] and end['last']==last and end['snapshot']==p[6]['rx'] and end['grid']==p[5]['rx']
 runs.append([tag,'two-reset diagnostic' if tag=='tworeset' else kind,path,head['utc'],'PASS','',epoch,head['delay_ms'],observed,len(ids),m,sha(path.read_bytes())])
 last_fixture=ids[-1];previous=end
for name,fields,data in [('startups','id stratum path utc outcome reason epoch added_ms observed_ns programs first_M sha256',runs),('paired','session stratum sample epoch sequence fixture family program_hash load_hash output_hash I D retirements active span predicted H02 difference nominal_ns nominal_commands_s B_F ordinary_ns M_ns raw',programs),('commands','session sample fixture index word opcode S first_P last_P D',oprows)]:
 with open('analysis/'+name+'.csv','w') as f:
  w=csv.writer(f);w.writerow(fields.split());w.writerows(data)
print(collections.Counter((r[1],r[4]) for r in runs))
print('programs',len(programs),'retirements',sum(r[12] for r in programs),'replay',sum(r[1]=='replay' for r in programs))
assert len(runs)==len(files) and [r[0] for r in runs if r[4]!='PASS']==['warm1','postreset']
