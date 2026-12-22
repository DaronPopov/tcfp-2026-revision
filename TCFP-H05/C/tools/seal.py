from pathlib import Path
import hashlib,json,sys
sha=lambda p:hashlib.sha256(Path(p).read_bytes()).hexdigest()
b=Path('profiles/H05-C')
bit=b/'bitstreams/H05-C.bit'
old=Path.home()/'TCFP-H02'
def save(name,files):
 path=Path('manifest')/(name+'.sha256')
 with path.open('x') as f:
  for p in files:print(sha(p),'',p,file=f)
 return sha(path)
image=save('image',[bit])
artifacts=[]
for path in ['R1','release']:
 root=Path.home()/'.cache/tcfp-h05-c'/path
 for ext in ['rpt','dcp','bit','log']:artifacts+=sorted(root.glob('*.'+ext))
products=save('builds',artifacts)
sources=Path('manifest/R1.sha256')
profile=dict(id='H05-C.r1',parent="H05-R",git='02afddf6a2500c557f26adb04ce35526da74c457',top='h01',part='xc7a35tcpg236-1',SIDE=2,clock=50000000,uart=115200,version='48303402',device_suffix='A297',revision='unknown',calibrated=False,bitstream=str(bit.resolve()),sha256=sha(bit),sources_hash=sha(sources),builds_hash=products,vivado='2025.2 build 6299465',order=(b/'sources').read_text().splitlines())
(b/'profile.json').write_text(json.dumps(profile,indent=2))
tools=[Path.home()/'oss-cad-suite'/d/'openFPGALoader' for d in ('bin','libexec')]
save('candidate',[bit,b/'profile.json','manifest/image.sha256','physical/runner.py','physical/records.py','tools/session','physical/window.py',old/'algorithms/2.json',old/'results/base.trace',*tools])
print(sha(bit))
