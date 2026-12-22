"""Independent replay comparison from retained UART chunks and simulated traces."""
from pathlib import Path
import csv,json,struct,collections,hashlib
root=Path.home()/'TCFP-H05'
def rows(p):
 return list(csv.DictReader(open(p)))
def extract(p):
 vals=collections.defaultdict(bytearray)
 tx={}
 ms=[]
 for r in map(json.loads,p.open()):
  if 'chunk' in r:
   vals[r['transaction'],r['part']].extend(bytes.fromhex(r['chunk']))
  if 'tx' in r:
   k=r['sample'],r['packet']
   assert k not in tx
   tx[k]=r['tx']
  if 'rx' in r:
   k=r['sample'],r['packet']
   assert vals[k].hex()==r['rx']
  if 'ok' in r:
   assert r['ok']
   ms.append(r['sample'])
 assert ms==list(range(1,1633))
 return tx,vals
r,vr=extract(root/'physical/raw/replay.jsonl')
c,vc=extract(Path('C/physical/raw/replay.jsonl'))
assert r==c
digital=rows('C/analysis/digital.csv')
counts=collections.Counter()
total=0
for i,x in enumerate(rows('C/analysis/comparison.csv'),1):
 n=int(x['commands'])
 d=digital[int(x['fixture'])]
 for j in range(6):assert vr[i,j]==vc[i,j]
 a,b=(struct.unpack('>24I',v[i,6]) for v in (vr,vc))
 assert a[:4]==b[:4] and a[8:]==b[8:]
 def span(z):return ((z[6]<<32)+z[7]-(z[4]<<32)-z[5])%2**64
 assert span(a)==int(d['R_I_D'])==int(x['H02'])==int(x['H04_R2_diagnostic'])
 assert span(b)==int(d['C_I_D'])==int(x['measured'])==int(x['model'])
 if x['H03_C_sim']:assert span(b)==int(x['H03_C_sim'])
 assert a[8]==n and span(a)-span(b)==n-1
 counts[n-1]+=1
 total+=n
assert total==63646 and sum(counts.values())==1632
print('Verified commands', total,'shorter programs',1632-counts[0],'unchanged',counts[0],'sum of savings',total-1632)
print('Savings in clocks and counts',sorted(counts.items()))
