from pathlib import Path
import sys,os,subprocess as sp,shutil,json
ROOT=Path(__file__).resolve().parents[1]
def call(args,work,log,limit=120):
 with (work/log).open('x') as f:
  sp.run(args,cwd=work,stdout=f,stderr=sp.STDOUT,timeout=limit,check=True,
         env={**os.environ,'PYTHONPATH':str(ROOT/'oracle'),'PYTHONDONTWRITEBYTECODE':'1'})
def bench(w,name,top=None,n=None):
 ident=name+str(n or '')
 call([os.getenv('IVERILOG','iverilog'),'-g2012','-s',top or name,'-o','sim',*([f'-P{name}.{"TOTAL" if name=="rollover" else "N"}={n}'] if n else []),
       str(ROOT/'tests'/f'{name}.sv'),*json.load(open(ROOT/'baseline/provenance.json'))['batch']],w,ident+'.compile')
 call([os.getenv('VVP','vvp'),'sim'],w,ident+'.log',int(os.getenv('SIM_LIMIT','180')))
 return (w/(ident+'.log')).read_text()
def prep(w):
 w.mkdir(parents=True)
 shutil.copytree(ROOT/'rtl',w/'rtl')
if __name__=='__main__':
 w=Path(sys.argv[1]).resolve();prep(w)
 call([sys.executable,str(ROOT/'tests/grids.py'),'4901'],w,'inputs')
 for n in (1,2,3,7):
  shutil.copy(w/f'matrix{n}',w/'matrix.in')
  print(n,bench(w,'matrix',n=n).count('case '))
