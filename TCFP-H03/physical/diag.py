"""One authorized diagnostic only, no JTAG or program."""
import runner as r
from records import decode
with open('physical/owner.lock','a') as guard:
 r.fcntl.flock(guard,r.fcntl.LOCK_EX|r.fcntl.LOCK_NB)
 r.identity()
 with open('physical/diagnostic.jsonl','x') as f:
  r.out=f
  r.log(attempt='post-timeout diagnostic',port=r.port,image=r.sha(r.bit),ns=r.now())
  try:
   with r.uart() as fd:
    r.exchange(fd,0,29,bytes.fromhex('521d'),bytes.fromhex('04010000'))
    first=r.exchange(fd,0,77,b'M')
    decode(first,1,0)
    r.exchange(fd,0,78,b'M',first)
    r.require(not r.select.select([fd],[],[],.01)[0],'trailing bytes')
   r.log(diagnostic='matched')
  except BaseException as e:r.log(failure=str(e));raise
