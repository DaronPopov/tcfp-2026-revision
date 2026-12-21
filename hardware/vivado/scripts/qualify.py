"""Simulate a fresh local copy. Require zero mismatches and all bounded checks."""
from bench import *
import re,time,hashlib,collections,platform
if not __debug__:sys.exit('Checks require Python assertions')
w=Path(sys.argv[1]).resolve()
start=time.monotonic()
for var,tool in [('IVERILOG','iverilog'),('VVP','vvp'),('YOSYS','yosys')]:
 if not shutil.which(os.getenv(var,tool)):sys.exit('BLOCKED missing '+tool)
prep(w)
seed=os.getenv('SEED','4901')
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def generate(test,file):
 call([sys.executable,str(ROOT/'tests'/f'{test}.py'),seed],w,file)
def record(msg):
 print(msg,flush=True)
 with (w/'results.txt').open('a') as out:print(msg,file=out)
sources=json.load(open(ROOT/'baseline/provenance.json'))['batch']
meta=dict(seed=seed,host=platform.platform(),python=sys.version,rtl={s:sha(w/s) for s in sources})
(w/'meta.json').write_text(json.dumps(meta,indent=2))
for test,file in [('vectors','generation.log'),('extended','cross'),('grids','grids.txt'),
                  ('affine','affine.in'),('allocator','alloc.in')]:
 generate(test,file)
hier={}
for path in sources:
 if '/top/' not in path:continue
 name=Path(path).stem
 call([os.getenv('IVERILOG','iverilog'),'-g2012','-s',name,'-o','hier',*sources],w,name+'.compile')
 hier[name]=collections.Counter(re.findall(r'\.scope module, "[^"]+" "(\w+)"',(w/'hier').read_text()))
assert len(hier)==11
active=hier['tcfp_a200t_top']
for key in ['tcfp_core_tile','tcfp_coupling_unit','q16_16_divider_pipe','tcfp_iterative_core']:
 assert active[key]==49
(w/'hierarchy.json').write_text(json.dumps(hier,indent=2))
record('elaboration 11')
unit=bench(w,'unit','unit_tb')
assert not re.search('^[ALCK] ',unit,re.M)
for family,num in [('arith',60324),('lut',10389),('local',3341),('couple',1152)]:
 assert re.search(rf'^{family}\s+{num}$',unit,re.M)
 record(f'{family} {num}')
for n in [1,2,3,7]:
 shutil.copyfile(w/f'grid{n}',w/'grid.in')
 text=bench(w,'grid',n=n)
 assert 'FAIL' not in text and text.count('step ')==64*n*n
 if n==1:assert re.search(r'max\s+1245165\s+65535 1',text)
 if n==2:assert len(re.findall(r'limit\s+[01]\s+1 1',text))==2
 bench(w,'snapshot',n=n)
 shutil.copyfile(w/f'matrix{n}',w/'matrix.in')
 assert bench(w,'matrix',n=n).count('case ')==68
 record(f'grid {n} states {64*n*n}, three-step cases 68')
generate('snapshot','snapshot.txt')
record('snapshot 504')
(w/'div.in').write_text(''.join((w/'local').read_text().splitlines(keepends=True)[2061:2317]))
for name in ['isolation','qos','extended','commands','serial','limits','host','allocator','alternate','affine','rollover']:
 text=bench(w,name)
 assert 'FATAL' not in text
 if name=='commands':
  packets=[s for s in text.splitlines() if s.startswith('packet ')]
  assert len(packets)==48 and all(s.endswith(' 1') for s in packets)
 if name=='alternate':
  assert [int(s.split()[-1]) for s in text.splitlines() if s.startswith('dispatch')]==[0,3,2,1]
  assert 'sequences 100' in text
 if name in ['affine','extended']:
  num=256 if name=='affine' else 4193
  assert re.search(rf'cases\s+{num}',text) and not re.search('^[FE] ',text,re.M)
 record(name+' PASS')
bench(w,'rollover',n=131100)
record('rollover 131100 PASS')
call([sys.executable,str(ROOT/'scripts/formal.py'),str(w/'formal')],w,'formal.txt',1200)
assert (w/'formal.txt').read_text().count('PASS')==8
record('formal 8')
for s in sources:assert sha(w/s)==sha(ROOT/s)
outputs={}
for f in sorted(w.iterdir()):
 if f.is_dir() or f.name in ['meta.json','sim','hier'] or f.suffix=='.compile':continue
 content=re.sub(rb'^.*\$finish called at ',b'finish ',f.read_bytes(),flags=re.M)
 outputs[f.name]=hashlib.sha256(content).hexdigest()
(w/'functional.json').write_text(json.dumps(outputs,indent=2))
meta.update(seconds=time.monotonic()-start)
(w/'meta.json').write_text(json.dumps(meta,indent=2))
print('PASS',meta['seconds'])
