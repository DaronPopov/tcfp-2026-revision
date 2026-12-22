import json,csv,hashlib
from pathlib import Path
def records(p):return list(map(json.loads,p.read_text().splitlines()))
p=Path('physical/raw/powered1.jsonl')
d=Path('physical/diagnostic.jsonl')
a=records(p);b=records(d)
assert [r['rc'] for r in a if 'rc' in r]==[0,0,0]
assert 'Register raw value: 0x501079fc' in a[6]['output']
assert a[0]['bitstream']==b[0]['image']==Path('manifest/image.sha256').read_text().split()[0]
with open('analysis/attempts.csv','w') as f:
 w=csv.writer(f);w.writerow('id scope raw_path digest image epoch tx_utc packet rx_bytes queued_us wait_ms start_after_config_command_ms outcome'.split())
 for i,(path,rows,tx) in enumerate([(p,a,'4d'),(d,b,'521d')]):
  assert [r['tx'] for r in rows if 'tx' in r]==[tx]
  assert rows[-1]['failure']=='length or value mismatch'
  r=rows[-2]
  assert r['rx']=='' and r['first'] is None and r['end']-r['start']>=650000000
  w.writerow([i+1,['powered','diagnostic only'][i],path,hashlib.sha256(path.read_bytes()).hexdigest(),a[0]['bitstream'],None,rows[-3]['utc'],tx,0,(r['queued']-r['start'])/1e3,(r['end']-r['start'])/1e6,(r['start']-a[5]['ns'])/1e6,'TIMEOUT'])
