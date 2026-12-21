import pathlib,subprocess as sp,sys,json,os
P=pathlib.Path
root=P(__file__).resolve().parents[1]
w=P(sys.argv[1]).resolve()
base=root.parent
name=sys.argv[2]
src=[base/s for s in json.loads((base/'baseline/provenance.json').read_text())['batch']]
with (w/(name+'.compile')).open('x') as f:
 sp.run([os.getenv('IVERILOG','iverilog'),'-g2012','-s',name,'-o',name,root/'tests'/(name+'.sv'),*src],cwd=w,stdout=f,stderr=sp.STDOUT,timeout=120,check=True)
with (w/(name+'.out')).open('x') as f:
 sp.run([os.getenv('VVP','vvp'),name],cwd=w,stdout=f,stderr=sp.STDOUT,timeout=1200,check=True)
