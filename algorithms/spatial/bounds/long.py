import io,json,sys,contextlib
from pathlib import Path
import replay
from work import NORTH
from check import sha
def control(n):
    f=json.loads(Path('TCFP-H02/algorithms/2.json').read_text())[1043]
    def grid(x):return [tuple(x[i:i+4]) for i in range(0,16,4)]
    w=(0x44a,0x42b,0x4c8)
    j=dict(n=n,kind=f['name'],route='joint',offset=1043,grid=grid(f['init']),
           words=w*256,seam=0,cold=True,memory=w,weights=NORTH,
           packets=list(map(bytes.fromhex,f['tx'])),loads=list(range(4)))
    yield j,[grid(row[1:]) for row in f['steps']],list(map(bytes.fromhex,f['rx']))
replay.jobs_for_test=control
log=io.StringIO()
with contextlib.redirect_stdout(log): replay.run(2,Path(sys.argv[1]).resolve())
j=json.loads(log.getvalue())
assert j['spans']==[17917] and len(j['events'])==768
print(j['kind'],len(j['events']),j['spans'],j['outer'],sha(log.getvalue().encode()))
