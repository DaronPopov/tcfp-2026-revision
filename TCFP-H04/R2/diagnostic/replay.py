"""Dedicated observed post-failure session. No JTAG, reset, or automatic retry."""
import sys
sys.path.insert(0,'physical')
import runner as r
from pathlib import Path
import json
case=json.loads(Path.home().joinpath('TCFP-H02/algorithms/2.json').read_text())
ref,_=r.reference()
prior=list(map(json.loads,Path('physical/cold-diagnostic.jsonl').open()))
assert prior[-1]['diagnostic']=='complete' and prior[0]['image']==r.sha(r.bit)
expected=bytes.fromhex(prior[-2]['rx'])
r.decode(expected,1,0)
with open('physical/owner.lock','a') as guard,open('diagnostic/raw/replay.jsonl','x') as r.out:
 r.fcntl.flock(guard,r.fcntl.LOCK_EX|r.fcntl.LOCK_NB)
 r.log(profile='H04-R2',tag='isolated',category='postfailure',delay_ms=0,port=r.port,device=r.serial,bitstream=r.sha(r.bit),clock=50000000,baud=115200,ns=r.now())
 try:
  r.identity()
  with r.uart() as fd:
   stamp=r.now()
   r.log(listen_ns=stamp)
   if r.select.select([fd],[],[],.1)[0]:
    r.log(unsolicited=r.os.read(fd,1024).hex(),end=r.now())
    raise RuntimeError('unsolicited')
   for p,v in [(29,'04010000'),(118,'d22e2737'),(101,'00000001'),(86,'48340501')]:
    r.exchange(fd,0,p,b'R\x1d' if p==29 else bytes([p]),bytes.fromhex(v))
   m=r.exchange(fd,0,77,b'M',expected)
   r.decode(m,1,0)
   r.exchange(fd,0,78,b'M',m)
   r.log(since_anchor_ns=r.now()-stamp)
   for addr,v in [(28,0xff0200),(1,0),(2,0)]:
    r.exchange(fd,0,addr,bytes([82,addr]),v.to_bytes(4,'big'))
   r.exchange(fd,0,81,bytes.fromhex('510400011011'),bytes([6])+bytes(64))
   last=0
   ids=list(range(32))+list(range(1000))+list(range(1024,1044))*30
   for j,i in enumerate(ids,1):
    c=case[i]
    r.log(sample=j,fixture=i,seq=j,epoch=1)
    begin=r.now()
    for p,(a,b) in enumerate(zip(c['tx'],c['rx'],strict=True)):
     r.exchange(fd,j,p,bytes.fromhex(a),bytes.fromhex(b))
    end=r.now()
    buf=r.exchange(fd,j,6,b'M')
    a,b=r.decode(buf,1,j,ref[i])
    r.require(last<a<=b,'tick order')
    last=b
    if j in (1,len(ids)):r.exchange(fd,j,7,b'M',buf)
    r.log(sample=j,begin=begin,validated=end,complete=r.now(),cycles=b-a,ok=True)
    if j%100==0:print(j,flush=True)
   r.require(not r.select.select([fd],[],[],.02)[0],'trailer')
  r.log(passed=len(ids),epoch=1,seq=j,last=b,snapshot=buf.hex(),grid=c['rx'][-1])
 except BaseException as e:r.log(failure=str(e));raise
