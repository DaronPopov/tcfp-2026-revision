from pathlib import Path as P
import json,csv,hashlib
home=P.home()
def lines(p):return list(map(json.loads,(home/p).open()))
def rx(p):return [r['rx'] for r in lines(p) if 'rx'in r]
old='TCFP-H04/'
r=old+'R2/'
assert rx('TCFP-H03/physical/raw/powered1.jsonl')==['']
assert rx('TCFP-H03/physical/diagnostic.jsonl')==['']
assert rx(old+'physical/D1.jsonl')==['04010000','d11a2737','ffff3ff4','48340400','d11a2737']
assert rx(r+'physical/raw/cold1.jsonl')==['000004010000']
trial=lines(r+'diagnostic/raw/replay.jsonl')
digest=hashlib.sha256((home/r/'profiles/H04-R2/bitstreams/H04-R2.bit').read_bytes()).hexdigest()
assert trial[0]['bitstream']==digest==lines(r+'physical/raw/cold1.jsonl')[0]['bitstream']
assert trial[-1]['passed']==1632
assert sum(int(row['retirements']) for row in csv.DictReader((home/r/'diagnostic/analysis/paired.csv').open()))==63646
assert all(lines(old+'physical/H02-'+i+'.jsonl')[-1]['passed']==32 for i in ['reset','reopen'])
assert rx(old+'physical/H02-first.jsonl')[-1][8:16]=='00000000'
h03=list(csv.DictReader((home/'TCFP-H03/analysis/digital.csv').open()))
assert len(h03)==1044 and sum(int(x['commands']) for x in h03)==4306
print('H02 first epoch zero, H03 two empty responses, H04 D1, recovered 64, R2 cold extra zeros, diagnostic replay bound by log and on-disk SHA',digest)
