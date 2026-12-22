"""Mutated copies are compiled exclusively in the scratch run tree."""
import subprocess as sp,sys
from pathlib import Path
d=Path(sys.argv[1]); a=Path('hardware/p03')
for name,file,old,new in [
 ('sample','live','frame<=active','frame<=0'),
 ('fake','live','!occupied && !release_q','!release_q'),
 ('filter','live','active^previous','active'),
 ('threshold','live',">=8'sd10",">8'sd10"),
 ('snapshot','live','exposed<=alarm','exposed<=previous'),
 ('column','live','=&column','=|column'),
 ('release','live','!occupied && !release_q','!occupied'),
 ('dirty','tile','|| arrive','|| (arrive && !pending)'),
 ('drop','tile','|| arrive','|| 0'),
 ('alias','core','i/N*N+(i+N-1)%N','i'),
 ('done','core','!(|pending) && !(|flight)','1'),
 ('epoch','core','expected!=epoch','0'),
 ('delete','core','rule==1 && |del','0'),
 ('bound','core','ticks==N','ticks==N-1'),
 ('precision','tile','s[32]==s[31]',"1'b1")]:
    bench='replay' if name=='precision' else 'race' if name=='release' else 'live_test'
    files=['tile','core','shell' if bench=='replay' else 'live',bench]
    s=(a/(file+'.sv')).read_text()
    assert s.count(old)==1,name
    path=d/(name+'.sv')
    path.write_text(s.replace(old,new))
    exe=d/(name+'.sim')
    sp.run(['iverilog','-g2012','-s','race' if bench=='race' else 'tb','-o',exe]+(['-DFIX'] if name=='bound' else [])+
           [path if f==file else a/(f+'.sv') for f in files],check=True)
    data='v2' if bench=='replay' else 'live2'
    r=sp.run(['vvp',exe,'+data='+str(d/data)],capture_output=True,text=True,timeout=60)
    (d/(name+'.out')).write_text(r.stdout+r.stderr)
    fail=[s for s in r.stdout.splitlines() if s.startswith('FATAL:')]
    assert bool(fail)==bool(r.returncode)
    print(name,r.returncode,fail[0].replace(str(d)+'/','') if fail else 'escaped')
