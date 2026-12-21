"""Collect unchanged reports plus stage-matched comparisons, retaining failed attempts."""
from pathlib import Path
import csv,json,re,hashlib,shutil,sys
root=Path(__file__).resolve().parents[1]
q=root/'qualification'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def table(name):
 rows=list(csv.reader((root.parent/'NER-02/qualification'/name).open()))
 for row in rows[1:]:
  if row[0]=='shared':
   row[0]='NER-02'
   if name.startswith('utilization'):row[6:8]=['0','False']
   if row[-1]!='unavailable':row[-1]='../NER-02/'+row[-1]
 return [rows[0]]+[r for r in rows[1:] if r[0]=='NER-02' and '../NER-02' in r[-1]]
t=table('timing-comparison.csv')
u=table('utilization-comparison.csv')
ref={(r[1],r[2]):float(r[3]) for r in u if r[0]=='NER-02' and r[3]}
dcps=[['revision','file','bytes','sha256']]
def publish(p,d):
 dst=d/p.name
 if dst.exists():assert sha(p)==sha(dst)
 else:shutil.copyfile(p,dst)
for run in sys.argv[1:]:
 w=root/'build'/run
 d=q/'logs'/run
 d.mkdir(exist_ok=True)
 data=json.loads((w/'run.json').read_text())
 print(run,data['revision'],data['seconds'],data['exit'])
 for p in [w/'run.json',w/'console.txt',w/'scripts/report.tcl']:publish(p,d)
 for k,h in data['inputs'].items():assert sha(w/k)==h
 for k,h in data['outputs'].items():
  p=w/'build'/k
  assert sha(p)==h
  if p.suffix=='.rpt':publish(p,d)
  if p.suffix=='.dcp':dcps.append([data['revision'],p.relative_to(root),p.stat().st_size,h])
 for stage,tf,uf in [('synthesis','timing_post_synth','utilization_post_synth'),('placed','placed_time','placed'),('routed','timing_summary','utilization')]:
  tp=d/(tf+'.rpt');up=d/(uf+'.rpt')
  if tp.exists():
   s=tp.read_text()
   a=s.split('WNS(ns)',1)[1].splitlines()[2].split()
   checks=[re.search(k+r' \((\d+)\)',s)[1] for k in ['unconstrained_internal_endpoints','no_input_delay','no_output_delay']]
   assert '11.765' in s and len(a)==12
   t.append([run,stage,'11.765',*a[:3],*a[4:7],*a[8:10],*checks,tp.relative_to(root)])
  if up.exists():
   for key in ['Slice LUTs','Slice Registers','Slice','DSPs','Block RAM Tile']:
    if stage=='synthesis' and key=='Slice':continue
    m=re.search(r'^\| '+key+r'\*? +\|([^\n]+)',up.read_text(),re.M)
    used,fixed,prohibited,available,percent=[v.strip() for v in m[1].split('|')[:5]]
    change=round((float(used)/ref[stage,key]-1)*100,4)
    u.append([run,stage,key,used,available,percent,change,change>5,up.relative_to(root)])
for name,rows in [('timing-comparison',t),('utilization-comparison',u),('checkpoints',dcps)]:
 with (q/(name+'.csv')).open('w',newline='') as f:csv.writer(f).writerows(rows)
