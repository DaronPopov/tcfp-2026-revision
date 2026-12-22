import json,subprocess,struct,copy
from pathlib import Path
src=json.load(open(Path.home()/'TCFP-H02/algorithms/2.json'))
ids=list(range(32))+list(range(1000))+list(range(1024,1044))*30
cases=[dict(src[i],id=j) for j,i in enumerate(ids)]
# One 512-word alternating add/subtract/multiply stream, unchanged H01 vector 16 inputs.
c=copy.deepcopy(src[16]);a=c['init']
o=[0x448,0x449,0x44a,0x448]*128
line=' '.join(map(str,[2,6,0,1,512,65536,0,0,0,*a,*o]))+'\n'
c['steps']=[list(map(int,l.split())) for l in subprocess.check_output(['./oracle'],input=line,text=True).splitlines()]
assert len(c['steps'])==512
c['tx'][3]='500200'+struct.pack('>512I',*o).hex()
c['tx'][4]='5901000001000002000001'
c['rx'][5]='06'+struct.pack('>16i',*c['steps'][-1][1:]).hex()
c.update(id=len(ids),name='depth512')
cases.append(c)
Path('algorithms/2.json').write_text(json.dumps(cases,separators=(',',':')))
