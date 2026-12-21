"""Insert only displays in exported qualified benches. Preserve original test timing."""
from pathlib import Path
import subprocess as sp,sys,json
root=Path(__file__).resolve().parents[1]
w=Path(sys.argv[1]).resolve()
base=root.parent
src=[base/s for s in json.loads((base/'baseline/provenance.json').read_text())['batch']]
for name in ['host','alternate','rollover','edges']:
 if name=='rollover':text=sp.check_output(['git','-C',root.parent.parent/'NER-02','show','f14e2db:tests/rollover.sv']).decode()
 else:text=(base/'tests'/(name+'.sv')).read_text()
 text=text.replace('tmp=$urandom(seed);','tmp=$urandom(seed);$display("word %h",tmp);').replace('saved[j]=base;', 'saved[j]=base;$display("alloc %d %d",sz,base);').replace('idx=saved[k];','idx=saved[k];$display("release %d %d",sz,idx);')
 (w/(name+'.sv')).write_text(text)
 sp.run(['iverilog','-g2012','-s',name,'-o',name,name+'.sv',*src],cwd=w,check=True,timeout=120)
 with (w/(name+'.trace')).open('x') as f:sp.run(['vvp',name],cwd=w,stdout=f,check=True,timeout=300)
