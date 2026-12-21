"""Nonmutating check of retained inputs, protected worktrees and delivery."""
import subprocess as sp,sys,csv,json,hashlib,os
from pathlib import Path
root=Path(__file__).resolve().parents[1];os.chdir(root)
if not __debug__:sys.exit('Assertions required')
def sha(p):
 with Path(p).open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def git(d,*args):return sp.check_output(['git','--no-optional-locks','-C',d,*args]).decode().strip()
base=root.parent/'NER-02'
pin='50beb6cd03fbac7539dcf2738a106fe2af9e8075'
candidate='e77d55f6c67aa5a01de40bd02d9536b64514a9d9'
assert git(base,'rev-parse','HEAD')==pin and not git(base,'status','--porcelain','-uall')
assert not git(base,'diff',candidate,pin,'--','rtl','tcfp_a200t_top.xdc')
sp.run([sys.executable,base/'scripts/verify.py'],check=True,env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1'},timeout=120)
q=base/'qualification'
run=json.loads((q/'logs/shared/run.json').read_text())
assert run['revision']==candidate and run['exit']==0
for row in csv.DictReader((q/'checkpoints.csv').open()):
 assert sha(base/row['file'])==row['sha256']
for k,h in run['inputs'].items():
 assert sha(base/'build/shared'/k)==h
 if k.startswith('rtl/'):assert sha(base/k)==h
for k,h in run['outputs'].items():assert sha(base/'build/shared/build'/k)==h
expected='edbc2b55771c62648952a2ad60548be9b31184a19941216db3c2b1ed6139dee9'
for path in [q/'logs/final1-files/functional.json',q/'logs/final2-files/functional.json',root/'build/rtl/functional.json']:
 if path.exists():assert sha(path)==expected
print('NER-02',pin,'clean',candidate,'physical inputs and checkpoints verified',expected)
manifest=root/'qualification/manifests/delivery.sha256'
if manifest.exists():
 for row in manifest.read_text().splitlines():
  h,p=row.split('  ',1);assert sha(p)==h,p
 print('Delivery verified',len(manifest.read_text().splitlines()))
