import json,subprocess,sys,copy
from pathlib import Path
base=Path.home()/'TCFP-H01'
sys.path.insert(0,str(base/'software'))
import vectors
v=json.loads((base/'algorithms/2.json').read_text())
assert v==vectors.generate(2,sys.argv[1])
rows=list(vectors.stream(2))
for i in (5,16,18,0):
 for k in (1,4,16,64,256):
  _,name,h,t,_,w,a,o=rows[i]
  case=copy.deepcopy(v[i])
  line=' '.join(map(str,[2,h,t,k,len(o),*w,*a,*o]))+'\n'
  steps=[list(map(int,x.split())) for x in subprocess.check_output([sys.argv[1]],input=line,text=True).splitlines()]
  assert len(steps)==k*len(o)
  case.update(id=len(v),name=name+str(i)+'x'+str(k),steps=steps)
  case['tx'][4]=case['tx'][4][:-4]+f'{k:04x}'
  case['rx'][5]='06'+vectors.lanes(steps[-1][1:]).hex()
  v.append(case)
Path('algorithms/2.json').write_text(json.dumps(v,separators=(',',':')))
