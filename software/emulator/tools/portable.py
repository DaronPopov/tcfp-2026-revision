"""Build a compact independent replay from immutable raw records without running HDL."""
import gzip,hashlib,json,shutil,subprocess as sp,sys,os
from pathlib import Path
root=Path(__file__).resolve().parents[1];os.chdir(root)
if not __debug__:sys.exit('Assertions required')
base=root.parent/'NER-02';w=Path(sys.argv[1]);w.mkdir(parents=True)
if sp.check_output(['git','-C',base,'rev-parse','HEAD'],text=True).strip()!='50beb6cd03fbac7539dcf2738a106fe2af9e8075':sys.exit('Baseline mismatch')
q=Path('qualification')
expected=json.loads((q/'manifests/NER02/functional.json').read_text())
for name in ('arith','lut','cross','local','couple','alloc.in','affine.in',*[f'{k}{n}' for k in ['grid','matrix'] for n in [1,2,3,7]]):
 src=base/'build/final1'/name
 if hashlib.sha256(src.read_bytes()).hexdigest()!=expected[name]:sys.exit(name+' failed integrity check')
 shutil.copyfile(src,w/name)
for name in ('commands.log','snapshot1.log','snapshot2.log','snapshot3.log','snapshot7.log'):
 shutil.copyfile(q/'logs/rtl-run'/name,w/name)
for name in ('host.trace','alternate.trace'):
 shutil.copyfile(q/'traces'/name,w/name)
for name in ('grid.dat','gridtrace.out','extras.out'):
 with gzip.open(q/'traces'/(name+'.gz')) as src,(w/name).open('wb') as dest:shutil.copyfileobj(src,dest)
sp.run([sys.argv[2],w,w,w/'edges.csv'],timeout=420,check=True)
with gzip.open(q/'traces/edges.csv.gz') as src:assert src.read().replace(b'\r\n',b'\n')==(w/'edges.csv').read_bytes().replace(b'\r\n',b'\n')
print('Committed differential observations matched')
