"""Retain small originals. Scratch is append-only and all external objects are hashed."""
import csv, gzip, hashlib, sys, tarfile, shutil
from pathlib import Path
def save(src,dest,patterns):
    paths=sorted({p for pat in patterns for p in src.glob(pat) if p.is_file() and not p.is_symlink() and p.suffix!='.olean'})
    assert paths
    with open(dest,'wb') as raw,gzip.GzipFile(fileobj=raw,filename='',mode='wb',mtime=0) as gz,tarfile.open(fileobj=gz,mode='w|') as tar:
        for p in paths:
            meta=tar.gettarinfo(p,arcname=str(p.relative_to(src)))
            meta.uid=meta.gid=meta.mtime=0;meta.uname=meta.gname='';meta.mode=0o644
            with p.open('rb') as f:tar.addfile(meta,f)
def compress(src,dst):
    with open(dst,'wb') as f,gzip.GzipFile(fileobj=f,filename='',mode='wb',mtime=0) as g:
        g.write(src.read_bytes())
def export(b,out):
    for name in 'pools scale wiring matrix waves annotation parts cpu costs routes paths windows pairs coverage fabric link_delay pins bus screens efficiency native horizon'.split():
        name+='.csv'
        shutil.copyfile(b/'tables'/name,out/name)
    for name in ['placement.csv','arrivals.csv']:
        compress(b/'tables'/name,out/(name+'.gz'))
    shutil.copyfile(b/'fresh/run/repeat.csv',out/'repeat.csv')
    shutil.copyfile(b/'pace/tables/pace.csv',out/'pace.csv')
    for p in sorted((b/'tables').glob('*.svg')):shutil.copyfile(p,out/p.name)
    save(b/'graphs',out/'descriptors.tar.gz',['descriptors/*.json'])
    save(b,out/'profiles.tar.gz',['profiles/*/'+p for p in ['*.sv','*.svh','graph.json','source.sha256','verified']])
    save(b,out/'work.tar.gz',['profiles/*/*/'+p for p in ['frames.csv','rtl.log','live?']])
    save(b,out/'qualification.tar.gz',['rebuild/usage','rebuild/sources.sha256','rebuild/tree','rebuild/agreement','tests','protection','finite','replay','history','cpu.log','pins.log','extended/formal.log','qualified',
        'pins/*/log','pins/*/results.xml','directed/*/log','scale/EH67event.log','additions/formal.log','bounds/formal.log','bounds/formal/*','bounds/qualified','logical/scales','final_protection','paper3/console','paper3/typeset?/report','paper3/typeset?/paper.*/TR-019.log','paper3/typeset?/document.sha256',
        'logical/scale/*','control/sat','mutations.csv','second/mutations.csv','second/mutants/*/result','second/mutants/*/*.sv','second/mutants/*/*.svh','cpu/host','cpu/native*.gz',
        'streams.csv','campaign','traces','pace.log','full.log','power.log','directed.log','summary','scans.csv',
        'extended/scans/*/graph.json','extended/scans/*/ports.svh','extended/scans/*/result','extended/scans/*/stimulus'])
    save(b,out/'routes.tar.gz',['routing','routes/*/*.rpt','routes/*/*.xdc','routes/*/*.sha256','routes/*/*.tsv','routes/*/*.txt','routes/*/net.v',
        'routes/*/console','routes/*/usage','routes/*/result.csv','paths/console','paths/*/*.tsv','paths/*/*.txt','paths/usage','detail/console','detail/*/*.tsv','detail/*/*.txt','detail/usage'])
    save(b,out/'traces.tar.gz',['main/*.usage','main/*/log','main/*/jobs','main/*/capture.tcl','main/*/index.csv','main/*/bench.sv',
        'main/*/graph.hash','main/*/xsim.log','main/*/input','drivers/*'])
    save(b,out/'power.tar.gz',['power/*/*.xpe','power/*/*.rpt','power/*/console','power/*/usage'])
    common=['main/*.usage','main/*/log','main/*/xsim.log','main/*/jobs','main/*/graph.hash',
            'main/*/bench.sv','main/*/capture.tcl','main/*/index.csv','main/*/input','drivers/*',
            'power/*/*.xpe','power/*/*.rpt','power/*/console','power/*/usage','power/*/interruption.txt','tables/*.csv']
    save(b/'pace',out/'pace.tar.gz',common+['run.log'])
    other=['routing','routes/*/*.rpt','routes/*/*.xdc','routes/*/*.sha256','routes/*/*.tsv','routes/*/*.txt','routes/*/net.v',
            'routes/*/console','routes/*/usage','routes/*/result.csv','repeat.csv','reconciliation',
            'progress','traces','power.log','audit','tests','replay','cpu.log','cpu/native*.gz',
            'formal.log','formal/*','qualified','finite','pins.log','scans.csv','mutations.csv',
            'profiles/*/source.sha256','profiles/*/verified','receipts.sha256']
    save(b/'fresh',out/'fresh.tar.gz',['digital','resumed','resume.sh','rejoin.sh','remaining.sh','rejoin-power.sh','remaining-power.sh']+['run/'+x for x in common+other])
    save(b/'confirm',out/'digital.tar.gz',['tree','sources.sha256','usage','digital.log','agreement','digital.sh',
        'run/receipts.sha256','run/tests','run/finite','run/qualified','run/formal.log','run/replay',
        'run/formal/axioms','run/pins.log','run/scans.csv','run/mutations.csv','run/cpu.log'])
    external=['routes/*/*.dcp','routes/*/*.v','routes/*/*.sdf','main/*/*.saif','main/*/*.mapped','main/*/input',
              'power/*/*.switch','power/*/*.miss']
    external+=['fresh/run/'+pat for pat in external]+['pace/'+pat for pat in external if not pat.startswith('routes/')]
    with open(out/'external.sha256','w') as f:
        for p in sorted(p for pat in external for p in b.glob(pat)):
            print(hashlib.sha256(p.read_bytes()).hexdigest(),p.relative_to(b),sep='  ',file=f)
if __name__=='__main__':export(*map(Path,sys.argv[1:]))
