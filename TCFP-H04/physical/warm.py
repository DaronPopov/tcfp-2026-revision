import runner as r
with open('physical/owner.lock','a') as guard:
 r.fcntl.flock(guard,r.fcntl.LOCK_EX|r.fcntl.LOCK_NB)
 r.identity()
 with open('physical/warmcheck.jsonl','x') as f:
  r.out=f
  r.log(attempt='owner reset diagnostic',port=r.port,image=r.sha(r.bit),ns=r.now())
  try:
   with r.uart() as fd:
    r.exchange(fd,0,29,b'R\x1d',bytes.fromhex('04010000'))
    r.exchange(fd,0,86,b"V",bytes.fromhex("48340401"))
    m=r.exchange(fd,0,77,b"M")
    epoch=int.from_bytes(m[4:8],"big")
    r.decode(m,epoch,0)
    r.log(observed_epoch=epoch)
    r.exchange(fd,0,78,b"M",m)
    r.require(not r.select.select([fd],[],[],.01)[0],'trailer')
   r.log(diagnostic='complete')
  except BaseException as e:r.log(failure=str(e));raise
