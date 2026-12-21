"""Write a fresh evidence record after offline validation, from the H01 root."""
from pathlib import Path
import hashlib,json,sys
p=Path('hardware/targets/basys3/profile.json')
profile=json.loads(p.read_text())
raw=sorted(Path('verification/physical').glob('*.jsonl'))
sessions=[]
for file in raw:
 rows=file.read_text().splitlines()
 first=json.loads(rows[0])
 if first['action']=='configure':continue
 for key in ('device','bitstream','clock','baud'):
  assert first[key]==profile[dict(device='usb',bitstream='sha256',clock='clock_Hz',baud='baud')[key]]
 sessions.append(dict(file=str(file),utc=first['utc'],passed=json.loads(rows[-1])['passed'],seed=first['seed'],
   start='volatile configuration' if not sessions else 'owner confirmed center reset and heartbeat'))
assert [s['passed'] for s in sessions]==[12,100,1000]
files=[p,*raw,Path('results/physical-summary.log'),Path('results/finalprotect.log'),Path('manifests/candidate.sha256')]
record=dict(candidate=profile,pcb_revision=sys.argv[1],board='Digilent Basys 3',stat='0x501079fc',
 authorization='Owner approved one volatile configuration only, consumed 2026-12-21',
 sessions=sessions,distinct_fixture_ids=1000,observations='UART bytes and endpoint states only. Internal cycles are simulated.',
 hashes={str(f):hashlib.sha256(f.read_bytes()).hexdigest() for f in files})
print(json.dumps(record,indent=2))
