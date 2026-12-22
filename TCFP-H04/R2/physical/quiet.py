import runner as r
with open('physical/owner.lock','a') as guard:
 r.fcntl.flock(guard,r.fcntl.LOCK_EX|r.fcntl.LOCK_NB)
 r.identity()
 with open('physical/cold-diagnostic.jsonl','x') as f:
  r.out=f
  r.log(attempt='cold diagnostic only',port=r.port,image=r.sha(r.bit),ns=r.now())
  try:
   with r.uart() as fd:
    r.log(listen_ns=r.now())
    if r.select.select([fd],[],[],.100)[0]:
     r.log(unsolicited=r.os.read(fd,1024).hex(),end=r.now())
     raise RuntimeError('unsolicited')
    r.log(quiet_ns=r.now())
    for p,v in [(29,'04010000'),(118,'d22e2737'),(101,'00000001'),(86,'48340501')]:
     r.exchange(fd,0,p,b'R\x1d' if p==29 else bytes([p]),bytes.fromhex(v))
    m=r.exchange(fd,0,77,b'M')
    r.decode(m,1,0)
    r.exchange(fd,0,78,b'M',m)
    r.require(not r.select.select([fd],[],[],.02)[0],'trailer')
   r.log(diagnostic='complete')
  except BaseException as e:r.log(failure=str(e));raise
