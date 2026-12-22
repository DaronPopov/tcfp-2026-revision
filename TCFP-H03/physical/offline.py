# No serial open. Reuse captured H02 response packets to challenge the checker.
import json,struct
from pathlib import Path
from records import reference,decode
ref,_=reference()
base=Path.home()/'TCFP-H02'
n=0
for path in sorted((base/'verification/physical').glob('*test*.jsonl')):
 rows=list(map(json.loads,path.open()))
 if 'passed' not in rows[-1]:continue
 epoch=rows[-1]['epoch']
 for row in rows:
  if 'fixture' in row:i=row['fixture']
  if 'rx' in row and row['packet']==6:
   buf=bytearray.fromhex(row['rx'])
   assert buf[:4].hex()=='48303201'
   buf[2]=0x33
   decode(buf,epoch,row['sample'],ref[i]);n+=1
   if n==1:
    for k in (1,7,11,15,23,31,35,39,43,47,48,49,50,51,95):
     bad=bytearray(buf);bad[k]^=1
     try:decode(bad,epoch,1,ref[i])
     except ValueError:continue
     raise AssertionError(k)
assert n==1632
print('H02 saved record compatibility (ID substituted offline)',n,'15 mutations rejected')
