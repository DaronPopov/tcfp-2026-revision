"""Keep raw integrity keys externally reproducible and selected summaries reviewable."""
import csv,gzip,hashlib,sys,subprocess,tempfile,re
from pathlib import Path
d=Path(sys.argv[1]).resolve(); r=Path('research/p03')
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def store(p,target):
    target.write_bytes(gzip.compress(p.read_bytes(),compresslevel=9,mtime=0))
if len(sys.argv)>2:
    with tempfile.TemporaryDirectory() as tmp:
        root=Path(tmp);(root/'research/p02').mkdir(parents=True)
        subprocess.run([sys.executable,Path('hardware/p02/collect.py').resolve(),d,*sys.argv[2:]],cwd=root,check=True)
        for name in sys.argv[2:]:
            b=d/name
            out=r/name
            out.mkdir(exist_ok=True)
            for f in (root/'research/p02'/name).iterdir():
                (out/f.name).write_bytes(f.read_bytes())
            for f in ['sets.rpt','method.rpt']:
                if (b/f).exists():store(b/f,out/(f+'.gz'))
for f in ['timing','streams','native','costs']:
    if (d/(f+'.csv')).exists():(r/(f+'.csv')).write_bytes((d/(f+'.csv')).read_bytes())
for f in ['activity','arrivals','new2','new7','new8','native1','native2','native3','v/native1','v/native2','v/native3']:
    if (d/(f+'.csv')).exists():store(d/(f+'.csv'),r/(f.replace('v/','fresh')+'.csv.gz'))
with open(r/'inputs.sha256','w') as f:
    for pat in ['live?','v?','events.csv','v0?.log','event?.log','early?.log','sweep?.log','mixed?.log','binary.log','new?.csv']:
        for p in sorted(d.glob(pat)):
            print(digest(p),'',p.name,file=f)
