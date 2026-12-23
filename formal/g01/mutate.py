"""Generate single-defect elaborations in new scratch. Never patch a working DUT."""
import csv,copy,hashlib,json,subprocess,sys
from pathlib import Path
sys.path.insert(0,'hardware/g01')
from generate import pack,bound
from oracle import check
from graph import digest
root=Path(sys.argv[1])
dest=root/'mutants';dest.mkdir()
log=csv.writer(sys.stdout,lineterminator='\n')
log.writerow('case profile graph mutant_sha256 stage outcome witness'.split())
def alter(key,name,change=None,replace=None,alg='event',equiv=False):
    p=root/'profiles'/key
    g=json.loads((p/'graph.json').read_text())
    n=int(key[-1]);h=digest(g)
    assert h==(p/'verified').read_text().strip()
    check(g,n,key[1:3],key[0])
    w=dest/name;w.mkdir()
    if change:
        change(g)
        try:check(g,n,key[1:3],key[0])
        except (AssertionError,KeyError,IndexError):
            log.writerow([name,key,h,digest(g),'descriptor','caught','receiver oracle'])
        else:raise AssertionError(name)
        if name in ('bad_id','self_loop','extra_arc','wrong_wrap','bad_reverse'):return
    files={k:(p/k).read_text() for k in ('core.sv','live.sv','ports.svh')}
    if change:files['ports.svh']=pack(g,bound(n,key[1:3],key[0]))
    if replace:
        k,a,b=replace
        assert a in files[k]
        files[k]=files[k].replace(a,b)
    for k,s in files.items():(w/k).write_text(s)
    sha=hashlib.sha256(''.join(files.values()).encode()).hexdigest()
    command=['iverilog','-g2012','-s','tb','-I.','-o','sim']
    if alg=='early':command.append('-DFIX')
    subprocess.run(command+['core.sv','live.sv',p/'test.sv'],cwd=w,check=True)
    r=subprocess.run(['vvp','sim','+data='+str(p/alg/f'live{n}')],cwd=w,timeout=600,
                     stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True)
    (w/'result').write_text(r.stdout)
    failures=[s.split(': ',2)[-1].strip() for s in r.stdout.splitlines() if 'FATAL:' in s]
    assert (not r.returncode and '\nPASS\n' in r.stdout) or failures
    result='caught' if failures else 'equivalent Boolean' if equiv else 'escaped'
    log.writerow([name,key,h,sha,'RTL',result,failures[0] if failures else '1452 responses'])
def mask(p,k=5):
    def change(g):
        for a in g['arcs']:
            if a[1]==p:a[k]=1-a[k]
    return change
def flip(p,dx,dy):
    def change(g):
        for a in g['arcs']:
            if a[1]==p:
                v=a[2];a[2]=((v//7+dy)%7)*7+(v%7+dx)%7
    return change
for name,idx,value in [('bad_id',0,49),('self_loop',2,0),('wrong_wrap',3,1)]:
    alter('NH67',name,lambda g:g['arcs'][0].__setitem__(idx,value))
alter('NH67','extra_arc',lambda g:g['arcs'].append(g['arcs'][0]))
alter('NH67','bad_reverse',lambda g:g['ports'][0].__setitem__(2,1))
alter('ES47','west_instead_east',flip(0,-2,0))
alter('ES47','modulo_one',flip(1,0,1))
alter('EH67','disabled_enabled',mask(4,4))
alter('NH67','axial_sign',flip(4,0,2))
alter('NH87','missing_express',mask(6))
alter('NH87','reversed_express',flip(6,-2,-2))
alter('NH82','duplicate_removed',mask(7),equiv=True)
for name,a,b in [
 ('drop_concurrent','|| |(arrivals & mask)','|| (!pending && |(arrivals & mask))'),
 ('retain_cycle','if(rebuild)x<=0','if(rebuild)x<=x'),
 ('premature','if(!(|pending))','if(!pending[0])'),
 ('wrong_epoch','epoch+1','epoch+2'),
 ('unauthorized','else if(move)x<=reach','else if(run)x<=~x'),
 ('lost_seed','? (selected ? value : bias)','? 0'),
]:
    alter('NH62',name,replace=('core.sv',a,b))
alter('NH67','short_bound',replace=('core.sv','ticks<cap','ticks<cap-1'),alg='early')
for name,a,b in [('threshold','>=8', '>8'),('premature_take','response && take','response'),
                 ('bad_consumer','=&column','=|column'),('bad_reset','rst || release_q','release_q && rst')]:
    alter('NH62',name,replace=('live.sv',a,b))
alter('NH62','skip_epoch',replace=('core.sv',"epoch+1'b1","epoch+8'd2"))
for name,p in [('control',root/'profiles/NH62'),('bad_reset',dest/'bad_reset')]:
    w=dest/('held_'+name);w.mkdir()
    subprocess.run(['iverilog','-g2012','-I',p,'-s','cancel','-o',w/'sim',p/'core.sv',p/'live.sv',
                    'formal/g01/cancel.sv'],check=True)
    r=subprocess.run(['vvp',w/'sim'],capture_output=True,text=True,timeout=10)
    (w/'result').write_text(r.stdout)
    assert ('PASS cancel' in r.stdout and not r.returncode) if name=='control' else ('stale reply on reset' in r.stdout and r.returncode)
    log.writerow([name,'NH62',(root/'profiles/NH62/verified').read_text().strip(),
                  hashlib.sha256(''.join((p/k).read_text() for k in ('core.sv','live.sv','ports.svh')).encode()).hexdigest(),
                  'held reset','caught' if r.returncode else 'pass',r.stdout.splitlines()[0]])
