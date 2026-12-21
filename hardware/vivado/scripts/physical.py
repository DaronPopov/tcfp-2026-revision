"""Report-only Vivado flow, sourced strictly from local committed blobs."""
from pathlib import Path
import argparse,subprocess as sp,os,hashlib,json,time,signal,shutil,sys
root=Path(__file__).resolve().parents[1]
def git(*args):
 return sp.check_output(['git','-C',root,*args])
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1048576),b''):h.update(b)
 return h.hexdigest()
p=argparse.ArgumentParser()
p.add_argument('revision');p.add_argument('name')
p.add_argument('--vivado',default=os.getenv('VIVADO','vivado'))
p.add_argument('--seconds',type=int,default=4500)
p.add_argument('--synth',action='store_true')
a=p.parse_args()
if not __debug__:sys.exit('Assertions required')
if not shutil.which(a.vivado):sys.exit('BLOCKED missing Vivado')
assert a.name.isalnum() and a.seconds>0
rev=git('rev-parse','--verify',a.revision+'^{commit}').decode().strip()
w=root/'build'/a.name
w.mkdir(parents=True)
def read(path):return git('show',rev+':'+path)
sources=json.loads(read('baseline/provenance.json'))['batch']
assert len(sources)==37
for path in sources+['tcfp_a200t_top.xdc']:
 dst=w/path;dst.parent.mkdir(exist_ok=True,parents=True);dst.write_bytes(read(path))
assert digest(w/'tcfp_a200t_top.xdc')==digest(root/'tcfp_a200t_top.xdc')
script=read('scripts/original.tcl').decode()
script=script[:script.index('if {[llength')].replace('project 49coreA200t.srcs constrs_1 new ','')
if a.synth:script=script[:script.index('opt_design\n')]
script=script.replace('opt_design\nplace_design','''report_utilization -hierarchical -file build/hierarchy.rpt
opt_design
place_design
write_checkpoint -force build/post_place.dcp
report_utilization -file build/placed.rpt
report_timing_summary -file build/placed_time.rpt''')
if a.synth:script+='report_utilization -hierarchical -file build/hierarchy.rpt\n'
else:script+='report_route_status -file build/routes.rpt\n'
script+='''report_control_sets -file build/control.rpt
report_drc -file build/drc.rpt
report_methodology -file build/method.rpt
check_timing -verbose -file build/check.rpt
exit
'''
assert 'write_bitstream' not in script
(w/'scripts').mkdir()
(w/'scripts/report.tcl').write_text(script)
cmd=[a.vivado,'-mode','batch','-source','scripts/report.tcl']
record=dict(revision=rev,command=cmd,budget=a.seconds,free=shutil.disk_usage(w).free,
            inputs={s:digest(w/s) for s in sources+['tcfp_a200t_top.xdc','scripts/report.tcl']})
assert record['free']>3*1024**3
def save():(w/'run.json').write_text(json.dumps(record,indent=2))
save()
start=time.monotonic()
with (w/'console.txt').open('x') as log:
 proc=sp.Popen(cmd,cwd=w,stdout=log,stderr=sp.STDOUT,start_new_session=True)
 try:code=proc.wait(timeout=a.seconds)
 except (sp.TimeoutExpired,KeyboardInterrupt):
  if os.name=='posix':os.killpg(proc.pid,signal.SIGTERM)
  else:proc.terminate()
  try:proc.wait(30)
  except sp.TimeoutExpired:
   if os.name=='posix':os.killpg(proc.pid,signal.SIGKILL)
   else:proc.kill()
   proc.wait()
  code=124
record.update(exit=code,seconds=time.monotonic()-start,outputs={f.name:digest(f) for f in (w/'build').glob('*') if f.is_file()})
save()
print(rev,code,record['seconds'])
sys.exit(code)
