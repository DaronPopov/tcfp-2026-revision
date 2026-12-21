from pathlib import Path
import subprocess as sp
cases=Path('build/diff1/grid.dat').read_text().splitlines()
for j in (0,4,8,512,544,1056,1057):
 data=cases[50*j].split()[:-1]+cases[50*j+1:50*j+50]
 if j==512:data[17]='1'
 file=Path('build/cli.hex')
 file.write_text(' '.join(data))
 for build in ('opt','san'):
  def run(mode,expected=0):
   a=sp.run([f'build/{build}/tcfp',mode,file],text=True,capture_output=True,timeout=30)
   assert a.returncode==expected,(j,mode,a.stderr)
   return a.stdout
  run('validate');run('step')
  assert run('cycle').splitlines()[-1].split(',')[-1]==''.join(run('run').split()[3:])
  file.write_text(' '.join(['1000']+data[1:]));run('validate',2)
  file.write_text(' '.join(data))
  print(build,j,'MATCHED')
