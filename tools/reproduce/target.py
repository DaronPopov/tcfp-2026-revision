from integrity import *
import tempfile,shutil,subprocess
closure=json.loads(P('manifests/source-closure.json').read_text())
run=json.loads((ner(4)/'build/final/run.json').read_text())
with tempfile.TemporaryDirectory(dir=os.environ.get('R01_WORK',P.home()/'.cache/tcfp-r01')) as d:
 for item in closure['ordered']:
  dest=P(d)/item['original'];dest.parent.mkdir(exist_ok=True,parents=True)
  shutil.copyfile(item['canonical'],dest)
  assert sha(dest)==run['inputs'][item['original']]==item['sha256']
  if dest.suffix==".tcl":
   assert dest.read_bytes()==(ner(4)/"qualification/logs/final/report.tcl").read_bytes()==(roots["ner06"]/"implementation.1PHadgOG/scripts/report.tcl").read_bytes()
   continue
  obj=subprocess.check_output(['git','-C',ner(4),'show',run['revision']+':'+item['original']])
  assert dest.read_bytes()==obj,item
 print('All 39 staged paths match run.json, 38 routed Git objects plus generated report Tcl and NER-06 closure')
