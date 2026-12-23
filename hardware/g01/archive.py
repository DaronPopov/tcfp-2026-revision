"""Retain small originals. Scratch is append-only and all external objects are hashed."""
import csv, gzip, hashlib, sys, tarfile, shutil
from pathlib import Path
def save(src,dest,patterns):
    paths=sorted({p for pat in patterns for p in src.glob(pat) if p.is_file() and not p.is_symlink()})
    assert paths
    with open(dest,'wb') as raw,gzip.GzipFile(fileobj=raw,filename='',mtime=0) as gz,tarfile.open(fileobj=gz,mode='w|') as tar:
        for p in paths:
            meta=tar.gettarinfo(p,arcname=str(p.relative_to(src)))
            meta.uid=meta.gid=meta.mtime=0;meta.uname=meta.gname='';meta.mode=0o644
            with p.open('rb') as f:tar.addfile(meta,f)
def compress(src,dst):
    with open(dst,'wb') as f,gzip.GzipFile(fileobj=f,filename='',mtime=0) as g:
        g.write(src.read_bytes())
def export(b,out):
    for name in ['pools.csv','scale.csv','cpu.csv','costs.csv','routes.csv','paths.csv','windows.csv','pairs.csv','coverage.csv']:
        shutil.copyfile(b/'tables'/name,out/name)
    for name in ['placement.csv','arrivals.csv']:
        compress(b/'tables'/name,out/(name+'.gz'))
    save(b,out/'profiles.tar.gz',['profiles/*/'+p for p in ['*.sv','*.svh','graph.json','source.sha256','verified']])
    save(b,out/'work.tar.gz',['profiles/*/*/'+p for p in ['frames.csv','rtl.log','live?']])
    save(b,out/'qualification.tar.gz',['tests','protection','finite','replay','history','cpu.log','pins.log','extended/formal.log','qualified',
        'pins/*/log','pins/*/results.xml','directed/*/log','scale/EH67event.log','extended/formal/*','logical/scales',
        'logical/scale/*','control/sat','mutations.csv','second/mutations.csv','second/mutants/*/result','cpu/host','cpu/native*.gz'])
    save(b,out/'routes.tar.gz',['routing','routes/*/*.rpt','routes/*/*.xdc','routes/*/*.sha256','routes/*/*.tsv','routes/*/*.txt',
        'routes/*/console','routes/*/usage','routes/*/result.csv','paths/console','paths/*/*.tsv','paths/*/*.txt','paths/usage'])
    save(b,out/'traces.tar.gz',['main/*.usage','main/*/log','main/*/jobs','main/*/capture.tcl','main/*/index.csv','main/*/bench.sv',
        'main/*/graph.hash','drivers/*'])
    save(b,out/'power.tar.gz',['power/*/*.xpe','power/*/*.rpt','power/*/console','power/*/usage'])
    external=['routes/*/*.dcp','routes/*/*.v','routes/*/*.sdf','main/*/*.saif','main/*/*.mapped','main/*/input',
              'power/*/*.switch','power/*/*.miss']
    with open(out/'external.sha256','w') as f:
        for p in sorted(p for pat in external for p in b.glob(pat)):
            print(hashlib.sha256(p.read_bytes()).hexdigest(),p.relative_to(b),sep='  ',file=f)
if __name__=='__main__':export(*map(Path,sys.argv[1:]))
