import json,csv
from pathlib import Path
with open('analysis/incidents.csv','w') as f:
 w=csv.writer(f);w.writerow('file utc packet tx rx rx_bytes elapsed_ns terminal'.split())
 for p in sorted(Path('physical').rglob('*.jsonl')):
  rows=list(map(json.loads,p.open()))
  tx=None
  for r in rows:
   if r.get('sample')!=0:continue
   if 'tx' in r:tx=r['tx']
   if 'rx' in r:
    w.writerow([p,r['utc'],r['packet'],tx,r['rx'],len(bytes.fromhex(r['rx'])),r['end']-r['start'],rows[-1].get('failure','completed')])
