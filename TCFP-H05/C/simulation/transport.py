"""Offline record validation only. No serial handles."""
import json,sys,io
from pathlib import Path
sys.path.insert(0,'physical')
import runner as r
cold=list(map(json.loads,Path.home().joinpath('TCFP-H04/R2/physical/raw/cold1.jsonl').open()))
frame=cold[-2]
assert cold[-1]['failure']=='length or value mismatch'
assert cold[-3]['tx']=='521d' and frame['rx']=='000004010000'
assert not any(x.get('ok') for x in cold)
print('open to TX ms',(frame['start']-cold[-4]['open_ns'])/1e6)
print('queue to first read ms',(frame['first']-frame['queued'])/1e6)
print('read to complete us',(frame['end']-frame['first'])/1e3)
q=list(map(json.loads,Path.home().joinpath('TCFP-H04/R2/physical/cold-diagnostic.jsonl').open()))
assert q[-1]['diagnostic']=='complete'
assert q[2]['quiet_ns']-q[1]['listen_ns']>=100000000
rx=[x['rx'] for x in q if 'rx' in x]
assert rx[:4]==['04010000','d22e2737','00000001','48340501']
assert rx[4]==rx[5] and len(rx)==6
r.decode(bytes.fromhex(rx[4]),1,0)
print('cold diagnostic first response after failed signature s',(q[4]['end']-frame['end'])/1e9)
def trial(chunks):
 r.out=io.StringIO()
 writes=[]
 r.select.select=lambda f,*args: (f if writes and chunks else [],[],[])
 r.os.write=lambda fd,a:writes.append(a) or len(a)
 r.os.read=lambda fd,n:bytes.fromhex(chunks.pop(0))
 try:r.exchange(1,0,29,b'R\x1d',bytes.fromhex(rx[0]))
 except RuntimeError:return False
 return True
for parts,ok in [([frame['rx']],False),(['0000',rx[0]],False),(['00000401','0000'],False),(['04','010000'],True),([rx[0]],True),([],False)]:
 print(parts,ok)
 assert trial(parts.copy())==ok
from window import eligible
for a in ('returned','powered'):
 rows=list(map(json.loads,Path('startup/'+a+'.jsonl').open()))
 times=[x['end'] for x in rows if 'read'in x]
 start=next(x['ns'] for x in rows if '-m'in x.get('command',[]))
 end=[x['ns'] for x in rows if 'output'in x][1]
 assert times and eligible(start,end,times)
 assert not eligible(start,end,times+[end+1])
 assert not eligible(start,end,[start-1]+times)
for idx in (0,7,11,15,78):
 b=bytearray.fromhex(rx[4]);b[idx]^=1
 try:r.decode(b,1,0)
 except ValueError:continue
 raise AssertionError(idx)
print('PASS configuration boundaries, stale generation, sequence, flags, header and calibration')
