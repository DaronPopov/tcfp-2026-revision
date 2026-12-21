"""Verify identical generated stimuli and outputs, and cross-check physical inputs."""
from pathlib import Path
import hashlib,json,sys,re
if not __debug__:sys.exit('Assertions required')
root=Path(__file__).resolve().parents[1]
def sha(x):return hashlib.sha256(x).hexdigest()
def functional(p):
 meta=json.loads((p/'meta.json').read_text())
 data=(p/'functional.json').read_bytes()
 for name,h in json.loads(data).items():
  assert h==sha(re.sub(rb'^.*\$finish called at ',b'finish ',(p/name).read_bytes(),flags=re.M)),name
 for name,h in meta['rtl'].items():assert h==sha((root/name).read_bytes())==sha((p/name).read_bytes())
 print(p,meta['seed'],meta['seconds'],len(json.loads(data)),sha(data))
 return meta['rtl'],meta['seed'],data
a,b,s1,s2,w=map(Path,sys.argv[1:])
rtl,seed,data=functional(a)
assert functional(b)==(rtl,seed,data)
for file in ['edges.log','original.log','original.sv']:
 assert (s1/file).read_bytes()==(s2/file).read_bytes()
 print(file,sha((s1/file).read_bytes()))
assert len(rtl)==37 and seed=='4901'
phys=json.loads((w/'run.json').read_text())
for name,h in rtl.items():assert phys['inputs'][name]==h
print('Identical functional records and physical HDL inputs',phys['revision'])
