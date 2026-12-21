"""Replay the protected export and independent instrumentation. Use a fresh build directory."""
import sys,subprocess as sp,os,io,tarfile,shutil,hashlib
from pathlib import Path
root=Path(__file__).resolve().parents[1];os.chdir(root)
py=sys.executable
sp.run([py,'tools/verify.py'],check=True)
dst=root/'build/base';dst.mkdir(parents=True)
archive=sp.check_output(['git','-C','../NER-02','archive','50beb6cd03fbac7539dcf2738a106fe2af9e8075'])
with tarfile.open(fileobj=io.BytesIO(archive)) as f:f.extractall(dst,filter='data')
for name,d in [('qualify','rtl'),('boundaries','bounds')]:
 sp.run([py,'scripts/'+name+'.py','../'+d],cwd=dst,check=True,timeout=1800)
assert hashlib.sha256(Path('build/rtl/functional.json').read_bytes()).hexdigest()=='edbc2b55771c62648952a2ad60548be9b31184a19941216db3c2b1ed6139dee9'
for script,*args in [('stimuli',),('extra',),('sim','gridtrace'),('sim','extras'),('observe',)]:
 sp.run([py,'tools/'+script+'.py','build/diff',*args],check=True,timeout=1500)
