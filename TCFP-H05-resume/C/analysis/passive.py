import json,csv
from pathlib import Path
with open('analysis/passive.csv','w') as f:
 w=csv.writer(f);w.writerow('tag bytes chunks first_offset_ms last_offset_ms legacy_quiet calibration_host_ms'.split())
 for p in sorted(Path('physical/raw').glob('*.jsonl')):
  rows=list(map(json.loads,p.open()))
  if p.stem=='warm1':
   assert rows[-1].get('failure')=='passive deadline' and not p.with_suffix('.bin').read_bytes()
   w.writerow([p.stem,0,0,None,None,None,None])
   continue
  assert rows[-1].get('passed') or (p.stem=='postreset' and rows[-1].get('failure')=='length or value mismatch')
  b=next(r for r in rows if 'boundary'in r)
  t=[r for r in rows if 'passive'in r]
  raw=p.with_suffix('.bin').read_bytes()
  assert raw==b''.join(bytes.fromhex(r['passive']) for r in t)
  off=[(r['end']-b['start_load'])/1e6 for r in t]
  assert all(b['start_load']<=r['end']<=b['return_load'] for r in t)
  assert b['legacy_clean']==(not raw) and b['bytes_seen']==len(raw)
  assert next(r['prepared'] for r in rows if 'tx'in r)>b['boundary']
  m=next((r['since_anchor_ns'] for r in rows if 'since_anchor_ns'in r),None)
  w.writerow([p.stem,len(raw),len(t),min(off,default=None),max(off,default=None),not raw,m/1e6 if m else None])
