from pathlib import Path
import os,sys,json,fcntl
root=Path.cwd()
old=Path.home()/'TCFP-H02'
sys.path.insert(0,str(old/'software'))
import live as l
os.chdir(old)
digest='c8f6ba7bfd98a48f399cd6c2736f629df089a62734c003c6f3e43f7295cf45f6'
l.require(l.sha(l.bit)==digest,'image')
l.cases=json.load(open('algorithms/2.json'))
def reopen(fd):
 prior=json.loads((root/'physical'/sys.argv[2]).read_text().splitlines()[-1])
 assert prior['passed']==32
 e=prior['epoch']
 ref,_=l.reference()
 c=l.cases[31]
 l.exchange(fd,0,81,b'Q'+bytes([4,0,1,16,17]),bytes.fromhex(c['rx'][5]))
 prev=l.exchange(fd,0,77,b'M')
 _,last=l.decode(prev,e,32,ref[31])
 assert prev.hex()==next(r['rx'] for r in map(json.loads,(root/'physical'/sys.argv[2]).open()) if r.get('sample')==32 and r.get('packet')==6 and 'rx' in r)
 for j,c in enumerate(l.cases[:32],1):
  l.log(sample=j,fixture=j-1,epoch=e)
  start=l.now()
  for p,(a,b) in enumerate(zip(c['tx'],c['rx'],strict=True)):l.exchange(fd,j,p,bytes.fromhex(a),bytes.fromhex(b))
  end=l.now()
  m=l.exchange(fd,j,6,b'M')
  a,b=l.decode(m,e,32+j,ref[j-1])
  assert last<a<=b
  last=b
  l.log(sample=j,begin=start,validated=end,complete=l.now(),cycles=b-a,ok=True)
 assert not l.select.select([fd],[],[],.01)[0]
 l.log(passed=32,epoch=e)
action=sys.argv[1]
assert action in ('first','reset','reopen') and __debug__
with (root/'physical/lock').open('a') as guard:
 fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
 with (root/'physical'/('H02-'+action+'.jsonl')).open('x') as l.out:
  l.log(action=action,bitstream=digest,port=l.port,runner=l.sha(l.__file__),baud=115200,ns=l.now())
  try:
   l.identity()
   with l.uart() as fd:
    if action=='reopen':reopen(fd)
    else:l.run(fd,32)
  except BaseException as exc:l.log(failure=str(exc));raise
