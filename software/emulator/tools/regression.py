"""Run after fresh NER-02 export and RTL sampling. Every subprocess has a bound."""
from pathlib import Path
import os,subprocess as sp,hashlib,sys,shutil,json
root=Path(__file__).resolve().parents[1]
os.chdir(root)
cm=os.getenv('CMAKE','cmake')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def call(cmd,log):
 with log.open('x') as f:sp.run(cmd,stdout=f,stderr=sp.STDOUT,check=True,timeout=420)
def run(name,variant,opts):
 d=Path('build')/name
 d.mkdir()
 call([cm,'-S','.', '-B',d,'-DCMAKE_BUILD_TYPE='+variant,*opts],d/'configure.txt')
 call([cm,'--build',d,'--config',variant,'--parallel','4'],d/'compile.txt')
 assert not any(x in (d/'compile.txt').read_text() for x in ['warning:','error:'])
 exe=d/variant/'replay.exe' if os.name=='nt' else d/'replay'
 app=exe.with_name('tcfp'+exe.suffix)
 call([app,'profile'],d/'profile.txt')
 for i in range(2 if name=='opt' else 1):
  path=d/f'edges{i}.csv'
  call([exe,'build/rtl','build/diff',path],d/f'suite{i}.txt')
  assert sha(path)==sha(Path('build/opt/edges0.csv'))
  assert sha(d/f'suite{i}.txt')==sha(Path('build/opt/suite0.txt'))
  print(name,i,sha(path),sha(d/f'suite{i}.txt'),flush=True)
 cases=Path('build/diff/grid.dat').read_text().splitlines()
 for j in [0,4,8,512]:
  data=cases[50*j].split()[:-1]+cases[50*j+1:50*j+50]
  if j==512:data[17]='1'
  (d/'input').write_text(' '.join(data))
  for mode in ['run','cycle','step','validate']:call([app,mode,d/'input'],d/f'{mode}{j}.txt')
  raw=(d/f'cycle{j}.txt').read_text().splitlines()[-1].split(',')[-1]
  assert raw==''.join((d/f'run{j}.txt').read_text().split()[3:])
  (d/'input').write_text(' '.join(['1000']+data[1:]))
  assert sp.run([app,'validate',d/'input'],stderr=sp.DEVNULL,timeout=10).returncode==2
run('opt','Release',[])
run('debug','Debug',[] if os.name=='nt' else ['-DCMAKE_CXX_FLAGS_DEBUG=-O0 -g -fsanitize=undefined,address -fno-sanitize-recover=all -fno-omit-frame-pointer'])
