from pathlib import Path
import subprocess as sp,sys
d=Path(sys.argv[1])
src=Path(__file__).parent
text=(src/'tile.sv').read_text()+(src/'core.sv').read_text()+(src/'shell.sv').read_text()
for name,a,b in [
 ('pipeline','v2<=v1','v2<=0'),
 ('reply','if(response && take) begin','if(response) begin'),
 ('duplicate','!full && !reset_q','!reset_q'),
 ('flight','&& !(|flight)',''),
 ('collision','|| arrive','|| (arrive && !pending)'),
 ('epoch','expected!=epoch','0'),
 ('early','!(|pending)','1'),
 ('stale','edit && rule==1 && |del',"1'b0"),
 ('port','(i+M-N)%M','i'),
 ('alias','gate[W] && rule!=1','gate[W] && rule!=1 && N!=2'),
 ('wrap','s[32]==s[31]','1'),
 ('lost','gate && move',"1'b0"),
 ('write','x!=result','1')]:
    assert text.count(a)==1
    tmp=d/(name+'.sv'); tmp.write_text(text.replace(a,b))
    sp.run(['iverilog','-g2012','-s','tb','-o',d/name,tmp,src/'test.sv'],check=True)
    p=sp.run(['vvp',d/name,'+data='+str(d/'v2')],capture_output=True,text=True,timeout=20)
    print(name,p.returncode,next((s for s in p.stdout.splitlines() if 'FATAL' in s),'escaped').replace(str(src)+"/","").rstrip())
