from pathlib import Path
import csv,hashlib,subprocess as sp,json
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for r in csv.DictReader(open('qualification/checkpoints-manifest.csv')):
 assert sha(Path(r['file']))==r['sha256']
for name in ['timing-comparison','utilization-comparison']:
 for r in csv.DictReader(open('qualification/'+name+'.csv')):
  assert Path(r['report']).is_file(),r
for r in csv.DictReader(open('qualification/acceptance-gates.csv')):
 if r['gate']!='G14':assert (Path('qualification')/r['evidence']).is_file(),r
m=json.load(open('research/frozen-workload-manifest-reference.json'))
assert sha(Path(m['file']))==m['sha256']
assert sp.check_output(['git','diff','2fa2dc6','--','rtl','tcfp_a200t_top.xdc'])==b''
manifest=Path('qualification/manifest.sha256')
paths=[Path(p) for p in sp.check_output(['git','ls-files'],text=True).splitlines() if Path(p)!=manifest]
manifest.write_text(''.join(sha(p)+'  '+str(p)+'\n' for p in paths))
print(len(paths),'delivery files')
