"""Re-evaluate precision-inverted inputs against saved RTL outputs."""
from pathlib import Path
import subprocess,sys
d=Path(sys.argv[1])
m=d/'mutated'
m.mkdir()
with (m/'inputs').open('w') as out:
    for line in (d/'inputs').open():
        v=line.split()
        v[3]=str(1-int(v[3]))
        print(*v,file=out)
with (m/'iv').open('w') as f:
    subprocess.run(['vvp','../sim'],cwd=m,stdout=f,check=True)
wrong=0
for line,other in zip((d/'expected').read_text().splitlines(),[s for s in (m/'iv').read_text().splitlines() if s[0].isdigit()],strict=True):
    if line!=other and line.endswith(' 1'):
        if wrong==0: print('first expected',line,'mutant',other)
        wrong+=1
print('different retirements',wrong)
assert wrong==4020
